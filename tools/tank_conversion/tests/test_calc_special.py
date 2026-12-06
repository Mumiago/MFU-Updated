"""Task 1 of the special-part fee layer (plan 2026-12-05): None, the fees and the required special slots."""
import json
import os
import unittest
from pathlib import Path

import helpers
import tc_dataset
import tc_paths

CALC = str(tc_dataset.CALC_DIR).replace("\\", "/")
WORK = Path(tc_paths.BACKUP_ROOT) / "special_fees_2026-12-05"
BEFORE = WORK / "task1_before" / "q40_originals"
GOLDEN = WORK / "task1_golden"

# Independent copy of the plan's lists (2.3, 2.4, 2.5, 2.5.1): the tests do not read these from special.py.
LISTED = ("secondary_turret_hmg_small secondary_turret_small_cannon_small secondary_cannon_support_cannon_small secondary_turret_hmg "
          "secondary_turret_small_cannon secondary_cannon_support_cannon secondary_turret_hmg_big secondary_turret_small_cannon_big "
          "secondary_cannon_support_cannon_big basket coaxial_autocannon mechanical_charging frontal_engine compact_design "
          "easy_maintenance austerity_powertrain additional_machine_guns").split()
AUDIT = ("external_fuel_tank improved_hatches rubber_padded_track_assembly smoke_launchers squeezebore_adaptor wet_ammo_storage "
         "auto_loader auto_loader2").split()
DRIVES = {"amphibious_drive_light": 3.0, "amphibious_drive_medium": 6.0, "amphibious_drive_heavy": 8.5, "amphibious_drive_super_heavy": 8.5}
SHARED = {"tank_special_module", "tank_cupola_module", "tank_flamethrower", "tank_rocket_module", "tank_secondary_turret_small",
          "tank_secondary_turret", "tank_secondary_turret_big", "tank_semiautoloader_module", "tank_autoloader_module"}
NONE = "tank_special_none"


def need_file(case, path):
    case.assertTrue(Path(path).is_file(), "missing file: %s" % (path,))


PRELUDE_BASE = (
    "import special\n"
    "E.FEE = 1.0\n"
    "DRIVES = %r\n"
    "for _k, _p in DRIVES.items():\n"
    "    if _k not in E.MODS:\n"
    "        E.MODS[_k] = {'category': 'tank_amph_drive_' + _k[len('amphibious_drive_'):], 'add_stats': {'build_cost_ic': _p},\n"
    "                      'multiply_stats': {}, 'dismantle_cost_ic': _p, 'can_convert_from': [], 'forbid_equipment_type': [],\n"
    "                      'forbid_equipment_type_exact_match': ['armor'], 'allow_equipment_type': ['amphibious'],\n"
    "                      'allowed_module_categories': {}, 'build_cost_resources': {}, 'file': 'probe', 'line': 0}\n"
    "M0 = E.base_mods()\n"
    "M = special.model(M0)\n"
) % (DRIVES,)
PRELUDE = PRELUDE_BASE + "special.require_special(E)\n"

# one refit reading: same design percent on both sides, each part's own percent cancelled, medium 1940 hull
DIFF = (
    "BASE = 'medium_tank_chassis_1940'\n"
    "CORE = {'armor_type_slot': 'tank_welded_armor', 'engine_type_slot': 'tank_gasoline_engine', 'suspension_type_slot': 'tank_bogie_suspension'}\n"
    "def des(part, p):\n"
    "    mods = dict(CORE)\n"
    "    mods['special_type_slot_1'] = part\n"
    "    return E.design(BASE, mods, {}, p - sum(M[v]['mu'] for v in mods.values()))\n"
    "def diff(old, new, p=0.0):\n"
    "    a, t, t0 = des(old, p), des(new, p), des(old, p)\n"
    "    return E.conv(M, a, t) - E.conv(M, a, t0)\n"
)


def probe(body, ds=None):
    return helpers.eng_probe(PRELUDE + DIFF + body, ds or helpers.pristine_ds_path())


class TestSpecialModel(unittest.TestCase):
    """Constants, fees, entries, model, required flags, fills (interfaces of Task 1)."""

    @classmethod
    def setUpClass(cls):
        cls.ds = helpers.pristine_ds_path()

    def test_constants_match_the_plan(self):
        got = probe(
            "result = {'none': special.NONE, 'listed': list(special.LISTED), 'audit': list(special.AUDIT), 'drives': list(special.DRIVE_KEYS),\n"
            "          'shared': sorted(special.SHARED_CATS)}")
        self.assertEqual(got["none"], NONE)
        self.assertEqual(got["listed"], LISTED)
        self.assertEqual(got["audit"], AUDIT)
        self.assertEqual(got["drives"], list(DRIVES))
        self.assertEqual(got["shared"], sorted(SHARED))
        self.assertEqual((len(got["listed"]), len(got["audit"]), len(got["drives"]), len(got["shared"])), (17, 8, 4, 9))

    def test_fees(self):
        got = probe(
            "result = {'add': {k: special.add_fee(k) for k in special.LISTED + special.AUDIT},\n"
            "          'rem': {k: special.remove_fee(k, M) for k in special.LISTED + special.AUDIT},\n"
            "          'drive_rem': {k: special.remove_fee(k, M) for k in special.DRIVE_KEYS},\n"
            "          'drive_add': {k: special.add_fee(k, M) for k in special.DRIVE_KEYS},\n"
            "          'none': [special.add_fee(special.NONE), special.remove_fee(special.NONE, M)],\n"
            "          'cupola': [special.add_fee('cupola', M), special.remove_fee('cupola', M)]}")
        for k in LISTED:
            self.assertEqual((got["add"][k], got["rem"][k]), (100.0, 100.0), k)
        for k in AUDIT:
            self.assertEqual((got["add"][k], got["rem"][k]), (1.0, 1.0), k)
        self.assertEqual(got["drive_rem"], DRIVES)
        self.assertEqual(got["drive_add"], DRIVES)
        self.assertEqual(got["none"], [0.0, 0.0])
        self.assertEqual(got["cupola"], [1.5, 0.0])

    def test_entries_and_model(self):
        got = probe(
            "ent = {k: special.entries_for(k, M0) for k in special.FEE_PARTS}\n"
            "again = special.model(M)\n"
            "result = {'counts': sorted({len(v) for v in ent.values()}), 'total': sum(len(v) for v in ent.values()),\n"
            "          'coax_cats': sorted(c for m, c, k in ent['coaxial_autocannon'] if c), 'coax_cat_costs': sorted({k for m, c, k in ent['coaxial_autocannon'] if c}),\n"
            "          'smoke_exact': {m: k for m, c, k in ent['smoke_launchers'] if m and not c},\n"
            "          'model_ent_equal': all(M[k]['ent'] == ent[k] for k in special.FEE_PARTS),\n"
            "          'dis': {k: M[k]['dis'] for k in special.FEE_PARTS},\n"
            "          'orig_dis_compact': M0['compact_design']['dis'], 'orig_ent': sum(len(M0[k]['ent']) for k in special.FEE_PARTS),\n"
            "          'none': {k: (sorted(v) if isinstance(v, set) else v) for k, v in M[special.NONE].items()},\n"
            "          'none_in_orig': special.NONE in M0, 'again_equal': again == M, 'unlisted_untouched': M['cupola'] == M0['cupola'],\n"
            "          'bad_key': None}\n"
            "try:\n"
            "    special.entries_for('cupola', M0)\n"
            "except ValueError as exc:\n"
            "    result['bad_key'] = str(exc)")
        self.assertEqual(got["counts"], [37])
        self.assertEqual(got["total"], 925)
        self.assertEqual(got["coax_cats"], sorted(SHARED))
        self.assertEqual(got["coax_cat_costs"], [100.0])
        self.assertEqual(got["smoke_exact"]["coaxial_autocannon"], 101.0)
        self.assertEqual(got["smoke_exact"]["amphibious_drive_heavy"], 9.5)
        self.assertEqual(got["smoke_exact"]["external_fuel_tank"], 2.0)
        self.assertEqual(len(got["smoke_exact"]), 24 + 4)
        self.assertTrue(got["model_ent_equal"])
        for k in LISTED:
            self.assertEqual(got["dis"][k], 100.0, k)
        for k in AUDIT:
            self.assertEqual(got["dis"][k], 1.0, k)
        self.assertIn(got["orig_dis_compact"], (0.0, 1.5), "the pristine snapshot has no removal line for compact design; the live mod has 1.5")
        self.assertEqual(got["orig_ent"], 0)
        self.assertFalse(got["none_in_orig"])
        self.assertEqual(got["none"]["cat"], "tank_special_module")
        self.assertEqual((got["none"]["ic"], got["none"]["mu"], got["none"]["dis"], got["none"]["ent"]), (0.0, 0.0, 0.0, []))
        self.assertTrue(got["again_equal"])
        self.assertTrue(got["unlisted_untouched"])
        self.assertIn("cupola", got["bad_key"])

    def test_model_needs_every_fee_and_drive_part(self):
        got = probe(
            "missing = {}\n"
            "for key in special.FEE_PARTS + special.DRIVE_KEYS:\n"
            "    short = {k: v for k, v in M0.items() if k != key}\n"
            "    try:\n"
            "        special.model(short)\n"
            "        missing[key] = None\n"
            "    except KeyError as exc:\n"
            "        missing[key] = str(exc)\n"
            "result = missing")
        self.assertEqual(len(got), 25 + 4)
        for key, message in got.items():
            self.assertIsNotNone(message, "model accepted a table without %s" % key)
            self.assertIn(key, message)

    def test_required_flag_model(self):
        """require_special flags the special slots of tank_chassis.txt only; a filled design has no empty required slot."""
        got = helpers.eng_probe(
            PRELUDE_BASE +
            "before = {n: {s: i['required'] for s, i in c['slots'].items()} for n, c in E.CH.items()}\n"
            "files = {n: c['file'] for n, c in E.CH.items()}\n"
            "special.require_special(E)\n"
            "wrong = []\n"
            "for n, c in E.CH.items():\n"
            "    for s, i in c['slots'].items():\n"
            "        want = True if (s.startswith('special_type_slot') and files[n].endswith('/tank_chassis.txt')) else before[n][s]\n"
            "        if i['required'] != want:\n"
            "            wrong.append([n, s])\n"
            "empty_lines, filled_lines, checked, vanilla = [], [], 0, []\n"
            "for d in E.DS['designs']:\n"
            "    if d['source'] == 'ai_equipment':\n"
            "        continue\n"
            "    des_ = E.design(d['type'], d['modules'], d['upgrades'])\n"
            "    want = [s for s in special.special_slots(E, des_['base']) if not des_['mods'].get(s)]\n"
            "    have = sorted(p for p in E.problems(M, des_) if p.startswith('empty special_type_slot'))\n"
            "    filled = special.fill(E, M, des_, 'source')\n"
            "    after = [p for p in E.problems(M, filled) if p.startswith('empty special_type_slot')]\n"
            "    checked += 1\n"
            "    if have != sorted('empty ' + s for s in want):\n"
            "        empty_lines.append([d['name'], have, want])\n"
            "    if after:\n"
            "        filled_lines.append([d['name'], after])\n"
            "result = {'wrong': wrong, 'empty': empty_lines, 'filled': filled_lines, 'checked': checked,\n"
            "          'vanilla_flags': sorted({i['required'] for n, c in E.CH.items() if c['file'].endswith('vanilla_chassis.txt') for s, i in c['slots'].items() if s.startswith('special')}),\n"
            "          'radio_flags': sorted({i['required'] for n, c in E.CH.items() for s, i in c['slots'].items() if s == 'radio_slot'}),\n"
            "          'special_true': sum(1 for n, c in E.CH.items() if c['file'].endswith('/tank_chassis.txt') for s, i in c['slots'].items() if s.startswith('special') and i['required']),\n"
            "          'special_before_true': sum(1 for n in before for s, v in before[n].items() if s.startswith('special') and v)}",
            self.ds)
        self.assertEqual(got["special_before_true"], 0)
        self.assertEqual(got["wrong"], [])
        self.assertEqual(got["empty"], [])
        self.assertEqual(got["filled"], [])
        self.assertEqual(got["checked"], 231)
        self.assertEqual(got["vanilla_flags"], [False])
        self.assertTrue(got["special_true"] > 1000)

    def test_fill_sides(self):
        got = probe(
            "base = 'medium_tank_chassis_1940'\n"
            "d = E.design(base, {'armor_type_slot': 'tank_welded_armor', 'engine_type_slot': 'tank_gasoline_engine', 'suspension_type_slot': 'tank_bogie_suspension',\n"
            "                    'special_type_slot_2': 'coaxial_autocannon'}, {}, 0.0)\n"
            "src = special.fill(E, M, d, 'source')\n"
            "tgt_on = special.fill(E, M, d, 'target', none_in_targets=True)\n"
            "tgt_off = special.fill(E, M, d, 'target')\n"
            "plain = special.fill(E, M0, d, 'target')\n"
            "free = [tgt_off['mods'][s] for s in ('special_type_slot_1', 'special_type_slot_3')]\n"
            "result = {'src': src['mods'], 'on': tgt_on['mods'], 'off': tgt_off['mods'], 'orig_untouched': 'special_type_slot_1' not in d['mods'],\n"
            "          'no_layer': plain['mods'] == d['mods'], 'free': free,\n"
            "          'free_mu': [M[x]['mu'] for x in free], 'free_fee': [x in special.FEE_PARTS for x in free],\n"
            "          'free_problems': [p for p in E.problems(M, tgt_off) if 'special' in p], 'limit_ok': E.limit_ok(M, base, list(tgt_off['mods'].values()))}")
        for s in ("special_type_slot_1", "special_type_slot_3"):
            self.assertEqual(got["src"][s], NONE)
            self.assertEqual(got["on"][s], NONE)
        self.assertEqual(got["src"]["special_type_slot_2"], "coaxial_autocannon")
        self.assertEqual(got["off"]["special_type_slot_2"], "coaxial_autocannon")
        self.assertTrue(got["orig_untouched"])
        self.assertTrue(got["no_layer"])
        self.assertEqual(len(set(got["free"])), 2)
        self.assertEqual(got["free_mu"], [0, 0])
        self.assertEqual(got["free_fee"], [False, False])
        self.assertNotIn(NONE, got["off"].values())
        self.assertEqual(got["free_problems"], [])
        self.assertTrue(got["limit_ok"])


class TestPrices(unittest.TestCase):
    """T1.2 to T1.5: what a refit pays for one special-slot change."""

    @classmethod
    def setUpClass(cls):
        cls.ds = helpers.pristine_ds_path()

    def test_price_table(self):
        """T1.2: medium_tank_chassis_1940, fee 1.0, welded armor, gasoline engine, bogie suspension, design percent 0."""
        rows = [(NONE, "coaxial_autocannon", 100.0), ("mechanical_charging", "coaxial_autocannon", 200.0),
                ("coaxial_autocannon", "smoke_launchers", 101.0), ("smoke_launchers", "improved_hatches", 2.0),
                (NONE, "smoke_launchers", 1.0), ("cupola", "coaxial_autocannon", 100.0), ("coaxial_autocannon", "cupola", 101.5)]
        got = probe("result = [diff(o, n) for o, n, want in %r]\n"
                    "result.append(sum(M[v]['mu'] for v in CORE.values()))" % (rows,))
        self.assertEqual(got[-1], 0.0, "the base design must sit at design percent exactly 0")
        for (old, new, want), have in zip(rows, got):
            self.assertAlmostEqual(have, want, places=9, msg="%s -> %s" % (old, new))

    def test_entry_matrix_exact(self):
        """T1.3: eng.match equals add(new) + remove(old) for every pair; a drive as new part has no entry."""
        fee = {k: 100.0 for k in LISTED}
        fee.update({k: 1.0 for k in AUDIT})
        got = probe(
            "fee = %r\n"
            "drives = %r\n"
            "olds = list(fee) + list(drives) + [special.NONE]\n"
            "bad, checked = [], 0\n"
            "for new in fee:\n"
            "    for old in olds:\n"
            "        if old == new:\n"
            "            continue\n"
            "        want = fee[new] + fee.get(old, drives.get(old, 0.0))\n"
            "        have = E.match(M, new, old)\n"
            "        checked += 1\n"
            "        if have is None or abs(have - want) > 1e-9:\n"
            "            bad.append([new, old, have, want])\n"
            "            break\n"
            "    if bad:\n"
            "        break\n"
            "drive_hits = [[d, old, E.match(M, d, old)] for d in drives for old in olds if old != d and E.match(M, d, old) is not None]\n"
            "result = {'bad': bad, 'checked': checked, 'drive_hits': drive_hits}" % (fee, DRIVES))
        self.assertEqual(got["bad"], [])
        self.assertEqual(got["checked"], 25 * (25 + 4 + 1) - 25)
        self.assertEqual(got["drive_hits"], [])

    def test_price_matrix_zero_percent(self):
        """T1.4: price difference for the 11 zero-percent parts and the 4 drives against every old part."""
        fee = {k: 100.0 for k in LISTED}
        fee.update({k: 1.0 for k in AUDIT})
        got = probe(
            "fee = %r\n"
            "drives = %r\n"
            "zero = [k for k in fee if M[k]['mu'] == 0]\n"
            "olds = list(fee) + list(drives) + [special.NONE]\n"
            "bad, checked = [], 0\n"
            "for new in zero:\n"
            "    for old in olds:\n"
            "        if old == new:\n"
            "            continue\n"
            "        want = fee[new] + fee.get(old, drives.get(old, 0.0))\n"
            "        have = diff(old, new)\n"
            "        checked += 1\n"
            "        if abs(have - want) > 1e-9:\n"
            "            bad.append([new, old, have, want])\n"
            "for new in drives:\n"
            "    for old in olds:\n"
            "        if old == new:\n"
            "            continue\n"
            "        want = fee.get(old, drives.get(old, 0.0)) + drives[new]\n"
            "        have = diff(old, new)\n"
            "        checked += 1\n"
            "        if abs(have - want) > 1e-9:\n"
            "            bad.append([new, old, have, want])\n"
            "result = {'bad': bad[:10], 'nbad': len(bad), 'checked': checked, 'zero': sorted(zero)}" % (fee, DRIVES))
        self.assertEqual(len(got["zero"]), 11)
        self.assertEqual(got["nbad"], 0, got["bad"])
        self.assertEqual(got["checked"], 11 * 29 + 4 * 29)   # (11 zero-percent parts + 4 drives) x (25 parts + 4 drives + None, minus the same part)

    def test_percent_sweep(self):
        """T1.5: design percent -35 to +34 on both designs; 1e-9 at five percents, 1e-6 at the rest."""
        got = probe(
            "rows = {}\n"
            "for pc in range(-35, 35):\n"
            "    p = pc / 100.0\n"
            "    rows[pc] = {'none_to_listed': diff(special.NONE, 'coaxial_autocannon', p),\n"
            "                'listed_to_none': diff('coaxial_autocannon', special.NONE, p),\n"
            "                'listed_to_listed': diff('mechanical_charging', 'coaxial_autocannon', p),\n"
            "                'listed_to_audit': diff('coaxial_autocannon', 'smoke_launchers', p),\n"
            "                'listed_to_unlisted': diff('coaxial_autocannon', 'cupola', p)}\n"
            "result = {str(k): v for k, v in rows.items()}")
        self.assertEqual(len(got), 70)
        for pc in range(-35, 35):
            p = pc / 100.0
            r = got[str(pc)]
            tol = 9 if pc in (-35, -13, 0, 22, 34) else 6
            want = {"none_to_listed": (1 + p) * 100.0, "listed_to_none": 100.0, "listed_to_listed": (1 + p) * 200.0,
                    "listed_to_audit": (1 + p) * 101.0, "listed_to_unlisted": 100.0 + (1 + p) * 1.5}
            for key, w in want.items():
                self.assertAlmostEqual(r[key], w, places=tol, msg="%s at %d%%" % (key, pc))
        self.assertAlmostEqual(got["-13"]["listed_to_listed"], 174.0, places=9)
        self.assertAlmostEqual(got["-35"]["listed_to_listed"], 130.0, places=9)
        self.assertAlmostEqual(got["-13"]["listed_to_unlisted"], 101.305, places=9)

    def test_new_build_unchanged(self):
        """T1.6: new-build price and resources of the 231 premade designs do not move when None fills empty slots."""
        got = probe(
            "worst, worst_res, n, bad_res = 0.0, 0.0, 0, []\n"
            "for d in E.DS['designs']:\n"
            "    if d['source'] == 'ai_equipment':\n"
            "        continue\n"
            "    des_ = E.design(d['type'], d['modules'], d['upgrades'])\n"
            "    filled = special.fill(E, M, des_, 'source')\n"
            "    worst = max(worst, abs(E.new_ic(M0, des_) - E.new_ic(M, filled)))\n"
            "    if E.resources(M0, des_) != E.resources(M, filled):\n"
            "        bad_res.append(d['name'])\n"
            "    n += 1\n"
            "result = {'n': n, 'worst': worst, 'bad_res': bad_res}")
        self.assertEqual(got["n"], 231)
        self.assertLess(got["worst"], 1e-9)
        self.assertEqual(got["bad_res"], [])


class TestSearch(unittest.TestCase):
    """T1.7, T1.8.2: the promoted search with the layer rule."""

    @classmethod
    def setUpClass(cls):
        cls.ds = helpers.pristine_ds_path()

    NEUTRAL_PAIRS = [("light_tank_chassis_1934", "plain", "plain"), ("light_tank_chassis_1934", "plain", "anti_tank"),
                     ("light_tank_chassis_1934", "amphibious", "plain"), ("light_tank_chassis_1934", "plain", "flame"),
                     ("amphibious_tank_chassis_1", "plain", "plain"), ("medium_tank_chassis_1936", "anti_air", "artillery"),
                     ("medium_tank_chassis_1936", "plain", "amphibious")]

    def test_search_requires_the_switch(self):
        got = helpers.eng_probe(
            "import search_dis as S\n"
            "M0 = E.base_mods()\n"
            "try:\n"
            "    S.Prep(M0, 'light_tank_chassis_1934', 'plain', 'plain')\n"
            "    result = 'no error'\n"
            "except TypeError as exc:\n"
            "    result = str(exc)\n", self.ds)
        self.assertIn("none_in_targets", got)

    def test_search_neutral_without_none(self):
        """T1.7: with no None in mods the promoted search equals task1_before, for both switch settings."""
        old = BEFORE / "search_dis.py"
        need_file(self, old)
        got = helpers.eng_probe(
            "import importlib.util\n"
            "import search_dis as NEW\n"       # first: the old file puts its own folder, which holds an older search_dis, on sys.path
            "def load(name, path):\n"
            "    spec = importlib.util.spec_from_file_location(name, path)\n"
            "    mod = importlib.util.module_from_spec(spec)\n"
            "    spec.loader.exec_module(mod)\n"
            "    return mod\n"
            "OLD = load('search_dis_before', %r)\n"
            "M0 = E.base_mods()\n"
            "CASES = [(0.0, 0.0), (-0.35, 0.30), (-0.14, 0.34), (-0.275, 0.10)]\n"
            "rows = []\n"
            "for base, ra, rt in %r:\n"
            "    p_old = OLD.Prep(M0, base, ra, rt)\n"
            "    preps = {on: NEW.Prep(M0, base, ra, rt, none_in_targets=on) for on in (True, False)}\n"
            "    for ba, bt in CASES:\n"
            "        r0 = OLD.maximise(p_old, ba, bt, xbonus=0.0)\n"
            "        for on, p in preps.items():\n"
            "            r1 = NEW.maximise(p, ba, bt, xbonus=0.0)\n"
            "            same = (r0 is None and r1 is None) or (r0 is not None and r1 is not None and r0[0] == r1[0] and r0[1] == r1[1] and r0[2] == r1[2])\n"
            "            rows.append([base, ra, rt, ba, bt, on, same, None if r0 is None else r0[0]])\n"
            "result = rows" % (str(old).replace("\\", "/"), self.NEUTRAL_PAIRS), self.ds)
        self.assertEqual(len(got), len(self.NEUTRAL_PAIRS) * 4 * 2)
        self.assertEqual([r for r in got if not r[6]], [])
        self.assertTrue(any(r[7] is not None for r in got))
        self.assertEqual(len({(r[0], r[1], r[2]) for r in got}), len(self.NEUTRAL_PAIRS))

    def test_search_fills_slots(self):
        """T1.7: switch off, no target holds None or an empty special slot; the source holds None where empty."""
        got = helpers.eng_probe(
            PRELUDE +
            "import search_dis as S\n"
            "rows = []\n"
            "for base, ra, rt in %r:\n"
            "    P = S.Prep(M, base, ra, rt, none_in_targets=False)\n"
            "    for ba, bt in [(0.0, 0.0), (-0.35, 0.30), (-0.275, 0.10)]:\n"
            "        r = S.maximise(P, ba, bt, xbonus=0.0)\n"
            "        if r is None:\n"
            "            continue\n"
            "        bound, a, t = r\n"
            "        slots = special.special_slots(E, base)\n"
            "        rows.append([base, ra, rt, [s for s in slots if not t['mods'].get(s)], [s for s in slots if not a['mods'].get(s)],\n"
            "                     special.NONE in t['mods'].values()])\n"
            "result = rows" % (self.NEUTRAL_PAIRS[:5],), self.ds)
        self.assertTrue(got)
        for base, ra, rt, empty_t, empty_a, none_t in got:
            self.assertEqual(empty_t, [], (base, ra, rt))
            self.assertEqual(empty_a, [], (base, ra, rt))
            self.assertFalse(none_t, (base, ra, rt))

    def test_rebuild_raises_when_the_stand_in_has_no_free_part(self):
        got = helpers.eng_probe(
            PRELUDE +
            "import search_dis as S\n"
            "base = 'light_tank_chassis_1934'\n"
            "P = S.Prep(M, base, 'plain', 'plain', none_in_targets=True, changed_only=True)\n"
            "seen = []\n"
            "real = S.rebuild\n"
            "def spy(prep, arg, ba, bt, upg_cap, none_in_targets=False):\n"
            "    seen.append((prep, arg, ba, bt, upg_cap))\n"
            "    return real(prep, arg, ba, bt, upg_cap, none_in_targets)\n"
            "S.rebuild = spy\n"
            "S.maximise(P, -0.35, 0.30, xbonus=0.0)\n"
            "S.rebuild = real\n"
            "prep, arg, ba, bt, cap = seen[0]\n"
            "arg = arg[:4] + (((S.FREE_CHANGE, 0, 0, 1),), 0) + arg[6:]\n"
            "a, t = S.rebuild(prep, arg, ba, bt, cap, True)\n"
            "first = special.special_slots(E, base)[0]\n"
            "result = {'stand_in': t['mods'].get(first), 'source': a['mods'].get(first), 'error': None}\n"
            "special.free_candidates = lambda E_, mods, design, slot: []\n"
            "try:\n"
            "    S.rebuild(prep, arg, ba, bt, cap, True)\n"
            "except LookupError as exc:\n"
            "    result['error'] = str(exc)\n", self.ds)
        self.assertNotIn(got["stand_in"], (None, NONE), "with a free part the stand-in slot holds a real part")
        self.assertEqual(got["source"], NONE)
        self.assertIsNotNone(got["error"], "an empty candidate list must raise, not skip the stand-in")
        self.assertIn("no free real part", got["error"])

    BOUND_HULLS = ("light_tank_chassis_1934", "amphibious_tank_chassis_1")
    COMPANY = [("SPR", -0.35, 0.30), ("USA", -0.14, 0.34), ("SOV", -0.275, 0.10), ("FRA", -0.10, 0.22), ("GER", -0.13, 0.18),
               ("ENG", -0.11, 0.10)]

    def bound_rows(self, hulls, company):
        return helpers.eng_probe(
            PRELUDE +
            "import search_dis as S\n"
            "rows = []\n"
            "for base in %r:\n"
            "    for ra in E.roles_of(base):\n"
            "        for rt in E.roles_of(base):\n"
            "            P = S.Prep(M, base, ra, rt, none_in_targets=True)\n"
            "            if not P.ok:\n"
            "                continue\n"
            "            for label, ba, bt in %r:\n"
            "                for on in (True, False):\n"
            "                    r = S.maximise(P, ba, bt, xbonus=0.0, none_in_targets=on)\n"
            "                    if r is None:\n"
            "                        continue\n"
            "                    bound, a, t = r\n"
            "                    ex = E.margin(M, a, t, xbonus=0.0)\n"
            "                    bad = [p for p in E.problems(M, a) + E.problems(M, t) if p.startswith('empty special')]\n"
            "                    rows.append([base, ra, rt, label, on, bound, ex, bad])\n"
            "result = rows\n" % (hulls, company), self.ds)

    def test_search_bound_covers_margin(self):
        """T1.8.2: the bound covers the exact margin of the rebuilt pair; runs more than 1e-6 above it are listed as unresolved."""
        rows = self.bound_rows(self.BOUND_HULLS, self.COMPANY)
        self.assertGreater(len(rows), 100)
        under = [r for r in rows if r[5] < r[6] - 1e-9]
        self.assertEqual(under, [], "bound below the exact margin: the search could miss a printing pair")
        self.assertEqual([r for r in rows if r[7]], [])
        loose = [r for r in rows if r[5] - r[6] > 1e-6]
        print("\ntest_search_bound_covers_margin: %d runs, %d loose (bound above margin by more than 1e-6)" % (len(rows), len(loose)))
        for r in loose[:20]:
            print("   unresolved:", r)

    def test_search_bound_negative_target_percent(self):
        """A negative target percent scales a swap's removal fee: the search must stay an upper bound."""
        rows = self.bound_rows(("light_tank_chassis_1934",), [("T-30", 0.10, -0.30), ("T-45", 0.0, -0.45), ("NOGAP", 0.0, 0.0)])
        self.assertGreater(len(rows), 20)
        self.assertEqual([r for r in rows if r[5] < r[6] - 1e-9], [])

    def test_identical_and_changed_split_the_search(self):
        """The identical and changed-only searches split the unrestricted one; the changed pair differs in some special slot."""
        got = helpers.eng_probe(
            PRELUDE +
            "import search_dis as S\n"
            "rows = []\n"
            "for base, ra, rt in %r:\n"
            "    Pa = S.Prep(M, base, ra, rt, none_in_targets=True)\n"
            "    Pi = S.Prep(M, base, ra, rt, none_in_targets=True, identical_specials=True)\n"
            "    Pc = S.Prep(M, base, ra, rt, none_in_targets=True, changed_only=True)\n"
            "    slots = special.special_slots(E, base)\n"
            "    for label, ba, bt in %r:\n"
            "        ra_, ri, rc = (S.maximise(P, ba, bt, xbonus=0.0) if P.ok else None for P in (Pa, Pi, Pc))\n"
            "        bounds = [r[0] for r in (ri, rc) if r is not None]\n"
            "        diff_i = None if ri is None else [s for s in slots if ri[1]['mods'].get(s) != ri[2]['mods'].get(s)]\n"
            "        diff_c = None if rc is None else [s for s in slots if rc[1]['mods'].get(s) != rc[2]['mods'].get(s)]\n"
            "        rows.append([base, ra, rt, label, None if ra_ is None else ra_[0], max(bounds) if bounds else None, diff_i, diff_c])\n"
            "result = rows" % ([("light_tank_chassis_1934", "plain", "plain"), ("light_tank_chassis_1934", "plain", "anti_tank"),
                                ("light_tank_chassis_1934", "anti_air", "plain"), ("amphibious_tank_chassis_1", "plain", "plain")], self.COMPANY[:3]),
            self.ds)
        self.assertEqual(len(got), 12)
        for base, ra, rt, label, best_all, best_split, diff_i, diff_c in got:
            self.assertIsNotNone(best_all, (base, ra, rt, label))
            self.assertAlmostEqual(best_all, best_split, places=9, msg=(base, ra, rt, label))
            if diff_i is not None:
                self.assertEqual(diff_i, [], (base, ra, rt, label, "floor pair must have identical special slots"))
            if diff_c is not None:
                self.assertNotEqual(diff_c, [], (base, ra, rt, label, "changed pair must differ in some special slot"))

    def test_search_matches_brute_force_on_two_slot_hull(self):
        """On a two-special-slot hull the search equals a brute force over a short candidate list of special-slot assignments."""
        got = helpers.eng_probe(
            PRELUDE +
            "import itertools\n"
            "import search_dis as S\n"
            "base, ra, rt = 'light_tank_chassis_1934', 'plain', 'plain'\n"
            "slots = special.special_slots(E, base)\n"
            "assert len(slots) == 2, slots\n"
            "free = sorted((n for n in E.legal(M, base, slots[0], 'plain') if n not in special.FEE_PARTS and not M[n]['mu']\n"
            "               and M[n]['ic'] > 0 and not special.is_drive(n)), key=lambda n: (-M[n]['ic'], n))[:2]\n"
            "drive = [n for n in sorted(special.DRIVE_KEYS) if n in E.legal(M, base, slots[0], 'plain')][:1]\n"
            "def brute(res, only_changed):\n"
            "    a, t = res[1], res[2]\n"
            "    cand = sorted({special.NONE} | set(free) | set(drive) | {a['mods'][s] for s in slots} | {t['mods'][s] for s in slots})\n"
            "    def valid(src):\n"
            "        rest = {s: v for s, v in src['mods'].items() if s not in slots}\n"
            "        out = []\n"
            "        for x in itertools.product(cand, repeat=len(slots)):\n"
            "            d = dict(rest)\n"
            "            d.update(zip(slots, x))\n"
            "            des_ = E.design(src['chassis'], d, src['ups'], src['bonus'])\n"
            "            if not E.problems(M, des_):\n"
            "                out.append((x, des_))\n"
            "        return out\n"
            "    best = None\n"
            "    for xa, da in valid(a):\n"
            "        for xt, dt in valid(t):\n"
            "            if only_changed and xa == xt:\n"
            "                continue\n"
            "            m = E.margin(M, da, dt, xbonus=0.0)\n"
            "            best = m if best is None else max(best, m)\n"
            "    return best, len(cand)\n"
            "rows = []\n"
            "for label, ba, bt in [('SPR', -0.35, 0.30), ('SOV', -0.275, 0.10), ('T-30', 0.10, -0.30)]:\n"
            "    r_all = S.maximise(S.Prep(M, base, ra, rt, none_in_targets=True), ba, bt, xbonus=0.0)\n"
            "    r_chg = S.maximise(S.Prep(M, base, ra, rt, none_in_targets=True, changed_only=True), ba, bt, xbonus=0.0)\n"
            "    b_all, n_all = brute(r_all, False)\n"
            "    b_chg, n_chg = brute(r_chg, True)\n"
            "    rows.append([label, r_all[0], b_all, r_chg[0], b_chg, n_all, n_chg])\n"
            "result = rows", self.ds)
        self.assertEqual(len(got), 3)
        for label, bound_all, brute_all, bound_chg, brute_chg, n_all, n_chg in got:
            self.assertGreaterEqual(min(n_all, n_chg), 4, label)
            self.assertAlmostEqual(bound_all, brute_all, places=6, msg=(label, "unrestricted"))
            self.assertAlmostEqual(bound_chg, brute_chg, places=6, msg=(label, "changed only"))

    def test_floor_agrees_with_million_fees(self):
        """T1.9.1 on small hulls: the identical-slot floor equals the floor with the 25 fees at 1,000,000."""
        got = helpers.eng_probe(
            PRELUDE +
            "import search_dis as S\n"
            "MM = special.model(M0, listed_fee=1000000.0, audit_fee=1000000.0)\n"
            "rows = []\n"
            "for base in %r:\n"
            "    for ra in E.roles_of(base):\n"
            "        for rt in E.roles_of(base):\n"
            "            Pi = S.Prep(M, base, ra, rt, none_in_targets=True, identical_specials=True)\n"
            "            Pm = S.Prep(MM, base, ra, rt, none_in_targets=True)\n"
            "            for label, ba, bt in %r:\n"
            "                ri = S.maximise(Pi, ba, bt, xbonus=0.0) if Pi.ok else None\n"
            "                rm = S.maximise(Pm, ba, bt, xbonus=0.0) if Pm.ok else None\n"
            "                exi = None if ri is None else E.margin(M, ri[1], ri[2], xbonus=0.0)\n"
            "                exm = None if rm is None else E.margin(MM, rm[1], rm[2], xbonus=0.0)\n"
            "                rows.append([base, ra, rt, label, None if ri is None else ri[0], exi, None if rm is None else rm[0], exm])\n"
            "result = rows" % (("light_tank_chassis_1934",), self.COMPANY[:3]), self.ds)
        both = [r for r in got if r[4] is not None and r[6] is not None]
        self.assertGreater(len(both), 10)
        for base, ra, rt, label, bi, exi, bm, exm in both:
            self.assertAlmostEqual(bi, exi, places=6, msg=(base, ra, rt, label))
            self.assertAlmostEqual(bi, bm, places=6, msg=(base, ra, rt, label, "identical vs million fees"))
            self.assertAlmostEqual(bm, exm, places=6, msg=(base, ra, rt, label))


class TestSamples(unittest.TestCase):
    """T1.11: the 13 sample conversions on pre-layer and after-layer models."""

    @classmethod
    def setUpClass(cls):
        cls.ds = helpers.pristine_ds_path()

    def test_samples_after_layer(self):
        baseline = Path(tc_paths.BACKUP_ROOT) / "baseline.json"
        need_file(self, baseline)
        got = helpers.eng_probe(
            PRELUDE_BASE +                       # the pre-layer part runs without required special slots
            "import samples as SM\n"
            "E.FEE = 2.2\n"                      # baseline.json was made at the calculator's default fee
            "today = SM.base_m\n"
            "shares = []\n"
            "for label, chassis, name, role, turret, gun in SM.PAIRS:\n"
            "    old = SM.donor_of(chassis, name)\n"
            "    new, _d = SM.variant_of(old, role, turret, gun)\n"
            "    shares.append([label, 100.0 * E.conv(today, old, new) / E.new_ic(today, new), E.problems(today, new)])\n"
            "special.require_special(E)\n"
            "SM.base_m = M\n"
            "E.FEE = 1.0\n"
            "after = []\n"
            "for label, chassis, name, role, turret, gun in SM.PAIRS:\n"
            "    old = special.fill(E, M, SM.donor_of(chassis, name), 'source')\n"
            "    new, dropped = SM.variant_of(old, role, turret, gun)\n"
            "    after.append([label, E.problems(M, old), E.problems(M, new), dropped, special.NONE in new['mods'].values()])\n"
            "result = {'shares': shares, 'after': after}", self.ds)
        base = json.loads(baseline.read_text(encoding="utf-8"))
        self.assertEqual(len(got["shares"]), 13)
        for (label, share, problems), (blabel, bshare) in zip(got["shares"], base["today_shares"]):
            self.assertEqual(label, blabel)
            self.assertAlmostEqual(share, bshare, places=9, msg=label)
            self.assertEqual(problems, [], label)
        self.assertEqual(len(got["after"]), 13)
        for label, p_old, p_new, dropped, has_none in got["after"]:
            self.assertEqual(p_old, [], label)
            self.assertEqual(p_new, [], label)
        self.assertTrue(any(r[4] for r in got["after"]), "at least one sample empties a special slot and gets None")

    def test_shared_cats_match_chassis(self):
        """T1.11: SHARED_CATS equals the shareable special categories of the reachable hulls, drive categories excluded."""
        got = helpers.eng_probe(
            PRELUDE +
            "cats = set()\n"
            "for base in E.REACH:\n"
            "    for s, info in E.CH[base]['slots'].items():\n"
            "        if s.startswith('special_type_slot'):\n"
            "            cats |= set(info['allowed'])\n"
            "for m in M0.values():\n"
            "    for s, extra in m['grant'].items():\n"
            "        if s.startswith('special_type_slot'):\n"
            "            cats |= set(extra)\n"
            "result = {'cats': sorted(c for c in cats if not c.startswith('tank_amph_drive')), 'shared': sorted(special.SHARED_CATS)}",
            self.ds)
        self.assertEqual(got["cats"], got["shared"])


class TestFeasibility(unittest.TestCase):
    """T1.10: calc/feasibility.py on small inputs; the live-data run is a script run."""

    @classmethod
    def setUpClass(cls):
        cls.ds = helpers.pristine_ds_path()

    def test_max_fill_counts_slots_and_limits(self):
        got = helpers.eng_probe(
            PRELUDE +
            "import feasibility as F\n"
            "base = 'medium_tank_chassis_1940'\n"
            "slots = len(special.special_slots(E, base))\n"
            "parts = F.special_parts(E, M)\n"
            "free = [n for n in parts if F.is_free(M, n)]\n"
            "none_at_all = F.max_fill(E, M, base, 'plain', set())\n"
            "one_part = F.max_fill(E, M, base, 'plain', {'cupola'})\n"
            "many = F.max_fill(E, M, base, 'plain', set(free))\n"
            "lim = [l for l in E.CH[base]['limits'] if l.get('module') == 'cupola' or l.get('category') == 'tank_cupola_module']\n"
            "result = {'slots': slots, 'none': none_at_all, 'one': one_part, 'many': many, 'cupola_limits': lim,\n"
            "          'free_has_fee_or_none_or_percent': [n for n in free if n in special.FEE_PARTS or n == special.NONE or M[n]['mu']\n"
            "                                              or special.is_drive(n)]}", self.ds)
        self.assertGreater(got["slots"], 1)
        self.assertEqual(got["none"], [0, got["slots"]])
        self.assertEqual(got["free_has_fee_or_none_or_percent"], [])
        cap = min([l["count"] - 1 for l in got["cupola_limits"]] or [99])
        self.assertEqual(got["one"][0], min(cap, got["slots"]))
        self.assertEqual(got["many"], [got["slots"], got["slots"]])

    def test_digest_flags_a_short_row(self):
        got = helpers.eng_probe(
            PRELUDE +
            "import feasibility as F\n"
            "rows = [{'family': 'a', 'S': 3, 'fill_all': 3, 'fill_free': 3}, {'family': 'a', 'S': 3, 'fill_all': 3, 'fill_free': 2},\n"
            "        {'family': 'b', 'S': 0, 'fill_all': 0, 'fill_free': 0}]\n"
            "summary, short = F.digest(rows)\n"
            "result = {'summary': summary, 'short': len(short)}", self.ds)
        self.assertEqual(got["summary"]["a"], {"rows": 2, "with_slots": 2, "short_all": 0, "short_free": 1})
        self.assertEqual(got["summary"]["b"], {"rows": 1, "with_slots": 0, "short_all": 0, "short_free": 0})
        self.assertEqual(got["short"], 1)

    def test_slot_helpers_agree(self):
        got = helpers.eng_probe(
            PRELUDE +
            "import feasibility as F\n"
            "result = {'bad': [b for b in E.CH if sorted(F.special_slot_info(E, b)) != special.special_slots(E, b)],\n"
            "          'with_slots': sum(1 for b in E.CH if special.special_slots(E, b))}", self.ds)
        self.assertEqual(got["bad"], [])
        self.assertGreater(got["with_slots"], 10)

    def test_unlock_year_scopes(self):
        got = helpers.eng_probe(
            PRELUDE +
            "import feasibility as F\n"
            "DS = E.DS\n"
            "rows = {}\n"
            "for n in ('cupola', 'coaxial_autocannon', 'smoke_launchers', 'external_fuel_tank'):\n"
            "    rows[n] = [F.unlock_year(DS, n, 'any', True), F.unlock_year(DS, n, 'generic', False), F.unlock_year(DS, n, 'generic', True),\n"
            "               len(DS['modules'][n]['unlocked_by'])]\n"
            "result = rows", self.ds)
        self.assertIsNone(got["external_fuel_tank"][0], "a part no tech unlocks has no year")
        self.assertEqual(got["external_fuel_tank"][3], 0)
        for n in ("cupola", "coaxial_autocannon", "smoke_launchers"):
            self.assertIsNotNone(got[n][0], n)
            self.assertLessEqual(got[n][0], got[n][2] if got[n][2] is not None else 9999, n)


class TestGolden(unittest.TestCase):
    """T1.8: the promoted search reproduces the recorded margins on one hull (the ten-hull proof is a script run)."""

    def test_golden_light_1934_margins(self):
        ds, rec = GOLDEN / "post_light_live.json", GOLDEN / "route_light_live_fee1.0.json"
        need_file(self, ds)
        need_file(self, rec)
        golden = json.loads(rec.read_text(encoding="utf-8"))["res"]["light_tank_chassis_1934"]
        got = helpers.eng_probe(
            "import route_split as RS\n"
            "base, out, mism = RS.job('light_tank_chassis_1934')\n"
            "result = {'out': out, 'mism': mism}", ds, env={"TC_FEE": "1.0"})
        self.assertEqual(got["mism"], 0)
        self.assertEqual(sorted(got["out"]), sorted(golden))
        for case, rec_case in golden.items():
            self.assertAlmostEqual(got["out"][case]["exact"], rec_case["exact"], places=6, msg=case)
            self.assertEqual(got["out"][case]["pair"], rec_case["pair"], case)
            self.assertEqual(got["out"][case]["changes"], rec_case["changes"], case)


class TestRouteSplitSettings(unittest.TestCase):
    """route_split checks TC_RUN at import and sends an unset TC_OUT into the temp folder."""

    @classmethod
    def setUpClass(cls):
        cls.ds = helpers.pristine_ds_path()

    def test_a_bad_run_value_stops_the_import(self):
        with self.assertRaises(RuntimeError) as ctx:
            helpers.eng_probe("import route_split\nresult = None\n", self.ds, env={"TC_RUN": "bogus"})
        self.assertIn("TC_RUN", str(ctx.exception))

    def test_the_three_run_values_import(self):
        for value in ("tables", "identical", "all"):
            got = helpers.eng_probe("import route_split as RS\nresult = RS.RUN\n", self.ds, env={"TC_RUN": value})
            self.assertEqual(got, value)

    def test_the_default_output_is_in_the_temp_folder(self):
        probe_text = "import os, tempfile\nimport route_split as RS\nresult = [RS.OUT_JSON, tempfile.gettempdir(), RS.HERE]\n"
        out, temp, here = helpers.eng_probe(probe_text, self.ds, env={"TC_OUT": ""})
        self.assertEqual(os.path.dirname(out), temp)
        self.assertNotEqual(os.path.dirname(out), here)
        chosen = helpers.eng_probe("import route_split as RS\nresult = RS.OUT_JSON\n", self.ds, env={"TC_OUT": "chosen_by_the_caller.json"})
        self.assertEqual(chosen, "chosen_by_the_caller.json")


class TestBackupFilesAreRequired(unittest.TestCase):
    """A moved backup folder must fail a test, not skip it."""

    def test_a_missing_file_fails_and_names_its_path(self):
        ghost = WORK / "no_such_folder" / "no_such_file.json"
        with self.assertRaises(AssertionError) as ctx:
            need_file(self, ghost)
        self.assertIn(str(ghost), str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
