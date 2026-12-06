"""Task 1 tests: dataset builder, path guard, calculator baseline, gun data.
All mod reads go through the pristine snapshot, never the live tree."""
import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_dataset  # noqa: E402
import tc_paths  # noqa: E402

LEGACY_15 = (
    ["light_tank_chassis_%d" % i for i in range(4)]
    + ["medium_tank_chassis_%d" % i for i in range(4)] + ["medium_tank_chassis_1937"]
    + ["heavy_tank_chassis_%d" % i for i in range(4)] + ["heavy_tank_chassis_1937"]
    + ["super_heavy_tank_chassis_1"]
)
TODAY_SHARES = [106, 106, 106, 115, 93, 110, 110, 110, 143, 113, 98, 109, 97]


def housing_names(ds):
    """The 16 casemate and open-top parts plus the Vickers archer mount (spec 6.1)."""
    return sorted(n for n, m in ds["modules"].items()
                  if "casemate" in m["category"] or "opentop" in m["category"] or n == "oak_vickers_archer_mount")


def swappable_guns(ds):
    """Spec 13.2.2: in the main armament slot, not an lc_ part, with a can_convert_from entry for its own category."""
    out = []
    for n, m in ds["modules"].items():
        if "main_armament" not in m["category"] or n.startswith("lc_"):
            continue
        if any(e.get("module_category") == m["category"] for e in m["can_convert_from"]):
            out.append(n)
    return sorted(out)


class BaselineCache:
    """One calculator subprocess per class, not per test."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            cls.value = tc_dataset.run_calc("baseline", helpers.pristine_ds_path())
        return cls.value


class TestDataset(unittest.TestCase):
    def test_dataset_builds_from_pristine(self):
        ds = helpers.pristine_ds()
        self.assertEqual(len(housing_names(ds)), 17)
        self.assertEqual(len(ds["chassis"]), 656)
        self.assertTrue(ds["designs"])

    def test_unreachable_chassis_are_the_15(self):
        ds = helpers.pristine_ds()
        self.assertEqual(len(LEGACY_15), 15)
        for name in LEGACY_15:
            self.assertIn(name, ds["chassis"])
            self.assertEqual(ds["chassis"][name]["unlocked_by"], [], name)

    def test_root_guard_refuses_other_names(self):
        tc_paths.assert_mfu_root(Path("C:/somewhere/MFU-Updated"))
        for bad in ("C:/somewhere/Hearts of Oak 2 - Updated", "C:/somewhere/MFU-Updated-copy", "C:/somewhere/mfu"):
            with self.assertRaises(ValueError):
                tc_paths.assert_mfu_root(Path(bad))

    def test_baseline_today_shares(self):
        res = BaselineCache.get()
        self.assertEqual(sorted(res), ["invalid_designs", "new_build_ic", "today_shares"])
        self.assertEqual(len(res["today_shares"]), 13)
        self.assertEqual([round(p) for _label, p in res["today_shares"]], TODAY_SHARES)
        labels = [label for label, _p in res["today_shares"]]
        self.assertEqual(sorted(res["new_build_ic"]), sorted(labels))
        self.assertTrue(all(v > 0 for v in res["new_build_ic"].values()))

    def test_baseline_invalid_designs(self):
        bad = BaselineCache.get()["invalid_designs"]
        self.assertEqual(bad, sorted(bad))
        self.assertTrue(all(isinstance(s, str) and s.count("|") == 3 for s in bad))
        self.assertEqual(len(bad), 35)

    def test_two_datasets_two_answers(self):
        ds = copy.deepcopy(helpers.pristine_ds())
        ds["chassis"]["medium_tank_chassis_1940"]["stats"]["build_cost_ic"] += 1.0
        with tempfile.TemporaryDirectory() as tmp:
            other = Path(tmp) / "other.json"
            other.write_text(json.dumps(ds), encoding="utf-8")
            changed = tc_dataset.run_calc("baseline", other)
        base = BaselineCache.get()
        self.assertNotEqual(changed["today_shares"], base["today_shares"])
        self.assertNotEqual(changed["new_build_ic"], base["new_build_ic"])
        # only the samples on that chassis move; a sample on another chassis stays put
        self.assertNotEqual(changed["new_build_ic"]["PzIII H>StuG HV2"], base["new_build_ic"]["PzIII H>StuG HV2"])
        self.assertEqual(changed["new_build_ic"]["T-34>SU-85"], base["new_build_ic"]["T-34>SU-85"])

    def test_dataset_has_gun_data(self):
        ds = helpers.pristine_ds()
        for name, m in ds["modules"].items():
            self.assertIsInstance(m["allowed_module_categories"], dict, name)
            self.assertIsInstance(m["forbid_equipment_type"], list, name)
            self.assertIsInstance(m["forbid_equipment_type_exact_match"], list, name)
            self.assertIsInstance(m["can_convert_from"], list, name)
        # the turret grants are recorded per slot
        grants = [m["allowed_module_categories"] for m in ds["modules"].values() if m["allowed_module_categories"]]
        self.assertTrue(any("main_armament_slot" in g for g in grants))
        # the 17 housing parts are barred on plain armor by an exact match
        for name in housing_names(ds):
            self.assertIn("armor", ds["modules"][name]["forbid_equipment_type_exact_match"], name)
        # chassis rows
        inherit = []
        for name, c in ds["chassis"].items():
            self.assertTrue(c["type"] and all(isinstance(t, str) for t in c["type"]), name)
            self.assertTrue(c["slots"], name)
            for slot, info in c["slots"].items():
                self.assertIsInstance(info["allowed"], list, (name, slot))
            self.assertIsInstance(c["module_slots_inherit"], bool, name)
            self.assertIn(c["archetype"], ds["chassis"], name)
            if c["module_slots_inherit"]:
                inherit.append(name)
        # spec 12.1: ten blocks of tank_chassis.txt say module_slots = inherit. (vanilla_chassis.txt holds 14 more.)
        in_file = sorted(n for n in inherit
                         if not ds["chassis"][n].get("role_of") and ds["chassis"][n]["file"] == tc_paths.CHASSIS_FILE)
        self.assertEqual(in_file, sorted([
            "light_tank_chassis_1934", "medium_tank_chassis_1934", "amphibious_tank_chassis_1", "heavy_tank_chassis_1934",
            "heavy_tank_chassis_1936", "heavy_tank_chassis_1937", "heavy_tank_chassis_1939", "heavy_tank_chassis_1939_b",
            "super_heavy_tank_chassis_1934", "land_cruiser_chassis_1"]))
        # spec 13.2.2: 25 swappable guns
        self.assertEqual(len(swappable_guns(ds)), 25)


class TestSnapshot(unittest.TestCase):
    MODULE_TEXT = "equipment_modules = {\n\ttank_light_casemate_turret = {\n\t\tcategory = tank_light_casemate_turret_type\n%s\t}\n}\n"
    CONVERT_LINE = "\t\tcan_convert_from = { module_category = tank_light_turret_type convert_cost_ic = -6.8 }\n"
    ODD_BYTES = b"\xef\xbb\xbfa = 1\r\nb = 2"      # BOM, CRLF, no final line end

    def make_tree(self, convert_line=False):
        root = helpers.tmp_root(self)
        text = helpers.crlf(self.MODULE_TEXT % (self.CONVERT_LINE if convert_line else ""))
        files = {"common/units/equipment/modules/%s" % fn: text for fn in tc_dataset.MODULE_FILE_NAMES}
        for d in tc_paths.SOURCE_DIRS:
            files[d + "/sample.txt"] = self.ODD_BYTES
        for rel in tc_paths.ASSET_FILES:
            files[rel] = "asset\n"
        files[tc_paths.TITLE_SOURCE_FILE] = chr(0xFEFF) + "l_english:\r\n title:0 \"t\"\r\n"
        helpers.write_tree(root, files)
        return root

    def test_build_raises_on_failure(self):
        root = helpers.tmp_root(self)          # empty tree: the builder cannot read the module files
        out = root.parent / "out" / "ds.json"
        with self.assertRaises(RuntimeError):
            tc_dataset.build(root, out)
        self.assertFalse(out.exists())

    def test_build_replaces_out_only_when_the_build_succeeds(self):
        folder = helpers.tmp_root(self).parent
        out = folder / "ds.json"
        out.write_bytes(b'{"old": 1}')

        def builder(text, fail):
            def run(cmd, _env):
                Path(cmd[cmd.index("--out") + 1]).write_bytes(text)
                if fail:
                    raise RuntimeError("build_dataset.py failed with exit 1")
                return ""
            return run
        with mock.patch.object(tc_dataset, "_run", side_effect=builder(b'{"partial', True)):
            with self.assertRaises(RuntimeError):
                tc_dataset.build(folder / "MFU-Updated", out)
        self.assertEqual(out.read_bytes(), b'{"old": 1}')
        self.assertEqual(sorted(p.name for p in folder.iterdir()), ["MFU-Updated", "ds.json"])
        with mock.patch.object(tc_dataset, "_run", side_effect=builder(b'{"new": 1}', False)):
            self.assertEqual(tc_dataset.build(folder / "MFU-Updated", out), out)
        self.assertEqual(out.read_bytes(), b'{"new": 1}')
        self.assertEqual(sorted(p.name for p in folder.iterdir()), ["MFU-Updated", "ds.json"])

    def test_helpers_crlf_and_write_tree(self):
        self.assertEqual(helpers.crlf("a\nb\r\nc"), "a\r\nb\r\nc")
        root = helpers.tmp_root(self)
        self.assertEqual(root.name, "MFU-Updated")
        helpers.write_tree(root, {"x/y.txt": "a\nb", "x/z.bin": b"\r\n\x00"})
        self.assertEqual((root / "x" / "y.txt").read_bytes(), b"a\nb")
        self.assertEqual((root / "x" / "z.bin").read_bytes(), b"\r\n\x00")

    def test_snapshot_copies_bytes_and_hashes(self):
        root = self.make_tree()
        dest = helpers.tmp_root(self).parent / "snap"
        tc_dataset.snapshot(root, dest)
        manifest = tc_dataset.load(dest / "snapshot.json")
        expected = {d + "/sample.txt" for d in tc_paths.SOURCE_DIRS} | set(tc_paths.ASSET_FILES)
        expected |= {"common/units/equipment/modules/%s" % fn for fn in tc_dataset.MODULE_FILE_NAMES}
        expected.add(tc_paths.TITLE_SOURCE_FILE)
        self.assertEqual(set(manifest["files"]), expected)
        self.assertEqual(tc_paths.TITLE_SOURCE_FILE, "localisation/english/equipment_l_english.yml")
        self.assertNotIn(tc_paths.TITLE_SOURCE_FILE, tc_paths.ALLOWED_PATHS)
        self.assertNotIn(tc_paths.TITLE_SOURCE_FILE, tc_paths.ASSET_FILES)
        for rel, digest in manifest["files"].items():
            data = (dest / rel).read_bytes()
            self.assertEqual(data, (root / rel).read_bytes(), rel)
            self.assertEqual(digest, hashlib.sha256(data).hexdigest(), rel)
        self.assertEqual((dest / "history/sample.txt").read_bytes(), self.ODD_BYTES)
        with self.assertRaises(FileExistsError):
            tc_dataset.snapshot(root, dest)

    def test_snapshot_needs_title_source(self):
        root = self.make_tree()
        (root / tc_paths.TITLE_SOURCE_FILE).unlink()
        dest = helpers.tmp_root(self).parent / "snap"
        with self.assertRaises(FileNotFoundError) as cm:
            tc_dataset.snapshot(root, dest)
        self.assertIn("title source file missing", str(cm.exception))
        self.assertIn("equipment_l_english.yml", str(cm.exception))
        self.assertFalse((dest / "snapshot.json").exists())

    def test_snapshot_refuses_a_step0_line(self):
        root = self.make_tree(convert_line=True)
        dest = helpers.tmp_root(self).parent / "snap"
        with self.assertRaises(ValueError) as cm:
            tc_dataset.snapshot(root, dest)
        self.assertIn("tank_light_casemate_turret", str(cm.exception))
        self.assertFalse(dest.exists())


if __name__ == "__main__":
    unittest.main()
