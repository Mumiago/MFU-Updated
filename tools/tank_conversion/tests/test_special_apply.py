"""Task 2 of the special-part fee layer (plan 2026-12-05 v3): the layer tool special_apply.py.
Inputs come from the pristine snapshot (the layer's input files, with the four amphibious drives added as test_calc_special
does); apply and undo run on temp trees. Nothing here writes to the live mod tree."""
import contextlib
import difflib
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import special_apply as S  # noqa: E402
import tc_dataset  # noqa: E402
import tc_designs as TD  # noqa: E402
import tc_text  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

NONE = "tank_special_none"
VANILLA = "common/units/equipment/vanilla_chassis.txt"
DRIVE_PRICES = (("amphibious_drive_light", 3), ("amphibious_drive_medium", 6), ("amphibious_drive_heavy", 8.5),
                ("amphibious_drive_super_heavy", 8.5))
LISTED = ("secondary_turret_hmg_small secondary_turret_small_cannon_small secondary_cannon_support_cannon_small secondary_turret_hmg "
          "secondary_turret_small_cannon secondary_cannon_support_cannon secondary_turret_hmg_big secondary_turret_small_cannon_big "
          "secondary_cannon_support_cannon_big basket coaxial_autocannon mechanical_charging frontal_engine compact_design "
          "easy_maintenance austerity_powertrain additional_machine_guns").split()
AUDIT = ("external_fuel_tank improved_hatches rubber_padded_track_assembly smoke_launchers squeezebore_adaptor wet_ammo_storage "
         "auto_loader auto_loader2").split()
SHARED = ["tank_special_module", "tank_cupola_module", "tank_flamethrower", "tank_rocket_module", "tank_secondary_turret_small",
          "tank_secondary_turret", "tank_secondary_turret_big", "tank_semiautoloader_module", "tank_autoloader_module"]
AI_FILES = ["common/ai_equipment/%s_tank.txt" % t for t in ("ENG", "GER", "SOV", "USA")]
ENG = AI_FILES[0]
# The plan's figures were measured on the live tree. The pristine snapshot holds 43 designs on inherit hulls and role copies,
# not 42: the M3 Lee of NSB_USA_armor.txt is a role copy there, and the route build (route_apply.py) made it a plain tank.
PLAN_FIGURES = {"designs": 182, "slots": 357, "files": 41, "templates": 21, "none lines": 44, "inherit and role": 43}
LIVE_INHERIT_AND_ROLE = 42


def sha(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in Path(root).rglob("*") if p.is_file()}


def drive_blocks(eol="\r\n"):
    rows = []
    for name, price in DRIVE_PRICES:
        rows += ["\t%s = {" % name, '\t\tabbreviation = "amph"', "\t\tcategory = tank_amph_drive_%s" % name.split("_", 2)[2],
                 "\t\tsfx = sfx_ui_sd_module_turret", "\t\tallow_equipment_type = amphibious", "",
                 "\t\tadd_stats = {", "\t\t\tbuild_cost_ic = %s" % price, "\t\t}", "", "\t\txp_cost = 0",
                 "\t\tdismantle_cost_ic = %s" % price, "\t}", ""]
    return "".join(r + eol for r in rows)


def with_drives(text):
    """The module file text with the four drive parts of amph_flat added before the wrapper's closing brace."""
    top = tc_text.all_blocks(text)[0]
    pos = tc_text.line_start(text, top.end - 1)
    return text[:pos] + drive_blocks(tc_text.detect_eol(text)) + text[pos:]


def design_rels(root):
    out = []
    for r in S.DESIGN_ROOTS:
        for p in sorted((Path(root) / r).rglob("*.txt")):
            if b"create_equipment_variant" in p.read_bytes():
                out.append(p.relative_to(root).as_posix())
    return out


class Fixture:
    """The layer's input files from the pristine snapshot, built once: modules (with drives), chassis, vanilla chassis, the
    design files of the four scan roots and the four AI files."""
    dir = None
    slots = None

    @classmethod
    def get(cls):
        if cls.dir is None:
            snap = helpers.pristine_root()
            slots = S.slots_from_ds(helpers.pristine_ds())
            parent = Path(tempfile.mkdtemp(prefix="tc_special_fixture_"))
            root = parent / "MFU-Updated"
            for rel in (S.MODULES, S.CHASSIS, VANILLA) + tuple(AI_FILES) + tuple(design_rels(snap)):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                data = (snap / rel).read_bytes()
                if rel == S.MODULES:
                    data = tc_text.read_text(snap / rel)
                    data = with_drives(data).encode("utf-8", "surrogateescape")
                (root / rel).write_bytes(data)
            cls.slots = slots
            cls.dir = root
        return cls.dir

    @classmethod
    def cleanup(cls):
        if cls.dir is not None:
            shutil.rmtree(str(cls.dir.parent), True)
            cls.dir = None


def tearDownModule():
    Fixture.cleanup()
    BuiltOnce.value = None
    AfterLayer.value = None


class BuiltOnce:
    """One build of the fixture tree per test run (read it, never change it)."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            root = Fixture.get()
            edited, created = S.build(root, Fixture.slots)
            cls.value = (root, edited, created)
        return cls.value


class AfterLayer:
    """The full pristine tree with the layer applied once, and the dataset built from it (slow, once)."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            snap = helpers.pristine_root()
            parent = Path(tempfile.mkdtemp(prefix="tc_special_after_"))
            root = parent / "MFU-Updated"
            shutil.copytree(str(snap), str(root))
            (root / S.MODULES).write_bytes(with_drives(tc_text.read_text(root / S.MODULES)).encode("utf-8", "surrogateescape"))
            (root / "snapshot.json").unlink(missing_ok=True)
            record = parent / "record"
            Fixture.get()
            S.apply(root, record, slots=Fixture.slots)
            out = parent / "after.json"
            tc_dataset.build(root, out)
            cls.value = (root, record, tc_dataset.load(out), parent)
        return cls.value


def tearDownAfterLayer():
    if AfterLayer.value is not None:
        shutil.rmtree(str(AfterLayer.value[3]), True)


class Crash(BaseException):
    """A simulated process kill: nothing in apply catches it, so no rollback runs."""


class Base(unittest.TestCase):
    def new_tree(self):
        root = helpers.tmp_root(self)
        shutil.copytree(str(Fixture.get()), str(root), dirs_exist_ok=True)
        return root, root.parent / "record"

    @property
    def slots(self):
        Fixture.get()
        return Fixture.slots


# ---------------------------------------------------------------------------------------------------- foreign edits

def child_named(text, name):
    """(parent block, child block) of the first block called name two levels down."""
    for top in tc_text.all_blocks(text):
        for blk in tc_text.all_blocks(text, top.open + 1, top.end - 1):
            if blk.name == name:
                return top, blk
    raise AssertionError("no block %s" % name)


def add_line_after(text, name, pattern, line):
    top, blk = child_named(text, name)
    m = re.compile(pattern).search(text, blk.open, blk.end)
    assert m, (name, pattern)
    return text[:m.end()] + line + tc_text.detect_eol(text) + text[m.end():]


def change_in_block(text, name, pattern, repl):
    top, blk = child_named(text, name)
    seg, n = re.subn(pattern, repl, text[blk.start:blk.end], count=1)
    assert n == 1, (name, pattern)
    return text[:blk.start] + seg + text[blk.end:]


def move_to_end_of_parent(text, name):
    top, blk = child_named(text, name)
    first, last = tc_text.line_start(text, blk.start), tc_text.line_end(text, blk.end - 1)
    chunk = text[first:last]
    text = text[:first] + text[last:]
    top = None
    for t in tc_text.all_blocks(text):
        if t.start <= first < t.end:
            top = t
            break
    assert top is not None
    pos = tc_text.line_start(text, top.end - 1)
    return text[:pos] + chunk + text[pos:]


def first_design_file(root, slots, minimum=2):
    """A design file with at least `minimum` design blocks that need a fill and whose blocks sit on their own lines."""
    for rel in design_rels(root):
        text = tc_text.read_text(Path(root) / rel)
        if text.startswith("﻿"):
            continue
        blocks = TD._variant_blocks(text)
        need = [i for i, b in enumerate(blocks) if own_lines(text, b) and needs_fill(text, b, slots)]
        if len(need) >= minimum:
            return rel, need
    raise AssertionError("no design file with %d fillable blocks" % minimum)


def design_with_lines(rec, minimum):
    """A design file of an apply record that got at least `minimum` None lines."""
    for rel, info in rec["edited"].items():
        if "designs" in info["stats"] and info["stats"]["slots"] >= minimum:
            return rel
    raise AssertionError("no design file with %d None lines" % minimum)


def own_lines(text, blk):
    first, last = tc_text.line_start(text, blk.start), tc_text.line_end(text, blk.end - 1)
    return not text[first:blk.start].strip(" \t") and not text[blk.end:last].strip(" \t\r\n")


def fill_indent(text, pos):
    """The indent that a design fill inserted at offset pos must take: the indent of the last assignment of the modules block
    that holds pos (the key's indent plus a tab when the block holds none)."""
    for blk in TD._variant_blocks(text):
        for mods in TD._children(text, blk, "modules"):
            if mods.open < pos < mods.end:
                asg = TD._assignments(text, mods)
                return tc_text.indent_of(text, asg[-1][2]) if asg else tc_text.indent_of(text, mods.start) + "\t"
    raise AssertionError("no modules block holds offset %d" % pos)


def needs_fill(text, blk, slots):
    ty = TD._last_value(TD._assignments(text, blk), "type")
    if ty not in slots:
        return False
    mods = TD._children(text, blk, "modules")
    if not mods:
        return False
    named = {k for k, v, s, e in TD._assignments(text, mods[-1])}
    return any("special_type_slot_%d" % n not in named for n in slots[ty])


def design_foreign(index):
    def edit(text):
        eol = tc_text.detect_eol(text)
        bom = "﻿" if text.startswith("﻿") else ""
        text = bom + "# foreign marker line" + eol + text[len(bom):]
        blocks = TD._variant_blocks(text)
        blk = blocks[index]
        first, last = tc_text.line_start(text, blk.start), tc_text.line_end(text, blk.end - 1)
        chunk = text[first:last]
        text = text[:first] + text[last:]
        if not text.endswith("\n"):
            text += eol
        text += chunk
        blocks = TD._variant_blocks(text)
        first_block = blocks[0]
        a = TD._assignments(text, first_block)
        name = [x for x in a if x[0] == "name"][0]
        return text[:name[3]] + "_foreign" + text[name[3]:]
    return edit


def modules_foreign(text):
    text = add_line_after(text, "smoke_launchers", r"(?m)^[ \t]*xp_cost[^\n]*\n", "\t\tforeign_marker = 1")
    text = move_to_end_of_parent(text, "basket")
    text = change_in_block(text, "frontal_engine", r"xp_cost = 0", "xp_cost = 3")
    text = change_in_block(text, "cupola", r"build_cost_ic = [\d.]+", "build_cost_ic = 9.5")
    top = tc_text.all_blocks(text)[0]
    pos = tc_text.line_start(text, top.end - 1)
    eol = tc_text.detect_eol(text)
    foreign = eol.join(["\tforeign_part = {", '\t\tabbreviation = "frgn"', "\t\tcategory = tank_special_module", "\t}"]) + eol
    return text[:pos] + foreign + text[pos:]


def chassis_foreign(text):
    text = add_line_after(text, "heavy_tank_chassis_1936", r"(?m)^[ \t]*year[ \t]*=[^\n]*\n", "\t\t# foreign marker line")
    text = move_to_end_of_parent(text, "medium_tank_chassis_1940")
    text = change_in_block(text, "light_tank_chassis_1934", r"build_cost_ic = [\d.]+", "build_cost_ic = 77")
    return text


def ai_foreign(text):
    text = add_line_after(text, "basic_medium_tank_improved", r"(?m)^[ \t]*target_variant[ \t]*=[ \t]*\{[^\n]*\n", "\t\t\t# foreign marker line")
    text = move_to_end_of_parent(text, "improved_medium_tank_default")
    text = change_in_block(text, "advanced_medium_tank_default", r"factor = 100", "factor = 150")
    return text


def lf_form(data):
    """The bytes as a foreign tool that turns every CRLF into LF leaves them."""
    return data.replace(b"\r\n", b"\n")


def convert_to_lf(root, rels):
    for rel in rels:
        path = Path(root) / rel
        path.write_bytes(lf_form(path.read_bytes()))


# ---------------------------------------------------------------------------------------------------- hand-made texts

def crlf(text):
    return helpers.crlf(text)


def mini_modules(compact_dismantle=None, drive_prices=DRIVE_PRICES, eol="\r\n", with_none=False):
    """A small module file that holds the 25 fee parts, the four drives and two unlisted parts."""
    rows = ["equipment_modules = {", ""]
    for key in LISTED + AUDIT:
        rows += ["\t%s = {" % key, '\t\tabbreviation = "%s"' % key[:4], "\t\tcategory = tank_special_module",
                 "\t\tsfx = sfx_ui_sd_module_turret", "", "\t\tadd_stats = {", "\t\t\tbuild_cost_ic = 2", "\t\t}",
                 "\t\txp_cost = 0"]
        if key == "compact_design" and compact_dismantle:
            rows.append("\t\tdismantle_cost_ic = %s" % compact_dismantle)
        rows += ["\t}", ""]
    for name, price in drive_prices:
        rows += ["\t%s = {" % name, '\t\tabbreviation = "amph"', "\t\tcategory = tank_amph_drive_x", "\t\tsfx = sfx_ui_sd_module_turret",
                 "\t\tadd_stats = {", "\t\t\tbuild_cost_ic = %s" % price, "\t\t}", "\t\txp_cost = 0",
                 "\t\tdismantle_cost_ic = %s" % price, "\t}", ""]
    rows += ["\tcupola = {", '\t\tabbreviation = "cup"', "\t\tcategory = tank_cupola_module", "\t\tadd_stats = {",
             "\t\t\tbuild_cost_ic = 1.5", "\t\t}", "\t\txp_cost = 0", "\t}", "", "\tstabilizer = {", '\t\tabbreviation = "stab"',
             "\t\tcategory = tank_special_module", "\t\txp_cost = 0", "\t\tbuild_cost_resources = {", "\t\t\tsteel = 1", "\t\t}", "\t}", "",
             "}", ""]
    return "".join(r + eol for r in rows)


SHIP_PLANE_FILE = crlf("""# mixed designs
create_equipment_variant = {
	name = "Cruiser"
	type = ship_hull_cruiser_1
	modules = {
		fixed_ship_battery_slot = ship_heavy_battery_1
		special_type_slot_1 = ship_radar_1
	}
}
if = {
	limit = { tag = ENG }
	create_equipment_variant = {
		name = "Spitfire"
		type = fighter_equipment_1
		modules = {
			special_type_slot_1 = plane_gun
		}
	}
	create_equipment_variant = {
		name = "Matilda II"
		type = medium_tank_chassis_1940
		modules = {
			main_armament_slot = tank_small_cannon_2
			special_type_slot_1 = basket
		}
	}
}
""")


# ---------------------------------------------------------------------------------------------------- tests

class TestUndo(Base):
    def test_undo_keeps_other_edits(self):
        """A foreign line, a moved block and a changed value in both shared files, one design file and one AI file."""
        root, record = self.new_tree()
        rel_design, need = first_design_file(root, self.slots)
        before = snapshot(root)
        design_edit = design_foreign(need[1])
        edits = {S.MODULES: modules_foreign, S.CHASSIS: chassis_foreign, rel_design: design_edit, ENG: ai_foreign}
        S.apply(root, record, slots=self.slots)
        expect = dict(before)
        for rel, fn in edits.items():
            applied = tc_text.read_text(root / rel)
            self.assertNotEqual(applied, before[rel].decode("utf-8", "surrogateescape"), rel)
            tc_text.write_text(root / rel, fn(applied))
            expect[rel] = fn(before[rel].decode("utf-8", "surrogateescape")).encode("utf-8", "surrogateescape")
        for rel in edits:
            self.assertNotEqual(expect[rel], before[rel], rel)
        S.undo(root, record)
        after = snapshot(root)
        self.assertEqual(sorted(after), sorted(expect))
        for rel in expect:
            self.assertEqual(after[rel], expect[rel], rel)
        self.assertEqual(list(root.rglob("*" + S.TMP_SUFFIX)), [])

    def test_apply_undo_byte_equal(self):
        root, record = self.new_tree()
        before = snapshot(root)
        S.apply(root, record, slots=self.slots)
        applied = snapshot(root)
        self.assertEqual(sorted(set(applied) - set(before)), sorted([S.NEW_LOC, S.NEW_GFX]))
        changed = sorted(rel for rel in before if applied[rel] != before[rel])
        edited, created = BuiltOnce.get()[1:]
        self.assertEqual(changed, sorted(edited))
        for rel, (_, new, _) in edited.items():
            self.assertEqual(applied[rel], new, rel)
        for rel, data in created.items():
            self.assertEqual(applied[rel], data, rel)
        state, rows = S.status(root, record)
        self.assertEqual(state, "applied")
        self.assertEqual({s for s, _ in rows}, {"applied"})
        for rel, backup in ((r, record / S.BEFORE / r) for r in edited):
            self.assertEqual(backup.read_bytes(), before[rel], rel)
        restored, deleted = S.undo(root, record)
        self.assertEqual(sorted(restored), sorted(edited))
        self.assertEqual(sorted(deleted), sorted([S.NEW_LOC, S.NEW_GFX]))
        self.assertEqual(snapshot(root), before)
        self.assertEqual(S.status(root, record)[0], "undone")
        self.assertEqual(list(root.rglob("*" + S.TMP_SUFFIX)), [])

    def test_undo_after_partial_apply(self):
        """Stop apply after three files and after five; undo restores them and refuses nothing."""
        for stop in (3, 5):
            with self.subTest(stop=stop):
                root, record = self.new_tree()
                before = snapshot(root)
                written = []
                real = S._put

                def crashing(path, data):
                    if len(written) == stop:
                        raise Crash()
                    written.append(Path(path).relative_to(root).as_posix())
                    real(path, data)

                with mock.patch.object(S, "_put", crashing):
                    with self.assertRaises(Crash):
                        S.apply(root, record, slots=self.slots)
                self.assertEqual(len(written), stop)
                state, rows = S.status(root, record)
                self.assertEqual(state, "writing")
                self.assertEqual(sorted(rel for s, rel in rows if s == "applied"), sorted(written))
                S.undo(root, record)
                self.assertEqual(snapshot(root), before)
                self.assertEqual(S.status(root, record)[0], "undone")

    def test_apply_resumes_after_a_crash(self):
        root, record = self.new_tree()
        ref_root, ref_record = self.new_tree()
        before = snapshot(root)
        S.apply(ref_root, ref_record, slots=self.slots)
        written = []
        real = S._put

        def crashing(path, data):
            if len(written) == 4:
                raise Crash()
            written.append(path)
            real(path, data)

        with mock.patch.object(S, "_put", crashing):
            with self.assertRaises(Crash):
                S.apply(root, record, slots=self.slots)
        rec = S.apply(root, record, slots=self.slots)
        self.assertEqual(rec["state"], "applied")
        self.assertEqual(snapshot(root), snapshot(ref_root))
        self.assertEqual({s for s, _ in S.status(root, record)[1]}, {"applied"})
        S.undo(root, record)
        self.assertEqual(snapshot(root), before)

    def test_failed_apply_rolls_back_what_it_wrote(self):
        root, record = self.new_tree()
        before = snapshot(root)
        calls = []
        real = S._put

        def failing(path, data):
            if len(calls) == 4:
                raise OSError("simulated disk failure")
            calls.append(path)
            real(path, data)

        printed = io.StringIO()
        with mock.patch.object(S, "_put", failing), contextlib.redirect_stdout(printed):
            with self.assertRaises(S.ApplyError) as ctx:
                S.apply(root, record, slots=self.slots)
        self.assertIn("rolled back", str(ctx.exception))
        self.assertIn("nothing of the layer is left", str(ctx.exception))
        self.assertEqual(snapshot(root), before)
        self.assertEqual(S.status(root, record)[0], "undone")

    def crash_after_writes(self, root, record, count):
        """Run apply until it is killed after `count` writes (nothing rolls back). Returns the tree as the crash left it."""
        real = S._put
        written = []

        def crashing(path, data):
            if len(written) == count:
                raise Crash()
            written.append(path)
            real(path, data)

        with mock.patch.object(S, "_put", crashing):
            with self.assertRaises(Crash):
                S.apply(root, record, slots=self.slots)
        return snapshot(root)

    def failing_resume(self, root, record, count):
        """Resume apply with a disk that fails on write number count + 1. Returns the ApplyError."""
        real = S._put
        written = []

        def failing(path, data):
            if len(written) == count:
                raise OSError("simulated disk failure")
            written.append(path)
            real(path, data)

        with mock.patch.object(S, "_put", failing):
            with self.assertRaises(S.ApplyError) as ctx:
                S.apply(root, record, slots=self.slots)
        return ctx.exception

    def test_failed_resume_keeps_state_writing(self):
        """The files of the crashed first run still hold the layer, so a failed resume must not claim an empty tree."""
        root, record = self.new_tree()
        before = snapshot(root)
        crashed = self.crash_after_writes(root, record, 4)
        error = self.failing_resume(root, record, 2)
        self.assertNotIn("nothing of the layer is left", str(error))
        self.assertIn("undo", str(error))
        self.assertEqual(S.status(root, record)[0], "writing")
        self.assertEqual(snapshot(root), crashed, "the resume's own files are rolled back, the first run's files stay")
        self.assertEqual(Counter(s for s, _ in S.status(root, record)[1])["applied"], 4)
        S.undo(root, record)
        self.assertEqual(snapshot(root), before)
        self.assertEqual(S.status(root, record)[0], "undone")

    def test_apply_finishes_after_a_failed_resume(self):
        """The message says to run apply again or undo: apply must then finish and equal a clean apply."""
        root, record = self.new_tree()
        ref_root, ref_record = self.new_tree()
        before = snapshot(root)
        S.apply(ref_root, ref_record, slots=self.slots)
        self.crash_after_writes(root, record, 4)
        self.failing_resume(root, record, 2)
        rec = S.apply(root, record, slots=self.slots)
        self.assertEqual(rec["state"], "applied")
        self.assertEqual(snapshot(root), snapshot(ref_root))
        S.undo(root, record)
        self.assertEqual(snapshot(root), before)

    def test_failed_resume_names_a_first_run_file_that_others_changed(self):
        """A first-run file that someone else edited is skipped by the resume; it still holds the layer and the message names it."""
        root, record = self.new_tree()
        before = snapshot(root)
        self.crash_after_writes(root, record, 4)
        with open(root / S.MODULES, "ab") as fh:
            fh.write(b"# someone else\r\n")
        error = self.failing_resume(root, record, 2)
        self.assertNotIn("nothing of the layer is left", str(error))
        self.assertIn(S.MODULES, str(error))
        self.assertEqual(S.status(root, record)[0], "writing")
        S.undo(root, record)
        expect = dict(before)
        expect[S.MODULES] = before[S.MODULES] + b"# someone else\r\n"
        self.assertEqual(snapshot(root), expect)

    def test_rollback_leaves_files_that_others_changed(self):
        root, record = self.new_tree()
        before = snapshot(root)
        calls = []
        real = S._put

        def failing(path, data):
            if len(calls) == 4:
                # someone else rewrites the module file after this run wrote it, then the disk fails
                with open(root / S.MODULES, "ab") as fh:
                    fh.write(b"# someone else\r\n")
                raise OSError("simulated disk failure")
            calls.append(path)
            real(path, data)

        with mock.patch.object(S, "_put", failing):
            with self.assertRaises(S.ApplyError) as ctx:
                S.apply(root, record, slots=self.slots)
        self.assertIn("not rolled back", str(ctx.exception))
        self.assertTrue((root / S.MODULES).read_bytes().endswith(b"# someone else\r\n"))
        self.assertEqual(S.status(root, record)[0], "writing")
        S.undo(root, record)
        expect = dict(before)
        expect[S.MODULES] = before[S.MODULES] + b"# someone else\r\n"
        self.assertEqual(snapshot(root), expect)

    def test_undo_refuses_when_our_value_was_changed(self):
        root, record = self.new_tree()
        S.apply(root, record, slots=self.slots)
        text = tc_text.read_text(root / S.MODULES)
        text = change_in_block(text, "coaxial_autocannon", r"dismantle_cost_ic = 100", "dismantle_cost_ic = 55")
        tc_text.write_text(root / S.MODULES, text)
        snap = snapshot(root)
        with self.assertRaises(S.ApplyError) as ctx:
            S.undo(root, record)
        self.assertIn("coaxial_autocannon", str(ctx.exception))
        self.assertEqual(snapshot(root), snap)

    def test_undo_refuses_when_none_lines_are_missing(self):
        root, record = self.new_tree()
        rel = design_with_lines(S.apply(root, record, slots=self.slots), 2)
        text = tc_text.read_text(root / rel)
        text = re.sub(r"(?m)^[ \t]*special_type_slot_\d+ = %s[ \t]*\r?\n" % NONE, "", text, count=1)
        tc_text.write_text(root / rel, text)
        snap = snapshot(root)
        with self.assertRaises(S.ApplyError) as ctx:
            S.undo(root, record)
        self.assertIn(rel, str(ctx.exception))
        self.assertEqual(snapshot(root), snap)

    def test_undo_in_state_writing_accepts_an_absent_none_line(self):
        """After a crash the record says writing. A written design file that lacks one None line no longer stops undo; in state
        applied the same loss is a refusal (test_undo_refuses_when_none_lines_are_missing)."""
        root, record = self.new_tree()
        before = snapshot(root)
        self.crash_after_writes(root, record, 12)
        rec = S.load_record(record)
        self.assertEqual(rec["state"], "writing")
        written = [rel for rel, info in rec["edited"].items()
                   if "designs" in info["stats"] and info["stats"]["slots"] >= 2 and sha((root / rel).read_bytes()) == info["after"]]
        self.assertTrue(written, "no written design file with two None lines")
        rel = written[0]
        text = tc_text.read_text(root / rel)
        tc_text.write_text(root / rel, re.sub(r"(?m)^[ \t]*special_type_slot_\d+ = %s[ \t]*\r?\n" % NONE, "", text, count=1))
        rows = dict((r, s) for s, r in S.status(root, record)[1])
        self.assertIn("partly", rows[rel])
        S.undo(root, record)
        self.assertEqual(snapshot(root), before)
        self.assertEqual(S.status(root, record)[0], "undone")

    def test_undo_reports_extra_none_lines(self):
        root, record = self.new_tree()
        rel = design_with_lines(S.apply(root, record, slots=self.slots), 1)
        text = tc_text.read_text(root / rel)
        m = re.search(r"(?m)^([ \t]*)special_type_slot_\d+ = %s[ \t]*\r?\n" % NONE, text)
        tc_text.write_text(root / rel, text[:m.end()] + m.group(0).replace("special_type_slot_", "special_type_slot_9") + text[m.end():])
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            S.undo(root, record)
        self.assertIn("more", printed.getvalue())
        self.assertIn(rel, printed.getvalue())
        self.assertNotIn(NONE, tc_text.read_text(root / rel))

    def test_undo_twice_changes_nothing(self):
        root, record = self.new_tree()
        before = snapshot(root)
        S.apply(root, record, slots=self.slots)
        S.undo(root, record)
        S.undo(root, record)
        self.assertEqual(snapshot(root), before)

    def test_undo_whole_file_restore_equals_backup(self):
        """When a file's hash equals the record's after hash, the text reversal gives exactly the backup."""
        root, record = self.new_tree()
        S.apply(root, record, slots=self.slots)
        rec = json.loads((record / S.RECORD).read_text(encoding="utf-8"))
        for rel, info in rec["edited"].items():
            text = tc_text.read_text(root / rel)
            self.assertEqual(sha(text.encode("utf-8", "surrogateescape")), info["after"], rel)
            result = S.reverse_text(rel, text, info["stats"])
            self.assertEqual(sha(result.encode("utf-8", "surrogateescape")), info["before"], rel)

    MARKER = b"# foreign edit while undo ran\r\n"

    def stale_read_of(self, root, rel):
        """A _current that returns the file as it was, then appends MARKER to it: the edit lands after undo's read of rel."""
        real = S._current
        done = []

        def reading(root_, name):
            data = real(root_, name)
            if name == rel and not done:
                done.append(1)
                with open(Path(root_) / name, "ab") as fh:
                    fh.write(self.MARKER)
            return data

        return mock.patch.object(S, "_current", reading)

    def test_undo_stops_when_a_file_changes_after_it_was_read(self):
        """Undo reads every file, then writes them one by one: a foreign edit in between must stop it, not be lost."""
        root, record = self.new_tree()
        before = snapshot(root)
        rec = S.apply(root, record, slots=self.slots)
        order = list(rec["edited"])
        first, victim = order[0], order[-1]
        with self.stale_read_of(root, victim):
            with self.assertRaises(S.ApplyError) as ctx:
                S.undo(root, record)
        self.assertIn(victim, str(ctx.exception))
        self.assertIn("changed while undo ran", str(ctx.exception))
        self.assertTrue((root / victim).read_bytes().endswith(self.MARKER), "the foreign line is kept")
        self.assertEqual((root / first).read_bytes(), before[first], "the files before the stop are restored")
        self.assertEqual(S.status(root, record)[0], "applied")
        S.undo(root, record)
        expect = dict(before)
        expect[victim] = before[victim] + self.MARKER
        self.assertEqual(snapshot(root), expect)
        self.assertEqual(S.status(root, record)[0], "undone")

    def test_undo_stops_when_a_file_changes_while_undo_writes(self):
        """The same stop when the foreign edit comes during the writing phase, after an earlier file was restored."""
        root, record = self.new_tree()
        before = snapshot(root)
        rec = S.apply(root, record, slots=self.slots)
        order = list(rec["edited"])
        first, victim = order[0], order[-1]
        real = S._write_atomic
        done = []

        def meddling(path, data):
            if not done:
                done.append(1)
                with open(root / victim, "ab") as fh:
                    fh.write(self.MARKER)
            real(path, data)

        with mock.patch.object(S, "_write_atomic", meddling):
            with self.assertRaises(S.ApplyError) as ctx:
                S.undo(root, record)
        self.assertIn(victim, str(ctx.exception))
        self.assertTrue((root / victim).read_bytes().endswith(self.MARKER))
        self.assertEqual((root / first).read_bytes(), before[first])
        S.undo(root, record)
        expect = dict(before)
        expect[victim] = before[victim] + self.MARKER
        self.assertEqual(snapshot(root), expect)

    def test_undo_stops_when_a_new_file_changes_before_its_deletion(self):
        """A new file (loc or gfx) that is edited after undo read it is not deleted."""
        root, record = self.new_tree()
        before = snapshot(root)
        rec = S.apply(root, record, slots=self.slots)
        with self.stale_read_of(root, S.NEW_GFX):
            with self.assertRaises(S.ApplyError) as ctx:
                S.undo(root, record)
        self.assertIn(S.NEW_GFX, str(ctx.exception))
        self.assertTrue((root / S.NEW_GFX).read_bytes().endswith(self.MARKER), "the edited new file is kept")
        for rel in rec["edited"]:
            self.assertEqual((root / rel).read_bytes(), before[rel], rel)
        self.assertEqual(S.status(root, record)[0], "applied")

    @staticmethod
    def removal_values(text):
        """The dismantle_cost_ic values inside the compact_design block, in file order."""
        top, blk = child_named(text, "compact_design")
        return re.findall(r"(?m)^[ \t]*dismantle_cost_ic[ \t]*=[ \t]*(\S+)", text[blk.start:blk.end])

    def test_undo_restores_a_replaced_removal_value(self):
        """The live tree holds dismantle_cost_ic = 1.5 in compact_design; the snapshot holds no such line, so every other test
        only adds lines. Here apply replaces the 1.5 with 100, undo puts 1.5 back, and undo refuses when the value was changed."""
        root, record = self.new_tree()
        text = add_line_after(tc_text.read_text(root / S.MODULES), "compact_design", r"(?m)^[ \t]*xp_cost[^\n]*\n",
                              "\t\tdismantle_cost_ic = 1.5")
        tc_text.write_text(root / S.MODULES, text)
        before = snapshot(root)
        self.assertEqual(self.removal_values(text), ["1.5"])
        rec = S.apply(root, record, slots=self.slots)
        fee_lines = rec["edited"][S.MODULES]["stats"]["fee_lines"]
        self.assertEqual(fee_lines["compact_design"], {"mode": "replaced", "old": "1.5", "new": "100"})
        self.assertEqual(Counter(v["mode"] for v in fee_lines.values()), Counter({"added": 24, "replaced": 1}))
        applied = snapshot(root)
        applied_text = tc_text.read_text(root / S.MODULES)
        self.assertEqual(self.removal_values(applied_text), ["100"])
        state, rows = S.status(root, record)
        self.assertEqual(state, "applied")
        self.assertEqual({s for s, _ in rows}, {"applied"})
        # forward diff: the 1.5 line is replaced by the 100 line, everything else in the module file is an insert
        a = before[S.MODULES].decode("utf-8", "surrogateescape").splitlines(True)
        b = applied[S.MODULES].decode("utf-8", "surrogateescape").splitlines(True)
        ops = [op for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op[0] != "equal"]
        self.assertEqual({op[0] for op in ops}, {"insert", "replace"})
        replaced = [op for op in ops if op[0] == "replace"]
        self.assertEqual(len(replaced), 1)
        _, i1, i2, j1, j2 = replaced[0]
        self.assertEqual(a[i1:i2], ["\t\tdismantle_cost_ic = 1.5\r\n"])
        self.assertEqual(b[j1], "\t\tdismantle_cost_ic = 100\r\n")
        # someone else changed the value the layer wrote: undo refuses and changes nothing
        changed = change_in_block(applied_text, "compact_design", r"dismantle_cost_ic = 100", "dismantle_cost_ic = 77")
        tc_text.write_text(root / S.MODULES, changed)
        snap = snapshot(root)
        with self.assertRaises(S.ApplyError) as ctx:
            S.undo(root, record)
        self.assertIn("compact_design", str(ctx.exception))
        self.assertEqual(snapshot(root), snap)
        self.assertEqual(S.status(root, record)[0], "applied")
        self.assertNotEqual([s for s, rel in S.status(root, record)[1] if rel == S.MODULES], ["applied"])
        # the value is back: undo restores 1.5 and the whole tree equals the tree before the apply
        tc_text.write_text(root / S.MODULES, applied_text)
        restored, deleted = S.undo(root, record)
        self.assertIn(S.MODULES, restored)
        self.assertEqual(snapshot(root), before)
        self.assertEqual(self.removal_values(tc_text.read_text(root / S.MODULES)), ["1.5"])
        self.assertEqual(S.status(root, record)[0], "undone")
        # apply again gives the same bytes as the first apply, and undo restores 1.5 again
        S.apply(root, record, slots=self.slots)
        self.assertEqual(snapshot(root), applied)
        S.undo(root, record)
        self.assertEqual(snapshot(root), before)

    def test_undo_after_a_foreign_line_end_conversion(self):
        """Another tool turns every CRLF into LF (the MSYS sed trap). Nothing the layer wrote changed, so status reads applied
        and undo gives the LF form of every original; a None block that really changed is still refused."""
        root, record = self.new_tree()
        before = snapshot(root)
        rec = S.apply(root, record, slots=self.slots)
        edited = list(rec["edited"])
        convert_to_lf(root, [S.MODULES])
        self.assertNotIn(b"\r\n", (root / S.MODULES).read_bytes())
        state, rows = S.status(root, record)
        self.assertEqual(state, "applied")
        self.assertEqual({s for s, _ in rows}, {"applied"}, rows)
        convert_to_lf(root, edited)
        state, rows = S.status(root, record)
        self.assertEqual(state, "applied")
        self.assertEqual(len(rows), len(edited) + 2)
        self.assertEqual({s for s, _ in rows}, {"applied"}, rows)
        converted = tc_text.read_text(root / S.MODULES)
        tc_text.write_text(root / S.MODULES, change_in_block(converted, NONE, r'abbreviation = "none"', 'abbreviation = "nonx"'))
        snap = snapshot(root)
        with self.assertRaises(S.ApplyError) as ctx:
            S.undo(root, record)
        self.assertIn(S.MODULES, str(ctx.exception))
        self.assertIn("%s block was changed" % NONE, str(ctx.exception))
        self.assertEqual(snapshot(root), snap)
        self.assertNotEqual([s for s, rel in S.status(root, record)[1] if rel == S.MODULES], ["applied"])
        tc_text.write_text(root / S.MODULES, converted)
        restored, deleted = S.undo(root, record)
        self.assertEqual(sorted(restored), sorted(edited))
        self.assertEqual(sorted(deleted), sorted([S.NEW_LOC, S.NEW_GFX]))
        expect = dict(before)
        for rel in edited:
            expect[rel] = lf_form(before[rel])
        self.assertEqual(snapshot(root), expect)
        self.assertEqual(S.status(root, record)[0], "undone")
        self.assertEqual(list(root.rglob("*" + S.TMP_SUFFIX)), [])

    def test_undo_after_a_foreign_line_end_conversion_of_the_new_files(self):
        """The same conversion of the two files the layer created: status reads applied and undo deletes them; a new file whose
        content changed is still refused."""
        root, record = self.new_tree()
        before = snapshot(root)
        rec = S.apply(root, record, slots=self.slots)
        for rel, data in ((S.NEW_LOC, S.none_loc()), (S.NEW_GFX, S.none_gfx())):
            self.assertEqual(rec["created"][rel], {"after": sha(data), "after_lf": sha(lf_form(data))}, rel)
        convert_to_lf(root, [S.NEW_LOC, S.NEW_GFX])
        for rel in (S.NEW_LOC, S.NEW_GFX):
            self.assertNotIn(b"\r\n", (root / rel).read_bytes())
        state, rows = S.status(root, record)
        self.assertEqual(state, "applied")
        self.assertEqual({s for s, _ in rows}, {"applied"}, rows)
        converted = (root / S.NEW_GFX).read_bytes()
        (root / S.NEW_GFX).write_bytes(converted + b"// mine\n")
        snap = snapshot(root)
        with self.assertRaises(S.ApplyError) as ctx:
            S.undo(root, record)
        self.assertIn(S.NEW_GFX, str(ctx.exception))
        self.assertEqual(snapshot(root), snap)
        self.assertEqual([s for s, rel in S.status(root, record)[1] if rel == S.NEW_GFX], ["CHANGED BY SOMEONE ELSE"])
        (root / S.NEW_GFX).write_bytes(converted)
        restored, deleted = S.undo(root, record)
        self.assertEqual(sorted(deleted), sorted([S.NEW_LOC, S.NEW_GFX]))
        self.assertEqual(snapshot(root), before)
        self.assertEqual(S.status(root, record)[0], "undone")

    def test_resume_accepts_a_new_file_with_converted_line_ends(self):
        """A crash leaves state writing; a foreign tool then converts the loc file to LF. The resume finishes the layer."""
        root, record = self.new_tree()
        ref_root, ref_record = self.new_tree()
        before = snapshot(root)
        S.apply(ref_root, ref_record, slots=self.slots)
        self.crash_after_writes(root, record, 4)
        convert_to_lf(root, [S.NEW_LOC])
        rec = S.apply(root, record, slots=self.slots)
        self.assertEqual(rec["state"], "applied")
        expect = snapshot(ref_root)
        expect[S.NEW_LOC] = lf_form(expect[S.NEW_LOC])
        self.assertEqual(snapshot(root), expect)
        self.assertEqual({s for s, _ in S.status(root, record)[1]}, {"applied"})
        S.undo(root, record)
        self.assertEqual(snapshot(root), before)


class TestStatus(Base):
    def test_status_after_foreign_edit(self):
        root, record = self.new_tree()
        rel_design, need = first_design_file(root, self.slots)
        S.apply(root, record, slots=self.slots)
        tc_text.write_text(root / rel_design, design_foreign(need[1])(tc_text.read_text(root / rel_design)))
        tc_text.write_text(root / ENG, ai_foreign(tc_text.read_text(root / ENG)))
        tc_text.write_text(root / S.MODULES, modules_foreign(tc_text.read_text(root / S.MODULES)))
        tc_text.write_text(root / S.CHASSIS, chassis_foreign(tc_text.read_text(root / S.CHASSIS)))
        state, rows = S.status(root, record)
        self.assertEqual(state, "applied")
        self.assertEqual({s for s, _ in rows}, {"applied"}, rows)

    def test_status_is_not_applied_before_and_after_undo(self):
        root, record = self.new_tree()
        self.assertEqual(S.status(root, record), (None, []))
        S.apply(root, record, slots=self.slots)
        S.undo(root, record)
        state, rows = S.status(root, record)
        self.assertEqual(state, "undone")
        self.assertEqual(Counter(s for s, _ in rows), Counter({"not applied": len(rows) - 2, "missing": 2}))

    def test_status_reads_partial_edits(self):
        root, record = self.new_tree()
        rec = S.apply(root, record, slots=self.slots)
        rel = design_with_lines(rec, 2)
        text = tc_text.read_text(root / rel)
        tc_text.write_text(root / rel, re.sub(r"(?m)^[ \t]*special_type_slot_\d+ = %s[ \t]*\r?\n" % NONE, "", text, count=1))
        hull, slot = rec["edited"][S.CHASSIS]["stats"]["flipped"][5]
        text = tc_text.read_text(root / S.CHASSIS)
        top, blk = child_named(text, hull)
        seg = re.sub(r"(?s)(%s = \{[^{}]*?required = )yes" % slot, r"\1no", text[blk.start:blk.end], count=1)
        self.assertNotEqual(seg, text[blk.start:blk.end])
        tc_text.write_text(root / S.CHASSIS, text[:blk.start] + seg + text[blk.end:])
        rows = dict((r, s) for s, r in S.status(root, record)[1])
        self.assertIn("partly", rows[rel].lower())
        self.assertIn("partly", rows[S.CHASSIS].lower())
        self.assertEqual(rows[S.MODULES], "applied")


class TestApply(Base):
    def test_apply_refuses_while_applied(self):
        root, record = self.new_tree()
        S.apply(root, record, slots=self.slots)
        snap = snapshot(root)
        with self.assertRaises(S.ApplyError):
            S.apply(root, record, slots=self.slots)
        self.assertEqual(snapshot(root), snap)

    def test_apply_again_after_undo(self):
        root, record = self.new_tree()
        first = S.apply(root, record, slots=self.slots)
        S.undo(root, record)
        second = S.apply(root, record, slots=self.slots)
        self.assertEqual(second["state"], "applied")
        for rel in first["edited"]:
            self.assertEqual(first["edited"][rel]["after"], second["edited"][rel]["after"], rel)

    def test_apply_refuses_a_folder_not_named_mfu(self):
        root, record = self.new_tree()
        other = root.parent / "Other"
        shutil.copytree(str(root), str(other))
        with self.assertRaises(ValueError):
            S.apply(other, record, slots=self.slots)

    def test_apply_refuses_when_a_new_file_exists(self):
        root, record = self.new_tree()
        (root / S.NEW_GFX).parent.mkdir(parents=True, exist_ok=True)
        (root / S.NEW_GFX).write_bytes(b"x")
        snap = snapshot(root)
        with self.assertRaises((S.ApplyError, PreconditionError)):
            S.apply(root, record, slots=self.slots)
        self.assertEqual(snapshot(root), snap)
        self.assertFalse((record / S.RECORD).exists())

    def test_apply_rebuilds_when_a_file_changes_during_the_build(self):
        root, record = self.new_tree()
        rel, _ = first_design_file(root, self.slots, 1)
        real = S.build
        calls = []

        def changing(*args, **kwargs):
            out = real(*args, **kwargs)
            if not calls:
                (root / rel).write_bytes((root / rel).read_bytes() + b"\r\n# changed while building\r\n")
            calls.append(1)
            return out

        with mock.patch.object(S, "build", changing):
            S.apply(root, record, slots=self.slots)
        self.assertEqual(len(calls), 2)
        self.assertTrue(tc_text.read_text(root / rel).rstrip().endswith("# changed while building"))
        self.assertEqual({s for s, _ in S.status(root, record)[1]}, {"applied"})

    def test_apply_gives_up_after_three_rebuilds_and_writes_nothing(self):
        root, record = self.new_tree()
        rel, _ = first_design_file(root, self.slots, 1)
        before = snapshot(root)
        real = S.build
        calls = []

        def changing(*args, **kwargs):
            out = real(*args, **kwargs)
            (root / rel).write_bytes((root / rel).read_bytes() + b"# again\r\n")
            calls.append(1)
            return out

        with mock.patch.object(S, "build", changing):
            with self.assertRaises(S.ApplyError):
                S.apply(root, record, slots=self.slots)
        self.assertEqual(len(calls), 3)
        after = snapshot(root)
        before[rel] = after[rel]
        self.assertEqual(after, before)
        self.assertFalse((record / S.RECORD).exists())

    def test_apply_refuses_when_a_file_changes_just_before_its_write(self):
        root, record = self.new_tree()
        before = snapshot(root)
        real = S._put
        calls = []

        def meddling(path, data):
            if len(calls) == 3:
                with open(root / S.CHASSIS, "ab") as fh:
                    fh.write(b"# someone else\r\n")
            calls.append(path)
            real(path, data)

        with mock.patch.object(S, "_put", meddling):
            with self.assertRaises(S.ApplyError) as ctx:
                S.apply(root, record, slots=self.slots)
        self.assertIn(S.CHASSIS, str(ctx.exception))
        expect = dict(before)
        expect[S.CHASSIS] = before[S.CHASSIS] + b"# someone else\r\n"
        self.assertEqual(snapshot(root), expect)

    def test_resume_refuses_when_a_waiting_file_changed(self):
        root, record = self.new_tree()
        real = S._put
        written = []

        def crashing(path, data):
            if len(written) == 4:
                raise Crash()
            written.append(path)
            real(path, data)

        with mock.patch.object(S, "_put", crashing):
            with self.assertRaises(Crash):
                S.apply(root, record, slots=self.slots)
        rel, _ = first_design_file(root, self.slots, 1)
        with open(root / rel, "ab") as fh:
            fh.write(b"# changed after the crash\r\n")
        snap = snapshot(root)
        with self.assertRaises(S.ApplyError) as ctx:
            S.apply(root, record, slots=self.slots)
        self.assertIn("resume refused", str(ctx.exception))
        self.assertEqual(snapshot(root), snap)
        self.assertEqual(S.status(root, record)[0], "writing")

    def test_undo_refuses_when_a_new_file_was_changed(self):
        root, record = self.new_tree()
        S.apply(root, record, slots=self.slots)
        with open(root / S.NEW_GFX, "ab") as fh:
            fh.write(b"// mine\r\n")
        snap = snapshot(root)
        with self.assertRaises(S.ApplyError) as ctx:
            S.undo(root, record)
        self.assertIn(S.NEW_GFX, str(ctx.exception))
        self.assertEqual(snapshot(root), snap)

    def full_tree(self):
        """A copy of the whole pristine snapshot with the four drives added (the AfterLayer tree, before the layer)."""
        root = helpers.tmp_root(self)
        self.addCleanup(S._DS_BY_ROOT.pop, str(root.resolve()), None)
        shutil.copytree(str(helpers.pristine_root()), str(root), dirs_exist_ok=True)
        (root / "snapshot.json").unlink(missing_ok=True)
        tc_text.write_text(root / S.MODULES, with_drives(tc_text.read_text(root / S.MODULES)))
        return root, root.parent / "record"

    def test_apply_and_preview_without_slots_check_the_ai_parts(self):
        """No slots argument: apply and preview build the dataset of the tree themselves, and the AI legality check runs on it."""
        root, record = self.full_tree()
        before = snapshot(root)
        out = root.parent / "preview"
        with mock.patch.object(S, "AI_FIXES", {}):
            with self.assertRaises(PreconditionError) as ctx:
                S.apply(root, record)
            self.assertIn("improved_heavy_tank_default", str(ctx.exception))
            self.assertIn("special_type_slot_3", str(ctx.exception))
            self.assertEqual(snapshot(root), before)
            self.assertFalse((record / S.RECORD).exists())
            with self.assertRaises(PreconditionError) as ctx:
                S.preview(root, out)
            self.assertIn("improved_heavy_tank_default", str(ctx.exception))
            self.assertIn("special_type_slot_3", str(ctx.exception))
        self.assertEqual(snapshot(root), before)
        self.assertFalse(out.exists())

    def test_apply_and_preview_refuse_when_no_dataset_stands_behind_the_slots(self):
        root, record = self.new_tree()
        before = snapshot(root)
        out = root.parent / "preview"
        with mock.patch.object(S, "slots_by_type", return_value=self.slots):
            with self.assertRaises(S.ApplyError) as ctx:
                S.apply(root, record)
            self.assertIn("dataset", str(ctx.exception))
            with self.assertRaises(S.ApplyError) as ctx:
                S.preview(root, out)
            self.assertIn("dataset", str(ctx.exception))
        self.assertEqual(snapshot(root), before)
        self.assertFalse((record / S.RECORD).exists())
        self.assertFalse(out.exists())

    def test_preview_writes_only_under_its_folder(self):
        root, record = self.new_tree()
        before = snapshot(root)
        out = root.parent / "preview"
        edited, created = S.preview(root, out, slots=self.slots)
        self.assertEqual(snapshot(root), before)
        for rel, (_, new, _) in edited.items():
            self.assertEqual((out / rel).read_bytes(), new, rel)
        for rel, data in created.items():
            self.assertEqual((out / rel).read_bytes(), data, rel)
        with self.assertRaises(S.ApplyError):
            S.preview(root, root / "inside", slots=self.slots)
        self.assertFalse((root / "inside").exists())

    def test_command_line(self):
        """Each command runs with its own captured output. The dataset builder is replaced by the cached pristine dataset, so the
        legality check of the AI parts runs as it does in a real run."""
        root, record = self.new_tree()
        before = snapshot(root)
        args = ["--root", str(root), "--record", str(record)]
        edited, created = BuiltOnce.get()[1:]

        def run(argv):
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                code = S.main(argv)
            return code, printed.getvalue()

        def pristine_dataset(path):
            S._DS_BY_ROOT[str(Path(path).resolve())] = helpers.pristine_ds()
            return helpers.pristine_ds()

        code, out = run(["status"] + args)
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "no record: never applied")
        with mock.patch.object(S, "dataset_for", pristine_dataset):
            code, out = run(["preview", str(root.parent / "cli_preview")] + args[:2])
            self.assertEqual(code, 0)
            for top in S.DESIGN_ROOTS:
                rows = [st for rel, (_, _, st) in edited.items() if "designs" in st and rel.startswith(top + "/")]
                self.assertRegex(out, r"(?m)^  %s +%d files +%d designs +%d slots$" % (
                    re.escape(top), len(rows), sum(r["designs"] for r in rows), sum(r["slots"] for r in rows)))
            self.assertRegex(out, r"(?m)^  total +%(files)d files +%(designs)d designs +%(slots)d slots$" % PLAN_FIGURES)
            self.assertIn("%s: fee parts 25, entries 925, none blocks 1, replaced 0, added 25" % S.MODULES, out)
            self.assertIn("%s: 284 special slot blocks flipped to required = yes" % S.CHASSIS, out)
            self.assertIn("AI templates: 21 in 4 files; radios moved 21, None lines 44, allowed_modules lines 21, fixes 1", out)
            self.assertEqual(len(re.findall(r"(?m)^  \w+/\w+ +radio ", out)), PLAN_FIGURES["templates"])
            self.assertRegex(out, r"(?m)^  ENG_heavy_tanks/improved_heavy_tank_default +radio \S+ +none \S+ +allowed 1 fix "
                                  r"secondary_cannon_support_cannon -> secondary_cannon_support_cannon_big$")
            self.assertIn("nearest legal part secondary_cannon_support_cannon_big; the fix matches", out)
            self.assertNotIn("NOT mended", out)
            for rel, data in created.items():
                self.assertRegex(out, r"(?m)^%s +new, %d bytes$" % (re.escape(rel), len(data)))
            self.assertIn("preview written under %s" % (root.parent / "cli_preview"), out)
            code, out = run(["apply"] + args)
            self.assertEqual(code, 0)
            self.assertEqual(out.strip(), "apply done: %d files edited, %d created" % (len(edited), len(created)))
            code, out = run(["apply"] + args)
            self.assertEqual(code, 1)
            self.assertIn("refused: apply refused", out)
            self.assertIn("says applied", out)
        code, out = run(["status"] + args)
        self.assertEqual(code, 0)
        lines = out.splitlines()
        self.assertEqual(lines[0], "record state: applied")
        self.assertEqual(len(lines) - 1, len(edited) + len(created))
        self.assertTrue(all(re.match(r"applied +\S", line) for line in lines[1:]), lines)
        code, out = run(["undo"] + args)
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "undo done: %d restored, %d deleted" % (len(edited), len(created)))
        self.assertEqual(snapshot(root), before)


class TestTransforms(Base):
    def test_duplicate_names_filled_by_position(self):
        slots = {"medium_tank_chassis_1940": (1, 2, 3), "heavy_tank_chassis_1940": (1, 2, 3, 4)}
        text = crlf("""create_equipment_variant = {
	name = "Matilda II"
	type = medium_tank_chassis_1940
	modules = {
		main_armament_slot = tank_small_cannon_2
		special_type_slot_1 = basket
	}
}
create_equipment_variant = {
	name = "Matilda II"
	type = heavy_tank_chassis_1940
	modules = {
		main_armament_slot = tank_heavy_cannon
		special_type_slot_1 = cupola
		special_type_slot_3 = stabilizer

	}
}
""")
        new, stats = S.transform_design("history/x.txt", text, slots)
        want = crlf("""create_equipment_variant = {
	name = "Matilda II"
	type = medium_tank_chassis_1940
	modules = {
		main_armament_slot = tank_small_cannon_2
		special_type_slot_1 = basket
		special_type_slot_2 = tank_special_none
		special_type_slot_3 = tank_special_none
	}
}
create_equipment_variant = {
	name = "Matilda II"
	type = heavy_tank_chassis_1940
	modules = {
		main_armament_slot = tank_heavy_cannon
		special_type_slot_1 = cupola
		special_type_slot_3 = stabilizer
		special_type_slot_2 = tank_special_none
		special_type_slot_4 = tank_special_none

	}
}
""")
        self.assertEqual(new, want)
        self.assertEqual((stats["designs"], stats["slots"]), (2, 4))

    def test_fill_only_existing_slots(self):
        slots = {"medium_tank_chassis_1940": (1, 2), "light_tank_chassis_1934": (), "heavy_tank_chassis_1942": (1, 2, 3, 4, 5)}
        text = crlf("""create_equipment_variant = {
	name = "Two slots"
	type = medium_tank_chassis_1940
	modules = {
		main_armament_slot = tank_small_cannon_2
		special_type_slot_1 = basket
		special_type_slot_2 = cupola
		special_type_slot_4 = stabilizer
	}
}
create_equipment_variant = {
	name = "No slots"
	type = light_tank_chassis_1934
	modules = {
		main_armament_slot = tank_small_cannon
	}
}
create_equipment_variant = {
	name = "Names two and three"
	type = heavy_tank_chassis_1942
	modules = {
		special_type_slot_2 = basket
		special_type_slot_3 = cupola
	}
}
""")
        new, stats = S.transform_design("history/x.txt", text, slots)
        blocks = TD._variant_blocks(new)
        old_blocks = TD._variant_blocks(text)
        self.assertEqual(new[blocks[0].start:blocks[0].end], text[old_blocks[0].start:old_blocks[0].end])
        self.assertEqual(new[blocks[1].start:blocks[1].end], text[old_blocks[1].start:old_blocks[1].end])
        got = [k for k, v, s, e in TD._assignments(new, TD._children(new, blocks[2], "modules")[0]) if v == NONE]
        self.assertEqual(got, ["special_type_slot_1", "special_type_slot_4", "special_type_slot_5"])
        self.assertEqual((stats["designs"], stats["slots"]), (1, 3))
        for blk in blocks:
            hull = slots[TD._last_value(TD._assignments(new, blk), "type")]
            names = [k for k, v, s, e in TD._assignments(new, TD._children(new, blk, "modules")[0]) if v == NONE]
            self.assertTrue(all(int(k.rsplit("_", 1)[1]) in hull for k in names))

    def test_design_fill_takes_the_indent_of_the_last_slot_line(self):
        """The fill sits after the last non-blank line of the modules block and takes the indent of the last assignment, not of the
        first line, not of a trailing comment; an empty block takes the key's indent plus a tab."""
        slots = {"medium_tank_chassis_1940": (1, 2, 3)}

        def design(name, body):
            return ["create_equipment_variant = {", '\tname = "%s"' % name, "\ttype = medium_tank_chassis_1940", "\tmodules = {"] + body + ["\t}", "}"]

        def fill(indent, numbers):
            return ["%sspecial_type_slot_%d = tank_special_none" % (indent, n) for n in numbers]

        first = "\t\t\tmain_armament_slot = tank_small_cannon_2"
        last = "\t\t    special_type_slot_1 = basket"
        old = (design("deeper first line", [first, last]) + design("comment last", [first, last, "\t\t\t\t# note"])
               + design("no special line", [first]) + design("empty", []))
        want = (design("deeper first line", [first, last] + fill("\t\t    ", (2, 3)))
                + design("comment last", [first, last, "\t\t\t\t# note"] + fill("\t\t    ", (2, 3)))
                + design("no special line", [first] + fill("\t\t\t", (1, 2, 3))) + design("empty", fill("\t\t", (1, 2, 3))))
        new, stats = S.transform_design("history/x.txt", "".join(r + "\r\n" for r in old), slots)
        self.assertEqual(new, "".join(r + "\r\n" for r in want))
        self.assertEqual((stats["designs"], stats["slots"]), (4, 10))

    def test_non_tank_blocks_untouched(self):
        slots = {"medium_tank_chassis_1940": (1, 2)}
        new, stats = S.transform_design("history/x.txt", SHIP_PLANE_FILE, slots)
        old_blocks, new_blocks = TD._variant_blocks(SHIP_PLANE_FILE), TD._variant_blocks(new)
        self.assertEqual(len(old_blocks), 3)
        self.assertEqual(len(new_blocks), 3)
        for i in (0, 1):
            self.assertEqual(new[new_blocks[i].start:new_blocks[i].end], SHIP_PLANE_FILE[old_blocks[i].start:old_blocks[i].end])
        self.assertEqual(new.count(NONE), 1)
        self.assertEqual(stats["designs"], 1)
        self.assertEqual(stats["skipped"], {"ship_hull_cruiser_1": 1, "fighter_equipment_1": 1})
        self.assertEqual(new[:SHIP_PLANE_FILE.index("Matilda")], SHIP_PLANE_FILE[:SHIP_PLANE_FILE.index("Matilda")])

    def test_design_transform_refuses_unusual_shapes(self):
        slots = {"medium_tank_chassis_1940": (1, 2)}
        with_empty = crlf("create_equipment_variant = {\n\tname = \"A\"\n\ttype = medium_tank_chassis_1940\n\tmodules = {\n"
                          "\t\tspecial_type_slot_1 = empty\n\t}\n}\n")
        with self.assertRaises(PreconditionError):
            S.transform_design("history/x.txt", with_empty, slots)
        no_modules = crlf("create_equipment_variant = {\n\tname = \"A\"\n\ttype = medium_tank_chassis_1940\n}\n")
        with self.assertRaises(PreconditionError):
            S.transform_design("history/x.txt", no_modules, slots)
        inline = crlf("create_equipment_variant = {\n\tname = \"A\"\n\ttype = medium_tank_chassis_1940\n\tmodules = { main_armament_slot = x }\n}\n")
        with self.assertRaises(PreconditionError):
            S.transform_design("history/x.txt", inline, slots)
        already = crlf("create_equipment_variant = {\n\tname = \"A\"\n\ttype = medium_tank_chassis_1940\n\tmodules = {\n"
                       "\t\tspecial_type_slot_1 = tank_special_none\n\t}\n}\n")
        with self.assertRaises(PreconditionError):
            S.transform_design("history/x.txt", already, slots)

    def test_design_fill_keeps_a_file_without_final_eol_and_a_bom(self):
        slots = {"medium_tank_chassis_1940": (1, 2)}
        body = ("create_equipment_variant = {\r\n\tname = \"A\"\r\n\ttype = medium_tank_chassis_1940\r\n\tmodules = {\r\n"
                "\t\tmain_armament_slot = x\r\n\t}\r\n}")
        text = "﻿" + body
        new, _ = S.transform_design("history/x.txt", text, slots)
        self.assertTrue(new.startswith("﻿"))
        self.assertTrue(new.endswith("}"))
        self.assertEqual(new.count("\r\n"), body.count("\r\n") + 2)
        self.assertEqual(new.count("\n"), new.count("\r\n"))

    def test_required_only_special(self):
        root, edited, created = BuiltOnce.get()
        old, new, stats = edited[S.CHASSIS]
        old, new = old.decode("utf-8", "surrogateescape"), new.decode("utf-8", "surrogateescape")
        self.assertEqual(len(stats["flipped"]), 284)
        self.assertEqual(new.count("required = yes") - old.count("required = yes"), 284)
        self.assertEqual(old.count("required = no") - new.count("required = no"), 284)
        a, b = old.splitlines(True), new.splitlines(True)
        self.assertEqual(len(a), len(b))
        changed = [(x, y) for x, y in zip(a, b) if x != y]
        self.assertEqual(len(changed), 284)
        for x, y in changed:
            self.assertEqual(x.replace("required = no", "required = yes"), y)
        tops = tc_text.all_blocks(new)
        special = flipped = 0
        for top in tops:
            for hull in tc_text.all_blocks(new, top.open + 1, top.end - 1):
                for ms in TD._children(new, hull, "module_slots"):
                    for slot in tc_text.all_blocks(new, ms.open + 1, ms.end - 1):
                        if slot.name.startswith("special_type_slot_"):
                            special += 1
                            flipped += [v for k, v, s, e in TD._assignments(new, slot) if k == "required"] == ["yes"]
        self.assertEqual((special, flipped), (284, 284))
        vanilla = tc_text.read_text(root / VANILLA)
        self.assertEqual(S.transform_chassis(VANILLA, vanilla)[0], vanilla)
        self.assertNotIn(VANILLA, edited)
        self.assertEqual(stats["flipped"][0], ["light_tank_chassis", "special_type_slot_1"])

    def test_chassis_refuses_unusual_shapes(self):
        base = crlf("equipments = {\n\ttank_a = {\n\t\tmodule_slots = {\n\t\t\tspecial_type_slot_1 = {\n\t\t\t\trequired = %s\n\t\t\t\tallowed_module_categories = {\n\t\t\t\t\tx\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n")
        new, stats = S.transform_chassis(S.CHASSIS, base % "no")
        self.assertEqual(new, base % "yes")
        self.assertEqual(stats["flipped"], [["tank_a", "special_type_slot_1"]])
        for bad in ("yes", "maybe"):
            with self.assertRaises(PreconditionError):
                S.transform_chassis(S.CHASSIS, base % bad)
        radio = crlf("equipments = {\n\ttank_a = {\n\t\tmodule_slots = inherit\n\t}\n\ttank_b = {\n\t\tmodule_slots = {\n\t\t\tradio_slot = {\n\t\t\t\trequired = no\n\t\t\t}\n\t\t}\n\t}\n}\n")
        self.assertEqual(S.transform_chassis(S.CHASSIS, radio)[0], radio)

    def test_modules_text(self):
        """compact_design holds 1.5: the value is replaced and no second line appears; a part with no line gets one; None sits inside."""
        text = mini_modules(compact_dismantle="1.5")
        new, stats = S.transform_modules(S.MODULES, text)
        top = tc_text.all_blocks(new)
        self.assertEqual([b.name for b in top], ["equipment_modules"])
        parts = {b.name: b for b in tc_text.all_blocks(new, top[0].open + 1, top[0].end - 1)}
        for key in LISTED + AUDIT:
            blk = parts[key]
            lines = re.findall(r"(?m)^[ \t]*dismantle_cost_ic[ \t]*=[ \t]*(\S+)", new[blk.start:blk.end])
            self.assertEqual(lines, ["100" if key in LISTED else "1"], key)
            ents = [c for c in tc_text.all_blocks(new, blk.open + 1, blk.end - 1) if c.name == "can_convert_from"]
            self.assertEqual(len(ents), 37, key)
        compact = new[parts["compact_design"].start:parts["compact_design"].end]
        self.assertNotIn("1.5", compact)
        self.assertEqual(stats["fee_lines"]["compact_design"], {"mode": "replaced", "old": "1.5", "new": "100"})
        self.assertEqual(stats["fee_lines"]["basket"], {"mode": "added", "old": None, "new": "100"})
        self.assertEqual(sum(1 for v in stats["fee_lines"].values() if v["mode"] == "added"), 24)
        # the new line sits right after xp_cost
        basket = new[parts["basket"].start:parts["basket"].end]
        self.assertRegex(basket, r"xp_cost = 0\r\n\t\tdismantle_cost_ic = 100\r\n\t\tcan_convert_from")
        # entries, exactly
        coax = new[parts["coaxial_autocannon"].start:parts["coaxial_autocannon"].end]
        self.assertIn("\t\tcan_convert_from = {\r\n\t\t\tmodule_category = tank_special_module\r\n\t\t\tconvert_cost_ic = 100\r\n\t\t}\r\n", coax)
        self.assertIn("\t\tcan_convert_from = {\r\n\t\t\tmodule = smoke_launchers\r\n\t\t\tconvert_cost_ic = 101\r\n\t\t}\r\n", coax)
        self.assertIn("\t\tcan_convert_from = {\r\n\t\t\tmodule = amphibious_drive_heavy\r\n\t\t\tconvert_cost_ic = 108.5\r\n\t\t}\r\n", coax)
        self.assertIn("\t\tcan_convert_from = {\r\n\t\t\tmodule = mechanical_charging\r\n\t\t\tconvert_cost_ic = 200\r\n\t\t}\r\n", coax)
        self.assertEqual(Counter(re.findall(r"module_category = (\S+)", coax)), Counter(SHARED))
        self.assertEqual(len(re.findall(r"module = ", coax)), 28)
        smoke = new[parts["smoke_launchers"].start:parts["smoke_launchers"].end]
        self.assertIn("module = external_fuel_tank\r\n\t\t\tconvert_cost_ic = 2\r\n", smoke)
        self.assertIn("module_category = tank_cupola_module\r\n\t\t\tconvert_cost_ic = 1\r\n", smoke)
        # unlisted parts and the drives are untouched
        old_parts = {b.name: b for b in tc_text.all_blocks(text, tc_text.all_blocks(text)[0].open + 1, tc_text.all_blocks(text)[0].end - 1)}
        for key in ("cupola", "stabilizer") + tuple(n for n, _ in DRIVE_PRICES):
            self.assertEqual(new[parts[key].start:parts[key].end], text[old_parts[key].start:old_parts[key].end], key)
        # None
        none = parts[NONE]
        self.assertEqual(list(parts)[-1], NONE)
        self.assertEqual(new[none.start:none.end], "tank_special_none = {\r\n\t\tabbreviation = \"none\"\r\n\t\tcategory = tank_special_module\r\n"
                         "\t\tsfx = sfx_ui_sd_module_turret\r\n\t\tadd_stats = {\r\n\t\t}\r\n\t\txp_cost = 0\r\n\t}")
        self.assertEqual(new[tc_text.line_start(new, none.start):none.start], "\t")
        self.assertEqual(stats["none_block"], new[tc_text.line_start(new, none.start):tc_text.line_end(new, none.end - 1)])
        self.assertEqual(new.count(NONE), 1)
        self.assertEqual(stats["counts"]["entries"], 925)
        # no second line when run on a text where no part has a line
        plain, _ = S.transform_modules(S.MODULES, mini_modules())
        self.assertEqual(len(re.findall(r"dismantle_cost_ic", plain)), 25 + 4)
        # eol follows the file
        lf, _ = S.transform_modules(S.MODULES, mini_modules(eol="\n"))
        self.assertNotIn("\r", lf)

    def test_modules_refuse_unusual_shapes(self):
        text = mini_modules()
        with self.assertRaises(PreconditionError):
            S.transform_modules(S.MODULES, S.transform_modules(S.MODULES, text)[0])
        with self.assertRaises(PreconditionError):
            S.transform_modules(S.MODULES, text.replace("\tbasket = {", "\tbasket_x = {", 1))
        with self.assertRaises(PreconditionError):
            S.transform_modules(S.MODULES, mini_modules(drive_prices=DRIVE_PRICES[:3]))
        twice = text.replace("\t\txp_cost = 0\r\n\t}\r\n\r\n\tcoaxial_autocannon", "\t\txp_cost = 0\r\n\t\tdismantle_cost_ic = 5\r\n\t\tdismantle_cost_ic = 6\r\n\t}\r\n\r\n\tcoaxial_autocannon", 1)
        self.assertNotEqual(twice, text)
        with self.assertRaises(PreconditionError):
            S.transform_modules(S.MODULES, twice)
        entry = text.replace("\t\txp_cost = 0\r\n\t}\r\n\r\n\tcoaxial_autocannon", "\t\txp_cost = 0\r\n\t\tcan_convert_from = {\r\n\t\t\tmodule_category = x\r\n\t\t}\r\n\t}\r\n\r\n\tcoaxial_autocannon", 1)
        with self.assertRaises(PreconditionError):
            S.transform_modules(S.MODULES, entry)
        priced = text.replace("dismantle_cost_ic = 8.5", "dismantle_cost_ic = 9", 1)
        with self.assertRaises(PreconditionError):
            S.transform_modules(S.MODULES, priced)

    def test_set_dismantle(self):
        text = crlf("equipment_modules = {\n\tpart_a = {\n\t\tcategory = c\n\t\txp_cost = 0\n\t}\n\tpart_b = {\n\t\tcategory = c\n\t\txp_cost = 0\n\t\tdismantle_cost_ic = 1.5\n\t}\n}\n")
        top = tc_text.all_blocks(text)[0]
        a, b = tc_text.all_blocks(text, top.open + 1, top.end - 1)
        self.assertEqual(S.set_dismantle(text, b, "100").count("dismantle_cost_ic"), 1)
        self.assertIn("dismantle_cost_ic = 100\r\n", S.set_dismantle(text, b, "100"))
        added = S.set_dismantle(text, a, "100")
        self.assertIn("xp_cost = 0\r\n\t\tdismantle_cost_ic = 100\r\n\t}", added)
        lines = S.exact_entry_lines("\t\t", "smoke_launchers", 101.0)
        self.assertEqual(lines, ["\t\tcan_convert_from = {", "\t\t\tmodule = smoke_launchers", "\t\t\tconvert_cost_ic = 101", "\t\t}"])

    def test_slots_from_ds(self):
        ds = {"chassis": {
            "base": {"slots": {"turret_type_slot": {}, "special_type_slot_1": {}, "special_type_slot_3": {}, "special_type_slot_2": {}}},
            "child": {"slots": {}, "module_slots_inherit": True, "parent": "base"},
            "role": {"slots": {}, "role_of": "base"},
            "grand": {"slots": {}, "module_slots_inherit": True, "parent": "child"},
            "bare": {"slots": {"turret_type_slot": {}}},
            "own": {"slots": {"special_type_slot_4": {}}, "module_slots_inherit": False, "parent": "base"},
        }}
        got = S.slots_from_ds(ds)
        self.assertEqual(got, {"base": (1, 2, 3), "child": (1, 2, 3), "role": (1, 2, 3), "grand": (1, 2, 3), "bare": (), "own": (4,)})

    def test_slots_from_ds_on_the_real_dataset(self):
        ds = helpers.pristine_ds()
        got = S.slots_from_ds(ds)
        self.assertEqual(set(got), set(ds["chassis"]))
        for name, c in ds["chassis"].items():
            self.assertEqual(got[name], tuple(sorted(int(s.rsplit("_", 1)[1]) for s in c["slots"] if s.startswith("special_type_slot_"))), name)
            if c.get("module_slots_inherit") and c.get("parent") in got:
                self.assertEqual(got[name], got[c["parent"]], name)
            if c.get("role_of"):
                self.assertEqual(got[name], got[c["role_of"]], name)
        self.assertEqual(sum(1 for c in got.values() if c), sum(1 for c in ds["chassis"].values() if any(s.startswith("special_type_slot_") for s in c["slots"])))

    def test_slots_by_type_runs_the_dataset_builder_only_without_ds(self):
        ds = {"chassis": {"base": {"slots": {"special_type_slot_1": {}}}}}
        with mock.patch.object(tc_dataset, "build", side_effect=AssertionError("no build with ds")):
            self.assertEqual(S.slots_by_type(Path("x"), ds), {"base": (1,)})


class TestAi(Base):
    AI_TEXT = crlf("""# AI tank design for testing

ENG_heavy_tanks = {
	category = land

	improved_heavy_tank_default = { #Churchill IV
		priority = {
			factor = 100
		}

		target_variant = {
			match_value = 2000
			type = heavy_tank_chassis_1942_b
			modules = {
				main_armament_slot = tank_small_cannon_2
				special_type_slot_1 = tank_radio_2
				special_type_slot_2 = basket
				special_type_slot_3 = secondary_cannon_support_cannon

			}
			upgrades = {
				tank_nsb_engine_upgrade = 5
			}
		}

		allowed_modules = {
			tank_small_cannon_2
			basket
			secondary_cannon_support_cannon
		}
	}

	basic_heavy_tank_default = { #Matilda
		target_variant = {
			type = heavy_tank_chassis_1939
			modules = {
				special_type_slot_1 = tank_radio_1
				special_type_slot_2 = early_cupola
			}
		}

		allowed_modules = {
			early_cupola
		}
	}
}
""")
    SLOTS = {"heavy_tank_chassis_1942_b": (1, 2, 3, 4, 5), "heavy_tank_chassis_1939": (1, 2, 3, 4)}
    FIXES = {("improved_heavy_tank_default", "special_type_slot_3"): "secondary_cannon_support_cannon_big"}

    def test_ai_transform_exact(self):
        new, stats = S.transform_ai(ENG, self.AI_TEXT, self.SLOTS, self.FIXES)
        want = self.AI_TEXT
        want = want.replace("\t\t\t\tspecial_type_slot_1 = tank_radio_2\r\n", "\t\t\t\tradio_slot = tank_radio_2\r\n")
        want = want.replace("special_type_slot_3 = secondary_cannon_support_cannon\r\n\r\n",
                            "special_type_slot_3 = secondary_cannon_support_cannon_big\r\n"
                            "\t\t\t\tspecial_type_slot_1 = tank_special_none\r\n\t\t\t\tspecial_type_slot_4 = tank_special_none\r\n"
                            "\t\t\t\tspecial_type_slot_5 = tank_special_none\r\n\r\n")
        want = want.replace("\t\t\tsecondary_cannon_support_cannon\r\n\t\t}", "\t\t\tsecondary_cannon_support_cannon\r\n\t\t\ttank_special_none\r\n\t\t}")
        want = want.replace("\t\t\t\tspecial_type_slot_1 = tank_radio_1\r\n", "\t\t\t\tradio_slot = tank_radio_1\r\n")
        want = want.replace("\t\t\t\tspecial_type_slot_2 = early_cupola\r\n",
                            "\t\t\t\tspecial_type_slot_2 = early_cupola\r\n\t\t\t\tspecial_type_slot_1 = tank_special_none\r\n"
                            "\t\t\t\tspecial_type_slot_3 = tank_special_none\r\n\t\t\t\tspecial_type_slot_4 = tank_special_none\r\n")
        want = want.replace("\t\t\tearly_cupola\r\n\t\t}", "\t\t\tearly_cupola\r\n\t\t\ttank_special_none\r\n\t\t}")
        self.assertEqual(new, want)
        self.assertEqual((stats["templates"], stats["radios"], stats["none_lines"], stats["allowed"], stats["fixes"]), (2, 2, 6, 2, 1))
        first = stats["edits"][0]
        self.assertEqual(first["template"], "ENG_heavy_tanks/improved_heavy_tank_default")
        self.assertEqual(first["radio"], {"slot": "special_type_slot_1", "part": "tank_radio_2",
                                          "old_line": "\t\t\t\tspecial_type_slot_1 = tank_radio_2"})
        self.assertEqual(first["none"], ["special_type_slot_1", "special_type_slot_4", "special_type_slot_5"])
        self.assertEqual(first["fix"], {"slot": "special_type_slot_3", "old": "secondary_cannon_support_cannon",
                                        "new": "secondary_cannon_support_cannon_big"})
        # and back
        self.assertEqual(S.reverse_text(ENG, new, stats), self.AI_TEXT)

    def test_ai_none_joins_every_allowed_modules_block_of_a_template(self):
        """A template with two allowed_modules blocks: both gain None, the count names both, and undo takes both out."""
        tail = "\t\t\tsecondary_cannon_support_cannon\r\n\t\t}\r\n\t}\r\n"
        self.assertEqual(self.AI_TEXT.count(tail), 1)
        two = self.AI_TEXT.replace(tail, "\t\t\tsecondary_cannon_support_cannon\r\n\t\t}\r\n\r\n\t\tallowed_modules = {\r\n"
                                         "\t\t\ttank_small_cannon_2\r\n\t\t}\r\n\t}\r\n")
        new, stats = S.transform_ai(ENG, two, self.SLOTS, self.FIXES)
        first, second = TD._ai_sites(new)
        self.assertEqual([new[b.start:b.end] for b in first.allowed], [
            "allowed_modules = {\r\n\t\t\ttank_small_cannon_2\r\n\t\t\tbasket\r\n\t\t\tsecondary_cannon_support_cannon\r\n\t\t\ttank_special_none\r\n\t\t}",
            "allowed_modules = {\r\n\t\t\ttank_small_cannon_2\r\n\t\t\ttank_special_none\r\n\t\t}"])
        self.assertEqual([new[b.start:b.end] for b in second.allowed], ["allowed_modules = {\r\n\t\t\tearly_cupola\r\n\t\t\ttank_special_none\r\n\t\t}"])
        self.assertEqual(new.count("\t\t\ttank_special_none\r\n\t\t}"), 3)
        self.assertEqual(stats["allowed"], 3)
        self.assertEqual([row["allowed"] for row in stats["edits"]], [2, 1])
        self.assertEqual(S.reverse_text(ENG, new, stats), two)

    def test_ai_refuses_a_fix_that_names_no_part_to_replace(self):
        """AI_FIX_FROM holds the part each fix replaces; a fix without an entry there would be dropped without a word."""
        fixes = {("improved_heavy_tank_default", "special_type_slot_2"): "cupola"}
        with self.assertRaises(PreconditionError) as ctx:
            S.transform_ai(ENG, self.AI_TEXT, self.SLOTS, fixes)
        self.assertIn("improved_heavy_tank_default", str(ctx.exception))
        self.assertIn("special_type_slot_2", str(ctx.exception))
        with self.assertRaises(PreconditionError):
            S.transform_ai(ENG, self.AI_TEXT, self.SLOTS, {**self.FIXES, **fixes})
        self.assertEqual(S.transform_ai(ENG, self.AI_TEXT, self.SLOTS, self.FIXES)[1]["fixes"], 1)
        self.assertEqual(S.transform_ai(ENG, self.AI_TEXT, self.SLOTS, {})[1]["fixes"], 0)

    def test_ai_fix_applies_only_to_the_known_illegal_part(self):
        text = self.AI_TEXT.replace("special_type_slot_3 = secondary_cannon_support_cannon\r\n", "special_type_slot_3 = cupola\r\n")
        new, stats = S.transform_ai(ENG, text, self.SLOTS, self.FIXES)
        self.assertEqual(stats["fixes"], 0)
        self.assertIn("special_type_slot_3 = cupola", new)
        self.assertNotIn("_big", new)

    def test_ai_refuses_unusual_shapes(self):
        with self.assertRaises(PreconditionError):
            S.transform_ai(ENG, self.AI_TEXT, {"heavy_tank_chassis_1942_b": (1, 2, 3)}, {})
        with self.assertRaises(PreconditionError):
            S.transform_ai(ENG, S.transform_ai(ENG, self.AI_TEXT, self.SLOTS, {})[0], self.SLOTS, {})
        twice = self.AI_TEXT.replace("\t\t\t\tspecial_type_slot_2 = basket\r\n", "\t\t\t\tspecial_type_slot_2 = basket\r\n\t\t\t\tradio_slot = tank_radio_1\r\n", 1)
        with self.assertRaises(PreconditionError):
            S.transform_ai(ENG, twice, self.SLOTS, {})
        dup = self.AI_TEXT.replace("basic_heavy_tank_default = {", "improved_heavy_tank_default = {", 1)
        with self.assertRaises(PreconditionError):
            S.transform_ai(ENG, dup, self.SLOTS, {})

    def test_ai_table_on_the_snapshot(self):
        """With the dataset, each template gets a legality row; only the ENG heavy tank holds an illegal part, and its fix is the nearest legal part."""
        root = Fixture.get()
        edited, created = S.build(root, self.slots, helpers.pristine_ds())
        rows = [r for rel in AI_FILES for r in edited[rel][2]["table"]]
        self.assertEqual(len(rows), 21)
        self.assertEqual([r["unhandled"] for r in rows if r["unhandled"]], [])
        illegal = [(r["template"], i["slot"], i["part"], i["nearest"], i["mended_by_fix"], i["fix_matches_nearest"])
                   for r in rows for i in r["illegal"]]
        self.assertEqual(illegal, [("ENG_heavy_tanks/improved_heavy_tank_default", "special_type_slot_3", "secondary_cannon_support_cannon",
                                    "secondary_cannon_support_cannon_big", True, True)])
        self.assertEqual(sum(len(r["none"]) for r in rows), 44)
        self.assertTrue(all(r["radio"] for r in rows))

    def test_an_illegal_part_without_a_fix_stops_the_build(self):
        root = Fixture.get()
        with mock.patch.object(S, "AI_FIXES", {}):
            with self.assertRaises(PreconditionError) as ctx:
                S.build(root, self.slots, helpers.pristine_ds())
        self.assertIn("improved_heavy_tank_default", str(ctx.exception))
        self.assertIn("special_type_slot_3", str(ctx.exception))

    def test_ai_counts_on_the_snapshot(self):
        root, edited, created = BuiltOnce.get()
        ds = helpers.pristine_ds()
        total = Counter()
        for rel in AI_FILES:
            st = edited[rel][2]
            total.update({k: st[k] for k in ("templates", "radios", "none_lines", "allowed", "fixes")})
        ai = [d for d in ds["designs"] if d["source"] == "ai_equipment"]
        want_none = 0
        for d in ai:
            hull = [s for s in ds["chassis"][d["type"]]["slots"] if s.startswith("special_type_slot_")]
            named = [s for s in hull if d["modules"].get(s) and not str(d["modules"][s]).startswith("tank_radio")]
            want_none += len(hull) - len(named)
        self.assertEqual(total["templates"], len(ai))
        self.assertEqual(total["radios"], sum(1 for d in ai if any(str(v).startswith("tank_radio") for v in d["modules"].values())))
        self.assertEqual(total["none_lines"], want_none)
        self.assertEqual(total["allowed"], len(ai))
        self.assertEqual(total["fixes"], 1)
        for k, want in (("templates", 21), ("radios", 21), ("none_lines", 44), ("fixes", 1)):
            self.assertEqual(total[k], want, "plan figure %s" % k)
        for rel in AI_FILES:
            self.assertIn(rel, edited)


class TestCounts(Base):
    def derived(self, ds):
        """Designs, slots and files that the dataset says have an empty special slot, in the four scan roots."""
        designs = slots = 0
        files = set()
        classes = Counter()
        for d in ds["designs"]:
            if d["source"] == "ai_equipment":
                continue
            c = ds["chassis"].get(d["type"])
            if c is None:
                continue
            hull = [s for s in c["slots"] if s.startswith("special_type_slot_")]
            empty = [s for s in hull if not d["modules"].get(s) or d["modules"][s] == "empty"]
            if empty:
                designs += 1
                slots += len(empty)
                files.add(d["file"])
                if c.get("role_of"):
                    classes["role copy of inherit hull" if ds["chassis"][c["role_of"]].get("module_slots_inherit") else "role copy of block hull"] += 1
                elif c.get("module_slots_inherit"):
                    classes["inherit hull"] += 1
        return designs, slots, files, classes

    def test_counts(self):
        root, edited, created = BuiltOnce.get()
        ds = helpers.pristine_ds()
        designs, slots, files, classes = self.derived(ds)
        got_designs = got_slots = 0
        got_files = set()
        for rel, (old, new, st) in edited.items():
            if "designs" in st:
                got_designs += st["designs"]
                got_slots += st["slots"]
                got_files.add(rel)
        self.assertEqual((got_designs, got_slots), (designs, slots))
        self.assertEqual(got_files, files)
        self.assertLessEqual(edited[S.MODULES][2]["counts"]["entries"], 925)
        self.assertEqual(edited[S.MODULES][2]["counts"]["fee parts"], 25)
        self.assertEqual(len(edited[S.CHASSIS][2]["flipped"]), 284)
        self.assertEqual(sorted(created), sorted([S.NEW_LOC, S.NEW_GFX]))
        self.assertEqual(sum(classes.values()), PLAN_FIGURES["inherit and role"], classes)
        self.assertEqual((designs, slots, len(files)), (PLAN_FIGURES["designs"], PLAN_FIGURES["slots"], PLAN_FIGURES["files"]))

    @unittest.skipUnless(os.environ.get("TC_TEST_LIVE") == "1", "set TC_TEST_LIVE=1 to read the live mod tree (read only, slow)")
    def test_counts_on_the_live_tree(self):
        live = Path(S.tc_paths.MOD_ROOT)
        out = Path(tempfile.mkdtemp(prefix="tc_special_live_"))
        self.addCleanup(shutil.rmtree, str(out), True)
        tc_dataset.build(live, out / "live.json")
        ds = tc_dataset.load(out / "live.json")
        designs, slots, files, classes = self.derived(ds)
        edited, created = S.build(live, S.slots_from_ds(ds))
        got = [(st["designs"], st["slots"]) for rel, (o, n, st) in edited.items() if "designs" in st]
        self.assertEqual((sum(a for a, _ in got), sum(b for _, b in got), len(got)), (designs, slots, len(files)))
        ai = [st for rel, (o, n, st) in edited.items() if "templates" in st]
        self.assertEqual(sum(st["templates"] for st in ai), 21)
        self.assertLessEqual(edited[S.MODULES][2]["counts"]["entries"], 925)
        self.assertEqual(sum(classes.values()), LIVE_INHERIT_AND_ROLE, classes)

    def test_inherit_and_role_copies_filled(self):
        """The designs on inherit hulls and role copies get fills (42 on the plan's figures)."""
        root, edited, created = BuiltOnce.get()
        ds = helpers.pristine_ds()
        _, _, _, classes = self.derived(ds)
        total = sum(classes.values())
        self.assertGreater(classes["inherit hull"], 0)
        self.assertGreater(classes["role copy of inherit hull"], 0)
        self.assertGreater(classes["role copy of block hull"], 0)
        filled = 0
        for rel, (old, new, st) in edited.items():
            if "designs" not in st:
                continue
            old_t, new_t = old.decode("utf-8", "surrogateescape"), new.decode("utf-8", "surrogateescape")
            for ob, nb in zip(TD._variant_blocks(old_t), TD._variant_blocks(new_t)):
                ty = TD._last_value(TD._assignments(new_t, nb), "type")
                c = ds["chassis"].get(ty)
                if c is None or not (c.get("module_slots_inherit") or c.get("role_of")):
                    continue
                if new_t[nb.start:nb.end].count(NONE) > old_t[ob.start:ob.end].count(NONE):
                    hull = [s for s in c["slots"] if s.startswith("special_type_slot_")]
                    names = {k for k, v, s, e in TD._assignments(new_t, TD._children(new_t, nb, "modules")[-1])}
                    self.assertTrue(set(hull) <= names, (rel, ty))
                    filled += 1
        self.assertEqual(filled, total)
        self.assertEqual(total, PLAN_FIGURES["inherit and role"])

    def test_slow_slots_by_type_on_the_snapshot(self):
        """The one slow test: the dataset builder in its own process gives the same slots as the cached pristine dataset."""
        got = S.slots_by_type(helpers.pristine_root())
        self.assertEqual(got, S.slots_from_ds(helpers.pristine_ds()))


class TestFiles(Base):
    def test_none_loc_bytes(self):
        data = S.none_loc()
        self.assertEqual(data, b"\xef\xbb\xbfl_english:\r\n tank_special_none:0 \"None\"\r\n")
        self.assertTrue(data.startswith(b"\xef\xbb\xbfl_english:\r\n"))
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))
        self.assertEqual(data.count(b"\r\n"), 2)
        self.assertEqual(len(re.findall(rb"(?m)^ \S+:\d+ \"", data)), 1)

    def test_none_gfx_bytes(self):
        data = S.none_gfx()
        self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))
        text = data.decode("utf-8")
        self.assertEqual(re.findall(r'name = "([^"]+)"', text), ["GFX_EMI_tank_special_none"])
        self.assertEqual(re.findall(r'textureFile = "([^"]+)"', text), ["gfx/interface/equipmentdesigner/module_slot_icon_empty.dds"])
        self.assertTrue(text.startswith("spriteTypes = {\r\n"))
        self.assertTrue(text.endswith("}\r\n"))
        self.assertEqual(text.count("\t\tlegacy_lazy_load = no\r\n"), 1)
        self.assertEqual(data, b"spriteTypes = {\r\n\r\n\tspriteType = {\r\n\t\tname = \"GFX_EMI_tank_special_none\"\r\n"
                               b"\t\ttextureFile = \"gfx/interface/equipmentdesigner/module_slot_icon_empty.dds\"\r\n"
                               b"\t\tlegacy_lazy_load = no\r\n\t}\r\n}\r\n")
        self.assertEqual(len(data), 184)

    def test_bytes_outside_edits(self):
        """Line ends, BOM and all other bytes stay."""
        root, edited, created = BuiltOnce.get()
        allowed_modules = re.compile(
            r"^[ \t]*(dismantle_cost_ic = [\d.]+|can_convert_from = \{|module_category = \w+|module = \w+|convert_cost_ic = [\d.]+|\}"
            r"|tank_special_none = \{|abbreviation = \"none\"|category = tank_special_module|sfx = sfx_ui_sd_module_turret"
            r"|add_stats = \{|xp_cost = 0)[ \t]*\r\n$")
        for rel, (old, new, st) in edited.items():
            self.assertEqual(old.startswith(b"\xef\xbb\xbf"), new.startswith(b"\xef\xbb\xbf"), rel)
            self.assertEqual(old.count(b"\n") - old.count(b"\r\n"), new.count(b"\n") - new.count(b"\r\n"), rel)
            self.assertEqual(old.count(b"\r") - old.count(b"\r\n"), new.count(b"\r") - new.count(b"\r\n"), rel)
            old_text = old.decode("utf-8", "surrogateescape")
            a, b = old_text.splitlines(True), new.decode("utf-8", "surrogateescape").splitlines(True)
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                if tag == "equal":
                    continue
                for line in b[j1:j2]:
                    self.assertTrue(line.endswith("\r\n"), (rel, line))
                if rel == S.MODULES:
                    self.assertEqual(tag, "insert", rel)
                    for line in b[j1:j2]:
                        self.assertRegex(line, allowed_modules)
                elif rel == S.CHASSIS:
                    self.assertEqual(tag, "replace", rel)
                    for x, y in zip(a[i1:i2], b[j1:j2]):
                        self.assertEqual(x.replace("required = no", "required = yes"), y)
                elif rel in AI_FILES:
                    self.assertIn(tag, ("insert", "replace"), rel)
                    for line in a[i1:i2]:
                        self.assertRegex(line, r"^[ \t]*(special_type_slot_\d+ = (tank_radio_\d|secondary_cannon_support_cannon)|)[ \t]*\r\n$")
                    for line in b[j1:j2]:
                        self.assertRegex(line, r"^[ \t]*(radio_slot = tank_radio_\d|special_type_slot_\d+ = (tank_special_none|secondary_cannon_support_cannon_big)|tank_special_none)[ \t]*\r\n$")
                else:
                    self.assertEqual(tag, "insert", rel)
                    want = fill_indent(old_text, sum(len(x) for x in a[:i1]))
                    for line in b[j1:j2]:
                        self.assertRegex(line, r"^[ \t]*special_type_slot_\d+ = tank_special_none[ \t]*\r\n$")
                        self.assertEqual(re.match(r"[ \t]*", line).group(0), want, (rel, line))
        self.assertEqual(sorted(edited), sorted(set(edited)))

    def test_build_refuses_its_own_output(self):
        root, edited, created = BuiltOnce.get()
        rel = next(r for r in edited if "designs" in edited[r][2])
        slots = Fixture.slots
        with self.assertRaises(PreconditionError):
            S.transform_modules(S.MODULES, edited[S.MODULES][1].decode("utf-8", "surrogateescape"))
        with self.assertRaises(PreconditionError):
            S.transform_chassis(S.CHASSIS, edited[S.CHASSIS][1].decode("utf-8", "surrogateescape"))
        with self.assertRaises(PreconditionError):
            S.transform_design(rel, edited[rel][1].decode("utf-8", "surrogateescape"), slots)
        with self.assertRaises(PreconditionError):
            S.transform_ai(ENG, edited[ENG][1].decode("utf-8", "surrogateescape"), slots, S.AI_FIXES)

    def test_build_refuses_a_tree_that_holds_the_layer(self):
        root, record = self.new_tree()
        S.apply(root, record, slots=self.slots)
        shutil.rmtree(str(record))
        (root / S.NEW_LOC).unlink()
        (root / S.NEW_GFX).unlink()
        with self.assertRaises(PreconditionError):
            S.build(root, self.slots)

    def test_build_refuses_an_unknown_tank_hull(self):
        root, record = self.new_tree()
        rel, _ = first_design_file(root, self.slots, 1)
        text = tc_text.read_text(root / rel)
        ty = TD._last_value(TD._assignments(text, TD._variant_blocks(text)[0]), "type")
        slots = {k: v for k, v in self.slots.items() if k != ty}
        with self.assertRaises(PreconditionError) as ctx:
            S.build(root, slots)
        self.assertIn(ty, str(ctx.exception))

    def test_build_does_not_touch_the_tree(self):
        root, record = self.new_tree()
        before = snapshot(root)
        S.build(root, self.slots)
        self.assertEqual(snapshot(root), before)


class TestAfterLayer(Base):
    @classmethod
    def tearDownClass(cls):
        tearDownAfterLayer()
        AfterLayer.value = None

    def test_after_layer_dataset_builds(self):
        root, record, ds, parent = AfterLayer.get()
        mod = ds["modules"][NONE]
        self.assertEqual(mod["category"], "tank_special_module")
        self.assertEqual(mod["add_stats"], {})
        for d in ds["designs"]:
            self.assertFalse([p for p in d["problems"] if "unknown module" in p or NONE in p and "not allowed" in p], (d["file"], d["name"], d["problems"]))
        for key in LISTED + AUDIT:
            self.assertEqual(len(ds["modules"][key]["can_convert_from"]), 37, key)
            self.assertEqual(ds["modules"][key]["dismantle_cost_ic"], 100 if key in LISTED else 1, key)
        before = helpers.pristine_ds()
        inheriting = 0
        for name, c in ds["chassis"].items():
            origin = c
            for _ in range(50):
                nxt = origin.get("parent") or origin.get("archetype")
                if not origin.get("module_slots_inherit") or nxt not in ds["chassis"] or nxt == origin["name"]:
                    break
                origin = ds["chassis"][nxt]
            flipped = origin["file"].endswith("/tank_chassis.txt")
            for s, info in c["slots"].items():
                if s.startswith("special_type_slot_"):
                    self.assertEqual(info["required"], flipped or before["chassis"][name]["slots"][s]["required"], (name, s))
                    inheriting += flipped and not c["file"].endswith("/tank_chassis.txt")
        self.assertGreater(inheriting, 0)
        premade = [d for d in ds["designs"] if d["source"] != "ai_equipment"]
        self.assertFalse([d for d in premade if any("required slot special_type_slot" in p for p in d["problems"])])
        ai = [d for d in ds["designs"] if d["source"] == "ai_equipment"]
        self.assertEqual(len(ai), 21)
        for d in ai:
            self.assertFalse([p for p in d["problems"] if "special_type_slot" in p or "radio" in p], (d["name"], d["problems"]))
            self.assertIn("radio_slot", d["modules"])

    def test_invalid_designs_still_filled(self):
        """Designs that are invalid for other reasons get fills and keep their other faults."""
        root, record, after, parent = AfterLayer.get()
        before = helpers.pristine_ds()
        self.assertEqual(len(before["designs"]), len(after["designs"]))
        count = 0
        for b, a in zip(before["designs"], after["designs"]):
            self.assertEqual((b["source"], b["file"], b["name"]), (a["source"], a["file"], a["name"]))
            if b["source"] == "ai_equipment":
                continue
            c = before["chassis"][b["type"]]
            hull = [s for s in c["slots"] if s.startswith("special_type_slot_")]
            empty = [s for s in hull if not b["modules"].get(s)]
            if empty and b["problems"]:
                count += 1
                self.assertEqual(a["problems"], b["problems"], (b["file"], b["name"]))
                for s in empty:
                    self.assertEqual(a["modules"].get(s), NONE, (b["file"], b["name"], s))
        self.assertEqual(count, 12)

    def test_new_build_price_and_resources_unchanged(self):
        root, record, after, parent = AfterLayer.get()
        before = helpers.pristine_ds()
        for b, a in zip(before["designs"], after["designs"]):
            if b["source"] == "ai_equipment":
                continue
            self.assertEqual(b["stats"], a["stats"], (b["file"], b["name"]))
            self.assertEqual(b["resources"], a["resources"], (b["file"], b["name"]))


if __name__ == "__main__":
    unittest.main()
