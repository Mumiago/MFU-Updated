"""Route build Task 2: the calculator reads the base fee from the defines and finds the drive copy of each hull class.
Fee = max(0, BASE_LAND_EQUIPMENT_CONVERSION_IC_COST_FACTOR) - CONVERSION_SPEED_BONUS (Adam's live tests, 2026-12-04)."""
import unittest

import helpers

DEFINES = (
    "NDefines.NProduction = {\n"
    "\tBASE_LAND_EQUIPMENT_CONVERSION_IC_COST_FACTOR = %s,   -- note\n"
    "\tCONVERSION_SPEED_BONUS = %s,   -- note\n"
    "}\n"
)

FEE_FROM_FILE = "result = E.fee_from_defines(%r)"
FEE_NOW = "result = E.FEE"
KEYS = (
    "result = {b: E.drive_key(b, pool) for b in ("
    "'light_tank_chassis_1936', 'medium_tank_chassis_1940', 'heavy_tank_chassis_1942', "
    "'super_heavy_tank_chassis_1944', 'amphibious_tank_chassis_1', 'land_cruiser_chassis_1')}"
)
PRE = "pool = {'amphibious_drive_light': 1, 'amphibious_drive_medium': 1, 'amphibious_drive_heavy': 1, 'amphibious_drive_super_heavy': 1}\n"
OLD_POOL = "pool = {'amphibious_drive': 1}\n"
EMPTY_POOL = "pool = {}\n"


class TestCalcFee(unittest.TestCase):
    def setUp(self):
        self.ds = helpers.pristine_ds_path()
        self.root = helpers.tmp_root(self)

    def defines(self, land, speed):
        path = self.root / "00_defines.lua"
        path.write_bytes((DEFINES % (land, speed)).replace("\n", "\r\n").encode("utf-8"))
        return path

    def test_speed_setting_gives_the_fee(self):
        path = self.defines("0.0", "-0.5")
        self.assertAlmostEqual(helpers.eng_probe(FEE_FROM_FILE % str(path).replace("\\", "/"), self.ds), 0.5)

    def test_todays_files_give_2_2(self):
        path = self.defines("0.0", "-2.2")
        self.assertAlmostEqual(helpers.eng_probe(FEE_FROM_FILE % str(path).replace("\\", "/"), self.ds), 2.2)

    def test_negative_land_setting_is_clamped_at_zero(self):
        path = self.defines("-1.7", "-2.2")
        self.assertAlmostEqual(helpers.eng_probe(FEE_FROM_FILE % str(path).replace("\\", "/"), self.ds), 2.2)

    def test_positive_land_setting_adds(self):
        path = self.defines("0.9", "0")
        self.assertAlmostEqual(helpers.eng_probe(FEE_FROM_FILE % str(path).replace("\\", "/"), self.ds), 0.9)

    def test_missing_setting_is_an_error(self):
        path = self.root / "00_defines.lua"
        path.write_bytes(b"NDefines.NProduction = {\n\tCONVERSION_SPEED_BONUS = -2.2,\n}\n")
        with self.assertRaises(RuntimeError):
            helpers.eng_probe(FEE_FROM_FILE % str(path).replace("\\", "/"), self.ds)

    def test_env_var_sets_the_fee_at_import(self):
        path = self.defines("0.0", "-0.5")
        got = helpers.eng_probe(FEE_NOW, self.ds, env={"TC_DEFINES": str(path)})
        self.assertAlmostEqual(got, 0.5)

    def test_fee_stays_2_2_without_the_env_var(self):
        self.assertAlmostEqual(helpers.eng_probe(FEE_NOW, self.ds), 2.2)

    def test_drive_key_by_hull_class(self):
        got = helpers.eng_probe(PRE + KEYS, self.ds)
        self.assertEqual(got["light_tank_chassis_1936"], "amphibious_drive_light")
        self.assertEqual(got["medium_tank_chassis_1940"], "amphibious_drive_medium")
        self.assertEqual(got["heavy_tank_chassis_1942"], "amphibious_drive_heavy")
        self.assertEqual(got["super_heavy_tank_chassis_1944"], "amphibious_drive_super_heavy")

    def test_hulls_without_a_drive_copy_get_none(self):
        got = helpers.eng_probe(PRE + KEYS, self.ds)
        self.assertIsNone(got["amphibious_tank_chassis_1"])
        self.assertIsNone(got["land_cruiser_chassis_1"])

    def test_old_data_keeps_the_single_drive(self):
        got = helpers.eng_probe(OLD_POOL + KEYS, self.ds)
        self.assertEqual(set(got.values()), {"amphibious_drive"})

    def test_no_drive_in_the_data_gives_none(self):
        got = helpers.eng_probe(EMPTY_POOL + KEYS, self.ds)
        self.assertEqual(set(got.values()), {None})


if __name__ == "__main__":
    unittest.main()
