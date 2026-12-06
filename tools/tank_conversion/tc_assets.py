"""Icons and names transform (spec 6.1.4 and 12.8), as text edits of the two .gfx files and the loc file.

transform_gfx: each clone gets two sprite blocks. A copy of the original part's block (GFX_EMI_<part>) goes right
after that block, and a copy of the original category's block (GFX_EMI_<category>) right after that one, one copy per
clone in clones_of order. A copy changes only the sprite name; the texture and every other byte stay. "main"
(interface/tank_modules_icons.gfx) holds every housing part but the Vickers parts; "vickers"
(interface/zzz_oak_vickers_modules.gfx) holds the parts named oak_vickers_* (the archer mount).

transform_loc: each clone gets ` <clone>:0 "<same text>"` after the original's name line, ` <clone>_desc:0 "<same
text>"` after the original's _desc line when that line exists (the two light _late parts have none), and
` EQ_MOD_CAT_<clone category>_TITLE:0 "<same text>"` after the original category's title line. New lines take the
file's EOL; the BOM and every byte of the input stay.

The original category comes from the clone's category: `_p<price10>` dropped before `_type` (spec 12.7).

transform_gun_gfx and transform_gun_loc do the same for the gun copies of a tc_guns.GunPlan (spec 13.2, Task 8D), and
run on the output of the two transforms above. A copy's family is its category with `_p<price10>` dropped from the end.
transform_gun_gfx: each gun's copies after the gun's sprite block (GFX_EMI_<gun>), in price order, and each family's
copy categories after the family's sprite block (GFX_EMI_<family>) when the file has one. Every gun sprite is in "main".
transform_gun_loc: each gun's copies after its name line and, when it has one, its _desc line, in price order. Each
copy category gets one title line: after the family's title line, or, for a family with no title line in the loc file
(the very heavy family, ruling of 2026-12-03), with the text from family_titles right after the name line of the first
copy of that category in the file. read_titles reads that text from another loc file (tc_paths.TITLE_SOURCE_FILE).

Every edit is an insertion into the input; the insertions are made from the end of the file to the start. Lines
queued on one anchor are appended in order, never overwritten."""
import re

import tc_model
import tc_text
from tc_text import PreconditionError, line_no, refuse_present

GFX_WHICH = ("main", "vickers")
VICKERS_PREFIX = "oak_vickers_"
SPRITE_PREFIX = "GFX_EMI_"
SPRITE_LIST_KEY = "spriteTypes"
DESC_SUFFIX = "_desc"
LOC_INDENT = " "
LOC_VERSION = "0"

_NAME_RE = re.compile(r'(?m)^[ \t]*name[ \t]*=[ \t]*"([^"\r\n]*)"')


def _clone_groups(plan, keep):
    """[(part, clones, original category)] for each part that keep() accepts and that has clones, in plan order."""
    parts = []
    for v in plan.variants:
        if v.is_clone and v.part not in parts and keep(v.part):
            parts.append(v.part)
    groups = []
    for part in parts:
        clones = plan.clones_of(part)
        categories = {_original_category(c) for c in clones}
        if len(categories) != 1:
            raise ValueError("clones of %s come from more than one category: %s" % (part, sorted(categories)))
        groups.append((part, clones, categories.pop()))
    return groups


def _original_category(clone):
    """The original part's category: the clone's category with `_p<price10>` dropped before `_type`."""
    suffix = "_p%d%s" % (clone.price10, tc_model.CATEGORY_SUFFIX)
    if not clone.category.endswith(suffix):
        raise ValueError("clone %s: category %s does not end in %s" % (clone.name, clone.category, suffix))
    return clone.category[:-len(suffix)] + tc_model.CATEGORY_SUFFIX


def _insert_all(text, inserts):
    """text with each {pos: new text} insertion made, from the end of the text to the start."""
    for pos in sorted(inserts, reverse=True):
        text = text[:pos] + inserts[pos] + text[pos:]
    return text


def _insert_lines_all(text, queue):
    """text with each {line start: [lines]} queue entry inserted after its line, from the end of the text to the
    start, with LOC_INDENT and the file's EOL."""
    for start in sorted(queue, reverse=True):
        text = tc_text.insert_lines_after(text, start, queue[start], LOC_INDENT)
    return text


def _sprite_index(text):
    """Sprite name -> [(Block, name start, name end)] for each direct child block of a top-level spriteTypes block,
    found by its own `name = "..."` lines (a line inside a nested block is not its own)."""
    index = {}
    for top in tc_text.all_blocks(text):
        if top.name != SPRITE_LIST_KEY:
            continue
        for blk in tc_text.all_blocks(text, top.open + 1, top.end - 1):
            kids = tc_text.all_blocks(text, blk.open + 1, blk.end - 1)
            for m in _NAME_RE.finditer(text, blk.open + 1, blk.end - 1):
                if not any(k.start <= m.start(1) < k.end for k in kids):
                    index.setdefault(m.group(1), []).append((blk, m.start(1), m.end(1)))
    return index


def _sprite_copies(text, index, name, new_names):
    """(insert position, copies) for the one sprite block named name: its whole lines, once per new name, with only
    the name changed. The block must stand alone on its lines and end with an EOL."""
    hits = index.get(name, [])
    if len(hits) != 1:
        raise PreconditionError("sprite %s: expected one sprite block with that name, found %d" % (name, len(hits)))
    blk, name_start, name_end = hits[0]
    first = tc_text.line_start(text, blk.start)
    last = tc_text.line_end(text, blk.end - 1)
    if text[first:blk.start].strip(" \t") or text[blk.end:last].strip(" \t\r\n") or not text.endswith("\n", 0, last):
        raise PreconditionError("sprite %s (line %d): its block does not stand alone on its own lines"
                                % (name, line_no(text, blk.start)))
    head, tail = text[first:name_start], text[name_end:last]
    return last, "".join(head + new + tail for new in new_names)


def transform_gfx(text, plan, which):
    """The new text of one .gfx file (which: "main" or "vickers") for a ClonePlan built from the before dataset.
    Raises PreconditionError when a clone sprite already stands in the text or an original block is missing,
    doubled or shares its lines."""
    if which not in GFX_WHICH:
        raise ValueError("which must be one of %s, got %r" % (GFX_WHICH, which))
    refuse_present(text, [SPRITE_PREFIX + n for v in plan.variants if v.is_clone for n in (v.name, v.category)])
    vickers = which == "vickers"
    index = _sprite_index(text)
    inserts = {}
    for part, clones, category in _clone_groups(plan, lambda p: p.startswith(VICKERS_PREFIX) == vickers):
        for original, new_names in ((part, [c.name for c in clones]), (category, [c.category for c in clones])):
            pos, copies = _sprite_copies(text, index, SPRITE_PREFIX + original, [SPRITE_PREFIX + n for n in new_names])
            inserts[pos] = inserts.get(pos, "") + copies
    return _insert_all(text, inserts)


def _gun_family(copy):
    """The original gun's category: the copy's category with `_p<price10>` dropped from its end."""
    suffix = "_p%d" % copy.price10
    if not copy.category.endswith(suffix):
        raise ValueError("gun copy %s: category %s does not end in %s" % (copy.name, copy.category, suffix))
    return copy.category[:-len(suffix)]


def _gun_groups(gplan):
    """([(gun, copies in price order)] in plan order, [(family, copy categories in price order)] in plan order).
    Raises ValueError when two copies share a name or one gun's copies come from more than one family."""
    names = [c.name for c in gplan.copies]
    doubled = sorted({n for n in names if names.count(n) > 1})
    if doubled:
        raise ValueError("gun copies named twice: %s" % ", ".join(doubled))
    guns, families, gun_family = {}, {}, {}
    for c in gplan.copies:
        family = _gun_family(c)
        if gun_family.setdefault(c.gun, family) != family:
            raise ValueError("copies of %s come from more than one family: %s, %s"
                             % (c.gun, gun_family[c.gun], family))
        guns.setdefault(c.gun, []).append(c)
        families.setdefault(family, {})[c.category] = c.price10
    return ([(gun, sorted(copies, key=lambda c: c.price10)) for gun, copies in guns.items()],
            [(family, sorted(cats, key=cats.get)) for family, cats in families.items()])


def transform_gun_gfx(text, gplan):
    """The new text of the main .gfx file for a GunPlan built from the before dataset.
    Raises PreconditionError when a copy or copy category sprite already stands in the text, or a gun's sprite block
    is missing, doubled or shares its lines (a family's sprite block may be missing, then its categories get none)."""
    refuse_present(text, [SPRITE_PREFIX + n for c in gplan.copies for n in (c.name, c.category)])
    guns, families = _gun_groups(gplan)
    index = _sprite_index(text)
    jobs = [(gun, [c.name for c in copies]) for gun, copies in guns]
    jobs += [(family, cats) for family, cats in families if SPRITE_PREFIX + family in index]
    inserts = {}
    for original, new_names in jobs:
        pos, blocks = _sprite_copies(text, index, SPRITE_PREFIX + original, [SPRITE_PREFIX + n for n in new_names])
        inserts[pos] = inserts.get(pos, "") + blocks
    return _insert_all(text, inserts)


def _title(category):
    return "EQ_MOD_CAT_%s_TITLE" % category


def _loc_line(text, key, required):
    """(line start, quoted text) of the one ` key:N "text"` line, or None when the key has no line and is not
    required. The line must hold nothing after the closing quote but spaces and tabs."""
    hits = [m.start() for m in re.finditer(r"(?m)^[ \t]*%s:" % re.escape(key), text)]
    if not hits:
        if required:
            raise PreconditionError("loc key %s: no line found" % key)
        return None
    if len(hits) > 1:
        raise PreconditionError("loc key %s: found on %d lines (%s)"
                                % (key, len(hits), ", ".join(str(line_no(text, h)) for h in hits)))
    start = hits[0]
    line = text[start:tc_text.line_end(text, start)]
    if line.endswith("\n"):
        line = line[:-1]
    if line.endswith("\r"):
        line = line[:-1]
    m = re.fullmatch(r'[ \t]*%s:[0-9]*[ \t]*("[^\r\n]*")[ \t]*' % re.escape(key), line)
    if m is None:
        raise PreconditionError('loc key %s (line %d): expected `%s:N "text"` with nothing after the text'
                                % (key, line_no(text, start), key))
    return start, m.group(1)


def transform_loc(text, plan):
    """The new text of the loc file for a ClonePlan built from the before dataset.
    Raises PreconditionError when a clone key already stands in the text, or an original name or title line is
    missing, doubled or odd-shaped."""
    refuse_present(text, [k for v in plan.variants if v.is_clone
                          for k in (v.name, v.name + DESC_SUFFIX, _title(v.category))])
    queue = {}
    for part, clones, category in _clone_groups(plan, lambda p: True):
        for key, new_keys, required in (
                (part, [c.name for c in clones], True),
                (part + DESC_SUFFIX, [c.name + DESC_SUFFIX for c in clones], False),
                (_title(category), [_title(c.category) for c in clones], True)):
            found = _loc_line(text, key, required)
            if found is not None:
                start, value = found
                queue.setdefault(start, []).extend(_new_loc_line(new, value) for new in new_keys)
    return _insert_lines_all(text, queue)


def _new_loc_line(key, quoted):
    return "%s:%s %s" % (key, LOC_VERSION, quoted)


def read_titles(text, categories):
    """{category: title text} from each category's ` EQ_MOD_CAT_<category>_TITLE:N "text"` line in text, the text
    without its quotes. The caller of transform_gun_loc reads family_titles with it from tc_paths.TITLE_SOURCE_FILE.
    Raises PreconditionError when a line is missing, doubled or odd-shaped."""
    return {category: _loc_line(text, _title(category), True)[1][1:-1] for category in categories}


def transform_gun_loc(text, gplan, family_titles):
    """The new text of the loc file for a GunPlan built from the before dataset. family_titles maps a family category
    to its title text, for families whose title line is not in the loc file; a family whose title line is in the loc
    file takes that line's text and its family_titles entry is not used.
    Raises PreconditionError when a copy key already stands in the text, a gun's name line is missing, doubled or
    odd-shaped, or a family's title is neither in the loc file nor in family_titles."""
    refuse_present(text, [k for c in gplan.copies for k in (c.name, c.name + DESC_SUFFIX, _title(c.category))])
    guns, families = _gun_groups(gplan)
    names = {gun: _loc_line(text, gun, True) for gun, _ in guns}
    queue, after_copy = {}, {}
    for family, categories in families:
        found = _loc_line(text, _title(family), False)
        if found is not None:
            start, value = found
            queue.setdefault(start, []).extend(_new_loc_line(_title(cat), value) for cat in categories)
            continue
        if family not in family_titles:
            raise PreconditionError("family %s: its title line %s is not in the loc file and family_titles has no "
                                    "text for it" % (family, _title(family)))
        value = '"%s"' % family_titles[family]
        for cat in categories:
            first = min((c for _, copies in guns for c in copies if c.category == cat),
                        key=lambda c: (names[c.gun][0], c.price10))
            after_copy.setdefault(first.name, []).append(_new_loc_line(_title(cat), value))
    for gun, copies in guns:
        start, value = names[gun]
        queue.setdefault(start, []).extend(line for c in copies
                                           for line in [_new_loc_line(c.name, value)] + after_copy.get(c.name, []))
        desc = _loc_line(text, gun + DESC_SUFFIX, False)
        if desc is not None:
            start, value = desc
            queue.setdefault(start, []).extend(_new_loc_line(c.name + DESC_SUFFIX, value) for c in copies)
    return _insert_lines_all(text, queue)
