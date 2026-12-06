import base64
import contextlib
import io
import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bonus_cut as bc  # noqa: E402

TECHS = [
    "technologies = {",
    "\ttank_a = {",
    "\t\tcategories = {",
    "\t\t\tarmor",
    "\t\t}",
    "\t}",
    "\tgun_a = {",
    "\t\tcategories = {",
    "\t\t\tcat_artillery",
    "\t\t\ttank_upgrade",
    "\t\t}",
    "\t}",
    "\tart_a = {",
    "\t\tcategories = {",
    "\t\t\tcat_artillery",
    "\t\t}",
    "\t}",
    "}",
]


def encode(lines, eol="\r\n", final=True):
    return (eol.join(lines) + (eol if final else "")).encode("utf-8")


def block(bonus="0.75", category="armor", extra=(), indent="\t\t", technology=None, uses="1"):
    lines = [indent + "add_tech_bonus = {", indent + "\tname = x"]
    if bonus is not None:
        lines.append(indent + "\tbonus = " + bonus)
    lines += [indent + "\t" + e for e in extra]
    lines.append(indent + "\tuses = " + uses)
    if category:
        lines.append(indent + "\tcategory = " + category)
    if technology:
        lines.append(indent + "\ttechnology = " + technology)
    lines.append(indent + "}")
    return lines


def focus(*blocks):
    lines = ["focus = {", "\tcompletion_reward = {"]
    for b in blocks:
        lines += b
    lines += ["\t}", "}"]
    return lines


def new_tree(test, files):
    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    root = Path(tmp.name)
    tech = root / "common" / "technologies"
    tech.mkdir(parents=True)
    (tech / "T.txt").write_bytes(encode(TECHS))
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return root


def run_main(root, *argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = bc.main(["--root", str(root), *argv])
    return code, out.getvalue(), err.getvalue()


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def changed(before, after):
    old, new = before.split(b"\n"), after.split(b"\n")
    return [b for b in new if b not in old]


class CutTests(unittest.TestCase):
    def test_cut_text_is_one_point_six_times_the_bonus(self):
        for bonus, want in [
            ("0.75", "1.2"), ("0.5", "0.8"), ("0.50", "0.8"), ("1", "1.6"), ("1.0", "1.6"), ("2", "3.2"),
            ("1.25", "2"), ("3", "4.8"), ("0.9", "1.44"), ("0.35", "0.56"), ("0.1", "0.16"), ("0.65", "1.04"),
            ("1.5", "2.4"), ("0.2", "0.32"), ("4.9", "7.84"),
        ]:
            self.assertEqual(bc.cut_text(Decimal(bonus)), want, bonus)

    def test_tank_techs_come_from_the_tech_files(self):
        root = new_tree(self, {})
        self.assertEqual(bc.tank_tech_names(root / "common" / "technologies"), {"tank_a", "gun_a"})

    def test_classify(self):
        names = {"tank_a", "gun_a"}
        pairs = lambda **kw: {k: [(v, (0, 0)) for v in vs] for k, vs in kw.items()}  # noqa: E731
        self.assertEqual(bc.classify(pairs(category=["armor", "tank_upgrade"]), names), "tank")
        self.assertEqual(bc.classify(pairs(technology=["tank_a", "gun_a"]), names), "tank")
        self.assertEqual(bc.classify(pairs(category=["armor"], technology=["tank_a"]), names), "tank")
        self.assertEqual(bc.classify(pairs(category=["armor", "cat_artillery"]), names), "mixed")
        self.assertEqual(bc.classify(pairs(category=["armor"], technology=["art_a"]), names), "mixed")
        self.assertEqual(bc.classify(pairs(category=["cat_artillery"]), names), "other")
        self.assertEqual(bc.classify(pairs(technology=["art_a"]), names), "other")
        self.assertEqual(bc.classify(pairs(), names), "other")


class PlanApplyRevertTests(unittest.TestCase):
    def test_crlf_block_gets_its_own_line_after_bonus(self):
        data = encode(focus(block("0.75")))
        root = new_tree(self, {"common/national_focus/f.txt": data})
        before = snapshot(root)
        code, out, err = run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-m.json")))
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out, "applied: 1 block in 1 file; bytes: +" + str(len(b"\t\t\tahead_reduction = 1.2\r\n")) + "\n")
        after = snapshot(root)
        self.assertEqual(changed(before["common/national_focus/f.txt"], after["common/national_focus/f.txt"]),
                         [b"\t\t\tahead_reduction = 1.2\r"])
        self.assertEqual(after["common/national_focus/f.txt"].replace(b"\t\t\tahead_reduction = 1.2\r\n", b""),
                         before["common/national_focus/f.txt"])
        self.assertEqual(after["common/technologies/T.txt"], before["common/technologies/T.txt"])

    def test_lf_file_and_missing_final_newline(self):
        data = encode(focus(block("1", indent="\t\t")), eol="\n", final=False)
        root = new_tree(self, {"common/national_focus/f.txt": data})
        before = snapshot(root)
        self.assertEqual(run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-m.json")))[0], 0)
        after = snapshot(root)["common/national_focus/f.txt"]
        self.assertEqual(after.replace(b"\t\t\tahead_reduction = 1.6\n", b""), before["common/national_focus/f.txt"])
        self.assertFalse(after.endswith(b"\n"))

    def test_bonus_line_with_comment_and_inline_block(self):
        lines = focus(block("1", extra=()), ["\t\tadd_tech_bonus = { name = y bonus = 0.5 uses = 1 category = armor }"])
        lines[4] = lines[4] + " # keep me"
        root = new_tree(self, {"common/national_focus/f.txt": encode(lines)})
        before = snapshot(root)
        self.assertEqual(run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-m.json")))[0], 0)
        after = snapshot(root)["common/national_focus/f.txt"]
        self.assertIn(b"\t\t\tbonus = 1 # keep me\r\n\t\t\tahead_reduction = 1.6\r\n", after)
        self.assertIn(b"bonus = 0.5 ahead_reduction = 0.8 uses = 1", after)
        self.assertEqual(len(before["common/national_focus/f.txt"]) + len(b"\t\t\tahead_reduction = 1.6\r\n") + len(b" ahead_reduction = 0.8"),
                         len(after))

    def test_existing_cut_is_overwritten_even_when_lower_and_equal_cut_is_left(self):
        lines = focus(
            block("0.5", extra=["ahead_reduction = 1"]),
            block("1", extra=["ahead_reduction = 1.60"]),
            block("3", extra=["ahead_reduction = 4"]),
        )
        root = new_tree(self, {"common/national_focus/f.txt": encode(lines)})
        code, out, _ = run_main(root, "--check")
        self.assertEqual(code, 0)
        self.assertIn("edits: 2 (0 to insert, 2 to overwrite) in 1 file", out)
        self.assertIn("already at target: 1", out)
        self.assertEqual(run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-m.json")))[0], 0)
        after = snapshot(root)["common/national_focus/f.txt"]
        self.assertIn(b"ahead_reduction = 0.8", after)
        self.assertIn(b"ahead_reduction = 4.8", after)
        self.assertIn(b"ahead_reduction = 1.60", after)
        self.assertNotIn(b"ahead_reduction = 1\r\n", after)

    def test_only_pure_tank_blocks_with_a_usable_small_bonus_are_edited(self):
        lines = focus(
            block("0.75", category="armor", technology="tank_a"),
            block("0.75", category="cat_artillery"),
            block("0.75", category="armor", extra=["category = cat_artillery"]),
            block("0.75", category=None, technology="art_a"),
            block("0.75", category=None, technology="gun_a"),
            block("100", category="armor"),
            block("9.99", category=None, technology="gun_a"),
            block("4.9", category="tank_upgrade"),
            block(None, category="armor"),
            block("var:x", category="armor"),
        )
        root = new_tree(self, {"common/national_focus/f.txt": encode(lines)})
        code, out, _ = run_main(root, "--check")
        self.assertEqual(code, 0)
        self.assertEqual(
            out,
            "add_tech_bonus blocks: 10; tank: 7; mixed (left alone): 1; other: 2\n"
            "tank blocks left alone: 2 with a bonus of 5 or more, 2 without a usable bonus; already at target: 0\n"
            "edits: 3 (3 to insert, 0 to overwrite) in 1 file\n",
        )
        self.assertEqual(run_main(root, "--apply", "--manifest", str(root.parent / (root.name + "-m.json")))[0], 0)
        after = snapshot(root)["common/national_focus/f.txt"]
        self.assertEqual(after.count(b"ahead_reduction"), 3)
        self.assertIn(b"ahead_reduction = 7.84", after)

    def test_comments_and_other_keys_are_not_blocks(self):
        lines = ["# add_tech_bonus = { name = c bonus = 1 uses = 1 category = armor }"] + focus(block("1"))
        lines.insert(3, "\t\tadd_tech_bonus_note = 5")
        root = new_tree(self, {"common/national_focus/f.txt": encode(lines)})
        self.assertIn("add_tech_bonus blocks: 1;", run_main(root, "--check")[1])

    def test_skipped_folders_and_non_txt_files_are_not_scanned(self):
        data = encode(focus(block("1")))
        root = new_tree(self, {"tools/x/f.txt": data, "docs/f.txt": data, "common/f.yml": data})
        self.assertEqual(
            run_main(root, "--check"),
            (0, "add_tech_bonus blocks: 0; tank: 0; mixed (left alone): 0; other: 0\n"
                "tank blocks left alone: 0 with a bonus of 5 or more, 0 without a usable bonus; already at target: 0\n"
                "edits: 0 (0 to insert, 0 to overwrite) in 0 files\nall at target\n", ""),
        )

    def test_second_run_finds_nothing_and_apply_refuses_an_existing_manifest(self):
        root = new_tree(self, {"common/national_focus/f.txt": encode(focus(block("0.75"), block("1")))})
        manifest = root.parent / (root.name + "-m.json")
        self.assertEqual(run_main(root, "--apply", "--manifest", str(manifest))[0], 0)
        self.assertIn("all at target", run_main(root, "--check")[1])
        code, out, err = run_main(root, "--apply", "--manifest", str(manifest))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("already exists", err)

    def test_revert_restores_every_byte(self):
        files = {
            "common/national_focus/f.txt": encode(focus(block("0.75"), block("2", extra=["ahead_reduction = 1"]))),
            "events/e.txt": encode(focus(block("1")), eol="\n"),
        }
        root = new_tree(self, files)
        before = snapshot(root)
        manifest = root.parent / (root.name + "-m.json")
        self.assertEqual(run_main(root, "--apply", "--manifest", str(manifest))[0], 0)
        self.assertNotEqual(snapshot(root), before)
        self.assertEqual(run_main(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 2 files\n", ""))
        self.assertEqual(snapshot(root), before)

    def test_revert_refuses_when_a_file_was_edited_later(self):
        root = new_tree(self, {"common/national_focus/f.txt": encode(focus(block("1"))), "events/e.txt": encode(focus(block("1")))})
        manifest = root.parent / (root.name + "-m.json")
        self.assertEqual(run_main(root, "--apply", "--manifest", str(manifest))[0], 0)
        later = root / "events" / "e.txt"
        later.write_bytes(later.read_bytes() + b"# a later edit\r\n")
        mid = snapshot(root)
        code, out, err = run_main(root, "--revert", "--manifest", str(manifest))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("e.txt", err)
        self.assertEqual(snapshot(root), mid)

    def test_revert_refuses_a_manifest_with_altered_old_bytes_or_a_path_outside(self):
        root = new_tree(self, {"common/national_focus/f.txt": encode(focus(block("1")))})
        manifest = root.parent / (root.name + "-m.json")
        self.assertEqual(run_main(root, "--apply", "--manifest", str(manifest))[0], 0)
        saved = manifest.read_text(encoding="utf-8")
        entry = json.loads(saved)
        name = "common/national_focus/f.txt"
        entry["files"][name]["old_bytes_b64"] = base64.b64encode(b"other").decode("ascii")
        manifest.write_text(json.dumps(entry), encoding="utf-8")
        mid = snapshot(root)
        self.assertEqual(run_main(root, "--revert", "--manifest", str(manifest))[0], 1)
        self.assertEqual(snapshot(root), mid)
        entry = json.loads(saved)
        entry["files"]["../outside.txt"] = entry["files"].pop(name)
        manifest.write_text(json.dumps(entry), encoding="utf-8")
        code, out, err = run_main(root, "--revert", "--manifest", str(manifest))
        self.assertEqual(code, 1)
        self.assertIn("not a path inside the mod", err)
        self.assertEqual(snapshot(root), mid)

    def test_apply_stops_when_a_file_changed_after_the_plan(self):
        root = new_tree(self, {"common/national_focus/f.txt": encode(focus(block("1")))})
        plan = bc.make_plan(root)
        path = root / "common" / "national_focus" / "f.txt"
        path.write_bytes(path.read_bytes() + b"# changed\r\n")
        mid = snapshot(root)
        with self.assertRaises(bc.PlanError):
            bc.apply_plan(root, plan, root.parent / (root.name + "-m.json"))
        self.assertEqual(snapshot(root), mid)

    def test_unclosed_block_stops_the_plan(self):
        root = new_tree(self, {"common/national_focus/f.txt": encode(["add_tech_bonus = {", "\tbonus = 1"])})
        code, out, err = run_main(root, "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("unclosed", err)

    def test_two_ahead_reduction_lines_stop_the_plan(self):
        root = new_tree(self, {"common/national_focus/f.txt": encode(focus(block("1", extra=["ahead_reduction = 1", "ahead_reduction = 2"])))})
        code, out, err = run_main(root, "--check")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("2 ahead_reduction lines", err)

    def test_apply_and_revert_need_a_manifest(self):
        root = new_tree(self, {})
        for mode in ("--apply", "--revert"):
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    run_main(root, mode)
            self.assertEqual(cm.exception.code, 2)


class RealTreeTests(unittest.TestCase):
    DOCTRINE_FILES = (
        "common/doctrines/grand_doctrines/land_grand_doctrines.txt",
        "common/scripted_effects/MFU_doctrine_milestone_effects.txt",
    )

    def test_no_doctrine_file_holds_a_tank_cut(self):
        root = Path(__file__).resolve().parents[2]
        if not (root / "common" / "technologies").is_dir():
            self.skipTest("common/technologies not found at " + str(root))
        tank_techs = bc.tank_tech_names(root / "common" / "technologies")
        for name in self.DOCTRINE_FILES:
            data = (root / name).read_bytes()
            cuts = [
                (block.pairs["name"][0][0] if "name" in block.pairs else "", block.pairs["ahead_reduction"][0][0])
                for block in bc.find_blocks(data)
                if bc.classify(block.pairs, tank_techs) == "tank" and "ahead_reduction" in block.pairs
            ]
            self.assertEqual(cuts, [], name)
            self.assertNotIn(b"MFU_tier1_combined", data, name)
            self.assertNotIn(b"MFU_tier2_combined", data, name)


if __name__ == "__main__":
    unittest.main()
