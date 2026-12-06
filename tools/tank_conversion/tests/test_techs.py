"""Task 7 tests: the technology files transform (spec 6.1.5).
All reads go through the pristine snapshot, never the live tree."""
import re
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_model  # noqa: E402
import tc_paths  # noqa: E402
import tc_techs  # noqa: E402
import tc_text  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

BOM = chr(0xFEFF)
USA_FILE = "common/technologies/NSB_USA_armor.txt"
AI_USA_FILE = "common/ai_equipment/USA_tank.txt"
VICKERS_FILE = "common/technologies/zzz_oak_vickers_hidden_techs.txt"
TANK_MODULES_FILE = "common/technologies/Tank_modules.txt"
M3_PART = "tank_medium_casemate_turret_early"
M3_CHASSIS = "medium_tank_chassis_1940"
SPECIAL_MEDIUM = ("tank_medium_special_casemate_turret", "tank_medium_special_opentop_turret")
INVALID_DESIGNS = (
    ("common/technologies/NSB_CAN_armor.txt", "A39 Tortoise"),
    ("common/technologies/NSB_ITA_armor.txt", "M11/39"),
    ("common/technologies/NSB_POL_armor.txt", "A39 Tortoise"),
    ("common/technologies/NSB_ROM_armor.txt", "Maresal"),
    ("common/technologies/NSB_UK_armor.txt", "A39 Tortoise"),
)
TWELVE = " " * 12
LIGHT_PART = "tank_light_casemate_turret"
LIGHT_CHASSIS = "light_tank_chassis_1934"
LIGHT_CLONE = "tank_light_casemate_turret_p40"
LIGHT_SITES = {
    "history/countries/ITA - Italy.txt": 397,
    "history/countries/POL - Poland.txt": 290,
    "history/countries/SOV - Soviet union.txt": 272,
    "common/national_focus/spain.txt": 13836,
}


def variant(part, price10, chassis=(), clone=True):
    return tc_model.Variant(
        part=part, price10=price10,
        name="%s_p%d" % (part, price10) if clone else part,
        category=tc_model.clone_category(part + "_type", price10) if clone else part + "_type",
        d10=tc_model.discount10(price10), sources=(), chassis=tuple(chassis))


FIXTURE_PLAN = tc_model.ClonePlan(variants=(
    variant("oak_vickers_archer_mount", 100, clone=False),
    variant("oak_vickers_archer_mount", 130),
    variant("tank_light_casemate_turret", 35, clone=False),
    variant("tank_light_casemate_turret", 40, (LIGHT_CHASSIS,)),
    variant("tank_light_casemate_turret", 45),
    variant("tank_medium_casemate_turret", 100, clone=False),
    variant("tank_medium_casemate_turret", 130),
    variant("tank_medium_casemate_turret", 136),
    variant(M3_PART, 60, ("medium_tank_chassis_1936",), clone=False),
    variant(M3_PART, 115, (M3_CHASSIS, "medium_tank_chassis_1940_b")),
    variant("tank_medium_opentop_turret_early", 60, clone=False),
    variant("tank_medium_opentop_turret_early", 73),
    variant("tank_medium_opentop_turret_early", 91),
    variant("tank_medium_special_casemate_turret", 120, clone=False),
), chassis_swaps={}, unreachable=())

UNLOCK_FIXTURE = helpers.crlf(
    "technologies = {\n"
    "\ttech_a = {\n"
    "\t\tenable_equipment_modules = {\n"
    "\t\t\ttank_light_three_man_tank_turret\n"
    "            tank_medium_casemate_turret\n"
    "\t\t\ttank_light_casemate_turret # keep me\n"
    "\t\t\ttank_medium_special_casemate_turret\n"
    "\t\t\t#tank_medium_casemate_turret_early\n"
    "\t\t}\n"
    "\t\tresearch_cost = 1\n"
    "\t}\n"
    "\ttech_b = {\n"
    "\t\tenable_equipment_modules = { amphibious_drive oak_vickers_archer_mount tank_light_casemate_turret }\n"
    "\t}\n"
    "\ttech_c = {\n"
    "\t\tenable_equipment_modules = {\n"
    "\t\t\ttank_medium_opentop_turret_early \n"
    "\t\t\ttank_medium_opentop_turret_late\n"
    "\t\t}\n"
    "\t\tenable_equipments = { tank_medium_casemate_turret }\n"
    "\t}\n"
    "}\n"
)[:-2]
UNLOCK_FIXTURE_AFTER = helpers.crlf(
    "technologies = {\n"
    "\ttech_a = {\n"
    "\t\tenable_equipment_modules = {\n"
    "\t\t\ttank_light_three_man_tank_turret\n"
    "            tank_medium_casemate_turret\n"
    "            tank_medium_casemate_turret_p130\n"
    "            tank_medium_casemate_turret_p136\n"
    "\t\t\ttank_light_casemate_turret # keep me\n"
    "\t\t\ttank_light_casemate_turret_p40\n"
    "\t\t\ttank_light_casemate_turret_p45\n"
    "\t\t\ttank_medium_special_casemate_turret\n"
    "\t\t\t#tank_medium_casemate_turret_early\n"
    "\t\t}\n"
    "\t\tresearch_cost = 1\n"
    "\t}\n"
    "\ttech_b = {\n"
    "\t\tenable_equipment_modules = { amphibious_drive oak_vickers_archer_mount oak_vickers_archer_mount_p130"
    " tank_light_casemate_turret tank_light_casemate_turret_p40 tank_light_casemate_turret_p45 }\n"
    "\t}\n"
    "\ttech_c = {\n"
    "\t\tenable_equipment_modules = {\n"
    "\t\t\ttank_medium_opentop_turret_early \n"
    "\t\t\ttank_medium_opentop_turret_early_p73\n"
    "\t\t\ttank_medium_opentop_turret_early_p91\n"
    "\t\t\ttank_medium_opentop_turret_late\n"
    "\t\t}\n"
    "\t\tenable_equipments = { tank_medium_casemate_turret }\n"
    "\t}\n"
    "}\n"
)[:-2]


def design(name, slots, indent="\t\t\t"):
    """A create_equipment_variant block with the given name and module slot lines."""
    return (indent + "create_equipment_variant = {\n"
            + indent + "\tname = \"%s\"\n" % name
            + indent + "\ttype = medium_tank_destroyer_chassis_1940\n"
            + indent + "\tmodules = {\n"
            + "".join(indent + "\t%s = %s\n" % slot for slot in slots)
            + indent + "\t}\n"
            + indent + "\tupgrades = {\n"
            + indent + "\t\ttank_nsb_engine_upgrade = 7\n"
            + indent + "\t}\n"
            + indent + "}\n")


M3_SLOTS = (("main_armament_slot", "tank_medium_cannon_2"), ("turret_type_slot", M3_PART),
            ("radio_slot", "tank_radio_1"), ("special_type_slot_1", "secondary_turret_small_cannon"),
            ("special_type_slot_2", "secondary_turret_hmg"))
M3_SLOTS_AFTER = (("main_armament_slot", "tank_medium_cannon_2"), ("turret_type_slot", M3_PART + "_p115"),
                  ("radio_slot", "tank_radio_1"))


def design_file(*designs):
    return helpers.crlf("technologies = {\n\tusa_tech = {\n\t\ton_research_complete = {\n"
                        + "".join(designs) + "\t\t}\n\t}\n}")


M3_FIXTURE = design_file(design("M3 Grant", M3_SLOTS), design("M3 Lee", M3_SLOTS, "           \t"),
                         design("M3 Late", M3_SLOTS))
M3_FIXTURE_AFTER = design_file(design("M3 Grant", M3_SLOTS), design("M3 Lee", M3_SLOTS_AFTER, "           \t"),
                               design("M3 Late", M3_SLOTS))

def light_design(chassis, turret=LIGHT_PART, extra=""):
    """A create_equipment_variant block, as the four light 1934 sites write it, three tabs deep."""
    return ("\t\t\tcreate_equipment_variant = {\n"
            "\t\t\t\tname = \"Carro Veloce L3\"\n"
            + ("\t\t\t\ttype = %s\n" % chassis if chassis else "")
            + extra
            + "\t\t\t\tparent_version = 0\n"
            "\t\t\t\tmodules = {\n"
            "\t\t\t\t\tmain_armament_slot = tank_heavy_machine_gun\n"
            "\t\t\t\t\tturret_type_slot = %s\n" % turret
            + "\t\t\t\t\tsuspension_type_slot = tank_bogie_suspension\n"
            "\t\t\t\t}\n"
            "\t\t\t}\n")


def light_file(*parts):
    """A focus file (no final EOL) whose completion_reward holds parts."""
    return helpers.crlf("focus_tree = {\n\tfocus = {\n\t\tid = SPA_tanks\n\t\tcompletion_reward = {\n"
                        + "".join(parts) + "\t\t}\n\t}\n}")


LIGHT_DECOYS = (light_design("light_tank_chassis_1936", "tank_light_two_man_tank_turret"),
                light_design(LIGHT_CHASSIS, "tank_light_casemate_turret_late"))
LIGHT_FIXTURE = light_file(LIGHT_DECOYS[0], light_design("light_tank_rocket_chassis_1934"), LIGHT_DECOYS[1])
LIGHT_FIXTURE_AFTER = light_file(LIGHT_DECOYS[0], light_design("light_tank_rocket_chassis_1934", LIGHT_CLONE),
                                 LIGHT_DECOYS[1])
LIGHT_FILE = "history/countries/ITA - Italy.txt"

UNLOCK_OPEN_RE = re.compile(r"^[ \t]*enable_equipment_modules[ \t]*=[ \t]*\{(.*)$")


def unlock_rows(text):
    """{line index: (words, shared)} for each line inside an enable_equipment_modules block, by a line reader
    independent of tc_techs. shared: the words share the line with a brace or with each other."""
    rows = {}
    inside = False
    for i, line in enumerate(text.split("\n")):
        code = line.split("#", 1)[0]
        if not inside:
            m = UNLOCK_OPEN_RE.match(code)
            if m is None:
                continue
            rest = m.group(1)
            inside = "}" not in rest
            words = rest.split("}", 1)[0].split()
            rows[i] = (words, True)
        elif "}" in code:
            inside = False
            rows[i] = (code.split("}", 1)[0].split(), True)
        else:
            words = code.split()
            rows[i] = (words, len(words) > 1)
    return rows


def oracle_unlocks(text, clones):
    """The expected text: each lone housing word gets one line per clone after its line (same indent, CRLF);
    a word that shares its line gets ` <clone>` words after it."""
    lines = text.split("\n")
    rows = unlock_rows(text)
    out = []
    for i, line in enumerate(lines):
        if i not in rows or not any(clones.get(w) for w in rows[i][0]):
            out.append(line)
            continue
        words, shared = rows[i]
        if shared:
            code, sep, comment = line.partition("#")
            for w in sorted(set(words)):
                code = re.sub(r"(?<![^\s{])%s(?![^\s}])" % re.escape(w),
                              w + "".join(" " + c for c in clones.get(w, ())), code)
            out.append(code + sep + comment)
        else:
            indent = line[:len(line) - len(line.lstrip(" \t"))]
            out.append(line)
            out += [indent + c + "\r" for c in clones[words[0]]]
    return "\n".join(out)


def designs(text):
    """[(name, Block)] of every create_equipment_variant block, in file order."""
    out = []
    pos = 0
    while True:
        blk = tc_text.find_block(text, "create_equipment_variant", pos)
        if blk is None:
            return out
        name = re.search(r'(?m)^[ \t]*name[ \t]*=[ \t]*"([^"]*)"', text[blk.open + 1:blk.end - 1])
        out.append((name.group(1) if name else None, blk))
        pos = blk.end


def design_text(text, name):
    [blk] = [b for n, b in designs(text) if n == name]
    return text[tc_text.line_start(text, blk.start):tc_text.line_end(text, blk.end - 1)]


class Run:
    """One transform of the snapshot per test run: unlocks first, then designs."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            root = helpers.pristine_root()
            ds = helpers.pristine_ds()
            plan = tc_model.build_plan(ds)
            before = {rel: tc_text.read_text(root / rel) for rel in tc_paths.TECH_FILES}
            unlocked = {rel: tc_techs.transform_unlocks(t, plan) for rel, t in before.items()}
            after = {rel: tc_techs.patch_designs(rel, t, plan) for rel, t in unlocked.items()}
            clones = {p: [v.name for v in plan.clones_of(p)] for p in tc_model.housing_parts(ds)}
            cls.value = types.SimpleNamespace(root=root, ds=ds, plan=plan, before=before, unlocked=unlocked,
                                              after=after, clones=clones,
                                              housing=frozenset(tc_model.housing_parts(ds)),
                                              clone_names=frozenset(c for cs in clones.values() for c in cs))
        return cls.value


class TestTechs(unittest.TestCase):
    def test_unlock_appends_clones_same_indent(self):
        self.assertEqual(tc_techs.transform_unlocks(UNLOCK_FIXTURE, FIXTURE_PLAN), UNLOCK_FIXTURE_AFTER)
        self.assertEqual(tc_techs.transform_unlocks(BOM + UNLOCK_FIXTURE, FIXTURE_PLAN), BOM + UNLOCK_FIXTURE_AFTER)
        with_eol = UNLOCK_FIXTURE + "\r\n"
        self.assertEqual(tc_techs.transform_unlocks(with_eol, FIXTURE_PLAN), UNLOCK_FIXTURE_AFTER + "\r\n")

        run = Run.get()
        twelve_sites = 0
        for rel, before in run.before.items():
            after = run.unlocked[rel]
            for i, (words, shared) in unlock_rows(before).items():
                if shared or not words or not run.clones.get(words[0]):
                    continue
                line = before.split("\n")[i] + "\n"
                indent = line[:len(line) - len(line.lstrip(" \t"))]
                self.assertIn(indent, ("\t\t\t", TWELVE), (rel, line))
                twelve_sites += indent == TWELVE
                block = "\n" + line + "".join(indent + c + "\r\n" for c in run.clones[words[0]])
                self.assertEqual(after.count(block), before.count("\n" + line), (rel, line))
        self.assertEqual(twelve_sites, 30)
        bul = run.unlocked["common/technologies/NSB_BUL_armor.txt"]
        self.assertIn("\t\t\ttank_medium_three_man_tank_turret\r\n"
                      + TWELVE + "tank_medium_casemate_turret\r\n"
                      + TWELVE + "tank_medium_casemate_turret_p130\r\n"
                      + TWELVE + "tank_medium_casemate_turret_p136\r\n"
                      + "\t\t\ttank_medium_opentop_turret\r\n"
                      + "\t\t\ttank_medium_opentop_turret_p130\r\n"
                      + "\t\t\ttank_medium_opentop_turret_p136\r\n"
                      + "\t\t\tcupola\r\n", bul)

    def test_unlock_inline_block(self):
        out = tc_techs.transform_unlocks(UNLOCK_FIXTURE, FIXTURE_PLAN)
        self.assertIn("\t\tenable_equipment_modules = { amphibious_drive oak_vickers_archer_mount "
                      "oak_vickers_archer_mount_p130 tank_light_casemate_turret tank_light_casemate_turret_p40 "
                      "tank_light_casemate_turret_p45 }\r\n", out)
        shared = helpers.crlf("t = {\n\tenable_equipment_modules = { tank_light_casemate_turret\n"
                              "\t\tamphibious_drive tank_medium_casemate_turret # c\n\t}\n}\n")
        self.assertEqual(tc_techs.transform_unlocks(shared, FIXTURE_PLAN), helpers.crlf(
            "t = {\n\tenable_equipment_modules = { tank_light_casemate_turret tank_light_casemate_turret_p40"
            " tank_light_casemate_turret_p45\n"
            "\t\tamphibious_drive tank_medium_casemate_turret tank_medium_casemate_turret_p130"
            " tank_medium_casemate_turret_p136 # c\n\t}\n}\n"))
        hidden = helpers.crlf("t = { enable_equipment_modules = { tank_light_casemate_turret } }\n")
        with self.assertRaises(PreconditionError) as cm:
            tc_techs.transform_unlocks(hidden, FIXTURE_PLAN)
        self.assertIn("enable_equipment_modules", str(cm.exception))
        for bad in ("{ a = b }", "{ \"tank_light_casemate_turret\" }", "{ { tank_light_casemate_turret } }"):
            with self.assertRaises(PreconditionError):
                tc_techs.transform_unlocks(helpers.crlf("t = {\n\tenable_equipment_modules = %s\n}\n" % bad),
                                           FIXTURE_PLAN)

        run = Run.get()
        old = "\t\tenable_equipment_modules = { oak_vickers_archer_mount }\r\n"
        self.assertEqual(run.clones["oak_vickers_archer_mount"], ["oak_vickers_archer_mount_p130"])
        new = "\t\tenable_equipment_modules = { oak_vickers_archer_mount oak_vickers_archer_mount_p130 }\r\n"
        before = run.before[VICKERS_FILE]
        self.assertEqual(before.count(old), 1)
        self.assertEqual(run.unlocked[VICKERS_FILE], before.replace(old, new))

    def test_unlock_trailing_space_line(self):
        out = tc_techs.transform_unlocks(UNLOCK_FIXTURE, FIXTURE_PLAN)
        self.assertIn("\t\t\ttank_medium_opentop_turret_early \r\n"
                      "\t\t\ttank_medium_opentop_turret_early_p73\r\n"
                      "\t\t\ttank_medium_opentop_turret_early_p91\r\n"
                      "\t\t\ttank_medium_opentop_turret_late\r\n", out)

        run = Run.get()
        before, after = run.before[TANK_MODULES_FILE], run.unlocked[TANK_MODULES_FILE]
        line = "\t\t\ttank_medium_opentop_turret_early \r\n"
        self.assertEqual(before.split("\n")[41] + "\n", line)
        self.assertEqual(before.count(line), 1)
        self.assertEqual(run.clones["tank_medium_opentop_turret_early"],
                         ["tank_medium_opentop_turret_early_p%d" % p for p in (73, 91, 104, 115)])
        self.assertIn(line + "".join("\t\t\t%s\r\n" % c for c in run.clones["tank_medium_opentop_turret_early"])
                      + "\t\t\ttank_medium_opentop_turret_late\r\n", after)
        self.assertEqual(after.count(" \r\n"), before.count(" \r\n"))

    def test_part_without_clones_unchanged(self):
        plain = helpers.crlf("t = {\n\tenable_equipment_modules = {\n\t\ttank_medium_special_casemate_turret\n"
                             "\t\ttank_medium_opentop_turret_late\n\t}\n"
                             "\tenable_equipment_modules = { tank_medium_special_casemate_turret }\n}")
        self.assertEqual(tc_techs.transform_unlocks(plain, FIXTURE_PLAN), plain)
        out = tc_techs.transform_unlocks(UNLOCK_FIXTURE, FIXTURE_PLAN)
        self.assertIn("\t\t\ttank_light_casemate_turret_p45\r\n\t\t\ttank_medium_special_casemate_turret\r\n"
                      "\t\t\t#tank_medium_casemate_turret_early\r\n\t\t}\r\n", out)
        self.assertIn("\t\tenable_equipments = { tank_medium_casemate_turret }\r\n", out)

        run = Run.get()
        sites = 0
        for part in SPECIAL_MEDIUM:
            self.assertIn(part, run.housing)
            self.assertEqual(run.plan.clones_of(part), ())
            for rel, before in run.before.items():
                after = run.unlocked[rel]
                self.assertNotIn(part + "_p", after, rel)
                self.assertEqual(after.count(part), before.count(part), rel)
                lines = before.split("\n")
                for i, line in enumerate(lines):
                    if line.strip() == part:
                        sites += 1
                        pair = line + "\n" + lines[i + 1] + "\n"
                        self.assertEqual(after.count(pair), before.count(pair), (rel, i))
        self.assertEqual(sites, 4)

    def test_unlock_twice_raises(self):
        once = tc_techs.transform_unlocks(UNLOCK_FIXTURE, FIXTURE_PLAN)
        with self.assertRaises(PreconditionError) as cm:
            tc_techs.transform_unlocks(once, FIXTURE_PLAN)
        self.assertRegex(str(cm.exception), r"_p\d+")
        commented = UNLOCK_FIXTURE.replace("# keep me", "# tank_light_casemate_turret_p45")
        with self.assertRaises(PreconditionError) as cm:
            tc_techs.transform_unlocks(commented, FIXTURE_PLAN)
        self.assertIn("tank_light_casemate_turret_p45", str(cm.exception))
        longer = UNLOCK_FIXTURE.replace("# keep me", "# tank_light_casemate_turret_p450 tank_light_casemate_turret_p45_type")
        self.assertEqual(tc_techs.transform_unlocks(longer, FIXTURE_PLAN),
                         UNLOCK_FIXTURE_AFTER.replace("# keep me", "# tank_light_casemate_turret_p450 "
                                                      "tank_light_casemate_turret_p45_type"))

        run = Run.get()
        for rel, text in run.unlocked.items():
            with self.assertRaises(PreconditionError, msg=rel):
                tc_techs.transform_unlocks(text, run.plan)
            with self.assertRaises(PreconditionError, msg=rel):
                tc_techs.transform_unlocks(run.after[rel], run.plan)

    def test_m3_lee_patched(self):
        self.assertEqual(tc_techs.patch_designs(USA_FILE, M3_FIXTURE, FIXTURE_PLAN), M3_FIXTURE_AFTER)
        grant, late = design("M3 Grant", M3_SLOTS), design("M3 Late", M3_SLOTS)
        lee = design("M3 Lee", M3_SLOTS, "           \t")
        cases = {
            "turret_type_slot": [s for s in M3_SLOTS if s[0] != "turret_type_slot"],
            "secondary_turret_small_cannon": [s for s in M3_SLOTS if s[0] != "special_type_slot_1"],
            "secondary_turret_hmg": [s for s in M3_SLOTS if s[0] != "special_type_slot_2"],
        }
        for piece, slots in cases.items():
            text = design_file(grant, design("M3 Lee", slots, "           \t"), late)
            with self.assertRaises(PreconditionError) as cm:
                tc_techs.patch_designs(USA_FILE, text, FIXTURE_PLAN)
            self.assertIn(piece, str(cm.exception))
            self.assertIn("M3 Lee", str(cm.exception))
        no_modules = lee.replace("\tmodules = {", "\tmodulez = {")
        self.assertNotEqual(no_modules, lee)
        for text in (design_file(grant, late), design_file(grant, lee, lee), M3_FIXTURE_AFTER,
                     design_file(grant, no_modules, late)):
            with self.assertRaises(PreconditionError) as cm:
                tc_techs.patch_designs(USA_FILE, text, FIXTURE_PLAN)
            self.assertIn("M3 Lee", str(cm.exception))
        no_variant = tc_model.ClonePlan(variants=(), chassis_swaps={}, unreachable=())
        with self.assertRaises(PreconditionError) as cm:
            tc_techs.patch_designs(USA_FILE, M3_FIXTURE, no_variant)
        self.assertIn(M3_CHASSIS, str(cm.exception))

        run = Run.get()
        name = run.plan.variant(M3_PART, M3_CHASSIS).name
        self.assertEqual(name, "tank_medium_casemate_turret_early_p115")
        before = run.before[USA_FILE]
        [(_, blk)] = [(n, b) for n, b in designs(before) if n == "M3 Lee"]
        old = before[blk.start:blk.end]
        turret = "\t\t\t\tturret_type_slot = %s\r\n" % M3_PART
        drop = ("\t\t\t\tspecial_type_slot_1 = secondary_turret_small_cannon\r\n",
                "\t\t\t\tspecial_type_slot_2 = secondary_turret_hmg\r\n")
        for line in (turret,) + drop:
            self.assertEqual(old.count(line), 1, line)
        want = old.replace(turret, "\t\t\t\tturret_type_slot = %s\r\n" % name)
        for line in drop:
            want = want.replace(line, "")
        patched = tc_techs.patch_designs(USA_FILE, before, run.plan)
        self.assertEqual(patched, before[:blk.start] + want + before[blk.end:])
        self.assertEqual(patched.count("\n"), before.count("\n") - 2)
        new = design_text(patched, "M3 Lee")
        self.assertIn("\t\t\t\tradio_slot = tank_radio_1\r\n\t\t\t\t}\r\n", new)
        upgrades = "\t\t\t\tupgrades = {\r\n\t\t\t\t\ttank_nsb_engine_upgrade = 7\r\n\t\t\t\t\ttank_nsb_armor_upgrade = 5\r\n\t\t\t\t}\r\n"
        self.assertIn(upgrades, design_text(before, "M3 Lee"))
        self.assertIn(upgrades, new)
        self.assertNotIn("secondary_turret", new)
        with self.assertRaises(PreconditionError) as cm:
            tc_techs.transform_unlocks(patched, run.plan)
        self.assertIn("%s is already in the file" % name, str(cm.exception))
        with self.assertRaises(PreconditionError):
            tc_techs.patch_designs(USA_FILE, patched, run.plan)

    def test_other_design_sites_untouched(self):
        for rel in tc_paths.TECH_FILES + (AI_USA_FILE, "common/technologies/USA_armor.txt"):
            if rel != USA_FILE:
                self.assertEqual(tc_techs.patch_designs(rel, M3_FIXTURE, FIXTURE_PLAN), M3_FIXTURE, rel)
        out = tc_techs.patch_designs(USA_FILE, M3_FIXTURE, FIXTURE_PLAN)
        for name in ("M3 Grant", "M3 Late"):
            self.assertEqual(design_text(out, name), design_text(M3_FIXTURE, name), name)

        run = Run.get()
        ai = tc_text.read_text(run.root / AI_USA_FILE)
        self.assertIn("secondary_turret_small_cannon", ai)
        self.assertEqual(tc_techs.patch_designs(AI_USA_FILE, ai, run.plan), ai)
        for rel in tc_paths.TECH_FILES:
            if rel != USA_FILE:
                self.assertEqual(tc_techs.patch_designs(rel, run.before[rel], run.plan), run.before[rel], rel)
        invalid = []
        for rel in tc_paths.TECH_FILES:
            before, after = designs(run.before[rel]), designs(run.after[rel])
            self.assertEqual([n for n, _ in after], [n for n, _ in before], rel)
            for (name, b), (_, a) in zip(before, after):
                old = run.before[rel][b.start:b.end]
                new = run.after[rel][a.start:a.end]
                if (rel, name) == (USA_FILE, "M3 Lee"):
                    self.assertNotEqual(new, old)
                    continue
                self.assertEqual(new, old, (rel, name))
                turret = re.search(r"turret_type_slot[ \t]*=[ \t]*(\S+)", old)
                if turret and turret.group(1) in run.housing:
                    invalid.append((rel, name))
                    self.assertIn(turret.group(1), new)
        self.assertEqual(sorted(invalid), sorted(INVALID_DESIGNS))

    def test_snapshot_unlock_counts(self):
        run = Run.get()
        tokens = housing = clones = standing = 0
        no_final_eol = 0
        for rel, before in run.before.items():
            after = run.unlocked[rel]
            self.assertEqual(before.count("\n"), before.count("\r\n"), rel)
            self.assertEqual(after, oracle_unlocks(before, run.clones), rel)
            b_words = [w for words, _ in unlock_rows(before).values() for w in words]
            a_words = [w for words, _ in unlock_rows(after).values() for w in words]
            tokens += len(b_words)
            housing += sum(w in run.housing for w in b_words)
            self.assertFalse(any(w in run.clone_names for w in b_words), rel)
            added = sum(w in run.clone_names for w in a_words)
            self.assertEqual(added, sum(len(run.clones.get(w, ())) for w in b_words), rel)
            self.assertEqual(len(a_words), len(b_words) + added, rel)
            clones += added
            standing += sum(w in run.housing or w in run.clone_names for w in a_words)
            for text in (after, run.after[rel]):
                self.assertEqual(text.count("\n"), text.count("\r\n"), rel)
                self.assertEqual(text.count("\r"), text.count("\r\n"), rel)
                self.assertEqual(text.startswith(BOM), before.startswith(BOM), rel)
                self.assertEqual(text.endswith("\n"), before.endswith("\n"), rel)
                self.assertEqual(text[-40:], before[-40:], rel)
            no_final_eol += not before.endswith("\n")
        self.assertEqual(no_final_eol, 14)
        self.assertEqual((tokens, housing), (425, 101))
        self.assertEqual((clones, standing), (547, 648))

    def test_light_1934_sites_renamed(self):
        self.assertEqual(tc_techs.patch_light_sites(LIGHT_FILE, LIGHT_FIXTURE, FIXTURE_PLAN), LIGHT_FIXTURE_AFTER)
        self.assertEqual(tc_techs.patch_light_sites(LIGHT_FILE, BOM + LIGHT_FIXTURE + "\r\n", FIXTURE_PLAN),
                         BOM + LIGHT_FIXTURE_AFTER + "\r\n")
        for chassis in (LIGHT_CHASSIS, "light_tank_destroyer_chassis_1934"):
            self.assertEqual(tc_techs.patch_light_sites(LIGHT_FILE, light_file(light_design(chassis)), FIXTURE_PLAN),
                             light_file(light_design(chassis, LIGHT_CLONE)), chassis)

        run = Run.get()
        self.assertEqual(run.plan.variant(LIGHT_PART, LIGHT_CHASSIS).name, LIGHT_CLONE)
        states = set()
        for rel, line_no in LIGHT_SITES.items():
            before = tc_text.read_text(run.root / rel)
            after = tc_techs.patch_light_sites(rel, before, run.plan)
            lines = before.split("\n")
            old = lines[line_no - 1]
            self.assertEqual(old.strip(), "turret_type_slot = " + LIGHT_PART, rel)
            want = lines[:line_no - 1] + [old.replace(LIGHT_PART, LIGHT_CLONE)] + lines[line_no:]
            self.assertEqual(after, "\n".join(want), rel)
            self.assertEqual(len(after) - len(before), len(LIGHT_CLONE) - len(LIGHT_PART), rel)
            self.assertEqual(sum(a != b for a, b in zip(after.split("\n"), lines)), 1, rel)
            [site] = [before[b.start:b.end] for _, b in designs(before)
                      if "turret_type_slot = %s\r\n" % LIGHT_PART in before[b.start:b.end]]
            self.assertIn("\ttype = light_tank_rocket_chassis_1934\r\n", site, rel)
            self.assertEqual(before.count("\n"), before.count("\r\n"), rel)
            self.assertEqual(after.count("\n"), after.count("\r\n"), rel)
            self.assertEqual(after.count("\r"), after.count("\r\n"), rel)
            self.assertEqual(after.startswith(BOM), before.startswith(BOM), rel)
            self.assertEqual(after.endswith("\n"), before.endswith("\n"), rel)
            states.add((before.startswith(BOM), before.endswith("\n")))
        self.assertEqual(states, {(True, True), (True, False), (False, False)})

    def test_light_site_missing_twice_or_wrong_type_raises(self):
        rocket = light_design("light_tank_rocket_chassis_1934")
        loose = "\t\t\tturret_type_slot = %s\n" % LIGHT_PART
        cases = {
            "missing": light_file(*LIGHT_DECOYS),
            "twice": light_file(rocket, light_design(LIGHT_CHASSIS)),
            "twice in one design": light_file(rocket.replace("\t\t\t\t\tmain_armament_slot = tank_heavy_machine_gun",
                                                      "\t\t\t\t\tturret_type_slot = %s" % LIGHT_PART)),
            "wrong type 1936": light_file(light_design("light_tank_chassis_1936")),
            "wrong type medium": light_file(light_design("medium_tank_chassis_1934")),
            "wrong type suffix": light_file(light_design("light_tank_chassis_1934_b")),
            "no type": light_file(light_design(None)),
            "two types": light_file(light_design(LIGHT_CHASSIS, extra="\t\t\t\ttype = light_tank_chassis_1934\n")),
            "outside a design": light_file(loose),
            "outside and inside": light_file(rocket, loose),
            "clone in a comment": LIGHT_FIXTURE.replace("id = SPA_tanks", "id = SPA_tanks # " + LIGHT_CLONE),
            "second run": LIGHT_FIXTURE_AFTER,
        }
        for label, text in cases.items():
            with self.assertRaises(PreconditionError, msg=label) as cm:
                tc_techs.patch_light_sites(LIGHT_FILE, text, FIXTURE_PLAN)
            self.assertTrue(LIGHT_PART in str(cm.exception) or LIGHT_CLONE in str(cm.exception),
                            (label, str(cm.exception)))
        for label in ("second run", "clone in a comment"):
            with self.assertRaises(PreconditionError) as cm:
                tc_techs.patch_light_sites(LIGHT_FILE, cases[label], FIXTURE_PLAN)
            self.assertIn(LIGHT_CLONE, str(cm.exception), label)
        for label in ("wrong type 1936", "wrong type suffix"):
            with self.assertRaises(PreconditionError) as cm:
                tc_techs.patch_light_sites(LIGHT_FILE, cases[label], FIXTURE_PLAN)
            self.assertIn("light_tank_chassis_193", str(cm.exception), label)
        no_variant = tc_model.ClonePlan(variants=(), chassis_swaps={}, unreachable=())
        with self.assertRaises(PreconditionError) as cm:
            tc_techs.patch_light_sites(LIGHT_FILE, LIGHT_FIXTURE, no_variant)
        self.assertIn(LIGHT_CHASSIS, str(cm.exception))

        run = Run.get()
        for rel in LIGHT_SITES:
            once = tc_techs.patch_light_sites(rel, tc_text.read_text(run.root / rel), run.plan)
            with self.assertRaises(PreconditionError, msg=rel) as cm:
                tc_techs.patch_light_sites(rel, once, run.plan)
            self.assertIn(LIGHT_CLONE, str(cm.exception), rel)

    def test_light_sites_need_light_paths(self):
        self.assertEqual(tc_paths.LIGHT_SITE_FILES, tuple(LIGHT_SITES))
        for rel in LIGHT_SITES:
            self.assertIn(rel, tc_paths.ALLOWED_PATHS)
        others = tc_paths.TECH_FILES + (AI_USA_FILE, tc_paths.CHASSIS_FILE, "history/countries/ROM - Romania.txt",
                                        "history/countries/ITA - Italy.txt.bak", "common/national_focus/italy.txt",
                                        "history/countries/ITA.txt", "spain.txt")
        for rel in others:
            self.assertEqual(tc_techs.patch_light_sites(rel, LIGHT_FIXTURE, FIXTURE_PLAN), LIGHT_FIXTURE, rel)
        self.assertEqual(tc_techs.patch_light_sites("history\\countries\\ITA - Italy.txt", LIGHT_FIXTURE, FIXTURE_PLAN),
                         LIGHT_FIXTURE_AFTER)

        run = Run.get()
        rom = "common/technologies/NSB_ROM_armor.txt"
        self.assertIn("\t\t\t\tturret_type_slot = %s\r\n" % LIGHT_PART, run.before[rom])
        for rel, text in run.before.items():
            self.assertEqual(tc_techs.patch_light_sites(rel, text, run.plan), text, rel)
        for rel in LIGHT_SITES:
            text = tc_text.read_text(run.root / rel)
            self.assertEqual(tc_techs.patch_designs(rel, text, run.plan), text, rel)


if __name__ == "__main__":
    unittest.main()
