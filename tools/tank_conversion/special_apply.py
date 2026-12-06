"""Special-part fee layer: the layer tool (build plan 2026-12-05 v3, Task 2; spec chapter 15).

    python -B special_apply.py status  [--root R] [--record DIR]
    python -B special_apply.py preview OUT [--root R]
    python -B special_apply.py apply   [--root R] [--record DIR]
    python -B special_apply.py undo    [--root R] [--record DIR]

The layer, as text edits that keep every other byte (BOM, CRLF, comments):
- 00_tank_modules.txt: the stand-in part None (tank_special_none) before the wrapper's closing brace; removal fee 100 on
  the 17 listed parts and 1 on the 8 audit parts (a line after xp_cost, or the value replaced); 37 can_convert_from
  entries on each of the 25 parts (9 category, 24 exact, 4 drive), from calc/special.py.
- tank_chassis.txt: required = yes on every special_type_slot_N block.
- every premade tank design of history, national focus, decision and technology files: special_type_slot_N =
  tank_special_none in each special slot the hull has and the design leaves empty.
- the AI tank templates: the radio moves from special slot 1 to radio_slot, None fills the unnamed special slots,
  None joins each allowed_modules block, and AI_FIXES names the one illegal part.
- two new files: the loc line "None" and the sprite of None.

Blocks are found by structure and by position, never by design name. apply builds everything in memory, rebuilds up to
three times when a file changes while it builds, writes the record (state writing) and the backups, then writes file
by file (re-hash, temp file, os.replace, read-back). A failure rolls back the files that hold this run's bytes; the
record is set to undone only when no recorded file still holds the layer, so a failed resume (the files of the crashed
first run stay) leaves the state writing. A rerun after a crash resumes. undo reverses the recorded edits in the text,
so another session's edits in the same file stay; a whole file is replaced only when its hash equals the record's after
hash and the reversal equals the backup. undo re-hashes each file just before it writes or deletes it and stops, leaving
that file alone, when it changed since undo read it; a rerun finishes the job.
It refuses, changing nothing, when one of its own values was changed by someone else. A change of line ends (CRLF to LF) is
not such a change: the None block is compared with line ends ignored, and a new file counts as unchanged when its bytes, or
its bytes with CRLF turned into LF, match the record (after, after_lf). The tool does not pin the
clean-file hashes of route_apply.py. preview OUT writes the new texts under OUT, never inside the mod root."""
import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import tc_dataset  # noqa: E402
import tc_designs as TD  # noqa: E402
import tc_paths  # noqa: E402
import tc_text  # noqa: E402
from tc_text import PreconditionError  # noqa: E402


def _load_special():
    spec = importlib.util.spec_from_file_location("tc_calc_special", tc_dataset.CALC_DIR / "special.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


special = _load_special()

NONE = special.NONE
MODULES = "common/units/equipment/modules/00_tank_modules.txt"
CHASSIS = "common/units/equipment/tank_chassis.txt"
NEW_LOC = "localisation/english/zz_special_none_l_english.yml"
NEW_GFX = "interface/zz_special_none.gfx"
DESIGN_ROOTS = ("history", "common/national_focus", "common/decisions", "common/technologies")
AI_DIR = "common/ai_equipment"
RECORD_DIR = tc_paths.BACKUP_ROOT / "special_fees_2026-12-05"
RECORD = "record.json"
BEFORE = "before"
TMP_SUFFIX = ".special_apply.tmp"
WRAPPER = "equipment_modules"
NONE_CATEGORY = "tank_special_module"
SPRITE = "GFX_EMI_tank_special_none"
SPRITE_TEXTURE = "gfx/interface/equipmentdesigner/module_slot_icon_empty.dds"
SLOT_PREFIX = "special_type_slot_"

# (template name, slot) -> the part that the layer puts there; AI_FIX_FROM holds the part it replaces. Template names repeat
# across the AI files (six names in four files), so a fix applies only where the slot holds exactly AI_FIX_FROM's part.
AI_FIXES = {("improved_heavy_tank_default", "special_type_slot_3"): "secondary_cannon_support_cannon_big"}
AI_FIX_FROM = {("improved_heavy_tank_default", "special_type_slot_3"): "secondary_cannon_support_cannon"}

_RADIO = re.compile(r"tank_radio_\w+")
_SLOT = re.compile(r"special_type_slot_(\d+)")
_NONE_LINE = re.compile(r"(?m)^[ \t]*special_type_slot_\d+[ \t]*=[ \t]*%s[ \t]*\r?\n" % NONE)
_NONE_LINE_ONE = re.compile(r"[ \t]*special_type_slot_\d+[ \t]*=[ \t]*%s[ \t]*\r?\n" % NONE)
_NONE_WORD_LINE = re.compile(r"(?m)^[ \t]*%s[ \t]*\r?\n" % NONE)
_EXPECT = {}


class ApplyError(Exception):
    """A refusal or a failure the tool reports: nothing was written, or the run was rolled back."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _enc(text):
    return text.encode("utf-8", "surrogateescape")


def _dec(data):
    return data.decode("utf-8", "surrogateescape")


def _num(x):
    """A number as game text: 100.0 reads 100, 108.5 reads 108.5."""
    s = repr(round(float(x), 6))
    return s[:-2] if s.endswith(".0") else s


def _is_number(token, value):
    try:
        return float(token) == float(value)
    except (TypeError, ValueError):
        return False


def _apply_edits(text, edits):
    """text with each (start, end, new, order) span replaced, from the end of the text to the start. Inserts at one offset
    read in `order`. Spans must not overlap."""
    edits = sorted(edits, key=lambda e: (e[0], e[1], e[3]))
    for a, b in zip(edits, edits[1:]):
        if a[1] > b[0]:
            raise ValueError("edits overlap at offsets %d and %d" % (a[0], b[0]))
    for start, end, new, _ in reversed(edits):
        text = text[:start] + new + text[end:]
    return text


def _block_end_point(text, blk):
    """The offset after the last non-blank line of the block's body, where new lines go before the closing brace. The
    closing brace must be the first thing on its line."""
    close = blk.end - 1
    ls = tc_text.line_start(text, close)
    if text[ls:close].strip(" \t"):
        raise PreconditionError("closing brace of block %s at line %d is not the first thing on its line"
                                % (blk.name, tc_text.line_no(text, close)))
    floor = tc_text.line_end(text, blk.open)
    pos = ls
    while pos > floor:
        prev = tc_text.line_start(text, pos - 1)
        if text[prev:pos].strip(" \t\r\n"):
            break
        pos = prev
    return pos


def _body_indent(text, blk, first=False):
    """The indent of the block's last (or first) assignment line; the key's indent plus a tab for an empty block."""
    asg = TD._assignments(text, blk)
    if asg:
        return tc_text.indent_of(text, asg[0][2] if first else asg[-1][2])
    return tc_text.indent_of(text, blk.start) + "\t"


def _own_lines(text, blk):
    first, last = tc_text.line_start(text, blk.start), tc_text.line_end(text, blk.end - 1)
    return not text[first:blk.start].strip(" \t") and not text[blk.end:last].strip(" \t\r\n")


def exact_entry_lines(indent, module, cost):
    """The four lines of a can_convert_from entry that names one part."""
    return [indent + "can_convert_from = {", indent + "\tmodule = %s" % module,
            indent + "\tconvert_cost_ic = %s" % _num(cost), indent + "}"]


def category_entry_lines(indent, category, cost):
    return [indent + "can_convert_from = {", indent + "\tmodule_category = %s" % category,
            indent + "\tconvert_cost_ic = %s" % _num(cost), indent + "}"]


def _dismantle_edit(text, blk, value, eol):
    """((start, end, new, order), {mode, old, new}) for the dismantle_cost_ic of one module block: the value is replaced
    when the line exists, else one line goes after the xp_cost line (after the last line when there is no xp_cost)."""
    asg = TD._assignments(text, blk)
    dis = [a for a in asg if a[0] == "dismantle_cost_ic"]
    if len(dis) > 1:
        raise PreconditionError("%s has %d dismantle_cost_ic lines" % (blk.name, len(dis)))
    if dis:
        _, old, start, end = dis[0]
        return (start, end, value, 0), {"mode": "replaced", "old": old, "new": value}
    xp = [a for a in asg if a[0] == "xp_cost"]
    if xp:
        start, end = xp[-1][2], xp[-1][3]
        pos = tc_text.line_end(text, end)
        if not re.fullmatch(r"[ \t]*(#[^\r\n]*)?\r?\n", text[end:pos]):
            raise PreconditionError("%s: the xp_cost line at line %d holds more than the xp_cost value"
                                    % (blk.name, tc_text.line_no(text, start)))
        indent = tc_text.indent_of(text, start)
    else:
        pos = _block_end_point(text, blk)
        indent = _body_indent(text, blk)
    return (pos, pos, "%sdismantle_cost_ic = %s%s" % (indent, value, eol), 0), {"mode": "added", "old": None, "new": value}


def set_dismantle(text, blk, value):
    """text with the dismantle_cost_ic of the module block blk set to value (replace the value, else add one line)."""
    edit, _ = _dismantle_edit(text, blk, str(value), tc_text.detect_eol(text))
    return _apply_edits(text, [edit])


def transform_modules(rel, text):
    """(new text, stats) for the module file: None inside the wrapper, the removal fee and the entries of the 25 fee
    parts. Any other file comes back unchanged."""
    if rel != MODULES:
        return text, {}
    tc_text.refuse_present(text, [NONE])
    tops = tc_text.all_blocks(text)
    if [b.name for b in tops] != [WRAPPER]:
        raise PreconditionError("%s: expected one top-level %s block, found %s" % (rel, WRAPPER, [b.name for b in tops]))
    wrap = tops[0]
    kids = tc_text.all_blocks(text, wrap.open + 1, wrap.end - 1)
    index = defaultdict(list)
    for kid in kids:
        index[kid.name].append(kid)
    for name in special.FEE_PARTS + special.DRIVE_KEYS:
        if len(index.get(name, ())) != 1:
            raise PreconditionError("%s: module %s found %d times, expected 1" % (rel, name, len(index.get(name, ()))))
    drives = {}
    for name in special.DRIVE_KEYS:
        blk = index[name][0]
        prices = [a for c in TD._children(text, blk, "add_stats") for a in TD._assignments(text, c) if a[0] == "build_cost_ic"]
        fees = [a for a in TD._assignments(text, blk) if a[0] == "dismantle_cost_ic"]
        want = special.DRIVE_PRICE[name]
        if len(prices) != 1 or len(fees) != 1 or not _is_number(prices[0][1], want) or not _is_number(fees[0][1], want):
            raise PreconditionError("%s: drive %s must hold build price and removal fee %s, found %s and %s"
                                    % (rel, name, _num(want), [p[1] for p in prices], [f[1] for f in fees]))
        drives[name] = {"ic": want}
    eol = tc_text.detect_eol(text)
    edits, fee_lines, entries = [], {}, {}
    for key in special.FEE_PARTS:
        blk = index[key][0]
        if TD._children(text, blk, "can_convert_from"):
            raise PreconditionError("%s: %s already has a can_convert_from entry" % (rel, key))
        fee = _num(special.LISTED_FEE if key in special.LISTED else special.AUDIT_FEE)
        edit, info = _dismantle_edit(text, blk, fee, eol)
        edits.append(edit)
        fee_lines[key] = info
        indent = _body_indent(text, blk, first=True)
        rows, lines = [], []
        for module, category, cost in special.entries_for(key, drives):
            if module is None:
                rows.append(["module_category", category, _num(cost)])
                lines += category_entry_lines(indent, category, cost)
            else:
                rows.append(["module", module, _num(cost)])
                lines += exact_entry_lines(indent, module, cost)
        entries[key] = rows
        pos = _block_end_point(text, blk)
        edits.append((pos, pos, "".join(line + eol for line in lines), 1))
    close = wrap.end - 1
    pos = tc_text.line_start(text, close)
    if text[pos:close].strip(" \t"):
        raise PreconditionError("%s: the closing brace of %s is not the first thing on its line" % (rel, WRAPPER))
    key_indent, body = tc_text.indent_of(text, kids[-1].start), _body_indent(text, kids[-1], first=True)
    none_lines = [key_indent + "%s = {" % NONE, body + 'abbreviation = "none"', body + "category = %s" % NONE_CATEGORY,
                  body + "sfx = sfx_ui_sd_module_turret", body + "add_stats = {", body + "}", body + "xp_cost = 0", key_indent + "}"]
    none_text = "".join(line + eol for line in none_lines)
    edits.append((pos, pos, none_text, 2))
    count = sum(len(v) for v in entries.values())
    stats = {"fee_lines": fee_lines, "entries": entries, "none_block": none_text,
             "counts": {"fee parts": len(fee_lines), "entries": count, "none blocks": 1,
                        "replaced": sum(1 for v in fee_lines.values() if v["mode"] == "replaced"),
                        "added": sum(1 for v in fee_lines.values() if v["mode"] == "added")}}
    return _apply_edits(text, edits), stats


def transform_chassis(rel, text):
    """(new text, stats): required = no becomes yes in every special_type_slot_N block of tank_chassis.txt. Any other
    file (vanilla_chassis.txt too) comes back unchanged."""
    if rel != CHASSIS:
        return text, {"flipped": []}
    edits, flipped = [], []
    for top in tc_text.all_blocks(text):
        for hull in tc_text.all_blocks(text, top.open + 1, top.end - 1):
            for ms in TD._children(text, hull, "module_slots"):
                for slot in tc_text.all_blocks(text, ms.open + 1, ms.end - 1):
                    if not _SLOT.fullmatch(slot.name):
                        continue
                    req = [a for a in TD._assignments(text, slot) if a[0] == "required"]
                    if len(req) != 1 or req[0][1] != "no":
                        raise PreconditionError("%s: %s of %s holds required lines %s, expected one required = no"
                                                % (rel, slot.name, hull.name, [a[1] for a in req]))
                    edits.append((req[0][2], req[0][3], "yes", 0))
                    flipped.append([hull.name, slot.name])
    if len({tuple(f) for f in flipped}) != len(flipped):
        raise PreconditionError("%s: a hull and slot name pair appears twice" % rel)
    return _apply_edits(text, edits), {"flipped": flipped}


def slots_from_ds(ds):
    """Each hull type to its special slot numbers: a role copy takes its base hull's slots, a hull with
    module_slots = inherit takes its parent's, any other hull its own."""
    chassis = ds["chassis"]
    cache = {}

    def resolve(name, depth=0):
        if name in cache:
            return cache[name]
        if depth > 50:
            raise ValueError("chassis parent loop at %s" % name)
        c = chassis[name]
        if c.get("role_of") in chassis:
            got = resolve(c["role_of"], depth + 1)
        elif c.get("module_slots_inherit") and c.get("parent") in chassis:
            got = resolve(c["parent"], depth + 1)
        else:
            got = tuple(sorted(int(s.rsplit("_", 1)[1]) for s in c.get("slots", {}) if s.startswith(SLOT_PREFIX)))
        cache[name] = got
        return got

    return {name: resolve(name) for name in chassis}


_DS_BY_ROOT = {}


def dataset_for(root):
    """The dataset of the tree at root, built by tc_dataset in its own process."""
    folder = Path(tempfile.mkdtemp(prefix="tc_special_ds_"))
    try:
        tc_dataset.build(Path(root), folder / "ds.json")
        ds = tc_dataset.load(folder / "ds.json")
    finally:
        shutil.rmtree(str(folder), True)
    _DS_BY_ROOT[str(Path(root).resolve())] = ds
    return ds


def slots_by_type(root, ds=None):
    """slots_from_ds of the dataset of the tree at root; the dataset builder runs only when ds is None."""
    if ds is None:
        ds = dataset_for(root)
    return slots_from_ds(ds)


def _slots_and_ds(root, ds):
    """(slots, dataset) of the tree at root. Raises ApplyError when no dataset stands behind the slots, because the legality
    check of the AI parts would then not run."""
    slots = slots_by_type(root, ds)
    ds = ds or _DS_BY_ROOT.get(str(Path(root).resolve()))
    if ds is None:
        raise ApplyError("no dataset of %s is available, so the AI parts cannot be checked" % root)
    return slots, ds


def _fill_lines(text, modules, hull, eol):
    named = set()
    for key, value, _, _ in TD._assignments(text, modules):
        if not key.startswith(SLOT_PREFIX):
            continue
        if key in named:
            raise PreconditionError("slot %s is named twice (line %d)" % (key, tc_text.line_no(text, modules.start)))
        if value == "empty":
            raise PreconditionError("slot %s holds the word empty (line %d)" % (key, tc_text.line_no(text, modules.start)))
        named.add(key)
    missing = [n for n in hull if "%s%d" % (SLOT_PREFIX, n) not in named]
    if not missing:
        return 0, None
    indent = _body_indent(text, modules)
    return len(missing), "".join("%s%s%d = %s%s" % (indent, SLOT_PREFIX, n, NONE, eol) for n in missing)


def transform_design(rel, text, slots):
    """(new text, stats) for a file of premade designs: special_type_slot_N = tank_special_none in each tank design that
    leaves a special slot of its hull empty. A design whose type is not in slots is skipped and counted."""
    tc_text.refuse_present(text, [NONE])
    eol = tc_text.detect_eol(text)
    edits, designs, filled = [], 0, 0
    skipped = defaultdict(int)
    for blk in TD._variant_blocks(text):
        ty = TD._last_value(TD._assignments(text, blk), "type")
        if ty not in slots:
            skipped[str(ty)] += 1
            continue
        hull = slots[ty]
        if not hull:
            continue
        mods = TD._children(text, blk, "modules")
        line = tc_text.line_no(text, blk.start)
        if len(mods) != 1:
            raise PreconditionError("%s: design of type %s at line %d has %d modules blocks, expected 1" % (rel, ty, line, len(mods)))
        try:
            count, add = _fill_lines(text, mods[0], hull, eol)
            if not count:
                continue
            pos = _block_end_point(text, mods[0])
        except PreconditionError as exc:
            raise PreconditionError("%s: design of type %s at line %d: %s" % (rel, ty, line, exc)) from None
        edits.append((pos, pos, add, 0))
        designs += 1
        filled += count
    return _apply_edits(text, edits), {"designs": designs, "slots": filled, "skipped": dict(skipped)}


def _ai_templates(text):
    """(site, group block, design block, target_variant block) for each template of an AI file, in file order."""
    sites = TD._ai_sites(text)
    found = []
    for group in tc_text.all_blocks(text):
        for design in tc_text.all_blocks(text, group.open + 1, group.end - 1):
            targets = TD._children(text, design, "target_variant")
            if targets:
                found.append((group, design, targets[-1]))
    if len(found) != len(sites) or any(s.name != "%s/%s" % (g.name, d.name) for s, (g, d, _) in zip(sites, found)):
        raise PreconditionError("the template walk disagrees with tc_designs._ai_sites")
    return [(s,) + f for s, f in zip(sites, found)]


def _line_of(text, offset):
    first, last = tc_text.line_start(text, offset), tc_text.line_end(text, offset)
    return first, last, text[first:last]


def transform_ai(rel, text, slots, fixes):
    """(new text, stats) for an AI file: the radio moves from special slot 1 to radio_slot (the key is renamed in place),
    tank_special_none fills each special slot the template leaves unnamed, tank_special_none joins each allowed_modules
    block, and each fix whose slot still holds AI_FIX_FROM's part gets the new part. A fix without an AI_FIX_FROM entry is refused."""
    for name, slot in fixes:
        if (name, slot) not in AI_FIX_FROM:
            raise PreconditionError("AI fix %s %s has no AI_FIX_FROM entry, so the part it replaces is not known" % (name, slot))
    tc_text.refuse_present(text, [NONE])
    eol = tc_text.detect_eol(text)
    edits, rows = [], []
    names = set()
    for site, group, design, target in _ai_templates(text):
        if site.name in names:
            raise PreconditionError("%s: template %s is defined twice" % (rel, site.name))
        names.add(site.name)
        ty = site.chassis
        if ty not in slots:
            raise PreconditionError("%s: template %s has hull type %s, which is not in the slot table" % (rel, site.name, ty))
        mods = TD._children(text, target, "modules")
        if len(mods) != 1:
            raise PreconditionError("%s: template %s has %d modules blocks, expected 1" % (rel, site.name, len(mods)))
        asg = TD._assignments(text, mods[0])
        if any(a[0] == "radio_slot" for a in asg):
            raise PreconditionError("%s: template %s already names radio_slot" % (rel, site.name))
        specials = {}
        for key, value, start, end in asg:
            if key.startswith(SLOT_PREFIX):
                if key in specials:
                    raise PreconditionError("%s: template %s names %s twice" % (rel, site.name, key))
                specials[key] = (value, start, end)
        radios = [(k, v) for k, (v, _, _) in specials.items() if _RADIO.fullmatch(v)]
        radio = None
        if len(radios) > 1 or (radios and radios[0][0] != SLOT_PREFIX + "1"):
            raise PreconditionError("%s: template %s holds radios %s, expected one in %s1" % (rel, site.name, radios, SLOT_PREFIX))
        if radios:
            slot, part = radios[0]
            first, last, line = _line_of(text, specials[slot][1])
            m = re.fullmatch(r"([ \t]*)(%s)([ \t]*=[ \t]*)(%s)([ \t]*(?:#[^\r\n]*)?)(\r?\n?)" % (re.escape(slot), re.escape(part)), line)
            if not m:
                raise PreconditionError("%s: the radio line of template %s at line %d is not a plain line" % (rel, site.name, tc_text.line_no(text, first)))
            edits.append((first + len(m.group(1)), first + len(m.group(1)) + len(slot), "radio_slot", 0))
            radio = {"slot": slot, "part": part, "old_line": line[:len(line) - len(m.group(6))]}
        fix = None
        for (name, slot), new in fixes.items():
            if name == design.name and slot in specials and AI_FIX_FROM.get((name, slot)) == specials[slot][0]:
                edits.append((specials[slot][1], specials[slot][2], new, 0))
                fix = {"slot": slot, "old": specials[slot][0], "new": new}
        named = {k for k in specials if not (radio and k == radio["slot"])}
        gaps = [n for n in slots[ty] if "%s%d" % (SLOT_PREFIX, n) not in named]
        if gaps:
            indent = _body_indent(text, mods[0])
            pos = _block_end_point(text, mods[0])
            edits.append((pos, pos, "".join("%s%s%d = %s%s" % (indent, SLOT_PREFIX, n, NONE, eol) for n in gaps), 1))
        for blk in site.allowed:
            pos = _block_end_point(text, blk)
            last = text[tc_text.line_start(text, pos - 1):pos] if pos > tc_text.line_end(text, blk.open) else ""
            indent = re.match(r"[ \t]*", last).group(0) if last.strip() else tc_text.indent_of(text, blk.start) + "\t"
            edits.append((pos, pos, "%s%s%s" % (indent, NONE, eol), 1))
        rows.append({"template": site.name, "radio": radio, "none": ["%s%d" % (SLOT_PREFIX, n) for n in gaps],
                     "allowed": len(site.allowed), "fix": fix})
    stats = {"templates": len(rows), "radios": sum(1 for r in rows if r["radio"]), "none_lines": sum(len(r["none"]) for r in rows),
             "allowed": sum(r["allowed"] for r in rows), "fixes": sum(1 for r in rows if r["fix"]), "edits": rows}
    return _apply_edits(text, edits), stats


def none_loc():
    """The loc file: BOM, CRLF, one line that names the part None."""
    return b"\xef\xbb\xbf" + b'l_english:\r\n %s:0 "None"\r\n' % NONE.encode("ascii")


def none_gfx():
    """The sprite file: GFX_EMI_<part> shows the empty-slot picture of the game."""
    rows = ["spriteTypes = {", "", "\tspriteType = {", '\t\tname = "%s"' % SPRITE, '\t\ttextureFile = "%s"' % SPRITE_TEXTURE,
            "\t\tlegacy_lazy_load = no", "\t}", "}"]
    return "".join(r + "\r\n" for r in rows).encode("utf-8")


def design_files(root):
    """Files of the four scan roots that name create_equipment_variant, as relative paths."""
    out = []
    for folder in DESIGN_ROOTS:
        base = Path(root) / folder
        if base.is_dir():
            out += [p.relative_to(root).as_posix() for p in sorted(base.rglob("*.txt")) if p.is_file() and b"create_equipment_variant" in p.read_bytes()]
    return out


def ai_files(root):
    base = Path(root) / AI_DIR
    return [p.relative_to(root).as_posix() for p in sorted(base.glob("*_tank.txt"))] if base.is_dir() else []


def _category(ds, part):
    if part in ds["modules"]:
        return ds["modules"][part]["category"]
    return NONE_CATEGORY if part == NONE else None


def _slot_categories(ds, ty, slot, parts):
    """Categories a slot takes: its own list plus what the other parts of the design grant it. None when the hull has no such slot."""
    info = ds["chassis"][ty]["slots"].get(slot)
    if info is None:
        return None
    allowed = set(info["allowed"])
    for part in parts:
        if part in ds["modules"]:
            allowed |= set(ds["modules"][part]["allowed_module_categories"].get(slot, ()))
    return allowed


def _nearest(ds, allowed, part):
    """The part of an allowed category that shares the longest name start with part, then has the nearest build price."""
    def start(a, b):
        n = 0
        while n < min(len(a), len(b)) and a[n] == b[n]:
            n += 1
        return n

    price = ds["modules"].get(part, {}).get("add_stats", {}).get("build_cost_ic", 0)
    best = None
    for name, mod in ds["modules"].items():
        if mod["category"] not in allowed or name == part:
            continue
        key = (-start(name, part), abs(mod["add_stats"].get("build_cost_ic", 0) - price), name)
        if best is None or key < best[0]:
            best = (key, name)
    return best[1] if best else None


def _ai_table(rel, old_text, stats, ds):
    """Rows of the AI table: per template the radio moved, None named, fix, and each part that is illegal in its slot with
    the nearest legal part and why. A part the layer leaves illegal (not mended by a fix) is listed in row['unhandled']."""
    found = {s.name: (s, t) for s, g, d, t in _ai_templates(old_text)}
    rows = []
    for e in stats["edits"]:
        site, target = found[e["template"]]
        ty = site.chassis
        asg = TD._assignments(old_text, TD._children(old_text, target, "modules")[-1])
        specials = {k: v for k, v, _, _ in asg if k.startswith(SLOT_PREFIX)}
        radio_slot = e["radio"]["slot"] if e["radio"] else None
        final = {k: v for k, v in specials.items() if k != radio_slot}
        if e["fix"]:
            final[e["fix"]["slot"]] = e["fix"]["new"]
        for slot in e["none"]:
            final[slot] = NONE
        parts = list(final.values()) + ([e["radio"]["part"]] if e["radio"] else [])
        parts += [v for k, v, _, _ in asg if not k.startswith(SLOT_PREFIX) and isinstance(v, str)]
        illegal, unhandled = [], []
        for slot, part in specials.items():
            if slot == radio_slot:
                continue
            allowed = _slot_categories(ds, ty, slot, parts)
            cat = _category(ds, part)
            if allowed is not None and cat in allowed:
                continue
            near = _nearest(ds, allowed or set(), part)
            why = ("%s is category %s; %s of %s takes %s; nearest by shared name start, then build price"
                   % (part, cat, slot, ty, ", ".join(sorted(allowed)) if allowed else "nothing (no such slot)"))
            covered = bool(e["fix"] and e["fix"]["slot"] == slot)
            illegal.append({"slot": slot, "part": part, "category": cat, "nearest": near, "why": why, "mended_by_fix": covered,
                            "fix_matches_nearest": covered and e["fix"]["new"] == near})
            if not covered:
                unhandled.append("%s %s: %s" % (e["template"], slot, why))
        for slot, part in final.items():
            allowed = _slot_categories(ds, ty, slot, parts)
            if allowed is None or _category(ds, part) not in allowed:
                unhandled.append("%s %s: %s is not allowed after the layer" % (e["template"], slot, part))
        if e["radio"]:
            allowed = _slot_categories(ds, ty, "radio_slot", parts)
            if allowed is None or _category(ds, e["radio"]["part"]) not in allowed:
                unhandled.append("%s: %s is not allowed in radio_slot" % (e["template"], e["radio"]["part"]))
        rows.append({"template": e["template"], "type": ty, "radio": e["radio"] and e["radio"]["part"], "none": e["none"],
                     "allowed": e["allowed"], "fix": e["fix"], "illegal": illegal, "unhandled": unhandled})
    return rows


def build(root, slots=None, ds=None, only=None):
    """({rel: (old bytes, new bytes, stats)}, {rel: new file bytes}) read from root. Writes nothing. With ds, the AI templates
    are checked for legality and a part that stays illegal stops the build. only (a set of paths) builds just those edited
    files, for a resume."""
    root = Path(root)
    if slots is None:
        slots = slots_by_type(root, ds)
    if only is None:
        for rel in (NEW_LOC, NEW_GFX):
            if (root / rel).exists():
                raise PreconditionError("%s already exists" % rel)
    files = [MODULES, CHASSIS] + design_files(root) + ai_files(root)
    ai = set(ai_files(root))
    edited, bad = {}, []
    for rel in files:
        if only is not None and rel not in only:
            continue
        old = (root / rel).read_bytes()
        text = _dec(old)
        if rel == MODULES:
            new, st = transform_modules(rel, text)
        elif rel == CHASSIS:
            new, st = transform_chassis(rel, text)
        elif rel in ai:
            if not TD._ai_sites(text):
                continue
            new, st = transform_ai(rel, text, slots, AI_FIXES)
            if ds is not None:
                st["table"] = _ai_table(rel, text, st, ds)
                bad += [u for row in st["table"] for u in row["unhandled"]]
        else:
            new, st = transform_design(rel, text, slots)
            lost = sorted(t for t in st["skipped"] if "tank" in t and "chassis" in t)
            if lost:
                raise PreconditionError("%s: tank design type %s is not in the slot table" % (rel, ", ".join(lost)))
        if new != text:
            edited[rel] = (old, _enc(new), st)
    if bad:
        raise PreconditionError("AI parts that stay illegal in their slot: " + "; ".join(bad))
    if only is None:
        done = defaultdict(int)
        for rel in ai:
            for row in edited.get(rel, (None, None, {"edits": []}))[2]["edits"]:
                if row["fix"]:
                    done[(row["template"].split("/", 1)[1], row["fix"]["slot"])] += 1
        for key in AI_FIXES:
            if done[key] != 1:
                raise PreconditionError("AI fix %s %s applied %d times, expected 1" % (key[0], key[1], done[key]))
    return edited, {NEW_LOC: none_loc(), NEW_GFX: none_gfx()}


# ----------------------------------------------------------------------------------------------------- reversal

class _Tally:
    """How many recorded edits a reversal found. missing: edits that are not there; altered: edits whose value was changed."""

    def __init__(self):
        self.found = self.total = 0
        self.missing, self.altered, self.notes = [], [], []

    def have(self, n=1):
        self.found += n
        self.total += n

    def lack(self, n, msg):
        self.total += n
        self.missing.append(msg)

    def alter(self, n, msg):
        self.total += n
        self.altered.append(msg)


def _same(a, b):
    return a == b or (_is_number(a, b) if a is not None and b is not None else False)


def _entry_key(text, blk):
    """(kind, name, cost token) of a can_convert_from block of one module or one category, else None."""
    values = {}
    for key, value, _, _ in TD._assignments(text, blk):
        values.setdefault(key, []).append(value)
    for kind in ("module", "module_category"):
        if kind in values and len(values[kind]) == 1 and len(values.get("convert_cost_ic", ())) == 1:
            return kind, values[kind][0], values["convert_cost_ic"][0]
    return None


def _reverse_modules(rel, text, stats):
    t, edits = _Tally(), []
    units = len(stats["fee_lines"]) + sum(len(v) for v in stats["entries"].values()) + 1
    tops = [b for b in tc_text.all_blocks(text) if b.name == WRAPPER]
    if len(tops) != 1:
        t.lack(units, "%s: no single %s block" % (rel, WRAPPER))
        return text, t
    kids = tc_text.all_blocks(text, tops[0].open + 1, tops[0].end - 1)
    index = defaultdict(list)
    for kid in kids:
        index[kid.name].append(kid)
    for key, info in stats["fee_lines"].items():
        rows = stats["entries"][key]
        blocks = index.get(key, [])
        if len(blocks) != 1:
            (t.lack if not blocks else t.alter)(1 + len(rows), "module %s found %d times" % (key, len(blocks)))
            continue
        blk = blocks[0]
        dis = [a for a in TD._assignments(text, blk) if a[0] == "dismantle_cost_ic"]
        if len(dis) > 1:
            t.alter(1, "%s has %d dismantle_cost_ic lines" % (key, len(dis)))
        elif not dis:
            t.lack(1, "%s has no dismantle_cost_ic line" % key)
        else:
            _, value, start, end = dis[0]
            if not _same(value, info["new"]):
                if info["mode"] == "replaced" and _same(value, info["old"]):
                    t.lack(1, "%s still holds dismantle_cost_ic = %s" % (key, value))
                else:
                    t.alter(1, "%s: dismantle_cost_ic is %s, the layer wrote %s" % (key, value, info["new"]))
            elif info["mode"] == "replaced":
                edits.append((start, end, info["old"], 0))
                t.have()
            else:
                first, last, line = _line_of(text, start)
                if re.fullmatch(r"[ \t]*dismantle_cost_ic[ \t]*=[ \t]*%s[ \t]*\r?\n" % re.escape(value), line):
                    edits.append((first, last, "", 0))
                    t.have()
                else:
                    t.alter(1, "%s: the dismantle_cost_ic line at line %d holds more than the layer wrote" % (key, tc_text.line_no(text, first)))
        children = defaultdict(list)
        for child in TD._children(text, blk, "can_convert_from"):
            ek = _entry_key(text, child)
            if ek:
                children[(ek[0], ek[1])].append((ek[2], child))
        for kind, name, cost in rows:
            hits = children.get((kind, name), [])
            match = [h for h in hits if _same(h[0], cost)]
            if not hits:
                t.lack(1, "%s has no entry for %s" % (key, name))
            elif not match:
                t.alter(1, "%s: the entry for %s costs %s, the layer wrote %s" % (key, name, hits[0][0], cost))
            elif not _own_lines(text, match[0][1]):
                t.alter(1, "%s: the entry for %s shares a line with other text" % (key, name))
            else:
                blk2 = match[0][1]
                edits.append((tc_text.line_start(text, blk2.start), tc_text.line_end(text, blk2.end - 1), "", 0))
                t.have()
    nones = index.get(NONE, [])
    if len(nones) != 1:
        (t.lack if not nones else t.alter)(1, "module %s found %d times" % (NONE, len(nones)))
    else:
        first, last = tc_text.line_start(text, nones[0].start), tc_text.line_end(text, nones[0].end - 1)
        if text[first:last].replace("\r\n", "\n") != stats["none_block"].replace("\r\n", "\n"):
            t.alter(1, "the %s block was changed" % NONE)
        else:
            edits.append((first, last, "", 0))
            t.have()
    return _apply_edits(text, edits), t


def _reverse_chassis(rel, text, stats):
    t, edits = _Tally(), []
    wanted = {h for h, _ in stats["flipped"]}
    index = defaultdict(list)
    for top in tc_text.all_blocks(text):
        for hull in tc_text.all_blocks(text, top.open + 1, top.end - 1):
            if hull.name in wanted:
                for ms in TD._children(text, hull, "module_slots"):
                    for slot in tc_text.all_blocks(text, ms.open + 1, ms.end - 1):
                        index[(hull.name, slot.name)].append(slot)
    for hull, slot in stats["flipped"]:
        blocks = index.get((hull, slot), [])
        if len(blocks) != 1:
            (t.lack if not blocks else t.alter)(1, "%s %s found %d times" % (hull, slot, len(blocks)))
            continue
        req = [a for a in TD._assignments(text, blocks[0]) if a[0] == "required"]
        if len(req) != 1:
            t.alter(1, "%s %s has %d required lines" % (hull, slot, len(req)))
        elif req[0][1] == "yes":
            edits.append((req[0][2], req[0][3], "no", 0))
            t.have()
        elif req[0][1] == "no":
            t.lack(1, "%s %s reads required = no" % (hull, slot))
        else:
            t.alter(1, "%s %s reads required = %s" % (hull, slot, req[0][1]))
    return _apply_edits(text, edits), t


def _reverse_design(rel, text, stats):
    t = _Tally()
    found = len(_NONE_LINE.findall(text))
    total = stats["slots"]
    t.have(min(found, total))
    if found < total:
        t.lack(total - found, "%s holds %d None lines, the record has %d" % (rel, found, total))
    if found > total:
        t.notes.append("%s holds %d more None lines than the record (%d against %d); all are removed" % (rel, found - total, found, total))
    return _NONE_LINE.sub("", text), t


def _reverse_ai(rel, text, stats):
    t = _Tally()
    for e in stats["edits"]:
        units = (1 if e["fix"] else 0) + (1 if e["radio"] else 0) + len(e["none"]) + e["allowed"]
        temps = [x for x in _ai_templates(text) if x[0].name == e["template"]]
        mods = TD._children(text, temps[0][3], "modules") if len(temps) == 1 else []
        if len(temps) != 1 or len(mods) != 1:
            (t.lack if not temps else t.alter)(units, "template %s found %d times with %d modules blocks" % (e["template"], len(temps), len(mods)))
            continue
        site = temps[0][0]
        edits = []
        by_key = defaultdict(list)
        for a in TD._assignments(text, mods[0]):
            by_key[a[0]].append(a)
        if e["fix"]:
            f, hits = e["fix"], by_key.get(e["fix"]["slot"], [])
            if len(hits) != 1:
                t.lack(1, "%s: %s found %d times" % (e["template"], f["slot"], len(hits)))
            elif hits[0][1] == f["new"]:
                edits.append((hits[0][2], hits[0][3], f["old"], 0))
                t.have()
            elif hits[0][1] == f["old"]:
                t.lack(1, "%s: %s still holds %s" % (e["template"], f["slot"], f["old"]))
            else:
                t.alter(1, "%s: %s holds %s, the layer wrote %s" % (e["template"], f["slot"], hits[0][1], f["new"]))
        if e["radio"]:
            r, hits = e["radio"], by_key.get("radio_slot", [])
            if len(hits) != 1:
                t.lack(1, "%s: radio_slot found %d times" % (e["template"], len(hits)))
            else:
                first, last, line = _line_of(text, hits[0][2])
                m = re.match(r"([ \t]*)radio_slot", line)
                want = r["old_line"].replace(r["slot"], "radio_slot", 1)
                if hits[0][1] != r["part"] or not m or line.rstrip("\r\n") != want:
                    t.alter(1, "%s: the radio_slot line was changed" % e["template"])
                else:
                    edits.append((first + len(m.group(1)), first + len(m.group(0)), r["slot"], 0))
                    t.have()
        for slot in e["none"]:
            hits = by_key.get(slot, [])
            if len(hits) != 1 or hits[0][1] != NONE:
                (t.alter if len(hits) > 1 else t.lack)(1, "%s: %s does not hold %s" % (e["template"], slot, NONE))
                continue
            first, last, line = _line_of(text, hits[0][2])
            if _NONE_LINE_ONE.fullmatch(line):
                edits.append((first, last, "", 0))
                t.have()
            else:
                t.alter(1, "%s: the %s line holds more than the layer wrote" % (e["template"], slot))
        count = 0
        for blk in site.allowed:
            m = _NONE_WORD_LINE.search(text, blk.open, blk.end)
            if m:
                edits.append((m.start(), m.end(), "", 0))
                count += 1
        t.have(count)
        if count < e["allowed"]:
            t.lack(e["allowed"] - count, "%s: %d of %d allowed_modules blocks hold %s" % (e["template"], count, e["allowed"], NONE))
        text = _apply_edits(text, edits)
    return text, t


def _reverse(rel, text, stats):
    """(text with the recorded edits taken out, tally of what was found) for one edited file."""
    if rel == MODULES:
        return _reverse_modules(rel, text, stats)
    if rel == CHASSIS:
        return _reverse_chassis(rel, text, stats)
    if rel.startswith(AI_DIR + "/"):
        return _reverse_ai(rel, text, stats)
    return _reverse_design(rel, text, stats)


def reverse_text(rel, text, stats):
    """The text before the layer, for a text that holds every recorded edit. Raises ApplyError when one is missing or changed."""
    new, t = _reverse(rel, text, stats)
    if t.altered or t.missing:
        raise ApplyError("%s: %s" % (rel, "; ".join(t.altered + t.missing)))
    return new


# ------------------------------------------------------------------------------------------- record and writing

def load_record(record_dir):
    path = Path(record_dir) / RECORD
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def _write_record(record_dir, rec):
    path = Path(record_dir) / RECORD
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + TMP_SUFFIX)
    tmp.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def _write_atomic(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + TMP_SUFFIX)
    try:
        tmp.write_bytes(data)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()
    if path.read_bytes() != data:
        raise ApplyError("read-back of %s differs from what was written" % path)


def _put(path, data):
    """Write one file of the layer. When apply named the bytes this file must hold now, the file is re-hashed here, just
    before the temp file replaces it."""
    path = Path(path)
    want = _EXPECT.get(str(path))
    if want is not None:
        rel, h = want
        if (sha(path.read_bytes()) if path.exists() else None) != h:
            raise ApplyError("STOPPED: %s changed just before its write" % rel)
    _write_atomic(path, data)


def _check_root(root, rec):
    if Path(rec["root"]).resolve() != Path(root).resolve():
        raise ApplyError("record root %s is not %s" % (rec["root"], root))


def _current(root, rel):
    path = Path(root) / rel
    return path.read_bytes() if path.is_file() else None


def _lf_bytes(data):
    return data.replace(b"\r\n", b"\n")


def _created_matches(data, info):
    """True when a new file holds the bytes the layer wrote, or those bytes with every CRLF turned into LF."""
    return sha(data) == info["after"] or ("after_lf" in info and sha(_lf_bytes(data)) == info["after_lf"])


def _stable_build(root, slots, ds):
    for _ in range(3):
        edited, created = build(root, slots, ds)
        changed = [rel for rel, (old, _, _) in edited.items() if _current(root, rel) != old]
        if not changed:
            return edited, created
    raise ApplyError("apply refused, nothing written: %s changed while the tool built, three tries" % ", ".join(changed))


def _name_list(rels, limit=6):
    shown = ", ".join(rels[:limit])
    return shown + (" and %d more" % (len(rels) - limit) if len(rels) > limit else "")


def _recorded(rec):
    """[(rel, info, True for an edited file, False for a new file)] for every file of the record."""
    return [(r, i, True) for r, i in rec["edited"].items()] + [(r, i, False) for r, i in rec["created"].items()]


def _holds_layer(root, rel, info, edited):
    """True when the recorded file still holds any of the layer. A file whose state cannot be read counts as holding it."""
    try:
        now = _current(root, rel)
        if edited and now is not None and sha(now) == info["before"]:
            return False
        return _file_state(root, rel, info, edited) not in ("not applied", "missing")
    except Exception:  # noqa: BLE001
        return True


def _write_all(root, record_dir, rec, jobs):
    """Write jobs [(rel, old bytes or None, new bytes)] in order. On a failure roll back the files that hold this run's
    bytes (the rollback does not go through _put) and leave alone any file that someone else changed. Then read every
    recorded file: the record is set to undone only when none of them holds the layer. A resume leaves the files of the
    crashed first run in place, so after a failed resume the record stays at state writing."""
    root = Path(root)
    written = []
    try:
        for rel, old, new in jobs:
            _EXPECT[str(root / rel)] = (rel, None if old is None else sha(old))
            _put(root / rel, new)
            written.append(rel)
    except Exception as exc:
        left, rolled = [], 0
        for rel, old, new in reversed(jobs):
            path = root / rel
            now = _current(root, rel)
            if now is not None and sha(now) == sha(new):
                if old is None:
                    path.unlink()
                else:
                    _write_atomic(path, old)
                rolled += 1
            elif rel in written and now != old:
                left.append(rel)
        held = [rel for rel, info, edited in _recorded(rec) if rel not in left and _holds_layer(root, rel, info, edited)]
        if left or held:
            parts = []
            if left:
                parts.append("not rolled back, because someone else changed them: %s" % _name_list(left))
            if held:
                parts.append("these files still hold the layer: %s" % _name_list(held))
            raise ApplyError("apply stopped (%s); rolled back %d file(s) of this run; %s. The record stays at state writing; "
                             "run undo to take the layer out, or run apply again to finish it." % (exc, rolled, "; ".join(parts))) from exc
        rec["state"] = "undone"
        _write_record(record_dir, rec)
        raise ApplyError("apply stopped (%s); rolled back %d file(s), nothing of the layer is left." % (exc, rolled)) from exc
    finally:
        for rel, _, _ in jobs:
            _EXPECT.pop(str(root / rel), None)
    return written


def _backup(record_dir, rel, old):
    path = Path(record_dir) / BEFORE / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(old)
    if sha(path.read_bytes()) != sha(old):
        raise ApplyError("apply refused: backup of %s did not verify" % rel)


def apply(root, record_dir=RECORD_DIR, slots=None, ds=None):
    root, record_dir = Path(root), Path(record_dir)
    tc_paths.assert_mfu_root(root)
    rec = load_record(record_dir)
    if rec:
        _check_root(root, rec)
        if rec.get("state") == "applied":
            raise ApplyError("apply refused: %s says applied; run undo first" % RECORD)
    if slots is None:
        slots, ds = _slots_and_ds(root, ds)
    if rec and rec.get("state") == "writing":
        return _resume(root, record_dir, rec, slots, ds)
    edited, created = _stable_build(root, slots, ds)
    for rel in created:
        if (root / rel).exists():
            raise ApplyError("apply refused: %s already exists" % rel)
    rec = {"state": "writing", "root": str(root.resolve()), "tool": "special_apply.py",
           "time": datetime.datetime.now().isoformat(timespec="seconds"), "edited": {}, "created": {}}
    for rel, (old, new, st) in edited.items():
        _backup(record_dir, rel, old)
        rec["edited"][rel] = {"before": sha(old), "after": sha(new), "stats": st}
    for rel, data in created.items():
        rec["created"][rel] = {"after": sha(data), "after_lf": sha(_lf_bytes(data))}
    for rel, (old, _, _) in edited.items():
        if _current(root, rel) != old:
            raise ApplyError("apply refused, nothing written: %s changed during the run" % rel)
    _write_record(record_dir, rec)
    jobs = [(rel, None, data) for rel, data in created.items()] + [(rel, old, new) for rel, (old, new, _) in edited.items()]
    _write_all(root, record_dir, rec, jobs)
    rec["state"] = "applied"
    _write_record(record_dir, rec)
    return rec


def _resume(root, record_dir, rec, slots, ds):
    """Finish a run that stopped in state writing: skip each file that already holds its edits, build the rest."""
    todo, jobs = [], []
    for rel, info in rec["edited"].items():
        now = _current(root, rel)
        if now is None:
            raise ApplyError("resume refused: %s is missing; run undo" % rel)
        if sha(now) == info["after"]:
            continue
        if sha(now) == info["before"]:
            todo.append(rel)
            continue
        _, tally = _reverse(rel, _dec(now), info["stats"])
        if tally.found != tally.total or tally.altered:
            raise ApplyError("resume refused: %s is neither the file before nor the file after; run undo" % rel)
    edited, created = build(root, slots, ds, only=set(todo))
    for rel in todo:
        if rel not in edited:
            raise ApplyError("resume refused: %s builds to no change; run undo" % rel)
        old, new, _ = edited[rel]
        info = rec["edited"][rel]
        if sha(old) != info["before"] or sha(new) != info["after"]:
            raise ApplyError("resume refused: %s builds to other bytes than the record; run undo" % rel)
        backup = Path(record_dir) / BEFORE / rel
        if not backup.is_file() or sha(backup.read_bytes()) != info["before"]:
            raise ApplyError("resume refused: the backup of %s does not verify; run undo" % rel)
    for rel, data in created.items():
        now = _current(root, rel)
        if now is None:
            jobs.append((rel, None, data))
        elif not _created_matches(now, rec["created"][rel]):
            raise ApplyError("resume refused: %s holds other bytes than the record; run undo" % rel)
    jobs = jobs + [(rel, edited[rel][0], edited[rel][1]) for rel in todo]
    _write_all(root, record_dir, rec, jobs)
    rec["state"] = "applied"
    rec["resumed"] = [rel for rel, _, _ in jobs]
    _write_record(record_dir, rec)
    return rec


def _file_state(root, rel, info, edited):
    path = Path(root) / rel
    if not path.is_file():
        return "missing"
    data = path.read_bytes()
    if not edited:
        return "applied" if _created_matches(data, info) else "CHANGED BY SOMEONE ELSE"
    _, t = _reverse(rel, _dec(data), info["stats"])
    if t.total and t.found == t.total and not t.altered and not t.missing:
        return "applied"
    if t.found == 0 and not t.altered:
        return "not applied"
    return "partly applied (%d of %d)" % (t.found, t.total)


def status(root, record_dir=RECORD_DIR):
    """(record state or None, [(state, rel)]). Edited files are read by their text, never by whole-file hash."""
    rec = load_record(record_dir)
    if not rec:
        return None, []
    _check_root(root, rec)
    rows = [(_file_state(root, rel, info, True), rel) for rel, info in rec["edited"].items()]
    for rel, info in rec["created"].items():
        rows.append((_file_state(root, rel, info, False), rel))
    return rec["state"], rows


def _require_unchanged(root, rel, read_hash, done):
    """Raise unless the file still holds the bytes undo read for it (read_hash). done counts the files undo has already
    restored or deleted in this run."""
    path = Path(root) / rel
    if (sha(path.read_bytes()) if path.is_file() else None) != read_hash:
        raise ApplyError("undo stopped: %s changed while undo ran, so it was left alone. %d file(s) before it are restored "
                         "or deleted; the files after it are not touched. Run undo again." % (rel, done))


def undo(root, record_dir=RECORD_DIR):
    root, record_dir = Path(root), Path(record_dir)
    tc_paths.assert_mfu_root(root)
    rec = load_record(record_dir)
    if not rec:
        raise ApplyError("undo refused: no %s in %s" % (RECORD, record_dir))
    _check_root(root, rec)
    writing = rec.get("state") == "writing"
    plan, delete, seen, bad, notes = [], [], {}, [], []
    for rel, info in rec["edited"].items():
        data = _current(root, rel)
        if data is None:
            bad.append("%s is missing" % rel)
            continue
        if sha(data) == info["before"]:
            continue
        new, t = _reverse(rel, _dec(data), info["stats"])
        notes += t.notes
        if t.altered:
            bad.append("%s: %s" % (rel, "; ".join(t.altered)))
        elif sha(data) == info["after"]:
            if t.found != t.total or sha(_enc(new)) != info["before"]:
                bad.append("%s: the reversal does not give the backup" % rel)
            else:
                plan.append((rel, _enc(new), sha(data)))
        elif t.found == 0:
            notes.append("%s holds none of the layer's edits" % rel)
        elif t.missing and not writing:
            bad.append("%s: %s" % (rel, "; ".join(t.missing)))
        else:
            plan.append((rel, _enc(new), sha(data)))
    for rel, info in rec["created"].items():
        data = _current(root, rel)
        if data is None:
            continue
        if _created_matches(data, info):
            delete.append(rel)
            seen[rel] = sha(data)
        else:
            bad.append("%s holds other bytes than the layer wrote" % rel)
    if bad:
        raise ApplyError("undo refused, nothing changed: " + "; ".join(bad))
    # The plan was built from reads that may be seconds old. Each file is re-hashed just before it is written or deleted;
    # a file that changed since its read stops undo, and the files before it stay restored (a rerun skips them).
    done = 0
    for rel, data, read in plan:
        _require_unchanged(root, rel, read, done)
        _write_atomic(root / rel, data)
        done += 1
    for rel in delete:
        _require_unchanged(root, rel, seen[rel], done)
        (root / rel).unlink()
        done += 1
    rec["state"] = "undone"
    _write_record(record_dir, rec)
    for note in notes:
        print(note)
    return [rel for rel, _, _ in plan], delete


# ------------------------------------------------------------------------------------------------ preview, CLI

def preview(root, out, slots=None, ds=None):
    root, out = Path(root).resolve(), Path(out).resolve()
    if out == root or root in out.parents:
        raise ApplyError("preview folder %s is inside the mod root" % out)
    if slots is None:
        slots, ds = _slots_and_ds(root, ds)
    edited, created = build(root, slots, ds)
    for rel, (_, new, _) in edited.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(new)
    for rel, data in created.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(data)
    return edited, created


def _print_summary(edited, created):
    per = defaultdict(lambda: [0, 0, 0])
    for rel, (_, _, st) in edited.items():
        if "designs" in st:
            top = next(r for r in DESIGN_ROOTS if rel.startswith(r + "/"))
            per[top][0] += 1
            per[top][1] += st["designs"]
            per[top][2] += st["slots"]
    print("design files by scan root (files, designs, empty slots filled)")
    for top in DESIGN_ROOTS:
        print("  %-26s %3d files %4d designs %4d slots" % ((top,) + tuple(per[top])))
    print("  %-26s %3d files %4d designs %4d slots" % (("total",) + tuple(sum(per[t][i] for t in DESIGN_ROOTS) for i in range(3))))
    st = edited[MODULES][2]
    print("%s: %s" % (MODULES, ", ".join("%s %s" % (k, v) for k, v in st["counts"].items())))
    print("%s: %d special slot blocks flipped to required = yes" % (CHASSIS, len(edited[CHASSIS][2]["flipped"])))
    tables = [(rel, v[2]) for rel, v in edited.items() if "templates" in v[2]]
    print("AI templates: %d in %d files; radios moved %d, None lines %d, allowed_modules lines %d, fixes %d" % (
        sum(s["templates"] for _, s in tables), len(tables), sum(s["radios"] for _, s in tables), sum(s["none_lines"] for _, s in tables),
        sum(s["allowed"] for _, s in tables), sum(s["fixes"] for _, s in tables)))
    for rel, s in tables:
        for row in s.get("table", s["edits"]):
            line = "  %-44s radio %-12s none %-34s allowed %d fix %s" % (
                row["template"], (row["radio"] if isinstance(row["radio"], str) else (row["radio"] or {}).get("part")) or "-",
                ",".join(n[-1] for n in row["none"]) or "-", row["allowed"], row["fix"] and "%s -> %s" % (row["fix"]["old"], row["fix"]["new"]) or "-")
            print(line)
            for ill in row.get("illegal", ()):
                print("      illegal %s %s (%s); nearest legal part %s%s" % (
                    ill["slot"], ill["part"], ill["category"], ill["nearest"], "; the fix matches" if ill["fix_matches_nearest"] else "; NOT mended"))
                print("      why: %s" % ill["why"])
    for rel, data in created.items():
        print("%-58s new, %d bytes" % (rel, len(data)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("status", "preview", "apply", "undo"))
    ap.add_argument("out", nargs="?", help="preview folder (preview only)")
    ap.add_argument("--root", default=str(tc_paths.MOD_ROOT), help="mod root (default: the MFU-Updated tree)")
    ap.add_argument("--record", default=str(RECORD_DIR), help="folder of record.json and before/")
    a = ap.parse_args(argv)
    try:
        if a.command == "preview":
            if not a.out:
                ap.error("preview needs a folder")
            _print_summary(*preview(a.root, a.out))
            print("preview written under", a.out)
        elif a.command == "apply":
            rec = apply(a.root, a.record)
            print("apply done: %d files edited, %d created" % (len(rec["edited"]), len(rec["created"])))
        elif a.command == "undo":
            restored, deleted = undo(a.root, a.record)
            print("undo done: %d restored, %d deleted" % (len(restored), len(deleted)))
        else:
            state, rows = status(a.root, a.record)
            if state is None:
                print("no record: never applied")
            else:
                print("record state:", state)
                for s, rel in rows:
                    print("%-30s %s" % (s, rel))
    except (ApplyError, PreconditionError, ValueError) as e:
        print("refused:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
