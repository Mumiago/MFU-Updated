"""Gun layer transform (spec 13.2, 13.2.4, 13.2.12; ruling of 2026-12-03), as text edits of 00_tank_modules.txt and
tank_chassis.txt for a GunPlan of tc_guns. It returns text only; Task 9 applies it.

Module file: each copy is the untouched original gun block with its key, its category value, its one
can_convert_from entry (copy category, price K - d) and any `parent =` value (the parent gun's copy at the same price
and category) replaced, and a forbid_equipment_type line for the non-plain types after its sfx line. The copies of a gun follow the original in ascending price. Each original gets the
exact-match bar after its sfx line. Each turret named by a shared copy lists the copy's category after the family.
Chassis file: each in-scope chassis lists the categories of its exact copies after the family. A chassis that says
`module_slots = inherit` first gets its archetype's block (tc_chassis.explicit_slots).
A list line is added as a copy of the family's line with the family word replaced, so it keeps the indent and any
trailing comment. One line per target and category. Every edit is a span of the input; the spans are replaced from
the end of the text to the start."""
import re
from collections import defaultdict

import tc_chassis
import tc_model
import tc_modules
import tc_text
from tc_text import PreconditionError

BAR_LINE = "\t\tforbid_equipment_type_exact_match = armor"
FORBID_LINE = "\t\tforbid_equipment_type = { %s }"
MAIN_SLOT = "main_armament_slot"
ALLOWED = "allowed_module_categories"
ENTRY = "can_convert_from"
FORBID_KEYS = ("forbid_equipment_type", "forbid_equipment_type_exact_match")

_WORD_RE = re.compile(r"#[^\n]*|([^\s#{}]+)")
_COMMENT_RE = re.compile(r"#[^\n]*")
_ENTRY_KEY_RE = re.compile(r"(?<![^\s{])(module_category|convert_cost_ic)[ \t]*=[ \t]*([^\s#{}=]+)")
_PARENT_RE = re.compile(r"(?m)^[ \t]*parent[ \t]*=[ \t]*([^\s#{}=]+)")


def _apply(text, edits):
    """text with each (start, end, new) span replaced, from the end of the text to the start.
    Spans must not overlap, and no two may share a start and an end."""
    edits = sorted(edits, key=lambda e: (e[0], e[1]))
    for a, b in zip(edits, edits[1:]):
        if a[1] > b[0] or a[:2] == b[:2]:
            raise ValueError("edits overlap at offsets %d and %d" % (a[0], b[0]))
    for start, end, new in reversed(edits):
        text = text[:start] + new + text[end:]
    return text


def _one_child(text, parent, name, owner):
    found = [b for b in tc_text.all_blocks(text, parent.open + 1, parent.end - 1) if b.name == name]
    if len(found) != 1:
        raise PreconditionError("%s: expected one %s block in %s, found %d" % (owner, name, parent.name, len(found)))
    return found[0]


def _family_lines(text, lst, families, owner):
    """(pos, pos, lines) edits that add each family's categories after the family's line in the list block lst.
    families: family -> categories in order. The family must stand alone on one line of the list's body."""
    words = [(m.group(1), m.start(1), m.end(1)) for m in _WORD_RE.finditer(text, lst.open + 1, lst.end - 1)
             if m.group(1)]
    listed = {w for w, _, _ in words}
    close_line = tc_text.line_start(text, lst.end - 1)
    edits = []
    for family, cats in sorted(families.items()):
        present = [cat for cat in cats if cat in listed]
        if present:
            raise PreconditionError("%s: its main armament list already lists %s" % (owner, present[0]))
        hits = [(start, end) for w, start, end in words if w == family]
        if len(hits) != 1:
            raise PreconditionError("%s: its main armament list lists %s %d times, expected once"
                                    % (owner, family, len(hits)))
        start, end = hits[0]
        first, after = tc_text.line_start(text, start), tc_text.line_end(text, start)
        if first <= lst.open or first >= close_line or [w for w, s, _ in words if first <= s < after] != [family]:
            raise PreconditionError("%s: %s does not stand alone on its line of the main armament list, at line %d"
                                    % (owner, family, tc_text.line_no(text, start)))
        edits.append((after, after, "".join(text[first:start] + cat + text[end:after] for cat in cats)))
    return edits


def _targets(copies, shared, family):
    """Target -> family -> categories in ascending price, one each: the chassis of exact copies (shared False)
    or the turrets of shared copies (shared True). family(copy) gives a copy's family."""
    out = defaultdict(dict)
    for c in sorted(copies, key=lambda c: (c.price10, c.category)):
        if c.shared != shared:
            continue
        for target in (c.turrets if shared else c.chassis):
            cats = out[target].setdefault(family(c), [])
            if c.category not in cats:
                cats.append(c.category)
    return dict(out)


def _category_family(c):
    """The family in a copy's category, `<family>_p<price>`."""
    suffix = "_p%d" % c.price10
    if not c.category.endswith(suffix) or c.category == suffix:
        raise ValueError("gun copy %s: category %s does not end in %s" % (c.name, c.category, suffix))
    return c.category[:-len(suffix)]


def _one_module(modules, name):
    found = modules.get(name, [])
    if len(found) != 1:
        raise PreconditionError("module %s: expected one block, found %d" % (name, len(found)))
    return found[0]


def _entry(text, blk, family):
    """((start, end) of the module_category value, (start, end, text) of the convert_cost_ic value) of the gun's one
    can_convert_from entry, which must hold only those two keys and take the gun's own family."""
    entries = [b for b in tc_text.all_blocks(text, blk.open + 1, blk.end - 1) if b.name == ENTRY]
    if len(entries) != 1:
        raise PreconditionError("gun %s: expected one can_convert_from entry, found %d" % (blk.name, len(entries)))
    body = entries[0].open + 1
    masked = _COMMENT_RE.sub(lambda m: " " * len(m.group()), text[body:entries[0].end - 1])
    hits = {m.group(1): m for m in _ENTRY_KEY_RE.finditer(masked)}
    if (len(_ENTRY_KEY_RE.findall(masked)) != 2 or sorted(hits) != ["convert_cost_ic", "module_category"]
            or _ENTRY_KEY_RE.sub("", masked).strip()):
        raise PreconditionError("gun %s: its can_convert_from entry must hold only module_category and convert_cost_ic"
                                % blk.name)
    category, price = hits["module_category"], hits["convert_cost_ic"]
    if category.group(2) != family:
        raise PreconditionError("gun %s: its can_convert_from entry takes %s, not its own family %s"
                                % (blk.name, category.group(2), family))
    return ((body + category.start(2), body + category.end(2)),
            (body + price.start(2), body + price.end(2), price.group(2)))


def _parent_spans(text, blk, copies, copy_at):
    """Copy name -> (start, end, name of the parent's copy) for the value of the gun's `parent =` line: the copy of
    the parent gun with the same price and the same copy category. Empty when the gun has no parent line."""
    hits = list(_PARENT_RE.finditer(text, blk.open + 1, blk.end - 1))
    if len(hits) > 1:
        raise PreconditionError("gun %s: expected at most one parent line, found %d" % (blk.name, len(hits)))
    if not hits:
        return {}
    parent = hits[0].group(1)
    out = {}
    for c in sorted(copies, key=lambda c: c.price10):
        twin = copy_at.get((parent, c.price10))
        if twin is None or twin.category != c.category:
            raise PreconditionError("gun %s: copy %s needs a copy of its parent %s at price %s with category %s, "
                                    "but the plan has none" % (blk.name, c.name, parent, tc_model.fmt10(c.price10),
                                                               c.category))
        out[c.name] = (hits[0].start(1), hits[0].end(1), twin.name)
    return out


def _gun_edits(text, blk, copies, forbid, eol, copy_at):
    """(edits, family) for one original gun: the bar after its sfx line and its copies after its block.
    copy_at: (gun, price10) -> GunCopy, for the plan's every copy."""
    gun = blk.name
    first = tc_text.line_start(text, blk.start)
    after = tc_text.line_end(text, blk.end - 1)
    if text[first:blk.start].strip(" \t") or text[blk.end:after].strip(" \t\r\n") or not text[:after].endswith("\n"):
        raise PreconditionError("gun %s: the key line and the closing brace line must hold nothing else" % gun)
    for key in FORBID_KEYS:
        if tc_modules._has_key(text, blk, key):
            raise PreconditionError("gun %s already has a %s line" % (gun, key))
    cats = list(tc_modules._CATEGORY_RE.finditer(text, blk.open + 1, blk.end - 1))
    if len(cats) != 1:
        raise PreconditionError("gun %s: expected one category line, found %d" % (gun, len(cats)))
    family = cats[0].group(1)
    (cat_start, cat_end), (k_start, k_end, k) = _entry(text, blk, family)
    try:
        k10 = tc_model.tenths(float(k))
    except ValueError:
        raise PreconditionError("gun %s: convert_cost_ic %s is not a number" % (gun, k)) from None
    for c in copies:
        if c.category != "%s_p%d" % (family, c.price10):
            raise PreconditionError("gun %s: plan category %s does not match the file's %s" % (gun, c.category, family))
        if c.k10 != k10:
            raise PreconditionError("gun %s: plan price K %s does not match the file's %s"
                                    % (gun, tc_model.fmt10(c.k10), k))
    sfx = tc_text.line_end(text, tc_modules._one_line(text, blk, tc_modules._SFX_RE, "sfx"))
    parents = _parent_spans(text, blk, copies, copy_at)
    original = text[first:after]
    blocks = []
    for c in sorted(copies, key=lambda c: c.price10):
        spans = [(blk.start, blk.start + len(gun), c.name), (cats[0].start(1), cats[0].end(1), c.category),
                 (cat_start, cat_end, c.category), (k_start, k_end, tc_model.fmt10(c.entry10)), (sfx, sfx, forbid + eol)]
        if c.name in parents:
            spans.append(parents[c.name])
        blocks.append(_apply(original, [(s - first, e - first, new) for s, e, new in spans]))
    return [(sfx, sfx, BAR_LINE + eol), (after, after, "".join(blocks))], family


def transform_gun_modules(main, gplan, non_plain):
    """The new text of 00_tank_modules.txt (main, after tc_modules.transform_modules) for a GunPlan.
    non_plain: the chassis types other than armor, written into each copy's forbid_equipment_type block.
    Raises PreconditionError on input that already holds the change or does not have the expected shape."""
    non_plain = tuple(non_plain)
    if not non_plain or tc_model.BASE_TYPE in non_plain:
        raise ValueError("non_plain must list the chassis types other than %s, got %r" % (tc_model.BASE_TYPE, non_plain))
    modules = tc_modules._modules(main)
    for c in gplan.copies:
        if c.name in modules:
            raise PreconditionError("gun copy %s already exists" % c.name)
    tc_text.refuse_present(main, [c.name for c in gplan.copies] + [c.category for c in gplan.copies])
    eol = tc_text.detect_eol(main)
    forbid = FORBID_LINE % " ".join(non_plain)
    copy_at = {(c.gun, c.price10): c for c in gplan.copies}
    edits, family_of = [], {}
    for gun in sorted({c.gun for c in gplan.copies}):
        gun_edits, family_of[gun] = _gun_edits(main, _one_module(modules, gun), gplan.copies_of(gun), forbid, eol,
                                               copy_at)
        edits += gun_edits
    for turret, families in sorted(_targets(gplan.copies, True, lambda c: family_of[c.gun]).items()):
        allowed = _one_child(main, _one_module(modules, turret), ALLOWED, turret)
        edits += _family_lines(main, _one_child(main, allowed, MAIN_SLOT, turret), families, turret)
    return _apply(main, edits)


def _chassis_list(text, ms, owner):
    """The allowed_module_categories block of the main_armament_slot in the module_slots block ms."""
    return _one_child(text, _one_child(text, ms, MAIN_SLOT, owner), ALLOWED, owner)


def transform_gun_chassis(text, gplan):
    """The new text of tank_chassis.txt (after tc_chassis.transform_chassis) for a GunPlan.
    Only the chassis in the plan's offers (in scope) may change; every other chassis keeps its text.
    Raises PreconditionError on input that already holds the change or does not have the expected shape."""
    index = tc_chassis._chassis_index(text)
    kept = frozenset(index) - {name for name, _ in gplan.offers}
    targets = _targets(gplan.copies, False, _category_family)
    tc_text.refuse_present(text, [cat for families in targets.values() for cats in families.values() for cat in cats])
    edits = []
    for name in sorted(targets):
        blk = tc_chassis._chassis(index, name)
        tc_chassis._refuse_kept(text, blk, kept)
        ms, inherit = tc_chassis._slots(text, blk)
        if inherit is None:
            edits += _family_lines(text, _chassis_list(text, ms, name), targets[name], name)
            continue
        start, end, copy = tc_chassis.explicit_slots(text, index, blk, kept)
        [local] = tc_text.all_blocks(copy)
        edits.append((start, end, _apply(copy, _family_lines(copy, _chassis_list(copy, local, name), targets[name],
                                                             name))))
    return _apply(text, edits)
