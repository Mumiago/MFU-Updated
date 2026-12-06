"""Task 10 tests: calc/from_files.py and the static checker tc_check.

Every tree is a temp copy named MFU-Updated (helpers.tmp_root) of the pristine snapshot, applied with a temp backup
folder; every write goes there. The snapshot, BACKUP_ROOT/baseline.json and the live ENG_organization.txt are only
read. dataset/pristine.json is read, and rebuilt by helpers.pristine_ds_path only when it is older than the snapshot
or a calc/*.py file. Each applied tree is made once per test run (Applied.get). The calculator runs for real on each
clean applied tree; a test that changes a file reuses that tree's calculator result, because checks 4 to 6 are not
under test there. Rows 4, 5, 7 and 11 are also called on a stand-in context."""
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_apply  # noqa: E402
import tc_check  # noqa: E402
import tc_dataset  # noqa: E402
import tc_model  # noqa: E402
import tc_modules  # noqa: E402
import tc_paths  # noqa: E402
import tc_text  # noqa: E402

SHARES = (35, 37, 36, 40, 35, 39, 41, 40, 44, 39, 34, 36, 38)
FIVE_ROLES = ("anti_tank", "artillery", "rocket", "anti_air", "flame")
MODULES = tc_paths.MODULE_FILES[0]
CHASSIS = tc_paths.CHASSIS_FILE
GFX = tc_paths.GFX_FILES["main"]
ENG = tc_check.NAMED_FILES[0]
ITA = "history/countries/ITA - Italy.txt"
GER = "history/countries/GER - Germany.txt"
CRUSADER = "Crusader>casemate HV2"
ENG_AI = "common/ai_equipment/ENG_tank.txt"
USA_AI = "common/ai_equipment/USA_tank.txt"
NSB = "common/technologies/NSB_armor.txt"
TANKMOD = "common/technologies/Tank_modules.txt"
LOC = tc_paths.LOC_FILE
EQUALITY = "dataset equality (rows 2, 5, 6 use a valid baseline)"
OUT_OF_SCOPE = ("heavy_tank_chassis_0", "heavy_tank_chassis_2", "heavy_tank_chassis_3", "modern_tank_chassis_1")
REAL_RUN_CALC = tc_dataset.run_calc
_CALC = {}
_BASELINE = {}


def cached_calc(script, ds_path):
    """tc_dataset.run_calc, run once per script and dataset content."""
    key = (script, hashlib.sha256(Path(ds_path).read_bytes()).hexdigest())
    if key not in _CALC:
        _CALC[key] = REAL_RUN_CALC(script, ds_path)
    return _CALC[key]


def baseline():
    """The baseline of the pristine dataset, from calc/baseline.py (once per test run)."""
    if not _BASELINE:
        _BASELINE.update(REAL_RUN_CALC("baseline", helpers.pristine_ds_path()))
    return dict(_BASELINE)


def copy_snapshot(root):
    """SOURCE_DIRS, ASSET_FILES and TITLE_SOURCE_FILE from the snapshot, and ENG_organization.txt from the live mod
    (not in the snapshot), into root."""
    src = helpers.pristine_root()
    for d in tc_paths.SOURCE_DIRS:
        shutil.copytree(str(src / d), str(root / d))
    for rel in tc_paths.ASSET_FILES + (tc_paths.TITLE_SOURCE_FILE,):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(src / rel), str(root / rel))
    eng = tc_paths.MOD_ROOT / ENG
    if not eng.is_file():
        raise unittest.SkipTest("not found where I looked: %s" % eng)
    (root / ENG).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(str(eng), str(root / ENG))


class Applied:
    """An applied snapshot copy for one gun mode: its tree, backup folder (apply stores dataset_before.json as a byte
    copy of dataset/pristine.json, as the snapshot copy is unmodified), after dataset, baseline file and calculator
    result."""
    made = {}

    @classmethod
    def get(cls, guns):
        if guns not in cls.made:
            cls.made[guns] = cls(guns)
        return cls.made[guns]

    def __init__(self, guns):
        self.guns = guns
        self.root = helpers.tmp_root(types.SimpleNamespace(addCleanup=unittest.addModuleCleanup))
        self.backup = self.root.parent / "backup"
        copy_snapshot(self.root)
        pristine = helpers.pristine_ds_path()
        ds = tc_dataset.load(pristine)
        tc_apply.apply(self.root, self.backup, tc_apply.build_changes(self.root, ds, guns=guns), dataset=pristine)
        self.after = tc_dataset.build(self.root, self.root.parent / "after.json")
        self.calc = cached_calc("from_files", self.after)
        self.baseline = self.root.parent / "baseline.json"
        self.baseline.write_text(json.dumps(baseline()), encoding="utf-8")
        self._rows = None

    def rows(self):
        """run_checks on the clean tree, once."""
        if self._rows is None:
            with mock.patch.object(tc_dataset, "run_calc", side_effect=cached_calc):
                self._rows = tc_check.run_checks(self.root, self.backup, self.baseline,
                                                 after_out=self.root.parent / "after_check.json")
        return self._rows


def by_name(rows):
    return {r.name: r for r in rows}


# ------------------------------------------------------------------ text edits for the changed copies
def replace_once(old, new):
    def edit(text):
        if text.count(old) != 1:
            raise AssertionError("%r found %d times, expected once" % (old, text.count(old)))
        return text.replace(old, new)
    return edit


def replace_first(old, new):
    def edit(text):
        if old not in text:
            raise AssertionError("%r not found" % old)
        return text.replace(old, new, 1)
    return edit


def _block(text, name):
    blk = tc_text.find_block(text, name)
    if blk is None:
        raise AssertionError("no block %s" % name)
    return blk


def in_block(name, pattern, new):
    """Replace the one match of the regex pattern inside block name."""
    def edit(text):
        blk = _block(text, name)
        hits = list(re.finditer(pattern, text[blk.open:blk.end]))
        if len(hits) != 1:
            raise AssertionError("%r found %d times in %s, expected once" % (pattern, len(hits), name))
        s, e = blk.open + hits[0].start(), blk.open + hits[0].end()
        return text[:s] + new + text[e:]
    return edit


def drop_child(name, child):
    """Remove the whole lines of the first `child = { ... }` block inside block name."""
    def edit(text):
        blk = _block(text, name)
        kids = [b for b in tc_text.all_blocks(text, blk.open + 1, blk.end - 1) if b.name == child]
        if not kids:
            raise AssertionError("no %s block in %s" % (child, name))
        start, end = tc_text.line_start(text, kids[0].start), tc_text.line_end(text, kids[0].end - 1)
        return text[:start] + text[end:]
    return edit


def first_in_block(name, old, new):
    """Replace the first old inside block name."""
    def edit(text):
        blk = _block(text, name)
        i = text.find(old, blk.open, blk.end)
        if i < 0:
            raise AssertionError("%r not in %s" % (old, name))
        return text[:i] + new + text[i + len(old):]
    return edit


def add_line_after_key(name, line):
    """Insert line (with CRLF) after the line that opens block name."""
    def edit(text):
        pos = tc_text.line_end(text, _block(text, name).open)
        return text[:pos] + line + "\r\n" + text[pos:]
    return edit


def drop_word_in_child(name, child, word):
    """Remove the line holding word inside the first `child = { ... }` block of block name."""
    def edit(text):
        blk = _block(text, name)
        kids = [b for b in tc_text.all_blocks(text, blk.open + 1, blk.end - 1) if b.name == child]
        if not kids:
            raise AssertionError("no %s block in %s" % (child, name))
        m = re.search(r"(?<!\w)%s(?!\w)" % re.escape(word), text[kids[0].open:kids[0].end])
        if m is None:
            raise AssertionError("%s not in the %s block of %s" % (word, child, name))
        pos = kids[0].open + m.start()
        return text[:tc_text.line_start(text, pos)] + text[tc_text.line_end(text, pos):]
    return edit


class _Changed(unittest.TestCase):
    """Helpers for the tests that change one file of an applied copy and run the checker on it."""

    def changed(self, edits, guns=True):
        """A copy of the applied tree and its backup folder with each (rel, edit) applied to the file's text."""
        src = Applied.get(guns)
        root = helpers.tmp_root(self)
        shutil.copytree(str(src.root), str(root), dirs_exist_ok=True)
        backup = root.parent / "backup"
        shutil.copytree(str(src.backup), str(backup))
        for rel, edit in edits:
            path = root / rel
            text = tc_text.read_text(path)
            new = edit(text)
            self.assertNotEqual(new, text)
            tc_text.write_text(path, new)
        return root, backup

    def restamp(self, root, backup, rel):
        """Set the manifest's after hash of rel to the file's current bytes, so a test edit looks like a tool write."""
        path = backup / tc_apply.MANIFEST
        manifest = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn(rel, manifest["files"])
        manifest["files"][rel]["after"] = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        path.write_text(json.dumps(manifest), encoding="utf-8")

    def checks(self, root, backup, guns=True):
        """run_checks on root, with calc/from_files.py replaced by the clean tree's result."""
        src = Applied.get(guns)

        def calc(script, _ds):
            if script != "from_files":
                raise AssertionError("unexpected calculator script %s" % script)
            return src.calc
        with mock.patch.object(tc_dataset, "run_calc", side_effect=calc):
            return by_name(tc_check.run_checks(root, backup, src.baseline, after_out=root.parent / "after.json"))

    def assertFails(self, rows, name, *words):
        self.assertFalse(rows[name].ok, rows[name].detail)
        for w in words:
            self.assertIn(w, rows[name].detail)


# ------------------------------------------------------------------ calc/from_files.py
class TestFromFiles(unittest.TestCase):
    def test_from_files_matches_design_table(self):
        calc = Applied.get(True).calc
        self.assertEqual(sorted(calc), ["classes", "new_build_ic", "shares", "worst"])
        self.assertEqual(tuple(int(pct + 0.5) for _, pct in calc["shares"]), SHARES)
        self.assertTrue(calc["worst"])
        self.assertEqual([r for r in calc["worst"] if r[0] > 1e-9], [])
        self.assertEqual(len(calc["new_build_ic"]), 13)

    def test_from_files_searches_five_roles(self):
        folder = helpers.tmp_root(self).parent
        head = "import json, os, sys\nsys.path.insert(0, %r)\n" % str(tc_dataset.CALC_DIR)
        probes = {
            "set": head + "import from_files\nTH, G = from_files._search()\n"
                          "print(json.dumps([list(TH.TGT), list(from_files.TARGET_ROLES)]))\n",
            "late": head + "import threat\nimport from_files\nfrom_files._search()\n",
        }
        env = tc_dataset._child_env(TC_DATASET=str(helpers.pristine_ds_path()), THREAT_TGT="anti_tank")
        out = {}
        for name, body in probes.items():
            script = folder / ("probe_%s.py" % name)
            script.write_text(body, encoding="utf-8")
            out[name] = subprocess.run([sys.executable, "-B", str(script)], capture_output=True, env=env)
        self.assertEqual(out["set"].returncode, 0, out["set"].stderr.decode("utf-8", "replace")[-2000:])
        self.assertEqual(json.loads(out["set"].stdout.decode("utf-8")), [list(FIVE_ROLES)] * 2)
        self.assertNotEqual(out["late"].returncode, 0)
        self.assertIn("AssertionError", out["late"].stderr.decode("utf-8", "replace"))

    def test_stack_class_not_positive(self):
        stack = Applied.get(True).calc["classes"]["STACK"]
        if stack is not None:
            self.assertLessEqual(stack[0], 1e-9, stack)


# ------------------------------------------------------------------ the checker
class TestCheckerClean(unittest.TestCase):
    def test_checker_passes_on_clean_copy(self):
        rows = Applied.get(True).rows()
        self.assertEqual([r.name for r in rows], [name for name, _ in tc_check.CHECKS])
        self.assertEqual([(r.name, r.detail) for r in rows if not r.ok], [])
        rows = by_name(rows)
        self.assertIn("applied: all", rows["gun layer"].detail)
        self.assertIn("moved within 1 point: none", rows["5 sample shares"].detail)
        self.assertIn("200 allowed_modules words in 4 AI design files (21 design blocks walked, as many as the after "
                      "dataset reads), 0 unknown; barred on their design's chassis (information): 1 new with the change "
                      "set (%s:46 tank_medium_cannon_2), 1 already barred in the before files (%s:47 "
                      "tank_medium_casemate_turret)" % (USA_AI, USA_AI), rows["2 modules legal"].detail)
        self.assertIn(EQUALITY, rows["dataset before"].detail)
        self.assertIn(": equal", rows["dataset before"].detail)
        self.assertIn("252 design keys of the before dataset, none missing", rows["design keys"].detail)
        self.assertIn("state applied", rows["7 written files"].detail)
        self.assertNotRegex(rows["11 role copies"].detail, r"^0 ")
        for hull in OUT_OF_SCOPE:
            self.assertIn(hull, rows["13 copy prices"].detail)
        self.assertIn("not unlocked and carry no design", rows["13 copy prices"].detail)

    def test_checker_passes_on_clean_copy_without_guns(self):
        rows = Applied.get(False).rows()
        self.assertEqual([(r.name, r.detail) for r in rows if not r.ok], [])
        rows = by_name(rows)
        for name in ("12 one each", "13 copy prices", "14a copy parents", "14 plain designs", "15 copy unlocks",
                     "16 twin copies", "17 copy assets"):
            self.assertEqual(rows[name].detail, tc_check.NO_GUNS)
        self.assertIn("0 new with the change set, 1 already barred in the before files (%s:47 "
                      "tank_medium_casemate_turret)" % USA_AI, rows["2 modules legal"].detail)
        self.assertIn("worst -0.70", rows["4 no printing"].detail)
        self.assertIn("light_tank_chassis_1934", rows["4 no printing"].detail)

    def test_new_build_crusader_at_d5_price(self):
        src = Applied.get(True)
        self.assertAlmostEqual(src.calc["new_build_ic"][CRUSADER], 28.896, delta=1e-9)
        row = by_name(src.rows())["6 new-build prices"]
        self.assertTrue(row.ok, row.detail)
        for word in (CRUSADER, "28.896", "D5 bans secondary_turret_hmg on the tank destroyer role", "31.1535"):
            self.assertIn(word, row.detail)

    def test_cli_exit_codes(self):
        src = Applied.get(True)
        argv = ["--root", str(src.root), "--backup", str(src.backup), "--baseline", str(src.baseline),
                "--after", str(src.root.parent / "after_cli.json")]
        out = io.StringIO()
        with mock.patch.object(tc_dataset, "run_calc", side_effect=cached_calc), contextlib.redirect_stdout(out):
            code = tc_check.main(argv)
        self.assertEqual(code, 0, out.getvalue())
        self.assertIn("%d of %d checks passed" % (len(tc_check.CHECKS), len(tc_check.CHECKS)), out.getvalue())

    def test_cli_refuses_after_in_reference_folders(self):
        root = helpers.tmp_root(self)
        for label, after in (("pristine", tc_paths.DATASET_DIR / "pristine.json"),
                             ("snapshot", tc_paths.SNAPSHOT_ROOT / "after.json"),
                             ("mod root", root / "after.json")):
            with self.subTest(path=label):
                argv = ["--root", str(root), "--backup", str(root.parent / "backup"), "--baseline",
                        str(root.parent / "baseline.json"), "--after", str(after)]
                err = io.StringIO()
                with mock.patch.object(tc_check, "run_checks", side_effect=AssertionError("run_checks ran")), \
                        contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                    code = tc_check.main(argv)
                self.assertEqual(code, 2)
                self.assertIn("refused: --after %s" % after, err.getvalue())
        self.assertFalse((root / "after.json").exists())

    def test_baseline_file_matches_pristine_dataset(self):
        path = tc_paths.BACKUP_ROOT / "baseline.json"
        if not path.is_file():
            raise unittest.SkipTest("not found where I looked: %s" % path)
        with open(str(path), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh), baseline())


def _completed(argv, code=0, out=b"", err=b""):
    return subprocess.CompletedProcess(argv, code, stdout=out, stderr=err)


class TestCheckRows(unittest.TestCase):
    """Rows 4, 5, 7 and 11 on a stand-in context: no tree is built."""

    def calc_ctx(self, change):
        calc = json.loads(json.dumps(Applied.get(True).calc))
        change(calc)
        return types.SimpleNamespace(calc=calc, calc_error=None, guns=True)

    def written_ctx(self, state, rels):
        root = helpers.tmp_root(self)
        backup = root.parent / "backup"
        backup.mkdir()
        files = {}
        for rel in rels:
            helpers.write_tree(root, {rel: b"x\r\n"})
            files[rel] = {"before": "0" * 64, "after": hashlib.sha256(b"x\r\n").hexdigest()}
        (backup / tc_apply.MANIFEST).write_text(json.dumps({"root": str(root), "state": state, "files": files}),
                                                encoding="utf-8")
        return types.SimpleNamespace(root=root, backup=backup, guns=False,
                                     gplan=types.SimpleNamespace(design_paths=frozenset()))

    def git(self, root, diff=b"", code=0, err=b""):
        """A stand-in for subprocess.run: rev-parse names root as the top; diff prints diff, or fails with code."""
        calls = []

        def run(argv, **_kw):
            calls.append(list(argv))
            if "rev-parse" in argv:
                return _completed(argv, out=(root.as_posix() + "\n").encode("utf-8"))
            return _completed(argv, code, diff, err)
        return calls, run

    def test_printing_fails_on_positive_margin(self):
        cases = (("worst row", lambda c: c["worst"][5].__setitem__(0, 0.001), " prints +0.0010 ("),
                 ("class", lambda c: c["classes"]["GUNONLY"].__setitem__(0, 0.001), "class GUNONLY prints +0.0010"))
        for label, change, word in cases:
            with self.subTest(case=label):
                ok, detail = tc_check.check_printing(self.calc_ctx(change))
                self.assertFalse(ok, detail)
                self.assertIn(word, detail)

    def test_printing_needs_gunonly_and_housing_classes(self):
        for name, want in (("GUNONLY", False), ("HOUSING", False), ("STACK", True)):
            with self.subTest(cls=name):
                ok, detail = tc_check.check_printing(self.calc_ctx(lambda c: c["classes"].__setitem__(name, None)))
                self.assertEqual(ok, want, detail)
                if not want:
                    self.assertIn("class %s is empty" % name, detail)

    def test_shares_fail_when_a_share_moves_two_points(self):
        def move(points):
            return lambda c: c["shares"][3].__setitem__(1, c["shares"][3][1] + points)
        ok, detail = tc_check.check_shares(self.calc_ctx(move(2.0)))
        self.assertFalse(ok, detail)
        self.assertIn("moved by more than 1 point", detail)
        ok, detail = tc_check.check_shares(self.calc_ctx(move(1.0)))
        self.assertTrue(ok, detail)
        self.assertNotIn("moved within 1 point: none", detail)

    def test_role_copies_fail_with_no_pair(self):
        variant = types.SimpleNamespace(part="p", name="p", chassis=("c",))
        ctx = types.SimpleNamespace(mods={}, role_copies={}, plan=types.SimpleNamespace(variants=(variant,)))
        ok, detail = tc_check.check_role_copies(ctx)
        self.assertFalse(ok, detail)
        self.assertIn("no role copy and variant pair", detail)

    def test_written_files_need_applied_state_and_files(self):
        for state, rels, word in (("applying", [NSB], "state applying, expected applied"),
                                  ("applied", [], "files table is empty")):
            with self.subTest(state=state, files=len(rels)):
                ctx = self.written_ctx(state, rels)
                _calls, run = self.git(ctx.root)
                with mock.patch.object(tc_check.subprocess, "run", side_effect=run):
                    ok, detail = tc_check.check_written_files(ctx)
                self.assertFalse(ok, detail)
                self.assertIn(word, detail)

    def test_written_files_compare_git_paths_ignoring_case(self):
        ctx = self.written_ctx("applied", [LOC])
        calls, run = self.git(ctx.root, diff=b"localisation/English/tank_modules_l_english.yml\0docs/x.md\0")
        with mock.patch.object(tc_check.subprocess, "run", side_effect=run):
            ok, detail = tc_check.check_written_files(ctx)
        self.assertTrue(ok, detail)
        self.assertIn("1 other changed path(s) (listed, not failed): docs/x.md", detail)
        diff = [c for c in calls if "diff" in c]
        self.assertEqual(diff, [["git", "-C", str(ctx.root), "-c", "diff.autoRefreshIndex=false",
                                 "--no-optional-locks", "diff", "--name-only", "-z", "HEAD"]])

    def test_written_files_keep_git_error(self):
        ctx = self.written_ctx("applied", [LOC])
        _calls, run = self.git(ctx.root, code=128, err=b"fatal: bad revision 'HEAD'\n")
        with mock.patch.object(tc_check.subprocess, "run", side_effect=run):
            ok, detail = tc_check.check_written_files(ctx)
        self.assertTrue(ok, detail)
        self.assertIn("fatal: bad revision 'HEAD'", detail)


class TestCheckerFails(_Changed):
    def test_checker_fails_on_missing_gun_copy_sprite(self):
        root, backup = self.changed([(GFX, replace_once('"GFX_EMI_tank_small_cannon_2_p115"',
                                                        '"GFX_EMI_tank_small_cannon_2_p115_gone"'))])
        self.assertFails(self.checks(root, backup), "17 copy assets", "GFX_EMI_tank_small_cannon_2_p115")

    def test_checker_fails_on_missing_clone_sprite(self):
        root, backup = self.changed([(GFX, replace_once('"GFX_EMI_tank_light_casemate_turret_p40"',
                                                        '"GFX_EMI_tank_light_casemate_turret_p40_gone"'))])
        self.assertFails(self.checks(root, backup), "3 clone assets", "GFX_EMI_tank_light_casemate_turret_p40")

    def test_checker_fails_on_new_invalid_design(self):
        root, backup = self.changed([(ITA, replace_once("tank_light_casemate_turret_p40", "tank_light_casemate_turret"))])
        self.assertFails(self.checks(root, backup), "2 modules legal", "new invalid design", ITA)

    def test_checker_fails_on_unknown_ai_allowed_module(self):
        root, backup = self.changed([(ENG_AI, replace_once("\t\t\ttank_small_cannon_2_p73 ",
                                                           "\t\t\ttank_small_cannon_2_p999 "))])
        self.restamp(root, backup, ENG_AI)
        rows = self.checks(root, backup)
        self.assertTrue(rows["7 written files"].ok, rows["7 written files"].detail)
        self.assertFails(rows, "2 modules legal", "%s:45 allowed_modules names unknown module tank_small_cannon_2_p999"
                         % ENG_AI)

    def test_checker_fails_on_missing_discount_source(self):
        root, backup = self.changed([(MODULES, drop_child("tank_medium_casemate_turret_early_p115", "can_convert_from"))])
        self.assertFails(self.checks(root, backup), "1 housing variants", "tank_medium_casemate_turret_early_p115")

    def test_checker_fails_on_empty_gun_slot(self):
        root, backup = self.changed([(CHASSIS, in_block("amphibious_tank_chassis_1",
                                                        r"[ \t]*tank_small_main_armament\r\n[ \t]*"
                                                        r"tank_small_main_armament_p94\r\n", ""))])
        self.assertFails(self.checks(root, backup), "12 one each", "amphibious_tank_chassis_1", "offers no gun")

    def test_checker_fails_when_plain_design_names_original_gun(self):
        root, backup = self.changed([(GER, replace_once("main_armament_slot = tank_small_cannon_p73",
                                                        "main_armament_slot = tank_small_cannon"))])
        self.assertFails(self.checks(root, backup), "14 plain designs", "names original tank_small_cannon")

    def test_checker_fails_when_variant_offers_copy(self):
        root, backup = self.changed([(MODULES, in_block("tank_small_cannon_2_p115",
                                                        r"[ \t]*forbid_equipment_type[ \t]*=[ \t]*\{[^}\r\n]*\}\r\n",
                                                        ""))])
        self.assertFails(self.checks(root, backup), "12 one each", "offers copy tank_small_cannon_2_p115 on role")

    def test_checker_fails_on_wrong_light_tungsten(self):
        cases = (("tank_light_casemate_turret_p40", "-2", "-3"), ("tank_light_casemate_turret_p50", "-3", "-2"))
        for clone, old, new in cases:
            with self.subTest(clone=clone):
                root, backup = self.changed([(MODULES, in_block(clone, r"(?<=tungsten = )%s" % old, new))])
                self.assertFails(self.checks(root, backup), "18 light tungsten", clone)

    def test_checker_fails_on_broken_tick_offset(self):
        cases = (("chassis", CHASSIS, drop_word_in_child("light_tank_chassis_1936", "upgrades", "tank_nsb_armor_upgrade"),
                  "light_tank_chassis_1936"),
                 ("module", MODULES, add_line_after_key("tank_welded_armor",
                                                        "\t\tadd_average_stats = { build_cost_ic = -0.1 }"),
                  "module tank_welded_armor carries add_average_stats"))
        for label, rel, edit, word in cases:
            with self.subTest(case=label):
                root, backup = self.changed([(rel, edit)])
                self.assertFails(self.checks(root, backup), "19 tick offset", word)

    def test_checker_fails_on_partial_gun_layer(self):
        root, backup = self.changed([(MODULES, replace_once("\ttank_small_cannon_2_p115 = {",
                                                            "\ttank_small_cannon_2_p115x = {"))])
        self.assertFails(self.checks(root, backup), "gun layer", "partly applied", "333 of 334")

    def test_checker_fails_on_missing_named_file(self):
        root, backup = self.changed([])
        os.remove(str(root / ENG))
        self.assertFails(self.checks(root, backup), "10 named files", "not found where I looked")

    def test_checker_fails_when_crusader_keeps_baseline_price(self):
        src = Applied.get(True)
        calc = json.loads(json.dumps(src.calc))
        calc["new_build_ic"][CRUSADER] = 31.1535
        root, backup = self.changed([])
        with mock.patch.object(tc_dataset, "run_calc", return_value=calc):
            rows = by_name(tc_check.run_checks(root, backup, src.baseline, after_out=root.parent / "after.json"))
        self.assertFails(rows, "6 new-build prices", CRUSADER, "31.1535", "28.896")

    def test_cli_exits_1_on_failed_row(self):
        src = Applied.get(True)
        root, backup = self.changed([(GFX, replace_once('"GFX_EMI_tank_light_casemate_turret_p40"',
                                                        '"GFX_EMI_tank_light_casemate_turret_p40_gone"'))])
        argv = ["--root", str(root), "--backup", str(backup), "--baseline", str(src.baseline),
                "--after", str(root.parent / "after.json")]
        out = io.StringIO()
        with mock.patch.object(tc_dataset, "run_calc", return_value=src.calc), contextlib.redirect_stdout(out):
            code = tc_check.main(argv)
        self.assertEqual(code, 1)
        self.assertRegex(out.getvalue(), r"3 clone assets\s+FAIL")

    def test_checker_fails_when_dataset_before_does_not_match_manifest(self):
        root, backup = self.changed([])
        path = backup / tc_apply.DATASET_BEFORE
        path.write_bytes(path.read_bytes() + b"\n")
        self.assertFails(self.checks(root, backup), "dataset before", "does not hash to the manifest's")
        root, backup = self.changed([])
        manifest = json.loads((backup / tc_apply.MANIFEST).read_text(encoding="utf-8"))
        del manifest[tc_apply.DATASET_SHA]
        (backup / tc_apply.MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
        self.assertFails(self.checks(root, backup), "dataset before", "records no %s" % tc_apply.DATASET_SHA)

    def test_checker_fails_on_line_end_or_hash_drift(self):
        for label, rel, edit, restamp, word in (
                ("bare LF", NSB, lambda t: t.replace("\r\n", "\n", 1), True, "has a line end other than CRLF"),
                ("hash drift", TANKMOD, lambda t: t + "# probe\r\n", False, "no longer hashes to its manifest after")):
            with self.subTest(case=label):
                root, backup = self.changed([(rel, edit)])
                if restamp:
                    self.restamp(root, backup, rel)
                self.assertFails(self.checks(root, backup), "7 written files", "%s %s" % (rel, word))

    def test_checker_fails_on_lost_ban_or_fee_with_generator_lists_patched(self):
        for label, name, attr, edit in (
                ("ban", "secondary_turret_hmg", "SECONDARY_TURRETS",
                 in_block("secondary_turret_hmg",
                          r"[ \t]*forbid_equipment_type = \{ anti_tank artillery rocket anti_air flame \}\r\n", "")),
                ("fee", "compact_design", "FEE_PARTS",
                 in_block("compact_design", r"[ \t]*dismantle_cost_ic = 1\.5\r\n", ""))):
            with self.subTest(case=label):
                root, backup = self.changed([(MODULES, edit)])
                self.restamp(root, backup, MODULES)
                with mock.patch.object(tc_modules, attr, tuple(n for n in getattr(tc_modules, attr) if n != name)):
                    rows = self.checks(root, backup)
                self.assertFails(rows, "8 ban, fee, drive", name)

    def test_checker_fails_when_a_technology_unlocks_an_unreachable_chassis(self):
        root, backup = self.changed([(NSB, replace_first("\t\t\tlight_tank_chassis_1934\r\n",
                                                         "\t\t\tlight_tank_chassis_1934\r\n\t\t\tlight_tank_chassis_1\r\n"))])
        self.restamp(root, backup, NSB)
        self.assertFails(self.checks(root, backup), "9 unreachable chassis", "light_tank_chassis_1 unlocked by")

    def test_checker_fails_when_a_role_copy_misses_its_clone(self):
        root, backup = self.changed([(CHASSIS, in_block("light_tank_chassis_1936",
                                                        r"[ \t]*tank_light_casemate_turret_p45_type\r\n", ""))])
        self.restamp(root, backup, CHASSIS)
        self.assertFails(self.checks(root, backup), "11 role copies", "of tank_light_casemate_turret, expected "
                                                                      "tank_light_casemate_turret_p45")

    def test_checker_fails_on_copy_offered_on_cheaper_chassis(self):
        root, backup = self.changed([(CHASSIS, in_block("light_tank_chassis_1936",
                                                        r"[ \t]*tank_small_main_armament_p45\r\n",
                                                        "\t\t\t\t\ttank_small_main_armament_p45\r\n"
                                                        "\t\t\t\t\ttank_small_main_armament_p115\r\n"))])
        self.restamp(root, backup, CHASSIS)
        self.assertFails(self.checks(root, backup), "13 copy prices", "offered on cheaper light_tank_chassis_1936")

    def test_checker_fails_on_entry_off_by_a_tenth(self):
        for row, name, old, new in (("13 copy prices", "tank_small_cannon_2_p115", "-16.5", "-16.4"),
                                    ("1 housing variants", "tank_medium_casemate_turret_early_p115", "-19.5", "-19.4")):
            with self.subTest(row=row):
                root, backup = self.changed([(MODULES, first_in_block(name, "convert_cost_ic = %s" % old,
                                                                      "convert_cost_ic = %s" % new))])
                self.restamp(root, backup, MODULES)
                self.assertFails(self.checks(root, backup), row, name)

    def test_discount_rows_ignore_the_generator_formula(self):
        real = tc_model.discount10
        root, backup = self.changed([])
        with mock.patch.object(tc_model, "discount10", side_effect=lambda p: real(p) + 1):
            rows = self.checks(root, backup)
        for name in ("1 housing variants", "13 copy prices"):
            self.assertTrue(rows[name].ok, rows[name].detail)

    def test_checker_fails_when_parent_is_another_price(self):
        root, backup = self.changed([(MODULES, in_block("tank_small_cannon_2_p115", r"parent = tank_small_cannon_p115",
                                                        "parent = tank_small_cannon_p104"))])
        self.restamp(root, backup, MODULES)
        self.assertFails(self.checks(root, backup), "14a copy parents",
                         "tank_small_cannon_2_p115 names parent tank_small_cannon_p104")

    def test_checker_fails_when_a_technology_misses_a_copy(self):
        root, backup = self.changed([(TANKMOD, replace_once("\t\ttank_small_cannon_2_p115\r\n", ""))])
        self.restamp(root, backup, TANKMOD)
        self.assertFails(self.checks(root, backup), "15 copy unlocks", "without tank_small_cannon_2_p115")

    def test_checker_fails_on_copy_name_text(self):
        root, backup = self.changed([(LOC, replace_once('tank_small_cannon_2_p115:0 "Improved Small Cannon"',
                                                        'tank_small_cannon_2_p115:0 "Improved Small Cannon II"'))])
        self.restamp(root, backup, LOC)
        self.assertFails(self.checks(root, backup), "17 copy assets", "loc key tank_small_cannon_2_p115 reads")

    def test_checker_fails_on_light_tungsten_at_50_with_generator_patched(self):
        root, backup = self.changed([(MODULES, in_block("tank_light_casemate_turret_p50", r"(?<=tungsten = )-3", "-2"))])
        self.restamp(root, backup, MODULES)
        overrides = dict(tc_model.RESOURCE_OVERRIDES)
        overrides[("tank_light_casemate_turret", 50)] = (("tungsten", -2),)
        with mock.patch.object(tc_model, "RESOURCE_OVERRIDES", overrides):
            rows = self.checks(root, backup)
        self.assertFails(rows, "18 light tungsten", "tank_light_casemate_turret_p50")

    def test_checker_fails_on_vanished_design(self):
        root, backup = self.changed([(ENG_AI, replace_first("\t\ttarget_variant = {", "\t\ttarget_variant_gone = {"))])
        self.restamp(root, backup, ENG_AI)
        self.assertFails(self.checks(root, backup), "design keys",
                         "ai_equipment|%s|ENG_medium_tanks/basic_medium_tank_default|medium_tank_chassis_1936" % ENG_AI)

    def test_checker_fails_on_stray_brace_in_ai_file(self):
        root, backup = self.changed([(ENG_AI, lambda t: "}\r\n" + t)])
        self.restamp(root, backup, ENG_AI)
        self.assertFails(self.checks(root, backup), "2 modules legal",
                         "%s: 0 design blocks walked, 6 in the after dataset" % ENG_AI)

    def test_checker_names_ai_file_with_parse_error(self):
        root, backup = self.changed([(ENG_AI, lambda t: t + '"')])
        self.restamp(root, backup, ENG_AI)
        self.assertFails(self.checks(root, backup), "2 modules legal", "%s: unterminated string" % ENG_AI,
                         "%s:46 tank_medium_cannon_2" % USA_AI)

    def test_checker_fails_when_out_of_scope_hull_is_unlocked(self):
        root, backup = self.changed([(NSB, replace_first("\t\t\tlight_tank_chassis_1934\r\n",
                                                         "\t\t\tlight_tank_chassis_1934\r\n\t\t\tmodern_tank_chassis_1\r\n"))])
        self.restamp(root, backup, NSB)
        self.assertFails(self.checks(root, backup), "13 copy prices", "out-of-scope modern_tank_chassis_1",
                         "unlocked by")


if __name__ == "__main__":
    unittest.main()
