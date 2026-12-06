"""Module files transform: housing clones and discount lines (spec 6.1, 6.2, 12.7, 13.8), the secondary-turret
ban (6.3) and the removal fee (6.4), as text edits of 00_tank_modules.txt and zzz_oak_vickers_modules.txt.

A clone is a copy of the untouched original module, inserted after it; the copy changes its key, its category
value and, for an override variant, its named resource values. Every other edit inserts whole lines.
Edits run from the end of each file to the start, so the blocks found before any edit stay valid."""
import re

import tc_model
import tc_text
from tc_text import PreconditionError

SECONDARY_TURRETS = (
    "secondary_turret_hmg", "secondary_turret_hmg_small", "secondary_turret_hmg_big",
    "secondary_turret_small_cannon_small", "secondary_turret_small_cannon", "secondary_turret_small_cannon_big",
    "secondary_cannon_support_cannon_small", "secondary_cannon_support_cannon", "secondary_cannon_support_cannon_big",
)
BAN_LINE = "\t\tforbid_equipment_type = { anti_tank artillery rocket anti_air flame }"
FEE_PARTS = ("tank_riveted_armor", "compact_design")
FEE_LINE = "\t\tdismantle_cost_ic = 1.5"

_SFX_RE = re.compile(r"^[ \t]*sfx[ \t]*=", re.M)
_XP_ZERO_RE = re.compile(r"^[ \t]*xp_cost[ \t]*=[ \t]*0[ \t]*\r?$", re.M)
_CATEGORY_RE = re.compile(r"^[ \t]*category[ \t]*=[ \t]*([^\s#{}]+)", re.M)


def discount_lines(variant):
    """Four lines per source category, sources sorted: one can_convert_from block each."""
    lines = []
    for source in sorted(variant.sources):
        lines += [
            "\t\tcan_convert_from = {",
            "\t\t\tmodule_category = %s" % source,
            "\t\t\tconvert_cost_ic = -%s" % tc_model.fmt10(variant.d10),
            "\t\t}",
        ]
    return lines


def _modules(text):
    """Module name -> blocks, for the children of every top-level block."""
    out = {}
    for root in tc_text.all_blocks(text):
        for blk in tc_text.all_blocks(text, root.open + 1, root.end - 1):
            out.setdefault(blk.name, []).append(blk)
    return out


def _find_module(modules, name, files):
    found = [(f, blk) for f in files for blk in modules[f].get(name, ())]
    if len(found) != 1:
        raise PreconditionError("module %s: expected one block, found %d" % (name, len(found)))
    return found[0]


def _has_key(text, blk, key):
    """True when a line of the block's body sets key outside a comment."""
    pattern = r"^[^#\n]*(?<!\w)%s[ \t]*=" % re.escape(key)
    return re.search(pattern, text[blk.open + 1:blk.end - 1], re.M) is not None


def _one_line(text, blk, pattern, what):
    """Offset of the one line in the block's body that matches pattern."""
    body = blk.open + 1
    hits = list(pattern.finditer(text[body:blk.end - 1]))
    if len(hits) != 1:
        raise PreconditionError("%s: expected one %s line, found %d" % (blk.name, what, len(hits)))
    return body + hits[0].start()


def _set_resource(text, part, key, value):
    """text (one module's lines) with the value of key in its build_cost_resources block set to value."""
    res = tc_text.find_block(text, "build_cost_resources")
    if res is None or tc_text.find_block(text, "build_cost_resources", res.end) is not None:
        raise PreconditionError("%s: expected one build_cost_resources block" % part)
    body = res.open + 1
    pattern = r"^[ \t]*%s[ \t]*=[ \t]*(-?\d+(?:\.\d+)?)(?=[ \t]*(?:#|\r?$))" % re.escape(key)
    hits = list(re.finditer(pattern, text[body:res.end - 1], re.M))
    if len(hits) != 1:
        raise PreconditionError("%s: expected one %s line in build_cost_resources, found %d" % (part, key, len(hits)))
    return text[:body + hits[0].start(1)] + str(value) + text[body + hits[0].end(1):]


def _clone_text(original, key_at, part, category, variant):
    """The original module's lines with the key, the category value and the override resources of variant."""
    if variant.category != tc_model.clone_category(category.group(1), variant.price10):
        raise PreconditionError("%s: plan category %s does not match the file's %s"
                                % (variant.name, variant.category, category.group(1)))
    text = original[:category.start(1)] + variant.category + original[category.end(1):]
    text = text[:key_at] + variant.name + text[key_at + len(part):]
    for key, value in variant.resources:
        text = _set_resource(text, part, key, value)
    return text


def _housing_edit(text, blk, plan):
    """Insert the part's clones after it, then the discount lines into each clone and into the original."""
    part = blk.name
    first = tc_text.line_start(text, blk.start)
    after = tc_text.line_end(text, blk.end - 1)
    original = text[first:after]
    if text[first:blk.start].strip(" \t") or text[blk.end:after].strip(" \t\r\n") or not original.endswith("\n"):
        raise PreconditionError("%s: the key line and the closing brace line must hold nothing else" % part)
    hits = list(_CATEGORY_RE.finditer(original))
    if len(hits) != 1:
        raise PreconditionError("%s: expected one category line, found %d" % (part, len(hits)))
    clones = plan.clones_of(part)
    copies = "".join(_clone_text(original, blk.start - first, part, hits[0], v) for v in clones)
    text = text[:after] + copies + text[after:]
    for v in reversed(clones):
        text = tc_text.insert_lines_before_close(text, tc_text.find_block(text, v.name, after), discount_lines(v), "")
    for v in plan.variants:
        if v.name == part:
            if v.category != hits[0].group(1):
                raise PreconditionError("%s: plan category %s does not match the file's %s"
                                        % (part, v.category, hits[0].group(1)))
            text = tc_text.insert_lines_before_close(text, blk, discount_lines(v), "")
    return text


def _ban_edit(text, blk, plan):
    return tc_text.insert_lines_after(text, _one_line(text, blk, _SFX_RE, "sfx"), [BAN_LINE], "")


def _fee_edit(text, blk, plan):
    return tc_text.insert_lines_after(text, _one_line(text, blk, _XP_ZERO_RE, "xp_cost = 0"), [FEE_LINE], "")


def transform_modules(main, vickers, plan):
    """The new text of 00_tank_modules.txt (main) and zzz_oak_vickers_modules.txt (vickers) for a ClonePlan.
    Raises PreconditionError on input that already holds the change or does not have the expected shape."""
    texts = {"main": main, "vickers": vickers}
    modules = {f: _modules(t) for f, t in texts.items()}
    for v in plan.variants:
        if v.is_clone and any(v.name in modules[f] for f in texts):
            raise PreconditionError("clone %s already exists" % v.name)
    sites = {f: [] for f in texts}
    for part in sorted({v.part for v in plan.variants}):
        f, blk = _find_module(modules, part, ("main", "vickers"))
        if _has_key(texts[f], blk, "can_convert_from"):
            raise PreconditionError("housing part %s already has a can_convert_from line" % part)
        sites[f].append((blk, _housing_edit))
    for name in SECONDARY_TURRETS:
        f, blk = _find_module(modules, name, ("main",))
        if _has_key(main, blk, "forbid_equipment_type"):
            raise PreconditionError("secondary turret %s already has a forbid_equipment_type" % name)
        sites[f].append((blk, _ban_edit))
    for name in FEE_PARTS:
        f, blk = _find_module(modules, name, ("main",))
        if _has_key(main, blk, "dismantle_cost_ic"):
            raise PreconditionError("%s already has a dismantle_cost_ic" % name)
        sites[f].append((blk, _fee_edit))
    out = {}
    for f, text in texts.items():
        for blk, edit in sorted(sites[f], key=lambda site: site[0].start, reverse=True):
            text = edit(text, blk, plan)
        out[f] = text
    return out["main"], out["vickers"]
