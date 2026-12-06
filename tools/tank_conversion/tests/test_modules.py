"""Task 5 tests: the module files transform (spec 6.1 to 6.4, 12.7, 12.8, 13.8).
All reads go through the pristine snapshot, never the live tree."""
import difflib
import re
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_model  # noqa: E402
import tc_modules  # noqa: E402
import tc_paths  # noqa: E402
import tc_text  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

VICKERS_PART = "oak_vickers_archer_mount"
LIGHT_D19 = ("tank_light_casemate_turret", "tank_light_opentop_turret")
LIGHT_LATE = ("tank_light_casemate_turret_late", "tank_light_opentop_turret_late")
SECONDARY_9 = (
    "secondary_turret_hmg", "secondary_turret_hmg_small", "secondary_turret_hmg_big",
    "secondary_turret_small_cannon_small", "secondary_turret_small_cannon", "secondary_turret_small_cannon_big",
    "secondary_cannon_support_cannon_small", "secondary_cannon_support_cannon", "secondary_cannon_support_cannon_big",
)
BAN_LINE = "\t\tforbid_equipment_type = { anti_tank artillery rocket anti_air flame }\r\n"
FEE_PARTS = ("tank_riveted_armor", "compact_design")
XP_LINE = "\t\txp_cost = 0\r\n"
FEE_LINE = "\t\tdismantle_cost_ic = 1.5\r\n"


class Run:
    """One transform of the snapshot per test run."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            root = helpers.pristine_root()
            main = tc_text.read_text(root / tc_paths.MODULE_FILES[0])
            vickers = tc_text.read_text(root / tc_paths.MODULE_FILES[1])
            plan = tc_model.build_plan(helpers.pristine_ds())
            out_main, out_vickers = tc_modules.transform_modules(main, vickers, plan)
            cls.value = types.SimpleNamespace(main=main, vickers=vickers, plan=plan,
                                              out_main=out_main, out_vickers=out_vickers)
        return cls.value


def texts(run, part):
    """(before, after) text of the file that holds part."""
    return (run.vickers, run.out_vickers) if part == VICKERS_PART else (run.main, run.out_main)


def block(text, name):
    blk = tc_text.find_block(text, name)
    if blk is None:
        raise AssertionError("no block %s" % name)
    return blk


def block_lines(text, name):
    """The module's whole lines, key line to closing brace line, line ends included."""
    blk = block(text, name)
    return text[tc_text.line_start(text, blk.start):tc_text.line_end(text, blk.end - 1)]


def discount_text(entries):
    """The CRLF discount lines for (module_category, convert_cost_ic) pairs."""
    return "".join("\t\tcan_convert_from = {\r\n\t\t\tmodule_category = %s\r\n\t\t\tconvert_cost_ic = %s\r\n\t\t}\r\n" % e
                   for e in entries)


def expected_discounts(v):
    return [(source, "-" + tc_model.fmt10(v.d10)) for source in sorted(v.sources)]


def resources_block(text, name):
    blk = block(text, name)
    res = tc_text.find_block(text, "build_cost_resources", blk.open + 1, blk.end - 1)
    return text[res.start:res.end]


def resources(text, name):
    return dict(re.findall(r"(?m)^[ \t]*(\w+)[ \t]*=[ \t]*(-?[\d.]+)", resources_block(text, name).split("{", 1)[1]))


def discounts(text, name):
    """(module_category, convert_cost_ic) of each can_convert_from child of the module, in file order."""
    blk = block(text, name)
    out = []
    for child in tc_text.all_blocks(text, blk.open + 1, blk.end - 1):
        if child.name == "can_convert_from":
            body = text[child.open + 1:child.end - 1]
            out.append((re.search(r"module_category = (\S+)", body).group(1),
                        re.search(r"convert_cost_ic = (\S+)", body).group(1)))
    return out


def module_names(text):
    root = block(text, "equipment_modules")
    return [b.name for b in tc_text.all_blocks(text, root.open + 1, root.end - 1)]


def child_keys(text, name):
    """Keys set directly in the module, in file order (comments left out)."""
    blk = block(text, name)
    keys, depth = [], 0
    for line in text[blk.open + 1:blk.end - 1].splitlines():
        code = line.split("#", 1)[0]
        m = re.match(r"[ \t]*(\w+)[ \t]*=", code)
        if m and depth == 0:
            keys.append(m.group(1))
        depth += code.count("{") - code.count("}")
    return keys


def keeper(plan, part):
    """The variant that keeps the original name, or None."""
    return next((v for v in plan.variants if v.name == part), None)


def replace_in_block(text, name, old, new):
    """text with the first old inside module name replaced by new. old must be there."""
    blk = block(text, name)
    body = text[blk.start:blk.end]
    if old not in body:
        raise AssertionError("%r not in %s" % (old, name))
    return text[:blk.start] + body.replace(old, new, 1) + text[blk.end:]


class TestModules(unittest.TestCase):
    def test_clone_is_copy_with_two_replacements(self):
        run = Run.get()
        ds = helpers.pristine_ds()
        clones = [v for v in run.plan.variants if v.is_clone]
        self.assertEqual(len(clones), 59)
        self.assertEqual(sum(1 for v in clones if v.resources), 4)
        for v in clones:
            before, after = texts(run, v.part)
            orig = block_lines(before, v.part).splitlines(True)
            want = list(orig)
            self.assertTrue(want[0].startswith("\t%s = {" % v.part), v.name)
            want[0] = want[0].replace(v.part, v.name, 1)
            cat = ds["modules"][v.part]["category"]
            [i] = [i for i, line in enumerate(want) if re.match(r"[ \t]*category = ", line)]
            self.assertEqual(want[i].strip(), "category = %s" % cat, v.name)
            want[i] = want[i].replace(cat, v.category)
            for key, value in v.resources:
                [j] = [j for j, line in enumerate(want) if re.match(r"[ \t]*%s = " % key, line)]
                want[j] = re.sub(r"= -?\d+", "= %d" % value, want[j])
            self.assertEqual(sum(1 for a, b in zip(orig, want) if a != b), 2 + len(v.resources), v.name)
            got = block_lines(after, v.name)
            self.assertEqual(got, "".join(want[:-1]) + discount_text(expected_discounts(v)) + want[-1], v.name)

    def test_light_hull_clone_tungsten_override(self):
        run = Run.get()
        casemate = {"steel": "-2", "tungsten": "-2", "tank_production": "-2"}
        opentop = {"steel": "-3", "tungsten": "-2", "tank_production": "-2"}
        for price in (40, 45):
            self.assertEqual(resources(run.out_main, "tank_light_casemate_turret_p%d" % price), casemate)
            self.assertEqual(resources(run.out_main, "tank_light_opentop_turret_p%d" % price), opentop)
            for part in LIGHT_D19:
                self.assertIn("\t\t\ttungsten = -2\r\n", resources_block(run.out_main, "%s_p%d" % (part, price)))
        for part in LIGHT_D19:
            self.assertEqual(resources(run.main, part)["tungsten"], "-3")
            self.assertEqual(resources(run.out_main, part)["tungsten"], "-3")

    def test_other_clones_keep_original_resources(self):
        run = Run.get()
        others = [v for v in run.plan.variants if v.is_clone and not v.resources]
        self.assertEqual(len(others), 55)
        self.assertIn("tank_light_casemate_turret_p50", {v.name for v in others})
        medium_heavy = [v for v in run.plan.variants if v.is_clone and ("_medium_" in v.part or "_heavy_" in v.part)]
        self.assertEqual(len(medium_heavy), 40)
        self.assertTrue(all(v in others for v in medium_heavy))
        for v in others:
            before, after = texts(run, v.part)
            self.assertEqual(resources_block(after, v.name), resources_block(before, v.part), v.name)
        self.assertEqual(resources(run.out_main, "tank_light_casemate_turret_p50"),
                         {"steel": "-2", "tungsten": "-3", "tank_production": "-2"})
        for part in sorted({v.part for v in run.plan.variants}):
            before, after = texts(run, part)
            self.assertEqual(resources_block(after, part), resources_block(before, part), part)
        for part in LIGHT_D19:
            self.assertEqual(block_lines(run.out_main, part), block_lines(run.main, part), part)

    def test_clone_does_not_copy_discount_lines(self):
        run = Run.get()
        for v in run.plan.variants:
            if not v.is_clone:
                continue
            after = texts(run, v.part)[1]
            text = block_lines(after, v.name)
            self.assertEqual(text.count("can_convert_from"), len(v.sources), v.name)
            self.assertEqual(discounts(after, v.name), expected_discounts(v), v.name)
            k = keeper(run.plan, v.part)
            if k is not None:
                self.assertNotIn("convert_cost_ic = -%s\r\n" % tc_model.fmt10(k.d10), text, v.name)
        self.assertNotIn("-10.3", block_lines(run.out_main, "tank_medium_casemate_turret_early_p115"))

    def test_discount_block_exact_text(self):
        run = Run.get()
        resource_tail = ("\t\tbuild_cost_resources = {\r\n"
                         "\t\t\tsteel = -3\r\n"
                         "\t\t\ttungsten = -3\r\n"
                         "\t\t\ttank_production = -2\r\n"
                         "\t\t}\r\n"
                         "\r\n")
        clone = block_lines(run.out_main, "tank_medium_casemate_turret_early_p115")
        self.assertTrue(clone.endswith(
            resource_tail
            + "\t\tcan_convert_from = {\r\n"
            "\t\t\tmodule_category = tank_medium_improved_three_man_tank_turret_type\r\n"
            "\t\t\tconvert_cost_ic = -19.5\r\n"
            "\t\t}\r\n"
            "\t\tcan_convert_from = {\r\n"
            "\t\t\tmodule_category = tank_medium_turret_type\r\n"
            "\t\t\tconvert_cost_ic = -19.5\r\n"
            "\t\t}\r\n"
            "\t}\r\n"), clone[-500:])
        original = block_lines(run.out_main, "tank_medium_casemate_turret_early")
        self.assertTrue(original.endswith(
            resource_tail
            + "\t\tcan_convert_from = {\r\n"
            "\t\t\tmodule_category = tank_medium_turret_type\r\n"
            "\t\t\tconvert_cost_ic = -10.3\r\n"
            "\t\t}\r\n"
            "\t}\r\n"), original[-500:])

    def test_every_variant_gets_one_block_per_source(self):
        run = Run.get()
        self.assertEqual(len(run.plan.variants), 74)
        added = {"main": 0, "vickers": 0}
        for v in run.plan.variants:
            after = texts(run, v.part)[1]
            self.assertEqual(discounts(after, v.name), expected_discounts(v), v.name)
            added["vickers" if v.part == VICKERS_PART else "main"] += len(v.sources)
        for part in LIGHT_D19:
            self.assertEqual(discounts(run.out_main, part), [], part)
        self.assertEqual(run.out_main.count("can_convert_from") - run.main.count("can_convert_from"), added["main"])
        self.assertEqual(run.out_vickers.count("can_convert_from") - run.vickers.count("can_convert_from"),
                         added["vickers"])
        self.assertEqual(added["vickers"], 4)

    def test_clones_follow_original_in_price_order(self):
        run = Run.get()
        clone_names = {v.name for v in run.plan.variants if v.is_clone}
        for before, after in ((run.main, run.out_main), (run.vickers, run.out_vickers)):
            self.assertEqual([n for n in module_names(after) if n not in clone_names], module_names(before))
        for part in sorted({v.part for v in run.plan.variants}):
            before, after = texts(run, part)
            clones = run.plan.clones_of(part)
            prices = [v.price10 for v in clones]
            self.assertEqual(prices, sorted(prices), part)
            k = keeper(run.plan, part)
            if k is not None and clones:
                self.assertLess(k.price10, prices[0], part)
            old, new = module_names(before), module_names(after)
            i, j, n = new.index(part), old.index(part), len(clones)
            self.assertEqual(new[i + 1:i + 1 + n], [v.name for v in clones], part)
            self.assertEqual(new[i + 1 + n:i + 2 + n], old[j + 1:j + 2], part)
            pos = tc_text.line_end(after, block(after, part).end - 1)
            for v in clones:
                self.assertTrue(after.startswith("\t%s = {\r\n" % v.name, pos), v.name)
                pos = tc_text.line_end(after, block(after, v.name).end - 1)

    def test_late_medium_casemate_four_space_close(self):
        run = Run.get()
        part = "tank_medium_casemate_turret_late"
        self.assertTrue(block_lines(run.main, part).endswith("\t\t}\r\n    }\r\n"))
        tail = "\t\t\ttank_production = -2\r\n\t\t}\r\n"
        want = {
            part: [("tank_medium_turret_type", "-22.2")],
            part + "_p158": [("tank_light_turret_type", "-26.8"), ("tank_medium_turret_type", "-26.8")],
            part + "_p170": [("tank_medium_turret_type", "-28.9")],
        }
        for name, entries in want.items():
            text = block_lines(run.out_main, name)
            self.assertTrue(text.endswith(tail + discount_text(entries) + "    }\r\n"), (name, text[-400:]))
        close = tc_text.line_start(run.out_main, block(run.out_main, part).end - 1)
        self.assertTrue(run.out_main.startswith("    }\r\n\t%s_p158 = {\r\n" % part, close))
        self.assertEqual(run.out_main.count("\n    }\r\n"), run.main.count("\n    }\r\n") + 2)

    def test_secondary_ban_inserted_once_per_part(self):
        run = Run.get()
        self.assertEqual(run.main.count(BAN_LINE), 0)
        self.assertEqual(run.out_main.count(BAN_LINE), 9)
        self.assertNotIn(BAN_LINE, run.out_vickers)
        for name in SECONDARY_9:
            before = block_lines(run.main, name)
            self.assertNotIn("forbid_equipment_type", before, name)
            [sfx] = [line for line in before.splitlines(True) if re.match(r"[ \t]*sfx = ", line)]
            after = block_lines(run.out_main, name)
            self.assertEqual(after, before.replace(sfx, sfx + BAN_LINE, 1), name)
            self.assertEqual(after.count("forbid_equipment_type"), 1, name)

    def test_removal_fee_inserted(self):
        run = Run.get()
        for name in FEE_PARTS:
            before = block_lines(run.main, name)
            self.assertEqual(before.count(XP_LINE), 1, name)
            self.assertNotIn("dismantle_cost_ic", before, name)
            self.assertEqual(block_lines(run.out_main, name), before.replace(XP_LINE, XP_LINE + FEE_LINE), name)
        self.assertEqual(run.out_main.count("dismantle_cost_ic"), run.main.count("dismantle_cost_ic") + 2)

    def test_precondition_second_run_raises(self):
        run = Run.get()
        with self.assertRaises(PreconditionError):
            tc_modules.transform_modules(run.out_main, run.out_vickers, run.plan)
        early = "tank_medium_casemate_turret_early"
        step0 = "can_convert_from = { module_category = tank_medium_turret_type convert_cost_ic = -19.5 }"
        archer_ccf = ["can_convert_from = {", "\tmodule_category = oak_vickers_turret_type", "\tconvert_cost_ic = -12.4", "}"]
        root = block(run.vickers, "equipment_modules")
        cases = {
            early: (tc_text.insert_lines_before_close(run.main, block(run.main, early), [step0], "\t\t"), run.vickers),
            VICKERS_PART: (run.main, tc_text.insert_lines_before_close(
                run.vickers, block(run.vickers, VICKERS_PART), archer_ccf, "\t\t")),
            "tank_heavy_casemate_turret_p200": (run.main, tc_text.insert_lines_before_close(
                run.vickers, root, ["tank_heavy_casemate_turret_p200 = {", "}"], "\t")),
            "secondary_turret_hmg_big": (replace_in_block(
                run.main, "secondary_turret_hmg_big", "\t\txp_cost = 0\r\n",
                "\t\txp_cost = 0\r\n\t\tforbid_equipment_type = { flame }\r\n"), run.vickers),
            "tank_light_opentop_turret": (replace_in_block(
                run.main, "tank_light_opentop_turret", "\t\t\ttungsten = -3\r\n", ""), run.vickers),
            "tank_heavy_opentop_turret_late": (replace_in_block(
                run.main, "tank_heavy_opentop_turret_late", "_late_type\r\n", "_late_x_type\r\n"), run.vickers),
            "secondary_turret_small_cannon": (replace_in_block(
                run.main, "secondary_turret_small_cannon", "\t\tsfx = sfx_ui_sd_module_turret\r\n", ""), run.vickers),
            "compact_design": (replace_in_block(
                run.main, "compact_design", XP_LINE, XP_LINE + FEE_LINE), run.vickers),
        }
        for name, (main, vickers) in cases.items():
            with self.assertRaises(PreconditionError) as cm:
                tc_modules.transform_modules(main, vickers, run.plan)
            self.assertIn(name, str(cm.exception))

    def test_only_additions_on_snapshot_files(self):
        run = Run.get()
        files = ((False, tc_paths.MODULE_FILES[0], run.main, run.out_main),
                 (True, tc_paths.MODULE_FILES[1], run.vickers, run.out_vickers))
        for is_vickers, rel, before, after in files:
            expected = 0 if is_vickers else len(SECONDARY_9) + len(FEE_PARTS)
            for v in run.plan.variants:
                if (v.part == VICKERS_PART) == is_vickers:
                    expected += 4 * len(v.sources)
                    if v.is_clone:
                        expected += block_lines(before, v.part).count("\n")
            a, b = before.splitlines(True), after.splitlines(True)
            ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            self.assertEqual(sorted({op[0] for op in ops} - {"equal", "insert"}), [], rel)
            self.assertEqual(sum(j2 - j1 for tag, _, _, j1, j2 in ops if tag == "insert"), expected, rel)
            self.assertEqual(len(b) - len(a), expected, rel)
            self.assertEqual(after.count("\n"), after.count("\r\n"), rel)
            self.assertEqual(after.count("\r"), after.count("\r\n"), rel)
            self.assertEqual(after.startswith("\ufeff"), before.startswith("\ufeff"), rel)
            self.assertTrue(after.endswith("\r\n"), rel)
        self.assertEqual(block_lines(run.out_main, "amphibious_drive"), block_lines(run.main, "amphibious_drive"))

    def test_light_late_clone_has_no_extra_keys(self):
        run = Run.get()
        for part in LIGHT_LATE:
            base = child_keys(run.main, part)
            self.assertNotIn("desc", base, part)
            self.assertNotIn("can_convert_from", base, part)
            [clone] = run.plan.clones_of(part)
            self.assertEqual(clone.name, part + "_p105")
            self.assertEqual(clone.resources, ())
            self.assertEqual(child_keys(run.out_main, clone.name), base + ["can_convert_from"] * len(clone.sources))
            k = keeper(run.plan, part)
            self.assertEqual(child_keys(run.out_main, part), base + ["can_convert_from"] * len(k.sources))
            self.assertEqual(resources_block(run.out_main, clone.name), resources_block(run.main, part))


if __name__ == "__main__":
    unittest.main()
