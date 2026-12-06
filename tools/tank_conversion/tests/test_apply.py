"""Task 9 tests: build_changes, the guarded apply and revert, and the CLI.
Reads go through the pristine snapshot; every write goes to a temp tree named MFU-Updated and a temp backup folder,
never the live mod tree or the real backups folder."""
import contextlib
import dataclasses
import hashlib
import io
import json
import os
import re
import shutil
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_apply  # noqa: E402
import tc_assets  # noqa: E402
import tc_chassis  # noqa: E402
import tc_dataset  # noqa: E402
import tc_designs  # noqa: E402
import tc_gunmods  # noqa: E402
import tc_guns  # noqa: E402
import tc_model  # noqa: E402
import tc_modules  # noqa: E402
import tc_paths  # noqa: E402
import tc_techs  # noqa: E402
import tc_text  # noqa: E402
from tc_apply import ApplyError, Changes, RevertError  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

BOM = chr(0xFEFF)
RAW_FF = chr(0xDCFF)
TITLE = tc_paths.TITLE_SOURCE_FILE
USA_TECH = "common/technologies/NSB_USA_armor.txt"
GER_TECH = "common/technologies/NSB_GER_armor.txt"
VICKERS_TECH = "common/technologies/zzz_oak_vickers_hidden_techs.txt"
USA_AI = "common/ai_equipment/USA_tank.txt"
ITA = "history/countries/ITA - Italy.txt"
VERY_HEAVY = "tank_very_heavy_main_armament"
GUN_KEYS = ("gun_copies_added", "gun_copies_exact", "gun_copies_shared", "gun_unlock_tokens", "gun_renames", "gun_bars",
            "gun_sprites_added", "gun_loc_lines_added", "ai_allowed_leftovers")
MAIN_SLOT_RE = re.compile(r'(?m)^[ \t]*main_armament_slot[ \t]*=[ \t]*"?([^\s#"{}]+)')
TMP_RE = re.compile(r"\.tc_apply\.tmp$")
NEITHER = ("holds neither the before nor the after text (another session's edit or a failed write). Do not copy the "
           "original over it: copy it aside first and follow plan Task 11 Step 3.")
OLD_ADVICE = ("changed by someone else", "Fix each by hand", "Fix it by hand", "Run revert again")
PRISTINE_DS = tc_paths.DATASET_DIR / "pristine.json"

FIX_DESIGN = "history/countries/FIX - Fixture.txt"
FIX_FILES = {
    tc_paths.TECH_FILES[0]: "technologies = {\r\n}\r\n",
    tc_paths.MODULE_FILES[0]: BOM + "equipment_modules = {\r\n}\r\n",
    tc_paths.MODULE_FILES[1]: "equipment_modules = {\r\n\t# \u00a7\r\n}\r\n",
    tc_paths.CHASSIS_FILE: "equipments = {\r\n}",
    FIX_DESIGN: "FIX = {\r\n}\r\n",
    TITLE: BOM + "l_english:\r\n",
}
FIX_ORDER = sorted(rel for rel in FIX_FILES if rel != TITLE)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def new_text(rel):
    return FIX_FILES[rel] + "\tadded = %s\r\n" % RAW_FF


def fixture(testcase):
    """(root, backup folder) for a small CRLF tree with the fixture files."""
    root = helpers.tmp_root(testcase)
    helpers.write_tree(root, FIX_FILES)
    return root, root.parent / "backup"


def make_changes(root, texts, design_paths=(FIX_DESIGN,), read_only=(TITLE,)):
    """Changes for texts, with before hashes taken from the tree now (as build_changes would)."""
    before = {rel: sha((Path(root) / rel).read_bytes()) for rel in set(texts) | set(read_only)}
    return Changes(texts=dict(texts), before=before, stats={rel: dict.fromkeys(tc_apply.STAT_KEYS, 0) for rel in texts},
                   design_paths=frozenset(design_paths))


def all_fix_changes(root):
    return make_changes(root, {rel: new_text(rel) for rel in FIX_ORDER})


def tree_bytes(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(Path(root).rglob("*")) if p.is_file()}


def manifest(backup):
    return json.loads((Path(backup) / "manifest.json").read_text(encoding="utf-8"))


def recorder(calls):
    """A _replace stand-in that records each destination as a path relative to its MFU-Updated root."""
    def replace(src, dst):
        calls.append(rel_of(dst))
        os.replace(src, dst)
    return replace


def rel_of(path):
    parts = Path(path).parts
    return "/".join(parts[parts.index("MFU-Updated") + 1:])


def neither(backup, rel):
    """The recovery text tc_apply gives for a file that holds neither its before nor its after text."""
    return "%s %s original: %s; applied text: %s" % (rel, NEITHER, Path(backup) / "original" / rel,
                                                     Path(backup) / "applied" / rel)


def assert_no_old_advice(testcase, msg):
    for phrase in OLD_ADVICE:
        testcase.assertNotIn(phrase, msg)


def run_cli(root, backup, *argv, changes=None):
    """tc_apply.main on a fixture tree with --no-guns, the dataset build stubbed (it writes b"{}") and build_changes
    returning changes: (exit code, stdout, stderr)."""
    dataset = Path(root).parent / "ds" / "before.json"

    def build(_root, out):
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(b"{}")
        return out

    out, err = io.StringIO(), io.StringIO()
    with mock.patch.object(tc_dataset, "build", side_effect=build), \
            mock.patch.object(tc_apply, "build_changes", return_value=changes), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = tc_apply.main(list(argv) + ["--root", str(root), "--backup", str(backup), "--dataset", str(dataset),
                                           "--no-guns"])
    return code, out.getvalue(), err.getvalue()


def copy_inputs(root):
    """A byte copy of the snapshot's SOURCE_DIRS, ASSET_FILES and TITLE_SOURCE_FILE under root."""
    src = helpers.pristine_root()
    for d in tc_paths.SOURCE_DIRS:
        shutil.copytree(str(src / d), str(root / d))
    for rel in tc_paths.ASSET_FILES + (TITLE,):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(src / rel), str(root / rel))


class Snap:
    """build_changes on the pristine snapshot, with and without guns, once per test run."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            root = helpers.pristine_root()
            ds = helpers.pristine_ds()
            plan = tc_model.build_plan(ds)
            gplan = tc_guns.build_gun_plan(ds, plan)
            files = json.loads((root / "snapshot.json").read_text(encoding="utf-8"))["files"]
            cls.value = dict(root=root, ds=ds, plan=plan, gplan=gplan, files=files,
                             guns=tc_apply.build_changes(root, ds), bare=tc_apply.build_changes(root, ds, guns=False))
        return cls.value


def snapshot_tree(testcase, changes):
    """A temp MFU-Updated tree holding a byte copy of every file build_changes read (TITLE_SOURCE_FILE included)."""
    src = helpers.pristine_root()
    root = helpers.tmp_root(testcase)
    for rel in changes.before:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(src / rel), str(root / rel))
    return root


def tech_files_of(ds, modules):
    """The TECH_FILES paths whose technologies unlock any of the modules, read from the dataset."""
    by_name = {rel.rsplit("/", 1)[-1]: rel for rel in tc_paths.TECH_FILES}
    names = {t["file"] for m in modules for t in ds["modules"][m]["unlocked_by"]}
    missing = names - set(by_name)
    if missing:
        raise AssertionError("unlocking files outside TECH_FILES: %s" % sorted(missing))
    return {by_name[n] for n in names}


def expected_texts(root, ds, plan, gplan):
    """The routing of the brief, written out: every allowed file through its transforms in order."""
    rd = lambda rel: tc_text.read_text(root / rel)  # noqa: E731
    out = {}
    main, vick = tc_modules.transform_modules(rd(tc_paths.MODULE_FILES[0]), rd(tc_paths.MODULE_FILES[1]), plan)
    if gplan:
        main = tc_gunmods.transform_gun_modules(main, gplan, tc_guns.non_plain_types(ds))
    out[tc_paths.MODULE_FILES[0]], out[tc_paths.MODULE_FILES[1]] = main, vick
    chassis = tc_chassis.transform_chassis(rd(tc_paths.CHASSIS_FILE), plan)
    out[tc_paths.CHASSIS_FILE] = tc_gunmods.transform_gun_chassis(chassis, gplan) if gplan else chassis
    renames = gplan.design_paths if gplan else frozenset()
    for rel in tc_paths.TECH_FILES:
        text = tc_techs.transform_unlocks(rd(rel), plan)
        if gplan:
            text = tc_designs.transform_gun_unlocks(text, gplan)
        text = tc_techs.patch_designs(rel, text, plan)
        out[rel] = tc_designs.rename_designs(rel, text, gplan) if rel in renames else text
    for rel in tc_paths.LIGHT_SITE_FILES:
        text = tc_techs.patch_light_sites(rel, rd(rel), plan)
        out[rel] = tc_designs.rename_designs(rel, text, gplan) if rel in renames else text
    for rel in sorted(renames - set(out)):
        out[rel] = tc_designs.rename_designs(rel, rd(rel), gplan)
    gfx = tc_assets.transform_gfx(rd(tc_paths.GFX_FILES["main"]), plan, "main")
    out[tc_paths.GFX_FILES["main"]] = tc_assets.transform_gun_gfx(gfx, gplan) if gplan else gfx
    out[tc_paths.GFX_FILES["vickers"]] = tc_assets.transform_gfx(rd(tc_paths.GFX_FILES["vickers"]), plan, "vickers")
    loc = tc_assets.transform_loc(rd(tc_paths.LOC_FILE), plan)
    if gplan:
        titles = tc_assets.read_titles(rd(TITLE), [VERY_HEAVY])
        loc = tc_assets.transform_gun_loc(loc, gplan, titles)
    out[tc_paths.LOC_FILE] = loc
    return out


class TestBuildChanges(unittest.TestCase):
    def test_build_changes_paths(self):
        snap = Snap.get()
        ds, plan, gplan = snap["ds"], snap["plan"], snap["gplan"]
        housing = [p for p in tc_model.housing_parts(ds) if plan.clones_of(p)]
        base = (set(tc_paths.MODULE_FILES) | {tc_paths.CHASSIS_FILE} | tech_files_of(ds, housing)
                | set(tc_paths.GFX_FILES.values()) | {tc_paths.LOC_FILE} | set(tc_paths.LIGHT_SITE_FILES))
        guns = base | {r.path for r in gplan.renames} | tech_files_of(ds, tc_guns.plain_guns(ds))
        for label, changes, want in (("guns", snap["guns"], guns), ("bare", snap["bare"], base)):
            self.assertEqual(set(changes.texts), want, label)
            self.assertEqual(set(changes.stats), want, label)
            for rel, stats in changes.stats.items():
                self.assertEqual(tuple(stats), tc_apply.STAT_KEYS, (label, rel))
            self.assertNotIn(TITLE, changes.texts, label)
            for rel, text in changes.texts.items():
                self.assertNotEqual(text, tc_text.read_text(snap["root"] / rel), (label, rel))
                self.assertEqual(changes.before[rel], snap["files"][rel], (label, rel))
        self.assertEqual(len(base), 26)
        self.assertEqual(len(guns), 57)
        self.assertEqual(set(snap["guns"].before), guns | {TITLE})
        self.assertEqual(snap["guns"].before[TITLE], snap["files"][TITLE])
        self.assertEqual(set(snap["bare"].before), base)
        self.assertEqual(snap["guns"].design_paths, gplan.design_paths)
        self.assertEqual(len(snap["guns"].design_paths), 48)
        self.assertEqual(snap["bare"].design_paths, frozenset())

        want = expected_texts(snap["root"], ds, plan, gplan)
        self.assertEqual(sorted(want), sorted(guns))
        for rel, text in want.items():
            self.assertEqual(snap["guns"].texts[rel], text, rel)
        want = expected_texts(snap["root"], ds, plan, None)
        self.assertEqual(sorted(want), sorted(base))
        for rel, text in want.items():
            self.assertEqual(snap["bare"].texts[rel], text, rel)

    def test_no_guns_flag_skips_gun_layer(self):
        snap = Snap.get()
        gplan, bare, guns = snap["gplan"], snap["bare"], snap["guns"]
        names = {c.name for c in gplan.copies} | {c.category for c in gplan.copies}
        word = re.compile(r"(?<!\w)(%s)(?!\w)" % "|".join(map(re.escape, sorted(names, key=len, reverse=True))))
        for rel, text in bare.texts.items():
            self.assertIsNone(word.search(text), rel)
            before = tc_text.read_text(snap["root"] / rel)
            self.assertEqual(MAIN_SLOT_RE.findall(text), MAIN_SLOT_RE.findall(before), rel)
            for key in GUN_KEYS:
                self.assertEqual(bare.stats[rel][key], 0, (rel, key))
        main = tc_paths.MODULE_FILES[0]
        for gun in tc_guns.plain_guns(snap["ds"]):
            for changes, barred in ((bare, False), (guns, True)):
                blk = tc_text.find_block(changes.texts[main], gun)
                body = changes.texts[main][blk.open:blk.end]
                self.assertEqual("forbid_equipment_type_exact_match = armor" in body, barred, (gun, barred))
        self.assertNotIn(TITLE, bare.before)
        for rel in (tc_paths.MODULE_FILES[1], tc_paths.GFX_FILES["vickers"], VICKERS_TECH):
            self.assertEqual(bare.texts[rel], guns.texts[rel], rel)
        for key in ("clones_added", "discount_lines", "swapped_lines", "lines_deleted", "design_renames",
                    "clone_sprites_added", "clone_loc_lines_added"):
            self.assertEqual({r: s[key] for r, s in bare.stats.items() if s[key]},
                             {r: s[key] for r, s in guns.stats.items() if s[key]}, key)
        self.assertEqual(sum(s["inherit_replaced"] for s in bare.stats.values()), 5)

    def test_snapshot_stats(self):
        snap = Snap.get()
        ds, plan, gplan, guns = snap["ds"], snap["plan"], snap["gplan"], snap["guns"]
        totals = Counter()
        where = {}
        for rel, stats in guns.stats.items():
            for key, n in stats.items():
                totals[key] += n
                if n:
                    where.setdefault(key, set()).add(rel)
        self.assertEqual(totals["clones_added"], 547)
        self.assertEqual(totals["discount_lines"], sum(len(v.sources) for v in plan.variants))
        self.assertEqual(totals["swapped_lines"], 113)
        self.assertEqual(totals["inherit_replaced"], 8)
        self.assertEqual(totals["lines_deleted"], 2)
        self.assertEqual(totals["design_renames"], 5)
        self.assertEqual(totals["gun_copies_added"], 334)
        self.assertEqual(totals["gun_copies_exact"], 319)
        self.assertEqual(totals["gun_copies_shared"], 15)
        self.assertEqual(totals["gun_copies_exact"], sum(1 for c in gplan.copies if not c.shared))
        self.assertEqual(totals["clone_sprites_added"], 118)
        self.assertEqual({r: guns.stats[r]["clone_sprites_added"] for r in where["clone_sprites_added"]},
                         {tc_paths.GFX_FILES["main"]: 116, tc_paths.GFX_FILES["vickers"]: 2})
        self.assertEqual(totals["clone_loc_lines_added"], 175)
        self.assertEqual(where["clone_loc_lines_added"], {tc_paths.LOC_FILE})
        self.assertEqual(where["gun_copies_exact"], {tc_paths.MODULE_FILES[0]})
        self.assertEqual(where["gun_copies_shared"], {tc_paths.MODULE_FILES[0]})
        self.assertEqual(totals["gun_bars"], 16)
        self.assertEqual(totals["gun_unlock_tokens"], 63)
        self.assertEqual(totals["gun_renames"], 229)
        self.assertEqual(totals["ai_allowed_leftovers"], 1)
        self.assertEqual(totals["gun_sprites_added"], 418)
        self.assertEqual(totals["gun_loc_lines_added"], 712)
        self.assertEqual(where["clones_added"], set(tc_paths.TECH_FILES))
        self.assertEqual(where["discount_lines"], set(tc_paths.MODULE_FILES))
        self.assertEqual(where["swapped_lines"], {tc_paths.CHASSIS_FILE})
        self.assertEqual(where["inherit_replaced"], {tc_paths.CHASSIS_FILE})
        self.assertEqual(where["lines_deleted"], {USA_TECH})
        self.assertEqual({r: guns.stats[r]["design_renames"] for r in where["design_renames"]},
                         dict({USA_TECH: 1}, **{r: 1 for r in tc_paths.LIGHT_SITE_FILES}))
        self.assertEqual(where["gun_copies_added"], {tc_paths.MODULE_FILES[0]})
        self.assertEqual(where["gun_bars"], {tc_paths.MODULE_FILES[0]})
        self.assertEqual(where["gun_sprites_added"], {tc_paths.GFX_FILES["main"]})
        self.assertEqual(where["gun_loc_lines_added"], {tc_paths.LOC_FILE})
        self.assertEqual(where["ai_allowed_leftovers"], {USA_AI})
        self.assertEqual({r: s["gun_renames"] for r, s in guns.stats.items() if s["gun_renames"]},
                         dict(Counter(r.path for r in gplan.renames)))
        self.assertEqual(len(where["gun_renames"]), 48)

        clones = [v.name for v in plan.variants if v.is_clone]
        copies = {c.name for c in gplan.copies}
        clone_re = re.compile(r"(?<!\w)(%s)(?!\w)" % "|".join(sorted(map(re.escape, clones), key=len, reverse=True)))
        copy_re = re.compile(r"(?<!\w)(%s)(?!\w)" % "|".join(sorted(map(re.escape, copies), key=len, reverse=True)))
        copy_keys = 0
        for rel in tc_paths.TECH_FILES:
            text, stats = guns.texts[rel], guns.stats[rel]
            self.assertEqual(len(clone_re.findall(text)), stats["clones_added"] + stats["design_renames"], rel)
            copy_keys += len(copy_re.findall(text)) - stats["gun_renames"]
        self.assertEqual(copy_keys, 994)

        plain = set(tc_guns.plain_guns(ds))
        self.assertEqual(tc_apply.ai_leftovers(guns.texts[USA_AI], plain), [(46, "tank_medium_cannon_2")])
        for rel in guns.texts:
            if rel.startswith("common/ai_equipment/") and rel != USA_AI:
                self.assertEqual(tc_apply.ai_leftovers(guns.texts[rel], plain), [], rel)
        loc8 = tc_assets.transform_loc(tc_text.read_text(snap["root"] / tc_paths.LOC_FILE), plan)
        self.assertEqual(tc_apply.missing_titles(loc8, gplan, ds), [VERY_HEAVY])
        self.assertEqual(guns.texts[tc_paths.LOC_FILE].count('_TITLE:0 "Very Heavy Armament"\r\n'), 8)
        self.assertEqual(sum(guns.stats[tc_paths.CHASSIS_FILE][k] for k in ("swapped_lines", "inherit_replaced")),
                         113 + 8)

    def test_build_changes_errors_name_the_file(self):
        snap = Snap.get()
        root = snapshot_tree(self, snap["guns"])
        text = tc_text.read_text(root / GER_TECH)
        tc_text.write_text(root / GER_TECH, text + "\r\n# tank_light_casemate_turret_p40\r\n")
        with self.assertRaises(PreconditionError) as cm:
            tc_apply.build_changes(root, snap["ds"])
        self.assertTrue(str(cm.exception).startswith(GER_TECH + ": "), str(cm.exception))
        tc_text.write_text(root / GER_TECH, text)
        with mock.patch.object(tc_assets, "transform_gun_gfx", side_effect=ValueError("bad plan")):
            with self.assertRaises(ValueError) as cm:
                tc_apply.build_changes(root, snap["ds"])
        self.assertEqual(str(cm.exception), tc_paths.GFX_FILES["main"] + ": bad plan")

    def test_rename_count_guard(self):
        snap = Snap.get()
        gplan = snap["gplan"]

        def bent(renames):
            return dataclasses.replace(gplan, renames=tuple(renames), design_paths=frozenset(r.path for r in renames))

        target = sorted(p for p in gplan.design_paths
                        if p not in tc_paths.TECH_FILES and p not in tc_paths.LIGHT_SITE_FILES)[0]
        odd = target.replace("/", "\\")
        moved = [dataclasses.replace(r, path=odd) if r.path == target else r for r in gplan.renames]
        with mock.patch.object(tc_guns, "build_gun_plan", return_value=bent(moved)):
            with self.assertRaises(PreconditionError) as cm:
                tc_apply.build_changes(snap["root"], snap["ds"])
        self.assertIn(odd, str(cm.exception))
        self.assertIn("gun_renames", str(cm.exception))

        keys = Counter((r.design_name, r.chassis, r.turret, r.old) for r in gplan.renames if r.path == ITA)
        i = next(i for i, r in enumerate(gplan.renames)
                 if r.path == ITA and keys[(r.design_name, r.chassis, r.turret, r.old)] == 1)
        for odd in (ITA.replace("/", "\\"), ITA.lower()):
            one = list(gplan.renames)
            one[i] = dataclasses.replace(one[i], path=odd)
            with mock.patch.object(tc_guns, "build_gun_plan", return_value=bent(one)):
                with self.assertRaises(PreconditionError, msg=odd) as cm:
                    tc_apply.build_changes(snap["root"], snap["ds"])
            self.assertIn(odd, str(cm.exception))


class TestApply(unittest.TestCase):
    def test_apply_writes_only_changed_files(self):
        root, backup = fixture(self)
        texts = {rel: new_text(rel) for rel in FIX_ORDER}
        texts[tc_paths.CHASSIS_FILE] = FIX_FILES[tc_paths.CHASSIS_FILE]
        changes = make_changes(root, texts)
        old = tree_bytes(root)
        calls = []
        with mock.patch.object(tc_apply, "_replace", side_effect=recorder(calls)):
            tc_apply.apply(root, backup, changes)
        written = [rel for rel in FIX_ORDER if rel != tc_paths.CHASSIS_FILE]
        self.assertEqual(calls, written)
        now = tree_bytes(root)
        self.assertEqual(sorted(now), sorted(old))
        for rel in old:
            want = new_text(rel).encode("utf-8", "surrogateescape") if rel in written else old[rel]
            self.assertEqual(now[rel], want, rel)
        self.assertIn(b"\xff", now[FIX_DESIGN])
        m = manifest(backup)
        self.assertEqual(m["state"], "applied")
        self.assertEqual(sorted(m["files"]), written)
        for rel in written:
            self.assertEqual(m["files"][rel], {"before": sha(old[rel]), "after": sha(now[rel])}, rel)
            self.assertEqual((backup / "original" / rel).read_bytes(), old[rel], rel)
        self.assertFalse((backup / "original" / tc_paths.CHASSIS_FILE).exists())
        self.assertFalse([p for p in root.rglob("*") if TMP_RE.search(p.name)])

    def test_apply_allows_design_paths_only_from_plan(self):
        root, backup = fixture(self)
        old = tree_bytes(root)
        texts = {rel: new_text(rel) for rel in (tc_paths.CHASSIS_FILE, FIX_DESIGN)}
        outside = {"events/FIX_events.txt": "e\r\n", "common/units/equipment/FIX.txt": "u\r\n",
                   "common/defines/FIX.lua": "d\r\n", "history/countries/../../common/defines/FIX.lua": "x\r\n"}
        cases = [("not in the plan", texts, ())]
        twin = FIX_DESIGN.lower()
        cases.append(("same file spelled twice", dict(texts, **{twin: "new\r\n"}), (FIX_DESIGN, twin)))
        for rel in outside:
            helpers.write_tree(root, {rel: outside[rel]})
            cases.append(("outside the design folders: " + rel, dict(texts, **{rel: "new\r\n"}), (FIX_DESIGN, rel)))
            cases.append(("design path only: " + rel, texts, (FIX_DESIGN, rel)))
        old = tree_bytes(root)
        for label, case_texts, design in cases:
            with self.assertRaises(ApplyError, msg=label) as cm:
                tc_apply.apply(root, backup, make_changes(root, case_texts, design))
            named = FIX_DESIGN if label == "not in the plan" else (twin if label.startswith("same") else design[-1])
            self.assertIn(named, str(cm.exception), label)
            self.assertEqual(tree_bytes(root), old, label)
            self.assertFalse(backup.exists(), label)
        for folder in tc_apply.DESIGN_DIRS:
            rel = folder + "/FIX - ok.txt"
            helpers.write_tree(root, {rel: "ok\r\n"})
        design = tuple(folder + "/FIX - ok.txt" for folder in tc_apply.DESIGN_DIRS)
        tc_apply.apply(root, backup, make_changes(root, {rel: "ok\r\nnew\r\n" for rel in design}, design))
        for rel in design:
            self.assertEqual((root / rel).read_bytes(), b"ok\r\nnew\r\n", rel)
        self.assertEqual(sorted(manifest(backup)["files"]), sorted(design))

    def test_apply_refuses_disallowed_path(self):
        root, backup = fixture(self)
        helpers.write_tree(root, {"common/defines/00_defines.lua": "d\r\n",
                                  "interface/countryproductionlineview.gui": "g\r\n"})
        old = tree_bytes(root)
        bad = ("common/defines/00_defines.lua", "interface/countryproductionlineview.gui", TITLE,
               tc_paths.CHASSIS_FILE.replace("/", "\\"), "/" + tc_paths.CHASSIS_FILE,
               "common/units/equipment/../equipment/tank_chassis.txt", "C:/" + tc_paths.CHASSIS_FILE)
        for rel in bad:
            texts = {tc_paths.MODULE_FILES[0]: new_text(tc_paths.MODULE_FILES[0]), rel: "new\r\n"}
            before = {r: sha((root / r).read_bytes()) for r in (tc_paths.MODULE_FILES[0], TITLE)}
            before.setdefault(rel, "0" * 64)
            changes = Changes(texts=texts, before=before, stats={}, design_paths=frozenset())
            with self.assertRaises(ApplyError, msg=rel) as cm:
                tc_apply.apply(root, backup, changes)
            self.assertIn(rel, str(cm.exception))
            self.assertEqual(tree_bytes(root), old, rel)
            self.assertFalse(backup.exists(), rel)

    def test_apply_refuses_other_root_name(self):
        for name in ("Hearts of Oak 2 - Updated", "MFU-Updated-copy"):
            parent = helpers.tmp_root(self).parent
            root = parent / name
            helpers.write_tree(root, FIX_FILES)
            changes = all_fix_changes(root)
            old = tree_bytes(root)
            with self.assertRaises(ApplyError, msg=name) as cm:
                tc_apply.apply(root, parent / "backup", changes)
            self.assertIn(name, str(cm.exception))
            self.assertEqual(tree_bytes(root), old, name)
            self.assertFalse((parent / "backup").exists(), name)

    def test_rollback_spares_foreign_edit(self):
        root, backup = fixture(self)
        changes = all_fix_changes(root)
        old = tree_bytes(root)
        first, second, third, fifth = FIX_ORDER[0], FIX_ORDER[1], FIX_ORDER[2], FIX_ORDER[4]
        line = b"\t# edited by another session\r\n"
        applied_first = new_text(first).encode("utf-8", "surrogateescape")
        calls = []

        def replace(src, dst):
            rel = rel_of(dst)
            calls.append(rel)
            if rel == third and calls.count(third) == 1:
                (root / first).write_bytes((root / first).read_bytes() + line)
                (root / fifth).write_bytes(old[fifth] + line)
                raise OSError("disk full")
            os.replace(src, dst)

        with mock.patch.object(tc_apply, "_replace", side_effect=replace):
            with self.assertRaises(ApplyError) as cm:
                tc_apply.apply(root, backup, changes)
        msg = str(cm.exception)
        self.assertTrue(msg.startswith("stopped at %s: disk full. Restored 1 file(s)." % third), msg)
        self.assertIn("State left at applying.", msg)
        self.assertIn(neither(backup, first), msg)
        self.assertIn("%s: no action needed: this run never wrote it" % fifth, msg)
        assert_no_old_advice(self, msg)
        self.assertTrue(cm.exception.wrote)
        self.assertEqual(calls, [first, second, third, second])
        now = tree_bytes(root)
        self.assertEqual(now[first], applied_first + line)
        self.assertEqual(now[fifth], old[fifth] + line)
        for rel in (second, third, FIX_ORDER[3], TITLE):
            self.assertEqual(now[rel], old[rel], rel)
        self.assertEqual(sorted(now), sorted(old))
        self.assertFalse([p for p in root.rglob("*") if TMP_RE.search(p.name)])
        m = manifest(backup)
        self.assertEqual(m["state"], "applying")
        self.assertEqual(sorted(m["files"]), [first, second])
        with self.assertRaises(ApplyError):
            tc_apply.apply(root, backup, make_changes(root, {second: new_text(second)}))

        aside = root.parent / "aside"
        shutil.copyfile(str(root / first), str(aside))
        shutil.copyfile(str(backup / "original" / first), str(root / first))
        tc_apply.revert(root, backup)
        self.assertEqual(manifest(backup)["state"], "reverted")
        applied = (backup / "applied" / first).read_bytes()
        self.assertEqual(applied, applied_first)
        edit = aside.read_bytes()
        self.assertTrue(edit.startswith(applied))
        (root / first).write_bytes((root / first).read_bytes() + edit[len(applied):])
        now = tree_bytes(root)
        self.assertEqual(now[first], old[first] + line)
        self.assertEqual(now[fifth], old[fifth] + line)
        self.assertEqual({r: b for r, b in now.items() if r not in (first, fifth)},
                         {r: b for r, b in old.items() if r not in (first, fifth)})

    def test_rollback_reverted_when_replaced_files_restored(self):
        root, backup = fixture(self)
        changes = all_fix_changes(root)
        old = tree_bytes(root)
        third, fifth = FIX_ORDER[2], FIX_ORDER[4]
        foreign = b"edited by another session\r\n"

        def replace(src, dst):
            if rel_of(dst) == third:
                (root / fifth).write_bytes(foreign)
                raise OSError("disk full")
            os.replace(src, dst)

        with mock.patch.object(tc_apply, "_replace", side_effect=replace):
            with self.assertRaises(ApplyError) as cm:
                tc_apply.apply(root, backup, changes)
        msg = str(cm.exception)
        self.assertIn(fifth, msg)
        self.assertNotIn("State left at applying", msg)
        now = tree_bytes(root)
        self.assertEqual(now[fifth], foreign)
        self.assertEqual({r: b for r, b in now.items() if r != fifth}, {r: b for r, b in old.items() if r != fifth})
        m = manifest(backup)
        self.assertEqual(m["state"], "reverted")
        self.assertEqual(sorted(m["files"]), FIX_ORDER[:2])

    def test_apply_spares_edit_saved_before_replace(self):
        root, backup = fixture(self)
        changes = all_fix_changes(root)
        old = tree_bytes(root)
        later = FIX_ORDER[3]
        saved = old[later] + b"\t# saved by another session\r\n"
        calls = []

        def replace(src, dst):
            calls.append(rel_of(dst))
            if len(calls) == 1:
                (root / later).write_bytes(saved)
            os.replace(src, dst)

        with mock.patch.object(tc_apply, "_replace", side_effect=replace):
            with self.assertRaises(ApplyError) as cm:
                tc_apply.apply(root, backup, changes)
        msg = str(cm.exception)
        self.assertIn("stopped at %s: its hash changed just before its replace" % later, msg)
        self.assertIn("%s: no action needed: this run never wrote it" % later, msg)
        self.assertNotIn(NEITHER, msg)
        assert_no_old_advice(self, msg)
        self.assertEqual(calls, FIX_ORDER[:3] + FIX_ORDER[:3])
        now = tree_bytes(root)
        self.assertEqual(now[later], saved)
        self.assertEqual({r: b for r, b in now.items() if r != later}, {r: b for r, b in old.items() if r != later})
        self.assertFalse([p for p in root.rglob("*") if TMP_RE.search(p.name)])
        m = manifest(backup)
        self.assertEqual(m["state"], "reverted")
        self.assertEqual(sorted(m["files"]), FIX_ORDER[:3])

    def test_failed_verify_rolls_back(self):
        root, backup = fixture(self)
        changes = all_fix_changes(root)
        old = tree_bytes(root)
        real = tc_apply._sha256
        written = []

        def replace(src, dst):
            written.append(rel_of(dst))
            os.replace(src, dst)

        def fake_sha256(path):
            if written == FIX_ORDER[:2] and rel_of(path) == FIX_ORDER[1]:
                written.append("lied")
                return "0" * 64
            return real(path)

        with mock.patch.object(tc_apply, "_replace", side_effect=replace), \
                mock.patch.object(tc_apply, "_sha256", side_effect=fake_sha256):
            with self.assertRaises(ApplyError) as cm:
                tc_apply.apply(root, backup, changes)
        self.assertIn(FIX_ORDER[1], str(cm.exception))
        self.assertIn("its written text did not hash as expected", str(cm.exception))
        assert_no_old_advice(self, str(cm.exception))
        self.assertEqual(tree_bytes(root), old)
        self.assertEqual(manifest(backup)["state"], "reverted")

    def test_own_corrupt_write_gets_recovery_text(self):
        root, backup = fixture(self)
        changes = all_fix_changes(root)
        old = tree_bytes(root)
        bad = FIX_ORDER[1]

        def replace(src, dst):
            os.replace(src, dst)
            if rel_of(dst) == bad:
                Path(dst).write_bytes(b"corrupt\r\n")

        with mock.patch.object(tc_apply, "_replace", side_effect=replace):
            with self.assertRaises(ApplyError) as cm:
                tc_apply.apply(root, backup, changes)
        msg = str(cm.exception)
        self.assertTrue(msg.startswith("stopped at %s: " % bad), msg)
        self.assertIn("its written text did not hash as expected", msg)
        self.assertIn("State left at applying.", msg)
        self.assertIn(neither(backup, bad), msg)
        assert_no_old_advice(self, msg)
        now = tree_bytes(root)
        self.assertEqual(now[bad], b"corrupt\r\n")
        self.assertEqual({r: b for r, b in now.items() if r != bad}, {r: b for r, b in old.items() if r != bad})
        self.assertEqual(manifest(backup)["state"], "applying")

    def test_apply_stores_applied_text(self):
        root, backup = fixture(self)
        tc_apply.apply(root, backup, all_fix_changes(root))
        m = manifest(backup)
        self.assertEqual(m["applied_dir"], str(backup / "applied"))
        self.assertEqual(sorted(m["files"]), FIX_ORDER)
        for rel in FIX_ORDER:
            data = (backup / "applied" / rel).read_bytes()
            self.assertEqual(data, (root / rel).read_bytes(), rel)
            self.assertEqual(sha(data), m["files"][rel]["after"], rel)

        root, backup = fixture(self)
        old = tree_bytes(root)
        real = tc_apply._sha256
        target = backup / "applied" / FIX_ORDER[2]

        def fake_sha256(path):
            return "0" * 64 if Path(path) == target else real(path)

        with mock.patch.object(tc_apply, "_sha256", side_effect=fake_sha256):
            with self.assertRaises(ApplyError) as cm:
                tc_apply.apply(root, backup, all_fix_changes(root))
        self.assertIn("applied text of %s does not read back" % FIX_ORDER[2], str(cm.exception))
        self.assertFalse(getattr(cm.exception, "wrote", False))
        self.assertEqual(tree_bytes(root), old)
        self.assertFalse((backup / "manifest.json").exists())

    def test_failed_temp_write_leaves_no_temp_file(self):
        root, backup = fixture(self)
        old = tree_bytes(root)
        real = Path.write_bytes

        def partial(path, data):
            if path.name.endswith(tc_apply.TMP_SUFFIX) and "MFU-Updated" in path.parts:
                real(path, data[:5])
                raise OSError("disk full")
            return real(path, data)

        with mock.patch.object(Path, "write_bytes", partial):
            with self.assertRaises(ApplyError) as cm:
                tc_apply.apply(root, backup, all_fix_changes(root))
        self.assertIn("disk full", str(cm.exception))
        self.assertFalse([p for p in root.rglob("*") if TMP_RE.search(p.name)])
        self.assertEqual(tree_bytes(root), old)
        self.assertEqual(manifest(backup)["state"], "reverted")

    def test_own_temp_files_removed_foreign_refused(self):
        root, backup = fixture(self)
        changes = all_fix_changes(root)
        rel = FIX_ORDER[1]
        tmp = root / (rel + tc_apply.TMP_SUFFIX)
        tmp.write_bytes(b"saved by something else\r\n")
        old = tree_bytes(root)
        with self.assertRaises(ApplyError) as cm:
            tc_apply.apply(root, backup, changes)
        self.assertIn(str(tmp), str(cm.exception))
        self.assertEqual(tree_bytes(root), old)
        self.assertFalse(backup.exists())
        tmp.write_bytes(new_text(rel).encode("utf-8", "surrogateescape"))
        self.assertEqual(tc_apply.apply(root, backup, changes), [tmp])
        self.assertFalse(tmp.exists())
        self.assertEqual(manifest(backup)["state"], "applied")

        applied = tree_bytes(root)
        skipped, restored = FIX_ORDER[0], FIX_ORDER[3]
        (root / skipped).write_bytes(FIX_FILES[skipped].encode("utf-8"))
        tmp_skipped = root / (skipped + tc_apply.TMP_SUFFIX)
        tmp_restored = root / (restored + tc_apply.TMP_SUFFIX)
        tmp_skipped.write_bytes(b"saved by something else\r\n")
        tmp_restored.write_bytes(applied[restored])
        now = tree_bytes(root)
        with self.assertRaises(RevertError) as cm:
            tc_apply.revert(root, backup)
        self.assertIn(str(tmp_skipped), str(cm.exception))
        self.assertNotIn(str(tmp_restored), str(cm.exception))
        self.assertEqual(tree_bytes(root), now)
        self.assertEqual(manifest(backup)["state"], "applied")
        tmp_skipped.write_bytes(FIX_FILES[skipped].encode("utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tc_apply.main(["revert", "--root", str(root), "--backup", str(backup)])
        self.assertEqual(code, 0)
        for path in (tmp_skipped, tmp_restored):
            self.assertIn("removed this tool's own temp file %s" % path, out.getvalue())
            self.assertFalse(path.exists())
        self.assertFalse([p for p in root.rglob("*") if TMP_RE.search(p.name)])
        self.assertEqual(manifest(backup)["state"], "reverted")
        self.assertEqual(tree_bytes(root), {r: FIX_FILES[r].encode("utf-8") for r in FIX_FILES})

    def test_refused_apply_keeps_dataset_before(self):
        root, backup = fixture(self)
        changes = all_fix_changes(root)
        backup.mkdir()
        stored = backup / "dataset_before.json"
        stored.write_bytes(b'{"older": 1}')
        bent = dataclasses.replace(changes, before=dict(changes.before, **{FIX_ORDER[0]: "0" * 64}))
        code, _, err = run_cli(root, backup, "apply", changes=bent)
        self.assertEqual(code, 2)
        self.assertTrue(err.startswith("apply refused: nothing written: changed since build_changes: %s"
                                       % FIX_ORDER[0]), err)
        self.assertEqual(stored.read_bytes(), b'{"older": 1}')
        self.assertFalse((backup / "manifest.json").exists())
        code, out, err = run_cli(root, backup, "apply", changes=changes)
        self.assertEqual(code, 0, err)
        self.assertEqual(stored.read_bytes(), b"{}")
        self.assertEqual(manifest(backup)["dataset_before_sha256"], sha(b"{}"))

        root, backup = fixture(self)
        ds = root.parent / "ds.json"
        ds.write_bytes(b'{"a": 1}')
        tc_apply.apply(root, backup, all_fix_changes(root), dataset=ds)
        self.assertEqual((backup / "dataset_before.json").read_bytes(), b'{"a": 1}')
        self.assertEqual(manifest(backup)["dataset_before_sha256"], sha(b'{"a": 1}'))

    def test_second_apply_refuses(self):
        root, backup = fixture(self)
        tc_apply.apply(root, backup, all_fix_changes(root))
        applied = tree_bytes(root)
        again = make_changes(root, {rel: new_text(rel) + "more\r\n" for rel in FIX_ORDER})
        with self.assertRaises(ApplyError) as cm:
            tc_apply.apply(root, backup, again)
        self.assertIn("applied", str(cm.exception))
        self.assertEqual(tree_bytes(root), applied)
        m = manifest(backup)
        m["state"] = "applying"
        (backup / "manifest.json").write_text(json.dumps(m), encoding="utf-8")
        with self.assertRaises(ApplyError) as cm:
            tc_apply.apply(root, backup, again)
        self.assertIn("applying", str(cm.exception))
        self.assertEqual(tree_bytes(root), applied)
        tc_apply.revert(root, backup)
        tc_apply.apply(root, backup, all_fix_changes(root))
        self.assertEqual(tree_bytes(root), applied)
        self.assertEqual(manifest(backup)["state"], "applied")

    def test_apply_refuses_changed_file(self):
        snap = Snap.get()
        changes = snap["guns"]
        for rel in (GER_TECH, TITLE, ITA):
            root = snapshot_tree(self, changes)
            backup = root.parent / "backup"
            path = root / rel
            path.write_bytes(path.read_bytes() + b"# edited by another session\r\n")
            old = tree_bytes(root)
            with self.assertRaises(ApplyError, msg=rel) as cm:
                tc_apply.apply(root, backup, changes)
            self.assertIn(rel, str(cm.exception))
            self.assertEqual(tree_bytes(root), old, rel)
            self.assertFalse(backup.exists(), rel)
        root, backup = fixture(self)
        changes = all_fix_changes(root)
        (root / FIX_ORDER[3]).unlink()
        with self.assertRaises(ApplyError) as cm:
            tc_apply.apply(root, backup, changes)
        self.assertIn(FIX_ORDER[3], str(cm.exception))


class TestRevert(unittest.TestCase):
    def test_revert_restores_bytes(self):
        snap = Snap.get()
        changes = snap["guns"]
        root = snapshot_tree(self, changes)
        backup = root.parent / "backup"
        old = tree_bytes(root)
        tc_apply.apply(root, backup, changes)
        now = tree_bytes(root)
        for rel, text in changes.texts.items():
            self.assertEqual(now[rel], text.encode("utf-8", "surrogateescape"), rel)
        self.assertEqual(now[TITLE], old[TITLE])
        m = manifest(backup)
        self.assertEqual((m["state"], sorted(m["files"])), ("applied", sorted(changes.texts)))
        tc_apply.revert(root, backup)
        now = tree_bytes(root)
        self.assertEqual(now, old)
        for rel in now:
            self.assertEqual(sha(now[rel]), snap["files"][rel], rel)
        self.assertEqual(manifest(backup)["state"], "reverted")
        self.assertFalse([p for p in root.rglob("*") if TMP_RE.search(p.name)])

    def test_revert_skips_untouched_files(self):
        root, backup = fixture(self)
        old = tree_bytes(root)
        tc_apply.apply(root, backup, all_fix_changes(root))
        (root / FIX_ORDER[2]).write_bytes(old[FIX_ORDER[2]])
        calls = []
        with mock.patch.object(tc_apply, "_replace", side_effect=recorder(calls)):
            tc_apply.revert(root, backup)
        self.assertEqual(calls, [rel for rel in FIX_ORDER if rel != FIX_ORDER[2]])
        self.assertEqual(tree_bytes(root), old)
        self.assertEqual(manifest(backup)["state"], "reverted")
        calls.clear()
        with mock.patch.object(tc_apply, "_replace", side_effect=recorder(calls)):
            tc_apply.revert(root, backup)
        self.assertEqual(calls, [])
        self.assertEqual(tree_bytes(root), old)

    def test_revert_spares_edit_saved_before_restore(self):
        root, backup = fixture(self)
        old = tree_bytes(root)
        tc_apply.apply(root, backup, all_fix_changes(root))
        applied = tree_bytes(root)
        later = FIX_ORDER[3]
        saved = applied[later] + b"\t# saved by another session\r\n"
        calls = []

        def replace(src, dst):
            calls.append(rel_of(dst))
            if len(calls) == 1:
                (root / later).write_bytes(saved)
            os.replace(src, dst)

        with mock.patch.object(tc_apply, "_replace", side_effect=replace):
            with self.assertRaises(RevertError) as cm:
                tc_apply.revert(root, backup)
        msg = str(cm.exception)
        self.assertTrue(msg.startswith("stopped at %s: its hash changed just before its replace" % later), msg)
        self.assertIn(neither(backup, later), msg)
        assert_no_old_advice(self, msg)
        self.assertTrue(cm.exception.wrote)
        self.assertEqual(calls, FIX_ORDER[:3])
        now = tree_bytes(root)
        self.assertEqual(now[later], saved)
        for rel in FIX_ORDER[:3]:
            self.assertEqual(now[rel], old[rel], rel)
        self.assertEqual(now[FIX_ORDER[4]], applied[FIX_ORDER[4]])
        self.assertFalse([p for p in root.rglob("*") if TMP_RE.search(p.name)])
        self.assertEqual(manifest(backup)["state"], "applied")
        with self.assertRaises(RevertError) as cm:
            tc_apply.revert(root, backup)
        self.assertEqual(str(cm.exception), "nothing changed: " + neither(backup, later))
        self.assertEqual(tree_bytes(root), now)

    def test_revert_failure_advice_follows_the_file(self):
        root, backup = fixture(self)
        old = tree_bytes(root)
        tc_apply.apply(root, backup, all_fix_changes(root))
        applied = tree_bytes(root)
        first = FIX_ORDER[0]
        with mock.patch.object(tc_apply, "_replace", side_effect=PermissionError("locked")):
            with self.assertRaises(RevertError) as cm:
                tc_apply.revert(root, backup)
        msg = str(cm.exception)
        self.assertTrue(msg.startswith("stopped at %s: locked. Restored so far: none." % first), msg)
        self.assertIn("%s still holds the applied text: run revert again" % first, msg)
        self.assertNotIn(NEITHER, msg)
        self.assertEqual(tree_bytes(root), applied)

        def replace(src, dst):
            os.replace(src, dst)
            if rel_of(dst) == first:
                Path(dst).write_bytes(Path(dst).read_bytes() + b"# saved by another session\r\n")

        with mock.patch.object(tc_apply, "_replace", side_effect=replace):
            with self.assertRaises(RevertError) as cm:
                tc_apply.revert(root, backup)
        msg = str(cm.exception)
        self.assertTrue(msg.startswith("stopped at %s: " % first), msg)
        self.assertIn("its written text did not hash as expected", msg)
        self.assertIn(neither(backup, first), msg)
        assert_no_old_advice(self, msg)
        self.assertNotIn("run revert again", msg)
        self.assertEqual((root / first).read_bytes(), old[first] + b"# saved by another session\r\n")
        self.assertEqual(manifest(backup)["state"], "applied")

    def test_revert_refuses_changed_file(self):
        root, backup = fixture(self)
        tc_apply.apply(root, backup, all_fix_changes(root))
        foreign = root / FIX_ORDER[1]
        foreign.write_bytes(foreign.read_bytes() + b"# edited\r\n")
        now = tree_bytes(root)
        with self.assertRaises(RevertError) as cm:
            tc_apply.revert(root, backup)
        self.assertEqual(str(cm.exception), "nothing changed: " + neither(backup, FIX_ORDER[1]))
        self.assertFalse(getattr(cm.exception, "wrote", False))
        self.assertEqual(tree_bytes(root), now)
        self.assertEqual(manifest(backup)["state"], "applied")
        foreign.write_bytes(new_text(FIX_ORDER[1]).encode("utf-8", "surrogateescape"))
        (backup / "original" / FIX_ORDER[3]).unlink()
        now = tree_bytes(root)
        with self.assertRaises(RevertError) as cm:
            tc_apply.revert(root, backup)
        self.assertIn(FIX_ORDER[3], str(cm.exception))
        self.assertEqual(tree_bytes(root), now)
        self.assertEqual(manifest(backup)["state"], "applied")

    def test_status_reports_changed_since_apply(self):
        root, backup = fixture(self)
        old = tree_bytes(root)
        tc_apply.apply(root, backup, all_fix_changes(root))
        self.assertEqual(tc_apply.status(root, backup), {rel: "applied" for rel in FIX_ORDER})
        (root / FIX_ORDER[0]).write_bytes(b"edited\r\n")
        (root / FIX_ORDER[3]).write_bytes(old[FIX_ORDER[3]])
        want = {rel: "applied" for rel in FIX_ORDER}
        want[FIX_ORDER[0]] = "changed since apply"
        want[FIX_ORDER[3]] = "untouched"
        self.assertEqual(tc_apply.status(root, backup), want)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tc_apply.main(["status", "--root", str(root), "--backup", str(backup)])
        self.assertEqual(code, 0)
        for rel, label in want.items():
            self.assertIn("%s: %s" % (rel, label), out.getvalue())
        self.assertIn("applied", out.getvalue().splitlines()[0])

    def test_revert_and_status_refuse_other_root(self):
        root, backup = fixture(self)
        tc_apply.apply(root, backup, all_fix_changes(root))
        applied = tree_bytes(root)
        other = helpers.tmp_root(self)
        helpers.write_tree(other, FIX_FILES)
        old_other = tree_bytes(other)
        with self.assertRaises(RevertError) as cm:
            tc_apply.revert(other, backup)
        self.assertIn(str(root), str(cm.exception))
        self.assertIn(str(other), str(cm.exception))
        with self.assertRaises(ApplyError) as cm:
            tc_apply.status(other, backup)
        self.assertIn(str(other), str(cm.exception))
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = tc_apply.main(["status", "--root", str(other), "--backup", str(backup)])
        self.assertEqual(code, 2)
        self.assertTrue(err.getvalue().startswith("status refused: "), err.getvalue())
        self.assertEqual(tree_bytes(other), old_other)
        self.assertEqual(tree_bytes(root), applied)
        self.assertEqual(manifest(backup)["state"], "applied")

        same = Path(str(root.parent).upper()) / root.name
        self.assertEqual(tc_apply.status(same, backup), {rel: "applied" for rel in FIX_ORDER})
        tc_apply.revert(same, backup)
        self.assertEqual(manifest(backup)["state"], "reverted")
        self.assertEqual(tree_bytes(root), {r: FIX_FILES[r].encode("utf-8") for r in FIX_FILES})


class TestCli(unittest.TestCase):
    def test_cli_plan_apply_status_revert_on_snapshot_copy(self):
        snap = Snap.get()
        root = helpers.tmp_root(self)
        copy_inputs(root)
        backup, dataset = root.parent / "backup", root.parent / "dataset" / "before.json"
        args = ["--root", str(root), "--backup", str(backup), "--dataset", str(dataset)]
        old = tree_bytes(root)

        def run(*argv):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = tc_apply.main(list(argv) + args)
            return code, out.getvalue(), err.getvalue()

        code, out, _ = run("plan")
        self.assertEqual(code, 0)
        self.assertEqual(tree_bytes(root), old)
        self.assertFalse(backup.exists())
        self.assertTrue(dataset.is_file())
        self.assertIn("gun_renames=229", out)
        self.assertIn("clones_added=547", out)
        self.assertIn("gun_copies_exact=319 gun_copies_shared=15", out)
        self.assertIn("%s: clone_sprites_added=2\n" % tc_paths.GFX_FILES["vickers"], out)
        self.assertNotIn("(no count)", out)
        self.assertIn("%s line 46: tank_medium_cannon_2" % USA_AI, out)
        pristine_sha = sha(PRISTINE_DS.read_bytes())
        self.assertIn("dataset equality (rows 2, 5, 6 use a valid baseline): built %s, %s %s: equal"
                      % (pristine_sha, PRISTINE_DS, pristine_sha), out)
        self.assertIn("input files whose bytes differ from %s: 0\n" % (tc_paths.SNAPSHOT_ROOT / "snapshot.json"), out)
        code, out, _ = run("plan", "--no-guns")
        self.assertEqual(code, 0)
        self.assertNotIn("gun_", out.split("totals:", 1)[1].split("\n", 1)[0])

        code, out, _ = run("apply")
        self.assertEqual(code, 0)
        self.assertLess(out.index("input files whose bytes differ"), out.index("applied %d files" % len(snap["guns"].texts)))
        self.assertEqual((backup / "dataset_before.json").read_bytes(), dataset.read_bytes())
        self.assertEqual(manifest(backup)["dataset_before_sha256"], sha(dataset.read_bytes()))
        now = tree_bytes(root)
        changes = snap["guns"]
        self.assertEqual(sorted(r for r in now if now[r] != old[r]), sorted(changes.texts))
        for rel, text in changes.texts.items():
            self.assertEqual(now[rel], text.encode("utf-8", "surrogateescape"), rel)
            self.assertIn("%s before=%s after=%s" % (rel, sha(old[rel]), sha(now[rel])), out)
        stored = (backup / "dataset_before.json").read_bytes()

        code, out, _ = run("status")
        self.assertEqual(code, 0)
        self.assertEqual(out.count(": applied\n"), len(changes.texts))
        code, _, err = run("apply")
        self.assertEqual(code, 2)
        self.assertIn("applied", err)
        self.assertEqual((backup / "dataset_before.json").read_bytes(), stored)
        self.assertEqual(tree_bytes(root), now)

        code, out, _ = run("revert")
        self.assertEqual(code, 0)
        self.assertEqual(tree_bytes(root), old)
        self.assertEqual(manifest(backup)["state"], "reverted")
        code, out, _ = run("status")
        self.assertEqual(out.count(": untouched\n"), len(changes.texts))

    def test_cli_says_refused_or_failed(self):
        root, backup = fixture(self)
        changes = all_fix_changes(root)

        def replace(src, dst):
            if rel_of(dst) == FIX_ORDER[2]:
                raise OSError("disk full")
            os.replace(src, dst)

        with mock.patch.object(tc_apply, "_replace", side_effect=replace):
            code, _, err = run_cli(root, backup, "apply", changes=changes)
        self.assertEqual(code, 2)
        self.assertTrue(err.startswith("apply failed: stopped at %s: disk full. Restored 2 file(s)." % FIX_ORDER[2]), err)
        self.assertEqual(manifest(backup)["state"], "reverted")
        code, _, err = run_cli(root, backup, "apply", changes=changes)
        self.assertEqual(code, 0, err)
        code, _, err = run_cli(root, backup, "apply", changes=changes)
        self.assertEqual(code, 2)
        self.assertTrue(err.startswith("apply refused: %s holds a manifest in state applied" % (backup / "manifest.json")),
                        err)

        (root / FIX_ORDER[1]).write_bytes(b"edited\r\n")
        code, _, err = run_cli(root, backup, "revert")
        self.assertEqual(code, 2)
        self.assertEqual(err, "revert refused: nothing changed: %s\n" % neither(backup, FIX_ORDER[1]))
        (root / FIX_ORDER[1]).write_bytes(new_text(FIX_ORDER[1]).encode("utf-8", "surrogateescape"))
        with mock.patch.object(tc_apply, "_replace", side_effect=PermissionError("locked")):
            code, _, err = run_cli(root, backup, "revert")
        self.assertEqual(code, 2)
        self.assertTrue(err.startswith("revert failed: stopped at %s: locked." % FIX_ORDER[0]), err)
        code, out, err = run_cli(root, backup, "revert")
        self.assertEqual(code, 0, err)
        self.assertEqual(manifest(backup)["state"], "reverted")

    def test_cli_reports_runtime_and_os_errors(self):
        root, backup = fixture(self)
        for exc in (RuntimeError("build_dataset.py failed with exit 1"), OSError("disk full")):
            err = io.StringIO()
            with mock.patch.object(tc_dataset, "build", side_effect=exc), contextlib.redirect_stderr(err), \
                    contextlib.redirect_stdout(io.StringIO()):
                code = tc_apply.main(["plan", "--root", str(root), "--backup", str(backup),
                                      "--dataset", str(root.parent / "ds" / "before.json")])
            self.assertEqual(code, 2)
            self.assertEqual(err.getvalue(), "plan refused: %s\n" % exc)
        real = tc_apply._write_json

        def write_json(path, value):
            if value.get("state") == "applied":
                raise OSError("disk full")
            return real(path, value)

        with mock.patch.object(tc_apply, "_write_json", side_effect=write_json):
            code, _, err = run_cli(root, backup, "apply", changes=all_fix_changes(root))
        self.assertEqual((code, err), (2, "apply failed: disk full\n"))
        self.assertEqual(manifest(backup)["state"], "applying")

    def test_cli_refuses_reference_dataset_paths(self):
        root = helpers.tmp_root(self)
        backup = root.parent / "backup"
        bad = (PRISTINE_DS, Path(str(PRISTINE_DS).upper()), tc_paths.DATASET_DIR / "x" / ".." / "pristine.json",
               tc_paths.SNAPSHOT_ROOT / "before.json", tc_paths.SNAPSHOT_ROOT / "dataset" / "before.json",
               root / "before.json", root / "common" / "before.json")
        for path in bad:
            for command in ("plan", "apply"):
                err = io.StringIO()
                with mock.patch.object(tc_dataset, "build", side_effect=AssertionError("the build must not run")), \
                        contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                    code = tc_apply.main([command, "--root", str(root), "--backup", str(backup), "--dataset", str(path)])
                self.assertEqual(code, 2, (command, path))
                self.assertTrue(err.getvalue().startswith("%s refused: --dataset " % command), err.getvalue())
        self.assertFalse(backup.exists())
        err = io.StringIO()
        with mock.patch.object(tc_dataset, "build", side_effect=RuntimeError("stub build")), \
                contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = tc_apply.main(["plan", "--root", str(root), "--backup", str(backup),
                                  "--dataset", str(root.parent / "before.json")])
        self.assertEqual((code, err.getvalue()), (2, "plan refused: stub build\n"))

    def test_drift_lines_name_a_drifted_input(self):
        root = helpers.tmp_root(self)
        copy_inputs(root)
        drifted = "events/" + sorted(p.name for p in (root / "events").glob("*.txt"))[0]
        (root / drifted).write_bytes((root / drifted).read_bytes() + b"# drift\r\n")
        (root / "events" / "zz_new.txt").write_bytes(b"x\r\n")
        (root / tc_paths.GFX_FILES["vickers"]).unlink()
        lines = tc_apply.drift_lines(root, PRISTINE_DS)
        pristine_sha = sha(PRISTINE_DS.read_bytes())
        self.assertEqual(lines[0], "dataset equality (rows 2, 5, 6 use a valid baseline): built %s, %s %s: equal"
                         % (pristine_sha, PRISTINE_DS, pristine_sha))
        self.assertEqual(lines[1:], ["input files whose bytes differ from %s: 3" % (tc_paths.SNAPSHOT_ROOT / "snapshot.json"),
                                     "  %s (bytes differ)" % drifted,
                                     "  events/zz_new.txt (not in the snapshot)",
                                     "  %s (not found where I looked)" % tc_paths.GFX_FILES["vickers"]])
        other = root.parent / "other.json"
        other.write_bytes(b"{}")
        self.assertTrue(tc_apply.drift_lines(root, other)[0].endswith(": differ"))


if __name__ == "__main__":
    unittest.main()
