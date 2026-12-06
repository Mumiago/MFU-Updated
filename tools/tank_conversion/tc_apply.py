"""Guarded apply and revert of the tank conversion (spec 6.6, 13.7; plan Task 9).

build_changes runs every transform of Tasks 5 to 8 and, with guns, 8A to 8D on the files under a root, counts what each
transform changed, and returns the new texts with the SHA-256 of every file it read. It writes nothing.
apply writes those texts with a backup of the original and of the applied text and a manifest, only when every file
still hashes as build_changes read it, and rolls back only its own writes on a failure. revert restores the files that
still hold this tool's text. status reports each manifest file as untouched, applied or changed since apply.

CLI:
    python -B tc_apply.py plan|apply|revert|status [--root PATH] [--backup DIR] [--dataset FILE] [--no-guns]
plan builds a fresh dataset (default DATASET_DIR/before.json), runs build_changes and prints the stats per file and
the drift report (drift_lines). apply does the same, then applies with the dataset stored as
<backup>/dataset_before.json. Defaults: MOD_ROOT, APPLY_DIR. --dataset may not name DATASET_DIR/pristine.json or a
path under SNAPSHOT_ROOT or the root. The CLI prints "<command> refused:" when nothing was written and
"<command> failed:" when an error came after writing began.
"""
import argparse
import contextlib
import datetime
import difflib
import hashlib
import json
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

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
from tc_text import PreconditionError  # noqa: E402

STAT_KEYS = ("clones_added", "discount_lines", "swapped_lines", "inherit_replaced", "lines_deleted", "design_renames",
             "clone_sprites_added", "clone_loc_lines_added", "gun_copies_added", "gun_copies_exact", "gun_copies_shared",
             "gun_unlock_tokens", "gun_renames", "gun_bars", "gun_sprites_added", "gun_loc_lines_added",
             "ai_allowed_leftovers")
DESIGN_DIRS = ("history/countries", "common/ai_equipment", "common/national_focus", "common/special_projects",
               "common/decisions", "common/technologies")
AI_DIR = "common/ai_equipment/"
ALLOWED_KEY = "allowed_modules"
MANIFEST = "manifest.json"
ORIGINAL_DIR = "original"
APPLIED_DIR = "applied"
DATASET_BEFORE = "dataset_before.json"
DATASET_SHA = "dataset_before_sha256"
PRISTINE_DATASET = tc_paths.DATASET_DIR / "pristine.json"
SNAPSHOT_MANIFEST = tc_paths.SNAPSHOT_ROOT / tc_dataset.SNAPSHOT_FILE
EQUALITY = "dataset equality (rows 2, 5, 6 use a valid baseline)"
TMP_SUFFIX = ".tc_apply.tmp"
APPLYING, APPLIED, REVERTED = "applying", "applied", "reverted"
UNTOUCHED, CHANGED = "untouched", "changed since apply"

_CONVERT_RE = re.compile(r"(?m)^[ \t]*convert_cost_ic[ \t]*=")
_BAR_RE = re.compile(r"(?m)^[ \t]*forbid_equipment_type_exact_match[ \t]*=[ \t]*armor(?![^\s#])")
_BLOCK_KEY_RE = re.compile(r'(?m)^[ \t]*([^\s#{}="]+)[ \t]*=[ \t]*\{')
_MAIN_SLOT_RE = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|(?<![^\s{}=])main_armament_slot\s*=\s*"?([^\s{}=#"]+)')
_SPRITE_RE = re.compile(r'"GFX_EMI_([^"\r\n]*)"')
_INHERIT_RE = re.compile(r"(?m)^[ \t]*module_slots[ \t]*=[ \t]*inherit(?![^\s#])")
_WORD_RE = re.compile(r"#[^\n]*|([^\s#{}]+)")


class ApplyError(Exception):
    """apply refused or failed; the message names every file it did not restore. wrote is true when writing began."""
    wrote = False


class RevertError(Exception):
    """revert refused or failed; the message names the files. wrote is true when writing began."""
    wrote = False


@contextlib.contextmanager
def _writing():
    """Mark any exception raised inside as raised after writing began (exc.wrote = True)."""
    try:
        yield
    except Exception as exc:
        exc.wrote = True
        raise


@dataclass(frozen=True)
class Changes:
    """texts: new text per relative path (only files that change). before: SHA-256 of the bytes build_changes read,
    per path, read-only inputs included. stats: per changed path, a count per STAT_KEYS. design_paths: the files the
    gun rename plan names."""
    texts: dict
    before: dict
    stats: dict
    design_paths: frozenset


def _replace(src, dst):
    os.replace(src, dst)


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _hash_or_none(path):
    try:
        return _sha256(path)
    except FileNotFoundError:
        return None


@contextlib.contextmanager
def _named(rel):
    """Raise a PreconditionError or ValueError again with rel in front of its message."""
    try:
        yield
    except PreconditionError as exc:
        raise PreconditionError("%s: %s" % (rel, exc)) from exc
    except ValueError as exc:
        raise ValueError("%s: %s" % (rel, exc)) from exc


def _words_re(names):
    names = sorted(set(names), key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:%s)(?!\w)" % "|".join(map(re.escape, names))) if names else None


def _count(pattern, text):
    return len(pattern.findall(text)) if pattern is not None else 0


def _block_keys(text, names):
    """Lines that open a block `<name> = {` for one of names."""
    return sum(m.group(1) in names for m in _BLOCK_KEY_RE.finditer(text))


def _main_slot_values(text, names):
    """main_armament_slot assignments whose value is one of names, outside comments and strings."""
    return sum(bool(m.group(1)) and m.group(1) in names for m in _MAIN_SLOT_RE.finditer(text))


def _sprites(text, names):
    return sum(m.group(1) in names for m in _SPRITE_RE.finditer(text))


def _line_ops(before, after):
    a, b = before.splitlines(True), after.splitlines(True)
    return a, difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()


def _changed_lines(before, after):
    """The lines of before that a line diff marks replaced or deleted."""
    a, ops = _line_ops(before, after)
    return [line for tag, i1, i2, _, _ in ops if tag in ("replace", "delete") for line in a[i1:i2]]


def _deleted_lines(before, after):
    _, ops = _line_ops(before, after)
    return sum(max(0, (i2 - i1) - (j2 - j1)) for tag, i1, i2, j1, j2 in ops if tag in ("replace", "delete"))


def _unlock_tokens(text, names):
    """Words of the enable_equipment_modules blocks that are one of names."""
    return sum(text[s:e] in names for blk in tc_techs._unlock_blocks(text) for s, e in tc_techs._unlock_words(text, blk))


def _named_blocks(text, name, start=0, end=None):
    out = []
    for blk in tc_text.all_blocks(text, start, end):
        if blk.name == name:
            out.append(blk)
        else:
            out.extend(_named_blocks(text, name, blk.open + 1, blk.end - 1))
    return out


def ai_leftovers(text, plain):
    """(line number, word) for each word of an allowed_modules block in text that names one of plain, in file order."""
    out = []
    for blk in _named_blocks(text, ALLOWED_KEY):
        for m in _WORD_RE.finditer(text, blk.open + 1, blk.end - 1):
            if m.group(1) in plain:
                out.append((tc_text.line_no(text, m.start(1)), m.group(1)))
    return out


def missing_titles(loc_text, gplan, ds):
    """The families of the plan's copies (each copy's original category, read from ds) whose
    `EQ_MOD_CAT_<family>_TITLE` line is not in loc_text. Sorted."""
    families = {ds["modules"][c.gun]["category"] for c in gplan.copies}
    return sorted(f for f in families
                  if not re.search(r"(?m)^[ \t]*%s:" % re.escape("EQ_MOD_CAT_%s_TITLE" % f), loc_text))


class _Job:
    """The files build_changes read, their hashes, their new texts and their stats."""

    def __init__(self, root):
        self.root = root
        self.before, self.source, self.out, self.stats, self.seen = {}, {}, {}, {}, {}

    def read(self, rel):
        key = os.path.normcase(os.path.abspath(str(self.root / rel)))
        if key in self.seen:
            raise PreconditionError("%s: the same file as %s, which was read already" % (rel, self.seen[key]))
        self.seen[key] = rel
        data = (self.root / rel).read_bytes()
        self.before[rel] = hashlib.sha256(data).hexdigest()
        self.source[rel] = data.decode("utf-8", "surrogateescape")
        return self.source[rel]

    def stat(self, rel):
        return self.stats.setdefault(rel, dict.fromkeys(STAT_KEYS, 0))


def _module_files(job, plan, gplan, ds):
    main_rel, vick_rel = tc_paths.MODULE_FILES
    main, vick = job.read(main_rel), job.read(vick_rel)
    with _named("%s, %s" % (main_rel, vick_rel)):
        new_main, new_vick = tc_modules.transform_modules(main, vick, plan)
    for rel, old, new in ((main_rel, main, new_main), (vick_rel, vick, new_vick)):
        job.stat(rel)["discount_lines"] += _count(_CONVERT_RE, new) - _count(_CONVERT_RE, old)
    if gplan is not None:
        with _named(main_rel):
            out = tc_gunmods.transform_gun_modules(new_main, gplan, tc_guns.non_plain_types(ds))
        names = {c.name for c in gplan.copies}
        shared = {c.name for c in gplan.copies if c.shared}
        s = job.stat(main_rel)
        for key, group in (("gun_copies_added", names), ("gun_copies_exact", names - shared),
                           ("gun_copies_shared", shared)):
            s[key] += _block_keys(out, group) - _block_keys(new_main, group)
        s["gun_bars"] += _count(_BAR_RE, out) - _count(_BAR_RE, new_main)
        new_main = out
    job.out[main_rel], job.out[vick_rel] = new_main, new_vick


def _chassis_file(job, plan, gplan):
    rel = tc_paths.CHASSIS_FILE
    text = job.read(rel)
    stages = [lambda t: tc_chassis.transform_chassis(t, plan)]
    if gplan is not None:
        stages.append(lambda t: tc_gunmods.transform_gun_chassis(t, gplan))
    s = job.stat(rel)
    with _named(rel):
        for stage in stages:
            new = stage(text)
            s["inherit_replaced"] += _count(_INHERIT_RE, text) - _count(_INHERIT_RE, new)
            s["swapped_lines"] += sum(not _INHERIT_RE.match(line) for line in _changed_lines(text, new))
            text = new
    job.out[rel] = text


class _Designs:
    """Technology files, light sites and the gun rename plan's design files."""

    def __init__(self, job, plan, gplan, ds):
        self.job, self.plan, self.gplan = job, plan, gplan
        self.clones = _words_re(v.name for v in plan.variants if v.is_clone)
        if gplan is not None:
            self.guns = {c.gun for c in gplan.copies}
            self.copies = {c.name for c in gplan.copies}
            self.plain = set(tc_guns.plain_guns(ds))
            self.renamed = gplan.design_paths
        else:
            self.renamed = frozenset()

    def _clone_delta(self, old, new):
        return _count(self.clones, new) - _count(self.clones, old)

    def _rename(self, rel, text):
        new = tc_designs.rename_designs(rel, text, self.gplan)
        s = self.job.stat(rel)
        s["gun_renames"] += _main_slot_values(new, self.copies) - _main_slot_values(text, self.copies)
        if rel.startswith(AI_DIR):
            s["ai_allowed_leftovers"] = len(ai_leftovers(new, self.plain))
        return new

    def tech(self, rel):
        text = self.job.read(rel)
        s = self.job.stat(rel)
        with _named(rel):
            new = tc_techs.transform_unlocks(text, self.plan)
            s["clones_added"] += self._clone_delta(text, new)
            text = new
            if self.gplan is not None:
                new = tc_designs.transform_gun_unlocks(text, self.gplan)
                if new != text:
                    s["gun_unlock_tokens"] += _unlock_tokens(text, self.guns)
                text = new
            new = tc_techs.patch_designs(rel, text, self.plan)
            if new != text:
                s["lines_deleted"] += _deleted_lines(text, new)
                s["design_renames"] += self._clone_delta(text, new)
            text = new
            if rel in self.renamed:
                text = self._rename(rel, text)
        self.job.out[rel] = text

    def light_site(self, rel):
        text = self.job.read(rel)
        with _named(rel):
            new = tc_techs.patch_light_sites(rel, text, self.plan)
            self.job.stat(rel)["design_renames"] += self._clone_delta(text, new)
            text = new
            if rel in self.renamed:
                text = self._rename(rel, text)
        self.job.out[rel] = text

    def design(self, rel):
        text = self.job.read(rel)
        with _named(rel):
            self.job.out[rel] = self._rename(rel, text)


def _asset_files(job, plan, gplan, ds):
    clones = {n for v in plan.variants if v.is_clone for n in (v.name, v.category)}
    for which in ("main", "vickers"):
        rel = tc_paths.GFX_FILES[which]
        text = job.read(rel)
        with _named(rel):
            new = tc_assets.transform_gfx(text, plan, which)
            job.stat(rel)["clone_sprites_added"] += _sprites(new, clones) - _sprites(text, clones)
            text = new
            if gplan is not None and which == "main":
                names = {n for c in gplan.copies for n in (c.name, c.category)}
                new = tc_assets.transform_gun_gfx(text, gplan)
                job.stat(rel)["gun_sprites_added"] += _sprites(new, names) - _sprites(text, names)
                text = new
        job.out[rel] = text
    rel = tc_paths.LOC_FILE
    text = job.read(rel)
    with _named(rel):
        new = tc_assets.transform_loc(text, plan)
    job.stat(rel)["clone_loc_lines_added"] += new.count("\n") - text.count("\n")
    text = new
    if gplan is not None:
        source = job.read(tc_paths.TITLE_SOURCE_FILE)
        with _named(tc_paths.TITLE_SOURCE_FILE):
            family_titles = tc_assets.read_titles(source, missing_titles(text, gplan, ds))
        with _named(rel):
            new = tc_assets.transform_gun_loc(text, gplan, family_titles)
        job.stat(rel)["gun_loc_lines_added"] += new.count("\n") - text.count("\n")
        text = new
    job.out[rel] = text


def _check_renames(job, gplan):
    """Raise when a design path's gun_renames differs from the number of the plan's Renames with that path."""
    want = Counter(r.path for r in gplan.renames)
    done = {rel for rel, s in job.stats.items() if s["gun_renames"]}
    for rel in sorted(set(want) | set(gplan.design_paths) | done):
        got = job.stats.get(rel, {}).get("gun_renames", 0)
        if got != want[rel]:
            raise PreconditionError("%s: gun_renames %d, but the rename plan holds %d Rename(s) with this path"
                                    % (rel, got, want[rel]))


def build_changes(root, ds, guns=True):
    """The new texts of every file the tool changes under root, for the before dataset ds. With guns false the gun
    layer (Tasks 8A to 8D) is left out and TITLE_SOURCE_FILE is not read. Writes nothing.
    Raises PreconditionError or ValueError with the file's path in front when a transform refuses its input, and
    PreconditionError when a design path did not get exactly its Renames."""
    root = Path(root)
    plan = tc_model.build_plan(ds)
    gplan = tc_guns.build_gun_plan(ds, plan) if guns else None
    job = _Job(root)
    _module_files(job, plan, gplan, ds)
    _chassis_file(job, plan, gplan)
    designs = _Designs(job, plan, gplan, ds)
    for rel in tc_paths.TECH_FILES:
        designs.tech(rel)
    for rel in tc_paths.LIGHT_SITE_FILES:
        designs.light_site(rel)
    _asset_files(job, plan, gplan, ds)
    for rel in sorted(designs.renamed - set(tc_paths.TECH_FILES) - set(tc_paths.LIGHT_SITE_FILES)):
        designs.design(rel)
    if gplan is not None:
        _check_renames(job, gplan)
    texts = {rel: text for rel, text in sorted(job.out.items()) if text != job.source[rel]}
    return Changes(texts=texts, before=dict(job.before), stats={rel: job.stats.get(rel, dict.fromkeys(STAT_KEYS, 0))
                                                                   for rel in texts},
                   design_paths=gplan.design_paths if gplan is not None else frozenset())


def _plain_rel(rel):
    """A relative path with forward slashes, no drive, no empty, `.` or `..` part."""
    return (isinstance(rel, str) and rel and "\\" not in rel and ":" not in rel and not rel.startswith("/")
            and all(part not in ("", ".", "..") for part in rel.split("/")))


def _is_design_dir(rel):
    return rel.startswith(tuple(d + "/" for d in DESIGN_DIRS))


def _path_problems(paths, design_paths):
    """Why each path may not be written: not plain, or neither in ALLOWED_PATHS nor a design path of the plan."""
    bad = []
    for rel in sorted(design_paths, key=str):
        if not _plain_rel(rel) or not _is_design_dir(rel):
            bad.append("%s (a design path must lie under %s)" % (rel, ", ".join(DESIGN_DIRS)))
    for rel in sorted(paths, key=str):
        if not _plain_rel(rel):
            bad.append("%s (not a plain relative path)" % (rel,))
        elif rel not in tc_paths.ALLOWED_PATHS and rel not in design_paths:
            bad.append("%s (not an allowed path and not a design path of the plan)" % rel)
    seen = {}
    for rel in sorted(p for p in paths if _plain_rel(p)):
        key = os.path.normcase(rel)
        if key in seen:
            bad.append("%s (the same file as %s)" % (rel, seen[key]))
        seen[key] = rel
    return bad


def _tmp(path):
    return path.with_name(path.name + TMP_SUFFIX)


def _norm(path):
    return os.path.normcase(os.path.realpath(str(path)))


def _under(path, base):
    p, b = _norm(path), _norm(base)
    return p == b or p.startswith(b.rstrip(os.sep) + os.sep)


def output_problem(path, root):
    """Why a built dataset may not be written to path, or None: path is DATASET_DIR/pristine.json or lies under
    SNAPSHOT_ROOT or root (each compared resolved and with os.path.normcase)."""
    if _norm(path) == _norm(PRISTINE_DATASET):
        return "%s is the reference dataset %s" % (path, PRISTINE_DATASET)
    for base, what in ((tc_paths.SNAPSHOT_ROOT, "the snapshot folder"), (root, "the mod root")):
        if _under(path, base):
            return "%s lies under %s %s" % (path, what, base)
    return None


def neither_text(rel, backup_dir):
    """The recovery advice for a manifest file that holds neither its before nor its after text."""
    backup_dir = Path(backup_dir)
    return ("%s holds neither the before nor the after text (another session's edit or a failed write). Do not copy "
            "the original over it: copy it aside first and follow plan Task 11 Step 3. original: %s; applied text: %s"
            % (rel, backup_dir / ORIGINAL_DIR / rel, backup_dir / APPLIED_DIR / rel))


def _advice(root, backup_dir, rel, entry, step):
    """What to do with a manifest file after a failed write, read from the hash it holds now. step is the command
    that restores a file at its after or before text ("run revert" or "run revert again")."""
    h = _hash_or_none(Path(root) / rel)
    if h == entry["after"]:
        return "%s still holds the applied text: %s" % (rel, step)
    if h == entry["before"]:
        return "%s holds its before text: %s" % (rel, step)
    return neither_text(rel, backup_dir)


class _Changed(Exception):
    """A file no longer held the hash this tool last saw, just before its replace."""


def _swap(path, data, current):
    """Write data to a temp file, check that path still hashes to current, then _replace path with the temp file.
    Raises _Changed, with path untouched, when the hash differs. Any failure removes the temp file. A small window
    between that hash and the replace remains (no file lock)."""
    tmp = _tmp(path)
    try:
        tmp.write_bytes(data)
        now = _hash_or_none(path)
        if now != current:
            raise _Changed("its hash changed just before its replace (hash %s, expected %s); left alone"
                           % (now, current))
        _replace(tmp, path)
    except BaseException:
        if tmp.exists():
            tmp.unlink()
        raise


def _verify(path, expected):
    got = _hash_or_none(path)
    if got != expected:
        raise ApplyError("%s: its written text did not hash as expected (hash %s, expected %s)" % (path, got, expected))


def _put(path, data, expected, current):
    """_swap, then check that path hashes to expected."""
    _swap(path, data, current)
    _verify(path, expected)


def _write_json(path, value):
    tmp = _tmp(path)
    tmp.write_text(json.dumps(value, indent=1, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)


def _read_manifest(backup_dir, error):
    path = Path(backup_dir) / MANIFEST
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise error("%s is not readable: %s" % (path, exc)) from None


def _refuse_running(backup_dir):
    manifest = _read_manifest(backup_dir, ApplyError)
    if manifest is not None and manifest.get("state") in (APPLYING, APPLIED):
        raise ApplyError("%s holds a manifest in state %s; revert it first" % (Path(backup_dir) / MANIFEST,
                                                                             manifest.get("state")))


def _rollback(root, backup_dir, files, replaced):
    """Restore each file whose hash equals its after hash. Returns (touched, restored, foreign, failed): touched holds
    the files this run replaced or that hold its after text, foreign the files with neither hash, failed maps a
    file whose restore failed to the reason."""
    touched, restored, foreign, failed = set(replaced), [], [], {}
    for rel in sorted(files):
        h = _hash_or_none(root / rel)
        if h == files[rel]["after"]:
            touched.add(rel)
            try:
                data = (backup_dir / ORIGINAL_DIR / rel).read_bytes()
                if hashlib.sha256(data).hexdigest() != files[rel]["before"]:
                    raise ApplyError("its backup does not hash to the before hash")
                _put(root / rel, data, files[rel]["before"], files[rel]["after"])
                restored.append(rel)
            except Exception as exc:
                failed[rel] = str(exc)
        elif h != files[rel]["before"]:
            foreign.append(rel)
    return touched, restored, foreign, failed


def _store(dst, data, want, what):
    """Write data to dst (a backup file) and check that it reads back with the hash want."""
    tc_paths.ensure_dir(dst.parent)
    dst.write_bytes(data)
    if _hash_or_none(dst) != want:
        raise ApplyError("nothing written in the mod: %s does not read back" % what)


def _temp_files(root, hashes):
    """(own, foreign): the temp files next to the paths of hashes ({rel: (before, after)}). own holds those whose
    bytes hash to their path's before or after hash (provably this tool's own, left by a hard kill), foreign the
    others."""
    own, foreign = [], []
    for rel in sorted(hashes):
        tmp = _tmp(Path(root) / rel)
        if tmp.exists():
            h = _hash_or_none(tmp) if tmp.is_file() else None
            (own if h in hashes[rel] else foreign).append(tmp)
    return own, foreign


def _remove(paths):
    for p in paths:
        p.unlink()


def apply(root, backup_dir, changes, dataset=None):
    """Write changes.texts under root, with the originals (original/), the applied texts (applied/) and
    manifest.json in backup_dir. dataset, when given, is the before dataset file: it is copied to
    backup_dir/dataset_before.json only once every refusal check has passed, and its SHA-256 goes into the manifest.
    Refuses (ApplyError, nothing written in the mod) a root not named MFU-Updated, a path outside ALLOWED_PATHS and
    the plan's design paths, a design path outside DESIGN_DIRS, a manifest in state applying or applied, any file
    whose hash is not changes.before, a temp file that holds neither the before nor the after text, and a backup that
    does not read back. A temp file that holds one of them is this tool's own and is removed.
    Each file must still hash to its before hash right before its replace, or the run fails. On a failure it restores
    only files that still hold this run's text, names every file that holds neither the before nor the after text,
    keeps in the manifest only the files this run touched, and raises ApplyError with wrote = True. The state becomes
    reverted when every touched file is back at its before hash, else it stays applying.
    Returns the temp files it removed."""
    root, backup_dir = Path(root), Path(backup_dir)
    try:
        tc_paths.assert_mfu_root(root)
    except ValueError as exc:
        raise ApplyError(str(exc)) from None
    bad = _path_problems(changes.texts, frozenset(changes.design_paths))
    bad += ["%s (no before hash)" % rel for rel in sorted(changes.texts, key=str) if rel not in changes.before]
    bad += ["%s (not a plain relative path)" % (rel,) for rel in sorted(changes.before, key=str)
            if not _plain_rel(rel) and rel not in changes.texts]
    if bad:
        raise ApplyError("nothing written: " + "; ".join(bad))
    _refuse_running(backup_dir)
    changed = [rel for rel in sorted(changes.before) if _hash_or_none(root / rel) != changes.before[rel]]
    if changed:
        raise ApplyError("nothing written: changed since build_changes: " + ", ".join(changed))
    entries = {}
    for rel in sorted(changes.texts):
        data = changes.texts[rel].encode("utf-8", "surrogateescape")
        after = hashlib.sha256(data).hexdigest()
        if after != changes.before[rel]:
            entries[rel] = (data, after)
    if not entries:
        raise ApplyError("nothing written: no text differs from its file")
    own, foreign = _temp_files(root, {rel: (changes.before[rel], entries[rel][1]) for rel in entries})
    if foreign:
        raise ApplyError("nothing written: temp files that hold neither the before nor the after text exist: "
                         + ", ".join(map(str, foreign)))

    files = {}
    for rel in entries:
        data = (root / rel).read_bytes()
        if hashlib.sha256(data).hexdigest() != changes.before[rel]:
            raise ApplyError("nothing written in the mod: %s changed during the backup" % rel)
        _store(backup_dir / ORIGINAL_DIR / rel, data, changes.before[rel], "the backup of %s" % rel)
        _store(backup_dir / APPLIED_DIR / rel, entries[rel][0], entries[rel][1], "the applied text of %s" % rel)
        files[rel] = {"before": changes.before[rel], "after": entries[rel][1]}
    manifest = {"state": APPLYING, "root": str(root), "started_utc": datetime.datetime.now(datetime.timezone.utc)
                .isoformat(), "applied_dir": str(backup_dir / APPLIED_DIR), "files": files}
    if dataset is not None:
        manifest[DATASET_SHA] = _copy_file(dataset, backup_dir / DATASET_BEFORE)
    _remove(own)
    _write_json(backup_dir / MANIFEST, manifest)

    with _writing():
        current, replaced = None, []
        try:
            for rel in sorted(entries):
                current = rel
                _swap(root / rel, entries[rel][0], files[rel]["before"])
                replaced.append(rel)
                _verify(root / rel, entries[rel][1])
        except Exception as exc:
            touched, restored, foreign, failed = _rollback(root, backup_dir, files, replaced)
            left = [rel for rel in sorted(touched) if _hash_or_none(root / rel) != files[rel]["before"]]
            manifest["files"] = {rel: files[rel] for rel in sorted(touched)}
            manifest["state"] = APPLYING if left else REVERTED
            _write_json(backup_dir / MANIFEST, manifest)
            msg = "stopped at %s: %s. Restored %d file(s)." % (current, exc, len(restored))
            others = [rel for rel in foreign if rel not in touched]
            if others:
                msg += " Left alone: %s." % "; ".join("%s: no action needed: this run never wrote it" % rel
                                                     for rel in others)
            if left:
                msg += " State left at applying. %s." % "; ".join(
                    "%s%s" % (_advice(root, backup_dir, rel, files[rel], "run revert"),
                              " (its restore failed: %s)" % failed[rel] if rel in failed else "") for rel in left)
            raise ApplyError(msg) from exc
        manifest["state"] = APPLIED
        _write_json(backup_dir / MANIFEST, manifest)
    return own


def _manifest_files(backup_dir, error):
    manifest = _read_manifest(backup_dir, error)
    if manifest is None:
        raise error("no manifest at %s" % (Path(backup_dir) / MANIFEST))
    files = manifest.get("files")
    if not isinstance(files, dict):
        raise error("%s holds no files table" % (Path(backup_dir) / MANIFEST))
    bad = [rel for rel in sorted(files, key=str) if not _plain_rel(rel)
           or (rel not in tc_paths.ALLOWED_PATHS and not _is_design_dir(rel))]
    if bad:
        raise error("%s names paths the tool may not write: %s" % (Path(backup_dir) / MANIFEST, ", ".join(bad)))
    return manifest, files


def _check_root(root, manifest, backup_dir, error):
    """Raise error unless root is the root the manifest records (resolved, os.path.normcase)."""
    recorded = manifest.get("root")
    if not isinstance(recorded, str) or _norm(recorded) != _norm(root):
        raise error("%s records the root %s, not %s; nothing changed" % (Path(backup_dir) / MANIFEST, recorded, root))


def revert(root, backup_dir):
    """Restore every manifest file that holds its after hash from the backup, skip every file that holds its before
    hash, then set the state to reverted. Raises RevertError, changing nothing, when root is not the manifest's root,
    any file holds neither hash, a needed backup is missing or does not hash to its before hash, or a temp file next
    to a manifest file holds neither hash. A temp file that holds one of them is this tool's own and is removed.
    Each file must still hash to its after hash right before its restore; otherwise revert stops with RevertError
    (wrote = True) naming it, keeps the files it already restored and leaves the state as it was.
    Returns the temp files it removed."""
    root, backup_dir = Path(root), Path(backup_dir)
    try:
        tc_paths.assert_mfu_root(root)
    except ValueError as exc:
        raise RevertError(str(exc)) from None
    manifest, files = _manifest_files(backup_dir, RevertError)
    _check_root(root, manifest, backup_dir, RevertError)
    restore, bad = [], []
    for rel in sorted(files):
        h = _hash_or_none(root / rel)
        if h == files[rel]["after"]:
            src = backup_dir / ORIGINAL_DIR / rel
            data = src.read_bytes() if src.is_file() else None
            if data is None or hashlib.sha256(data).hexdigest() != files[rel]["before"]:
                bad.append("%s (its backup %s is missing or does not hash to the before hash)" % (rel, src))
            else:
                restore.append((rel, data))
        elif h != files[rel]["before"]:
            bad.append(neither_text(rel, backup_dir))
    own, foreign = _temp_files(root, {rel: (files[rel]["before"], files[rel]["after"]) for rel in files})
    bad += ["%s (a temp file that holds neither the before nor the after text)" % p for p in foreign]
    if bad:
        raise RevertError("nothing changed: " + "; ".join(bad))
    _remove(own)
    done = []
    with _writing():
        for rel, data in restore:
            try:
                _put(root / rel, data, files[rel]["before"], files[rel]["after"])
            except Exception as exc:
                raise RevertError("stopped at %s: %s. Restored so far: %s. The state stays %s. %s"
                                  % (rel, exc, ", ".join(done) or "none", manifest.get("state"),
                                     _advice(root, backup_dir, rel, files[rel], "run revert again"))) from exc
            done.append(rel)
        manifest["state"] = REVERTED
        _write_json(backup_dir / MANIFEST, manifest)
    return own


def status(root, backup_dir):
    """{path: "untouched" | "applied" | "changed since apply"} for every manifest file. Raises ApplyError when root
    is not the manifest's root."""
    manifest, files = _manifest_files(backup_dir, ApplyError)
    _check_root(root, manifest, backup_dir, ApplyError)
    out = {}
    for rel in sorted(files):
        h = _hash_or_none(Path(root) / rel)
        out[rel] = UNTOUCHED if h == files[rel]["before"] else APPLIED if h == files[rel]["after"] else CHANGED
    return out


def _print_stats(changes, ds, guns):
    print("files to change: %d" % len(changes.texts))
    totals = Counter()
    for rel in sorted(changes.texts):
        stats = changes.stats[rel]
        totals.update(stats)
        print("%s: %s" % (rel, " ".join("%s=%d" % (k, stats[k]) for k in STAT_KEYS if stats[k]) or "(no count)"))
    print("totals: %s" % " ".join("%s=%d" % (k, totals[k]) for k in STAT_KEYS if totals[k]))
    if guns:
        plain = set(tc_guns.plain_guns(ds))
        rows = [(rel, line, word) for rel in sorted(changes.texts) if rel.startswith(AI_DIR)
                for line, word in ai_leftovers(changes.texts[rel], plain)]
        print("allowed_modules words still naming a plain gun: %d" % len(rows))
        for rel, line, word in rows:
            print("  %s line %d: %s" % (rel, line, word))


def _print_status(root, backup):
    manifest = _read_manifest(backup, ApplyError)
    if manifest is None:
        print("no manifest at %s" % (backup / MANIFEST))
        return 1
    labels = status(root, backup)
    print("manifest state %s, %d files, %s" % (manifest.get("state"), len(labels), backup / MANIFEST))
    for rel, label in labels.items():
        print("%s: %s" % (rel, label))
    return 0


def _copy_file(src, dst):
    """Copy src to dst through a temp file and check that it reads back. Returns the SHA-256 of the bytes."""
    data = Path(src).read_bytes()
    want = hashlib.sha256(data).hexdigest()
    tc_paths.ensure_dir(Path(dst).parent)
    tmp = _tmp(Path(dst))
    tmp.write_bytes(data)
    os.replace(tmp, dst)
    if _hash_or_none(dst) != want:
        raise ApplyError("nothing written in the mod: %s does not read back" % dst)
    return want


def drift_lines(root, ds_path):
    """Information lines, printed by plan and apply before anything is written: the built dataset's SHA-256 against
    DATASET_DIR/pristine.json, and every input file (SOURCE_DIRS, ASSET_FILES, TITLE_SOURCE_FILE) whose bytes differ
    from the hashes in SNAPSHOT_ROOT/snapshot.json."""
    root = Path(root)
    built, ref = _sha256(ds_path), _hash_or_none(PRISTINE_DATASET)
    lines = ["%s: built %s, %s %s: %s" % (EQUALITY, built, PRISTINE_DATASET, ref or "not found where I looked",
                                          "equal" if built == ref else "differ")]
    if not SNAPSHOT_MANIFEST.is_file():
        return lines + ["input files not compared: %s not found where I looked" % SNAPSHOT_MANIFEST]
    snap = json.loads(SNAPSHOT_MANIFEST.read_text(encoding="utf-8"))["files"]
    rels = set(snap) | set(tc_paths.ASSET_FILES) | {tc_paths.TITLE_SOURCE_FILE}
    for d in tc_paths.SOURCE_DIRS:
        if (root / d).is_dir():
            rels.update(p.relative_to(root).as_posix() for p in (root / d).rglob("*") if p.is_file())
    drift = []
    for rel in sorted(rels):
        here = _hash_or_none(root / rel)
        if here != snap.get(rel):
            drift.append("  %s (%s)" % (rel, "not in the snapshot" if rel not in snap else
                                        "not found where I looked" if here is None else "bytes differ"))
    return lines + ["input files whose bytes differ from %s: %d" % (SNAPSHOT_MANIFEST, len(drift))] + drift


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("plan", "apply", "revert", "status"))
    ap.add_argument("--root", default=str(tc_paths.MOD_ROOT))
    ap.add_argument("--backup", default=str(tc_paths.APPLY_DIR))
    ap.add_argument("--dataset", default=str(tc_paths.DATASET_DIR / "before.json"),
                    help="where plan and apply build the before dataset")
    ap.add_argument("--no-guns", action="store_true", help="leave the gun layer (Tasks 8A to 8D) out")
    args = ap.parse_args(argv)
    root, backup = Path(args.root), Path(args.backup)
    try:
        tc_paths.assert_mfu_root(root)
        if args.command == "status":
            return _print_status(root, backup)
        if args.command == "revert":
            for p in revert(root, backup):
                print("removed this tool's own temp file %s" % p)
            print("reverted")
            return _print_status(root, backup)
        problem = output_problem(args.dataset, root)
        if problem:
            raise ValueError("--dataset %s" % problem)
        if args.command == "apply":
            _refuse_running(backup)
        ds_path = tc_dataset.build(root, Path(args.dataset))
        ds = tc_dataset.load(ds_path)
        changes = build_changes(root, ds, guns=not args.no_guns)
        _print_stats(changes, ds, not args.no_guns)
        for line in drift_lines(root, ds_path):
            print(line)
        if args.command == "plan":
            return 0
        for p in apply(root, backup, changes, dataset=ds_path):
            print("removed this tool's own temp file %s" % p)
        files = json.loads((backup / MANIFEST).read_text(encoding="utf-8"))["files"]
        print("applied %d files under %s; backup in %s" % (len(files), root, backup))
        for rel in sorted(files):
            print("%s before=%s after=%s" % (rel, files[rel]["before"], files[rel]["after"]))
        return 0
    except (ApplyError, RevertError, PreconditionError, ValueError, RuntimeError, OSError) as exc:
        print("%s %s: %s" % (args.command, "failed" if getattr(exc, "wrote", False) else "refused", exc),
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
