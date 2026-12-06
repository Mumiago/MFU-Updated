import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import turret_cap as tc  # noqa: E402

MODULES = [
    "equipment_modules = {",
    "\ttank_medium_improved_three_man_tank_turret = {",
    "\t\tallowed_module_categories = {",
    "\t\t\tmain_armament_slot = {",
    "\t\t\t\ttank_medium_main_armament",
    "\t\t\t}",
    "\t\t}",
    "\t}",
    "\ttank_medium_opentop_turret = {",
    "\t\tallowed_module_categories = {",
    "\t\t\tmain_armament_slot = {",
    "\t\t\t\ttank_medium_main_armament",
    "\t\t\t}",
    "\t\t}",
    "\t}",
    "\ttank_high_velocity_cannon_2 = {",
    "\t\tcategory = tank_medium_main_armament",
    "\t}",
    "\ttank_high_velocity_cannon_3 = {",
    "\t\tcategory = tank_medium_main_armament",
    "\t}",
    "\tmedium_smoothbore_cannon = {",
    "\t\tcategory = tank_medium_main_armament",
    "\t\tparent = tank_high_velocity_cannon_3",
    "\t}",
    "}",
]
CHASSIS = [
    "equipment_modules = {",
    "\tx = {",
    "\t\tallowed_module_categories = {",
    "\t\t\ttank_small_main_armament",
    "\t\t\ttank_medium_main_armament # keep",
    "\t\t\ttank_medium_main_armament_mid",
    "\t\t}",
    "\t\tother = { tank_small_main_armament tank_medium_main_armament }",
    "\t\t# tank_medium_main_armament",
    "\t}",
    "}",
]
FILES = {
    tc.MODULE_FILE: MODULES,
    "common/units/equipment/modules/zzz_oak_vickers_modules.txt": ["a = {", "\ttank_medium_main_armament", "}"],
    "common/units/equipment/tank_chassis.txt": CHASSIS,
    "common/units/equipment/vanilla_chassis.txt": ["b = {", "\ttank_medium_main_armament", "}"],
}


def encode(lines, eol="\r\n", final=True):
    return (eol.join(lines) + (eol if final else "")).encode("utf-8")


def new_tree(test, files=None, eol="\r\n"):
    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    root = Path(tmp.name)
    for name, lines in (FILES if files is None else files).items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(lines if isinstance(lines, bytes) else encode(lines, eol))
    return root


def run_main(root, *argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = tc.main(["--root", str(root), *argv])
    return code, out.getvalue(), err.getvalue()


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def gun_category(data, gun):
    start = data.index(b"\t" + gun.encode() + b" = {")
    end = data.index(b"\n\t}", start)
    return data[start:end].split(b"category = ")[1].split(b"\r")[0].split(b"\n")[0].decode()


class TurretCapTests(unittest.TestCase):
    def test_check_counts_the_edits(self):
        root = new_tree(self)
        self.assertEqual(
            run_main(root, "--check"),
            (0, "gun lists to extend: 5; guns to move: 1; guns to restore: 0; already done: 1; "
                "capped turret lists left alone: 1\n"
                "edits: 6 in 4 files\n", ""),
        )

    def test_apply_splits_the_gun_class_and_leaves_the_capped_turret_alone(self):
        root = new_tree(self)
        before = snapshot(root)
        manifest = root.parent / (root.name + "-m.json")
        code, out, err = run_main(root, "--apply", "--manifest", str(manifest))
        self.assertEqual((code, err), (0, ""))
        self.assertTrue(out.startswith("applied: 6 edits in 4 files; bytes: +"))
        after = snapshot(root)
        modules = after[tc.MODULE_FILE]
        capped = modules[modules.index(b"tank_medium_improved"):modules.index(b"tank_medium_opentop")]
        self.assertNotIn(b"_late", capped)
        opentop = modules[modules.index(b"tank_medium_opentop"):modules.index(b"tank_high_velocity_cannon_2")]
        self.assertIn(b"\t\t\t\ttank_medium_main_armament\r\n\t\t\t\ttank_medium_main_armament_late\r\n", opentop)
        self.assertEqual(gun_category(modules, "tank_high_velocity_cannon_2"), "tank_medium_main_armament")
        self.assertEqual(gun_category(modules, "tank_high_velocity_cannon_3"), "tank_medium_main_armament_late")
        self.assertEqual(gun_category(modules, "medium_smoothbore_cannon"), "tank_medium_main_armament")
        chassis = after["common/units/equipment/tank_chassis.txt"]
        self.assertIn(b"tank_medium_main_armament # keep\r\n\t\t\ttank_medium_main_armament_late\r\n", chassis)
        self.assertIn(b"tank_medium_main_armament tank_medium_main_armament_late }", chassis)
        self.assertIn(b"\t\t\ttank_medium_main_armament_mid\r\n", chassis)
        self.assertIn(b"\t\t# tank_medium_main_armament\r\n", chassis)
        self.assertEqual(chassis.count(b"_late"), 2)
        self.assertEqual(run_main(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 4 files\n", ""))
        self.assertEqual(snapshot(root), before)

    def test_a_tree_with_both_guns_moved_gets_the_smoothbore_back(self):
        root = new_tree(self)
        with mock.patch.object(tc, "MOVED_GUNS", ("tank_high_velocity_cannon_3", "medium_smoothbore_cannon")), \
                mock.patch.object(tc, "RESTORED_GUNS", ()):
            first = run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-first.json")))
        self.assertEqual((first[0], first[2]), (0, ""))
        earlier = snapshot(root)
        self.assertEqual(gun_category(earlier[tc.MODULE_FILE], "medium_smoothbore_cannon"), "tank_medium_main_armament_late")
        manifest = root.parent / (root.name + "-second.json")
        self.assertEqual(
            run_main(root, "--check"),
            (0, "gun lists to extend: 0; guns to move: 0; guns to restore: 1; already done: 6; "
                "capped turret lists left alone: 1\n"
                "edits: 1 in 1 file\n", ""),
        )
        code, out, err = run_main(root, "--apply", "--manifest", str(manifest))
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out, "applied: 1 edit in 1 file; bytes: -5\n")
        modules = snapshot(root)[tc.MODULE_FILE]
        self.assertEqual(gun_category(modules, "medium_smoothbore_cannon"), "tank_medium_main_armament")
        self.assertEqual(gun_category(modules, "tank_high_velocity_cannon_3"), "tank_medium_main_armament_late")
        self.assertIn("all at target", run_main(root, "--check")[1])
        self.assertEqual(run_main(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 1 file\n", ""))
        self.assertEqual(snapshot(root), earlier)

    def test_second_run_finds_nothing(self):
        root = new_tree(self)
        self.assertEqual(run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-m.json")))[0], 0)
        code, out, err = run_main(root, "--check")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("edits: 0 in 0 files\nall at target\n", out)

    def test_lf_files(self):
        root = new_tree(self, eol="\n")
        self.assertEqual(run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-m.json")))[0], 0)
        self.assertNotIn(b"\r", snapshot(root)[tc.MODULE_FILE])
        self.assertIn(b"\ttank_medium_main_armament\n\ttank_medium_main_armament_late\n", snapshot(root)["common/units/equipment/vanilla_chassis.txt"])

    def test_missing_capped_turret_or_gun_stops_the_plan(self):
        no_turret = [l for l in MODULES if "improved_three_man" not in l]
        root = new_tree(self, {**FILES, tc.MODULE_FILE: no_turret})
        code, out, err = run_main(root, "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("tank_medium_improved_three_man_tank_turret", err)
        no_gun = [l.replace("medium_smoothbore_cannon", "other_gun") for l in MODULES]
        root = new_tree(self, {**FILES, tc.MODULE_FILE: no_gun})
        code, out, err = run_main(root, "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("medium_smoothbore_cannon", err)
        no_capped_gun = [l.replace("\ttank_high_velocity_cannon_3 = {", "\tother_gun = {") for l in MODULES]
        root = new_tree(self, {**FILES, tc.MODULE_FILE: no_capped_gun})
        code, out, err = run_main(root, "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("tank_high_velocity_cannon_3", err)

    def test_a_gun_with_a_foreign_category_stops_the_plan(self):
        odd = [l.replace("\t\tcategory = tank_medium_main_armament", "\t\tcategory = tank_heavy_main_armament")
               if i > 20 else l for i, l in enumerate(MODULES)]
        root = new_tree(self, {**FILES, tc.MODULE_FILE: odd})
        code, out, err = run_main(root, "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("tank_heavy_main_armament", err)

    def test_apply_and_revert_need_a_manifest(self):
        root = new_tree(self)
        for mode in ("--apply", "--revert"):
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    run_main(root, mode)
            self.assertEqual(cm.exception.code, 2)


class RemoveCapTests(unittest.TestCase):
    def capped(self, files=None, eol="\r\n"):
        root = new_tree(self, files, eol)
        before = snapshot(root)
        self.assertEqual(run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-cap.json")))[0], 0)
        return root, before

    def test_check_counts_the_edits_to_take_the_cap_away(self):
        root, _ = self.capped()
        self.assertEqual(
            run_main(root, "--remove", "--check"),
            (0, "gun lists to shorten: 5; guns to move back: 1\nedits: 6 in 4 files\n", ""),
        )

    def test_a_tree_without_the_cap_has_nothing_to_remove(self):
        root = new_tree(self)
        self.assertEqual(
            run_main(root, "--remove", "--check"),
            (0, "gun lists to shorten: 0; guns to move back: 0\nedits: 0 in 0 files\nall at target\n", ""),
        )

    def test_remove_gives_back_the_bytes_from_before_the_cap(self):
        root, before = self.capped()
        capped = snapshot(root)
        manifest = root.parent / (root.name + "-remove.json")
        code, out, err = run_main(root, "--remove", "--apply", "--manifest", str(manifest))
        self.assertEqual((code, err), (0, ""))
        self.assertTrue(out.startswith("applied: 6 edits in 4 files; bytes: -"))
        self.assertEqual(snapshot(root), before)
        self.assertEqual(gun_category(snapshot(root)[tc.MODULE_FILE], "tank_high_velocity_cannon_3"), "tank_medium_main_armament")
        self.assertIn("all at target", run_main(root, "--remove", "--check")[1])
        self.assertEqual(run_main(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 4 files\n", ""))
        self.assertEqual(snapshot(root), capped)

    def test_remove_works_on_lf_files(self):
        root, before = self.capped(eol="\n")
        self.assertEqual(run_main(root, "--remove", "--apply", "--manifest", str(root.parent / (root.name + "-r.json")))[0], 0)
        self.assertEqual(snapshot(root), before)

    def test_remove_keeps_edits_made_after_the_cap(self):
        root, before = self.capped()
        path = root / "common/units/equipment/tank_chassis.txt"
        path.write_bytes(path.read_bytes().replace(b"\tx = {", b"\tx_renamed = {"))
        manifest = root.parent / (root.name + "-remove.json")
        stuck = snapshot(root)
        run_main(root, "--revert", "--manifest", str(root.parent / (root.name + "-cap.json")))
        self.assertEqual(snapshot(root), stuck)
        self.assertEqual(run_main(root, "--remove", "--apply", "--manifest", str(manifest))[0], 0)
        expected = dict(before)
        expected["common/units/equipment/tank_chassis.txt"] = before["common/units/equipment/tank_chassis.txt"].replace(b"\tx = {", b"\tx_renamed = {")
        self.assertEqual(snapshot(root), expected)

    def test_remove_stops_on_a_late_word_that_does_not_follow_the_old_class(self):
        odd = [l.replace("\t\t\ttank_small_main_armament", "\t\t\ttank_medium_main_armament_late") for l in CHASSIS]
        root = new_tree(self, {**FILES, "common/units/equipment/tank_chassis.txt": odd})
        code, out, err = run_main(root, "--remove", "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("does not follow", err)

    def test_remove_stops_on_another_gun_in_the_late_class(self):
        root, _ = self.capped()
        path = root / tc.MODULE_FILE
        data = path.read_bytes()
        path.write_bytes(data.replace(b"\tmedium_smoothbore_cannon = {\r\n\t\tcategory = tank_medium_main_armament",
                                      b"\tmedium_smoothbore_cannon = {\r\n\t\tcategory = tank_medium_main_armament_late"))
        code, out, err = run_main(root, "--remove", "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("a gun other than", err)

    def test_remove_stops_on_a_late_word_that_starts_a_line_with_more_text(self):
        odd = [l.replace("\t\t\ttank_medium_main_armament # keep", "\t\t\ttank_medium_main_armament\n\t\t\ttank_medium_main_armament_late x") for l in CHASSIS]
        root = new_tree(self, {**FILES, "common/units/equipment/tank_chassis.txt": odd})
        code, out, err = run_main(root, "--remove", "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("followed by more text", err)


class RealTreeTests(unittest.TestCase):
    def test_real_tree_holds_every_medium_gun_in_one_class(self):
        root = Path(__file__).resolve().parents[2]
        if not (root / tc.MODULE_FILE).is_file():
            self.skipTest("module file not found under " + str(root))
        plan = tc.make_removal_plan(root)
        self.assertEqual([f.name for f in plan.files], [])
        self.assertEqual(plan.counts, {"lists": 0, "moved": 0})
        for name in tc.FILES:
            words = [word for word, _, _ in tc.bc.tokens((root / name).read_bytes())]
            self.assertNotIn(tc.NEW_CLASS.encode(), words, name)


if __name__ == "__main__":
    unittest.main()
