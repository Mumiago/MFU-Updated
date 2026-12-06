"""Task 8C tests: gun unlocks and design renames (spec 13.2; rulings of 2026-12-03).
All reads go through the pristine snapshot, never the live tree."""
import dataclasses
import re
import shutil
import sys
import tempfile
import types
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_dataset  # noqa: E402
import tc_designs  # noqa: E402
import tc_guns  # noqa: E402
import tc_model  # noqa: E402
import tc_paths  # noqa: E402
import tc_techs  # noqa: E402
import tc_text  # noqa: E402
from tc_guns import GunCopy, GunPlan, Rename  # noqa: E402
from tc_text import PreconditionError  # noqa: E402
from test_techs import oracle_unlocks, unlock_rows  # noqa: E402

BOM = chr(0xFEFF)
M34 = "medium_tank_chassis_1934"
M36 = "medium_tank_chassis_1936"
M38 = "medium_tank_chassis_1938"
L34 = "light_tank_chassis_1934"
ROLE_L34 = "light_tank_rocket_chassis_1934"
ONE_MAN = "tank_light_one_man_tank_turret"
TWO_MAN = "tank_medium_two_man_tank_turret"
IMPROVED = "tank_medium_improved_three_man_tank_turret"
HMG = "tank_heavy_machine_gun"
VARIANT_ONLY_8 = (
    "tank_anti_air_cannon", "tank_anti_air_cannon_2", "tank_anti_air_cannon_3", "tank_early_heavy_howitzer",
    "tank_heavy_howitzer", "tank_heavy_rocket_mortar", "tank_medium_howitzer", "tank_medium_howitzer_2",
)
ITA_FILE = "history/countries/ITA - Italy.txt"
UK_FILE = "common/technologies/NSB_UK_armor.txt"
GER_FILE = "common/technologies/NSB_GER_armor.txt"
SOV_FILE = "history/countries/SOV - Soviet union.txt"
AI_DIR = "common/ai_equipment/"
FIX_PATH = "common/technologies/NSB_FIX_armor.txt"
AI_PATH = "common/ai_equipment/FIX_tank.txt"


def gcopy(gun, price10, chassis=(), turrets=()):
    return GunCopy(gun=gun, price10=price10, name="%s_p%d" % (gun, price10), category="fixture_family_p%d" % price10,
                   k10=30, d10=tc_model.discount10(price10), shared=bool(turrets), chassis=tuple(chassis),
                   turrets=tuple(turrets))


# Out of price order on purpose: the unlock lines come in ascending price.
FIXTURE_COPIES = (
    gcopy("tank_small_cannon", 73, (M36,)),
    gcopy("tank_small_cannon", 61, (M34,)),
    gcopy("tank_small_cannon_2", 73, (M36,)),
    gcopy("tank_small_cannon_2", 61, (M34,)),
    gcopy(HMG, 40, (L34,)),
    gcopy("tank_medium_cannon_2", 91, (M38,), (IMPROVED,)),
    gcopy("tank_heavy_cannon", 190, ("heavy_tank_chassis_1934",)),
)
FIXTURE_OFFERS = {
    (M36, TWO_MAN): ("tank_small_cannon_2_p73", "tank_small_cannon_p73"),
    (L34, ONE_MAN): ("tank_heavy_machine_gun_p40",),
    (M38, IMPROVED): ("tank_medium_cannon_2_p91",),
}


def fixture_gplan(*renames):
    return GunPlan(copies=FIXTURE_COPIES, offers=FIXTURE_OFFERS, renames=tuple(renames),
                   design_paths=frozenset(r.path for r in renames), duplicates=(), kept=())


FIXTURE_GPLAN = fixture_gplan()

UNLOCK_FIXTURE = helpers.crlf(
    "technologies = {\n"
    "\ttech_a = {\n"
    "\t\tenable_equipment_modules = {\n"
    "\t\t\ttank_small_cannon\n"
    "            tank_small_cannon_2 # keep me\n"
    "\t\t\ttank_medium_howitzer\n"
    "\t\t\ttank_light_casemate_turret\n"
    "\t\t\t#tank_heavy_machine_gun\n"
    "\t\t}\n"
    "\t\tresearch_cost = 1\n"
    "\t}\n"
    "\ttech_b = {\n"
    "\t\tenable_equipment_modules = { tank_heavy_machine_gun tank_medium_howitzer tank_small_cannon }\n"
    "\t}\n"
    "\ttech_c = {\n"
    "\t\tenable_equipments = { tank_small_cannon }\n"
    "\t\tenable_equipment_modules = {\n"
    "\t\t\ttank_medium_cannon_2 \n"
    "\t\t\ttank_heavy_cannon_2\n"
    "\t\t}\n"
    "\t}\n"
    "}\n"
)[:-2]
UNLOCK_FIXTURE_AFTER = helpers.crlf(
    "technologies = {\n"
    "\ttech_a = {\n"
    "\t\tenable_equipment_modules = {\n"
    "\t\t\ttank_small_cannon\n"
    "\t\t\ttank_small_cannon_p61\n"
    "\t\t\ttank_small_cannon_p73\n"
    "            tank_small_cannon_2 # keep me\n"
    "            tank_small_cannon_2_p61\n"
    "            tank_small_cannon_2_p73\n"
    "\t\t\ttank_medium_howitzer\n"
    "\t\t\ttank_light_casemate_turret\n"
    "\t\t\t#tank_heavy_machine_gun\n"
    "\t\t}\n"
    "\t\tresearch_cost = 1\n"
    "\t}\n"
    "\ttech_b = {\n"
    "\t\tenable_equipment_modules = { tank_heavy_machine_gun tank_heavy_machine_gun_p40 tank_medium_howitzer"
    " tank_small_cannon tank_small_cannon_p61 tank_small_cannon_p73 }\n"
    "\t}\n"
    "\ttech_c = {\n"
    "\t\tenable_equipments = { tank_small_cannon }\n"
    "\t\tenable_equipment_modules = {\n"
    "\t\t\ttank_medium_cannon_2 \n"
    "\t\t\ttank_medium_cannon_2_p91\n"
    "\t\t\ttank_heavy_cannon_2\n"
    "\t\t}\n"
    "\t}\n"
    "}\n"
)[:-2]


def variant_block(name, chassis, gun, turret, gun_tail="", twice=False):
    """A create_equipment_variant block, three tabs deep, as the technology files write it."""
    gun_line = "\t\t\t\t\tmain_armament_slot = %s%s\n" % (gun, gun_tail)
    return ("\t\t\tcreate_equipment_variant = {\n"
            "\t\t\t\tname = \"%s\"\n" % name
            + "\t\t\t\ttype = %s\n" % chassis
            + "\t\t\t\tparent_version = 0\n"
            "\t\t\t\tmodules = {\n"
            + gun_line + (gun_line if twice else "")
            + "\t\t\t\t\tturret_type_slot = %s\n" % turret
            + "\t\t\t\t\tsuspension_type_slot = tank_bogie_suspension\n"
            "\t\t\t\t}\n"
            "\t\t\t\tupgrades = {\n"
            "\t\t\t\t\ttank_nsb_engine_upgrade = 1\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n")


def design_file(*blocks):
    """A technology file (no final EOL) whose on_research_complete holds the blocks."""
    return helpers.crlf("technologies = {\n\ttech_a = {\n\t\ton_research_complete = {\n"
                        + "".join(blocks) + "\t\t}\n\t}\n}")


ROLE_BLOCK = variant_block("Fixture Tank", ROLE_L34, HMG, "tank_light_casemate_turret")
PLAIN_BLOCK = variant_block("Fixture Tank", L34, HMG, ONE_MAN, " # main gun")
PLAIN_BLOCK_AFTER = variant_block("Fixture Tank", L34, "tank_heavy_machine_gun_p40", ONE_MAN, " # main gun")
OTHER_BLOCK = variant_block("Other Tank", L34, HMG, ONE_MAN)
RENAME = Rename(path=FIX_PATH, design_name="Fixture Tank", chassis=L34, turret=ONE_MAN, old=HMG,
                new="tank_heavy_machine_gun_p40")
DESIGN_FIXTURE = design_file(ROLE_BLOCK, PLAIN_BLOCK, OTHER_BLOCK)
DESIGN_FIXTURE_AFTER = design_file(ROLE_BLOCK, PLAIN_BLOCK_AFTER, OTHER_BLOCK)


def ai_design(key, gun, allowed, comment=""):
    return ("\t%s = {%s\n" % (key, comment)
            + "\t\tpriority = {\n\t\t\tfactor = 1\n\t\t}\n"
            "\t\ttarget_variant = {\n"
            "\t\t\tmatch_value = 2500\n"
            "\t\t\ttype = %s\n" % M36
            + "\t\t\tmodules = {\n"
            "\t\t\t\tmain_armament_slot = %s\n" % gun
            + "\t\t\t\tturret_type_slot = %s\n" % TWO_MAN
            + "\t\t\t}\n"
            "\t\t}\n"
            "\t\tallowed_modules = {\n"
            + "".join("\t\t\t%s\n" % line for line in allowed)
            + "\t\t}\n"
            "\t}\n")


def ai_file(*designs):
    return helpers.crlf("FIX_medium_tanks = {\n\tcategory = land\n\tavailable_for = { FIX }\n"
                        "\troles = {\n\t\tland_medium_tank\n\t}\n" + "".join(designs) + "}\n")


AI_ALLOWED = ("tank_small_cannon ", TWO_MAN, "tank_small_cannon_2 # second gun", "tank_medium_howitzer",
              "tank_heavy_cannon")
AI_ALLOWED_AFTER = ("tank_small_cannon_p73 ", TWO_MAN, "tank_small_cannon_2_p73 # second gun", "tank_medium_howitzer",
                    "tank_heavy_cannon")
AI_OTHER = ai_design("other_medium_tank", "tank_small_cannon", ("tank_small_cannon",))
AI_FIXTURE = ai_file(ai_design("basic_medium_tank", "tank_small_cannon", AI_ALLOWED, " #Fixture I"), AI_OTHER)
AI_FIXTURE_AFTER = ai_file(ai_design("basic_medium_tank", "tank_small_cannon_p73", AI_ALLOWED_AFTER, " #Fixture I"),
                           AI_OTHER)
AI_RENAME = Rename(path=AI_PATH, design_name="FIX_medium_tanks/basic_medium_tank", chassis=M36, turret=TWO_MAN,
                   old="tank_small_cannon", new="tank_small_cannon_p73")

ALLOWED_OPEN_RE = re.compile(r"^[ \t]*allowed_modules[ \t]*=[ \t]*\{(.*)$")
NAME_RE = re.compile(r'(?m)^[ \t]*name[ \t]*=[ \t]*"([^"]*)"')
TYPE_RE = re.compile(r"(?m)^[ \t]*type[ \t]*=[ \t]*(\S+)")
MAIN_RE = re.compile(r"(?m)^[ \t]*main_armament_slot[ \t]*=[ \t]*([^\s#]+)")


def allowed_rows(text):
    """[(line index, words)] for each line inside an allowed_modules block, by a line reader."""
    rows = []
    inside = False
    for i, line in enumerate(text.split("\n")):
        code = line.split("#", 1)[0]
        if not inside:
            m = ALLOWED_OPEN_RE.match(code)
            if m is None:
                continue
            rest = m.group(1)
            inside = "}" not in rest
            rows.append((i, rest.split("}", 1)[0].split()))
        elif "}" in code:
            inside = False
            rows.append((i, code.split("}", 1)[0].split()))
        else:
            rows.append((i, code.split()))
    return rows


def variant_blocks(text):
    """[(name, type, Block)] of every create_equipment_variant block whose key begins its line, in file order."""
    out = []
    pos = 0
    while True:
        blk = tc_text.find_block(text, "create_equipment_variant", pos)
        if blk is None:
            return out
        body = text[blk.open + 1:blk.end - 1]
        name, chassis = NAME_RE.search(body), TYPE_RE.search(body)
        out.append((name.group(1) if name else None, chassis.group(1) if chassis else None, blk))
        pos = blk.end


def ai_block(text, design_name):
    """The design block of group/design in an AI file."""
    group, key = design_name.split("/")
    g = tc_text.find_block(text, group)
    return tc_text.find_block(text, key, g.open + 1, g.end - 1)


def changed_lines(before, after):
    a, b = before.split("\n"), after.split("\n")
    if len(a) != len(b):
        raise AssertionError("line count changed: %d -> %d" % (len(a), len(b)))
    return [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]


class Run:
    """One pass of the snapshot per test run. Technology files: transform_unlocks, transform_gun_unlocks,
    patch_designs, rename_designs. Light-site files: patch_light_sites, then rename_designs. Other design paths:
    rename_designs."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            root = helpers.pristine_root()
            ds = helpers.pristine_ds()
            plan = tc_model.build_plan(ds)
            gplan = tc_guns.build_gun_plan(ds, plan)
            plain = tc_guns.plain_guns(ds)
            copies = {g: [c.name for c in sorted(gplan.copies_of(g), key=lambda c: c.price10)] for g in plain}
            before = {rel: tc_text.read_text(root / rel) for rel in tc_paths.TECH_FILES}
            unlocked = {rel: tc_techs.transform_unlocks(t, plan) for rel, t in before.items()}
            gun = {rel: tc_designs.transform_gun_unlocks(t, gplan) for rel, t in unlocked.items()}
            patched = {rel: tc_techs.patch_designs(rel, t, plan) for rel, t in gun.items()}
            pristine, entering = {}, {}
            for rel in sorted(gplan.design_paths):
                pristine[rel] = tc_text.read_text(root / rel)
                text = patched[rel] if rel in patched else pristine[rel]
                entering[rel] = tc_techs.patch_light_sites(rel, text, plan)
            renamed = {rel: tc_designs.rename_designs(rel, t, gplan) for rel, t in entering.items()}
            ai_files = sorted(p.relative_to(root).as_posix() for p in (root / AI_DIR).glob("*_tank.txt"))
            cls.value = types.SimpleNamespace(
                root=root, ds=ds, plan=plan, gplan=gplan, plain=plain, copies=copies,
                copy_names=frozenset(c.name for c in gplan.copies), before=before, unlocked=unlocked, gun=gun,
                patched=patched, pristine=pristine, entering=entering, renamed=renamed, ai_files=ai_files)
        return cls.value


def ai_leftovers(run):
    """(file, line number, words) of each allowed_modules line in the AI tank files that still names a plain gun,
    after the renames."""
    out = []
    for rel in run.ai_files:
        text = run.renamed.get(rel) or tc_text.read_text(run.root / rel)
        for i, words in allowed_rows(text):
            if any(w in run.plain for w in words):
                out.append((rel, i + 1, tuple(words)))
    return out


class TestGunUnlocks(unittest.TestCase):
    def test_unlock_adds_all_copies_same_indent(self):
        self.assertEqual(tc_designs.transform_gun_unlocks(UNLOCK_FIXTURE, FIXTURE_GPLAN), UNLOCK_FIXTURE_AFTER)
        self.assertEqual(tc_designs.transform_gun_unlocks(BOM + UNLOCK_FIXTURE, FIXTURE_GPLAN),
                         BOM + UNLOCK_FIXTURE_AFTER)
        self.assertEqual(tc_designs.transform_gun_unlocks(UNLOCK_FIXTURE + "\r\n", FIXTURE_GPLAN),
                         UNLOCK_FIXTURE_AFTER + "\r\n")

        run = Run.get()
        for g, names in run.copies.items():
            self.assertTrue(names, g)
            prices = [int(n.rsplit("_p", 1)[1]) for n in names]
            self.assertEqual(prices, sorted(prices), g)
        indents = Counter()
        for rel, text in run.unlocked.items():
            self.assertEqual(run.gun[rel], oracle_unlocks(text, run.copies), rel)
            lines = text.split("\n")
            for i, (words, shared) in unlock_rows(text).items():
                if words and words[0] in run.copies and not shared:
                    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip(" \t"))]
                    indents[indent] += 1
                    block = "\n" + lines[i] + "\n" + "".join(indent + c + "\r\n" for c in run.copies[words[0]])
                    self.assertEqual(run.gun[rel].count(block), text.count("\n" + lines[i] + "\n"), (rel, i))
        self.assertEqual(sum(indents.values()), 63)

    def test_unlock_inline_block(self):
        out = tc_designs.transform_gun_unlocks(UNLOCK_FIXTURE, FIXTURE_GPLAN)
        self.assertIn("\t\tenable_equipment_modules = { tank_heavy_machine_gun tank_heavy_machine_gun_p40 "
                      "tank_medium_howitzer tank_small_cannon tank_small_cannon_p61 tank_small_cannon_p73 }\r\n", out)
        self.assertIn("\t\tenable_equipments = { tank_small_cannon }\r\n", out)
        shared = helpers.crlf("t = {\n\tenable_equipment_modules = { tank_small_cannon\n"
                              "\t\ttank_medium_howitzer tank_heavy_machine_gun # c\n\t}\n}\n")
        self.assertEqual(tc_designs.transform_gun_unlocks(shared, FIXTURE_GPLAN), helpers.crlf(
            "t = {\n\tenable_equipment_modules = { tank_small_cannon tank_small_cannon_p61 tank_small_cannon_p73\n"
            "\t\ttank_medium_howitzer tank_heavy_machine_gun tank_heavy_machine_gun_p40 # c\n\t}\n}\n"))
        for bad in ("{ a = b }", "{ \"tank_small_cannon\" }", "{ { tank_small_cannon } }"):
            with self.assertRaises(PreconditionError, msg=bad):
                tc_designs.transform_gun_unlocks(helpers.crlf("t = {\n\tenable_equipment_modules = %s\n}\n" % bad),
                                                 FIXTURE_GPLAN)
        self.assertEqual(tc_techs.add_unlocks(UNLOCK_FIXTURE, {}), UNLOCK_FIXTURE)
        self.assertEqual(tc_techs.add_unlocks(UNLOCK_FIXTURE, {"tank_medium_howitzer": ["x_1", "x_2"]}),
                         UNLOCK_FIXTURE.replace("\t\t\ttank_medium_howitzer\r\n",
                                                "\t\t\ttank_medium_howitzer\r\n\t\t\tx_1\r\n\t\t\tx_2\r\n")
                         .replace("tank_medium_howitzer tank_small_cannon", "tank_medium_howitzer x_1 x_2 "
                                                                            "tank_small_cannon"))

        run = Run.get()
        inline = 0
        for text in run.unlocked.values():
            for words, shared in unlock_rows(text).values():
                inline += shared and any(w in run.copies for w in words)
        self.assertEqual(inline, 0)

    def test_unlock_twice_raises(self):
        once = tc_designs.transform_gun_unlocks(UNLOCK_FIXTURE, FIXTURE_GPLAN)
        with self.assertRaises(PreconditionError) as cm:
            tc_designs.transform_gun_unlocks(once, FIXTURE_GPLAN)
        self.assertRegex(str(cm.exception), r"_p\d+")
        commented = UNLOCK_FIXTURE.replace("# keep me", "# tank_medium_cannon_2_p91")
        with self.assertRaises(PreconditionError) as cm:
            tc_designs.transform_gun_unlocks(commented, FIXTURE_GPLAN)
        self.assertIn("tank_medium_cannon_2_p91", str(cm.exception))
        longer = UNLOCK_FIXTURE.replace("# keep me", "# tank_medium_cannon_2_p910 tank_medium_cannon_2_p91_type")
        self.assertEqual(tc_designs.transform_gun_unlocks(longer, FIXTURE_GPLAN),
                         UNLOCK_FIXTURE_AFTER.replace("# keep me", "# tank_medium_cannon_2_p910 "
                                                      "tank_medium_cannon_2_p91_type"))

        run = Run.get()
        changed = 0
        for rel, text in run.gun.items():
            if text == run.unlocked[rel]:
                self.assertFalse([w for words, _ in unlock_rows(text).values() for w in words if w in run.copies], rel)
                continue
            changed += 1
            for again in (text, run.patched[rel], run.renamed.get(rel, text)):
                with self.assertRaises(PreconditionError, msg=rel):
                    tc_designs.transform_gun_unlocks(again, run.gplan)
        self.assertEqual(changed, 15)

    def test_variant_only_gun_unchanged(self):
        out = tc_designs.transform_gun_unlocks(UNLOCK_FIXTURE, FIXTURE_GPLAN)
        for word in ("tank_medium_howitzer", "tank_heavy_cannon_2", "tank_light_casemate_turret"):
            self.assertEqual(out.count(word), UNLOCK_FIXTURE.count(word), word)
            self.assertNotIn(word + "_p", out, word)
        self.assertIn("\t\t\ttank_medium_howitzer\r\n\t\t\ttank_light_casemate_turret\r\n", out)
        self.assertIn("\t\t\ttank_medium_cannon_2_p91\r\n\t\t\ttank_heavy_cannon_2\r\n\t\t}\r\n", out)

        run = Run.get()
        self.assertEqual(tc_guns.uncovered_guns(run.ds), ("heavy_smoothbore_cannon",))
        seen = Counter()
        for rel, text in run.unlocked.items():
            after = run.gun[rel]
            lines = text.split("\n")
            for gun in VARIANT_ONLY_8 + ("heavy_smoothbore_cannon",):
                self.assertNotIn(gun, run.copies)
                self.assertEqual(after.count(gun), text.count(gun), (rel, gun))
                self.assertNotIn(gun + "_p", after, (rel, gun))
            for i, (words, shared) in unlock_rows(text).items():
                for w in words:
                    if w in VARIANT_ONLY_8:
                        seen[w] += 1
                        pair = lines[i] + "\n" + lines[i + 1] + "\n"
                        self.assertEqual(after.count(pair), text.count(pair), (rel, i))
        self.assertEqual(dict(seen), {g: 1 for g in VARIANT_ONLY_8})


class TestRenameDesigns(unittest.TestCase):
    def test_rename_plain_design(self):
        gplan = fixture_gplan(RENAME, dataclasses.replace(RENAME, path="common/technologies/other.txt",
                                                          design_name="Ghost Tank"))
        self.assertEqual(tc_designs.rename_designs(FIX_PATH, DESIGN_FIXTURE, gplan), DESIGN_FIXTURE_AFTER)
        self.assertEqual(tc_designs.rename_designs(FIX_PATH, BOM + DESIGN_FIXTURE + "\r\n", gplan),
                         BOM + DESIGN_FIXTURE_AFTER + "\r\n")
        self.assertEqual(tc_designs.rename_designs(FIX_PATH.replace("/", "\\"), DESIGN_FIXTURE, gplan),
                         DESIGN_FIXTURE_AFTER)
        for rel in ("common/technologies/NSB_GER_armor.txt", "history/countries/FIX.txt"):
            self.assertEqual(tc_designs.rename_designs(rel, DESIGN_FIXTURE, gplan), DESIGN_FIXTURE, rel)

        run = Run.get()
        per_file = Counter(r.path for r in run.gplan.renames)
        self.assertEqual(sorted(run.renamed), sorted(per_file))
        for rel, after in run.renamed.items():
            before = run.entering[rel]
            for text in (before, after):
                self.assertEqual(text.count("\n"), text.count("\r\n"), rel)
                self.assertEqual(text.count("\r"), text.count("\r\n"), rel)
            self.assertEqual(after.startswith(BOM), run.pristine[rel].startswith(BOM), rel)
            self.assertEqual(after.endswith("\n"), run.pristine[rel].endswith("\n"), rel)
            main = 0
            for i, old, new in changed_lines(before, after):
                m_old, m_new = MAIN_RE.match(old), MAIN_RE.match(new)
                if m_old is None:
                    self.assertTrue(rel.startswith(AI_DIR), (rel, i, old))
                    continue
                main += 1
                self.assertIn(m_new.group(1), run.copy_names, (rel, i))
                self.assertIn(m_old.group(1), run.plain, (rel, i))
                self.assertTrue(m_new.group(1).startswith(m_old.group(1) + "_p"), (rel, i))
                self.assertEqual(new, old[:m_old.start(1)] + m_new.group(1) + old[m_old.end(1):], (rel, i))
            self.assertEqual(main, per_file[rel], rel)
        sov = run.renamed[SOV_FILE]
        [t37] = [b for n, t, b in variant_blocks(sov) if (n, t) == ("T-37A", "amphibious_tank_chassis_1")]
        self.assertEqual(MAIN_RE.findall(sov[t37.start:t37.end]), ["tank_heavy_machine_gun_p94"])

    def test_variant_design_keeps_original(self):
        gplan = fixture_gplan(RENAME)
        out = tc_designs.rename_designs(FIX_PATH, DESIGN_FIXTURE, gplan)
        blocks = variant_blocks(out)
        self.assertEqual([(n, t) for n, t, _ in blocks], [("Fixture Tank", ROLE_L34), ("Fixture Tank", L34),
                                                          ("Other Tank", L34)])
        role = blocks[0][2]
        self.assertEqual(out[role.start:role.end], helpers.crlf(ROLE_BLOCK)[3:].rstrip("\r\n"))
        self.assertNotIn("_p40", out[blocks[2][2].start:blocks[2][2].end])

        run = Run.get()
        role_blocks = 0
        for rel, after in run.renamed.items():
            if rel.startswith(AI_DIR):
                continue
            before = run.entering[rel]
            old, new = variant_blocks(before), variant_blocks(after)
            self.assertEqual([(n, t) for n, t, _ in new], [(n, t) for n, t, _ in old], rel)
            for (name, chassis, b), (_, _, a) in zip(old, new):
                c = run.ds["chassis"].get(chassis)
                if c is None or not c.get("role_of"):
                    continue
                self.assertEqual(after[a.start:a.end], before[b.start:b.end], (rel, name))
                guns = MAIN_RE.findall(before[b.start:b.end])
                role_blocks += bool(set(guns) & set(run.plain))
        self.assertEqual(role_blocks, 9)

    def test_rename_missing_block_raises(self):
        gplan = fixture_gplan(RENAME)
        cases = {
            "no such design": design_file(ROLE_BLOCK, OTHER_BLOCK),
            "wrong chassis": design_file(ROLE_BLOCK, PLAIN_BLOCK.replace(L34, "light_tank_chassis_1936"), OTHER_BLOCK),
            "wrong turret": design_file(PLAIN_BLOCK.replace(ONE_MAN, "tank_light_two_man_tank_turret")),
            "wrong gun": design_file(PLAIN_BLOCK.replace("= %s " % HMG, "= tank_small_cannon ")),
            "two blocks, one rename": design_file(PLAIN_BLOCK, PLAIN_BLOCK),
            "already renamed": DESIGN_FIXTURE_AFTER,
        }
        for label, text in cases.items():
            with self.assertRaises(PreconditionError, msg=label) as cm:
                tc_designs.rename_designs(FIX_PATH, text, gplan)
            for part in (FIX_PATH, "Fixture Tank", L34, ONE_MAN, HMG):
                self.assertIn(part, str(cm.exception), (label, part))
        with self.assertRaises(PreconditionError) as cm:
            tc_designs.rename_designs(FIX_PATH, DESIGN_FIXTURE, fixture_gplan(RENAME, RENAME))
        self.assertIn("Fixture Tank", str(cm.exception))
        twice = design_file(variant_block("Fixture Tank", L34, HMG, ONE_MAN, twice=True))
        with self.assertRaises(PreconditionError) as cm:
            tc_designs.rename_designs(FIX_PATH, twice, gplan)
        self.assertIn("Fixture Tank", str(cm.exception))
        self.assertIn("main_armament_slot", str(cm.exception))
        self.assertEqual(tc_designs.rename_designs(FIX_PATH, design_file(PLAIN_BLOCK, PLAIN_BLOCK),
                                                   fixture_gplan(RENAME, RENAME)),
                         design_file(PLAIN_BLOCK_AFTER, PLAIN_BLOCK_AFTER))

        run = Run.get()
        for rel, text in run.renamed.items():
            with self.assertRaises(PreconditionError, msg=rel) as cm:
                tc_designs.rename_designs(rel, text, run.gplan)
            self.assertIn(rel, str(cm.exception))

    def test_no_plain_design_names_original_gun(self):
        run = Run.get()
        parent = Path(tempfile.mkdtemp(prefix="tc_designs_"))
        self.addCleanup(shutil.rmtree, str(parent), True)
        tree = parent / "tree"
        for d in tc_paths.SOURCE_DIRS:
            shutil.copytree(str(run.root / d), str(tree / d))
        for rel, text in run.renamed.items():
            tc_text.write_text(tree / rel, text)
        ds = tc_dataset.load(tc_dataset.build(tree, parent / "after.json"))
        self.assertEqual(len(ds["designs"]), len(run.ds["designs"]))
        plain = set(run.plain)
        original, copied = Counter(), Counter()
        for d in ds["designs"]:
            c = ds["chassis"].get(d["type"])
            gun = d["modules"].get("main_armament_slot")
            key = (d["file"], d["name"], d["type"], d["modules"].get("turret_type_slot"), gun)
            if gun in run.copy_names:
                copied[key] += 1
            if c is None or c.get("role_of") or c["type"] != ["armor"]:
                continue
            if gun in plain:
                original[key] += 1
        self.assertEqual(original, Counter(run.gplan.kept))
        self.assertEqual(copied, Counter((r.path, r.design_name, r.chassis, r.turret, r.new) for r in run.gplan.renames))
        self.assertEqual(sum(copied.values()), 229)

    def test_rename_by_full_key(self):
        matilda = (variant_block("Matilda II", M36, "tank_small_cannon", TWO_MAN)
                   + variant_block("Matilda II", M36, "tank_small_cannon_2", TWO_MAN))
        renames = (Rename(FIX_PATH, "Matilda II", M36, TWO_MAN, "tank_small_cannon_2", "tank_small_cannon_2_p73"),
                   Rename(FIX_PATH, "Matilda II", M36, TWO_MAN, "tank_small_cannon", "tank_small_cannon_p73"))
        self.assertEqual(tc_designs.rename_designs(FIX_PATH, design_file(matilda), fixture_gplan(*renames)),
                         design_file(variant_block("Matilda II", M36, "tank_small_cannon_p73", TWO_MAN)
                                     + variant_block("Matilda II", M36, "tank_small_cannon_2_p73", TWO_MAN)))

        run = Run.get()
        ita = run.renamed[ITA_FILE].split("\n")
        self.assertEqual(ita[391], '\t\tname = "Carro Veloce L3"\r')
        self.assertEqual(ita[392], "\t\ttype = %s\r" % ROLE_L34)
        self.assertEqual(ita[395], "\t\t\tmain_armament_slot = tank_heavy_machine_gun\r")
        self.assertEqual(ita[409], '\t\tname = "Carro Veloce L3"\r')
        self.assertEqual(ita[410], "\t\ttype = %s\r" % L34)
        self.assertEqual(ita[413], "\t\t\tmain_armament_slot = tank_heavy_machine_gun_p40\r")
        self.assertEqual(len(changed_lines(run.entering[ITA_FILE], run.renamed[ITA_FILE])), 1)
        want = {
            (UK_FILE, "Matilda II"): ["tank_high_velocity_cannon_p235", "tank_small_cannon_2_p235"],
            (UK_FILE, "Cruiser Mk.V Covenanter"): ["tank_small_cannon_2_p70", "tank_small_cannon_2_p70"],
            (GER_FILE, "E-50"): ["tank_heavy_cannon_2_p170", "tank_heavy_cannon_2_p170"],
        }
        for (rel, name), guns in want.items():
            text = run.renamed[rel]
            found = [MAIN_RE.findall(text[b.start:b.end]) for n, _, b in variant_blocks(text) if n == name]
            self.assertEqual(found, [[g] for g in guns], (rel, name))

    def test_ai_design_allowed_modules(self):
        gplan = fixture_gplan(AI_RENAME)
        self.assertEqual(tc_designs.rename_designs(AI_PATH, AI_FIXTURE, gplan), AI_FIXTURE_AFTER)
        self.assertEqual(tc_designs.rename_designs(AI_PATH, BOM + AI_FIXTURE[:-2], gplan), BOM + AI_FIXTURE_AFTER[:-2])
        for text in (AI_FIXTURE_AFTER, ai_file(AI_OTHER),
                     AI_FIXTURE.replace("main_armament_slot = tank_small_cannon\r\n",
                                        "main_armament_slot = tank_small_cannon\r\n"
                                        "\t\t\t\tmain_armament_slot = tank_small_cannon\r\n", 1)):
            with self.assertRaises(PreconditionError) as cm:
                tc_designs.rename_designs(AI_PATH, text, gplan)
            self.assertIn(AI_PATH, str(cm.exception))
            self.assertIn("FIX_medium_tanks/basic_medium_tank", str(cm.exception))

        run = Run.get()
        ai = [r for r in run.gplan.renames if r.path.startswith(AI_DIR)]
        self.assertEqual(len(ai), 20)
        replaced = 0
        for r in ai:
            before, after = run.entering[r.path], run.renamed[r.path]
            b, a = ai_block(before, r.design_name), ai_block(after, r.design_name)
            old_body, new_body = before[b.start:b.end], after[a.start:a.end]
            self.assertEqual(MAIN_RE.findall(old_body), [r.old], r)
            self.assertEqual(MAIN_RE.findall(new_body), [r.new], r)
            old_allowed = [w for _, words in allowed_rows(old_body) for w in words]
            new_allowed = [w for _, words in allowed_rows(new_body) for w in words]
            self.assertIn(r.old, old_allowed, r)
            self.assertNotIn(r.old, new_allowed, r)
            self.assertIn(r.new, new_allowed, r)
            self.assertEqual(len(new_allowed), len(old_allowed), r)
            for o, n in zip(old_allowed, new_allowed):
                if o == n:
                    continue
                replaced += 1
                self.assertEqual(n, run.gplan.copy_for(o, r.chassis, r.turret).name, r)
        leftovers = ai_leftovers(run)
        self.assertEqual(replaced, 22)
        self.assertEqual(leftovers, [("common/ai_equipment/USA_tank.txt", 46, ("tank_medium_cannon_2",))])
        kept = [k for k in run.gplan.kept if k[0].startswith(AI_DIR)]
        self.assertEqual(kept, [("common/ai_equipment/USA_tank.txt", "USA_medium_tanks/basic_medium_tank_improved",
                                 "medium_tank_chassis_1940", "tank_medium_casemate_turret", "tank_medium_cannon_2")])


class TestCounts(unittest.TestCase):
    def test_snapshot_unlock_counts(self):
        run = Run.get()
        tokens = added = 0
        for rel, before in run.before.items():
            b_words = [w for words, _ in unlock_rows(before).values() for w in words]
            u_words = [w for words, _ in unlock_rows(run.unlocked[rel]).values() for w in words]
            g_words = [w for words, _ in unlock_rows(run.gun[rel]).values() for w in words]
            tokens += sum(w in run.copies for w in b_words)
            self.assertFalse([w for w in u_words if w in run.copy_names], rel)
            n = sum(w in run.copy_names for w in g_words)
            self.assertEqual(n, sum(len(run.copies.get(w, ())) for w in u_words), rel)
            self.assertEqual(len(g_words), len(u_words) + n, rel)
            added += n
            for text in (run.gun[rel], run.patched[rel], run.renamed.get(rel, run.patched[rel])):
                self.assertEqual(text.count("\n"), text.count("\r\n"), rel)
                self.assertEqual(text.count("\r"), text.count("\r\n"), rel)
                self.assertEqual(text.startswith(BOM), before.startswith(BOM), rel)
                self.assertEqual(text.endswith("\n"), before.endswith("\n"), rel)
                self.assertEqual(text[-40:], before[-40:], rel)
        renames = 0
        for rel, text in run.renamed.items():
            self.assertFalse([g for g in MAIN_RE.findall(run.entering[rel]) if g in run.copy_names], rel)
            renames += sum(g in run.copy_names for g in MAIN_RE.findall(text))
        self.assertEqual(tokens, 63)
        self.assertEqual(added, 994)
        self.assertEqual(renames, 229)
        self.assertEqual(len(run.renamed), 48)


if __name__ == "__main__":
    unittest.main()
