"""Task 8B tests: gun modules, chassis lists and turret grants (spec 13.2, 13.2.4, 13.2.12; ruling of 2026-12-03).
All reads go through the pristine snapshot, never the live tree."""
import dataclasses
import difflib
import re
import sys
import types
import unittest
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_chassis  # noqa: E402
import tc_gunmods  # noqa: E402
import tc_guns  # noqa: E402
import tc_model  # noqa: E402
import tc_modules  # noqa: E402
import tc_paths  # noqa: E402
import tc_text  # noqa: E402
from tc_guns import GunCopy, GunPlan  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

NON_PLAIN = ("amphibious", "anti_air", "anti_tank", "artillery", "flame", "rocket")
FORBID_LINE = "\t\tforbid_equipment_type = { amphibious anti_air anti_tank artillery flame rocket }\r\n"
BAR_LINE = "\t\tforbid_equipment_type_exact_match = armor\r\n"
INHERIT_LINE = "module_slots = inherit"
EXPLICIT_3 = ("amphibious_tank_chassis_1", "heavy_tank_chassis_1934", "medium_tank_chassis_1934")
ARCHETYPES_6 = ("amphibious_tank_chassis", "heavy_tank_chassis", "land_cruiser_chassis", "light_tank_chassis",
                "medium_tank_chassis", "super_heavy_tank_chassis")
LEGACY_IN_FILE = ("heavy_tank_chassis_1937", "medium_tank_chassis_1937")
TURRET_GRANTS = {
    "tank_heavy_advanced_three_man_tank_turret": ("tank_heavy_main_armament_p244",),
    "tank_heavy_four_man_tank_turret": ("tank_heavy_main_armament_p190", "tank_very_heavy_main_armament_p190"),
    "tank_medium_advanced_three_man_tank_turret": ("tank_heavy_main_armament_p127",),
    "tank_medium_improved_three_man_tank_turret": ("tank_medium_main_armament_p91",),
}

MOD_FIXTURE = helpers.crlf(
    "equipment_modules = {\n"
    "\ttank_test_cannon = {\n"
    "\t\tabbreviation = \"tc\"\n"
    "\t\tcategory = tank_test_armament\n"
    "\t\tsfx = sfx_ui_sd_module_turret # keep\n"
    "\t\tallow_equipment_type = anti_tank\n"
    "\n"
    "\t\tadd_stats = {\n"
    "\t\t\tbuild_cost_ic = 4\n"
    "\t\t}\n"
    "\t\tcan_convert_from = {\n"
    "\t\t\tmodule_category = tank_test_armament\n"
    "\t\t\tconvert_cost_ic = 5\n"
    "\t\t}\n"
    "\t}\n"
    "\ttank_test_cannon_2 = {\n"
    "\t\tcategory = tank_test_armament\n"
    "\t\tparent = tank_test_cannon\n"
    "\t\tsfx = sfx_ui_sd_module_turret\n"
    "\t\tcan_convert_from = {\n"
    "\t\t\tmodule_category = tank_test_armament\n"
    "\t\t\tconvert_cost_ic = 3.5\n"
    "\t\t}\n"
    "\t}\n"
    "\ttank_uncovered_cannon = {\n"
    "\t\tcategory = tank_test_armament\n"
    "\t\tsfx = sfx_ui_sd_module_turret\n"
    "\t\tcan_convert_from = {\n"
    "\t\t\tmodule_category = tank_test_armament\n"
    "\t\t\tconvert_cost_ic = 9\n"
    "\t\t}\n"
    "\t}\n"
    "\ttank_test_turret = {\n"
    "\t\tcategory = tank_test_turret_type\n"
    "\t\tallowed_module_categories = {\n"
    "\t\t\tmain_armament_slot = {\n"
    "\t\t\t    tank_test_armament\t# shared family\n"
    "\t\t\t\ttank_other_armament\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t}\n"
    "}\n"
)
MOD_COPIES = (
    GunCopy("tank_test_cannon", 91, "tank_test_cannon_p91", "tank_test_armament_p91", 50, 154, True,
            ("fixture_chassis_b",), ("tank_test_turret",)),
    GunCopy("tank_test_cannon", 40, "tank_test_cannon_p40", "tank_test_armament_p40", 50, 68, False,
            ("fixture_chassis_a",), ()),
    GunCopy("tank_test_cannon_2", 91, "tank_test_cannon_2_p91", "tank_test_armament_p91", 35, 154, True,
            ("fixture_chassis_b",), ("tank_test_turret",)),
    GunCopy("tank_test_cannon_2", 40, "tank_test_cannon_2_p40", "tank_test_armament_p40", 35, 68, False,
            ("fixture_chassis_a",), ()),
)
MOD_AFTER_CANNON = helpers.crlf(
    "\ttank_test_cannon = {\n"
    "\t\tabbreviation = \"tc\"\n"
    "\t\tcategory = tank_test_armament\n"
    "\t\tsfx = sfx_ui_sd_module_turret # keep\n"
    "\t\tforbid_equipment_type_exact_match = armor\n"
    "\t\tallow_equipment_type = anti_tank\n"
    "\n"
    "\t\tadd_stats = {\n"
    "\t\t\tbuild_cost_ic = 4\n"
    "\t\t}\n"
    "\t\tcan_convert_from = {\n"
    "\t\t\tmodule_category = tank_test_armament\n"
    "\t\t\tconvert_cost_ic = 5\n"
    "\t\t}\n"
    "\t}\n"
    "\ttank_test_cannon_p40 = {\n"
    "\t\tabbreviation = \"tc\"\n"
    "\t\tcategory = tank_test_armament_p40\n"
    "\t\tsfx = sfx_ui_sd_module_turret # keep\n"
    "\t\tforbid_equipment_type = { amphibious anti_air anti_tank artillery flame rocket }\n"
    "\t\tallow_equipment_type = anti_tank\n"
    "\n"
    "\t\tadd_stats = {\n"
    "\t\t\tbuild_cost_ic = 4\n"
    "\t\t}\n"
    "\t\tcan_convert_from = {\n"
    "\t\t\tmodule_category = tank_test_armament_p40\n"
    "\t\t\tconvert_cost_ic = -1.8\n"
    "\t\t}\n"
    "\t}\n"
    "\ttank_test_cannon_p91 = {\n"
    "\t\tabbreviation = \"tc\"\n"
    "\t\tcategory = tank_test_armament_p91\n"
    "\t\tsfx = sfx_ui_sd_module_turret # keep\n"
    "\t\tforbid_equipment_type = { amphibious anti_air anti_tank artillery flame rocket }\n"
    "\t\tallow_equipment_type = anti_tank\n"
    "\n"
    "\t\tadd_stats = {\n"
    "\t\t\tbuild_cost_ic = 4\n"
    "\t\t}\n"
    "\t\tcan_convert_from = {\n"
    "\t\t\tmodule_category = tank_test_armament_p91\n"
    "\t\t\tconvert_cost_ic = -10.4\n"
    "\t\t}\n"
    "\t}\n"
    "\ttank_test_cannon_2 = {\n"
)
MOD_AFTER_TURRET = helpers.crlf(
    "\t\t\tmain_armament_slot = {\n"
    "\t\t\t    tank_test_armament\t# shared family\n"
    "\t\t\t    tank_test_armament_p91\t# shared family\n"
    "\t\t\t\ttank_other_armament\n"
    "\t\t\t}\n"
)

CHASSIS_FIXTURE = helpers.crlf(
    "equipments = {\n"
    "\tmedium_tank_chassis = {\n"
    "\t\tis_archetype = yes\n"
    "\t\tmodule_slots = {\n"
    "\t\t\tmain_armament_slot = {\n"
    "\t\t\t\trequired = yes\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_small_main_armament\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t\tturret_type_slot = {\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_medium_turret_type\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t}\t\n"
    "\t}\n"
    "\tmedium_tank_chassis_1934 = {\n"
    "\t\tarchetype = medium_tank_chassis\n"
    "\t\tmodule_slots = inherit # keep me\n"
    "\t}\n"
    "\tmedium_tank_chassis_1936 = {\n"
    "\t\tarchetype = medium_tank_chassis\n"
    "\t\tmodule_slots = {\n"
    "\t\t\tmain_armament_slot = {\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t    tank_small_main_armament   # small guns\n"
    "\t\t\t\t\ttank_medium_main_armament\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t\tturret_type_slot = {\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_medium_turret_type\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t}\n"
    "\tmedium_tank_chassis_1937 = {\n"
    "\t\tarchetype = medium_tank_chassis\n"
    "\t\tmodule_slots = inherit\n"
    "\t}\n"
    "\tmedium_tank_chassis_1938 = {\n"
    "\t\tarchetype = medium_tank_chassis\n"
    "\t\tparent = medium_tank_chassis_1934\n"
    "\t\tmodule_slots = inherit\n"
    "\t}\n"
    "\tmedium_tank_chassis_1939 = {\n"
    "\t\tarchetype = medium_tank_chassis\n"
    "\t\tparent = medium_tank_chassis_1936\n"
    "\t\tmodule_slots = inherit\n"
    "\t}\n"
    "}\n"
)
CHASSIS_1934_AFTER = helpers.crlf(
    "\tmedium_tank_chassis_1934 = {\n"
    "\t\tarchetype = medium_tank_chassis\n"
    "\t\tmodule_slots = {\n"
    "\t\t\tmain_armament_slot = {\n"
    "\t\t\t\trequired = yes\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_small_main_armament\n"
    "\t\t\t\t\ttank_small_main_armament_p61\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t\tturret_type_slot = {\n"
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t\ttank_medium_turret_type\n"
    "\t\t\t\t}\n"
    "\t\t\t}\n"
    "\t\t} # keep me\n"
    "\t}\n"
)
CHASSIS_1936_LIST_AFTER = helpers.crlf(
    "\t\t\t\tallowed_module_categories = {\n"
    "\t\t\t\t    tank_small_main_armament   # small guns\n"
    "\t\t\t\t    tank_small_main_armament_p70   # small guns\n"
    "\t\t\t\t\ttank_medium_main_armament\n"
    "\t\t\t\t\ttank_medium_main_armament_p70\n"
    "\t\t\t\t}\n"
)
TURRET = "tank_medium_one_man_tank_turret"


def _exact(gun, family, price10, chassis):
    return GunCopy(gun, price10, "%s_p%d" % (gun, price10), "%s_p%d" % (family, price10), 30,
                   tc_model.discount10(price10), False, (chassis,), ())


CHASSIS_COPIES = (
    _exact("tank_small_cannon", "tank_small_main_armament", 61, "medium_tank_chassis_1934"),
    _exact("tank_heavy_machine_gun", "tank_small_main_armament", 61, "medium_tank_chassis_1934"),
    _exact("tank_small_cannon", "tank_small_main_armament", 70, "medium_tank_chassis_1936"),
    _exact("tank_medium_cannon_2", "tank_medium_main_armament", 70, "medium_tank_chassis_1936"),
    _exact("tank_small_cannon", "tank_small_main_armament", 80, "medium_tank_chassis_1938"),
    GunCopy("tank_medium_cannon_2", 91, "tank_medium_cannon_2_p91", "tank_medium_main_armament_p91", 50, 154, True,
            ("medium_tank_chassis_1936",), (TURRET,)),
)
CHASSIS_IN_SCOPE = ("medium_tank_chassis_1934", "medium_tank_chassis_1936", "medium_tank_chassis_1938",
                    "medium_tank_chassis_1939")


def make_gplan(copies, in_scope=(), turret=TURRET):
    offers = {(name, turret): () for name in in_scope}
    return GunPlan(copies=tuple(copies), offers=offers, renames=(), design_paths=frozenset(), duplicates=(), kept=())


MOD_GPLAN = make_gplan(MOD_COPIES)
CHASSIS_GPLAN = make_gplan(CHASSIS_COPIES, CHASSIS_IN_SCOPE)


class Run:
    """One Task 5, Task 6 and Task 8B transform of the snapshot per test run."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            root = helpers.pristine_root()
            ds = helpers.pristine_ds()
            plan = tc_model.build_plan(ds)
            gplan = tc_guns.build_gun_plan(ds, plan)
            non_plain = tc_guns.non_plain_types(ds)
            main, _ = tc_modules.transform_modules(tc_text.read_text(root / tc_paths.MODULE_FILES[0]),
                                                   tc_text.read_text(root / tc_paths.MODULE_FILES[1]), plan)
            chassis = tc_chassis.transform_chassis(tc_text.read_text(root / tc_paths.CHASSIS_FILE), plan)
            cls.value = types.SimpleNamespace(
                ds=ds, plan=plan, gplan=gplan, non_plain=non_plain, main=main, chassis=chassis,
                out_main=tc_gunmods.transform_gun_modules(main, gplan, non_plain),
                out_chassis=tc_gunmods.transform_gun_chassis(chassis, gplan))
        return cls.value


def block(text, name):
    blk = tc_text.find_block(text, name)
    if blk is None:
        raise AssertionError("no block %s" % name)
    return blk


def block_lines(text, name):
    """The block's whole lines, key line to closing brace line, line ends included."""
    blk = block(text, name)
    return text[tc_text.line_start(text, blk.start):tc_text.line_end(text, blk.end - 1)]


def module_names(text):
    root = block(text, "equipment_modules")
    return [b.name for b in tc_text.all_blocks(text, root.open + 1, root.end - 1)]


def chassis_blocks(text):
    """Chassis name -> Block, for the children of every top-level block, in file order."""
    out = {}
    for root in tc_text.all_blocks(text):
        for blk in tc_text.all_blocks(text, root.open + 1, root.end - 1):
            out[blk.name] = blk
    return out


def replace_in_block(text, name, old, new):
    blk = block(text, name)
    body = text[blk.start:blk.end]
    if old not in body:
        raise AssertionError("%r not in %s" % (old, name))
    return text[:blk.start] + body.replace(old, new, 1) + text[blk.end:]


def family_of(ds, c):
    return ds["modules"][c.gun]["category"]


def copy_oracle(original, c, family, forbid_line):
    """A line-based oracle of one copy block: key, category, entry category and price replaced, a `parent =` value
    remapped to its copy at the same price (`<parent>_p<price>`), forbid line after sfx."""
    lines = original.splitlines(True)
    seen = defaultdict(int)
    out = []
    for i, line in enumerate(lines):
        if i == 0:
            if not line.startswith("\t%s = {" % c.gun):
                raise AssertionError(line)
            line = line.replace(c.gun, c.name, 1)
        elif re.match(r"[ \t]*category[ \t]*=", line):
            seen["category"] += 1
            line = line.replace(family, c.category, 1)
        elif re.match(r"[ \t]*module_category[ \t]*=", line):
            seen["module_category"] += 1
            line = line.replace(family, c.category, 1)
        elif re.match(r"[ \t]*convert_cost_ic[ \t]*=", line):
            seen["convert_cost_ic"] += 1
            line = re.sub(r"(=[ \t]*)-?[\d.]+", lambda m: m.group(1) + tc_model.fmt10(c.entry10), line, count=1)
        elif re.match(r"[ \t]*parent[ \t]*=", line):
            line = re.sub(r"(=[ \t]*)([^\s#]+)", lambda m: "%s%s_p%d" % (m.group(1), m.group(2), c.price10), line,
                          count=1)
        out.append(line)
        if re.match(r"[ \t]*sfx[ \t]*=", line):
            seen["sfx"] += 1
            out.append(forbid_line)
    if dict(seen) != {"category": 1, "module_category": 1, "convert_cost_ic": 1, "sfx": 1}:
        raise AssertionError((c.name, dict(seen)))
    return "".join(out)


def insert_after_line(seg, pattern, new_line):
    """seg with new_line after the one line that matches pattern."""
    lines = seg.splitlines(True)
    hits = [i for i, line in enumerate(lines) if re.match(pattern, line)]
    if len(hits) != 1:
        raise AssertionError((pattern, len(hits)))
    return "".join(lines[:hits[0] + 1] + [new_line] + lines[hits[0] + 1:])


def add_after_family(seg, families, added):
    """seg with, after each line of its first main_armament_slot block whose code is a family, one copy of that line
    per category with the family word replaced. Appends (family, category) to added for each line."""
    slot = tc_text.find_block(seg, "main_armament_slot")
    out = []
    for line in seg[slot.start:slot.end].split("\n"):
        out.append(line)
        code = line.split("#", 1)[0].strip()
        for cat in families.get(code, ()):
            out.append(line.replace(code, cat, 1))
            added.append((code, cat))
    return seg[:slot.start] + "\n".join(out) + seg[slot.end:]


def chassis_targets(ds, gplan):
    """Chassis -> family -> sorted categories, from the exact copies only."""
    out = defaultdict(lambda: defaultdict(set))
    for c in gplan.copies:
        if not c.shared:
            for name in c.chassis:
                out[name][family_of(ds, c)].add(c.category)
    return {n: {f: sorted(cats) for f, cats in fams.items()} for n, fams in out.items()}


def chassis_oracle(run):
    """The expected chassis text, by lines: copy lines after family lines, inherit lines replaced by the archetype's
    block with the copy lines. Returns (text, added pairs, chassis made explicit)."""
    before = run.chassis
    blocks = chassis_blocks(before)
    targets = chassis_targets(run.ds, run.gplan)
    want, added, explicit = before, [], []
    for name in sorted(targets, key=lambda n: blocks[n].start, reverse=True):
        blk = blocks[name]
        seg = before[blk.start:blk.end]
        pairs = []
        if INHERIT_LINE in seg:
            arch = blocks[run.ds["chassis"][name]["archetype"]]
            ms = tc_text.find_block(before, "module_slots", arch.open + 1, arch.end - 1)
            seg = seg.replace(INHERIT_LINE, add_after_family(before[ms.start:ms.end], targets[name], pairs), 1)
            explicit.append(name)
        else:
            seg = add_after_family(seg, targets[name], pairs)
        added += [(name,) + p for p in pairs]
        want = want[:blk.start] + seg + want[blk.end:]
    return want, added, sorted(explicit)


class TestGunModules(unittest.TestCase):
    def test_copy_is_copy_with_replacements(self):
        out = tc_gunmods.transform_gun_modules(MOD_FIXTURE, MOD_GPLAN, NON_PLAIN)
        start = out.index("\ttank_test_cannon = {")
        self.assertEqual(out[start:start + len(MOD_AFTER_CANNON)], MOD_AFTER_CANNON)
        self.assertIn("\t\t\tconvert_cost_ic = -3.3\r\n", block_lines(out, "tank_test_cannon_2_p40"))
        self.assertIn("\t\t\tconvert_cost_ic = -11.9\r\n", block_lines(out, "tank_test_cannon_2_p91"))
        self.assertIn("\t\tparent = tank_test_cannon_p91\r\n", block_lines(out, "tank_test_cannon_2_p91"))

        run = Run.get()
        self.assertEqual(len(run.gplan.copies), 334)
        for c in run.gplan.copies:
            want = copy_oracle(block_lines(run.main, c.gun), c, family_of(run.ds, c), FORBID_LINE)
            self.assertEqual(block_lines(run.out_main, c.name), want, c.name)
        copy_names = {c.name for c in run.gplan.copies}
        old, new = module_names(run.main), module_names(run.out_main)
        self.assertEqual([n for n in new if n not in copy_names], old)
        for gun in sorted({c.gun for c in run.gplan.copies}):
            copies = sorted(run.gplan.copies_of(gun), key=lambda c: c.price10)
            i = new.index(gun)
            self.assertEqual(new[i + 1:i + 1 + len(copies)], [c.name for c in copies], gun)
            pos = tc_text.line_end(run.out_main, block(run.out_main, gun).end - 1)
            for c in copies:
                self.assertTrue(run.out_main.startswith("\t%s = {\r\n" % c.name, pos), c.name)
                pos = tc_text.line_end(run.out_main, block(run.out_main, c.name).end - 1)

    def test_copy_parent_points_at_same_price_parent_copy(self):
        out = tc_gunmods.transform_gun_modules(MOD_FIXTURE, MOD_GPLAN, NON_PLAIN)
        for price in (40, 91):
            text = block_lines(out, "tank_test_cannon_2_p%d" % price)
            self.assertEqual(re.findall(r"(?m)^[ \t]*parent[ \t]*=[ \t]*(\S+)", text), ["tank_test_cannon_p%d" % price])
            self.assertIn("\t\tcategory = tank_test_armament_p%d\r\n\t\tparent = tank_test_cannon_p%d\r\n" % (price, price),
                          text)
            self.assertNotIn("parent", block_lines(out, "tank_test_cannon_p%d" % price))
        self.assertIn("\t\tparent = tank_test_cannon\r\n", block_lines(out, "tank_test_cannon_2"))
        missing = make_gplan(c for c in MOD_COPIES if c.name != "tank_test_cannon_p40")
        with self.assertRaises(PreconditionError) as cm:
            tc_gunmods.transform_gun_modules(MOD_FIXTURE, missing, NON_PLAIN)
        self.assertIn("tank_test_cannon_2_p40", str(cm.exception))
        self.assertIn("tank_test_armament_p40", str(cm.exception))
        other = MOD_FIXTURE
        for _ in range(2):
            other = replace_in_block(other, "tank_test_cannon_2", "= tank_test_armament\r\n", "= tank_other_armament\r\n")
        other_copies = [c for c in MOD_COPIES if c.gun != "tank_test_cannon_2"] + [
            dataclasses.replace(c, category=c.category.replace("tank_test_armament", "tank_other_armament"), turrets=(),
                                shared=False)
            for c in MOD_COPIES if c.gun == "tank_test_cannon_2"]
        with self.assertRaises(PreconditionError) as cm:
            tc_gunmods.transform_gun_modules(other, make_gplan(other_copies), NON_PLAIN)
        self.assertIn("tank_test_cannon_2_p40", str(cm.exception))
        self.assertIn("tank_other_armament_p40", str(cm.exception))

        run = Run.get()
        parent_re = r"(?m)^[ \t]*parent[ \t]*=[ \t]*([^\s#]+)"
        parents = {}
        for gun in sorted({c.gun for c in run.gplan.copies}):
            found = re.findall(parent_re, block_lines(run.main, gun))
            if found:
                [parents[gun]] = found
                self.assertIn("\t\tparent = %s\r\n" % parents[gun], block_lines(run.out_main, gun), gun)
        self.assertEqual(parents, {"tank_small_cannon_2": "tank_small_cannon", "tank_heavy_cannon_2": "tank_heavy_cannon"})
        by_name = {c.name: c for c in run.gplan.copies}
        counts = defaultdict(int)
        for c in run.gplan.copies:
            found = re.findall(parent_re, block_lines(run.out_main, c.name))
            if c.gun not in parents:
                self.assertEqual(found, [], c.name)
                continue
            want = "%s_p%d" % (parents[c.gun], c.price10)
            self.assertEqual(found, [want], c.name)
            twin = by_name[want]
            self.assertEqual((twin.price10, twin.category, twin.shared, twin.turrets),
                             (c.price10, c.category, c.shared, c.turrets), c.name)
            counts[c.gun] += 1
        self.assertEqual(dict(counts), {"tank_small_cannon_2": 36, "tank_heavy_cannon_2": 16})

    def test_copy_entry_is_k_minus_d(self):
        out = tc_gunmods.transform_gun_modules(MOD_FIXTURE, MOD_GPLAN, NON_PLAIN)
        self.assertIn("\t\t\tconvert_cost_ic = -1.8\r\n", block_lines(out, "tank_test_cannon_p40"))
        self.assertIn("\t\t\tconvert_cost_ic = -10.4\r\n", block_lines(out, "tank_test_cannon_p91"))

        run = Run.get()
        hv3 = block_lines(run.out_main, "tank_high_velocity_cannon_3_p127")
        self.assertIn("\t\t\tmodule_category = tank_medium_main_armament_p127\r\n\t\t\tconvert_cost_ic = -15.5\r\n", hv3)
        shared = block_lines(run.out_main, "tank_high_velocity_cannon_3_p91")
        self.assertIn("\t\t\tmodule_category = tank_medium_main_armament_p91\r\n\t\t\tconvert_cost_ic = -9.4\r\n", shared)
        self.assertIsNone(tc_text.find_block(run.out_main, "tank_high_velocity_cannon_3_p115"))
        for c in run.gplan.copies:
            text = block_lines(run.out_main, c.name)
            self.assertEqual(re.findall(r"(?m)^[ \t]*convert_cost_ic = (\S+)\r$", text), [tc_model.fmt10(c.k10 - c.d10)],
                             c.name)
            self.assertEqual(re.findall(r"(?m)^[ \t]*module_category = (\S+)\r$", text), [c.category], c.name)
            self.assertEqual(text.count("can_convert_from"), 1, c.name)

    def test_uncovered_gun_untouched(self):
        out = tc_gunmods.transform_gun_modules(MOD_FIXTURE, MOD_GPLAN, NON_PLAIN)
        self.assertEqual(block_lines(out, "tank_uncovered_cannon"), block_lines(MOD_FIXTURE, "tank_uncovered_cannon"))
        self.assertNotIn("tank_uncovered_cannon_p", out)

        run = Run.get()
        self.assertEqual(tc_guns.uncovered_guns(run.ds), ("heavy_smoothbore_cannon",))
        before = block_lines(run.main, "heavy_smoothbore_cannon")
        self.assertEqual(block_lines(run.out_main, "heavy_smoothbore_cannon"), before)
        self.assertNotIn("forbid_equipment_type_exact_match", before)
        self.assertNotIn("heavy_smoothbore_cannon_p", run.out_main)
        self.assertEqual(run.out_main.count("heavy_smoothbore_cannon"), run.main.count("heavy_smoothbore_cannon"))

    def test_copy_carries_non_plain_forbid_block(self):
        run = Run.get()
        self.assertEqual(run.non_plain, NON_PLAIN)
        for c in run.gplan.copies:
            text = block_lines(run.out_main, c.name)
            self.assertEqual(text.count(FORBID_LINE), 1, c.name)
            self.assertEqual(text.count("forbid_equipment_type"), 1, c.name)
            self.assertNotIn("forbid_equipment_type_exact_match", text, c.name)
            self.assertRegex(text, r"\n[ \t]*sfx = [^\n]*\n" + re.escape(FORBID_LINE), c.name)
        self.assertEqual(run.out_main.count(FORBID_LINE), len(run.gplan.copies))
        self.assertEqual(run.main.count(FORBID_LINE), 0)

        for bad in ((), ("armor", "anti_tank")):
            with self.assertRaises(ValueError):
                tc_gunmods.transform_gun_modules(MOD_FIXTURE, MOD_GPLAN, bad)
        text = replace_in_block(MOD_FIXTURE, "tank_test_cannon_2", "\t\tsfx = sfx_ui_sd_module_turret\r\n",
                                "\t\tsfx = sfx_ui_sd_module_turret\r\n\t\tforbid_equipment_type = { flame }\r\n")
        with self.assertRaises(PreconditionError) as cm:
            tc_gunmods.transform_gun_modules(text, MOD_GPLAN, NON_PLAIN)
        self.assertIn("tank_test_cannon_2", str(cm.exception))

    def test_original_gets_exact_match_bar(self):
        run = Run.get()
        plain = tc_guns.plain_guns(run.ds)
        self.assertEqual(len(plain), 16)
        self.assertEqual(sorted({c.gun for c in run.gplan.copies}), sorted(plain))
        for gun in plain:
            before = block_lines(run.main, gun)
            self.assertNotIn("forbid_equipment_type", before, gun)
            self.assertEqual(block_lines(run.out_main, gun), insert_after_line(before, r"[ \t]*sfx[ \t]*=", BAR_LINE),
                             gun)
        self.assertEqual(run.out_main.count(BAR_LINE) - run.main.count(BAR_LINE), 16)
        for gun in tc_guns.swappable_guns(run.ds):
            if gun not in plain:
                self.assertEqual(block_lines(run.out_main, gun), block_lines(run.main, gun), gun)

    def test_bar_present_raises(self):
        text = replace_in_block(MOD_FIXTURE, "tank_test_cannon_2", "\t\tsfx = sfx_ui_sd_module_turret\r\n",
                                "\t\tsfx = sfx_ui_sd_module_turret\r\n" + BAR_LINE)
        with self.assertRaises(PreconditionError) as cm:
            tc_gunmods.transform_gun_modules(text, MOD_GPLAN, NON_PLAIN)
        self.assertIn("tank_test_cannon_2", str(cm.exception))

        run = Run.get()
        with self.assertRaises(PreconditionError):
            tc_gunmods.transform_gun_modules(run.out_main, run.gplan, run.non_plain)
        sfx = "\t\tsfx = sfx_ui_sd_module_turret\r\n"
        extra_entry = ("\t\tcan_convert_from = {\r\n\t\t\tmodule_category = tank_medium_main_armament\r\n"
                       "\t\t\tconvert_cost_ic = 2\r\n\t\t}\r\n")
        cases = {
            "tank_heavy_cannon": replace_in_block(run.main, "tank_heavy_cannon", sfx, sfx + BAR_LINE),
            "tank_small_cannon_2": replace_in_block(run.main, "tank_small_cannon_2", "\t\txp_cost = 0\r\n",
                                                    "\t\txp_cost = 0\r\n" + extra_entry),
            "tank_very_heavy_cannon": replace_in_block(run.main, "tank_very_heavy_cannon", "convert_cost_ic = 12\r\n",
                                                       "convert_cost_ic = 13\r\n"),
            "tank_close_support_gun_p94": tc_text.insert_lines_before_close(
                run.main, block(run.main, "equipment_modules"), ["tank_close_support_gun_p94 = {", "}"], "\t"),
            "tank_medium_improved_three_man_tank_turret": replace_in_block(
                run.main, "tank_medium_improved_three_man_tank_turret", "\t\t\t\ttank_medium_main_armament\r\n", ""),
            "tank_heavy_four_man_tank_turret": replace_in_block(
                run.main, "tank_heavy_four_man_tank_turret", "\t\t\t\ttank_heavy_main_armament\r\n",
                "\t\t\t\ttank_heavy_main_armament tank_flamethrower\r\n"),
        }
        for name, text in cases.items():
            with self.assertRaises(PreconditionError) as cm:
                tc_gunmods.transform_gun_modules(text, run.gplan, run.non_plain)
            self.assertIn(name, str(cm.exception))

    def test_turret_grant_gets_shared_category(self):
        out = tc_gunmods.transform_gun_modules(MOD_FIXTURE, MOD_GPLAN, NON_PLAIN)
        turret = block_lines(out, "tank_test_turret")
        self.assertIn(MOD_AFTER_TURRET, turret)
        self.assertEqual(turret.count("tank_test_armament_p91"), 1)
        self.assertNotIn("tank_test_armament_p40", turret)

        run = Run.get()
        grants = defaultdict(set)
        for c in run.gplan.copies:
            if c.shared:
                for t in c.turrets:
                    grants[t].add(c.category)
        self.assertEqual({t: tuple(sorted(cats)) for t, cats in grants.items()}, TURRET_GRANTS)
        added = 0
        for turret, cats in TURRET_GRANTS.items():
            families = defaultdict(list)
            for cat in cats:
                families[re.sub(r"_p\d+$", "", cat)].append(cat)
            pairs = []
            want = add_after_family(block_lines(run.main, turret), families, pairs)
            self.assertEqual(len(pairs), len(cats), turret)
            self.assertEqual(block_lines(run.out_main, turret), want, turret)
            added += len(pairs)
        self.assertEqual(added, 5)
        self.assertEqual(len(TURRET_GRANTS), 4)

    def test_only_additions_on_snapshot_files(self):
        run = Run.get()
        a, b = run.main.splitlines(True), run.out_main.splitlines(True)
        ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        self.assertEqual(sorted({op[0] for op in ops} - {"equal", "insert"}), [])
        expected = 16 + 5 + sum(block_lines(run.main, c.gun).count("\n") + 1 for c in run.gplan.copies)
        self.assertEqual(sum(j2 - j1 for tag, _, _, j1, j2 in ops if tag == "insert"), expected)
        self.assertEqual(len(b) - len(a), expected)
        for before, after in ((run.main, run.out_main), (run.chassis, run.out_chassis)):
            self.assertEqual(after.count("\n"), after.count("\r\n"))
            self.assertEqual(after.count("\r"), after.count("\r\n"))
            self.assertEqual(after.startswith(chr(0xFEFF)), before.startswith(chr(0xFEFF)))
            self.assertEqual(after[-2:], before[-2:])

        want, _, explicit = chassis_oracle(run)
        self.assertEqual(run.out_chassis, want)
        a, b = run.chassis.splitlines(True), run.out_chassis.splitlines(True)
        ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        replaced = [a[i1:i2] for tag, i1, i2, _, _ in ops if tag in ("replace", "delete")]
        self.assertEqual(len(replaced), len(explicit))
        for lines in replaced:
            self.assertEqual([line.strip() for line in lines], [INHERIT_LINE])


class TestGunChassis(unittest.TestCase):
    def test_chassis_gets_exact_copy_category_with_indent_and_comment(self):
        out = tc_gunmods.transform_gun_chassis(CHASSIS_FIXTURE, CHASSIS_GPLAN)
        blocks = chassis_blocks(out)
        self.assertIn(CHASSIS_1936_LIST_AFTER, block_lines(out, "medium_tank_chassis_1936"))
        self.assertNotIn("tank_medium_main_armament_p91", out)
        self.assertEqual(out.count("tank_small_main_armament_p61"), 1)
        self.assertEqual(out.count("\r\n"), CHASSIS_FIXTURE.count("\r\n") + 2 * (12 + 1) + 2)
        self.assertNotIn(INHERIT_LINE, out[blocks["medium_tank_chassis_1938"].start:blocks["medium_tank_chassis_1938"].end])

        run = Run.get()
        want, added, _ = chassis_oracle(run)
        self.assertEqual(run.out_chassis, want)
        self.assertEqual(len(added), 177)
        self.assertEqual(len({p[0] for p in added}), 74)
        self.assertEqual(len(set(added)), len(added))
        shared_only = {c.category for c in run.gplan.copies if c.shared} - {c.category for c in run.gplan.copies
                                                                           if not c.shared}
        self.assertTrue(shared_only)
        for cat in shared_only:
            self.assertNotIn(cat, run.out_chassis)

    def test_inherit_in_scope_chassis_gets_explicit_block(self):
        out = tc_gunmods.transform_gun_chassis(CHASSIS_FIXTURE, CHASSIS_GPLAN)
        self.assertEqual(block_lines(out, "medium_tank_chassis_1934"), CHASSIS_1934_AFTER)
        self.assertIn("\t\tparent = medium_tank_chassis_1934\r\n\t\tmodule_slots = {\r\n",
                      block_lines(out, "medium_tank_chassis_1938"))
        self.assertIn("\t\t\t\t\ttank_small_main_armament_p80\r\n", block_lines(out, "medium_tank_chassis_1938"))

        run = Run.get()
        _, _, explicit = chassis_oracle(run)
        self.assertEqual(explicit, sorted(EXPLICIT_3))
        before, after = chassis_blocks(run.chassis), chassis_blocks(run.out_chassis)
        for name in EXPLICIT_3:
            self.assertEqual(run.chassis[before[name].start:before[name].end].count(INHERIT_LINE), 1, name)
            text = run.out_chassis[after[name].start:after[name].end]
            self.assertNotIn(INHERIT_LINE, text, name)
            self.assertIn("\t\tmodule_slots = {\r\n", text, name)
        inheriting = sorted(n for n, b in after.items() if INHERIT_LINE in run.out_chassis[b.start:b.end])
        self.assertEqual(inheriting, ["heavy_tank_chassis_1937", "land_cruiser_chassis_1"])

    def test_explicit_slots_parent_chain(self):
        bad = make_gplan(CHASSIS_COPIES + (_exact("tank_small_cannon", "tank_small_main_armament", 85,
                                                  "medium_tank_chassis_1939"),), CHASSIS_IN_SCOPE)
        with self.assertRaises(PreconditionError) as cm:
            tc_gunmods.transform_gun_chassis(CHASSIS_FIXTURE, bad)
        self.assertIn("medium_tank_chassis_1939", str(cm.exception))
        self.assertIn("medium_tank_chassis_1936", str(cm.exception))
        swap = {"tank_medium_turret_type": "tank_medium_turret_p85_type"}
        for name, raises in (("medium_tank_chassis_1939", True), ("medium_tank_chassis_1938", False)):
            plan = tc_model.ClonePlan(variants=(), chassis_swaps={name: swap}, unreachable=())
            if raises:
                with self.assertRaises(PreconditionError) as cm:
                    tc_chassis.transform_chassis(CHASSIS_FIXTURE, plan)
                self.assertIn(name, str(cm.exception))
            else:
                self.assertIn("tank_medium_turret_p85_type", tc_chassis.transform_chassis(CHASSIS_FIXTURE, plan))
        loop = replace_in_block(CHASSIS_FIXTURE, "medium_tank_chassis_1934", "\t\tarchetype = medium_tank_chassis\r\n",
                                "\t\tarchetype = medium_tank_chassis\r\n\t\tparent = medium_tank_chassis_1938\r\n")
        with self.assertRaises(PreconditionError) as cm:
            tc_gunmods.transform_gun_chassis(loop, CHASSIS_GPLAN)
        self.assertIn("medium_tank_chassis_1934", str(cm.exception))

    def test_archetype_legacy_land_cruiser_untouched(self):
        out = tc_gunmods.transform_gun_chassis(CHASSIS_FIXTURE, CHASSIS_GPLAN)
        for name in ("medium_tank_chassis", "medium_tank_chassis_1937", "medium_tank_chassis_1939"):
            self.assertEqual(block_lines(out, name), block_lines(CHASSIS_FIXTURE, name), name)

        run = Run.get()
        before, after = chassis_blocks(run.chassis), chassis_blocks(run.out_chassis)
        self.assertEqual(list(after), list(before))
        kept = sorted(n for n in before if run.ds["chassis"][n]["is_archetype"] or n in run.plan.unreachable
                      or n.startswith("land_cruiser_chassis"))
        self.assertEqual(kept, sorted(ARCHETYPES_6 + LEGACY_IN_FILE + ("land_cruiser_chassis_1",)))
        for name in kept:
            self.assertEqual(run.out_chassis[after[name].start:after[name].end],
                             run.chassis[before[name].start:before[name].end], name)
        self.assertNotIn("amphibious_tank_chassis_1", kept)
        for name in kept:
            bad = dataclasses.replace(run.gplan, copies=run.gplan.copies + (
                _exact("tank_small_cannon", "tank_small_main_armament", 999, name),))
            with self.assertRaises(PreconditionError) as cm:
                tc_gunmods.transform_gun_chassis(run.chassis, bad)
            self.assertIn(name, str(cm.exception))
        with self.assertRaises(PreconditionError):
            tc_gunmods.transform_gun_chassis(run.out_chassis, run.gplan)
        bad = dataclasses.replace(run.gplan, copies=run.gplan.copies + (
            _exact("tank_small_cannon", "tank_small_main_armament", 999, "no_such_chassis"),))
        with self.assertRaises(PreconditionError) as cm:
            tc_gunmods.transform_gun_chassis(run.chassis, bad)
        self.assertIn("no_such_chassis", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
