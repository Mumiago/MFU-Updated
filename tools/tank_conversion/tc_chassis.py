"""Chassis file transform (spec 6.1.3, 6.1.8, 10.2.4, 13.8.6), as text edits of tank_chassis.txt: each chassis in the
plan's chassis_swaps lists its housing clone categories in its turret slot instead of the originals.

A chassis with its own module_slots block gets each original category word replaced in place, so its line keeps the
indent and any trailing comment. A chassis that says `module_slots = inherit` gets that text replaced by a verbatim
copy of its archetype's module_slots block (explicit_slots, shared with the gun layer), with the same swaps.
Archetypes, the unreachable legacy chassis, land cruisers and amphibious_tank_chassis_1 are refused. Every edit is a
span of the input; the spans are replaced from the end of the file to the start."""
import re

import tc_model
import tc_text
from tc_text import PreconditionError

MODULE_SLOTS = "module_slots"
ALLOWED = "allowed_module_categories"
AMPHIBIOUS_KEEP = "amphibious_tank_chassis_1"

_WORD_RE = re.compile(r"#[^\n]*|([^\s#{}]+)")
_INHERIT_RE = re.compile(r"(?m)^([ \t]*)(module_slots[ \t]*=[ \t]*inherit)(?=[ \t]*(?:#[^\n]*)?\r?$)")
_ARCHETYPE_RE = re.compile(r"(?m)^[ \t]*archetype[ \t]*=[ \t]*([^\s#{}=]+)")
_PARENT_RE = re.compile(r"(?m)^[ \t]*parent[ \t]*=[ \t]*([^\s#{}=]+)")
_IS_ARCHETYPE_RE = re.compile(r"(?m)^[ \t]*is_archetype[ \t]*=[ \t]*yes(?![^\s#])")


def _children(text, blk):
    return tc_text.all_blocks(text, blk.open + 1, blk.end - 1)


def _chassis_index(text):
    """Chassis name -> Block, for the children of every top-level block."""
    out = {}
    for root in tc_text.all_blocks(text):
        for blk in _children(text, root):
            if blk.name in out:
                raise PreconditionError("chassis %s: more than one block" % blk.name)
            out[blk.name] = blk
    return out


def _chassis(index, name):
    if name not in index:
        raise PreconditionError("chassis %s: no block in the file" % name)
    return index[name]


def _slots(text, blk):
    """(own module_slots Block, None) or (None, inherit match) for the chassis block."""
    own = [b for b in _children(text, blk) if b.name == MODULE_SLOTS]
    inherit = list(_INHERIT_RE.finditer(text, blk.open + 1, blk.end - 1))
    if len(own) == 1 and not inherit:
        return own[0], None
    if not own and len(inherit) == 1:
        return None, inherit[0]
    raise PreconditionError("chassis %s: expected one module_slots block or one `module_slots = inherit` line, "
                            "found %d and %d" % (blk.name, len(own), len(inherit)))


def _archetype_name(text, blk):
    hits = list(_ARCHETYPE_RE.finditer(text, blk.open + 1, blk.end - 1))
    if len(hits) != 1:
        raise PreconditionError("chassis %s: expected one archetype line, found %d" % (blk.name, len(hits)))
    return hits[0].group(1)


def _archetype_slots(text, index, blk):
    """The module_slots Block of the archetype named in the chassis's `archetype =` line."""
    arch = _chassis(index, _archetype_name(text, blk))
    ms, _ = _slots(text, arch)
    if ms is None:
        raise PreconditionError("chassis %s: its archetype %s has no module_slots block" % (blk.name, arch.name))
    return ms


def _turret_words(text, ms, owner):
    """(category, start, end) for each word in the turret slot's allowed_module_categories, in file order.
    Empty when the module_slots block has no turret slot."""
    turret = [b for b in _children(text, ms) if b.name == tc_model.TURRET_SLOT]
    if not turret:
        return []
    if len(turret) > 1:
        raise PreconditionError("chassis %s: more than one %s block" % (owner, tc_model.TURRET_SLOT))
    allowed = [b for b in _children(text, turret[0]) if b.name == ALLOWED]
    if len(allowed) != 1:
        raise PreconditionError("chassis %s: expected one %s block in its turret slot, found %d"
                                % (owner, ALLOWED, len(allowed)))
    return [(m.group(1), m.start(1), m.end(1))
            for m in _WORD_RE.finditer(text, allowed[0].open + 1, allowed[0].end - 1) if m.group(1)]


def turret_allowed(text, chassis):
    """The categories of the chassis's turret slot, through its archetype when it says `module_slots = inherit`."""
    index = _chassis_index(text)
    blk = _chassis(index, chassis)
    ms, inherit = _slots(text, blk)
    if inherit is not None:
        ms = _archetype_slots(text, index, blk)
    return [word for word, _, _ in _turret_words(text, ms, chassis)]


def _swap_edits(text, ms, swaps, owner):
    """(start, end, clone) for each original category of swaps in the turret slot of module_slots block ms."""
    words = _turret_words(text, ms, owner)
    listed = [word for word, _, _ in words]
    edits = []
    for original, clone in sorted(swaps.items()):
        if clone in listed:
            raise PreconditionError("chassis %s: turret slot already lists %s" % (owner, clone))
        hits = [(start, end) for word, start, end in words if word == original]
        if len(hits) != 1:
            raise PreconditionError("chassis %s: turret slot lists %s %d times, expected once"
                                    % (owner, original, len(hits)))
        edits.append(hits[0] + (clone,))
    return edits


def _replace_spans(text, edits):
    """text with each (start, end, new) span replaced, from the end of the text to the start."""
    for start, end, new in sorted(edits, reverse=True):
        text = text[:start] + new + text[end:]
    return text


def _refuse_kept(text, blk, kept):
    """Raise when the chassis must keep its text (D13): it is named in kept, a land cruiser or an archetype."""
    if (blk.name in kept or blk.name.startswith(tc_model.LAND_CRUISER_PREFIX)
            or _IS_ARCHETYPE_RE.search(text, blk.open + 1, blk.end - 1)):
        raise PreconditionError("chassis %s must keep its text (D13), but the plan edits it" % blk.name)


def _check_inherit_chain(text, index, blk):
    """Raise unless every chassis on blk's `parent =` chain says `module_slots = inherit` and names blk's archetype.
    The game resolves inherit through the parent first, so only then is the archetype's block the inherited one."""
    archetype = _archetype_name(text, blk)
    seen = {blk.name}
    current = blk
    while True:
        hits = list(_PARENT_RE.finditer(text, current.open + 1, current.end - 1))
        if not hits:
            return
        if len(hits) > 1:
            raise PreconditionError("chassis %s: expected at most one parent line in %s, found %d"
                                    % (blk.name, current.name, len(hits)))
        name = hits[0].group(1)
        if name in seen:
            raise PreconditionError("chassis %s: its parent chain loops at %s" % (blk.name, name))
        seen.add(name)
        current = _chassis(index, name)
        if _slots(text, current)[1] is None:
            raise PreconditionError("chassis %s: its parent %s has its own module_slots block, and inherit resolves "
                                    "through the parent first" % (blk.name, name))
        if _archetype_name(text, current) != archetype:
            raise PreconditionError("chassis %s: its parent %s names another archetype" % (blk.name, name))


def explicit_slots(text, index, blk, kept):
    """(start, end, block text) that turns the chassis's `module_slots = inherit` into a verbatim copy of its
    archetype's module_slots block, for the chassis Block blk of index (a chassis name -> Block map of text).
    Raises PreconditionError when the chassis must keep its text (named in kept, a land cruiser or an archetype),
    has its own module_slots block, has a parent chain on which a chassis does not say inherit, or when its inherit
    line and the archetype's module_slots line differ in indent."""
    _refuse_kept(text, blk, kept)
    _, inherit = _slots(text, blk)
    if inherit is None:
        raise PreconditionError("chassis %s: has its own module_slots block, not `module_slots = inherit`" % blk.name)
    _check_inherit_chain(text, index, blk)
    ms = _archetype_slots(text, index, blk)
    if text[tc_text.line_start(text, ms.start):ms.start] != inherit.group(1):
        raise PreconditionError("chassis %s: its inherit line and its archetype's module_slots line differ in indent"
                                % blk.name)
    return inherit.start(2), inherit.end(2), text[ms.start:ms.end]


def _inherit_edit(text, index, blk, swaps, kept):
    """(start, end, block text) that turns `module_slots = inherit` into the archetype's block with the swaps."""
    start, end, copy = explicit_slots(text, index, blk, kept)
    [local] = tc_text.all_blocks(copy)
    return start, end, _replace_spans(copy, _swap_edits(copy, local, swaps, blk.name))


def transform_chassis(text, plan):
    """The new text of tank_chassis.txt for a ClonePlan built from the before dataset.
    Raises PreconditionError on input that already holds the change or does not have the expected shape."""
    index = _chassis_index(text)
    kept = frozenset(plan.unreachable) | {AMPHIBIOUS_KEEP}
    edits = []
    for name in sorted(plan.chassis_swaps):
        blk = _chassis(index, name)
        _refuse_kept(text, blk, kept)
        swaps = plan.chassis_swaps[name]
        ms, inherit = _slots(text, blk)
        if inherit is None:
            edits += _swap_edits(text, ms, swaps, name)
        else:
            edits.append(_inherit_edit(text, index, blk, swaps, kept))
    return _replace_spans(text, edits)
