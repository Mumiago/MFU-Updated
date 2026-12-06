"""Own implementation of the land conversion formula + the proposed turret discounts (worked out, static).
Data: the dataset json named by the env var TC_DATASET, read once at import.
Run every entry point in its own subprocess with TC_DATASET set; never import this module from tool code."""
import json, math, copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

D = os.environ.get('TC_DATASET')
if not D:
    raise RuntimeError('TC_DATASET is not set: point it at a dataset json made by build_dataset.py')
with open(D, encoding='utf-8') as _fh:
    DS = json.load(_fh)
MODS = DS['modules']
CH = DS['chassis']
FEE = 2.2                       # BASE_LAND(0) - CONVERSION_SPEED_BONUS(-2.2)


def fee_from_defines(path):
    """Base fee factor from a defines file: max(0, BASE_LAND_EQUIPMENT_CONVERSION_IC_COST_FACTOR) - CONVERSION_SPEED_BONUS.
    The game clamps the land setting at 0 when it loads (measured, error.log 2026-12-04)."""
    import re
    with open(path, encoding='utf-8-sig') as fh:
        text = fh.read()

    def one(name):
        hits = re.findall(r'^\s*' + name + r'\s*=\s*(-?\d+(?:\.\d+)?)', text, re.M)
        if len(hits) != 1:
            raise ValueError('%s: expected %s once, found %d' % (path, name, len(hits)))
        return float(hits[0])
    return max(0.0, one('BASE_LAND_EQUIPMENT_CONVERSION_IC_COST_FACTOR')) - one('CONVERSION_SPEED_BONUS')


if os.environ.get('TC_DEFINES'):
    FEE = fee_from_defines(os.environ['TC_DEFINES'])
MAXL = 20

DRIVE_CLASSES = (('super_heavy_tank_chassis', 'super_heavy'), ('heavy_tank_chassis', 'heavy'),
                 ('medium_tank_chassis', 'medium'), ('light_tank_chassis', 'light'))


def drive_key(base, mods=None):
    """Amphibious drive module for a base hull: its class copy when the data holds the copies, the single
    'amphibious_drive' on older data, None for a hull with no drive (amphibious_tank_chassis_1, land cruiser)."""
    pool = MODS if mods is None else mods
    for prefix, cls in DRIVE_CLASSES:
        if base.startswith(prefix):
            key = 'amphibious_drive_' + cls
            if key in pool:
                return key
    return 'amphibious_drive' if 'amphibious_drive' in pool else None
UPS = ('tank_nsb_engine_upgrade', 'tank_nsb_armor_upgrade')


def level_prices(stat='build_cost_ic'):
    """((ENG_U, ARM_U), (ENG_R, ARM_R)): price of one engine and one armor level (spec 13.9.3).
    _R, a level added in a refit, pays the flat add_stats part only. _U, a level in a new build, also pays the averaged
    part divided by the number of listed upgrades that carry it; every tank design lists both NSB upgrades."""
    rows = [DS['upgrades'][u] for u in UPS]
    flat = [float(r['add_stats_per_level'].get(stat, 0) or 0) for r in rows]
    avg = [float(r.get('add_average_stats', {}).get(stat, 0) or 0) for r in rows]
    n = sum(1 for r in rows if stat in r.get('add_average_stats', {})) or 1
    return tuple(round(f + a / n, 9) for f, a in zip(flat, avg)), tuple(round(f, 9) for f in flat)


(ENG_U, ARM_U), (ENG_R, ARM_R) = level_prices()

# option C of the first study (flat prices instead of percentages)
FLAT_POS = {
    'tank_petrol_electric_engine': 5.5, 'tank_cast_armor': 1.5, 'amphibious_drive': 4, 'auto_loader': 1.5, 'auto_loader2': 1.5,
    'basket': 2, 'frontal_engine': 1, 'secondary_turret_hmg': 2.5, 'secondary_turret_hmg_small': 3.5, 'secondary_turret_hmg_big': 2.5,
    'secondary_turret_small_cannon_small': 5.5, 'secondary_turret_small_cannon': 4, 'secondary_turret_small_cannon_big': 4,
    'secondary_cannon_support_cannon_small': 7.5, 'secondary_cannon_support_cannon': 5.5, 'secondary_cannon_support_cannon_big': 5.5}


def base_mods(flat=None):
    out = {}
    for n, m in MODS.items():
        out[n] = {
            'name': n, 'cat': m['category'], 'ic': float(m['add_stats'].get('build_cost_ic', 0) or 0),
            'mu': float(m['multiply_stats'].get('build_cost_ic', 0) or 0),
            'dis': float(m['dismantle_cost_ic'] or 0),
            'ent': [(e.get('module'), e.get('module_category'), float(e.get('convert_cost_ic', 0))) for e in m['can_convert_from']],
            'forbid': set(m['forbid_equipment_type']), 'exact': set(m['forbid_equipment_type_exact_match']),
            'allow': set(m['allow_equipment_type']), 'grant': m['allowed_module_categories'],
            'res': m['build_cost_resources'], 'file': m['file'], 'line': m['line']}
    if flat:
        for n, v in FLAT_POS.items():
            out[n]['ic'] = float(v)
            out[n]['mu'] = 0.0
        if flat == 'full':
            for n in ('tank_riveted_armor', 'compact_design'):
                out[n]['dis'] = 1.5
        if flat == 'all':
            for n in ('tank_riveted_armor', 'compact_design'):
                out[n]['mu'] = 0.0
    return out


TURRET_CATS = {m['category'] for m in MODS.values() if 'turret' in m['category'] and 'secondary' not in m['category']}
VARIANT_CATS = {c for c in TURRET_CATS if 'casemate' in c or 'opentop' in c}
TURRETED_CATS = TURRET_CATS - VARIANT_CATS
VARIANT_MODS = sorted((n for n, m in MODS.items() if m['category'] in VARIANT_CATS), key=lambda n: (MODS[n]['file'], MODS[n]['line']))

BASES = [n for n, c in CH.items() if not c['is_archetype'] and not c.get('role_of')]
REACH = [n for n in BASES if CH[n].get('unlocked_by') and n != 'land_cruiser_chassis_1']
ROLES = {}
for n, c in CH.items():
    if c.get('role_of') and not c['is_archetype']:
        ROLES.setdefault(c['role_of'], {})[tuple(c['type'])[-1]] = n


def types_of(base, role):
    return ['armor'] if role == 'plain' else ['armor', role]


def roles_of(base):
    return ['plain'] + sorted(ROLES.get(base, {}))


def C_of(base):
    return float(CH[base]['stats'].get('build_cost_ic', 0))


def legal(mods, base, slot, role, turret=None):
    """Module names legal in slot for this role (turret grants included)."""
    sl = CH[base]['slots'].get(slot)
    if not sl:
        return []
    allowed = set(sl['allowed'])
    if turret:
        allowed |= set(mods[turret]['grant'].get(slot, []))
    types = types_of(base, role)
    out = []
    for n, m in mods.items():
        if m['cat'] not in allowed:
            continue
        if m['forbid'] & set(types):
            continue
        if len(types) == 1 and types[0] in m['exact']:
            continue
        out.append(n)
    return out


def match(mods, new, old):
    cat = mods[old]['cat']
    last = None
    for mn, mc, cost in mods[new]['ent']:
        if mn == old:
            return cost
        if mc == cat:
            last = cost
    return last


def pairs():
    """(variant module, turreted category) -> reachable chassis where both can occur (variant legal on some role)."""
    mods = base_mods()
    out = {}
    for vm in VARIANT_MODS:
        for base in REACH:
            allowed = set(CH[base]['slots'].get('turret_type_slot', {}).get('allowed', []))
            if mods[vm]['cat'] not in allowed:
                continue
            if not any(vm in legal(mods, base, 'turret_type_slot', r) for r in roles_of(base)):
                continue
            for tc in sorted(allowed & TURRETED_CATS):
                out.setdefault((vm, tc), []).append(base)
    return out


PAIRS = pairs()


def discounts(s, mode='pair'):
    """d(variant module, source category) = floor1((2.2-s)*Cmin). mode 'module': one value per module (overall Cmin)."""
    out = {}
    cmin_mod = {}
    for (vm, tc), l in PAIRS.items():
        c = min(C_of(b) for b in l)
        cmin_mod[vm] = min(c, cmin_mod.get(vm, 1e9))
    for (vm, tc), l in PAIRS.items():
        c = min(C_of(b) for b in l) if mode == 'pair' else cmin_mod[vm]
        out[(vm, tc)] = math.floor((FEE - s) * c * 10 + 1e-9) / 10.0
    return out


def with_discounts(disc, flat=None, variant_to_variant=None):
    mods = base_mods(flat)
    if disc:
        for (vm, tc), d in disc.items():
            mods[vm]['ent'].append((None, tc, -d))
    if variant_to_variant:
        for (vm, vc), d in variant_to_variant.items():
            mods[vm]['ent'].append((None, vc, -d))
    return mods


# ------------------------------------------------------------ designs
def design(chassis, modules, ups=None, bonus=0.0):
    c = CH[chassis]
    base = c.get('role_of') or chassis
    role = 'plain' if len(c['type']) == 1 else c['type'][-1]
    return {'base': base, 'role': role, 'chassis': chassis, 'mods': {k: v for k, v in modules.items() if v and v != 'empty'},
            'ups': dict(ups or {}), 'bonus': bonus}


def mult(mods, d):
    return sum(mods[m]['mu'] for m in d['mods'].values()) + d['bonus']


def upg_ic(d):
    return ENG_U * d['ups'].get(UPS[0], 0) + ARM_U * d['ups'].get(UPS[1], 0)


def new_ic(mods, d):
    return (1 + mult(mods, d)) * (C_of(d['base']) + sum(mods[m]['ic'] for m in d['mods'].values()) + upg_ic(d))


def conv(mods, a, t, xbonus=0.0, parts=False):
    base = t['base']
    C = C_of(base)
    K = A = Dis = 0.0
    U = 0.0
    for slot in CH[base]['slots']:
        o, n = a['mods'].get(slot), t['mods'].get(slot)
        if o == n:
            if o:
                U += mods[o]['ic']
            continue
        if not o:
            A += mods[n]['ic']
        elif not n:
            Dis += mods[o]['dis']
        else:
            k = match(mods, n, o)
            if k is None:
                Dis += mods[o]['dis']
                A += mods[n]['ic']
            else:
                K += k
    for u, per in ((UPS[0], ENG_R), (UPS[1], ARM_R)):
        A += per * max(0, t['ups'].get(u, 0) - a['ups'].get(u, 0))
    B = C * max(0.0, FEE - xbonus)
    ms, mt = mult(mods, a), mult(mods, t)
    b1 = max(0.0, (1 + mt) * (K + B))
    b2 = max(0.0, (1 + mt) * A)
    b3 = max(0.0, Dis)
    b4 = max(0.0, mt - ms) * (1 + ms) * (C + U)
    tot = b1 + b2 + b3 + b4
    if parts:
        return {'total': tot, 'fee_bucket': b1, 'K': K, 'B': B, 'add': b2, 'dis': b3, 'sur': b4, 'Mt': mt, 'Ms': ms}
    return tot


def margin(mods, a, t, xbonus=0.0):
    return new_ic(mods, t) - new_ic(mods, a) - conv(mods, a, t, xbonus)


def resources(mods, d):
    base = d['base']
    res = dict(CH[d['chassis']]['resources'])
    for m in d['mods'].values():
        for k, v in mods[m]['res'].items():
            res[k] = res.get(k, 0) + v
    for u, lvl in d['ups'].items():
        th = DS['upgrades'][u]['resource_cost_thresholds_total']
        reached = [int(x) for x in th if int(x) <= lvl]
        if reached:
            for k, v in th[str(max(reached))].items():
                res[k] = res.get(k, 0) + v
    return {k: v for k, v in res.items() if v > 0}


def conv_resources(mods, a, t):
    cur = {}
    for slot in CH[t['base']]['slots']:
        o, n = a['mods'].get(slot), t['mods'].get(slot)
        if o == n or not n:
            continue
        if o and match(mods, n, o) is not None:
            continue
        for k, v in mods[n]['res'].items():
            cur[k] = cur.get(k, 0) + v
    for u in UPS:
        th = DS['upgrades'][u]['resource_cost_thresholds_total']

        def at(lvl):
            r = [int(x) for x in th if int(x) <= lvl]
            return th[str(max(r))] if r else {}
        hi, lo = at(t['ups'].get(u, 0)), at(a['ups'].get(u, 0))
        for k in hi:
            if hi[k] - lo.get(k, 0) > 0:
                cur[k] = cur.get(k, 0) + hi[k] - lo.get(k, 0)
    for k, v in resources(mods, t).items():
        cur[k] = max(cur.get(k, 0), v)      # MIN_LAND resource factor 1
    top = sorted(((k, int(v)) for k, v in cur.items() if int(v) > 0), key=lambda x: -x[1])[:5]
    return dict(top)


def top_res(r):
    return dict(sorted(((k, int(v)) for k, v in r.items() if int(v) > 0), key=lambda x: -x[1])[:5])


def limit_ok(mods, base, names):
    for lim in CH[base]['limits']:
        n = sum(1 for m in names if m and (lim.get('module') == m or lim.get('category') == mods[m]['cat']))
        if lim.get('op') == '<' and not n < lim['count']:
            return False
    return True


def problems(mods, d):
    out = []
    base, role = d['base'], d['role']
    tur = d['mods'].get('turret_type_slot')
    for slot, info in CH[base]['slots'].items():
        m = d['mods'].get(slot)
        if info['required'] and not m:
            out.append('empty ' + slot)
        if m:
            extra = []
            if tur:
                extra = mods[tur]['grant'].get(slot, [])
            if mods[m]['cat'] not in set(info['allowed']) | set(extra) or m not in legal(mods, base, slot, role, tur):
                out.append('%s illegal in %s' % (m, slot))
    for slot in d['mods']:
        if slot not in CH[base]['slots']:
            out.append('no slot ' + slot)
    if not limit_ok(mods, base, list(d['mods'].values())):
        out.append('count limit')
    if role != 'plain' and not any(role in mods[m]['allow'] for m in d['mods'].values()):
        out.append('no module allows ' + role)
    return out
