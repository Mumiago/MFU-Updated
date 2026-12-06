"""Refit setting route, part rules (route design 2026-12-03 chapter 4; build plan 2026-12-04 Task 4).

    python -B route_apply.py status  [--root R] [--record DIR]
    python -B route_apply.py preview OUT [--root R]
    python -B route_apply.py apply   [--root R] [--record DIR]
    python -B route_apply.py undo    [--root R] [--record DIR]

Changes, as text edits that keep every other byte (BOM, CRLF, comments):
- core parts (turret, main gun, suspension, armour sloping, engine): removal fee = own build price, their conversion
  entries removed, one description line. unsloped_armor costs 0, so its removal is already its price; it is left as is.
- armour types: removal fee 100 and two description lines.
- casemate and open-top housings: removal fee = own price, one free entry from every turreted turret category.
- guards: the 9 secondary turrets are barred on the 5 support roles; compact design removal fee 1.5.
- premade M3 Lee: a plain tank (NSB_USA_armor.txt). Bulgarian typo armor_bulping_slot (NSB_BUL_armor.txt).
Radios keep removal 0. Core parts with no description key get one in a new loc file.
Turret lines name turret-to-turret swaps only, because a swap to a casemate or open-top part is free.
apply refuses unless the six edited files hold the clean bytes in CLEAN_SHA (the state after the old package is
reverted). The duplicate-key guard scans the mod's localisation folder only, not vanilla's.

preview OUT writes the new texts under OUT, never inside the mod root. apply backs up each file into the record
folder, then writes the mod and record.json. undo restores each file still at its after hash and deletes the new
loc file; it refuses, changing nothing, when any file holds neither its before nor its after hash."""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import tc_paths  # noqa: E402
import tc_text  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

RECORD_DIR = tc_paths.BACKUP_ROOT / "route_build_2026-12-04"
RECORD = "record.json"
BEFORE = "before"
TMP_SUFFIX = ".route_apply.tmp"

MAIN = "common/units/equipment/modules/00_tank_modules.txt"
VICKERS = "common/units/equipment/modules/zzz_oak_vickers_modules.txt"
ALKETT = "common/units/equipment/modules/zzz_oak_alkett_modules.txt"
MODULE_FILES = (MAIN, VICKERS, ALKETT)
LOC = "localisation/english/tank_modules_l_english.yml"
NEW_LOC = "localisation/english/zz_tank_refit_route_l_english.yml"
USA = "common/technologies/NSB_USA_armor.txt"
BUL = "common/technologies/NSB_BUL_armor.txt"
EDITED = MODULE_FILES + (LOC, USA, BUL)

TURRET_CATS = (
    "oak_vickers_turret_type", "tank_heavy_advanced_turret_type", "tank_heavy_turret_type", "tank_light_turret_type",
    "tank_medium_advanced_turret_type", "tank_medium_improved_three_man_tank_turret_type", "tank_medium_turret_type",
)
GUN_CATS = (
    "oak_alkett_stuh_armament", "oak_vickers_medium_main_armament", "oak_vickers_small_main_armament",
    "tank_artillery_main_armament", "tank_heavy_artillery_main_armament", "tank_heavy_main_armament",
    "tank_medium_main_armament", "tank_medium_main_armament_mid", "tank_small_main_armament",
    "tank_very_heavy_main_armament",
)
CORE_CATS = {
    "engine": ("tank_engine_type", "oak_vickers_engine_type"),
    "suspension": ("tank_suspension_type",),
    "sloping": ("tank_armor_sloping",),
    "turret": TURRET_CATS,
    "main gun": GUN_CATS,
}
HOUSING_CATS = (
    "oak_vickers_opentop_turret_type",
    "tank_heavy_casemate_turret_late_type", "tank_heavy_casemate_turret_type",
    "tank_heavy_opentop_turret_late_type", "tank_heavy_opentop_turret_type",
    "tank_light_casemate_turret_late_type", "tank_light_casemate_turret_type",
    "tank_light_opentop_turret_late_type", "tank_light_opentop_turret_type",
    "tank_medium_casemate_turret_early_type", "tank_medium_casemate_turret_late_type", "tank_medium_casemate_turret_type",
    "tank_medium_opentop_turret_early_type", "tank_medium_opentop_turret_late_type", "tank_medium_opentop_turret_type",
    "tank_medium_special_casemate_turret_type", "tank_medium_special_opentop_turret_type",
)
ARMOUR_CATS = ("tank_armor_type",)
RADIO_CATS = ("tank_radio_module",)
ZERO_PRICE_PARTS = ("unsloped_armor",)

SECONDARY_TURRETS = (
    "secondary_turret_hmg", "secondary_turret_hmg_small", "secondary_turret_hmg_big",
    "secondary_turret_small_cannon_small", "secondary_turret_small_cannon", "secondary_turret_small_cannon_big",
    "secondary_cannon_support_cannon_small", "secondary_cannon_support_cannon", "secondary_cannon_support_cannon_big",
)
BAN = "forbid_equipment_type = { anti_tank artillery rocket anti_air flame }"
COMPACT = "compact_design"
COMPACT_FEE = "1.5"
ARMOUR_FEE = "100"

CORE_TEXT = "In a refit, replacing this part costs its full price as a removal fee."
TURRET_TEXT = "In a refit, replacing this turret with another turret costs its full price as a removal fee."

CLEAN_SHA = {
    MAIN: "0c9fd340d552cc13ebef107d85bc1742f41274268e8432a2b8493df5e75e11f0",
    VICKERS: "ba2d8ac5cc8a2db7296d6f20aa259b36b5dda17967171e1b675314dd3de2b929",
    ALKETT: "6c3a55ee43062009af138d000d9585431ebdd784767bc70709c908baeb39d898",
    LOC: "bbeecf618ee5d67e1bcda2b4e4f4346cc49e2bec4c7261eac446bb5a5a770aad",
    USA: "30f951bd2813de3dca8a334924235c621883197e70e7578ee4d81a7bf903946e",
    BUL: "361dcffe87896e3bcea4c54574a272b4d058fa67be632b22373567107bafe553",
}
ARMOUR_TEXT = ("\u00a7RDo not refit this part.\u00a7!", "In a refit, changing the armour type costs 100 IC.")

EXPECTED = {
    MAIN: {"core fees": 57, "entries removed": 29, "armour fees": 3, "housing fees": 16, "free entries": 16 * 7,
           "secondary bans": 9, "compact fee": 1, "zero-price parts left": 1},
    VICKERS: {"core fees": 4, "entries removed": 2, "armour fees": 0, "housing fees": 1, "free entries": 7,
              "secondary bans": 0, "compact fee": 0, "zero-price parts left": 0},
    ALKETT: {"core fees": 1, "entries removed": 1, "armour fees": 0, "housing fees": 0, "free entries": 0,
             "secondary bans": 0, "compact fee": 0, "zero-price parts left": 0},
}

M3_NAME = 'name = "M3 Lee"'
M3_SWAPS = (
    ("type = medium_tank_destroyer_chassis_1940", "type = medium_tank_chassis_1940"),
    ("main_armament_slot = tank_medium_cannon_2", "main_armament_slot = tank_small_cannon"),
    ("turret_type_slot = tank_medium_casemate_turret_early", "turret_type_slot = tank_medium_three_man_tank_turret"),
    ("special_type_slot_1 = secondary_turret_small_cannon", "special_type_slot_1 = secondary_cannon_support_cannon"),
    ("special_type_slot_2 = secondary_turret_hmg", "special_type_slot_2 = additional_machine_guns"),
)
BUL_OLD, BUL_NEW, BUL_COUNT = "armor_bulping_slot", "armor_sloping_slot", 3

_NUM = re.compile(r"-?\d+(?:\.\d+)?")
_LOC_KEY = re.compile(r'(?m)^[ \t]*([^\s:#"]+):\d*[ \t]*"')


class RouteError(Exception):
    """A refusal: nothing was written."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def kind_of(category):
    for cats in CORE_CATS.values():
        if category in cats:
            return "core"
    if category in ARMOUR_CATS:
        return "armour"
    if category in HOUSING_CATS:
        return "housing"
    if category in RADIO_CATS:
        return "radio"
    return None


def module_blocks(text):
    """Each module block (child of a top-level block), in file order."""
    out = []
    for top in tc_text.all_blocks(text):
        out += tc_text.all_blocks(text, top.open + 1, top.end - 1)
    return out


def children(text, blk):
    return tc_text.all_blocks(text, blk.open + 1, blk.end - 1)


def direct_body(text, blk):
    """The block's body with every child block blanked (same length, line ends kept)."""
    body = list(text[blk.open + 1:blk.end - 1])
    for c in children(text, blk):
        for i in range(c.start - blk.open - 1, c.end - blk.open - 1):
            if body[i] not in "\r\n":
                body[i] = " "
    return "".join(body)


def direct_values(text, blk, key):
    pattern = r"(?m)^[ \t]*%s[ \t]*=[ \t]*([^\s#{}]+)" % re.escape(key)
    return re.findall(pattern, direct_body(text, blk))


def category_of(text, blk):
    cats = direct_values(text, blk, "category")
    if len(cats) > 1:
        raise PreconditionError("%s: %d category lines" % (blk.name, len(cats)))
    return cats[0] if cats else None


def price_of(text, blk):
    """The build_cost_ic token of the module's add_stats block, or None."""
    stats = [c for c in children(text, blk) if c.name == "add_stats"]
    if len(stats) > 1:
        raise PreconditionError("%s: %d add_stats blocks" % (blk.name, len(stats)))
    if not stats:
        return None
    hits = direct_values(text, stats[0], "build_cost_ic")
    if len(hits) > 1:
        raise PreconditionError("%s: %d build_cost_ic lines in add_stats" % (blk.name, len(hits)))
    if hits and not _NUM.fullmatch(hits[0]):
        raise PreconditionError("%s: build_cost_ic %r is not a number" % (blk.name, hits[0]))
    return hits[0] if hits else None


def body_indent(text, blk):
    m = re.search(r"(?m)^([ \t]*)category[ \t]*=", direct_body(text, blk))
    if not m:
        raise PreconditionError("%s: no category line" % blk.name)
    return m.group(1)


def has_key(text, blk, key):
    """True when key = stands anywhere in the block outside a comment."""
    return re.search(r"(?m)^[^#\n]*(?<![\w])%s[ \t]*=" % re.escape(key), text[blk.open + 1:blk.end - 1]) is not None


def entry_lines(indent, category):
    return [indent + "can_convert_from = {", indent + "\tmodule_category = %s" % category,
            indent + "\tconvert_cost_ic = 0", indent + "}"]


def _delete_lines(text, blk):
    first = tc_text.line_start(text, blk.start)
    last = tc_text.line_end(text, blk.end - 1)
    if text[first:blk.start].strip(" \t") or text[blk.end:last].strip(" \t\r\n"):
        raise PreconditionError("%s block shares a line with other text at line %d"
                                % (blk.name, tc_text.line_no(text, blk.start)))
    return text[:first] + text[last:]


def _plan_module(text, blk, stats, core, armour):
    """(lines to add before the closing brace, child blocks to delete) for one module."""
    name = blk.name
    cat = category_of(text, blk)
    kind = kind_of(cat) if cat else None
    entries = [c for c in children(text, blk) if c.name == "can_convert_from"]
    add, delete = [], []
    if kind in ("core", "armour", "housing") or name == COMPACT:
        if has_key(text, blk, "dismantle_cost_ic"):
            raise PreconditionError("%s already has a dismantle_cost_ic line" % name)
    if kind == "core":
        price = price_of(text, blk)
        if name in ZERO_PRICE_PARTS:
            if (price is not None and float(price) != 0) or entries:
                raise PreconditionError("%s: expected price 0 and no entries" % name)
            stats["zero-price parts left"] += 1
            return add, delete
        if price is None or float(price) <= 0:
            raise PreconditionError("core part %s has no build price" % name)
        add.append(body_indent(text, blk) + "dismantle_cost_ic = %s" % price)
        delete = entries
        stats["core fees"] += 1
        stats["entries removed"] += len(entries)
        core.append(name)
    elif kind == "armour":
        if entries:
            raise PreconditionError("armour type %s has a can_convert_from entry" % name)
        add.append(body_indent(text, blk) + "dismantle_cost_ic = %s" % ARMOUR_FEE)
        stats["armour fees"] += 1
        armour.append(name)
    elif kind == "housing":
        if entries:
            raise PreconditionError("housing %s already has a can_convert_from entry" % name)
        price = price_of(text, blk)
        if price is None or float(price) <= 0:
            raise PreconditionError("housing %s has no build price" % name)
        ind = body_indent(text, blk)
        add.append(ind + "dismantle_cost_ic = %s" % price)
        for c in sorted(TURRET_CATS):
            add += entry_lines(ind, c)
        stats["housing fees"] += 1
        stats["free entries"] += len(TURRET_CATS)
    elif name in SECONDARY_TURRETS:
        if has_key(text, blk, "forbid_equipment_type"):
            raise PreconditionError("secondary turret %s already has a forbid_equipment_type" % name)
        add.append(body_indent(text, blk) + BAN)
        stats["secondary bans"] += 1
    elif name == COMPACT:
        add.append(body_indent(text, blk) + "dismantle_cost_ic = %s" % COMPACT_FEE)
        stats["compact fee"] += 1
    return add, delete


def transform_modules(rel, text):
    """(new text, stats, core part names, armour type names) for one module file."""
    stats = {k: 0 for k in EXPECTED[rel]}
    core, armour, plans = [], [], []
    blocks = module_blocks(text)
    seen = set()
    for blk in blocks:
        if blk.name in seen:
            raise PreconditionError("%s: module %s defined twice" % (rel, blk.name))
        seen.add(blk.name)
        add, delete = _plan_module(text, blk, stats, core, armour)
        if add or delete:
            plans.append((blk, add, delete))
    for name in (SECONDARY_TURRETS + (COMPACT,)) if rel == MAIN else ():
        if name not in seen:
            raise PreconditionError("%s: module %s not found" % (rel, name))
    if stats != EXPECTED[rel]:
        raise PreconditionError("%s: found %s, expected %s" % (rel, stats, EXPECTED[rel]))
    for blk, add, delete in sorted(plans, key=lambda p: p[0].start, reverse=True):
        if add:
            text = tc_text.insert_lines_before_close(text, blk, add, "")
        for e in sorted(delete, key=lambda b: b.start, reverse=True):
            text = _delete_lines(text, e)
    return text, stats, core, armour


def _loc_line(text, key):
    """(start, end of content, end of line) of the one line defining key, or None."""
    hits = [m for m in re.finditer(r'(?m)^[ \t]*%s:\d*[ \t]*"' % re.escape(key), text)]
    if len(hits) > 1:
        raise PreconditionError("%s: defined %d times" % (key, len(hits)))
    if not hits:
        return None
    start = tc_text.line_start(text, hits[0].start())
    end = tc_text.line_end(text, hits[0].start())
    content_end = end - (2 if text[start:end].endswith("\r\n") else 1 if text[start:end].endswith("\n") else 0)
    return start, content_end, end


def _append(text, key, lines, span):
    start, content_end, _ = span
    content = text[start:content_end]
    q = content.rfind('"')
    if q <= content.find('"') or content[q + 1:].strip(" \t"):
        raise PreconditionError("%s: the line does not end with its closing quote" % key)
    if any(line in content for line in lines):
        raise PreconditionError("%s already holds the refit line" % key)
    added = "\\n\\n" + "\\n".join(lines)
    return start + q, added


def core_line(name, turrets):
    """A turret swaps for a casemate or open-top part for free (Adam 8.1.0), so its line names turret swaps only."""
    return TURRET_TEXT if name in turrets else CORE_TEXT


def turret_names(texts):
    """Names of the modules in a turret category, from the module file texts {rel: text}."""
    out = set()
    for rel in MODULE_FILES:
        for blk in module_blocks(texts[rel]):
            if category_of(texts[rel], blk) in TURRET_CATS:
                out.add(blk.name)
    return out


def transform_loc(text, core, armour, turrets=frozenset()):
    """(new text, stats, core parts that have no _desc line)."""
    edits, missing = [], []
    for name in core:
        span = _loc_line(text, name + "_desc")
        if span is None:
            missing.append(name)
            continue
        edits.append(_append(text, name + "_desc", [core_line(name, turrets)], span))
    for name in armour:
        span = _loc_line(text, name + "_desc")
        if span is None:
            raise PreconditionError("armour type %s has no _desc line" % name)
        edits.append(_append(text, name + "_desc", list(ARMOUR_TEXT), span))
    for pos, added in sorted(edits, reverse=True):
        text = text[:pos] + added + text[pos:]
    return text, {"core lines": len(edits) - len(armour), "armour lines": len(armour), "new keys": len(missing)}, missing


def new_loc(missing, turrets=frozenset()):
    rows = ["l_english:"] + [' %s_desc:0 "%s"' % (name, core_line(name, turrets)) for name in missing]
    return b"\xef\xbb\xbf" + ("\r\n".join(rows) + "\r\n").encode("utf-8")


def defined_elsewhere(root, keys):
    """'file: key' for each key defined in a loc file under root other than LOC."""
    hits = []
    folder = Path(root) / "localisation"
    if not folder.is_dir():
        return hits
    for path in sorted(folder.rglob("*.yml")):
        rel = path.relative_to(root).as_posix()
        if rel == LOC:
            continue
        text = path.read_bytes().decode("utf-8", "replace")
        for m in _LOC_KEY.finditer(text):
            if m.group(1) in keys:
                hits.append("%s: %s" % (rel, m.group(1)))
    return hits


def _swap_line(text, start, end, old, new):
    pattern = re.compile(r"(?m)^([ \t]*)%s([ \t]*)(?=\r?$)" % re.escape(old))
    hits = list(pattern.finditer(text, start, end))
    if len(hits) != 1:
        raise PreconditionError("%r found %d times in the M3 Lee design" % (old, len(hits)))
    m = hits[0]
    return text[:m.start()] + m.group(1) + new + m.group(2) + text[m.end():]


def transform_m3lee(text):
    blocks, pos = [], 0
    while True:
        blk = tc_text.find_block(text, "create_equipment_variant", pos)
        if blk is None:
            break
        blocks.append(blk)
        pos = blk.end
    named = [b for b in blocks if re.search(r"(?m)^[ \t]*%s[ \t]*\r?$" % re.escape(M3_NAME), text[b.open:b.end])]
    if len(named) != 1:
        raise PreconditionError("%s: M3 Lee design found %d times" % (USA, len(named)))
    blk = named[0]
    for old, new in M3_SWAPS:
        before = len(text)
        text = _swap_line(text, blk.open, blk.end, old, new)
        blk = tc_text.Block(blk.name, blk.start, blk.open, blk.end + len(text) - before)
    return text, {"M3 Lee lines": len(M3_SWAPS)}


def transform_bul(text):
    word = re.compile(r"(?<![\w])%s(?![\w])" % BUL_OLD)
    hits = list(word.finditer(text))
    if len(hits) != BUL_COUNT:
        raise PreconditionError("%s: %s found %d times, expected %d" % (BUL, BUL_OLD, len(hits), BUL_COUNT))
    blocks, pos = [], 0
    while True:
        blk = tc_text.find_block(text, "modules", pos)
        if blk is None:
            break
        blocks.append(blk)
        pos = blk.end
    for m in hits:
        if not re.match(r"[ \t]*=", text[m.end():]) or text[tc_text.line_start(text, m.start()):m.start()].strip(" \t"):
            raise PreconditionError("%s: %s at line %d is not a slot line" % (BUL, BUL_OLD, tc_text.line_no(text, m.start())))
        owner = [b for b in blocks if b.open < m.start() < b.end]
        if len(owner) != 1 or re.search(r"(?<![\w])%s(?![\w])" % BUL_NEW, text[owner[0].open:owner[0].end]):
            raise PreconditionError("%s: the design at line %d already has %s or no modules block"
                                    % (BUL, tc_text.line_no(text, m.start()), BUL_NEW))
    for m in reversed(hits):
        text = text[:m.start()] + BUL_NEW + text[m.end():]
    return text, {"slot lines fixed": len(hits)}


def build(root):
    """({rel: (old bytes, new bytes, stats)}, {rel: new file bytes}) read from root. Writes nothing."""
    root = Path(root)
    if (root / NEW_LOC).exists():
        raise PreconditionError("%s already exists" % NEW_LOC)
    olds = {rel: (root / rel).read_bytes() for rel in EDITED}
    texts = {rel: data.decode("utf-8", "surrogateescape") for rel, data in olds.items()}
    news, stats, core, armour = {}, {}, [], []
    for rel in MODULE_FILES:
        news[rel], stats[rel], c, a = transform_modules(rel, texts[rel])
        core += c
        armour += a
    if len(set(core)) != len(core):
        raise PreconditionError("a core part is defined in two module files")
    clash = defined_elsewhere(root, {n + "_desc" for n in core + armour})
    if clash:
        raise PreconditionError("description keys defined outside %s: %s" % (LOC, "; ".join(clash)))
    turrets = turret_names(texts)
    news[LOC], stats[LOC], missing = transform_loc(texts[LOC], core, armour, turrets)
    news[USA], stats[USA] = transform_m3lee(texts[USA])
    news[BUL], stats[BUL] = transform_bul(texts[BUL])
    edited = {rel: (olds[rel], news[rel].encode("utf-8", "surrogateescape"), stats[rel]) for rel in EDITED}
    created = {NEW_LOC: new_loc(missing, turrets)} if missing else {}
    return edited, created


def load_record(record_dir):
    path = Path(record_dir) / RECORD
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def _write_record(record_dir, rec):
    path = Path(record_dir) / RECORD
    tmp = path.with_name(path.name + TMP_SUFFIX)
    tmp.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def _put(path, data):
    tmp = path.with_name(path.name + TMP_SUFFIX)
    tmp.write_bytes(data)
    os.replace(tmp, path)
    if path.read_bytes() != data:
        raise RouteError("read-back of %s differs from what was written" % path)


def preview(root, out):
    root, out = Path(root).resolve(), Path(out).resolve()
    if out == root or root in out.parents:
        raise RouteError("preview folder %s is inside the mod root" % out)
    edited, created = build(root)
    for rel, (_, new, _) in edited.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(new)
    for rel, data in created.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(data)
    return edited, created


def not_clean(root, pinned=CLEAN_SHA):
    """Files under root whose bytes differ from the clean state this tool was written for."""
    return [rel for rel, h in pinned.items() if sha((Path(root) / rel).read_bytes()) != h]


def apply(root, record_dir=RECORD_DIR, pinned=CLEAN_SHA):
    root, record_dir = Path(root), Path(record_dir)
    tc_paths.assert_mfu_root(root)
    rec = load_record(record_dir)
    if rec and rec.get("state") != "undone":
        raise RouteError("apply refused: %s says %s; run undo first" % (RECORD, rec.get("state")))
    if pinned:
        dirty = not_clean(root, pinned)
        if dirty:
            raise RouteError("apply refused: not the clean files this tool expects (an older layer still on, or an "
                             "edit by someone else): " + ", ".join(dirty))
    edited, created = build(root)
    for rel in created:
        if (root / rel).exists():
            raise RouteError("apply refused: %s already exists" % rel)
    record = {"state": "writing", "root": str(root.resolve()), "tool": "route_apply.py",
              "time": datetime.datetime.now().isoformat(timespec="seconds"), "edited": {}, "created": {}}
    for rel, (old, new, st) in edited.items():
        backup = record_dir / BEFORE / rel
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.write_bytes(old)
        if sha(backup.read_bytes()) != sha(old):
            raise RouteError("apply refused: backup of %s did not verify" % rel)
        record["edited"][rel] = {"before": sha(old), "after": sha(new), "stats": st}
    for rel, data in created.items():
        record["created"][rel] = {"after": sha(data)}
    for rel, (old, _, _) in edited.items():
        if sha((root / rel).read_bytes()) != sha(old):
            raise RouteError("apply refused, nothing written: %s changed during the run" % rel)
    _write_record(record_dir, record)
    done = []
    for rel, (old, new, _) in edited.items():
        if sha((root / rel).read_bytes()) != sha(old):
            raise RouteError("STOPPED: %s changed just before its write. Written so far: %s. Run undo."
                             % (rel, ", ".join(done) or "none"))
        _put(root / rel, new)
        done.append(rel)
    for rel, data in created.items():
        _put(root / rel, data)
    record["state"] = "applied"
    _write_record(record_dir, record)
    return record


def state_of(root, rel, info):
    path = Path(root) / rel
    if not path.exists():
        return "missing"
    h = sha(path.read_bytes())
    if h == info["after"]:
        return "applied"
    if h == info.get("before"):
        return "not applied"
    return "CHANGED BY SOMEONE ELSE"


def _check_root(root, rec):
    if Path(rec["root"]).resolve() != Path(root).resolve():
        raise RouteError("record root %s is not %s" % (rec["root"], root))


def undo(root, record_dir=RECORD_DIR):
    root, record_dir = Path(root), Path(record_dir)
    tc_paths.assert_mfu_root(root)
    rec = load_record(record_dir)
    if not rec:
        raise RouteError("undo refused: no %s in %s" % (RECORD, record_dir))
    _check_root(root, rec)
    restore, delete, bad = [], [], []
    for rel, info in rec["edited"].items():
        s = state_of(root, rel, info)
        if s == "applied":
            data = (record_dir / BEFORE / rel).read_bytes()
            if sha(data) != info["before"]:
                bad.append(rel + " (backup does not verify)")
            else:
                restore.append((rel, data))
        elif s != "not applied":
            bad.append("%s (%s)" % (rel, s))
    for rel, info in rec["created"].items():
        s = state_of(root, rel, info)
        if s == "applied":
            delete.append(rel)
        elif s != "missing":
            bad.append("%s (%s)" % (rel, s))
    if bad:
        raise RouteError("undo refused, nothing changed: " + "; ".join(bad))
    for rel, data in restore:
        _put(root / rel, data)
    for rel in delete:
        (root / rel).unlink()
    rec["state"] = "undone"
    _write_record(record_dir, rec)
    return [r for r, _ in restore], delete


def status(root, record_dir=RECORD_DIR):
    """(record state or None, [(state, rel)])."""
    rec = load_record(record_dir)
    if not rec:
        return None, []
    _check_root(root, rec)
    rows = [(state_of(root, rel, info), rel) for rel, info in list(rec["edited"].items()) + list(rec["created"].items())]
    return rec["state"], rows


def _print_summary(edited, created):
    for rel, (old, new, st) in edited.items():
        print("%-58s %s" % (rel, ", ".join("%s %s" % (k, v) for k, v in st.items())))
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
                    print("%-24s %s" % (s, rel))
    except (RouteError, PreconditionError, ValueError) as e:
        print("refused:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
