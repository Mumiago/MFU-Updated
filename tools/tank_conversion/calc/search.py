"""Exact maximiser of margin = new(T) - new(A) - conv(A,T) over every legal design pair of one chassis.
Positive margin = tank printing. Returns the argmax designs and re-checks them with eng.margin."""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import eng as E  # noqa: E402

TOL = 1e-9
MULT_SLOTS = ('engine_type_slot', 'armor_type_slot')
ZERO_REQ = ('suspension_type_slot', 'armor_sloping_slot')


def mi(x):
    return int(round(x * 1000))


class Prep:
    """Everything that depends only on (modules, chassis, role pair).
    lean=True: a source-only special is only considered when it lowers cost percent (or the role forces it)."""

    def __init__(self, mods, base, ra, rt, max_secondary=None, lean=True):
        self.lean = lean
        self.mods, self.base, self.ra, self.rt = mods, base, ra, rt
        self.slots = E.CH[base]['slots']
        self.C = E.C_of(base)
        self.specials = sorted(s for s in self.slots if s.startswith('special'))
        self.ns = len(self.specials)
        self.max_secondary = max_secondary
        self.ok = True
        self.tur_a = E.legal(mods, base, 'turret_type_slot', ra)
        self.tur_t = E.legal(mods, base, 'turret_type_slot', rt)
        self.build_turret_gun()
        self.build_simple()
        if self.ok:
            self.build_specials()

    def role_by_gun(self, role):
        return role not in ('plain', 'flame', 'amphibious')

    def build_turret_gun(self):
        mods, base = self.mods, self.base
        out = {}
        for o in self.tur_a:
            ga = E.legal(mods, base, 'main_armament_slot', self.ra, o)
            if self.role_by_gun(self.ra):
                ga = [g for g in ga if self.ra in mods[g]['allow']]
            if not ga:
                continue
            for n in self.tur_t:
                gt = E.legal(mods, base, 'main_armament_slot', self.rt, n)
                if self.role_by_gun(self.rt):
                    gt = [g for g in gt if self.rt in mods[g]['allow']]
                if not gt:
                    continue
                if o == n:
                    tk, tkind = 0.0, 'U'
                else:
                    k = E.match(mods, n, o)
                    tkind, tk = ('N', 0.0) if k is None else ('M', k)
                gun = {}
                common = set(ga) & set(gt)
                if common:
                    hi = max(common, key=lambda g: mods[g]['ic'])
                    lo = min(common, key=lambda g: mods[g]['ic'])
                    for g in (hi, lo):
                        gun[('U', mods[g]['ic'], 0.0, 0.0)] = (g, g)
                best_n = None
                for a in ga:
                    for t in gt:
                        if a == t:
                            continue
                        k = E.match(mods, t, a)
                        if k is None:
                            if best_n is None or mods[a]['ic'] < mods[best_n[0]]['ic']:
                                best_n = (a, t)
                        else:
                            gun[('M', mods[a]['ic'], mods[t]['ic'], k)] = (a, t)
                if best_n:
                    gun[('N', mods[best_n[0]]['ic'], 0.0, 0.0)] = best_n
                grant_a = set(mods[o]['grant'].get('special_type_slot_1', []))
                grant_t = set(mods[n]['grant'].get('special_type_slot_1', []))
                key = (tkind, mods[o]['ic'], mods[n]['ic'], tk, tuple(sorted(gun)), frozenset(grant_a), frozenset(grant_t))
                out[key] = (o, n, gun)
        self.tg = [(k, v) for k, v in out.items()]
        if not self.tg:
            self.ok = False

    def build_simple(self):
        mods, base = self.mods, self.base
        self.cls = {}
        for slot in MULT_SLOTS:
            la = E.legal(mods, base, slot, self.ra)
            lt = E.legal(mods, base, slot, self.rt)
            ca, ct = {}, {}
            for m in la:
                ca.setdefault(mi(mods[m]['mu']), []).append(m)
            for m in lt:
                ct.setdefault(mi(mods[m]['mu']), []).append(m)
            self.cls[slot] = (ca, ct)
        self.zero = {}
        for slot in ZERO_REQ + ('radio_slot',):
            if slot not in self.slots:
                continue
            la = E.legal(mods, base, slot, self.ra)
            lt = E.legal(mods, base, slot, self.rt)
            assert all(not mods[m]['mu'] for m in la + lt)
            self.zero[slot] = (la, lt)
        others = set(self.slots) - set(MULT_SLOTS) - set(ZERO_REQ) - {'radio_slot', 'turret_type_slot', 'main_armament_slot'} - set(self.specials)
        assert not others, others

    def build_specials(self):
        mods, base = self.mods, self.base
        cats = set()
        for s in self.specials:
            cats |= set(self.slots[s]['allowed'])

        def leg(role):
            types = E.types_of(base, role)
            res = []
            for n, m in mods.items():
                if m['cat'] not in cats | {'tank_semiautoloader_module', 'tank_autoloader_module'}:
                    continue
                if m['forbid'] & set(types) or (len(types) == 1 and types[0] in m['exact']):
                    continue
                res.append(n)
            return res
        self.sa_leg, self.st_leg = set(leg(self.ra)), set(leg(self.rt))
        al = ('tank_semiautoloader_module', 'tank_autoloader_module')
        items = [n for n in sorted(self.sa_leg | self.st_leg) if mods[n]['mu']]
        drive = E.drive_key(base, mods)
        forced_a = {'amphibious': drive, 'flame': 'flamethrower'}.get(self.ra)
        forced_t = {'amphibious': drive, 'flame': 'flamethrower'}.get(self.rt)
        for f in (forced_a, forced_t):
            if f and f not in items:
                items.append(f)
        self.al_items = {n for n in items if mods[n]['cat'] in al}
        lim = E.CH[base]['limits']

        def maxn(n):
            top = self.ns
            for l in lim:
                if l.get('module') == n or l.get('category') == mods[n]['cat']:
                    top = min(top, l['count'] - 1)
            if mods[n]['cat'] in al:
                top = 1
            if n == 'flamethrower':
                top = 1
            return top
        cat_lim = {l['category']: l['count'] - 1 for l in lim if l.get('category', '').startswith('tank_secondary')}
        if self.max_secondary is not None:
            for c in cats:
                if c.startswith('tank_secondary'):
                    cat_lim[c] = min(cat_lim.get(c, 99), self.max_secondary)
        # state: (sa, st, u, a, t, alA, alT, secA, secT) -> {(Uic, Aic): choices}
        states = {(0, 0, 0, 0, 0, 0, 0, 0, 0): {(0.0, 0.0, 0.0): ()}}
        for n in items:
            m = mods[n]
            top = maxn(n)
            can_a, can_t = n in self.sa_leg, n in self.st_leg
            is_al = n in self.al_items
            is_sec = m['cat'] in cat_lim
            need_a, need_t = 1 if n == forced_a else 0, 1 if n == forced_t else 0
            new = {}
            for key, front in states.items():
                sa, st, u, a, t, ala, alt, seca, sect = key
                for cu in range(0, top + 1 if can_a and can_t else 1):
                    for ca in range(0, (top - cu) + 1 if can_a and (not self.lean or m['mu'] < 0 or need_a) else 1):
                        for ct in range(0, (top - cu) + 1 if can_t else 1):
                            na, nt = cu + ca, cu + ct
                            if na < need_a or nt < need_t:
                                continue
                            u2, a2, t2 = u + cu, a + ca, t + ct
                            if u2 + max(a2, t2) > self.ns:
                                continue
                            ala2, alt2 = ala, alt
                            if is_al:
                                if ala and na or alt and nt:
                                    continue
                                ala2 = n if na else ala
                                alt2 = n if nt else alt
                            seca2, sect2 = seca, sect
                            if is_sec:
                                seca2 += na
                                sect2 += nt
                                if seca2 > cat_lim[m['cat']] or sect2 > cat_lim[m['cat']]:
                                    continue
                            k2 = (sa + mi(m['mu']) * na, st + mi(m['mu']) * nt, u2, a2, t2, ala2, alt2, seca2, sect2)
                            slot2 = new.setdefault(k2, {})
                            for (uic, aic, dis), ch in front.items():
                                v = (uic + m['ic'] * cu, aic + m['ic'] * ca, dis + m['dis'] * ca)
                                if v not in slot2:
                                    slot2[v] = ch + ((n, cu, ca, ct),) if (cu or ca or ct) else ch
            states = {k: pareto(v) for k, v in new.items()}
        col = {}
        for (sa, st, u, a, t, ala, alt, seca, sect), front in states.items():
            r = self.ns - u - max(a, t)
            k = (sa, st, r, ala, alt)
            d = col.setdefault(k, {})
            for v, ch in front.items():
                d.setdefault(v, ch)
        self.spec = {k: pareto(v) for k, v in col.items()}
        # fillers: zero-multiplier specials legal on both sides, kept unchanged
        pool = []
        for n in self.sa_leg & self.st_leg:
            m = mods[n]
            if m['mu'] or m['ic'] <= 0 or n == 'flamethrower':
                continue
            top = self.ns
            for l in lim:
                if l.get('module') == n:
                    top = min(top, l['count'] - 1)
            pool.append((m['ic'], n, top))
        pool.sort(reverse=True)
        chosen = []
        for ic, n, top in pool:
            for _ in range(top):
                if len(chosen) >= self.ns:
                    break
                if E.limit_ok(mods, base, [x for _, x in chosen] + [n]):
                    chosen.append((ic, n))
        self.fill = [0.0]
        for i in range(self.ns):
            self.fill.append(self.fill[-1] + (chosen[i][0] if i < len(chosen) else 0.0))
        self.fill_names = [n for _, n in chosen]
        # merge the "free slots" count away: one front for a positive unchanged coefficient (fillers used), one without
        merged = {}
        for (sa, st, r, ala, alt), front in self.spec.items():
            pos, neg = merged.setdefault((sa, st, ala, alt), ({}, {}))
            for (uic, aic, dis), ch in front.items():
                pos.setdefault((uic + self.fill[r], aic, dis), (ch, r))
                neg.setdefault((uic, aic, dis), (ch, 0))

        def prune(d, want_big_u):
            out = []
            sign = 1 if want_big_u else -1
            for k in sorted(d, key=lambda k: (k[1], k[2], -sign * k[0])):
                if any(o[1] <= k[1] and o[2] <= k[2] and sign * o[0] >= sign * k[0] for o in out):
                    continue
                out.append(k + d[k])
            return out
        self.merged = []
        for k, (pos, neg) in merged.items():
            self.merged.append((k, prune(pos, True), prune(neg, False)))


def pareto(d):
    """Keep entries not dominated by (more Uic, less Aic) AND (less Uic, less Aic): coefficient of Uic can be either sign."""
    if len(d) <= 1:
        return d
    keys = sorted(d)
    keep = {}
    for k in keys:
        # dominated only if another has the same Uic and no more Aic / dismantle (and differs)
        if any(o != k and o[0] == k[0] and o[1] <= k[1] and o[2] <= k[2] for o in keys):
            continue
        keep[k] = d[k]
    return keep


class Result:
    def __init__(self):
        self.best = -1e9
        self.arg = None


def maximise(prep, ba=0.0, bt=0.0, xbonus=0.0, upg_cap=20):
    if not prep.ok:
        return None
    mods, C = prep.mods, prep.C
    B = C * max(0.0, E.FEE - xbonus)
    tg_cache = {}
    best, arg = -1e18, None

    def turret_gun(ma, mt, ala, alt):
        key = (ma, mt, ala, alt)
        hit = tg_cache.get(key)
        if hit:
            return hit
        d = mt - ma
        cu = -d * ma if d > TOL else d
        bv, ba_ = -1e18, None
        for k, (o, n, gun) in prep.tg:
            tkind, io, inw, tk = k[0], k[1], k[2], k[3]
            if ala and mods[ala]['cat'] not in k[5]:
                continue
            if alt and mods[alt]['cat'] not in k[6]:
                continue
            if tkind == 'U':
                tv = cu * io
            elif tkind == 'M':
                tv = (1 + mt) * inw - (1 + ma) * io
            else:
                tv = -(1 + ma) * io
            for gk, names in gun.items():
                gkind, ia, it, gkc = gk
                if gkind == 'U':
                    gv = cu * ia
                    ksum = tk + B
                elif gkind == 'M':
                    gv = (1 + mt) * it - (1 + ma) * ia
                    ksum = tk + gkc + B
                else:
                    gv = -(1 + ma) * ia
                    ksum = tk + B
                v = tv + gv - max(0.0, (1 + mt) * ksum)
                if v > bv:
                    bv, ba_ = v, (o, n, names[0], names[1])
        tg_cache[key] = (bv, ba_)
        return bv, ba_

    def class_slot(slot, ka, kt, cu, ma):
        ca, ct = prep.cls[slot]
        bv, who = None, None
        if ka == kt:
            common = [m for m in ca[ka] if m in ct[kt]]
            if common:
                x = max(common, key=lambda m: cu * mods[m]['ic'])
                bv, who = cu * mods[x]['ic'], (x, x)
        a = min(ca[ka], key=lambda m: (1 + ma) * mods[m]['ic'] + mods[m]['dis'])
        others = [t for t in ct[kt] if t != a]
        if others:
            v = -(1 + ma) * mods[a]['ic'] - mods[a]['dis']
            if bv is None or v > bv:
                bv, who = v, (a, others[0])
        return bv, who

    def zero_slot(slot, cu, ma):
        la, lt = prep.zero[slot]
        common = [m for m in la if m in lt]
        req = prep.slots[slot]['required']
        bv, who = (None, None) if req else (0.0, (None, None))
        if common:
            x = max(common, key=lambda m: cu * mods[m]['ic'])
            v = cu * mods[x]['ic']
            if bv is None or v > bv:
                bv, who = v, (x, x)
        if req and la:
            a = min(la, key=lambda m: mods[m]['ic'])
            others = [t for t in lt if t != a]
            if others:
                v = -(1 + ma) * mods[a]['ic']
                if bv is None or v > bv:
                    bv, who = v, (a, others[0])
        return bv, who

    simple_cache = {}
    eng_a, eng_t = prep.cls['engine_type_slot']
    arm_a, arm_t = prep.cls['armor_type_slot']
    upg_full = (E.ENG_U + E.ARM_U) * upg_cap
    for ea, et, aa, at in itertools.product(eng_a, eng_t, arm_a, arm_t):
        base_a = ba + (ea + aa) / 1000.0
        base_t = bt + (et + at) / 1000.0
        for (sa, st, ala, alt), pos, neg in prep.merged:
            ma = base_a + sa / 1000.0
            mt = base_t + st / 1000.0
            d = mt - ma
            cu = -d * ma if d > TOL else d
            ck = (ea, et, aa, at, sa, st)
            hit = simple_cache.get((ea, et, aa, at, ma, mt))
            if hit is None:
                e = class_slot('engine_type_slot', ea, et, cu, ma)
                ar = class_slot('armor_type_slot', aa, at, cu, ma)
                if e[0] is None or ar[0] is None:
                    hit = simple_cache[(ea, et, aa, at, ma, mt)] = (None,)
                else:
                    z = {s: zero_slot(s, cu, ma) for s in prep.zero}
                    base_v = e[0] + ar[0] + sum(v[0] for v in z.values())
                    base_v += d * C - (d * (1 + ma) * C if d > TOL else 0.0)
                    if d > TOL:
                        base_v += d * upg_full
                    hit = simple_cache[(ea, et, aa, at, ma, mt)] = (base_v, e[1], ar[1], z)
            if hit[0] is None:
                continue
            tgv, tga = turret_gun(round(ma, 6), round(mt, 6), ala, alt)
            if tga is None:
                continue
            sv = None
            k1 = 1 + ma
            for item in (pos if cu > 0 else neg):
                v = cu * item[0] - k1 * item[1] - item[2]
                if sv is None or v > sv:
                    sv, sit = v, item
            total = hit[0] + tgv + sv
            if total > best + 1e-12:
                best = total
                arg = (tga, hit[1], hit[2], {s: v[1] for s, v in hit[3].items()}, sit[3], sit[4], d > TOL, ala, alt)
    if arg is None:
        return None
    a, t = rebuild(prep, arg, ba, bt, upg_cap)
    return best, a, t


def rebuild(prep, arg, ba, bt, upg_cap):
    mods = prep.mods
    (o, n, ga, gt), eng_, arm_, zero, ch, r, ups, ala, alt = arg
    A = {'turret_type_slot': o, 'main_armament_slot': ga, 'engine_type_slot': eng_[0], 'armor_type_slot': arm_[0]}
    T = {'turret_type_slot': n, 'main_armament_slot': gt, 'engine_type_slot': eng_[1], 'armor_type_slot': arm_[1]}
    for s, (x, y) in zero.items():
        if x:
            A[s] = x
        if y:
            T[s] = y
    uni, ao, to = [], [], []
    for name, cu, ca, ct in ch:
        uni += [name] * cu
        ao += [name] * ca
        to += [name] * ct
    slots = list(prep.specials)
    # autoloaders must sit in slot 1
    for al in (ala, alt):
        if al:
            for lst in (uni, ao, to):
                if al in lst:
                    lst.remove(al)
                    lst.insert(0, al)
    i = 0
    for m in uni:
        A[slots[i]] = T[slots[i]] = m
        i += 1
    for j in range(max(len(ao), len(to))):
        if j < len(ao):
            A[slots[i]] = ao[j]
        if j < len(to):
            T[slots[i]] = to[j]
        i += 1
    for m in prep.fill_names[:r]:
        if i < len(slots):
            A[slots[i]] = T[slots[i]] = m
            i += 1
    upl = {E.UPS[0]: upg_cap, E.UPS[1]: upg_cap} if ups else {}
    base = prep.base
    ca = base if prep.ra == 'plain' else E.ROLES[base][prep.ra]
    ct = base if prep.rt == 'plain' else E.ROLES[base][prep.rt]
    return E.design(ca, A, upl, ba), E.design(ct, T, upl, bt)


def short(d):
    def s(x):
        return x.replace('tank_', '').replace('_main_armament', '').replace('_turret', '_tur').replace('secondary_', 'sec_')
    mods = [s(v) for v in d['mods'].values()]
    return d['chassis'].replace('_tank', '').replace('_chassis', '') + ' [' + ', '.join(mods) + '] up%d/%d b=%+.3f' % (
        d['ups'].get(E.UPS[0], 0), d['ups'].get(E.UPS[1], 0), d['bonus'])
