"""Task 8 and 8D tests: the icons and names transforms (spec 6.1.4, 12.8 and 13.2; ruling of 2026-12-03).
All reads go through the pristine snapshot, never the live tree."""
import json
import re
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_assets  # noqa: E402
import tc_guns  # noqa: E402
import tc_model  # noqa: E402
import tc_paths  # noqa: E402
import tc_text  # noqa: E402
from tc_guns import GunCopy, GunPlan  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

BOM = chr(0xFEFF)
SECTION = chr(0xA7)
ARCHER = "oak_vickers_archer_mount"
ARCHER_CATEGORY = "oak_vickers_opentop_turret_type"
MEDIUM = "tank_medium_casemate_turret"
LIGHT_LATE = ("tank_light_casemate_turret_late", "tank_light_opentop_turret_late")
OTHER_LATE = ("tank_medium_casemate_turret_late", "tank_medium_opentop_turret_late",
              "tank_heavy_casemate_turret_late", "tank_heavy_opentop_turret_late")
LARGE_OPEN_TOP = "gfx/interface/technologies/credit_to_eduoard_saladier/large_open_top.dds"
CLONES = 59
MAIN_BLOCKS_ADDED = 116
VICKERS_BLOCKS_ADDED = 2
LOC_DESC_ADDED = 57
LOC_LINES_ADDED = 175
SECTIONS_BEFORE = 66
SECTIONS_AFTER = 270


def variant(part, price10, clone=True, category=None):
    category = category or part + "_type"
    return tc_model.Variant(
        part=part, price10=price10,
        name="%s_p%d" % (part, price10) if clone else part,
        category=tc_model.clone_category(category, price10) if clone else category,
        d10=tc_model.discount10(price10), sources=(), chassis=())


FIXTURE_PLAN = tc_model.ClonePlan(variants=(
    variant(ARCHER, 100, clone=False, category=ARCHER_CATEGORY),
    variant(ARCHER, 130, category=ARCHER_CATEGORY),
    variant("tank_light_casemate_turret_late", 105),
    variant(MEDIUM, 100, clone=False),
    variant(MEDIUM, 130),
    variant(MEDIUM, 136),
), chassis_swaps={}, unreachable=())


def sprite(name, texture, lazy=True):
    """One spriteType block, LF line ends, one tab deep."""
    return ("\tspriteType = {\n\t\tname = \"%s\"\n\t\ttextureFile = \"%s\"\n" % (name, texture)
            + ("\t\tlegacy_lazy_load = no\n" if lazy else "") + "\t}\n")


LIGHT_LATE_TEXTURE = "gfx/tank_light_casemate_turret_late.dds"
GFX_FIXTURE = helpers.crlf(
    "spriteTypes = {\n"
    + sprite("GFX_EMI_tank_medium_casemate_turret", "gfx/medium_fixed.dds")
    + sprite("GFX_EMI_tank_medium_special_casemate_turret", "gfx/medium_fixed.dds")
    + "\n"
    + sprite("GFX_EMI_tank_light_casemate_turret_late", LIGHT_LATE_TEXTURE, lazy=False)
    + "##### Tank Categry Icons #####\n"
    + sprite("GFX_EMI_tank_medium_casemate_turret_type", "gfx/medium_fixed_cat.dds")
    + sprite("GFX_EMI_tank_light_casemate_turret_late_type", LIGHT_LATE_TEXTURE)
    + "}\n")
GFX_FIXTURE_AFTER = helpers.crlf(
    "spriteTypes = {\n"
    + sprite("GFX_EMI_tank_medium_casemate_turret", "gfx/medium_fixed.dds")
    + sprite("GFX_EMI_tank_medium_casemate_turret_p130", "gfx/medium_fixed.dds")
    + sprite("GFX_EMI_tank_medium_casemate_turret_p136", "gfx/medium_fixed.dds")
    + sprite("GFX_EMI_tank_medium_special_casemate_turret", "gfx/medium_fixed.dds")
    + "\n"
    + sprite("GFX_EMI_tank_light_casemate_turret_late", LIGHT_LATE_TEXTURE, lazy=False)
    + sprite("GFX_EMI_tank_light_casemate_turret_late_p105", LIGHT_LATE_TEXTURE, lazy=False)
    + "##### Tank Categry Icons #####\n"
    + sprite("GFX_EMI_tank_medium_casemate_turret_type", "gfx/medium_fixed_cat.dds")
    + sprite("GFX_EMI_tank_medium_casemate_turret_p130_type", "gfx/medium_fixed_cat.dds")
    + sprite("GFX_EMI_tank_medium_casemate_turret_p136_type", "gfx/medium_fixed_cat.dds")
    + sprite("GFX_EMI_tank_light_casemate_turret_late_type", LIGHT_LATE_TEXTURE)
    + sprite("GFX_EMI_tank_light_casemate_turret_late_p105_type", LIGHT_LATE_TEXTURE)
    + "}\n")

MEDIUM_DESC = '"Can mount up to %sHHeavy%s! armaments."' % (SECTION, SECTION)
LOC_LINES = [
    'EQ_MOD_CAT_tank_medium_casemate_turret_type_TITLE:0 "Improved Casemate"',
    'EQ_MOD_CAT_tank_light_casemate_turret_late_type_TITLE:0 "Improved Casemate"',
    'EQ_MOD_CAT_oak_vickers_opentop_turret_type_TITLE:0 "Archer Superstructure"',
    '',
    'tank_light_casemate_turret_late:0 "Casemate"',
    'tank_medium_casemate_turret:0 "Improved Casemate"',
    'tank_medium_casemate_turret_desc:0 ' + MEDIUM_DESC,
    'tank_medium_casemate_turret_late:0 "Advanced Medium Casemate"',
    'oak_vickers_archer_mount:0 "Archer Rear-Facing Mount"',
    'oak_vickers_archer_mount_desc:0 "Low and well hidden."',
    'oak_vickers_archer_mount_tech:0 "Archer Rear-Facing Mount"',
]
LOC_LINES_AFTER = [
    'EQ_MOD_CAT_tank_medium_casemate_turret_type_TITLE:0 "Improved Casemate"',
    'EQ_MOD_CAT_tank_medium_casemate_turret_p130_type_TITLE:0 "Improved Casemate"',
    'EQ_MOD_CAT_tank_medium_casemate_turret_p136_type_TITLE:0 "Improved Casemate"',
    'EQ_MOD_CAT_tank_light_casemate_turret_late_type_TITLE:0 "Improved Casemate"',
    'EQ_MOD_CAT_tank_light_casemate_turret_late_p105_type_TITLE:0 "Improved Casemate"',
    'EQ_MOD_CAT_oak_vickers_opentop_turret_type_TITLE:0 "Archer Superstructure"',
    'EQ_MOD_CAT_oak_vickers_opentop_turret_p130_type_TITLE:0 "Archer Superstructure"',
    '',
    'tank_light_casemate_turret_late:0 "Casemate"',
    'tank_light_casemate_turret_late_p105:0 "Casemate"',
    'tank_medium_casemate_turret:0 "Improved Casemate"',
    'tank_medium_casemate_turret_p130:0 "Improved Casemate"',
    'tank_medium_casemate_turret_p136:0 "Improved Casemate"',
    'tank_medium_casemate_turret_desc:0 ' + MEDIUM_DESC,
    'tank_medium_casemate_turret_p130_desc:0 ' + MEDIUM_DESC,
    'tank_medium_casemate_turret_p136_desc:0 ' + MEDIUM_DESC,
    'tank_medium_casemate_turret_late:0 "Advanced Medium Casemate"',
    'oak_vickers_archer_mount:0 "Archer Rear-Facing Mount"',
    'oak_vickers_archer_mount_p130:0 "Archer Rear-Facing Mount"',
    'oak_vickers_archer_mount_desc:0 "Low and well hidden."',
    'oak_vickers_archer_mount_p130_desc:0 "Low and well hidden."',
    'oak_vickers_archer_mount_tech:0 "Archer Rear-Facing Mount"',
]


def loc_file(lines, final_eol=True):
    """A loc file: BOM, `l_english:`, then each line with one leading space, CRLF line ends."""
    text = BOM + helpers.crlf("l_english:\n" + "".join(" %s\n" % line for line in lines))
    return text if final_eol else text[:-2]


LOC_FIXTURE = loc_file(LOC_LINES)
LOC_FIXTURE_AFTER = loc_file(LOC_LINES_AFTER)


def title(category):
    return "EQ_MOD_CAT_%s_TITLE" % category


def sprite_list(text):
    """[(name, block text)] for each spriteType block, by a line reader independent of tc_assets: a block runs from a
    line `spriteType = {` to the next line that holds only `}`; its name is its `name = "..."` line."""
    out = []
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        if lines[i].strip() != "spriteType = {":
            i += 1
            continue
        j = i
        while lines[j].strip() != "}":
            j += 1
        block = "\n".join(lines[i:j + 1]) + "\n"
        out.append((re.search(r'name = "([^"]+)"', block).group(1), block))
        i = j + 1
    return out


def texture(block):
    return re.search(r'textureFile = "([^"]+)"', block).group(1)


def oracle_gfx(text, copies):
    """The expected text: after each spriteType block named in copies, one copy per new name with only the quoted
    name changed (line reader, independent of tc_assets)."""
    out, block = [], None
    for line in text.split("\n"):
        out.append(line)
        if block is None:
            if line.strip() == "spriteType = {":
                block = [line]
            continue
        block.append(line)
        if line.strip() == "}":
            name = re.search(r'name = "([^"]+)"', "\n".join(block)).group(1)
            for new in copies.get(name, ()):
                out += [b.replace('"%s"' % name, '"%s"' % new) for b in block]
            block = None
    return "\n".join(out)


LOC_LINE_RE = re.compile(r'^ ([A-Za-z0-9_]+):0 (".*")\r$')


def oracle_loc(text, new_keys):
    """The expected text: after each ` key:0 "text"` line whose key is in new_keys, one line per new key with the
    same text, or per (new key, quoted text) pair with that text (line reader, independent of tc_assets)."""
    out = []
    for line in text.split("\n"):
        out.append(line)
        m = LOC_LINE_RE.match(line)
        if m and m.group(1) in new_keys:
            for item in new_keys[m.group(1)]:
                key, value = item if isinstance(item, tuple) else (item, m.group(2))
                out.append(" %s:0 %s\r" % (key, value))
    return "\n".join(out)


def loc_values(text):
    """key -> [quoted text] for each ` key:0 "text"` line."""
    out = {}
    for line in text.split("\n"):
        m = LOC_LINE_RE.match(line)
        if m:
            out.setdefault(m.group(1), []).append(m.group(2))
    return out


def assert_crlf_only(case, before, after, label):
    case.assertEqual(after.count("\n"), after.count("\r\n"), label)
    case.assertEqual(after.count("\r"), after.count("\r\n"), label)
    case.assertEqual(after.startswith(BOM), before.startswith(BOM), label)
    case.assertEqual(after.count(BOM), before.count(BOM), label)
    case.assertEqual(after.endswith("\n"), before.endswith("\n"), label)


class Run:
    """One transform of the snapshot per test run."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            root = helpers.pristine_root()
            ds = helpers.pristine_ds()
            plan = tc_model.build_plan(ds)
            gfx = {which: tc_text.read_text(root / rel) for which, rel in tc_paths.GFX_FILES.items()}
            loc = tc_text.read_text(root / tc_paths.LOC_FILE)
            copies = {"main": {}, "vickers": {}}
            loc_keys = {}
            for part in tc_model.housing_parts(ds):
                clones = plan.clones_of(part)
                if not clones:
                    continue
                category = ds["modules"][part]["category"]
                which = copies["vickers" if part == ARCHER else "main"]
                which["GFX_EMI_" + part] = ["GFX_EMI_" + c.name for c in clones]
                which["GFX_EMI_" + category] = ["GFX_EMI_" + c.category for c in clones]
                loc_keys[part] = [c.name for c in clones]
                loc_keys[part + "_desc"] = [c.name + "_desc" for c in clones]
                loc_keys[title(category)] = [title(c.category) for c in clones]
            cls.value = types.SimpleNamespace(
                ds=ds, plan=plan, gfx=gfx, loc=loc, copies=copies, loc_keys=loc_keys,
                clones=[v for v in plan.variants if v.is_clone],
                gfx_after={which: tc_assets.transform_gfx(text, plan, which) for which, text in gfx.items()},
                loc_after=tc_assets.transform_loc(loc, plan))
        return cls.value


class TestAssets(unittest.TestCase):
    def test_gfx_clone_blocks_copy_texture(self):
        self.assertEqual(tc_assets.transform_gfx(GFX_FIXTURE, FIXTURE_PLAN, "main"), GFX_FIXTURE_AFTER)
        self.assertEqual(GFX_FIXTURE_AFTER.count(LIGHT_LATE_TEXTURE), 4)
        refused = {
            "clone in a comment": GFX_FIXTURE.replace("##### Tank Categry Icons #####",
                                                      "# GFX_EMI_tank_medium_casemate_turret_p136_type"),
            "second run": GFX_FIXTURE_AFTER,
        }
        for label, text in refused.items():
            with self.assertRaises(PreconditionError, msg=label) as cm:
                tc_assets.transform_gfx(text, FIXTURE_PLAN, "main")
            self.assertRegex(str(cm.exception), r"GFX_EMI_tank_medium_casemate_turret_p13[06]", label)
        medium = helpers.crlf(sprite("GFX_EMI_tank_medium_casemate_turret", "gfx/medium_fixed.dds"))
        broken = {
            "original missing": GFX_FIXTURE.replace(medium, ""),
            "original twice": GFX_FIXTURE.replace(medium, medium + medium),
            "comment after its closing brace": GFX_FIXTURE.replace(medium, medium.replace("\t}\r\n", "\t} # m\r\n")),
        }
        for label, text in broken.items():
            self.assertNotEqual(text, GFX_FIXTURE, label)
            with self.assertRaises(PreconditionError, msg=label) as cm:
                tc_assets.transform_gfx(text, FIXTURE_PLAN, "main")
            self.assertIn('GFX_EMI_tank_medium_casemate_turret', str(cm.exception), label)

        run = Run.get()
        before, after = run.gfx["main"], run.gfx_after["main"]
        self.assertEqual(after, oracle_gfx(before, run.copies["main"]))
        old, new = dict(sprite_list(before)), sprite_list(after)
        self.assertEqual(len(old), 215)
        self.assertEqual(len(new) - len(old), MAIN_BLOCKS_ADDED)
        self.assertEqual(sum(len(c) for c in run.copies["main"].values()), MAIN_BLOCKS_ADDED)
        textures = dict((name, texture(block)) for name, block in new)
        for original, copies in run.copies["main"].items():
            for copy in copies:
                self.assertEqual(textures[copy], texture(old[original]), copy)
        assert_crlf_only(self, before, after, "main")
        with self.assertRaises(PreconditionError) as cm:
            tc_assets.transform_gfx(after, run.plan, "main")
        self.assertRegex(str(cm.exception), r"GFX_EMI_\w+_p\d+")

    def test_gfx_vickers_file_gets_archer_clone(self):
        run = Run.get()
        before, after = run.gfx["vickers"], run.gfx_after["vickers"]
        self.assertEqual([c.name for c in run.plan.clones_of(ARCHER)], [ARCHER + "_p130"])
        mount = helpers.crlf(sprite("GFX_EMI_" + ARCHER, LARGE_OPEN_TOP))
        category = helpers.crlf(sprite("GFX_EMI_" + ARCHER_CATEGORY, LARGE_OPEN_TOP))
        for block in (mount, category):
            self.assertEqual(before.count(block), 1)
        want = before.replace(mount, mount + helpers.crlf(sprite("GFX_EMI_oak_vickers_archer_mount_p130",
                                                                 LARGE_OPEN_TOP)))
        want = want.replace(category, category + helpers.crlf(sprite("GFX_EMI_oak_vickers_opentop_turret_p130_type",
                                                                     LARGE_OPEN_TOP)))
        self.assertEqual(after, want)
        self.assertEqual(after, oracle_gfx(before, run.copies["vickers"]))
        self.assertEqual(len(sprite_list(after)) - len(sprite_list(before)), VICKERS_BLOCKS_ADDED)
        assert_crlf_only(self, before, after, "vickers")
        self.assertEqual(run.gfx_after["main"].count("oak_vickers"), 0)
        self.assertNotIn("tank_", "".join(name for name, _ in sprite_list(after)))

        with self.assertRaises(PreconditionError) as cm:
            tc_assets.transform_gfx(run.gfx["main"], run.plan, "vickers")
        self.assertIn("GFX_EMI_" + ARCHER, str(cm.exception))
        with self.assertRaises(PreconditionError) as cm:
            tc_assets.transform_gfx(before, run.plan, "main")
        self.assertIn("GFX_EMI_tank_", str(cm.exception))
        with self.assertRaises(PreconditionError) as cm:
            tc_assets.transform_gfx(after, run.plan, "vickers")
        self.assertIn("GFX_EMI_oak_vickers", str(cm.exception))
        with self.assertRaises(ValueError):
            tc_assets.transform_gfx(before, run.plan, "zzz_oak_vickers_modules.gfx")
        self.assertEqual(tc_assets.transform_gfx(GFX_FIXTURE, FIXTURE_PLAN, "main"),
                         tc_assets.transform_gfx(GFX_FIXTURE, tc_model.ClonePlan(
                             variants=tuple(v for v in FIXTURE_PLAN.variants if v.part != ARCHER),
                             chassis_swaps={}, unreachable=()), "main"))

    def test_loc_clone_keys_and_bom(self):
        self.assertEqual(tc_assets.transform_loc(LOC_FIXTURE, FIXTURE_PLAN), LOC_FIXTURE_AFTER)
        self.assertEqual(tc_assets.transform_loc(loc_file(LOC_LINES[:-1], False), FIXTURE_PLAN),
                         loc_file(LOC_LINES_AFTER[:-1], False))
        refused = {
            "second run": (LOC_FIXTURE_AFTER, r"_p13[06]"),
            "title already there": (LOC_FIXTURE + ' EQ_MOD_CAT_tank_medium_casemate_turret_p136_type_TITLE:0 "x"\r\n',
                                    "EQ_MOD_CAT_tank_medium_casemate_turret_p136_type_TITLE"),
            "desc in a comment": (LOC_FIXTURE.replace(" oak_vickers_archer_mount_tech:0",
                                                      " # oak_vickers_archer_mount_p130_desc\r\n"
                                                      " oak_vickers_archer_mount_tech:0"),
                                  "oak_vickers_archer_mount_p130_desc"),
            "original twice": (LOC_FIXTURE + ' tank_medium_casemate_turret:0 "Again"\r\n',
                               "tank_medium_casemate_turret"),
            "original title missing": (LOC_FIXTURE.replace(
                ' EQ_MOD_CAT_tank_medium_casemate_turret_type_TITLE:0 "Improved Casemate"\r\n', ""),
                "EQ_MOD_CAT_tank_medium_casemate_turret_type_TITLE"),
            "text after the quote": (LOC_FIXTURE.replace('"Low and well hidden."', '"Low and well hidden." # note'),
                                     "oak_vickers_archer_mount_desc"),
        }
        for label, (text, named) in refused.items():
            self.assertNotEqual(text, LOC_FIXTURE, label)
            with self.assertRaises(PreconditionError, msg=label) as cm:
                tc_assets.transform_loc(text, FIXTURE_PLAN)
            self.assertRegex(str(cm.exception), named, label)

        run = Run.get()
        before, after = run.loc, run.loc_after
        self.assertTrue(before.startswith(BOM + "l_english:\r\n"))
        self.assertEqual(after, oracle_loc(before, run.loc_keys))
        self.assertTrue(after.startswith(BOM + "l_english:\r\n"))
        assert_crlf_only(self, before, after, "loc")
        self.assertEqual(after.count(BOM), 1)
        self.assertEqual(after.count("\n") - before.count("\n"), LOC_LINES_ADDED)
        values = loc_values(after)
        for v in run.clones:
            for key in (v.name, title(v.category)):
                self.assertEqual(len(values.get(key, [])), 1, key)
        with self.assertRaises(PreconditionError) as cm:
            tc_assets.transform_loc(after, run.plan)
        self.assertRegex(str(cm.exception), r"_p\d+")

    def test_loc_light_late_has_no_desc_clone(self):
        out = tc_assets.transform_loc(LOC_FIXTURE, FIXTURE_PLAN)
        self.assertIn(' tank_light_casemate_turret_late:0 "Casemate"\r\n'
                      ' tank_light_casemate_turret_late_p105:0 "Casemate"\r\n', out)
        self.assertIn(' EQ_MOD_CAT_tank_light_casemate_turret_late_p105_type_TITLE:0 "Improved Casemate"\r\n', out)
        self.assertNotIn("tank_light_casemate_turret_late_desc", LOC_FIXTURE)
        self.assertNotIn("tank_light_casemate_turret_late_p105_desc", out)

        run = Run.get()
        before, after = loc_values(run.loc), loc_values(run.loc_after)
        for part in LIGHT_LATE:
            self.assertIn(part, before)
            self.assertNotIn(part + "_desc", before)
            self.assertNotRegex(run.loc, r"(?m)^[ \t]*%s_desc:" % part)
            clones = run.plan.clones_of(part)
            self.assertEqual([c.name for c in clones], [part + "_p105"])
            for c in clones:
                self.assertEqual(after[c.name], before[part])
                self.assertEqual(after[title(c.category)], before[title(run.ds["modules"][part]["category"])])
                self.assertNotIn(c.name + "_desc", run.loc_after)
        for part in OTHER_LATE:
            self.assertTrue(run.plan.clones_of(part), part)
        desc_clones = 0
        for part in tc_model.housing_parts(run.ds):
            if part in LIGHT_LATE:
                continue
            for c in run.plan.clones_of(part):
                self.assertEqual(after[c.name + "_desc"], before[part + "_desc"], c.name)
                desc_clones += 1
        self.assertEqual(desc_clones, LOC_DESC_ADDED)
        self.assertEqual(sum(key.endswith("_desc") for key in after) - sum(key.endswith("_desc") for key in before),
                         LOC_DESC_ADDED)

    def test_loc_section_signs_survive(self):
        self.assertEqual(LOC_FIXTURE.count(SECTION), 2)
        self.assertEqual(LOC_FIXTURE_AFTER.count(SECTION), 6)
        self.assertEqual(tc_assets.transform_loc(LOC_FIXTURE, FIXTURE_PLAN).count(SECTION), 6)

        run = Run.get()
        before, after = run.loc, run.loc_after
        self.assertEqual(before.count(SECTION), SECTIONS_BEFORE)
        self.assertEqual(after.count(SECTION), SECTIONS_AFTER)
        raw = after.encode("utf-8", "surrogateescape")
        self.assertEqual(raw.count(b"\xc2\xa7"), SECTIONS_AFTER)
        self.assertEqual(raw.decode("utf-8"), after)
        self.assertNotIn(chr(0xFFFD), after)
        new_keys = {key for keys in run.loc_keys.values() for key in keys}
        kept = [line for line in after.split("\n")
                if not (LOC_LINE_RE.match(line) and LOC_LINE_RE.match(line).group(1) in new_keys)]
        self.assertEqual("\n".join(kept), before)
        s = SECTION
        self.assertIn(' tank_light_casemate_turret_p40_desc:0 "Mounting closed armored structure on top of our light'
                      ' tank chassis allows for mounting of weapons larger than in turrets, whilst offering the same'
                      ' protection. Can mount up to %sHHeavy%s! and %sHArtillery%s! armaments."\r\n' % (s, s, s, s),
                      after)
        values = loc_values(after)
        for v in run.clones:
            original = loc_values(before).get(v.part + "_desc")
            if original:
                self.assertEqual(values[v.name + "_desc"], original, v.name)

    def test_every_clone_has_two_sprites_and_title(self):
        run = Run.get()
        self.assertEqual(len(run.clones), CLONES)
        defined, before_textures = {}, {}
        for which in tc_paths.GFX_FILES:
            for name, block in sprite_list(run.gfx_after[which]):
                defined.setdefault(name, []).append((which, block))
            for name, block in sprite_list(run.gfx[which]):
                before_textures[name] = texture(block)
        self.assertEqual(len(defined) - len(before_textures), 2 * CLONES)
        self.assertEqual([n for n, hits in defined.items() if len(hits) > 1], [])
        values_before, values_after = loc_values(run.loc), loc_values(run.loc_after)
        for v in run.clones:
            which = "vickers" if v.part == ARCHER else "main"
            original_category = run.ds["modules"][v.part]["category"]
            self.assertEqual(v.category, tc_model.clone_category(original_category, v.price10))
            for new, old in ((v.name, v.part), (v.category, original_category)):
                hits = defined.get("GFX_EMI_" + new, [])
                self.assertEqual([w for w, _ in hits], [which], new)
                self.assertEqual(texture(hits[0][1]), before_textures["GFX_EMI_" + old], new)
            self.assertEqual(values_after.get(v.name), values_before[v.part], v.name)
            self.assertEqual(values_after.get(title(v.category)), values_before[title(original_category)], v.name)
        added_titles = [k for k in values_after if k.startswith("EQ_MOD_CAT_") and k not in values_before]
        self.assertEqual(len(added_titles), CLONES)


# Task 8D: gun copies (tc_guns) get sprites, names, descriptions and category titles.
TEST_FAMILY = "tank_test_armament"
BIG_FAMILY = "tank_big_armament"
VERY_HEAVY = "tank_very_heavy_main_armament"
GUN_FAMILIES = ("tank_heavy_main_armament", "tank_medium_main_armament", "tank_medium_main_armament_mid",
                "tank_small_main_armament", VERY_HEAVY)
NO_DESC_GUNS = ("tank_heavy_close_support_gun", "tank_medium_close_support_gun",
                "tank_medium_close_support_gun_for_lights")
UNCOVERED = "heavy_smoothbore_cannon"
GUN_COPIES = 334
GUN_CATEGORIES = 84
GUN_GFX_BLOCKS_ADDED = GUN_COPIES + GUN_CATEGORIES
NO_DESC_COPIES = 40
GUN_DESC_ADDED = GUN_COPIES - NO_DESC_COPIES
GUN_LOC_LINES_ADDED = GUN_COPIES + GUN_DESC_ADDED + GUN_CATEGORIES
VERY_HEAVY_PRICES = (190, 278, 290, 300, 348, 366, 377, 398)


def gun_copy(gun, family, price10, shared=False):
    return GunCopy(gun=gun, price10=price10, name="%s_p%d" % (gun, price10), category="%s_p%d" % (family, price10),
                   k10=50, d10=tc_model.discount10(price10), shared=shared, chassis=("fixture_chassis",),
                   turrets=("fixture_turret",) if shared else ())


GUN_PLAN = GunPlan(copies=(
    gun_copy("tank_big_cannon", BIG_FAMILY, 200),
    gun_copy("tank_big_cannon", BIG_FAMILY, 190),
    gun_copy("tank_big_gun", BIG_FAMILY, 200),
    gun_copy("tank_test_cannon", TEST_FAMILY, 91, shared=True),
    gun_copy("tank_test_cannon", TEST_FAMILY, 40),
    gun_copy("tank_test_cannon_2", TEST_FAMILY, 40),
    gun_copy("tank_test_cannon_2", TEST_FAMILY, 91, shared=True),
), offers={}, renames=(), design_paths=frozenset(), duplicates=(), kept=())

HOUSING_CLONE_SPRITE = sprite("GFX_EMI_tank_medium_casemate_turret_p130_type", "gfx/medium_fixed_cat.dds")
TEST_2_SPRITE = sprite("GFX_EMI_tank_test_cannon_2", "gfx/test_2.dds", lazy=False)
TEST_CATEGORY_SPRITE = sprite("GFX_EMI_tank_test_armament", "gfx/test_cat.dds")
GUN_GFX_FIXTURE = helpers.crlf(
    "spriteTypes = {\n"
    + sprite("GFX_EMI_tank_test_cannon", "gfx/test.dds")
    + TEST_2_SPRITE
    + "\n"
    + sprite("GFX_EMI_tank_big_cannon", "gfx/big.dds")
    + sprite("GFX_EMI_tank_big_gun", "gfx/big_gun.dds")
    + "##### Tank Categry Icons #####\n"
    + TEST_CATEGORY_SPRITE
    + HOUSING_CLONE_SPRITE
    + "}\n")
GUN_GFX_FIXTURE_AFTER = helpers.crlf(
    "spriteTypes = {\n"
    + sprite("GFX_EMI_tank_test_cannon", "gfx/test.dds")
    + sprite("GFX_EMI_tank_test_cannon_p40", "gfx/test.dds")
    + sprite("GFX_EMI_tank_test_cannon_p91", "gfx/test.dds")
    + TEST_2_SPRITE
    + sprite("GFX_EMI_tank_test_cannon_2_p40", "gfx/test_2.dds", lazy=False)
    + sprite("GFX_EMI_tank_test_cannon_2_p91", "gfx/test_2.dds", lazy=False)
    + "\n"
    + sprite("GFX_EMI_tank_big_cannon", "gfx/big.dds")
    + sprite("GFX_EMI_tank_big_cannon_p190", "gfx/big.dds")
    + sprite("GFX_EMI_tank_big_cannon_p200", "gfx/big.dds")
    + sprite("GFX_EMI_tank_big_gun", "gfx/big_gun.dds")
    + sprite("GFX_EMI_tank_big_gun_p200", "gfx/big_gun.dds")
    + "##### Tank Categry Icons #####\n"
    + TEST_CATEGORY_SPRITE
    + sprite("GFX_EMI_tank_test_armament_p40", "gfx/test_cat.dds")
    + sprite("GFX_EMI_tank_test_armament_p91", "gfx/test_cat.dds")
    + HOUSING_CLONE_SPRITE
    + "}\n")

TEST_DESC = '"A %sHtest%s! cannon."' % (SECTION, SECTION)
GUN_FAMILY_TITLES = {BIG_FAMILY: "Big Armament"}
GUN_LOC_LINES = [
    'EQ_MOD_CAT_tank_test_armament_TITLE:0 "Test Armaments"',
    'EQ_MOD_CAT_tank_medium_casemate_turret_p130_type_TITLE:0 "Improved Casemate"',
    '',
    'tank_big_gun:0 "Big Gun"',
    'tank_test_cannon:0 "Test Cannon"',
    'tank_test_cannon_desc:0 ' + TEST_DESC,
    'tank_test_cannon_2:0 "Improved Test Cannon"',
    'tank_big_cannon:0 "Big Cannon"',
    'tank_big_cannon_desc:0 "Big."',
    'tank_big_cannon_tech:0 "Big Cannon"',
]
GUN_LOC_LINES_AFTER = [
    'EQ_MOD_CAT_tank_test_armament_TITLE:0 "Test Armaments"',
    'EQ_MOD_CAT_tank_test_armament_p40_TITLE:0 "Test Armaments"',
    'EQ_MOD_CAT_tank_test_armament_p91_TITLE:0 "Test Armaments"',
    'EQ_MOD_CAT_tank_medium_casemate_turret_p130_type_TITLE:0 "Improved Casemate"',
    '',
    'tank_big_gun:0 "Big Gun"',
    'tank_big_gun_p200:0 "Big Gun"',
    'EQ_MOD_CAT_tank_big_armament_p200_TITLE:0 "Big Armament"',
    'tank_test_cannon:0 "Test Cannon"',
    'tank_test_cannon_p40:0 "Test Cannon"',
    'tank_test_cannon_p91:0 "Test Cannon"',
    'tank_test_cannon_desc:0 ' + TEST_DESC,
    'tank_test_cannon_p40_desc:0 ' + TEST_DESC,
    'tank_test_cannon_p91_desc:0 ' + TEST_DESC,
    'tank_test_cannon_2:0 "Improved Test Cannon"',
    'tank_test_cannon_2_p40:0 "Improved Test Cannon"',
    'tank_test_cannon_2_p91:0 "Improved Test Cannon"',
    'tank_big_cannon:0 "Big Cannon"',
    'tank_big_cannon_p190:0 "Big Cannon"',
    'EQ_MOD_CAT_tank_big_armament_p190_TITLE:0 "Big Armament"',
    'tank_big_cannon_p200:0 "Big Cannon"',
    'tank_big_cannon_desc:0 "Big."',
    'tank_big_cannon_p190_desc:0 "Big."',
    'tank_big_cannon_p200_desc:0 "Big."',
    'tank_big_cannon_tech:0 "Big Cannon"',
]
GUN_LOC_FIXTURE = loc_file(GUN_LOC_LINES)
GUN_LOC_FIXTURE_AFTER = loc_file(GUN_LOC_LINES_AFTER)


class GunRun:
    """One Task 8D transform of the Task 8 output of the snapshot per test run, as Task 9 runs them."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            run = Run.get()
            root = helpers.pristine_root()
            gplan = tc_guns.build_gun_plan(run.ds, run.plan)
            source = tc_text.read_text(root / tc_paths.TITLE_SOURCE_FILE)
            family_titles = tc_assets.read_titles(source, [VERY_HEAVY])
            gfx_before, loc_before = run.gfx_after["main"], run.loc_after
            cls.value = types.SimpleNamespace(
                ds=run.ds, root=root, gplan=gplan, source=source, family_titles=family_titles,
                gfx_before=gfx_before, loc_before=loc_before,
                gfx_after=tc_assets.transform_gun_gfx(gfx_before, gplan),
                loc_after=tc_assets.transform_gun_loc(loc_before, gplan, family_titles))
        return cls.value


def by_price(copies):
    return sorted(copies, key=lambda c: c.price10)


def gun_families(run):
    """Family category -> copy categories in price order, families read from the dataset (not from copy names)."""
    out = {}
    for c in by_price(run.gplan.copies):
        cats = out.setdefault(run.ds["modules"][c.gun]["category"], [])
        if c.category not in cats:
            cats.append(c.category)
    return out


def expected_gun_sprites(run):
    """Original sprite -> new sprites in order: each gun's copies, then each family's copy categories."""
    copies = {}
    for gun in sorted({c.gun for c in run.gplan.copies}):
        copies["GFX_EMI_" + gun] = ["GFX_EMI_" + c.name for c in by_price(run.gplan.copies_of(gun))]
    for family, cats in gun_families(run).items():
        copies["GFX_EMI_" + family] = ["GFX_EMI_" + cat for cat in cats]
    return copies


def expected_gun_loc_keys(run):
    """Anchor key -> new keys (or (key, quoted text)) for the loc oracle. A family title found in the loc file anchors
    its copy titles; otherwise each copy title follows the name line of the first copy of its category in file order."""
    before = loc_values(run.loc_before)
    order = {}
    for i, line in enumerate(run.loc_before.split("\n")):
        m = LOC_LINE_RE.match(line)
        if m:
            order.setdefault(m.group(1), i)
    keys, anchored = {}, {}
    for family, cats in gun_families(run).items():
        if title(family) in before:
            keys[title(family)] = [title(cat) for cat in cats]
            continue
        quoted = '"%s"' % run.family_titles[family]
        guns = sorted({c.gun for c in run.gplan.copies if run.ds["modules"][c.gun]["category"] == family},
                      key=lambda g: order[g])
        for cat in cats:
            first = next(c for g in guns for c in by_price(run.gplan.copies_of(g)) if c.category == cat)
            anchored.setdefault(first.name, []).append((title(cat), quoted))
    for gun in sorted({c.gun for c in run.gplan.copies}):
        copies = by_price(run.gplan.copies_of(gun))
        keys[gun] = [item for c in copies for item in [c.name] + anchored.get(c.name, [])]
        if gun + "_desc" in before:
            keys[gun + "_desc"] = [c.name + "_desc" for c in copies]
    return keys


class TestGunAssets(unittest.TestCase):
    def test_gun_gfx_copy_blocks_copy_texture(self):
        self.assertEqual(tc_assets.transform_gun_gfx(GUN_GFX_FIXTURE, GUN_PLAN), GUN_GFX_FIXTURE_AFTER)
        self.assertEqual(GUN_GFX_FIXTURE_AFTER.count('"gfx/test_2.dds"'), 3)
        self.assertNotIn("GFX_EMI_" + BIG_FAMILY, GUN_GFX_FIXTURE_AFTER)
        refused = {
            "second run": (GUN_GFX_FIXTURE_AFTER, r"GFX_EMI_tank_\w+_p(40|91|190|200)"),
            "copy in a comment": (GUN_GFX_FIXTURE.replace("##### Tank Categry Icons #####",
                                                          "# GFX_EMI_tank_test_armament_p91"),
                                  "GFX_EMI_tank_test_armament_p91"),
            "gun sprite missing": (GUN_GFX_FIXTURE.replace(helpers.crlf(TEST_2_SPRITE), ""),
                                   "GFX_EMI_tank_test_cannon_2"),
            "gun sprite twice": (GUN_GFX_FIXTURE.replace(helpers.crlf(TEST_2_SPRITE), helpers.crlf(TEST_2_SPRITE) * 2),
                                 "GFX_EMI_tank_test_cannon_2"),
            "family sprite twice": (GUN_GFX_FIXTURE.replace(helpers.crlf(TEST_CATEGORY_SPRITE),
                                                            helpers.crlf(TEST_CATEGORY_SPRITE) * 2),
                                    "GFX_EMI_tank_test_armament"),
        }
        for label, (text, named) in refused.items():
            self.assertNotEqual(text, GUN_GFX_FIXTURE, label)
            with self.assertRaises(PreconditionError, msg=label) as cm:
                tc_assets.transform_gun_gfx(text, GUN_PLAN)
            self.assertRegex(str(cm.exception), named, label)

        run = GunRun.get()
        before, after = run.gfx_before, run.gfx_after
        copies = expected_gun_sprites(run)
        self.assertEqual(after, oracle_gfx(before, copies))
        old, new = dict(sprite_list(before)), sprite_list(after)
        for family in GUN_FAMILIES:
            self.assertIn("GFX_EMI_" + family, old)
        self.assertEqual(sorted(gun_families(run)), sorted(GUN_FAMILIES))
        self.assertEqual(len(new) - len(old), GUN_GFX_BLOCKS_ADDED)
        self.assertEqual(sum(len(c) for c in copies.values()), GUN_GFX_BLOCKS_ADDED)
        textures = dict((name, texture(block)) for name, block in new)
        for original, names in copies.items():
            for name in names:
                self.assertEqual(textures[name], texture(old[original]), name)
        assert_crlf_only(self, before, after, "gun gfx")
        self.assertNotIn(UNCOVERED + "_p", after)
        with self.assertRaises(PreconditionError) as cm:
            tc_assets.transform_gun_gfx(after, run.gplan)
        self.assertRegex(str(cm.exception), r"GFX_EMI_\w+_p\d+")

    def test_gun_loc_keys_and_bom(self):
        self.assertEqual(tc_assets.transform_gun_loc(GUN_LOC_FIXTURE, GUN_PLAN, GUN_FAMILY_TITLES),
                         GUN_LOC_FIXTURE_AFTER)
        self.assertEqual(tc_assets.transform_gun_loc(loc_file(GUN_LOC_LINES[:-1], False), GUN_PLAN, GUN_FAMILY_TITLES),
                         loc_file(GUN_LOC_LINES_AFTER[:-1], False))
        self.assertEqual(tc_assets.transform_gun_loc(GUN_LOC_FIXTURE, GUN_PLAN,
                                                     dict(GUN_FAMILY_TITLES, tank_test_armament="Unused")),
                         GUN_LOC_FIXTURE_AFTER)
        refused = {
            "second run": (GUN_LOC_FIXTURE_AFTER, r"_p(40|91|190|200)"),
            "title already there": (GUN_LOC_FIXTURE + ' EQ_MOD_CAT_tank_big_armament_p190_TITLE:0 "x"\r\n',
                                    "EQ_MOD_CAT_tank_big_armament_p190_TITLE"),
            "desc in a comment": (GUN_LOC_FIXTURE.replace(" tank_big_cannon_tech:0",
                                                          " # tank_test_cannon_p91_desc\r\n tank_big_cannon_tech:0"),
                                  "tank_test_cannon_p91_desc"),
            "original name missing": (GUN_LOC_FIXTURE.replace(' tank_test_cannon_2:0 "Improved Test Cannon"\r\n', ""),
                                      "tank_test_cannon_2"),
            "original twice": (GUN_LOC_FIXTURE + ' tank_big_gun:0 "Again"\r\n', "tank_big_gun"),
            "family title twice": (GUN_LOC_FIXTURE + ' EQ_MOD_CAT_tank_test_armament_TITLE:0 "Again"\r\n',
                                   "EQ_MOD_CAT_tank_test_armament_TITLE"),
            "text after the quote": (GUN_LOC_FIXTURE.replace('"Big."', '"Big." # note'), "tank_big_cannon_desc"),
        }
        for label, (text, named) in refused.items():
            self.assertNotEqual(text, GUN_LOC_FIXTURE, label)
            with self.assertRaises(PreconditionError, msg=label) as cm:
                tc_assets.transform_gun_loc(text, GUN_PLAN, GUN_FAMILY_TITLES)
            self.assertRegex(str(cm.exception), named, label)

        run = GunRun.get()
        before, after = run.loc_before, run.loc_after
        self.assertTrue(after.startswith(BOM + "l_english:\r\n"))
        self.assertEqual(after, oracle_loc(before, expected_gun_loc_keys(run)))
        assert_crlf_only(self, before, after, "gun loc")
        self.assertEqual(after.count(BOM), 1)
        self.assertEqual(after.count("\n") - before.count("\n"), GUN_LOC_LINES_ADDED)
        raw = after.encode("utf-8", "surrogateescape")
        self.assertEqual(raw.decode("utf-8"), after)
        self.assertNotIn(chr(0xFFFD), after)
        values = loc_values(after)
        for c in run.gplan.copies:
            for key in (c.name, title(c.category)):
                self.assertEqual(len(values.get(key, [])), 1, key)
        with self.assertRaises(PreconditionError) as cm:
            tc_assets.transform_gun_loc(after, run.gplan, run.family_titles)
        self.assertRegex(str(cm.exception), r"_p\d+")

    def test_gun_loc_without_desc_gets_none(self):
        out = tc_assets.transform_gun_loc(GUN_LOC_FIXTURE, GUN_PLAN, GUN_FAMILY_TITLES)
        self.assertNotIn("tank_test_cannon_2_desc", GUN_LOC_FIXTURE)
        self.assertNotIn("tank_big_gun_desc", GUN_LOC_FIXTURE)
        for key in ("tank_test_cannon_2_p40_desc", "tank_test_cannon_2_p91_desc", "tank_big_gun_p200_desc"):
            self.assertNotIn(key, out)

        run = GunRun.get()
        before, after = loc_values(run.loc_before), loc_values(run.loc_after)
        no_desc = 0
        for gun in NO_DESC_GUNS:
            self.assertIn(gun, before)
            self.assertNotRegex(run.loc_before, r"(?m)^[ \t]*%s_desc:" % gun)
            copies = run.gplan.copies_of(gun)
            self.assertTrue(copies, gun)
            for c in copies:
                self.assertEqual(after[c.name], before[gun], c.name)
                self.assertNotIn(c.name + "_desc", run.loc_after)
                no_desc += 1
        self.assertEqual(no_desc, NO_DESC_COPIES)
        self.assertEqual(tc_guns.uncovered_guns(run.ds), (UNCOVERED,))
        self.assertEqual(run.gplan.copies_of(UNCOVERED), ())
        self.assertRegex(run.loc_before, r"(?m)^[ \t]*%s:" % UNCOVERED)
        self.assertNotIn(UNCOVERED + "_desc", run.loc_before)
        for text in (run.loc_after, run.gfx_after):
            self.assertNotIn(UNCOVERED + "_p", text)
        desc_copies = 0
        for c in run.gplan.copies:
            if c.gun not in NO_DESC_GUNS:
                self.assertEqual(after[c.name + "_desc"], before[c.gun + "_desc"], c.name)
                desc_copies += 1
        self.assertEqual(desc_copies, GUN_DESC_ADDED)
        self.assertEqual(sum(k.endswith("_desc") for k in after) - sum(k.endswith("_desc") for k in before),
                         GUN_DESC_ADDED)

    def test_every_gun_copy_has_sprite_and_title(self):
        run = GunRun.get()
        self.assertEqual(len(run.gplan.copies), GUN_COPIES)
        self.assertEqual(len({c.category for c in run.gplan.copies}), GUN_CATEGORIES)
        defined, before_blocks = {}, dict(sprite_list(run.gfx_before))
        for name, block in sprite_list(run.gfx_after):
            defined.setdefault(name, []).append(block)
        self.assertEqual(len(defined) - len(before_blocks), GUN_GFX_BLOCKS_ADDED)
        self.assertEqual([n for n, hits in defined.items() if len(hits) > 1], [])
        values_before, values_after = loc_values(run.loc_before), loc_values(run.loc_after)
        for c in run.gplan.copies:
            family = run.ds["modules"][c.gun]["category"]
            self.assertEqual(c.category, "%s_p%d" % (family, c.price10))
            for new, old in ((c.name, c.gun), (c.category, family)):
                hits = defined.get("GFX_EMI_" + new, [])
                self.assertEqual(len(hits), 1, new)
                self.assertEqual(texture(hits[0]), texture(before_blocks["GFX_EMI_" + old]), new)
            self.assertEqual(values_after.get(c.name), values_before[c.gun], c.name)
            want = values_before.get(title(family)) or ['"%s"' % run.family_titles[family]]
            self.assertEqual(values_after.get(title(c.category)), want, c.name)
        added_titles = [k for k in values_after if k.startswith("EQ_MOD_CAT_") and k not in values_before]
        self.assertEqual(len(added_titles), GUN_CATEGORIES)

    def test_very_heavy_title_from_family_titles(self):
        with self.assertRaises(PreconditionError) as cm:
            tc_assets.transform_gun_loc(GUN_LOC_FIXTURE, GUN_PLAN, {})
        self.assertIn("EQ_MOD_CAT_tank_big_armament_TITLE", str(cm.exception))
        self.assertEqual(tc_assets.read_titles(GUN_LOC_FIXTURE, [TEST_FAMILY]), {TEST_FAMILY: "Test Armaments"})
        with self.assertRaises(PreconditionError) as cm:
            tc_assets.read_titles(GUN_LOC_FIXTURE, [BIG_FAMILY])
        self.assertIn("EQ_MOD_CAT_tank_big_armament_TITLE", str(cm.exception))

        run = GunRun.get()
        self.assertEqual(tc_paths.TITLE_SOURCE_FILE, "localisation/english/equipment_l_english.yml")
        self.assertNotIn(tc_paths.TITLE_SOURCE_FILE, tc_paths.ALLOWED_PATHS)
        manifest = json.loads((run.root / "snapshot.json").read_text(encoding="utf-8"))
        self.assertIn(tc_paths.TITLE_SOURCE_FILE, manifest["files"])
        self.assertEqual(run.family_titles, {VERY_HEAVY: "Very Heavy Armament"})
        self.assertEqual(len(re.findall(r"(?m)^ EQ_MOD_CAT_%s_TITLE:" % VERY_HEAVY, run.source)), 1)
        self.assertNotIn(title(VERY_HEAVY), run.loc_before)
        families = gun_families(run)
        self.assertEqual(families[VERY_HEAVY], ["%s_p%d" % (VERY_HEAVY, p) for p in VERY_HEAVY_PRICES])
        for price in VERY_HEAVY_PRICES:
            self.assertIn(' tank_very_heavy_cannon_p%d:0 "Very-Heavy Cannon"\r\n'
                          ' EQ_MOD_CAT_%s_p%d_TITLE:0 "Very Heavy Armament"\r\n' % (price, VERY_HEAVY, price),
                          run.loc_after)
        self.assertEqual(run.loc_after.count('_TITLE:0 "Very Heavy Armament"\r\n'), len(VERY_HEAVY_PRICES))
        from_loc = [f for f in families if title(f) in run.loc_before]
        self.assertEqual(sorted(from_loc), sorted(set(GUN_FAMILIES) - {VERY_HEAVY}))
        for bad in ({}, {"tank_small_main_armament": "Small Armaments"}):
            with self.assertRaises(PreconditionError) as cm:
                tc_assets.transform_gun_loc(run.loc_before, run.gplan, bad)
            self.assertIn(title(VERY_HEAVY), str(cm.exception))


if __name__ == "__main__":
    unittest.main()
