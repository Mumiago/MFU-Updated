"""Fill feasibility of the special-part fee layer (plan T1.10): can every special slot be filled with real parts?"""
import json
import os
import re
import sys
from collections import defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import special  # noqa: E402

COUNTRY = re.compile(r"^NSB_(BUL|CAN|FRA|GER|HUN|ITA|JAP|POL|ROM|SLO|SOV|UK|USA)_armor\.txt$")
TAGFILE = re.compile(r"^NSB_([A-Z]{2,3})_armor\.txt$")
OTHER_COUNTRY_FILES = re.compile(r"^(zzz_oak_.*|hidden)\.txt$")
GENERIC_FILE = 'NSB_armor.txt'


def special_slot_info(E, base):
    return {s: i for s, i in E.CH[base]['slots'].items() if s.startswith('special_type_slot')}


def role_ok(M, n, types):
    m = M[n]
    if m['forbid'] & set(types):
        return False
    if len(types) == 1 and types[0] in m['exact']:
        return False
    if m['allow'] and not (m['allow'] & set(types)):
        return False
    return True


def max_fill(E, M, base, role, avail):
    """Most special slots of this hull and role that distinct parts from avail can fill (max flow); (filled, slot count)."""
    slots = special_slot_info(E, base)
    types = E.types_of(base, role)
    mod_cap, cat_cap = {}, {}
    for lim in E.CH[base]['limits']:
        if lim.get('op') != '<':
            continue
        if lim.get('module'):
            mod_cap[lim['module']] = lim['count'] - 1
        if lim.get('category'):
            cat_cap[lim['category']] = lim['count'] - 1
    cats = sorted(set(M[n]['cat'] for n in avail))
    names = ['S'] + list(slots) + ['P:' + n for n in sorted(avail)] + ['C:' + c for c in cats] + ['T']
    idx = {n: i for i, n in enumerate(names)}
    g = defaultdict(dict)

    def add(a, b, c):
        g[idx[a]][idx[b]] = g[idx[a]].get(idx[b], 0) + c
        g[idx[b]].setdefault(idx[a], 0)

    for s, info in slots.items():
        add('S', s, 1)
        for n in avail:
            if M[n]['cat'] in info['allowed'] and role_ok(M, n, types):
                add(s, 'P:' + n, 1)
    for n in avail:
        add('P:' + n, 'C:' + M[n]['cat'], min(mod_cap.get(n, 99), 99))
    for c in cats:
        add('C:' + c, 'T', cat_cap.get(c, 99))
    src, snk = idx['S'], idx['T']
    flow = 0
    while True:
        prev = {src: None}
        dq = deque([src])
        while dq and snk not in prev:
            u = dq.popleft()
            for v, c in g[u].items():
                if c > 0 and v not in prev:
                    prev[v] = u
                    dq.append(v)
        if snk not in prev:
            break
        v = snk
        while prev[v] is not None:
            u = prev[v]
            g[u][v] -= 1
            g[v][u] += 1
            v = u
        flow += 1
    return flow, len(slots)


def special_parts(E, M):
    """Every part that lives in a category some special slot accepts."""
    cats = set()
    for ch in E.CH.values():
        for s, i in ch['slots'].items():
            if s.startswith('special_type_slot'):
                cats |= set(i['allowed'])
    return sorted(n for n, m in M.items() if m['cat'] in cats)


def is_free(M, n):
    """A part a target may take without a fee and without a cost percent."""
    return n not in special.FEE_PARTS and n != special.NONE and not special.is_drive(n) and not M[n]['mu']


def unlock_year(DS, n, scope, hidden_ok):
    """Earliest year part n can be held in this scope ('any', 'generic' or a country tech file); None when it cannot."""
    best = None
    for u in DS['modules'][n]['unlocked_by']:
        f = u['file']
        if scope == 'any':
            y = u['start_year'] if u['start_year'] is not None else 1936
            best = y if best is None else min(best, y)
            continue
        generic = not TAGFILE.match(f) and not OTHER_COUNTRY_FILES.match(f) and not COUNTRY.match(f)
        if scope == 'generic':
            if not generic:
                continue
        elif not (generic or f == scope):
            if not (u['tech'] == 'unlock_modules' and hidden_ok):
                continue
        if u['tech'] == 'unlock_modules' and not hidden_ok:
            continue
        y = u['start_year'] if u['start_year'] is not None else (1936 if hidden_ok else None)
        if y is None:
            continue
        best = y if best is None else min(best, y)
    return best


def rows_for(E, M, DS):
    """All feasibility rows with the max fill for every special part and for the free parts only."""
    parts = special_parts(E, M)
    free = [n for n in parts if is_free(M, n)]
    rows = []

    def row(family, label, base, role, year, scope, hidden):
        av_all = set()
        for n in parts:
            y = unlock_year(DS, n, scope, hidden)
            if y is not None and y <= year:
                av_all.add(n)
        av_free = av_all & set(free)
        f_all, s = max_fill(E, M, base, role, av_all)
        f_free = max_fill(E, M, base, role, av_free)[0]
        rows.append({'family': family, 'label': label, 'base': base, 'role': role, 'S': s, 'year': year, 'hidden': hidden,
                     'fill_all': f_all, 'fill_free': f_free, 'parts_all': len(av_all), 'parts_free': len(av_free)})

    # generic hulls: the techs of NSB_armor.txt, at the later of the tech year and 1936
    for t in sorted((t for t in DS['techs'].values() if t['file'] == GENERIC_FILE), key=lambda t: t['start_year'] or 0):
        hy = max(t['start_year'] or 1936, 1936)
        for hidden in (False, True):
            for base_role in t['chassis']:
                ch = DS['chassis'].get(base_role)
                if not ch:
                    continue
                base = ch.get('role_of') or base_role
                if base not in E.CH:
                    continue
                role = 'plain' if len(ch['type']) == 1 else ch['type'][-1]
                row('generic', t['name'] + ':' + base_role, base, role, hy, 'generic', hidden)
    # hulls only country trees unlock: every part from any tech at the hull year, hidden tech given
    for base in E.REACH:
        ch = DS['chassis'][base]
        ys = [u['start_year'] for u in ch['unlocked_by'] if COUNTRY.match(u['file']) and u['start_year'] is not None]
        if not ys or any(not COUNTRY.match(u['file']) for u in ch['unlocked_by']):
            continue
        hy = max(min(ys), 1936)
        for role in E.roles_of(base):
            row('country_tree', base, base, role, hy, 'any', True)
    # every reachable hull and role at the hull's earliest year, any tech (optimistic bound)
    for base in E.REACH:
        ys = [u['start_year'] if u['start_year'] is not None else 1936 for u in DS['chassis'][base]['unlocked_by']]
        if not ys:
            continue
        for role in E.roles_of(base):
            row('hull_role_any', base, base, role, min(ys), 'any', True)
    # per country: its own tech file plus the generic techs, with and without the hidden tech
    for base in E.REACH:
        for u in DS['chassis'][base]['unlocked_by']:
            if not TAGFILE.match(u['file']) or u['start_year'] is None:
                continue
            hy = max(u['start_year'], 1936)
            for hidden in (False, True):
                for role in E.roles_of(base):
                    row('per_country', u['file'] + ':' + base, base, role, hy, u['file'], hidden)
    return rows


def digest(rows):
    """Per-family row counts and the list of short rows."""
    out, short = {}, []
    for r in rows:
        d = out.setdefault(r['family'], {'rows': 0, 'with_slots': 0, 'short_all': 0, 'short_free': 0})
        d['rows'] += 1
        if r['S']:
            d['with_slots'] += 1
        if r['fill_all'] < r['S']:
            d['short_all'] += 1
        if r['fill_free'] < r['S']:
            d['short_free'] += 1
            short.append(r)
    return out, short


def main():
    import eng as E
    M = E.base_mods()
    rows = rows_for(E, M, E.DS)
    summary, short = digest(rows)
    print('dataset', os.environ.get('TC_DATASET'))
    print('%-14s %6s %10s %12s %13s' % ('family', 'rows', 'with slots', 'short (all)', 'short (free)'))
    for fam, d in summary.items():
        print('%-14s %6d %10d %12d %13d' % (fam, d['rows'], d['with_slots'], d['short_all'], d['short_free']))
    for r in short[:40]:
        print('   SHORT', r['family'], r['label'], r['role'], 'S', r['S'], 'free fill', r['fill_free'], 'year', r['year'], 'hidden', r['hidden'])
    out = os.environ.get('TC_OUT')
    if out:
        with open(out, 'w', encoding='utf-8') as fh:
            json.dump({'summary': summary, 'short': short, 'rows': rows}, fh, indent=0)
    return 1 if short else 0


if __name__ == '__main__':
    sys.exit(main())
