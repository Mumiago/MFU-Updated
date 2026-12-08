"""Build the tank designer dataset (read-only on the mod).
Usage: build_dataset.py --mod <mod root or snapshot folder> --out <dataset json>"""
import sys, os, re, json, glob, copy, argparse

CONV = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(CONV))
sys.path.insert(0, CONV)
import pdx

_ap = argparse.ArgumentParser(description=__doc__)
_ap.add_argument('--mod', required=True, help='mod root, or a folder that holds the same source folders')
_ap.add_argument('--out', required=True, help='dataset json to write')
_args = _ap.parse_args()
MOD = os.path.abspath(_args.mod)
EQ = os.path.join(MOD, 'common', 'units', 'equipment')
OUT = os.path.abspath(_args.out)

NON_STAT = {'year', 'priority', 'visual_level', 'abbreviation', 'derived_variant_name', 'picture', 'group_by',
            'interface_category', 'is_archetype', 'is_buildable', 'archetype', 'parent', 'module_slots'}


def rel(p):
    return os.path.relpath(p, MOD).replace('\\', '/')


def line_of(path, name, cache={}):
    if path not in cache:
        cache[path] = pdx.read_text(path).splitlines()
    pat = re.compile(r'^\s*' + re.escape(name) + r'\s*=\s*\{')
    for i, l in enumerate(cache[path], 1):
        if pat.match(l):
            return i
    return None


def num_pairs(block):
    return {k: v for k, v in pdx.pairs(block).items()} if isinstance(block, list) else {}


# ------------------------------------------------------------------ modules
modules = {}
for fn in ('00_tank_modules.txt', 'zzz_oak_alkett_modules.txt', 'zzz_oak_vickers_modules.txt'):
    path = os.path.join(EQ, 'modules', fn)
    if not os.path.exists(path):
        continue
    for k, _, v in pdx.parse_file(path):
        if k != 'equipment_modules':
            continue
        for name, _, body in v:
            if not isinstance(body, list) or name == 'limit':
                continue
            allowed = {}
            for b in pdx.get_all(body, 'allowed_module_categories'):
                for slot, _, cats in b:
                    allowed.setdefault(slot, []).extend(pdx.bare(cats))

            def lst(key):
                out = []
                for val in pdx.get_all(body, key):
                    out.extend(pdx.bare(val) if isinstance(val, list) else [val])
                return out

            modules[name] = {
                'name': name, 'file': rel(path), 'line': line_of(path, name),
                'category': pdx.get(body, 'category'),
                'add_stats': num_pairs(pdx.get(body, 'add_stats')),
                'multiply_stats': num_pairs(pdx.get(body, 'multiply_stats')),
                'add_average_stats': num_pairs(pdx.get(body, 'add_average_stats')),
                'build_cost_resources': num_pairs(pdx.get(body, 'build_cost_resources')),
                'can_convert_from': [pdx.pairs(c) for c in pdx.get_all(body, 'can_convert_from')],
                'convert_cost_resources': num_pairs(pdx.get(body, 'convert_cost_resources')),
                'dismantle_cost_ic': pdx.get(body, 'dismantle_cost_ic'),
                'xp_cost': pdx.get(body, 'xp_cost'),
                'forbid_equipment_type': lst('forbid_equipment_type'),
                'forbid_equipment_type_exact_match': lst('forbid_equipment_type_exact_match'),
                'allow_equipment_type': lst('allow_equipment_type'),
                'forbid_module_categories': lst('forbid_module_categories'),
                'allowed_module_categories': allowed,
                'parent': pdx.get(body, 'parent'),
            }

# ------------------------------------------------------------------ chassis
raw = {}
for fn in sorted(os.listdir(EQ)):
    path = os.path.join(EQ, fn)
    if not fn.endswith('.txt') or fn == 'x_tank_chassis.txt':
        continue
    for k, _, v in pdx.parse_file(path):
        if k != 'equipments':
            continue
        for name, _, body in v:
            if isinstance(body, list) and 'tank_chassis' in name or (isinstance(body, list) and name.startswith('land_cruiser_chassis')):
                if name in raw:
                    print('WARNING duplicate chassis definition', name, fn)
                raw[name] = (body, path)


def parse_slots(block, inherited):
    slots = {}
    for slot, _, v in block:
        if isinstance(v, list):
            slots[slot] = {'required': pdx.get(v, 'required') == 'yes',
                           'allowed': pdx.bare(pdx.get(v, 'allowed_module_categories', []))}
        elif v == 'inherit':
            slots[slot] = copy.deepcopy(inherited.get(slot, {'required': False, 'allowed': []}))
        else:
            slots[slot] = copy.deepcopy(slots.get(v, inherited.get(v, {'required': False, 'allowed': []})))
    return slots


def limit_key(d):
    return tuple((k, str(d[k])) for k in ('module', 'category') if k in d)


def parse_limits(body):
    out = []
    for b in pdx.get_all(body, 'module_count_limit'):
        d = {}
        for k, op, v in b:
            if k == 'count':
                d['op'], d['count'] = op, v
            elif k in ('module', 'category'):
                d[k] = v
        out.append(d)
    return out


chassis = {}


def resolve(name):
    if name in chassis:
        return chassis[name]
    body, path = raw[name]
    is_arch = pdx.get(body, 'is_archetype') == 'yes'
    arch_name = name if is_arch else pdx.get(body, 'archetype')
    parent = pdx.get(body, 'parent')
    if is_arch:
        rec = {'stats': {}, 'resources': {}, 'slots': {}, 'default_modules': {}, 'limits': [], 'upgrades': [], 'type': []}
    else:
        a = resolve(arch_name)
        rec = {k: copy.deepcopy(a[k]) for k in ('stats', 'resources', 'slots', 'default_modules', 'limits', 'upgrades', 'type')}
    rec.update({'name': name, 'archetype': arch_name, 'parent': parent, 'is_archetype': is_arch,
                'year': pdx.get(body, 'year'), 'file': rel(path), 'line': line_of(path, name), 'own_stats': [],
                'module_slots_inherit': pdx.get(body, 'module_slots') == 'inherit'})
    for k, _, v in body:
        if k in NON_STAT or isinstance(v, list):
            continue
        if isinstance(v, (int, float)):
            rec['stats'][k] = v
            rec['own_stats'].append(k)
    t = pdx.get(body, 'type')
    if t is not None:
        rec['type'] = pdx.bare(t) if isinstance(t, list) else [t]
    res = pdx.get(body, 'resources')
    if res is not None:
        rec['resources'] = num_pairs(res)
    up = pdx.get(body, 'upgrades')
    if up is not None:
        rec['upgrades'] = pdx.bare(up)
    ms = pdx.get(body, 'module_slots')
    if ms is not None:
        base_slots = rec['slots']
        if parent and parent in raw:
            base_slots = resolve(parent)['slots']
        if ms == 'inherit':
            rec['slots'] = copy.deepcopy(base_slots)
        else:
            rec['slots'] = parse_slots(ms, base_slots)
    dm = pdx.get(body, 'default_modules')
    if dm is not None:
        rec['default_modules'] = pdx.pairs(dm)
    for lim in parse_limits(body):
        rec['limits'] = [x for x in rec['limits'] if limit_key(x) != limit_key(lim)] + [lim]
    chassis[name] = rec
    return rec


for n in list(raw):
    resolve(n)

# ------------------------------------------------------------------ role duplicates
roles = {}
xpath = os.path.join(EQ, 'x_tank_chassis.txt')
for k, _, v in pdx.parse_file(xpath):
    if k != 'duplicate_archetypes':
        continue
    for rname, _, body in v:
        src = pdx.get(body, 'archetype')
        types = pdx.bare(pdx.get(body, 'type'))
        sets = {}
        for sk, _, sv in pdx.get(body, 'for_each', []):
            if sk == 'variant_name':
                continue
            if isinstance(sv, list) and pdx.get(sv, 'set') is not None:
                sets[sk] = pdx.get(sv, 'set')
        roles[rname] = {'source_archetype': src, 'type': types, 'for_each_set': sets,
                        'source_archetype_exists': src in chassis}
        if src not in chassis:
            continue
        for cname, c in list(chassis.items()):
            if c['archetype'] != src or c.get('role_of'):
                continue
            new = cname.replace(src, rname, 1)
            if new in chassis:
                continue
            r = copy.deepcopy(c)
            r['name'] = new
            r['archetype'] = rname
            r['type'] = types
            r['role_of'] = cname
            if r['parent']:
                r['parent'] = r['parent'].replace(src, rname, 1)
            if not c['is_archetype']:
                for sk, sv in sets.items():
                    r['stats'][sk] = sv
            chassis[new] = r

# ------------------------------------------------------------------ upgrades
upgrades = {}
upath = os.path.join(EQ, 'upgrades', 'land_upgrades.txt')
for k, _, v in pdx.parse_file(upath):
    if k != 'upgrades':
        continue
    for name, _, body in v:
        pct = {kk: vv for kk, _, vv in body if kk not in ('abbreviation', 'max_level', 'cost') and isinstance(vv, (int, float))}
        thresholds = {}
        for lvl, _, b in pdx.get(body, 'resource_cost_thresholds', []):
            thresholds[int(lvl)] = num_pairs(b)
        lv = {}
        for lvl, _, b in pdx.get(body, 'level_requirements', []):
            lv[int(lvl)] = pdx.pairs(b)
        upgrades[name] = {'name': name, 'line': line_of(upath, name), 'max_level': pdx.get(body, 'max_level'),
                          'percent_per_level': pct, 'add_stats_per_level': num_pairs(pdx.get(body, 'add_stats')),
                          'add_average_stats': num_pairs(pdx.get(body, 'add_average_stats')),
                          'resource_cost_thresholds_total': thresholds, 'level_requirements_active': lv}

# ------------------------------------------------------------------ technologies
techs = {}
for path in sorted(glob.glob(os.path.join(MOD, 'common', 'technologies', '*.txt'))):
    for k, _, v in pdx.parse_file(path):
        if k != 'technologies':
            continue
        for name, _, body in v:
            if not isinstance(body, list):
                continue
            mods, eqs = [], []
            for b in pdx.get_all(body, 'enable_equipment_modules'):
                mods += pdx.bare(b)
            for b in pdx.get_all(body, 'enable_equipments'):
                eqs += pdx.bare(b)
            mods = [m for m in mods if m in modules]
            eqs = [e for e in eqs if 'chassis' in str(e)]
            if not mods and not eqs:
                continue
            fo = pdx.get(body, 'folder')
            allow = pdx.get(body, 'allow')
            allow_b = pdx.get(body, 'allow_branch')
            techs[name] = {'name': name, 'file': os.path.basename(path), 'folder': pdx.get(fo, 'name') if fo else None,
                           'start_year': pdx.get(body, 'start_year'),
                           'allow': pdx.to_obj(allow) if allow else None,
                           'allow_branch': pdx.to_obj(allow_b) if allow_b else None,
                           'modules': mods, 'chassis': eqs}

for m in modules.values():
    m['unlocked_by'] = [{'tech': t['name'], 'file': t['file'], 'start_year': t['start_year']}
                        for t in techs.values() if m['name'] in t['modules']]
# special project unlocks
for path in sorted(glob.glob(os.path.join(MOD, 'common', 'special_projects', 'projects', '*.txt'))):
    for proj, _, body in pdx.parse_file(path):
        if not isinstance(body, list):
            continue
        po = pdx.get(body, 'project_output')
        if not isinstance(po, list):
            continue
        for b in pdx.get_all(po, 'enable_equipment_modules'):
            for m in pdx.bare(b):
                if m in modules:
                    modules[m].setdefault('unlocked_by_special_project', []).append(proj)

for c in chassis.values():
    c['unlocked_by'] = [{'tech': t['name'], 'file': t['file'], 'start_year': t['start_year']}
                        for t in techs.values() if c['name'] in t['chassis']]

# starting technologies per country (history set_technology blocks)
COUNTRY_FILES = {'GER': 'GER - Germany.txt', 'SOV': 'SOV - Soviet union.txt', 'USA': 'USA - USA.txt', 'ENG': 'ENG - Britain.txt'}
start_techs = {}
for tag, fn in COUNTRY_FILES.items():
    found = set()

    def walk(b):
        for k, _, v in b:
            if k == 'set_technology' and isinstance(v, list):
                for kk, _, vv in v:
                    if kk and vv == 1:
                        found.add(kk)
            elif isinstance(v, list):
                walk(v)
    walk(pdx.parse_file(os.path.join(MOD, 'history', 'countries', fn)))
    start_techs[tag] = sorted(found)

SHARED_TECH_FILES = ['Tank_modules.txt', 'electronic_mechanical_engineering.txt', 'support.txt', 'special_projects_tech.txt']
TREE_FILES = {'GER': ['NSB_GER_armor.txt', 'zzz_oak_alkett_hidden_techs.txt'],
              'SOV': ['NSB_SOV_armor.txt'],
              'USA': ['NSB_USA_armor.txt'],
              'ENG': ['NSB_UK_armor.txt', 'zzz_oak_vickers_hidden_techs.txt']}


def avail(tag, key, name):
    best = None
    for t in techs.values():
        if name not in t[key]:
            continue
        if t['file'] not in SHARED_TECH_FILES + TREE_FILES[tag]:
            continue
        if t['name'] in start_techs[tag]:
            y = 1936
        else:
            y = t['start_year']
        if y is None:
            continue
        y = max(y, 1936)
        if best is None or y < best:
            best = y
    return best


availability = {tag: {'modules': {m: avail(tag, 'modules', m) for m in modules},
                      'chassis': {c: avail(tag, 'chassis', c) for c in chassis}}
                for tag in COUNTRY_FILES}

# Chassis default_modules with no unlocking tech in a country's tree: treated as available (ASSUMED).
default_mods = {v for c in chassis.values() for v in c['default_modules'].values() if v in modules}
for tag in COUNTRY_FILES:
    missing = sorted(m for m in default_mods if availability[tag]['modules'].get(m) is None)
    availability[tag]['assumed_via_default_modules'] = missing
    for m in missing:
        availability[tag]['modules'][m] = 1936
    print('no unlock tech found for default modules', tag, missing)

# ------------------------------------------------------------------ designs
designs = []


def mod_value(v):
    if isinstance(v, list):
        return pdx.to_obj(v)
    return v


def add_design(src, file, name, ctype, mods, ups, countries, extra=None):
    d = {'source': src, 'file': file, 'name': name, 'type': ctype, 'countries': countries,
         'modules': {k: mod_value(v) for k, _, v in mods} if isinstance(mods, list) else {},
         'upgrades': {k: v for k, _, v in ups} if isinstance(ups, list) else {}}
    if extra:
        d.update(extra)
    designs.append(d)


for path in sorted(glob.glob(os.path.join(MOD, 'common', 'ai_equipment', '*_tank.txt'))):
    for gname, _, group in pdx.parse_file(path):
        if not isinstance(group, list):
            continue
        av = pdx.get(group, 'available_for')
        countries = pdx.bare(av) if av else []
        for dname, _, body in group:
            if not isinstance(body, list):
                continue
            tv = pdx.get(body, 'target_variant')
            if tv is None:
                continue
            add_design('ai_equipment', rel(path), '%s/%s' % (gname, dname), pdx.get(tv, 'type'), pdx.get(tv, 'modules', []),
                       pdx.get(tv, 'upgrades', []), countries, {'match_value': pdx.get(tv, 'match_value')})

TREE_TAG = {'NSB_GER_armor.txt': 'GER', 'NSB_SOV_armor.txt': 'SOV', 'NSB_USA_armor.txt': 'USA', 'NSB_UK_armor.txt': 'ENG'}
variant_dirs = [('history', os.path.join(MOD, 'history', 'countries')), ('history_units', os.path.join(MOD, 'history', 'units')),
                ('scripted_effects', os.path.join(MOD, 'common', 'scripted_effects')),
                ('technologies', os.path.join(MOD, 'common', 'technologies')),
                ('national_focus', os.path.join(MOD, 'common', 'national_focus')),
                ('decisions', os.path.join(MOD, 'common', 'decisions')), ('events', os.path.join(MOD, 'events'))]
variant_counts = {}
for src, d in variant_dirs:
    variant_counts[src] = 0
    for path in sorted(glob.glob(os.path.join(d, '**', '*.txt'), recursive=True)):
        txt = pdx.read_text(path)
        if 'create_equipment_variant' not in txt:
            continue
        base = os.path.basename(path)
        if src == 'history':
            countries = [base[:3]]
        elif src == 'technologies':
            countries = [TREE_TAG.get(base, base.split('_')[1] if base.startswith('NSB_') else base)]
        else:
            countries = []

        def walk(b, ctx):
            for k, _, v in b:
                if k == 'create_equipment_variant' and isinstance(v, list):
                    ctype = pdx.get(v, 'type')
                    if ctype and 'tank' in str(ctype) and 'chassis' in str(ctype):
                        variant_counts[src] += 1
                        add_design(src, rel(path), pdx.get(v, 'name'), ctype, pdx.get(v, 'modules', []),
                                   pdx.get(v, 'upgrades', []), countries, {'context': ctx})
                elif isinstance(v, list):
                    walk(v, ctx + '/' + str(k))
        walk(pdx.parse_file(path), '')


# ------------------------------------------------------------------ calculation
def calc(cname, mods, ups=None):
    """Stat rule (assumed, not verified in the executable):
    value = (chassis + sum add_stats + upgrade add_stats*lvl + averaged) * (1 + sum multiply_stats + upgrade percent*lvl).
    averaged (worked out from the executable, spec 13.9.3) = sum of upgrade add_average_stats*lvl divided by the number
    of upgrades in the design's list that carry that stat. The list is the chassis list, seeded at level 0, plus the
    design's own entries; level-0 entries count."""
    c = chassis[cname]
    ups = ups or {}
    add, mult = {}, {}
    res = dict(c['resources'])
    breakdown = {'chassis_ic': c['stats'].get('build_cost_ic', 0), 'module_add_ic': 0.0, 'upgrade_add_ic': 0.0,
                 'mult_ic': 0.0, 'per_module_ic': {}}
    for slot, m in mods.items():
        if not m or m == 'empty' or m not in modules:
            continue
        md = modules[m]
        for k, v in md['add_stats'].items():
            add[k] = add.get(k, 0) + v
        for k, v in md['multiply_stats'].items():
            mult[k] = mult.get(k, 0) + v
        for k, v in md['build_cost_resources'].items():
            res[k] = res.get(k, 0) + v
        breakdown['module_add_ic'] += md['add_stats'].get('build_cost_ic', 0)
        breakdown['mult_ic'] += md['multiply_stats'].get('build_cost_ic', 0)
        breakdown['per_module_ic'][slot] = [m, md['add_stats'].get('build_cost_ic', 0), md['multiply_stats'].get('build_cost_ic', 0)]
    for u, lvl in ups.items():
        if u not in upgrades or not isinstance(lvl, (int, float)):
            continue
        up = upgrades[u]
        for k, v in up['add_stats_per_level'].items():
            add[k] = add.get(k, 0) + v * lvl
        for k, v in up['percent_per_level'].items():
            mult[k] = mult.get(k, 0) + v * lvl
        breakdown['upgrade_add_ic'] += up['add_stats_per_level'].get('build_cost_ic', 0) * lvl
        reached = [t for t in up['resource_cost_thresholds_total'] if t <= lvl]
        if reached:
            for k, v in up['resource_cost_thresholds_total'][max(reached)].items():
                res[k] = res.get(k, 0) + v
    listed = dict.fromkeys(c['upgrades'], 0)
    listed.update(ups)
    avg_sum, avg_n = {}, {}
    for u, lvl in listed.items():
        if u not in upgrades or not isinstance(lvl, (int, float)):
            continue
        for k, v in upgrades[u]['add_average_stats'].items():
            avg_sum[k] = avg_sum.get(k, 0) + v * lvl
            avg_n[k] = avg_n.get(k, 0) + 1
    for k, v in avg_sum.items():
        add[k] = add.get(k, 0) + v / avg_n[k]
    if 'build_cost_ic' in avg_sum:
        breakdown['upgrade_add_ic'] += avg_sum['build_cost_ic'] / avg_n['build_cost_ic']
    out = {}
    for k in sorted(set(c['stats']) | set(add)):
        out[k] = round((c['stats'].get(k, 0) + add.get(k, 0)) * (1 + mult.get(k, 0)), 4)
    breakdown['mult_ic'] = round(breakdown['mult_ic'], 4)
    breakdown['upgrade_add_ic'] = round(breakdown['upgrade_add_ic'], 4)
    return out, {k: max(v, 0) for k, v in res.items()}, breakdown


def check(cname, mods, role_rule=True):
    c = chassis[cname]
    types = c['type']
    slots = c['slots']
    problems = []
    granted = {}
    for slot, m in mods.items():
        if m in modules:
            for s, cats in modules[m]['allowed_module_categories'].items():
                granted.setdefault(s, set()).update(cats)
    for slot, info in slots.items():
        m = mods.get(slot)
        if (not m or m == 'empty') and info['required']:
            problems.append('required slot %s empty' % slot)
    for slot, m in mods.items():
        if not m or m == 'empty':
            continue
        if not isinstance(m, str) or m not in modules:
            problems.append('unknown module %s in %s' % (m, slot))
            continue
        md = modules[m]
        if slot not in slots:
            problems.append('chassis has no slot %s (module %s)' % (slot, m))
            continue
        allowed = set(slots[slot]['allowed']) | granted.get(slot, set())
        if md['category'] not in allowed:
            problems.append('%s (%s) not allowed in %s' % (m, md['category'], slot))
        bad = [t for t in md['forbid_equipment_type'] if t in types]
        if bad:
            problems.append('%s forbidden on type %s' % (m, bad))
        for t in md['forbid_equipment_type_exact_match']:
            if types == [t]:
                problems.append('%s forbidden on exact type %s' % (m, t))
    for lim in c['limits']:
        n = 0
        for m in mods.values():
            if m in modules and (lim.get('module') == m or lim.get('category') == modules[m]['category']):
                n += 1
        if lim.get('op') == '<' and not (n < lim['count']):
            problems.append('count limit %s' % lim)
    if role_rule:
        for t in types:
            if t == 'armor':
                continue
            if not any(t in modules[m]['allow_equipment_type'] for m in mods.values() if m in modules):
                problems.append('no module allows role %s' % t)
    return problems


for d in designs:
    cname = d['type']
    if cname not in chassis:
        d['problems'] = ['unknown chassis']
        continue
    mods = d['modules']
    d['problems'] = check(cname, mods)
    st, res, br = calc(cname, mods, d['upgrades'])
    d['stats'], d['resources'], d['breakdown'] = st, res, br

dataset = {
    'meta': {
        'mod': 'MFU-Updated (HoO2-Updated has identical tank files per the coordinator)',
        'stat_rule': '(chassis + add_stats + upgrade add_stats*lvl) * (1 + multiply_stats + upgrade percent*lvl) - ASSUMED',
        'average_rule': 'the add part also holds sum(upgrade add_average_stats*lvl) / number of listed upgrades carrying '
                        'that stat (chassis list seeded at level 0) - worked out from the executable, spec 13.9.3',
        'role_rule': 'role chassis needs a module with allow_equipment_type = role - ASSUMED; checked against shipped designs',
        'resource_rule': 'chassis resources + build_cost_resources + highest reached upgrade threshold, floored at 0 - ASSUMED',
    },
    'modules': modules, 'chassis': chassis, 'role_archetypes': roles, 'upgrades': upgrades, 'techs': techs,
    'start_techs': start_techs, 'availability_by_country': availability, 'designs': designs,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(dataset, f, indent=1, ensure_ascii=False, default=list)

print('modules', len(modules), 'chassis', len(chassis), 'raw', len(raw), 'upgrades', len(upgrades), 'techs', len(techs), 'designs', len(designs))
print('variant counts', variant_counts)
print('ai designs', sum(1 for d in designs if d['source'] == 'ai_equipment'))
from collections import Counter
probs = Counter()
for d in designs:
    for p in d['problems']:
        probs[re.sub(r'\{.*\}', '{..}', p)] += 1
print('problem kinds:')
for p, n in probs.most_common(60):
    print('  ', n, p)
print('designs with problems', sum(1 for d in designs if d['problems']))
role_designs = [d for d in designs if d['type'] in chassis and len(chassis[d['type']]['type']) > 1]
print('role designs', len(role_designs), 'with role problem', sum(1 for d in role_designs if any('allows role' in p for p in d['problems'])))
print('json size', os.path.getsize(OUT))
