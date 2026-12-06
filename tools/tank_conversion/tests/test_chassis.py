"""Task 6 tests: the chassis file transform (spec 6.1.3, 6.1.8, 10.2.4, 13.8.6).
All reads go through the pristine snapshot, never the live tree."""
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_chassis  # noqa: E402
import tc_model  # noqa: E402
import tc_paths  # noqa: E402
import tc_text  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

FIVE_INHERIT = ("heavy_tank_chassis_1936", "heavy_tank_chassis_1939", "heavy_tank_chassis_1939_b",
                "light_tank_chassis_1934", "super_heavy_tank_chassis_1934")
KEPT_INHERIT = ("amphibious_tank_chassis_1", "heavy_tank_chassis_1934", "heavy_tank_chassis_1937",
                "land_cruiser_chassis_1", "medium_tank_chassis_1934")
ARCHETYPES_6 = ("amphibious_tank_chassis", "heavy_tank_chassis", "land_cruiser_chassis", "light_tank_chassis",
                "medium_tank_chassis", "super_heavy_tank_chassis")
LEGACY_IN_FILE = ("heavy_tank_chassis_1937", "medium_tank_chassis_1937")
VICKERS_TAIL = "\t# Vickers MIO module"
INHERIT_LINE = "module_slots = inherit"

FIXTURE = helpers.crlf(
    "equipments = {\n"
    "\tlight_tank_chassis = {\n"
    "\t\tis_archetype = yes\n"
    "\t\tmodule_slots = {\n"
    "\t\t\tmain_armament_slot = {\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_small_main_armament\n"
    "\t\t\t\t\ttank_light_casemate_turret_type\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t\tturret_type_slot = {\n"
    "\t\t\t\trequired = yes\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t        tank_light_turret_type\n"
    "\t\t\t\t\ttank_light_casemate_turret_type\n"
    "\t\t\t\t\ttank_light_opentop_turret_type\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t}\t\n"
    "\t}\n"
    "\tlight_tank_chassis_0 = {\n"
    "\t\tarchetype = light_tank_chassis\n"
    "\t\tmodule_slots = inherit\n"
    "\t}\n"
    "\tlight_tank_chassis_1934 = { #also great war tank\n"
    "\t\tarchetype = light_tank_chassis\n"
    "\t\tmodule_slots = inherit # keep me\n"
    "\t\tbuild_cost_ic = 4\n"
    "\t}\n"
    "\tmedium_tank_chassis_1946 = {\n"
    "\t\tmodule_slots = {\n"
    "\t\t\tturret_type_slot = {\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_medium_turret_type\n"
    "\t\t\t\t\ttank_medium_casemate_turret_type\n"
    "\t\t\t\t\toak_vickers_opentop_turret_type\t# Vickers MIO module\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t\tspecial_type_slot_1 = {\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_medium_casemate_turret_type\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t}\n"
    "}\n"
)
FIXTURE_1934_AFTER = helpers.crlf(
    "\tlight_tank_chassis_1934 = { #also great war tank\n"
    "\t\tarchetype = light_tank_chassis\n"
    "\t\tmodule_slots = {\n"
    "\t\t\tmain_armament_slot = {\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_small_main_armament\n"
    "\t\t\t\t\ttank_light_casemate_turret_type\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t\tturret_type_slot = {\n"
    "\t\t\t\trequired = yes\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t        tank_light_turret_type\n"
    "\t\t\t\t\ttank_light_casemate_turret_p40_type\n"
    "\t\t\t\t\ttank_light_opentop_turret_p40_type\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t} # keep me\n"
    "\t\tbuild_cost_ic = 4\n"
    "\t}\n"
)
FIXTURE_SWAPS = {
    "light_tank_chassis_1934": {"tank_light_casemate_turret_type": "tank_light_casemate_turret_p40_type",
                                "tank_light_opentop_turret_type": "tank_light_opentop_turret_p40_type"},
    "medium_tank_chassis_1946": {"tank_medium_casemate_turret_type": "tank_medium_casemate_turret_p130_type",
                                 "oak_vickers_opentop_turret_type": "oak_vickers_opentop_turret_p130_type"},
}


def make_plan(swaps, unreachable=("light_tank_chassis_0",)):
    return tc_model.ClonePlan(variants=(), chassis_swaps=swaps, unreachable=tuple(unreachable))


FIXTURE_PLAN = make_plan(FIXTURE_SWAPS)


def chassis_blocks(text):
    """Chassis name -> Block, for the children of every top-level block, in file order."""
    out = {}
    for root in tc_text.all_blocks(text):
        for blk in tc_text.all_blocks(text, root.open + 1, root.end - 1):
            if blk.name in out:
                raise AssertionError("two blocks named %s" % blk.name)
            out[blk.name] = blk
    return out


def block_text(text, blocks, name):
    blk = blocks[name]
    return text[blk.start:blk.end]


def child(text, parent, name):
    """The one direct child of parent named name."""
    [blk] = [b for b in tc_text.all_blocks(text, parent.open + 1, parent.end - 1) if b.name == name]
    return blk


def slot_texts(text, chassis_blk):
    """[(slot name, slot text)] of the chassis's own module_slots block, in file order."""
    ms = child(text, chassis_blk, "module_slots")
    return [(b.name, text[b.start:b.end]) for b in tc_text.all_blocks(text, ms.open + 1, ms.end - 1)]


def lines_of(seg):
    return seg.split("\n")


def swap_turret_lines(seg, swaps, swapped):
    """seg with each line of its turret slot whose code is an original category swapped to the clone.
    A line-based oracle, independent of tc_chassis. Appends each swapped category to swapped."""
    slot = tc_text.find_block(seg, "turret_type_slot")
    lines = lines_of(seg[slot.start:slot.end])
    for i, line in enumerate(lines):
        code = line.split("#", 1)[0].strip()
        if code in swaps:
            lines[i] = line.replace(code, swaps[code], 1)
            swapped.append(code)
    return seg[:slot.start] + "\n".join(lines) + seg[slot.end:]


def archetype_slots(run, name):
    """The module_slots block text of the archetype of chassis name, in the before text."""
    arch = run.b_blocks[run.ds["chassis"][name]["archetype"]]
    ms = child(run.before, arch, "module_slots")
    return run.before[ms.start:ms.end]


class Run:
    """One transform of the snapshot per test run."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            before = tc_text.read_text(helpers.pristine_root() / tc_paths.CHASSIS_FILE)
            ds = helpers.pristine_ds()
            plan = tc_model.build_plan(ds)
            after = tc_chassis.transform_chassis(before, plan)
            cls.value = types.SimpleNamespace(before=before, after=after, plan=plan, ds=ds,
                                              b_blocks=chassis_blocks(before), a_blocks=chassis_blocks(after))
        return cls.value


def inheriting_swapped(run):
    return sorted(n for n in run.plan.chassis_swaps if run.ds["chassis"][n]["module_slots_inherit"])


def explicit_swapped(run):
    return sorted(n for n in run.plan.chassis_swaps if not run.ds["chassis"][n]["module_slots_inherit"])


class TestChassis(unittest.TestCase):
    def test_swap_keeps_indent_and_comment(self):
        out = tc_chassis.transform_chassis(FIXTURE, FIXTURE_PLAN)
        self.assertIn("\t\t\t\t\toak_vickers_opentop_turret_p130_type\t# Vickers MIO module\r\n", out)
        self.assertIn("\t\t\t\t\ttank_medium_casemate_turret_p130_type\r\n", out)
        self.assertEqual(out.count("\t\t\t        tank_light_turret_type\r\n"), 2)
        self.assertEqual(out.count("\r\n"), FIXTURE.count("\r\n") + 15)

        run = Run.get()
        self.assertEqual(run.before.count("oak_vickers_opentop_turret_type" + VICKERS_TAIL + "\r\n"), 4)
        self.assertEqual(run.after.count("oak_vickers_opentop_turret_type" + VICKERS_TAIL + "\r\n"), 1)
        self.assertEqual(run.after.count("\t\t\t\t\toak_vickers_opentop_turret_p130_type" + VICKERS_TAIL + "\r\n"), 3)
        changed = 0
        for name in explicit_swapped(run):
            swaps = run.plan.chassis_swaps[name]
            before = lines_of(dict(slot_texts(run.before, run.b_blocks[name]))["turret_type_slot"])
            after = lines_of(dict(slot_texts(run.after, run.a_blocks[name]))["turret_type_slot"])
            self.assertEqual(len(after), len(before), name)
            for old, new in zip(before, after):
                code = old.split("#", 1)[0].strip()
                if code in swaps:
                    changed += 1
                    head, tail = old.split(code, 1)
                    self.assertEqual(new, head + swaps[code] + tail, name)
                else:
                    self.assertEqual(new, old, name)
        self.assertEqual(changed, sum(len(run.plan.chassis_swaps[n]) for n in explicit_swapped(run)))
        self.assertEqual(changed, 113)

    def test_inherit_chassis_gets_explicit_block(self):
        out = tc_chassis.transform_chassis(FIXTURE, FIXTURE_PLAN)
        blocks = chassis_blocks(out)
        self.assertEqual(out[tc_text.line_start(out, blocks["light_tank_chassis_1934"].start):
                             tc_text.line_end(out, blocks["light_tank_chassis_1934"].end - 1)], FIXTURE_1934_AFTER)

        run = Run.get()
        self.assertEqual(inheriting_swapped(run), sorted(FIVE_INHERIT))
        for name in FIVE_INHERIT:
            before = block_text(run.before, run.b_blocks, name)
            self.assertEqual(before.count(INHERIT_LINE), 1, name)
            self.assertNotIn(INHERIT_LINE, block_text(run.after, run.a_blocks, name), name)
            ms = child(run.after, run.a_blocks[name], "module_slots")
            self.assertTrue(run.after.startswith("\t\tmodule_slots = {", tc_text.line_start(run.after, ms.start)), name)
            source = archetype_slots(run, name)
            swaps = run.plan.chassis_swaps[name]
            slot = tc_text.find_block(source, "turret_type_slot")
            body = source[slot.start:slot.end]
            for old, new in swaps.items():
                self.assertEqual(body.count(old + "\r\n"), 1, (name, old))
                body = body.replace(old + "\r\n", new + "\r\n")
            want = source[:slot.start] + body + source[slot.end:]
            self.assertNotEqual(want, source, name)
            self.assertEqual(run.after[ms.start:ms.end], want, name)
            self.assertEqual(block_text(run.after, run.a_blocks, name),
                             before.replace(INHERIT_LINE, want, 1), name)
        self.assertEqual(sorted(n for n in run.b_blocks if run.ds["chassis"][n]["module_slots_inherit"]),
                         sorted(FIVE_INHERIT + KEPT_INHERIT))
        for name in KEPT_INHERIT:
            self.assertEqual(block_text(run.after, run.a_blocks, name), block_text(run.before, run.b_blocks, name))
            self.assertIn("\t\t" + INHERIT_LINE + "\r\n", block_text(run.after, run.a_blocks, name), name)

    def test_archetype_legacy_amphibious_untouched(self):
        out = tc_chassis.transform_chassis(FIXTURE, FIXTURE_PLAN)
        before, after = chassis_blocks(FIXTURE), chassis_blocks(out)
        for name in ("light_tank_chassis", "light_tank_chassis_0"):
            self.assertEqual(block_text(out, after, name), block_text(FIXTURE, before, name), name)

        run = Run.get()
        self.assertEqual(len(run.plan.unreachable), 15)
        kept = sorted(n for n in run.b_blocks
                      if run.ds["chassis"][n]["is_archetype"] or n in run.plan.unreachable
                      or n.startswith("land_cruiser_chassis") or n == "amphibious_tank_chassis_1")
        self.assertEqual(kept, sorted(ARCHETYPES_6 + LEGACY_IN_FILE + ("amphibious_tank_chassis_1", "land_cruiser_chassis_1")))
        for name in kept:
            self.assertNotIn(name, run.plan.chassis_swaps, name)
            self.assertEqual(block_text(run.after, run.a_blocks, name), block_text(run.before, run.b_blocks, name), name)
        for name in run.plan.unreachable:
            if name not in run.b_blocks:
                self.assertNotEqual(run.ds["chassis"][name]["file"], tc_paths.CHASSIS_FILE, name)
        self.assertEqual(sum(1 for n in run.plan.unreachable if n in run.b_blocks), 2)

        heavy = {"tank_heavy_casemate_turret_type": "tank_heavy_casemate_turret_p200_type"}
        light = {"tank_light_casemate_turret_type": "tank_light_casemate_turret_p40_type"}
        for name, swaps, unreachable in (("heavy_tank_chassis", heavy, ()),
                                         ("heavy_tank_chassis_1937", heavy, run.plan.unreachable),
                                         ("amphibious_tank_chassis_1", light, ()),
                                         ("land_cruiser_chassis_1", heavy, ())):
            with self.assertRaises(PreconditionError) as cm:
                tc_chassis.transform_chassis(run.before, make_plan({name: swaps}, unreachable))
            self.assertIn(name, str(cm.exception))
        for name in ("light_tank_chassis", "light_tank_chassis_0"):
            with self.assertRaises(PreconditionError) as cm:
                tc_chassis.transform_chassis(FIXTURE, make_plan({name: FIXTURE_SWAPS["light_tank_chassis_1934"]}))
            self.assertIn(name, str(cm.exception))

    def test_other_slots_unchanged(self):
        out = tc_chassis.transform_chassis(FIXTURE, FIXTURE_PLAN)
        blocks = chassis_blocks(out)
        medium = dict(slot_texts(out, blocks["medium_tank_chassis_1946"]))
        self.assertIn("\t\t\t\t\ttank_medium_casemate_turret_type\r\n", medium["special_type_slot_1"])
        light = dict(slot_texts(out, blocks["light_tank_chassis_1934"]))
        self.assertIn("\t\t\t\t\ttank_light_casemate_turret_type\r\n", light["main_armament_slot"])

        run = Run.get()
        for name in sorted(run.plan.chassis_swaps):
            if name in FIVE_INHERIT:
                arch = run.b_blocks[run.ds["chassis"][name]["archetype"]]
                source = slot_texts(run.before, arch)
            else:
                source = slot_texts(run.before, run.b_blocks[name])
            got = slot_texts(run.after, run.a_blocks[name])
            self.assertEqual([n for n, _ in got], [n for n, _ in source], name)
            self.assertIn(tc_model.TURRET_SLOT, dict(got), name)
            for (slot, new), (_, old) in zip(got, source):
                if slot == tc_model.TURRET_SLOT:
                    self.assertNotEqual(new, old, name)
                else:
                    self.assertEqual(new, old, (name, slot))

    def test_turret_lists_differ_only_by_swaps(self):
        light = ["tank_light_turret_type", "tank_light_casemate_turret_type", "tank_light_opentop_turret_type"]
        self.assertEqual(tc_chassis.turret_allowed(FIXTURE, "light_tank_chassis_1934"), light)
        self.assertEqual(tc_chassis.turret_allowed(FIXTURE, "light_tank_chassis"), light)
        self.assertEqual(tc_chassis.turret_allowed(FIXTURE, "medium_tank_chassis_1946"),
                         ["tank_medium_turret_type", "tank_medium_casemate_turret_type", "oak_vickers_opentop_turret_type"])
        out = tc_chassis.transform_chassis(FIXTURE, FIXTURE_PLAN)
        self.assertEqual(tc_chassis.turret_allowed(out, "light_tank_chassis_1934"),
                         ["tank_light_turret_type", "tank_light_casemate_turret_p40_type", "tank_light_opentop_turret_p40_type"])
        self.assertEqual(tc_chassis.turret_allowed(out, "light_tank_chassis_0"), light)

        run = Run.get()
        self.assertEqual(list(run.a_blocks), list(run.b_blocks))
        self.assertEqual(len(run.b_blocks), 83)
        empty = []
        for name in run.b_blocks:
            before = tc_chassis.turret_allowed(run.before, name)
            ds_allowed = run.ds["chassis"][name]["slots"].get(tc_model.TURRET_SLOT, {}).get("allowed", [])
            self.assertEqual(before, ds_allowed, name)
            if not before:
                empty.append(name)
            swaps = run.plan.chassis_swaps.get(name, {})
            self.assertTrue(set(swaps) <= set(before), name)
            self.assertEqual(tc_chassis.turret_allowed(run.after, name), [swaps.get(c, c) for c in before], name)
        self.assertEqual(empty, ["land_cruiser_chassis", "land_cruiser_chassis_1"])

    def test_snapshot_file_only_additions_swaps_and_five_inherit_lines(self):
        run = Run.get()
        swapped, inherit_lines, added = [], 0, 0
        want = run.before
        for name in sorted(run.plan.chassis_swaps, key=lambda n: run.b_blocks[n].start, reverse=True):
            blk = run.b_blocks[name]
            seg = run.before[blk.start:blk.end]
            swaps = run.plan.chassis_swaps[name]
            if INHERIT_LINE in seg:
                self.assertEqual(seg.count(INHERIT_LINE), 1, name)
                source = archetype_slots(run, name)
                seg = seg.replace(INHERIT_LINE, swap_turret_lines(source, swaps, swapped), 1)
                inherit_lines += 1
                added += source.count("\n")
            else:
                seg = swap_turret_lines(seg, swaps, swapped)
            want = want[:blk.start] + seg + want[blk.end:]
        self.assertEqual(run.after, want)
        self.assertEqual(inherit_lines, 5)
        self.assertEqual(len(swapped), 123)
        self.assertEqual(len(swapped), sum(len(s) for s in run.plan.chassis_swaps.values()))
        self.assertEqual(run.after.count("\n") - run.before.count("\n"), added)
        self.assertEqual(added, 71 + 3 * 93 + 105)
        self.assertEqual(run.after.count("\n"), run.after.count("\r\n"))
        self.assertEqual(run.after.count("\r"), run.after.count("\r\n"))
        self.assertEqual(run.after.startswith("\ufeff"), run.before.startswith("\ufeff"))
        self.assertEqual(run.after[-2:], run.before[-2:])

    def test_precondition_changed_tree_raises(self):
        run = Run.get()
        with self.assertRaises(PreconditionError):
            tc_chassis.transform_chassis(run.after, run.plan)

        def replace_in(name, old, new):
            blk = run.b_blocks[name]
            body = run.before[blk.start:blk.end]
            self.assertIn(old, body)
            return run.before[:blk.start] + body.replace(old, new, 1) + run.before[blk.end:]

        early = "\t\t\t\t\ttank_medium_casemate_turret_early_type\r\n"
        cases = {
            "medium_tank_chassis_1940": replace_in("medium_tank_chassis_1940", early, ""),
            "medium_tank_chassis_1939": replace_in(
                "medium_tank_chassis_1939", early, early + "\t\t\t\t\ttank_medium_casemate_turret_early_p104_type\r\n"),
            "medium_tank_chassis_1938_b": replace_in("medium_tank_chassis_1938_b", early, early + early),
            "heavy_tank_chassis_1936": replace_in("heavy_tank_chassis", "\t\t\t\t\ttank_heavy_casemate_turret_type\r\n", ""),
            "light_tank_chassis_1934": replace_in("light_tank_chassis_1934", "\t\tmodule_slots = inherit",
                                                  "\t\t\tmodule_slots = inherit"),
        }
        for name, text in cases.items():
            with self.assertRaises(PreconditionError) as cm:
                tc_chassis.transform_chassis(text, run.plan)
            self.assertIn(name, str(cm.exception))
        swaps = dict(run.plan.chassis_swaps, no_such_chassis={"a_type": "a_p10_type"})
        with self.assertRaises(PreconditionError) as cm:
            tc_chassis.transform_chassis(run.before, make_plan(swaps, run.plan.unreachable))
        self.assertIn("no_such_chassis", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
