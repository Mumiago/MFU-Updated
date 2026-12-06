"""Special-part fee layer, calculator side (plan 2026-12-05, Task 1): fees, entries, None and fills."""
import copy
import os

NONE = 'tank_special_none'

LISTED = ('secondary_turret_hmg_small', 'secondary_turret_small_cannon_small', 'secondary_cannon_support_cannon_small',
          'secondary_turret_hmg', 'secondary_turret_small_cannon', 'secondary_cannon_support_cannon',
          'secondary_turret_hmg_big', 'secondary_turret_small_cannon_big', 'secondary_cannon_support_cannon_big',
          'basket', 'coaxial_autocannon', 'mechanical_charging', 'frontal_engine', 'compact_design', 'easy_maintenance',
          'austerity_powertrain')
AUDIT = ('additional_machine_guns', 'external_fuel_tank', 'improved_hatches', 'rubber_padded_track_assembly', 'smoke_launchers',
         'squeezebore_adaptor', 'wet_ammo_storage', 'auto_loader', 'auto_loader2')
FEE_PARTS = LISTED + AUDIT
# priced tank modules a refit dismantles at their own build price (amendment A2); dismantle_parts() derives the set by rule
DISMANTLE_PARTS = ('FC', 'armor_skirts', 'boiling_vessel', 'cupola', 'dozer_blade', 'early_cupola', 'extra_ammo_storage', 'flamethrower',
                   'improved_sights', 'rangefinder', 'spaced_armor', 'stabilizer', 'tank_phone', 'tank_radio_1', 'tank_radio_2',
                   'tank_radio_3', 'tank_rocket_launcher', 'tank_rocket_launcher_2')
DRIVE_KEYS = ('amphibious_drive_light', 'amphibious_drive_medium', 'amphibious_drive_heavy', 'amphibious_drive_super_heavy')
DRIVE_PRICE = {'amphibious_drive_light': 3.0, 'amphibious_drive_medium': 6.0,
               'amphibious_drive_heavy': 8.5, 'amphibious_drive_super_heavy': 8.5}
# categories that can share a special slot with a fee part (spec 9.3.2)
SHARED_CATS = ('tank_special_module', 'tank_cupola_module', 'tank_flamethrower', 'tank_rocket_module', 'tank_secondary_turret_small',
               'tank_secondary_turret', 'tank_secondary_turret_big', 'tank_semiautoloader_module', 'tank_autoloader_module')
LISTED_FEE = 100.0
AUDIT_FEE = 1.0
NONE_DISMANTLE = 1.0
CHASSIS_FILE = 'tank_chassis.txt'
LAND_CRUISER_PREFIX = 'lc_'


def is_drive(key):
    return key in DRIVE_KEYS or key == 'amphibious_drive'


def add_fee(key, mods=None, listed=LISTED_FEE, audit=AUDIT_FEE):
    """IC a refit pays to put this part into a slot, before the target design percent scales it."""
    if key in LISTED:
        return float(listed)
    if key in AUDIT:
        return float(audit)
    if key == NONE:
        return 0.0
    if mods is not None and key in mods:
        return float(mods[key]['ic'])
    if key in DRIVE_PRICE:
        return DRIVE_PRICE[key]
    raise KeyError('add_fee needs mods for an unlisted part: %s' % key)


def remove_fee(key, mods, listed=LISTED_FEE, audit=AUDIT_FEE):
    """IC a refit pays to take this part out of a slot."""
    if key in LISTED:
        return float(listed)
    if key in AUDIT:
        return float(audit)
    if key == NONE:
        return NONE_DISMANTLE
    if is_drive(key):
        if key in mods:
            return float(mods[key]['ic'])
        return DRIVE_PRICE[key]
    return float(mods[key]['dis'] or 0.0)


def entries_for(key, mods, listed=LISTED_FEE, audit=AUDIT_FEE):
    """The can_convert_from entries of one fee part, as (module, category, cost) like eng.base_mods()['ent'].
    mods must hold the build price ('ic') of every dismantle part; the drives are read when present."""
    if key not in FEE_PARTS:
        raise ValueError('not a fee part: %s' % key)
    add = add_fee(key, mods, listed, audit)
    out = [(None, cat, add) for cat in SHARED_CATS]
    out += [(other, None, add + remove_fee(other, mods, listed, audit)) for other in FEE_PARTS if other != key]
    out += [(d, None, add + remove_fee(d, mods)) for d in DRIVE_KEYS if d in mods]
    out += [(d, None, add + add_fee(d, mods)) for d in DISMANTLE_PARTS]
    out.append((NONE, None, add + NONE_DISMANTLE))
    return out


def none_record():
    return {'name': NONE, 'cat': 'tank_special_module', 'ic': 0.0, 'mu': 0.0, 'dis': NONE_DISMANTLE, 'ent': [], 'forbid': set(),
            'exact': set(), 'allow': set(), 'grant': {}, 'res': {}, 'file': '', 'line': 0}


def dismantle_parts(mods, E):
    """The priced parts of the special slots and the radio slot of the tank_chassis.txt hulls that are not fee parts, None or
    drives (land-cruiser categories left out), as a sorted list. Raises AssertionError when it differs from DISMANTLE_PARTS."""
    cats = set()
    for chassis in E.CH.values():
        if os.path.basename(chassis.get('file') or '') != CHASSIS_FILE:
            continue
        for slot, info in chassis['slots'].items():
            if slot.startswith('special_type_slot') or slot == 'radio_slot':
                cats |= set(info['allowed'])
    for m in mods.values():
        for slot, extra in m['grant'].items():
            if slot.startswith('special_type_slot'):
                cats |= set(extra)
    found = sorted(n for n, m in mods.items()
                   if m['cat'] in cats and not m['cat'].startswith(LAND_CRUISER_PREFIX) and (m['ic'] > 0 or m['mu'])
                   and n not in FEE_PARTS and n != NONE and not is_drive(n))
    want = sorted(DISMANTLE_PARTS)
    if found != want:
        raise AssertionError('dismantle parts by rule differ from DISMANTLE_PARTS: extra %s, missing %s'
                             % (sorted(set(found) - set(want)), sorted(set(want) - set(found))))
    return found


def model(mods, listed_fee=LISTED_FEE, audit_fee=AUDIT_FEE, E=None):
    """A copy of mods as the layer would leave it: None added, the 25 fee parts priced, and the 18 dismantle parts
    dismantled at their build price. With E the dismantle set is checked against the rule first."""
    out = copy.deepcopy(mods)
    for key in FEE_PARTS:
        if key not in out:
            raise KeyError('fee part missing from the module table: %s' % key)
    for key in DRIVE_KEYS:
        if key not in out:
            raise KeyError('drive part missing from the module table: %s' % key)
    for key in DISMANTLE_PARTS:
        if key not in out:
            raise KeyError('dismantle part missing from the module table: %s' % key)
    if E is not None:
        dismantle_parts(out, E)
    if NONE not in out:
        out[NONE] = none_record()
    out[NONE]['dis'] = NONE_DISMANTLE
    for key in DISMANTLE_PARTS:
        out[key]['dis'] = float(out[key]['ic'])
    for key in FEE_PARTS:
        out[key]['dis'] = remove_fee(key, out, listed_fee, audit_fee)
        out[key]['ent'] = entries_for(key, out, listed_fee, audit_fee)
        out[key]['addfee'] = add_fee(key, out, listed_fee, audit_fee)
    return out


def require_special(E):
    """Mark every special slot of the tank_chassis.txt hulls required."""
    for chassis in E.CH.values():
        if os.path.basename(chassis.get('file') or '') != CHASSIS_FILE:
            continue
        for slot, info in chassis['slots'].items():
            if slot.startswith('special_type_slot'):
                info['required'] = True


def special_slots(E, base):
    return sorted(s for s in E.CH[base]['slots'] if s.startswith('special_type_slot'))


def free_candidates(E, mods, design, slot):
    """Real parts a target slot may take without a fee, cheapest build price first."""
    base, role = design['base'], design['role']
    turret = design['mods'].get('turret_type_slot')
    names = [m for m in design['mods'].values() if m]
    out = []
    for n in E.legal(mods, base, slot, role, turret):
        m = mods[n]
        if n == NONE or n in FEE_PARTS or is_drive(n) or m['mu']:
            continue
        if m['allow'] and role not in m['allow']:
            continue
        if not E.limit_ok(mods, base, names + [n]):
            continue
        out.append(n)
    return sorted(out, key=lambda n: (mods[n]['ic'], n))


def fill(E, mods, design, side, none_in_targets=False):
    """A copy of design with every empty special slot filled, by side and by none_in_targets."""
    if side not in ('source', 'target'):
        raise ValueError('side must be source or target: %r' % (side,))
    out = copy.deepcopy(design)
    if NONE not in mods:
        return out
    for slot in special_slots(E, out['base']):
        if out['mods'].get(slot):
            continue
        if side == 'source' or none_in_targets:
            out['mods'][slot] = NONE
            continue
        cands = free_candidates(E, mods, out, slot)
        if not cands:
            raise LookupError('no free real part for %s in %s (role %s)' % (out['chassis'], slot, out['role']))
        out['mods'][slot] = cands[0]
    return out
