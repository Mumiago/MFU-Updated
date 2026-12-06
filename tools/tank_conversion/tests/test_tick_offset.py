"""Task 2b tests: the tick offset (spec 13.9, D20) in the dataset builder and the calculator.
New-build level prices stay 0.1 (engine) and 0.25 (armor); levels added in a refit cost the flat part, 0.3 and 0.75."""
import hashlib
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_dataset  # noqa: E402
import tc_paths  # noqa: E402

TOL = 1e-9
UPGRADE_FILE = "common/units/equipment/upgrades/land_upgrades.txt"
BEFORE_FILE = Path(tc_paths.BACKUP_ROOT) / "tick_offset_test" / "land_upgrades.txt.before"
BEFORE_SHA = "21166b9a944492ac5989b5d15fde8f8396ad40295577e5cf1b9cd354b8d6f7f2"
ENGINE, ARMOR = "tank_nsb_engine_upgrade", "tank_nsb_armor_upgrade"

LEVEL_PRICES = "result = {'ENG_U': E.ENG_U, 'ARM_U': E.ARM_U, 'ENG_R': E.ENG_R, 'ARM_R': E.ARM_R}\n"

NEW_IC_PER_DESIGN = LEVEL_PRICES + """
today = E.base_mods()
result['new_ic'] = []
for d in E.DS['designs']:
    names = [m for m in d['modules'].values() if m and m != 'empty']
    ok = (d['type'] in E.CH and all(isinstance(m, str) and m in today for m in names)
          and all(isinstance(v, (int, float)) for v in d['upgrades'].values()))
    result['new_ic'].append(E.new_ic(today, E.design(d['type'], d['modules'], d['upgrades'])) if ok else None)
"""

MARDER = """
pz = [d for d in E.DS['designs'] if d['name'] == 'Panzer II Ausf.a' and d['type'] == 'light_tank_chassis_1936'
      and d['source'] == 'history' and d['countries'] == ['GER']]
src = E.design('light_tank_chassis_1936', pz[0]['modules'], pz[0]['upgrades'])
mods = dict(pz[0]['modules'])
mods['turret_type_slot'] = 'tank_light_casemate_turret'
mods['main_armament_slot'] = 'tank_high_velocity_cannon'
today = E.base_mods()
result = {'found': len(pz), 'source_levels': [src['ups'].get(u, 0) for u in E.UPS], 'cases': {}}
for e, r in ((3, 2), (13, 12), (0, 0)):
    t = E.design('light_tank_destroyer_chassis_1936', mods, {E.UPS[0]: e, E.UPS[1]: r})
    result['cases']['%d/%d' % (e, r)] = [E.conv(today, src, t), E.new_ic(today, t)]
"""


def before_bytes():
    """The pre-D20 upgrade file from the backup, sha-checked. Skips the test when the backup is missing."""
    if not BEFORE_FILE.is_file():
        raise unittest.SkipTest("no pre-D20 upgrade file at %s" % BEFORE_FILE)
    data = BEFORE_FILE.read_bytes()
    if hashlib.sha256(data).hexdigest() != BEFORE_SHA:
        raise AssertionError("%s does not hash to the pre-D20 sha256 %s" % (BEFORE_FILE, BEFORE_SHA))
    return data


def ic(design):
    return design.get("stats", {}).get("build_cost_ic")


class TestTickOffset(unittest.TestCase):
    def test_dataset_reads_average_stats(self):
        ups = helpers.pristine_ds()["upgrades"]
        for name, flat, avg in ((ENGINE, 0.3, -0.4), (ARMOR, 0.75, -1.0)):
            self.assertAlmostEqual(ups[name]["add_stats_per_level"]["build_cost_ic"], flat, delta=TOL, msg=name)
            self.assertAlmostEqual(ups[name]["add_average_stats"]["build_cost_ic"], avg, delta=TOL, msg=name)
        for name, row in ups.items():
            self.assertIsInstance(row["add_average_stats"], dict, name)
            if name not in (ENGINE, ARMOR):
                self.assertEqual(row["add_average_stats"], {}, name)

    def test_eng_level_prices(self):
        got = helpers.eng_probe(LEVEL_PRICES, helpers.pristine_ds_path())
        for key, want in (("ENG_U", 0.1), ("ARM_U", 0.25), ("ENG_R", 0.3), ("ARM_R", 0.75)):
            self.assertAlmostEqual(got[key], want, delta=TOL, msg=key)

    def test_offset_keeps_new_build_prices(self):
        snap = helpers.pristine_root()
        data = before_bytes()
        copy = helpers.tmp_root(self)
        shutil.copytree(str(snap), str(copy), dirs_exist_ok=True)
        (copy / UPGRADE_FILE).write_bytes(data)
        before_path = tc_dataset.build(copy, copy.parent / "before.json")
        before, after = tc_dataset.load(before_path), helpers.pristine_ds()
        self.assertTrue(before["designs"])
        self.assertEqual(len(before["designs"]), len(after["designs"]))
        for db, da in zip(before["designs"], after["designs"]):
            ident = (db["source"], db["file"], db["name"], db["type"])
            self.assertEqual(ident, (da["source"], da["file"], da["name"], da["type"]))
            if ic(db) is None or ic(da) is None:
                self.assertEqual(ic(db), ic(da), ident)
            else:
                self.assertAlmostEqual(ic(db), ic(da), delta=TOL, msg=ident)
        old = helpers.eng_probe(NEW_IC_PER_DESIGN, before_path)
        new = helpers.eng_probe(NEW_IC_PER_DESIGN, helpers.pristine_ds_path())
        self.assertEqual(old["ENG_R"], old["ENG_U"])
        self.assertEqual(old["ARM_R"], old["ARM_U"])
        self.assertAlmostEqual(old["ENG_U"], 0.1, delta=TOL)
        self.assertAlmostEqual(old["ARM_U"], 0.25, delta=TOL)
        self.assertEqual(len(old["new_ic"]), len(before["designs"]))
        self.assertTrue(any(x is not None for x in old["new_ic"]))
        for i, (x, y) in enumerate(zip(old["new_ic"], new["new_ic"])):
            if x is None or y is None:
                self.assertEqual(x, y, i)
            else:
                self.assertAlmostEqual(x, y, delta=TOL, msg=before["designs"][i]["name"])

    def test_refit_added_levels_cost_three_times(self):
        got = helpers.eng_probe(MARDER, helpers.pristine_ds_path())
        self.assertEqual(got["found"], 1)
        self.assertEqual(got["source_levels"], [3, 2])
        for case, conv, new in (("3/2", 15.90, 15.80), ("13/12", 26.40, 19.30), ("0/0", 15.90, 15.00)):
            c, n = got["cases"][case]
            self.assertAlmostEqual(c, conv, delta=0.005, msg="conversion " + case)
            self.assertAlmostEqual(n, new, delta=0.005, msg="new build " + case)


if __name__ == "__main__":
    unittest.main()
