"""The 13 realistic turreted -> variant conversions of result_4.txt section 4, with the turret-discount route."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import eng as E  # noqa: E402
import special  # noqa: E402

M = 'medium_tank_chassis_'
PAIRS = [
    ('PzIII H>StuG HV2', M + '1940', 'Panzer III Ausf.H', 'anti_tank', 'tank_medium_casemate_turret_early', 'tank_high_velocity_cannon_2'),
    ('PzIII H>StuG HV3', M + '1940', 'Panzer III Ausf.H', 'anti_tank', 'tank_medium_casemate_turret_early', 'tank_high_velocity_cannon_3'),
    ('PzIII H>StuH how2', M + '1940', 'Panzer III Ausf.H', 'artillery', 'tank_medium_casemate_turret_early', 'tank_medium_howitzer_2'),
    ('PzIV>Jagdpanzer', M + '1946', 'Panzer IV', 'anti_tank', 'tank_medium_casemate_turret', 'tank_heavy_cannon'),
    ('Pz38t>Marder HV2', 'light_tank_chassis_1940', 'Panzer 38(t)', 'anti_tank', 'tank_light_opentop_turret', 'tank_high_velocity_cannon_2'),
    ('T-34>SU-85', M + '1941', 'T-34', 'anti_tank', 'tank_medium_casemate_turret', 'tank_heavy_cannon'),
    ('T-34>SU-100', M + '1941', 'T-34', 'anti_tank', 'tank_medium_casemate_turret', 'tank_heavy_cannon_2'),
    ('T-34>SU-122', M + '1941', 'T-34', 'artillery', 'tank_medium_casemate_turret', 'tank_heavy_howitzer'),
    ('KV-1>SU-152', 'heavy_tank_chassis_1940', 'KV-1', 'artillery', 'tank_heavy_casemate_turret', 'tank_heavy_howitzer'),
    ('M4>M36', M + '1942_b', 'M4 Sherman', 'anti_tank', 'tank_medium_opentop_turret', 'tank_heavy_cannon'),
    ('M3 Stuart>M8', 'light_tank_chassis_1939', 'M3 Stuart', 'artillery', 'tank_light_opentop_turret', 'tank_medium_howitzer'),
    ('Crusader>casemate HV2', M + '1940', 'Cruiser Mk.V Crusader', 'anti_tank', 'tank_medium_casemate_turret_early', 'tank_high_velocity_cannon_2'),
    ('Panther>Jagdpanther', M + '1943', 'Panzer V Panther', 'anti_tank', 'tank_medium_casemate_turret_late', 'tank_very_heavy_cannon'),
]

DES = {}
for d in E.DS['designs']:
    if d['source'] != 'ai_equipment':
        DES.setdefault((d['type'], d['name']), d)

SETS = [('today', None), ('s25', E.discounts(0.25)), ('s35', E.discounts(0.35)), ('s50', E.discounts(0.5))]
MODS = {k: E.with_discounts(v) for k, v in SETS}
base_m = MODS['today']


def donor_of(ch, name):
    d = DES[(ch, name)]
    return E.design(ch, d['modules'], d['upgrades'])


def variant_of(donor, role, turret, gun):
    base = donor['base']
    cn = E.ROLES[base][role]
    mods = dict(donor['mods'])
    mods['turret_type_slot'] = turret
    mods['main_armament_slot'] = gun
    dropped = []
    layer = special.NONE in base_m
    for s in list(mods):
        if s not in ('turret_type_slot', 'main_armament_slot') and mods[s] not in E.legal(base_m, base, s, role, turret):
            dropped.append(mods.pop(s))
            if layer and s.startswith('special_type_slot'):
                mods[s] = special.NONE      # with the fee layer a special slot is never left empty
    return E.design(cn, mods, donor['ups']), dropped


def fmt_res(r):
    ab = {'steel': 'St', 'tank_production': 'TP', 'tungsten': 'W', 'chromium': 'Cr', 'aluminium': 'Al', 'rubber': 'Ru'}
    order = ['steel', 'tank_production', 'tungsten', 'chromium', 'aluminium', 'rubber']
    return ' '.join('%s%d' % (ab.get(k, k), r[k]) for k in order if k in r)


def fd(ic):
    return ic / 1.85


def main():
    print('label | chassis C | old tank IC (days) res | new variant IC (days) res')
    recs = []
    for label, ch, name, role, tur, gun in PAIRS:
        a = donor_of(ch, name)
        t, dropped = variant_of(a, role, tur, gun)
        assert not E.problems(base_m, t), (label, E.problems(base_m, t))
        old = E.new_ic(base_m, a)
        new = E.new_ic(base_m, t)
        recs.append((label, a, t, old, new))
        print('%-22s C=%-5s turret %-38s old %.2f (%.1fd) [%s] | new %.2f (%.1fd) [%s] %s' % (
            label, E.C_of(ch), a['mods']['turret_type_slot'], old, fd(old), fmt_res(E.top_res(E.resources(base_m, a))), new, fd(new),
            fmt_res(E.top_res(E.resources(base_m, t))), ('dropped ' + str(dropped)) if dropped else ''))
    print()
    for key, disc in SETS:
        m = MODS[key]
        print('=== ', key)
        print('label | d | fee share | conv IC = fee + gun/other | %new | days conv/new | conv-line res | resource-days conv (new) | old+conv (% of new)')
        pcts = []
        for label, a, t, old, new in recs:
            p = E.conv(m, a, t, parts=True)
            tur_o, tur_n = a['mods']['turret_type_slot'], t['mods']['turret_type_slot']
            k = E.match(m, tur_n, tur_o)
            dd = -k if k is not None else 0
            C = E.C_of(a['base'])
            share = 2.2 - dd / C
            cr = E.conv_resources(m, a, t)
            pct = 100 * p['total'] / new
            pcts.append(pct)
            rd = {kk: round(v * fd(p['total'])) for kk, v in cr.items()}
            rdn = {kk: round(v * fd(new)) for kk, v in E.top_res(E.resources(base_m, t)).items()}
            print('%-22s d=%-5s share=%.2f conv %.2f (fee %.2f + rest %.2f) %.0f%% | %.1f/%.1f d | [%s] | [%s] ([%s]) | %.2f (%.0f%%)' % (
                label, dd, share, p['total'], p['fee_bucket'], p['total'] - p['fee_bucket'], pct, fd(p['total']), fd(new), fmt_res(cr),
                fmt_res(rd), fmt_res(rdn), old + p['total'], 100 * (old + p['total']) / new))
        print('range %%new: %.0f-%.0f' % (min(pcts), max(pcts)))

    print()
    print('=== uniform per-module discount (one number per module, from the module overall smallest chassis), s=.35')
    mu = E.with_discounts(E.discounts(0.35, mode='module'))
    for label, a, t, old, new in recs:
        c = E.conv(mu, a, t)
        print('%-22s conv %.2f %.0f%%' % (label, c, 100 * c / new))


def v2v():
    print()
    print('=== variant -> bigger gun variant (same chassis)')
    cases = [
        ('StuG HV2>StuG HV3', 0, 1, None, None),
        ('StuG HV2>StuH how2', 0, 2, None, None),
        ('SU-85>SU-100', 5, 6, None, None),
        ('SU-85>SU-122', 5, 7, None, None),
        ('StuG HV2>open-top HV3', 0, 1, 'tank_medium_opentop_turret_early', None),
        ('SU-85>open-top heavy cannon 2', 5, 6, 'tank_medium_opentop_turret', None),
    ]
    todays = MODS['today']
    for label, i, j, tur, gun in cases:
        _, ch, name, role, t0, g0 = PAIRS[i]
        a, _d = variant_of(donor_of(ch, name), role, t0, g0)
        _, ch2, name2, role2, t1, g1 = PAIRS[j]
        t, _d = variant_of(donor_of(ch2, name2), role2, tur or t1, g1)
        new = E.new_ic(todays, t)
        out = []
        for key in ('today', 's35'):
            c = E.conv(MODS[key], a, t)
            out.append('%s %.2f (%.0f%%)' % (key, c, 100 * c / new))
        # optional add-on: casemate <-> open top entries with the same d as the turreted entries
        d35 = E.discounts(0.35)
        vv = {}
        for (vm, tc), d in d35.items():
            cat = base_m[vm]['cat']
            size = vm.split('_')[1]
            for other in E.VARIANT_MODS:
                if other != vm and other.split('_')[1] == size and tc in ('tank_%s_turret_type' % size,):
                    vv[(vm, base_m[other]['cat'])] = d
        mv = E.with_discounts(d35, variant_to_variant=vv)
        c = E.conv(mv, a, t)
        out.append('s35+superstructure entries %.2f (%.0f%%)' % (c, 100 * c / new))
        print('%-30s new target %.2f | %s' % (label, new, ' | '.join(out)))

    print()
    print('=== tank -> tank and manned-turret role conversions (must be identical today and with discounts)')
    for i in (0, 5, 8, 9):
        _, ch, name, role, t0, g0 = PAIRS[i]
        a = donor_of(ch, name)
        b = donor_of(ch, name)
        gun_up = {0: 'tank_close_support_gun', 5: 'tank_medium_howitzer_2', 8: 'tank_heavy_cannon', 9: 'tank_high_velocity_cannon_3'}[i]
        b['mods']['main_armament_slot'] = gun_up
        legal = gun_up in E.legal(base_m, a['base'], 'main_armament_slot', 'plain', b['mods']['turret_type_slot'])
        print(name, '->', gun_up, 'legal' if legal else 'ILLEGAL', ['%s %.4f' % (k, E.conv(MODS[k], a, b)) for k in MODS], 'new', round(E.new_ic(base_m, b), 2))


if __name__ == '__main__':
    main()
    v2v()
