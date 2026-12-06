"""Static checker of the tank conversion (spec 9.2 and chapter 13; plan Task 10). It reads files only and writes
nothing but the after dataset.

run_checks builds the after dataset from the files under root, runs calc/from_files.py on it and returns one Row per
check. The oracle is the before dataset that the apply CLI stored (backup_dir/dataset_before.json): tc_model.build_plan
and tc_guns.build_gun_plan run on it, never on the after dataset (on an after dataset plain_guns returns the copies).
The row "dataset before" fails when that file no longer hashes to the sha256 its manifest records. The after dataset
resolves `module_slots = inherit` through `parent =` before the archetype, as the game does.

Rows 1, 8, 13 and 18 hold their own expected values (the 17/10 discount, the nine secondaries and two fee parts, the
light tungsten rule); they read no generator constant.

The gun checks (12, 13, 14a, 15, 16, 17 and the gun parts of 2, 4, 5 and 14) run when the after dataset holds the
oracle's gun copies. With none they pass with "no gun layer applied"; with some but not all, the row "gun layer" fails.

CLI:
    python -B tc_check.py [--root PATH] [--backup DIR] [--baseline FILE] [--after FILE]
prints one line per check and exits 1 when any check fails. Defaults: MOD_ROOT, APPLY_DIR, BACKUP_ROOT/baseline.json
and DATASET_DIR/after.json. It refuses (exit 2) an --after path that is DATASET_DIR/pristine.json or lies under
SNAPSHOT_ROOT or the root.
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import tc_apply  # noqa: E402
import tc_assets  # noqa: E402
import tc_dataset  # noqa: E402
import tc_designs  # noqa: E402
import tc_guns  # noqa: E402
import tc_model  # noqa: E402
import tc_modules  # noqa: E402
import tc_paths  # noqa: E402
import tc_techs  # noqa: E402
import tc_text  # noqa: E402

TOL = 1e-9
NO_GUNS = "no gun layer applied"
SHARES = (35, 37, 36, 40, 35, 39, 41, 40, 44, 39, 34, 36, 38)
SHARE_MOVE = 1
NEW_BUILD_D5 = {"Crusader>casemate HV2": (28.896, "D5 bans secondary_turret_hmg on the tank destroyer role; with it "
                                                  "kept the price is the baseline %g")}
WORST_NO_GUNS = -0.70
WORST_NO_GUNS_TOL = 0.01
WORST_NO_GUNS_CHASSIS = "light_tank_chassis_1934"
CLASSES = ("GUNONLY", "STACK", "HOUSING")
REQUIRED_CLASSES = ("GUNONLY", "HOUSING")
DISCOUNT_NUM, DISCOUNT_DEN = 17, 10
VARIANT_ROLES = ("anti_tank", "artillery", "rocket", "anti_air", "flame")
SECONDARIES = (
    "secondary_turret_hmg", "secondary_turret_hmg_small", "secondary_turret_hmg_big",
    "secondary_turret_small_cannon_small", "secondary_turret_small_cannon", "secondary_turret_small_cannon_big",
    "secondary_cannon_support_cannon_small", "secondary_cannon_support_cannon", "secondary_cannon_support_cannon_big",
)
FEE_PARTS = ("tank_riveted_armor", "compact_design")
DRIVE = "amphibious_drive"
DRIVE_FORBID = ("anti_air", "artillery", "anti_tank", "flame", "rocket")
FEE10 = 15
NAMED_FILES = ("common/military_industrial_organization/organizations/ENG_organization.txt",
               "common/scripted_effects/zzz_oak_vickers_effects.txt")
LIGHT_PARTS = ("tank_light_casemate_turret", "tank_light_opentop_turret")
LIGHT_PRICES = (40, 45)
LIGHT_HULLS = ("light_tank_chassis_1934", "light_tank_chassis_1936")
LIGHT_RESOURCE = ("tungsten", -2)
GIT_READ = ("-c", "diff.autoRefreshIndex=false", "--no-optional-locks")
AMPHIBIOUS_HULL = "amphibious_tank_chassis_1"
NSB_UPGRADES = {"tank_nsb_engine_upgrade": (0.3, -0.4), "tank_nsb_armor_upgrade": (0.75, -1.0)}
COST = "build_cost_ic"
AVERAGE = "add_average_stats"
MAIN = "main_armament_slot"
TURRET = "turret_type_slot"
PLAIN = [tc_model.BASE_TYPE]
SPRITE = tc_assets.SPRITE_PREFIX
DESC = tc_assets.DESC_SUFFIX
EQUIPMENT_DIR = "common/units/equipment"
AI_SOURCE = "ai_equipment"
LIST_LIMIT = 8
AI_LIST_LIMIT = 3

_TEXTURE_RE = re.compile(r'(?i)texturefile[ \t]*=[ \t]*"([^"\r\n]*)"')
_LOC_RE = re.compile(r'(?m)^[ \t]*([^\s:#"]+):[0-9]*[ \t]*("[^\r\n]*")[ \t]*\r?$')
_COMMENT_RE = re.compile(r"#[^\n]*")
_BAR_RE = re.compile(r"(?m)^[^#\n]*(?<!\w)forbid_equipment_type_exact_match[ \t]*=")
_FORBID_RE = re.compile(r"(?m)^[^#\n]*(?<!\w)forbid_equipment_type[ \t]*=")


@dataclass(frozen=True)
class Row:
    name: str
    ok: bool
    detail: str


def _list(items, limit=LIST_LIMIT):
    items = [str(i) for i in items]
    if len(items) <= limit:
        return ", ".join(items)
    return "%s (+%d more)" % (", ".join(items[:limit]), len(items) - limit)


def _problems(bad, good):
    """(False, "N problem(s): ...") when bad holds anything, else (True, good)."""
    if bad:
        return False, "%d problem(s): %s" % (len(bad), _list(bad))
    return True, good


def _tenths(value):
    return tc_model.tenths(float(value))


def _round(x):
    return int(math.floor(x + 0.5))


def _discount10(price10):
    return (DISCOUNT_NUM * price10) // DISCOUNT_DEN


def _legal(module, types):
    """The designer's type rule (build_dataset.check): no forbidden type, and no exact-match bar on these types."""
    if set(module["forbid_equipment_type"]) & set(types):
        return False
    return not any(list(types) == [t] for t in module["forbid_equipment_type_exact_match"])


class _Ctx:
    """The oracle, the after dataset, the calculator result and the files under root, read once."""

    def __init__(self, root, backup_dir, baseline, after_out):
        self.root, self.backup = Path(root), Path(backup_dir)
        data = (self.backup / tc_apply.DATASET_BEFORE).read_bytes()
        self.before_sha = hashlib.sha256(data).hexdigest()
        self.before = json.loads(data.decode("utf-8"))
        self.plan = tc_model.build_plan(self.before)
        self.gplan = tc_guns.build_gun_plan(self.before, self.plan)
        self.plain = frozenset(tc_guns.plain_guns(self.before))
        self.baseline = json.loads(Path(baseline).read_text(encoding="utf-8"))
        out = tc_dataset.build(self.root, Path(after_out))
        self.after = tc_dataset.load(out)
        self.calc, self.calc_error = None, None
        try:
            self.calc = tc_dataset.run_calc("from_files", out)
        except Exception as exc:  # the rows of checks 4 to 6 report it
            lines = str(exc).strip().splitlines()
            self.calc_error = "%s: %s" % (type(exc).__name__, lines[-1] if lines else "")
        self.mods, self.chassis = self.after["modules"], self.after["chassis"]
        self.copy_names = frozenset(c.name for c in self.gplan.copies)
        self.present = self.copy_names & set(self.mods)
        self.guns = bool(self.present)
        self.by_cat = defaultdict(list)
        for name, m in self.mods.items():
            self.by_cat[m["category"]].append(name)
        self.role_copies = defaultdict(list)
        for name, c in self.chassis.items():
            if c.get("role_of"):
                self.role_copies[c["role_of"]].append(name)
        self._texts, self._offers = {}, None

    def text(self, rel):
        if rel not in self._texts:
            self._texts[rel] = tc_text.read_text(self.root / rel)
        return self._texts[rel]

    def allowed(self, chassis, slot):
        return set(self.chassis[chassis]["slots"].get(slot, {}).get("allowed", []))

    def turrets(self, chassis, types):
        """Turret modules legal on this chassis for these types, sorted."""
        return sorted(t for cat in self.allowed(chassis, TURRET) for t in self.by_cat.get(cat, ())
                      if _legal(self.mods[t], types))

    def guns_on(self, chassis, types, turret):
        """Main guns legal on this chassis and turret for these types (chassis list plus the turret's grant)."""
        cats = self.allowed(chassis, MAIN) | set(self.mods[turret]["allowed_module_categories"].get(MAIN, []))
        return sorted(g for cat in cats for g in self.by_cat.get(cat, ()) if _legal(self.mods[g], types))

    def price10(self, chassis):
        return _tenths(self.chassis[chassis]["stats"].get(COST, 0))

    def band(self, chassis):
        """The sorted prices, in tenths, of these chassis in the after dataset."""
        return sorted({self.price10(ch) for ch in chassis})

    def offers(self):
        """copy name -> chassis -> turrets, for every copy offered on a plain design of a base chassis of plain type."""
        if self._offers is None:
            self._offers = defaultdict(lambda: defaultdict(set))
            for name, c in self.chassis.items():
                if c["is_archetype"] or c.get("role_of") or c["type"] != PLAIN:
                    continue
                for t in self.turrets(name, PLAIN):
                    for g in self.guns_on(name, PLAIN, t):
                        if g in self.copy_names:
                            self._offers[g][name].add(t)
        return self._offers


def _housing_groups(ctx):
    """Original part -> the after dataset's housing modules of that part (name with `_p<digits>` stripped)."""
    groups = defaultdict(list)
    for name, m in ctx.mods.items():
        if tc_model.is_housing_category(m["category"]):
            groups[tc_model.CLONE_NAME_RE.sub("", name)].append(name)
    return groups


def _offered_variants(ctx, groups, part, chassis):
    allowed = ctx.allowed(chassis, TURRET)
    return sorted(n for n in groups.get(part, ()) if ctx.mods[n]["category"] in allowed)


def _entries(module):
    """(sorted (module_category, price in tenths) pairs, odd entries) of a module's can_convert_from entries."""
    pairs, odd = [], []
    for e in module["can_convert_from"]:
        if sorted(e) != ["convert_cost_ic", "module_category"] or isinstance(e["convert_cost_ic"], list):
            odd.append(e)
            continue
        pairs.append((e["module_category"], _tenths(e["convert_cost_ic"])))
    return sorted(pairs), odd


def _design_key(d):
    return "%s|%s|%s|%s" % (d["source"], d["file"], d["name"], d["type"])


def _design_tuple(d):
    return (d["file"], d["name"], d["type"], d["modules"].get(TURRET), d["modules"].get(MAIN))


def _new_invalid(ctx, designs):
    """[(key, problems)] of designs with problems whose key is not in the baseline; with the gun layer, the oracle's
    kept designs are exempt by their exact (file, name, type, turret, gun)."""
    known = set(ctx.baseline["invalid_designs"])
    kept = set(ctx.gplan.kept) if ctx.guns else set()
    return [(_design_key(d), d["problems"]) for d in designs
            if d["problems"] and _design_key(d) not in known and _design_tuple(d) not in kept]


# ------------------------------------------------------------------ text assets
def _sprites(text):
    """Sprite name -> [texture file or None] for each sprite block of a .gfx text."""
    out = defaultdict(list)
    for name, hits in tc_assets._sprite_index(text).items():
        for blk, _start, _end in hits:
            m = _TEXTURE_RE.search(text, blk.open, blk.end)
            out[name].append(m.group(1) if m else None)
    return out


def _loc(text):
    """Loc key -> [quoted text] for each ` key:N "text"` line."""
    out = defaultdict(list)
    for m in _LOC_RE.finditer(text):
        out[m.group(1)].append(m.group(2))
    return out


def _one(index, key, what):
    found = index.get(key, [])
    if len(found) != 1:
        return None, "%s %s found %d times" % (what, key, len(found))
    return found[0], None


def _same(index, original, copy, what, text=None):
    """None when copy stands once in index with the same value as original (or as text, when given); else why not."""
    if text is None:
        text, why = _one(index, original, what)
        if why:
            return why
    value, why = _one(index, copy, what)
    if why:
        return why
    if value != text:
        return "%s %s reads %s, expected %s (as %s)" % (what, copy, value, text, original)
    return None


def _absent(index, key, what):
    return "%s %s exists, but its original has none" % (what, key) if index.get(key) else None


def _title(category):
    return "EQ_MOD_CAT_%s_TITLE" % category


# ------------------------------------------------------------------ the checks
def check_dataset_before(ctx):
    manifest = json.loads((ctx.backup / tc_apply.MANIFEST).read_text(encoding="utf-8"))
    want = manifest.get(tc_apply.DATASET_SHA)
    ref = tc_apply._hash_or_none(tc_apply.PRISTINE_DATASET)
    equality = "%s (information): %s %s, %s %s: %s" % (
        tc_apply.EQUALITY, tc_apply.DATASET_BEFORE, ctx.before_sha, tc_apply.PRISTINE_DATASET,
        ref or "not found where I looked", "equal" if ctx.before_sha == ref else "differ")
    if want is None:
        return False, "the manifest records no %s; %s" % (tc_apply.DATASET_SHA, equality)
    if want != ctx.before_sha:
        return False, "%s does not hash to the manifest's %s (hash %s, expected %s); %s" % (
            tc_apply.DATASET_BEFORE, tc_apply.DATASET_SHA, ctx.before_sha, want, equality)
    return True, "%s hashes to the manifest's %s; %s" % (tc_apply.DATASET_BEFORE, tc_apply.DATASET_SHA, equality)


def check_design_keys(ctx):
    before = Counter(_design_key(d) for d in ctx.before["designs"])
    after = Counter(_design_key(d) for d in ctx.after["designs"])
    missing = sorted((before - after).elements())
    if missing:
        return False, "%d design key(s) of the before dataset missing from the after dataset: %s" % (
            len(missing), _list(missing))
    return True, "%d design keys of the before dataset, none missing from the after dataset (%d designs)" % (
        sum(before.values()), sum(after.values()))


def check_gun_layer(ctx):
    n, k = len(ctx.copy_names), len(ctx.present)
    if k == 0:
        return True, "%s: none of the oracle's %d gun copies is in the after dataset" % (NO_GUNS, n)
    if k == n:
        return True, "applied: all %d gun copies of the oracle are in the after dataset" % n
    return False, "partly applied: %d of %d gun copies in the after dataset; missing %s" % (
        k, n, _list(sorted(ctx.copy_names - ctx.present)))


def check_variants(ctx):
    groups = _housing_groups(ctx)
    known = {v.name for v in ctx.plan.variants} | {v.part for v in ctx.plan.variants}
    bad = ["%s is a housing module outside the plan" % n for names in groups.values() for n in sorted(names)
           if n not in known]
    chassis = set()
    for v in ctx.plan.variants:
        m = ctx.mods.get(v.name)
        if m is None:
            bad.append("%s missing" % v.name)
            continue
        if m["category"] != v.category:
            bad.append("%s has category %s, expected %s" % (v.name, m["category"], v.category))
        prices = ctx.band(v.chassis)
        if len(prices) != 1:
            bad.append("%s: its chassis are priced %s, expected one price" % (v.name, _list(map(tc_model.fmt10, prices))))
        else:
            want = sorted((s, -_discount10(prices[0])) for s in v.sources)
            got, odd = _entries(m)
            if odd or got != want:
                bad.append("%s can_convert_from %s%s, expected %s" % (v.name, got, " plus odd %s" % odd if odd else "",
                                                                     want))
        for ch in v.chassis:
            chassis.add(ch)
            offered = _offered_variants(ctx, groups, v.part, ch)
            if offered != [v.name]:
                bad.append("%s offers %s of %s, expected %s" % (ch, offered or "none", v.part, v.name))
    return _problems(bad, "%d variants (%d clones) of %d parts on %d in-scope chassis: one variant each, entries "
                          "match" % (len(ctx.plan.variants), sum(v.is_clone for v in ctx.plan.variants),
                                     len(known - {v.name for v in ctx.plan.variants if v.is_clone}), len(chassis)))


def _ai_allowed(ctx):
    """(files, words, walked, bad) for the AI files the after dataset reads designs from. words: (file, line, word,
    chassis) for each word of every allowed_modules block in them, chassis being the target type of the design that
    holds the block, or None for a block outside a design. walked: the design blocks found by walking the text. bad:
    each file that did not parse (its words are left out) or whose walked design count differs from the after
    dataset's."""
    counts = Counter(d["file"] for d in ctx.after["designs"] if d["source"] == AI_SOURCE)
    files = sorted(counts)
    out, walked, bad = [], 0, []
    for rel in files:
        try:
            text = ctx.text(rel)
            sites = tc_designs._ai_sites(text)
            owner = {blk.open: site.chassis for site in sites for blk in site.allowed}
            words = [(rel, tc_text.line_no(text, m.start(1)), m.group(1), owner.get(blk.open))
                     for blk in tc_apply._named_blocks(text, tc_apply.ALLOWED_KEY)
                     for m in tc_apply._WORD_RE.finditer(text, blk.open + 1, blk.end - 1) if m.group(1)]
        except Exception as exc:
            bad.append("%s: %s" % (rel, exc))
            continue
        out += words
        walked += len(sites)
        if len(sites) != counts[rel]:
            bad.append("%s: %d design blocks walked, %d in the after dataset" % (rel, len(sites), counts[rel]))
    return files, out, walked, bad


def _tech_words(ctx):
    """(words, bad): the unlock words of the technology files as (file, line, word), and each file that did not
    parse."""
    out, bad = [], []
    for rel in tc_paths.TECH_FILES:
        try:
            text = ctx.text(rel)
            out += [(rel, tc_text.line_no(text, s), text[s:e]) for blk in tc_techs._unlock_blocks(text)
                    for s, e in tc_techs._unlock_words(text, blk)]
        except Exception as exc:
            bad.append("%s: %s" % (rel, exc))
    return out, bad


def _barred(ds, word, chassis):
    """True when word is a module of ds that the designer's type rule bars on chassis (a chassis of ds)."""
    m, c = ds["modules"].get(word), ds["chassis"].get(chassis)
    return m is not None and c is not None and not _legal(m, c["type"])


def _ai_rows(rows):
    """` (file:line word, ...)` for the first rows, or "" when there are none."""
    return " (%s)" % _list(["%s:%d %s" % r[:3] for r in rows], AI_LIST_LIMIT) if rows else ""


def check_modules_legal(ctx):
    tech_words, bad = _tech_words(ctx)
    tech_unknown = [r for r in tech_words if r[2] not in ctx.mods]
    bad += ["%s line %d unlocks unknown module %s" % r for r in tech_unknown]
    ai_files, ai_words, walked, ai_bad = _ai_allowed(ctx)
    bad += ai_bad
    ai_unknown = [r for r in ai_words if r[2] not in ctx.mods]
    bad += ["%s:%d allowed_modules names unknown module %s" % r[:3] for r in ai_unknown]
    barred = [r for r in ai_words if r[2] in ctx.mods and _barred(ctx.after, r[2], r[3])]
    old = [r for r in barred if _barred(ctx.before, r[2], r[3])]
    new = [r for r in barred if r not in old]
    total = sum(1 for d in ctx.after["designs"] if d["source"] == AI_SOURCE)
    ai = ("%d allowed_modules words in %d AI design files (%d design blocks walked, %s), %d unknown; barred on their "
          "design's chassis (information): %d new with the change set%s, %d already barred in the before files%s"
          % (len(ai_words), len(ai_files), walked, "as many as the after dataset reads" if walked == total and not ai_bad
             else "the after dataset reads %d" % total, len(ai_unknown), len(new), _ai_rows(new), len(old),
             _ai_rows(old)))
    designs = ctx.after["designs"]
    new_invalid = _new_invalid(ctx, designs)
    bad += ["new invalid design %s: %s" % (key, "; ".join(problems)) for key, problems in new_invalid]
    invalid = sum(1 for d in designs if d["problems"])
    ok, text = _problems(bad, "%d unlock words in %d technology files, %d unknown; %s; %d of %d designs invalid, none "
                              "new against the baseline's %d%s" % (len(tech_words), len(tc_paths.TECH_FILES),
                                                                   len(tech_unknown), ai, invalid, len(designs),
                                                                   len(ctx.baseline["invalid_designs"]),
                                                                   "" if ctx.guns else " (%s)" % NO_GUNS))
    return ok, text if ok else "%s; %s" % (text, ai)


def check_clone_assets(ctx):
    gfx = {which: _sprites(ctx.text(rel)) for which, rel in tc_paths.GFX_FILES.items()}
    loc = _loc(ctx.text(tc_paths.LOC_FILE))
    bad, clones = [], [v for v in ctx.plan.variants if v.is_clone]
    for v in clones:
        m = ctx.mods.get(v.name)
        if m is None or m["category"] != v.category:
            bad.append("%s has no category %s" % (v.name, v.category))
        original = ctx.before["modules"][v.part]["category"]
        sprites = gfx["vickers" if v.part.startswith(tc_assets.VICKERS_PREFIX) else "main"]
        bad += [why for why in (
            _same(sprites, SPRITE + v.part, SPRITE + v.name, "sprite"),
            _same(sprites, SPRITE + original, SPRITE + v.category, "sprite"),
            _same(loc, v.part, v.name, "loc key"),
            _same(loc, v.part + DESC, v.name + DESC, "loc key") if loc.get(v.part + DESC)
            else _absent(loc, v.name + DESC, "loc key"),
            _same(loc, _title(original), _title(v.category), "loc key")) if why]
    return _problems(bad, "%d clones: category, two sprites, name, description where the original has one, and "
                          "title, each as the original's" % len(clones))


def check_printing(ctx):
    if ctx.calc is None:
        return False, "from_files failed: %s" % ctx.calc_error
    rows = ctx.calc["worst"]
    if not rows:
        return False, "from_files found no chassis row"
    top = max(rows, key=lambda r: r[0])
    classes = ctx.calc["classes"]
    shown = "; classes %s" % ", ".join("%s %s" % (k, "none" if classes.get(k) is None else "%+.4f (%s %s>%s)" % tuple(
        classes[k])) for k in CLASSES)
    detail = "worst %+.4f on %s (%s) over %d chassis rows%s" % (top[0], top[1], top[2], len(rows), shown)
    bad = ["%s prints %+.4f (%s)" % (r[1], r[0], r[2]) for r in rows if r[0] > TOL]
    if not ctx.guns:
        if top[1] != WORST_NO_GUNS_CHASSIS or abs(top[0] - WORST_NO_GUNS) > WORST_NO_GUNS_TOL:
            bad.append("%s: expected the worst %+.2f (within %.2f) on %s" % (NO_GUNS, WORST_NO_GUNS, WORST_NO_GUNS_TOL,
                                                                           WORST_NO_GUNS_CHASSIS))
    else:
        bad += ["class %s is empty; only STACK may be (spec 13.2.7)" % k for k in REQUIRED_CLASSES
                if classes.get(k) is None]
        bad += ["class %s prints %+.4f" % (k, classes[k][0]) for k in CLASSES
                if classes.get(k) is not None and classes[k][0] > TOL]
    ok, text = _problems(bad, detail)
    return ok, text if ok else "%s; %s" % (text, detail)


def check_shares(ctx):
    if ctx.calc is None:
        return False, "from_files failed: %s" % ctx.calc_error
    shares = ctx.calc["shares"]
    if len(shares) != len(SHARES):
        return False, "%d shares, expected %d" % (len(shares), len(SHARES))
    rounded = [(label, _round(pct), want) for (label, pct), want in zip(shares, SHARES)]
    moved = ["%s %d (expected %d)" % (label, got, want) for label, got, want in rounded if got != want]
    shown = " ".join("%d" % got for _, got, _ in rounded)
    if not ctx.guns:
        return _problems(moved, "13 shares round to %s (%s)" % (shown, NO_GUNS))
    far = ["%s %d (expected %d)" % (label, got, want) for label, got, want in rounded if abs(got - want) > SHARE_MOVE]
    if far:
        return False, "moved by more than %d point: %s; all shares %s" % (SHARE_MOVE, _list(far), shown)
    return True, "13 shares round to %s; moved within %d point: %s" % (shown, SHARE_MOVE, _list(moved) or "none")


def check_new_build(ctx):
    if ctx.calc is None:
        return False, "from_files failed: %s" % ctx.calc_error
    base, got = ctx.baseline["new_build_ic"], ctx.calc["new_build_ic"]
    missing = sorted((set(got) | set(NEW_BUILD_D5)) - set(base))
    if missing:
        return False, "not in the baseline: %s" % _list(missing)
    want = dict(base, **{k: v for k, (v, _text) in NEW_BUILD_D5.items()})
    note = "; ".join("%s expected %g: %s" % (k, v, text % base[k]) for k, (v, text) in sorted(NEW_BUILD_D5.items()))
    bad = ["%s %r (expected %r)" % (k, got.get(k), want[k]) for k in want
           if got.get(k) is None or abs(got[k] - want[k]) > TOL]
    ok, text = _problems(bad, "%d new-build prices equal the baseline" % (len(want) - len(NEW_BUILD_D5)))
    return ok, "%s; %s" % (text, note)


def _crlf_only(data):
    n = data.count(b"\r\n")
    return data.count(b"\n") == n and data.count(b"\r") == n


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root)] + list(GIT_READ) + list(args), capture_output=True)


def _git_reason(proc):
    err = " | ".join(line for line in proc.stderr.decode("utf-8", "replace").splitlines() if line.strip())
    return "git exited %d: %s" % (proc.returncode, err or "no message")


def _git_changed(root):
    """(paths, None) with the paths `git diff --name-only -z HEAD` lists for root, or (None, why) when git fails or
    root is not the top of its work tree. Both git calls pass `-c diff.autoRefreshIndex=false --no-optional-locks`."""
    try:
        top = _git(root, "rev-parse", "--show-toplevel")
        if top.returncode != 0:
            return None, _git_reason(top)
        found = top.stdout.decode("utf-8", "replace").strip()
        if os.path.normcase(os.path.abspath(found)) != os.path.normcase(os.path.abspath(str(root))):
            return None, "root is not the top of its git work tree (git names %s)" % found
        out = _git(root, "diff", "--name-only", "-z", "HEAD")
    except OSError as exc:
        return None, "git did not run: %s" % exc
    if out.returncode != 0:
        return None, _git_reason(out)
    return sorted(p for p in out.stdout.decode("utf-8", "surrogateescape").split("\0") if p), None


def check_written_files(ctx):
    manifest = json.loads((ctx.backup / tc_apply.MANIFEST).read_text(encoding="utf-8"))
    files = manifest.get("files") or {}
    allowed = set(tc_paths.ALLOWED_PATHS) | (set(ctx.gplan.design_paths) if ctx.guns else set())
    bad = []
    if manifest.get("state") != tc_apply.APPLIED:
        bad.append("manifest state %s, expected %s" % (manifest.get("state"), tc_apply.APPLIED))
    if not files:
        bad.append("the manifest's files table is empty")
    for rel in sorted(files):
        if not tc_apply._plain_rel(rel) or rel not in allowed:
            bad.append("%s is not an allowed path" % rel)
            continue
        path = ctx.root / rel
        if not path.is_file():
            bad.append("%s not found where I looked (%s)" % (rel, path))
            continue
        data = path.read_bytes()
        if not _crlf_only(data):
            bad.append("%s has a line end other than CRLF" % rel)
        if hashlib.sha256(data).hexdigest() != files[rel].get("after"):
            bad.append("%s no longer hashes to its manifest after" % rel)
    changed, why = _git_changed(ctx.root)
    if changed is None:
        others = "other changed paths not listed (%s)" % why
    else:
        written = {os.path.normcase(r) for r in files}
        rest = [p for p in changed if os.path.normcase(p) not in written]
        others = ("%d other changed path(s) (listed, not failed): %s (git's paths compared with the manifest's "
                  "ignoring case)" % (len(rest), _list(rest, len(rest)) or "none"))
    ok, text = _problems(bad, "%d manifest files (state %s): allowed, CRLF only, at their after hash"
                         % (len(files), manifest.get("state")))
    return ok, "%s; %s" % (text, others)


def check_bans(ctx):
    bad = []
    for name in SECONDARIES:
        got = set(ctx.mods[name]["forbid_equipment_type"]) if name in ctx.mods else None
        if got != set(VARIANT_ROLES):
            bad.append("%s forbids %s, expected %s" % (name, sorted(got) if got is not None else "(missing)",
                                                       sorted(VARIANT_ROLES)))
    for name in FEE_PARTS:
        fee = ctx.mods.get(name, {}).get("dismantle_cost_ic")
        if fee is None or _tenths(fee) != FEE10:
            bad.append("%s dismantle_cost_ic %s, expected %s" % (name, fee, tc_model.fmt10(FEE10)))
    got = set(ctx.mods.get(DRIVE, {}).get("forbid_equipment_type", ()))
    if got != set(DRIVE_FORBID):
        bad.append("%s forbids %s, expected %s" % (DRIVE, sorted(got), " ".join(DRIVE_FORBID)))
    return _problems(bad, "%d secondaries carry the ban, %s carry the fee, %s forbids %s" % (
        len(SECONDARIES), " and ".join(FEE_PARTS), DRIVE, " ".join(DRIVE_FORBID)))


def check_unreachable(ctx):
    bad = []
    for name in ctx.plan.unreachable:
        for n in [name] + sorted(ctx.role_copies.get(name, ())):
            c = ctx.chassis.get(n)
            if c is None:
                bad.append("%s missing from the after dataset" % n)
            elif c["unlocked_by"]:
                bad.append("%s unlocked by %s" % (n, ", ".join(t["tech"] for t in c["unlocked_by"])))
    return _problems(bad, "%d unreachable chassis, none unlocked (nor their role copies): %s" % (
        len(ctx.plan.unreachable), ", ".join(ctx.plan.unreachable)))


def check_named_files(ctx):
    names = sorted({v.name for v in ctx.plan.variants} | {v.part for v in ctx.plan.variants}, key=len, reverse=True)
    pattern = re.compile(r"(?<!\w)(%s)(?!\w)" % "|".join(map(re.escape, names)))
    bad = []
    for rel in NAMED_FILES:
        path = ctx.root / rel
        if not path.is_file():
            bad.append("%s not found where I looked (%s)" % (rel, path))
            continue
        text = _COMMENT_RE.sub(lambda m: " " * len(m.group()), tc_text.read_text(path))
        bad += ["%s line %d names %s" % (rel, tc_text.line_no(text, m.start()), m.group(1))
                for m in pattern.finditer(text)]
    return _problems(bad, "%s hold no housing-part module name" % " and ".join(Path(r).name for r in NAMED_FILES))


def check_role_copies(ctx):
    groups = _housing_groups(ctx)
    bad, seen = [], 0
    for v in ctx.plan.variants:
        for base in v.chassis:
            for role in sorted(ctx.role_copies.get(base, ())):
                seen += 1
                offered = _offered_variants(ctx, groups, v.part, role)
                if offered != [v.name]:
                    bad.append("%s offers %s of %s, expected %s (as %s)" % (role, offered or "none", v.part, v.name, base))
    if seen == 0:
        bad.append("no role copy and variant pair to check")
    return _problems(bad, "%d role copy and variant pairs offer their base chassis' variant" % seen)


def _bar_counts(ctx):
    """Problems with the one-block rule (spec 13.2.4): each plain gun one exact-match bar and no forbid list, each copy
    one forbid list and no bar, read from the module file's text."""
    text = ctx.text(tc_paths.MODULE_FILES[0])
    blocks = tc_modules._modules(text)
    bad = []
    for names, bars, forbids in ((sorted(ctx.plain), 1, 0), (sorted(ctx.copy_names), 0, 1)):
        for name in names:
            found = blocks.get(name, [])
            if len(found) != 1:
                bad.append("%s: %d blocks in %s" % (name, len(found), tc_paths.MODULE_FILES[0]))
                continue
            body = text[found[0].open + 1:found[0].end - 1]
            got = (len(_BAR_RE.findall(body)), len(_FORBID_RE.findall(body)))
            if got != (bars, forbids):
                bad.append("%s holds %d exact-match bar(s) and %d forbid list(s), expected %d and %d"
                           % (name, got[0], got[1], bars, forbids))
    return bad


def check_one_each(ctx):
    if not ctx.guns:
        return True, NO_GUNS
    scope = sorted({ch for ch, _t in ctx.gplan.offers})
    bad, options = [], 0
    for ch in scope:
        roles = [(ch, PLAIN)] + [(r, ctx.chassis[r]["type"]) for r in sorted(ctx.role_copies.get(ch, ()))]
        for name, types in roles:
            plain = list(types) == PLAIN
            for t in ctx.turrets(name, types):
                options += 1
                guns = ctx.guns_on(name, types, t)
                if plain:
                    if not guns:
                        bad.append("%s with %s offers no gun on a plain design" % (name, t))
                    bad += ["%s with %s offers original %s on a plain design" % (name, t, g)
                            for g in guns if g in ctx.plain]
                else:
                    bad += ["%s with %s offers copy %s on role %s" % (name, t, g, types[-1])
                            for g in guns if g in ctx.copy_names]
    bad += _bar_counts(ctx)
    return _problems(bad, "%d in-scope chassis, %d chassis, role and turret options: plain designs see copies (and "
                          "guns outside the layer) and at least one gun, variants see no copy; one bar block each"
                     % (len(scope), options))


def check_copy_prices(ctx):
    if not ctx.guns:
        return True, NO_GUNS
    scope = {ch for ch, _t in ctx.gplan.offers}
    offers = ctx.offers()
    bad, info = [], defaultdict(list)
    for c in ctx.gplan.copies:
        m, orig = ctx.mods.get(c.name), ctx.mods.get(c.gun)
        if m is None or orig is None:
            bad.append("%s or its gun %s missing" % (c.name, c.gun))
            continue
        family = [e for e in orig["can_convert_from"] if e.get("module_category") == orig["category"]]
        if not family:
            bad.append("%s has no family entry" % c.gun)
            continue
        k10 = _tenths(family[-1]["convert_cost_ic"])
        price10 = min(ctx.price10(ch) for ch in c.chassis)
        if price10 != c.price10:
            bad.append("%s priced %s by the plan, its cheapest chassis %s" % (c.name, tc_model.fmt10(c.price10),
                                                                            tc_model.fmt10(price10)))
        want = [(c.category, k10 - _discount10(price10))]
        got, odd = _entries(m)
        if m["category"] != c.category or odd or got != want:
            bad.append("%s category %s entries %s, expected %s %s" % (c.name, m["category"], got, c.category, want))
        where = offers.get(c.name, {})
        inside = {ch: ctx.price10(ch) for ch in where if ch in scope}
        missing = sorted(set(c.chassis) - set(inside))
        if missing:
            bad.append("%s not offered on %s" % (c.name, _list(missing)))
        low = sorted(ch for ch, p in inside.items() if p < price10)
        if low:
            bad.append("%s (price %s) offered on cheaper %s" % (c.name, tc_model.fmt10(price10), _list(low)))
        if c.shared and inside and min(inside.values()) != price10:
            bad.append("shared %s priced %s, cheapest sharing chassis %s" % (c.name, tc_model.fmt10(price10),
                                                                           tc_model.fmt10(min(inside.values()))))
        for ch in where:
            if ch not in scope and ctx.price10(ch) < price10:
                info[ch].append(price10)
    used = _hulls_in_use(ctx, sorted(info))
    bad += ["out-of-scope %s, offered copies priced above it, %s" % (ch, why) for ch, why in used]
    rows = ["%s (price %s): %d copies priced above it, cheapest %s" % (
        ch, tc_model.fmt10(ctx.price10(ch)), len(p), tc_model.fmt10(min(p))) for ch, p in sorted(info.items())]
    ok, text = _problems(bad, "%d copies: entry K - d, shared copies at their cheapest sharing chassis, none on a "
                              "cheaper in-scope chassis" % len(ctx.gplan.copies))
    return ok, "%s; out of scope (info; %s): %s" % (
        text, "not unlocked and carry no design" if not used else "see the problems", "; ".join(rows) or "none")


def _hulls_in_use(ctx, hulls):
    """(chassis, why) for each of hulls that a technology unlocks or that carries a design in the after dataset, its
    role copies included."""
    out = []
    for ch in hulls:
        names = [ch] + sorted(ctx.role_copies.get(ch, ()))
        techs = sorted({t["tech"] for n in names for t in ctx.chassis[n]["unlocked_by"]})
        designs = [_design_key(d) for d in ctx.after["designs"] if d["type"] in names]
        if techs:
            out.append((ch, "is unlocked by %s" % _list(techs)))
        if designs:
            out.append((ch, "carries %d design(s): %s" % (len(designs), _list(designs))))
    return out


def check_copy_parents(ctx):
    if not ctx.guns:
        return True, NO_GUNS
    price = {c.name: c.price10 for c in ctx.gplan.copies}
    bad, named = [], 0
    for c in ctx.gplan.copies:
        parent = ctx.mods.get(c.name, {}).get("parent")
        if parent is None:
            continue
        named += 1
        p = ctx.mods.get(parent)
        if parent not in price or price[parent] != c.price10 or p is None or p["category"] != ctx.mods[c.name]["category"]:
            bad.append("%s names parent %s, not a copy at %s in %s" % (c.name, parent, tc_model.fmt10(c.price10),
                                                                       c.category))
    return _problems(bad, "%d copies name a parent, each a copy at its own price in its own category; %d name none"
                     % (named, len(ctx.gplan.copies) - named))


def check_plain_designs(ctx):
    if not ctx.guns:
        return True, NO_GUNS
    kept = set(ctx.gplan.kept)
    bad, plain_designs = [], 0
    for d in ctx.after["designs"]:
        c = ctx.chassis.get(d["type"])
        if c is None or c.get("role_of") or c["type"] != PLAIN:
            continue
        plain_designs += 1
        gun = d["modules"].get(MAIN)
        if gun in ctx.plain and _design_tuple(d) not in kept:
            bad.append("%s %s (%s) names original %s" % (d["file"], d["name"], d["type"], gun))
    layer = ctx.plain | ctx.copy_names
    new = _new_invalid(ctx, [d for d in ctx.after["designs"] if d["modules"].get(MAIN) in layer])
    bad += ["new invalid design %s: %s" % (key, "; ".join(problems)) for key, problems in new]
    return _problems(bad, "%d designs on plain chassis name no original of the gun layer (%d kept designs exempt); "
                          "no new invalid design names a layer gun" % (plain_designs, len(kept)))


def check_copy_unlocks(ctx):
    if not ctx.guns:
        return True, NO_GUNS
    bad, pairs = [], 0
    for name, t in sorted(ctx.after["techs"].items()):
        unlocks = set(t["modules"])
        for g in sorted(unlocks & ctx.plain):
            pairs += 1
            missing = sorted({c.name for c in ctx.gplan.copies_of(g)} - unlocks)
            if missing:
                bad.append("%s (%s) unlocks %s without %s" % (name, t["file"], g, _list(missing)))
    return _problems(bad, "%d technology and gun pairs unlock every copy of the gun" % pairs)


def check_twins(ctx):
    if not ctx.guns:
        return True, NO_GUNS
    copies = {c.name: c for c in ctx.gplan.copies}
    seen = defaultdict(lambda: [set(), set()])
    scope = {ch for ch, _t in ctx.gplan.offers}
    for name, where in ctx.offers().items():
        c = copies[name]
        family = ctx.before["modules"][c.gun]["category"]
        for ch in where:
            if ch in scope:
                seen[(ch, family)][c.shared].add(name)
    twins = sorted("%s %s" % key for key, (exact, shared) in seen.items() if exact and shared)
    return True, "%d chassis and family pairs see an exact and a shared copy (oracle duplicates %d): %s" % (
        len(twins), len(ctx.gplan.duplicates), _list(twins, len(twins)) or "none")


def check_copy_assets(ctx):
    if not ctx.guns:
        return True, NO_GUNS
    gfx = _sprites(ctx.text(tc_paths.GFX_FILES["main"]))
    loc = _loc(ctx.text(tc_paths.LOC_FILE))
    titles = None
    bad, done = [], set()
    for c in ctx.gplan.copies:
        if c.gun not in ctx.mods or c.name not in ctx.mods:
            bad.append("%s or its gun %s missing from the modules" % (c.name, c.gun))
        family = ctx.before["modules"][c.gun]["category"]
        bad += [why for why in (
            _same(gfx, SPRITE + c.gun, SPRITE + c.name, "sprite"),
            _same(loc, c.gun, c.name, "loc key"),
            _same(loc, c.gun + DESC, c.name + DESC, "loc key") if loc.get(c.gun + DESC)
            else _absent(loc, c.name + DESC, "loc key")) if why]
        if c.category in done:
            continue
        done.add(c.category)
        if gfx.get(SPRITE + family):
            why = _same(gfx, SPRITE + family, SPRITE + c.category, "sprite")
            if why:
                bad.append(why)
        if loc.get(_title(family)):
            text, why = _one(loc, _title(family), "loc key")
        else:
            if titles is None:
                titles = _loc(ctx.text(tc_paths.TITLE_SOURCE_FILE))
            text, why = _one(titles, _title(family), "loc key (%s)" % tc_paths.TITLE_SOURCE_FILE)
        if why is None:
            why = _same(loc, _title(family), _title(c.category), "loc key", text)
        if why:
            bad.append(why)
    return _problems(bad, "%d copies and %d copy categories: sprites, names, descriptions and titles present and "
                          "equal to the originals'" % (len(ctx.gplan.copies), len(done)))


def check_light_tungsten(ctx):
    groups = _housing_groups(ctx)
    bad, checked = [], 0
    for v in ctx.plan.variants:
        want = dict(ctx.before["modules"][v.part]["build_cost_resources"])
        prices = ctx.band(v.chassis)
        if len(prices) != 1:
            bad.append("%s: its chassis are priced %s, expected one price" % (v.name, _list(map(tc_model.fmt10, prices))))
            continue
        if v.part in LIGHT_PARTS and prices[0] in LIGHT_PRICES:
            want[LIGHT_RESOURCE[0]] = LIGHT_RESOURCE[1]
        got = ctx.mods.get(v.name, {}).get("build_cost_resources")
        if got != want:
            bad.append("%s resources %s, expected %s" % (v.name, got, want))
    for part in LIGHT_PARTS:
        want = dict(ctx.before["modules"][part]["build_cost_resources"], **dict([LIGHT_RESOURCE]))
        for hull in LIGHT_HULLS:
            for ch in [hull] + sorted(ctx.role_copies.get(hull, ())):
                checked += 1
                offered = _offered_variants(ctx, groups, part, ch)
                got = [ctx.mods[n]["build_cost_resources"] for n in offered]
                if got != [want]:
                    bad.append("%s offers %s of %s with resources %s, expected %s" % (ch, offered, part, got, want))
    kept = sorted(set(ctx.plan.unreachable) | {AMPHIBIOUS_HULL})
    for ch in kept:
        before = ctx.before["chassis"].get(ch)
        if before is None or ch not in ctx.chassis:
            bad.append("%s not in both datasets" % ch)
        elif sorted(ctx.allowed(ch, TURRET)) != sorted(before["slots"].get(TURRET, {}).get("allowed", [])):
            bad.append("%s turret list changed" % ch)
    return _problems(bad, "the light casemate and open-top on %s (%d chassis with role copies) read %s = %d; every "
                          "other variant has its original's resources; %d legacy hulls and %s keep their turret list"
                          " (expected values from spec 13.8: %s %s at prices %s)"
                     % (" and ".join(LIGHT_HULLS), checked, LIGHT_RESOURCE[0], LIGHT_RESOURCE[1], len(kept) - 1,
                        AMPHIBIOUS_HULL, LIGHT_RESOURCE[0], LIGHT_RESOURCE[1],
                        " and ".join(tc_model.fmt10(p) for p in LIGHT_PRICES)))


def _chassis_averages(ctx):
    """(file, chassis) of each tank chassis block in the equipment files that carries add_average_stats build_cost_ic."""
    pdx = tc_dataset._load_pdx()
    out = []
    for path in sorted((ctx.root / EQUIPMENT_DIR).glob("*.txt")):
        for key, _op, value in pdx.parse_file(str(path)):
            if key != "equipments" or not isinstance(value, list):
                continue
            for name, _op2, body in value:
                if not isinstance(body, list) or not isinstance(name, str):
                    continue
                if "tank_chassis" not in name and not name.startswith(tc_model.LAND_CRUISER_PREFIX):
                    continue
                if any(isinstance(b, list) and COST in pdx.pairs(b) for b in pdx.get_all(body, AVERAGE)):
                    out.append("%s %s" % (path.name, name))
    return out


def check_tick_offset(ctx):
    bad = []
    empty = []
    for name, c in sorted(ctx.chassis.items()):
        ups = c["upgrades"]
        if not ups:
            empty.append(name)
            base = ctx.chassis.get(c.get("role_of") or name, c)
            if not c["is_archetype"] and (c["unlocked_by"] or base["unlocked_by"]):
                bad.append("%s is unlocked but lists no upgrade" % name)
        elif not set(NSB_UPGRADES) <= set(ups):
            bad.append("%s lists %s, not both NSB upgrades" % (name, _list(ups)))
    empty_set = set(empty)
    bad += ["design %s (%s) sits on %s, which lists no upgrade" % (d["name"], d["file"], d["type"])
            for d in ctx.after["designs"] if d["type"] in empty_set]
    bad += ["module %s carries %s %s" % (n, AVERAGE, COST) for n, m in sorted(ctx.mods.items())
            if COST in m.get(AVERAGE, {})]
    bad += ["chassis %s carries %s %s" % (where, AVERAGE, COST) for where in _chassis_averages(ctx)]
    for name, u in sorted(ctx.after["upgrades"].items()):
        if name in NSB_UPGRADES:
            got = (u["add_stats_per_level"].get(COST), u.get(AVERAGE, {}).get(COST))
            want = NSB_UPGRADES[name]
            if None in got or tuple(round(float(x), 5) for x in got) != want:
                bad.append("%s reads %s, expected add_stats %s and %s %s" % (name, got, want[0], AVERAGE, want[1]))
        elif COST in u.get(AVERAGE, {}):
            bad.append("upgrade %s carries %s %s" % (name, AVERAGE, COST))
    return _problems(bad, "%d chassis list both NSB upgrades; %d with an empty list (archetypes and unreachable "
                          "hulls, no design on them); no other averaged price; %s" % (
                              len(ctx.chassis) - len(empty), len(empty), ", ".join(
                                  "%s %s/%s" % (n, v[0], v[1]) for n, v in NSB_UPGRADES.items())))


CHECKS = (
    ("dataset before", check_dataset_before),
    ("gun layer", check_gun_layer),
    ("1 housing variants", check_variants),
    ("2 modules legal", check_modules_legal),
    ("design keys", check_design_keys),
    ("3 clone assets", check_clone_assets),
    ("4 no printing", check_printing),
    ("5 sample shares", check_shares),
    ("6 new-build prices", check_new_build),
    ("7 written files", check_written_files),
    ("8 ban, fee, drive", check_bans),
    ("9 unreachable chassis", check_unreachable),
    ("10 named files", check_named_files),
    ("11 role copies", check_role_copies),
    ("12 one each", check_one_each),
    ("13 copy prices", check_copy_prices),
    ("14a copy parents", check_copy_parents),
    ("14 plain designs", check_plain_designs),
    ("15 copy unlocks", check_copy_unlocks),
    ("16 twin copies", check_twins),
    ("17 copy assets", check_copy_assets),
    ("18 light tungsten", check_light_tungsten),
    ("19 tick offset", check_tick_offset),
)


def run_checks(root, backup_dir, baseline, after_out=tc_paths.DATASET_DIR / "after.json"):
    """One Row per check, in CHECKS order. A check that raises fails its own row with the error."""
    ctx = _Ctx(root, backup_dir, baseline, after_out)
    rows = []
    for name, check in CHECKS:
        try:
            ok, detail = check(ctx)
        except Exception as exc:
            ok, detail = False, "error: %s: %s" % (type(exc).__name__, exc)
        rows.append(Row(name, bool(ok), detail))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(tc_paths.MOD_ROOT))
    ap.add_argument("--backup", default=str(tc_paths.APPLY_DIR))
    ap.add_argument("--baseline", default=str(tc_paths.BACKUP_ROOT / "baseline.json"))
    ap.add_argument("--after", default=str(tc_paths.DATASET_DIR / "after.json"), help="where the after dataset goes")
    args = ap.parse_args(argv)
    problem = tc_apply.output_problem(args.after, args.root)
    if problem:
        print("refused: --after %s" % problem, file=sys.stderr)
        return 2
    rows = run_checks(Path(args.root), Path(args.backup), Path(args.baseline), Path(args.after))
    width = max(len(r.name) for r in rows)
    for r in rows:
        print("%-*s  %s  %s" % (width, r.name, "PASS" if r.ok else "FAIL", r.detail))
    failed = [r.name for r in rows if not r.ok]
    print("%d of %d checks passed%s" % (len(rows) - len(failed), len(rows),
                                         "; failed: %s" % ", ".join(failed) if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
