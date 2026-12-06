"""Route build Task 4 tests: route_apply.py (route design 2026-12-03 chapter 4, build plan 2026-12-04 T4.7).
Inputs come from the pristine snapshot (byte-equal to the clean live files on 2026-12-04); apply and undo run on temp trees."""
import contextlib
import difflib
import hashlib
import io
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import route_apply as R  # noqa: E402
import tc_dataset  # noqa: E402
import tc_text  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

CORE_COUNT, ARMOUR_COUNT, HOUSING_COUNT, RADIO_COUNT = 62, 3, 17, 3
CORE_ENTRIES = 32
MISSING_DESC = (
    "tank_light_oscilating_turret", "tank_medium_oscilating_turret", "tank_heavy_oscilating_turret",
    "tank_medium_close_support_gun", "tank_medium_close_support_gun_for_lights", "tank_heavy_close_support_gun",
    "light_smoothbore_cannon", "medium_smoothbore_cannon", "heavy_smoothbore_cannon",
)
CORE_SUFFIX = "\\n\\nIn a refit, replacing this part costs its full price as a removal fee.\""
TURRET_SUFFIX = "\\n\\nIn a refit, replacing this turret with another turret costs its full price as a removal fee.\""
TURRET_COUNT = 16
ARMOUR_SUFFIX = "\\n\\n\u00a7RDo not refit this part.\u00a7!\\nIn a refit, changing the armour type costs 100 IC.\""
DEFINES = "NDefines.NProduction = {\r\n\tBASE_LAND_EQUIPMENT_CONVERSION_IC_COST_FACTOR = 0.0,\r\n\tCONVERSION_SPEED_BONUS = -0.5,\r\n}\r\n"


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Run:
    """One build of the snapshot per test run."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            root = helpers.pristine_root()
            edited, created = R.build(root)
            old = {rel: v[0].decode("utf-8", "surrogateescape") for rel, v in edited.items()}
            new = {rel: v[1].decode("utf-8", "surrogateescape") for rel, v in edited.items()}
            cls.value = (root, edited, created, old, new)
        return cls.value


def modules(text):
    return {b.name: b for b in R.module_blocks(text)}


def body(text, blk):
    return text[blk.open + 1:blk.end - 1]


def dismantles(text, blk):
    return re.findall(r"(?m)^[ \t]*dismantle_cost_ic[ \t]*=[ \t]*([^\s#]+)", body(text, blk))


def entries(text, blk):
    out = []
    for c in R.children(text, blk):
        if c.name == "can_convert_from":
            b = body(text, c)
            cat = re.search(r"module_category[ \t]*=[ \t]*(\S+)", b)
            cost = re.search(r"convert_cost_ic[ \t]*=[ \t]*(\S+)", b)
            out.append((cat.group(1) if cat else None, cost.group(1) if cost else None))
    return out


def parts(texts, kind):
    """(file, name, block) for each module of that kind in the three module files of texts."""
    out = []
    for rel in R.MODULE_FILES:
        for name, blk in modules(texts[rel]).items():
            if R.kind_of(R.category_of(texts[rel], blk)) == kind:
                out.append((rel, name, blk))
    return out


def loc_value(text, key):
    m = re.search(r'(?m)^[ \t]*%s:\d*[ \t]*(".*")[ \t]*\r?$' % re.escape(key), text)
    return m.group(1) if m else None


def copy_targets(src, dst):
    for rel in R.EDITED:
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(src / rel), str(dst / rel))


class TestRules(unittest.TestCase):
    def test_core_parts_pay_their_price_to_remove(self):
        root, edited, created, old, new = Run.get()
        found = [p for p in parts(new, "core") if p[1] not in R.ZERO_PRICE_PARTS]
        self.assertEqual(len(found), CORE_COUNT)
        new_loc = created[R.NEW_LOC].decode("utf-8-sig")
        turrets = 0
        for rel, name, blk in found:
            self.assertEqual(dismantles(new[rel], blk), [R.price_of(new[rel], blk)], name)
            is_turret = R.category_of(new[rel], blk) in R.TURRET_CATS
            turrets += is_turret
            line = R.TURRET_TEXT if is_turret else R.CORE_TEXT
            suffix = TURRET_SUFFIX if is_turret else CORE_SUFFIX
            value = loc_value(new[R.LOC], name + "_desc")
            if name in MISSING_DESC:
                self.assertIsNone(value, name)
                self.assertEqual(loc_value(new_loc, name + "_desc"), '"%s"' % line, name)
            else:
                self.assertTrue(value.endswith(suffix), name)
                self.assertEqual(value[:-len(suffix)] + '"', loc_value(old[R.LOC], name + "_desc"), name)
        self.assertEqual(turrets, TURRET_COUNT)
        self.assertEqual(edited[R.LOC][2], {"core lines": CORE_COUNT - len(MISSING_DESC), "armour lines": 3,
                                            "new keys": len(MISSING_DESC)})

    def test_zero_price_part_is_left_alone(self):
        root, edited, created, old, new = Run.get()
        for name in R.ZERO_PRICE_PARTS:
            o, n = modules(old[R.MAIN])[name], modules(new[R.MAIN])[name]
            self.assertEqual(old[R.MAIN][o.start:o.end], new[R.MAIN][n.start:n.end])
            self.assertEqual(loc_value(old[R.LOC], name + "_desc"), loc_value(new[R.LOC], name + "_desc"))

    def test_core_conversion_entries_are_removed(self):
        root, edited, created, old, new = Run.get()
        self.assertEqual(sum(len(entries(old[rel], blk)) for rel, _, blk in parts(old, "core")), CORE_ENTRIES)
        self.assertEqual(sum(len(entries(new[rel], blk)) for rel, _, blk in parts(new, "core")), 0)
        for rel in R.MODULE_FILES:
            before, after = modules(old[rel]), modules(new[rel])
            for name, blk in before.items():
                if R.kind_of(R.category_of(old[rel], blk)) is None and name not in R.SECONDARY_TURRETS + (R.COMPACT,):
                    a = after[name]
                    self.assertEqual(old[rel][blk.start:blk.end], new[rel][a.start:a.end], name)

    def test_armour_types_cost_100_with_a_red_line(self):
        root, edited, created, old, new = Run.get()
        found = parts(new, "armour")
        self.assertEqual(sorted(n for _, n, _ in found), ["tank_cast_armor", "tank_riveted_armor", "tank_welded_armor"])
        for rel, name, blk in found:
            self.assertEqual(dismantles(new[rel], blk), ["100"], name)
            self.assertEqual(entries(new[rel], blk), [], name)
            value = loc_value(new[R.LOC], name + "_desc")
            self.assertTrue(value.endswith(ARMOUR_SUFFIX), name)
            self.assertEqual(value[:-len(ARMOUR_SUFFIX)] + '"', loc_value(old[R.LOC], name + "_desc"), name)

    def test_radio_removal_stays_zero(self):
        root, edited, created, old, new = Run.get()
        found = parts(new, "radio")
        self.assertEqual(len(found), RADIO_COUNT)
        before = modules(old[R.MAIN])
        for rel, name, blk in found:
            self.assertEqual(dismantles(new[rel], blk), [], name)
            o = before[name]
            self.assertEqual(old[rel][o.start:o.end], new[rel][blk.start:blk.end], name)
            self.assertEqual(loc_value(old[R.LOC], name + "_desc"), loc_value(new[R.LOC], name + "_desc"), name)

    def test_housings_pay_their_price_and_are_free_from_turrets(self):
        root, edited, created, old, new = Run.get()
        found = parts(new, "housing")
        self.assertEqual(len(found), HOUSING_COUNT)
        want = [(c, "0") for c in sorted(R.TURRET_CATS)]
        for rel, name, blk in found:
            self.assertEqual(dismantles(new[rel], blk), [R.price_of(new[rel], blk)], name)
            self.assertEqual(entries(new[rel], blk), want, name)
            o = modules(old[rel])[name]
            self.assertEqual(entries(old[rel], o), [], name)

    def test_guards(self):
        root, edited, created, old, new = Run.get()
        after = modules(new[R.MAIN])
        for name in R.SECONDARY_TURRETS:
            forbids = re.findall(r"(?m)^[ \t]*forbid_equipment_type[ \t]*=[^\n]*", body(new[R.MAIN], after[name]))
            self.assertEqual([f.strip() for f in forbids], [R.BAN], name)
            self.assertEqual(set(re.search(r"\{(.*)\}", R.BAN).group(1).split()),
                             {"anti_tank", "artillery", "rocket", "anti_air", "flame"})
        self.assertEqual(dismantles(new[R.MAIN], after[R.COMPACT]), ["1.5"])
        self.assertEqual(dismantles(new[R.MAIN], after["tank_riveted_armor"]), ["100"])

    def test_m3_lee_is_a_plain_tank(self):
        root, edited, created, old, new = Run.get()
        a, b = old[R.USA].splitlines(True), new[R.USA].splitlines(True)
        self.assertEqual(len(a), len(b))
        changed = [(x.strip(), y.strip()) for x, y in zip(a, b) if x != y]
        self.assertEqual(changed, [
            ("type = medium_tank_destroyer_chassis_1940", "type = medium_tank_chassis_1940"),
            ("main_armament_slot = tank_medium_cannon_2", "main_armament_slot = tank_small_cannon"),
            ("turret_type_slot = tank_medium_casemate_turret_early", "turret_type_slot = tank_medium_three_man_tank_turret"),
            ("special_type_slot_1 = secondary_turret_small_cannon", "special_type_slot_1 = secondary_cannon_support_cannon"),
            ("special_type_slot_2 = secondary_turret_hmg", "special_type_slot_2 = additional_machine_guns"),
        ])
        for x, y in zip(a, b):
            if x != y:
                self.assertEqual(x[:len(x) - len(x.lstrip())], y[:len(y) - len(y.lstrip())])
                self.assertTrue(y.endswith("\r\n"))
        self.assertIn("main_armament_slot = tank_small_cannon", [y for _, y in changed])

    def test_bulgarian_typo_is_fixed(self):
        root, edited, created, old, new = Run.get()
        a, b = old[R.BUL].splitlines(True), new[R.BUL].splitlines(True)
        changed = [(x, y) for x, y in zip(a, b) if x != y]
        self.assertEqual(len(a), len(b))
        self.assertEqual(len(changed), 3)
        for x, y in changed:
            self.assertEqual(x.replace("armor_bulping_slot", "armor_sloping_slot"), y)
        self.assertNotIn("bulping", new[R.BUL])

    def test_category_lists_match_the_chassis_slots(self):
        ds = helpers.pristine_ds()
        core = ("turret_type_slot", "main_armament_slot", "suspension_type_slot", "armor_type_slot",
                "armor_sloping_slot", "engine_type_slot", "radio_slot")
        used = {m["category"] for m in ds["modules"].values()}
        slots = set()
        for c in ds["chassis"].values():
            for s in core:
                slots |= set(c["slots"].get(s, {}).get("allowed", []))
        for m in ds["modules"].values():
            slots |= set(m["allowed_module_categories"].get("main_armament_slot", []))
        tool = set(R.ARMOUR_CATS) | set(R.HOUSING_CATS) | set(R.RADIO_CATS)
        for cats in R.CORE_CATS.values():
            tool |= set(cats)
        self.assertEqual(tool, slots & used)
        turrets = {c for c in used if "turret" in c and "secondary" not in c}
        self.assertEqual(set(R.HOUSING_CATS), {c for c in turrets if "casemate" in c or "opentop" in c})
        self.assertEqual(set(R.TURRET_CATS), {c for c in turrets if "casemate" not in c and "opentop" not in c})


class TestTextSafety(unittest.TestCase):
    def test_bom_and_crlf_kept(self):
        root, edited, created, old, new = Run.get()
        for rel, (o, n, _) in edited.items():
            self.assertEqual(o.startswith(b"\xef\xbb\xbf"), n.startswith(b"\xef\xbb\xbf"), rel)
            self.assertEqual(o.count(b"\n") - o.count(b"\r\n"), 0, rel)
            self.assertEqual(n.count(b"\n") - n.count(b"\r\n"), 0, rel)
            self.assertEqual(n.count(b"\r"), n.count(b"\r\n") + o.count(b"\r") - o.count(b"\r\n"), rel)
        data = created[R.NEW_LOC]
        self.assertTrue(data.startswith(b"\xef\xbb\xbfl_english:\r\n"))
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))
        self.assertEqual(data.count(b"\r\n"), 1 + len(MISSING_DESC))

    def test_braces_balanced(self):
        root, edited, created, old, new = Run.get()
        for rel in R.MODULE_FILES + (R.USA, R.BUL):
            depth = 0
            for kind, _, _ in tc_text._tokens(new[rel], 0, len(new[rel])):
                depth += {"open": 1, "close": -1}.get(kind, 0)
                self.assertGreaterEqual(depth, 0, rel)
            self.assertEqual(depth, 0, rel)

    def test_one_dismantle_line_per_block(self):
        root, edited, created, old, new = Run.get()
        totals = []
        for texts in (old, new):
            total = 0
            for rel in R.MODULE_FILES:
                for name, blk in modules(texts[rel]).items():
                    n = len(re.findall(r"(?m)^[^#\n]*dismantle_cost_ic", body(texts[rel], blk)))
                    self.assertLessEqual(n, 1, name)
                    total += n
            totals.append(total)
        self.assertEqual(totals[1] - totals[0], CORE_COUNT + ARMOUR_COUNT + HOUSING_COUNT + 1)

    def test_only_rule_lines_change_in_module_files(self):
        root, edited, created, old, new = Run.get()
        allowed = re.compile(r"^[ \t]*(dismantle_cost_ic = [\d.]+|can_convert_from = \{|module_category = \w+"
                             r"|convert_cost_ic = [\d.]+|\}|%s)[ \t]*\r\n$" % re.escape(R.BAN))
        for rel in R.MODULE_FILES:
            a, b = old[rel].splitlines(True), new[rel].splitlines(True)
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                for line in a[i1:i2] + b[j1:j2] if tag != "equal" else []:
                    self.assertRegex(line, allowed, rel)

    def test_build_refuses_its_own_output(self):
        root, edited, created, old, new = Run.get()
        for rel in R.MODULE_FILES:
            with self.assertRaises(PreconditionError, msg=rel):
                R.transform_modules(rel, new[rel])
        with self.assertRaises(PreconditionError):
            R.transform_m3lee(new[R.USA])
        with self.assertRaises(PreconditionError):
            R.transform_bul(new[R.BUL])


class TestApplyUndo(unittest.TestCase):
    def setUp(self):
        self.src = helpers.pristine_root()
        self.root = helpers.tmp_root(self)
        self.record = self.root.parent / "record"
        copy_targets(self.src, self.root)
        self.before = {rel: (self.root / rel).read_bytes() for rel in R.EDITED}

    def test_apply_writes_the_build_and_undo_restores_bytes(self):
        edited, created = R.build(self.root)
        R.apply(self.root, self.record)
        for rel, (_, n, _) in edited.items():
            self.assertEqual((self.root / rel).read_bytes(), n, rel)
            self.assertEqual((self.record / R.BEFORE / rel).read_bytes(), self.before[rel], rel)
        self.assertEqual((self.root / R.NEW_LOC).read_bytes(), created[R.NEW_LOC])
        state, rows = R.status(self.root, self.record)
        self.assertEqual(state, "applied")
        self.assertEqual({s for s, _ in rows}, {"applied"})
        restored, deleted = R.undo(self.root, self.record)
        self.assertEqual(sorted(restored), sorted(R.EDITED))
        self.assertEqual(deleted, [R.NEW_LOC])
        for rel in R.EDITED:
            self.assertEqual((self.root / rel).read_bytes(), self.before[rel], rel)
        self.assertFalse((self.root / R.NEW_LOC).exists())
        state, rows = R.status(self.root, self.record)
        self.assertEqual(state, "undone")
        self.assertEqual(sorted(s for s, _ in rows), ["missing"] + ["not applied"] * len(R.EDITED))
        self.assertEqual(list(self.root.rglob("*" + R.TMP_SUFFIX)), [])

    def test_turret_line_never_claims_a_free_swap_pays(self):
        edited, created = R.build(self.root)
        text = edited[R.LOC][1].decode("utf-8") + created[R.NEW_LOC].decode("utf-8-sig")
        self.assertEqual(text.count(R.TURRET_TEXT), TURRET_COUNT)
        self.assertNotIn("replacing this turret costs", text)

    def test_apply_refuses_files_that_are_not_the_clean_bytes(self):
        path = self.root / R.USA
        path.write_bytes(path.read_bytes() + b"\r\n# edit by someone else\r\n")
        with self.assertRaises(R.RouteError) as ctx:
            R.apply(self.root, self.record)
        self.assertIn("NSB_USA_armor.txt", str(ctx.exception))
        self.assertFalse((self.record / R.RECORD).exists())
        self.assertFalse((self.root / R.NEW_LOC).exists())

    def test_apply_pins_the_six_edited_files(self):
        self.assertEqual(sorted(R.CLEAN_SHA), sorted(R.EDITED))
        self.assertEqual(R.not_clean(self.root), [])

    def test_apply_again_after_undo(self):
        first = R.apply(self.root, self.record)
        R.undo(self.root, self.record)
        second = R.apply(self.root, self.record)
        self.assertEqual(second["state"], "applied")
        for rel in R.EDITED:
            self.assertEqual(first["edited"][rel]["after"], second["edited"][rel]["after"], rel)
            self.assertEqual(sha((self.root / rel).read_bytes()), second["edited"][rel]["after"], rel)

    def test_undo_refuses_a_changed_file_and_writes_nothing(self):
        R.apply(self.root, self.record)
        changed = self.root / R.LOC
        changed.write_bytes(changed.read_bytes() + b" x\r\n")
        snap = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        record = (self.record / R.RECORD).read_bytes()
        with self.assertRaises(R.RouteError) as ctx:
            R.undo(self.root, self.record)
        self.assertIn(R.LOC, str(ctx.exception))
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}, snap)
        self.assertEqual((self.record / R.RECORD).read_bytes(), record)

    def test_apply_refuses_while_applied(self):
        R.apply(self.root, self.record)
        snap = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        with self.assertRaises(R.RouteError):
            R.apply(self.root, self.record)
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}, snap)

    def test_build_refuses_an_applied_tree(self):
        R.apply(self.root, self.record)
        (self.root / R.NEW_LOC).unlink()
        with self.assertRaises(PreconditionError):
            R.build(self.root)

    def test_apply_refuses_a_key_defined_in_another_loc_file(self):
        other = self.root / "localisation/english/zz_other_l_english.yml"
        other.write_bytes(b'\xef\xbb\xbfl_english:\r\n tank_heavy_cannon_desc:0 "x"\r\n')
        with self.assertRaises(PreconditionError):
            R.apply(self.root, self.record)
        for rel in R.EDITED:
            self.assertEqual((self.root / rel).read_bytes(), self.before[rel], rel)
        self.assertFalse((self.record / R.RECORD).exists())

    def test_apply_refuses_a_folder_not_named_mfu(self):
        other = self.root.parent / "Other"
        copy_targets(self.src, other)
        with self.assertRaises(ValueError):
            R.apply(other, self.record)

    def test_command_line(self):
        out = self.root.parent / "cli_preview"
        args = ["--root", str(self.root), "--record", str(self.record)]
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            self.assertEqual(R.main(["status"] + args), 0)
            self.assertEqual(R.main(["preview", str(out), "--root", str(self.root)]), 0)
            self.assertTrue((out / R.NEW_LOC).is_file())
            self.assertEqual(R.main(["apply"] + args), 0)
            self.assertEqual(R.main(["apply"] + args), 1)
            self.assertEqual(R.main(["undo"] + args), 0)
        self.assertIn("refused: apply refused", printed.getvalue())
        for rel in R.EDITED:
            self.assertEqual((self.root / rel).read_bytes(), self.before[rel], rel)

    def test_preview_writes_only_under_its_folder(self):
        out = self.root.parent / "preview"
        edited, created = R.preview(self.root, out)
        for rel, (_, n, _) in edited.items():
            self.assertEqual((out / rel).read_bytes(), n, rel)
            self.assertEqual((self.root / rel).read_bytes(), self.before[rel], rel)
        self.assertEqual((out / R.NEW_LOC).read_bytes(), created[R.NEW_LOC])
        self.assertFalse((self.root / R.NEW_LOC).exists())
        with self.assertRaises(R.RouteError):
            R.preview(self.root, self.root / "inside")
        self.assertFalse((self.root / "inside").exists())


PRICES = """
M = E.base_mods()
TIGER = {"main_armament_slot": "tank_heavy_cannon", "turret_type_slot": "tank_heavy_three_man_tank_turret",
         "suspension_type_slot": "tank_interleaved_suspension", "armor_type_slot": "tank_welded_armor",
         "armor_sloping_slot": "unsloped_armor", "engine_type_slot": "tank_gasoline_engine", "radio_slot": "tank_radio_1",
         "special_type_slot_1": "basket", "special_type_slot_2": "cupola", "special_type_slot_3": "smoke_launchers",
         "special_type_slot_4": "improved_sights"}
PZ3 = {"main_armament_slot": "tank_small_cannon_2", "turret_type_slot": "tank_medium_three_man_tank_turret",
       "suspension_type_slot": "tank_torsion_bar_suspension", "armor_type_slot": "tank_welded_armor",
       "armor_sloping_slot": "unsloped_armor", "engine_type_slot": "tank_gasoline_engine", "radio_slot": "tank_radio_1"}
UPS = {"tank_nsb_engine_upgrade": 5, "tank_nsb_armor_upgrade": 5}
CASES = {
    "tiger_casemate": ("heavy_tank_chassis_1942", TIGER, "anti_tank", {"turret_type_slot": "tank_heavy_casemate_turret_late"}),
    "tiger_gun_swap": ("heavy_tank_chassis_1942", TIGER, "plain", {"main_armament_slot": "tank_heavy_cannon_2"}),
    "tiger_opentop_aa": ("heavy_tank_chassis_1942", TIGER, "anti_air", {"turret_type_slot": "tank_heavy_opentop_turret_late", "main_armament_slot": "tank_anti_air_cannon_2"}),
    "tiger_turret_aa": ("heavy_tank_chassis_1942", TIGER, "anti_air", {"main_armament_slot": "tank_anti_air_cannon_2"}),
    "tiger_cast": ("heavy_tank_chassis_1942", TIGER, "plain", {"armor_type_slot": "tank_cast_armor"}),
    "tiger_radio": ("heavy_tank_chassis_1942", TIGER, "plain", {"radio_slot": "tank_radio_2"}),
    "pz3_assault_casemate": ("medium_tank_chassis_1940", PZ3, "rocket", {"turret_type_slot": "tank_medium_casemate_turret_early"}),
    "pz3_opentop_aa": ("medium_tank_chassis_1940", PZ3, "anti_air", {"turret_type_slot": "tank_medium_opentop_turret_early", "main_armament_slot": "tank_anti_air_cannon_2"}),
}
result = {"fee": E.FEE}
for key, (base, mods, role, change) in CASES.items():
    a = E.design(base, mods, UPS)
    t = E.design(base if role == "plain" else E.ROLES[base][role], dict(mods, **change), UPS)
    result[key] = [E.conv(M, a, t), E.problems(M, a) + E.problems(M, t)]
lee = [d for d in E.DS["designs"] if d["name"] == "M3 Lee"]
result["lee"] = [(d["type"], d["problems"]) for d in lee]
result["designs"] = []
for d in E.DS["designs"]:
    names = [m for m in d["modules"].values() if m and m != "empty"]
    ok = d["type"] in E.CH and all(isinstance(m, str) and m in M for m in names)
    x = E.design(d["type"], d["modules"], d["upgrades"]) if ok else None
    result["designs"].append([d["source"], d["file"], d["name"], d.get("context", ""), d.get("stats", {}).get("build_cost_ic"),
                              d.get("resources"), E.new_ic(M, x) if ok else None, E.resources(M, x) if ok else None])
"""
WANT = {"tiger_casemate": 13.67, "tiger_gun_swap": 28.33, "tiger_opentop_aa": 22.72, "tiger_turret_aa": 22.72,
        "tiger_cast": 117.11, "tiger_radio": 14.69, "pz3_assault_casemate": 5.75, "pz3_opentop_aa": 10.75}


class TestPrices(unittest.TestCase):
    """The route's prices come from the edited files alone (no rule overlay in the calculator)."""
    folder = None

    @classmethod
    def setUpClass(cls):
        snap = helpers.pristine_root()
        cls.folder = Path(tempfile.mkdtemp(prefix="tc_route_"))
        root = cls.folder / "MFU-Updated"
        shutil.copytree(str(snap), str(root))
        R.preview(snap, root)
        defines = cls.folder / "00_defines.lua"
        defines.write_bytes(DEFINES.encode("utf-8"))
        ds = tc_dataset.build(root, cls.folder / "route.json")
        cls.got = helpers.eng_probe(PRICES, ds, env={"TC_DEFINES": str(defines)})
        cls.base = helpers.eng_probe(PRICES, helpers.pristine_ds_path(), env={"TC_DEFINES": str(defines)})

    @classmethod
    def tearDownClass(cls):
        if cls.folder:
            shutil.rmtree(str(cls.folder), True)

    def test_refit_prices_match_design_chapter_3(self):
        self.assertAlmostEqual(self.got["fee"], 0.5)
        for key, want in WANT.items():
            price, problems = self.got[key]
            self.assertAlmostEqual(price, want, delta=0.01, msg=key)
            self.assertEqual(problems, [], key)

    def test_m3_lee_is_a_legal_plain_design(self):
        self.assertEqual(self.got["lee"], [["medium_tank_chassis_1940", []]])

    def test_new_build_prices_unchanged_except_m3_lee(self):
        a, b = self.base["designs"], self.got["designs"]
        self.assertEqual([r[:4] for r in a], [r[:4] for r in b])
        changed = []
        for x, y in zip(a, b):
            same = all((p is None and q is None) or (p is not None and q is not None and abs(p - q) < 1e-9)
                       for p, q in ((x[4], y[4]), (x[6], y[6]))) and x[5] == y[5] and x[7] == y[7]
            if not same:
                changed.append(x[2])
        self.assertEqual(changed, ["M3 Lee"])


if __name__ == "__main__":
    unittest.main()
