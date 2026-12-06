"""Technology files transform (spec 6.1.5), as text edits of the 16 files in tc_paths.TECH_FILES.

transform_unlocks: in every enable_equipment_modules block, each housing part with clones also unlocks its clones,
in clones_of order. A token alone on its line (a trailing comment and whitespace allowed) gets one new line per clone
after its line, with the token line's indent and the file's EOL. A token that shares its line (an inline block) gets
` <clone>` words right after it. The insertion is add_unlocks, which tc_designs.transform_gun_unlocks also uses.

patch_designs: in NSB_USA_armor.txt only, the create_equipment_variant named "M3 Lee" gets the casemate variant of
its chassis and loses its two secondary turrets. Every other design stays as it is.

patch_light_sites (spec 12.6.1): in the four tc_paths.LIGHT_SITE_FILES, the one design on a light 1934 chassis that
names tank_light_casemate_turret gets the clone of that part for light_tank_chassis_1934 (D19 made that band a clone).

Every edit is a span of the input; the spans are replaced from the end of the file to the start."""
import re

import tc_paths
import tc_text
from tc_text import PreconditionError, line_no, refuse_present

UNLOCK_KEY = "enable_equipment_modules"
DESIGN_KEY = "create_equipment_variant"
MODULES_KEY = "modules"
USA_FILE = "common/technologies/NSB_USA_armor.txt"
M3_NAME = "M3 Lee"
M3_PART = "tank_medium_casemate_turret_early"
M3_CHASSIS = "medium_tank_chassis_1940"
M3_TURRET_SLOT = "turret_type_slot"
M3_DROPPED = (("special_type_slot_1", "secondary_turret_small_cannon"),
              ("special_type_slot_2", "secondary_turret_hmg"))
LIGHT_PART = "tank_light_casemate_turret"
LIGHT_CHASSIS = "light_tank_chassis_1934"
LIGHT_TYPE_RE = re.compile(r"light_tank_(\w+_)?chassis_1934")

_WORD_RE = re.compile(r"#[^\n]*|([{}])|([^\s#{}]+)")
_BAD_WORD_RE = re.compile(r'["=<>!]')
_ALONE_TAIL_RE = re.compile(r"[ \t]*(?:#[^\n]*)?\r?\n")
_KEY_RE = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|(?<![^\s{}=])(%s)(?![^\s{}=])' % UNLOCK_KEY)
_SKIP = r'#[^\n]*|"(?:\\.|[^"\\])*"|'
_LIGHT_SITE_RE = re.compile(_SKIP + r"(?<![^\s{}=])%s[ \t]*=[ \t]*(%s)(?![^\s{}=#])" % (M3_TURRET_SLOT, LIGHT_PART))
_TYPE_RE = re.compile(_SKIP + r'(?<![^\s{}=])type[ \t]*=[ \t]*([^\s{}=#"]+)')
_M3_NAME_RE = re.compile(r'(?m)^[ \t]*name[ \t]*=[ \t]*"%s"[ \t]*(?:#[^\n]*)?\r?$' % re.escape(M3_NAME))


def _replace_spans(text, edits):
    """text with each (start, end, new) span replaced, from the end of the text to the start."""
    for start, end, new in sorted(edits, reverse=True):
        text = text[:start] + new + text[end:]
    return text


def _unlock_blocks(text):
    """Every enable_equipment_modules Block in file order. Raises on a key that is not such a block, for example
    one that does not begin its line (tc_text.find_block does not see it)."""
    blocks = []
    pos = 0
    while True:
        blk = tc_text.find_block(text, UNLOCK_KEY, pos)
        if blk is None:
            break
        blocks.append(blk)
        pos = blk.end
    starts = {blk.start for blk in blocks}
    for m in _KEY_RE.finditer(text):
        if m.group(1) and m.start(1) not in starts:
            raise PreconditionError("%s at line %d is not a `%s = {` block whose key begins its line"
                                    % (UNLOCK_KEY, line_no(text, m.start(1)), UNLOCK_KEY))
    return blocks


def _unlock_words(text, blk):
    """(start, end) of each word in the block's body. Raises on a brace, a string or an operator in the body."""
    out = []
    for m in _WORD_RE.finditer(text, blk.open + 1, blk.end - 1):
        brace, word = m.group(1), m.group(2)
        if brace or (word and _BAD_WORD_RE.search(word)):
            raise PreconditionError("%s block at line %d holds %r, expected only module names"
                                    % (UNLOCK_KEY, line_no(text, m.start()), brace or word))
        if word:
            out.append((m.start(2), m.end(2)))
    return out


def _alone(text, start, end):
    """True when the word is the only code on its line: only spaces and tabs before it, then at most a comment
    and the EOL."""
    head = text[tc_text.line_start(text, start):start]
    return head == tc_text.indent_of(text, start) and _ALONE_TAIL_RE.match(text, end) is not None


def add_unlocks(text, additions):
    """text with, in every enable_equipment_modules block, each word that additions maps to names followed by those
    names in their order. A word alone on its line gets one new line per name after its line, with the word line's
    indent and the file's EOL; a word that shares its line gets ` <name>` words right after it.
    Raises PreconditionError on a block that does not have the expected shape."""
    eol = tc_text.detect_eol(text)
    edits = []
    for blk in _unlock_blocks(text):
        for start, end in _unlock_words(text, blk):
            names = additions.get(text[start:end])
            if not names:
                continue
            if _alone(text, start, end):
                indent = tc_text.indent_of(text, start)
                pos = tc_text.line_end(text, start)
                edits.append((pos, pos, "".join(indent + name + eol for name in names)))
            else:
                edits.append((end, end, "".join(" " + name for name in names)))
    return _replace_spans(text, edits)


def transform_unlocks(text, plan):
    """The new text of one technology file for a ClonePlan built from the before dataset.
    Raises PreconditionError on input that already holds a clone key or does not have the expected shape."""
    refuse_present(text, [v.name for v in plan.variants if v.is_clone])
    clones = {}
    for v in plan.variants:
        if v.is_clone:
            clones.setdefault(v.part, []).append(v.name)
    return add_unlocks(text, clones)


def _m3_lee(text):
    """The create_equipment_variant Block whose own name line reads name = "M3 Lee"; that line must be the only one
    in the file."""
    hits = [m.start() for m in _M3_NAME_RE.finditer(text)]
    if len(hits) != 1:
        raise PreconditionError('%s: expected one name = "%s" line, found %d' % (M3_NAME, M3_NAME, len(hits)))
    pos = 0
    while True:
        blk = tc_text.find_block(text, DESIGN_KEY, pos)
        if blk is None:
            raise PreconditionError('%s: its name line (line %d) is not in a %s block'
                                    % (M3_NAME, line_no(text, hits[0]), DESIGN_KEY))
        if blk.open < hits[0] < blk.end:
            break
        pos = blk.end
    if any(c.open < hits[0] < c.end for c in tc_text.all_blocks(text, blk.open + 1, blk.end - 1)):
        raise PreconditionError('%s: its name line (line %d) sits in a nested block' % (M3_NAME, line_no(text, hits[0])))
    return blk


def _slot_line(text, blk, slot, value):
    """The match of the one `slot = value` line in the block's body (a trailing comment allowed)."""
    pattern = re.compile(r"(?m)^[ \t]*%s[ \t]*=[ \t]*(%s)(?=[ \t]*(?:#[^\n]*)?\r?$)" % (re.escape(slot), re.escape(value)))
    hits = list(pattern.finditer(text, blk.open + 1, blk.end - 1))
    if len(hits) != 1:
        raise PreconditionError("%s: expected one `%s = %s` line in its %s block, found %d"
                                % (M3_NAME, slot, value, MODULES_KEY, len(hits)))
    return hits[0]


def patch_designs(rel_path, text, plan):
    """The new text of NSB_USA_armor.txt with the M3 Lee made valid; any other path's text comes back unchanged.
    Raises PreconditionError when a piece of the M3 Lee is missing or the plan has no variant for its chassis."""
    if rel_path.replace("\\", "/") != USA_FILE:
        return text
    try:
        name = plan.variant(M3_PART, M3_CHASSIS).name
    except KeyError:
        raise PreconditionError("%s: the plan has no variant of %s for %s" % (M3_NAME, M3_PART, M3_CHASSIS)) from None
    blk = _m3_lee(text)
    modules = [c for c in tc_text.all_blocks(text, blk.open + 1, blk.end - 1) if c.name == MODULES_KEY]
    if len(modules) != 1:
        raise PreconditionError("%s: expected one %s block, found %d" % (M3_NAME, MODULES_KEY, len(modules)))
    turret = _slot_line(text, modules[0], M3_TURRET_SLOT, M3_PART)
    edits = [(turret.start(1), turret.end(1), name)]
    for slot, value in M3_DROPPED:
        line = _slot_line(text, modules[0], slot, value)
        edits.append((tc_text.line_start(text, line.start()), tc_text.line_end(text, line.start()), ""))
    return _replace_spans(text, edits)


def _enclosing(text, pos):
    """The blocks that hold pos, outermost first; each one is found among the children of the one before it."""
    chain = []
    start, end = 0, None
    while True:
        inner = [b for b in tc_text.all_blocks(text, start, end) if b.open < pos < b.end - 1]
        if not inner:
            return chain
        chain.append(inner[0])
        start, end = inner[0].open + 1, inner[0].end - 1


def _direct_values(text, blk, pattern):
    """Group 1 of each pattern match in the block's body that is not inside one of its child blocks."""
    kids = tc_text.all_blocks(text, blk.open + 1, blk.end - 1)
    return [m.group(1) for m in pattern.finditer(text, blk.open + 1, blk.end - 1)
            if m.group(1) and not any(k.open < m.start(1) < k.end for k in kids)]


def patch_light_sites(rel_path, text, plan):
    """The new text of one of tc_paths.LIGHT_SITE_FILES (spec 12.6.1): its one `turret_type_slot =
    tank_light_casemate_turret` site, in a create_equipment_variant block on a light 1934 chassis, names the
    variant of light_tank_chassis_1934 instead. Any other path's text comes back unchanged.
    Raises PreconditionError on 0 or 2+ sites, a site outside a design, a wrong type, or the clone already present."""
    if rel_path.replace("\\", "/") not in tc_paths.LIGHT_SITE_FILES:
        return text
    try:
        clone = plan.variant(LIGHT_PART, LIGHT_CHASSIS).name
    except KeyError:
        raise PreconditionError("%s: the plan has no variant for %s" % (LIGHT_PART, LIGHT_CHASSIS)) from None
    refuse_present(text, [clone])
    sites = [m for m in _LIGHT_SITE_RE.finditer(text) if m.group(1)]
    if len(sites) != 1:
        raise PreconditionError("%s: expected one `%s = %s` site, found %d at line(s) %s"
                                % (LIGHT_PART, M3_TURRET_SLOT, LIGHT_PART, len(sites),
                                   [line_no(text, m.start(1)) for m in sites]))
    site = sites[0]
    line = line_no(text, site.start(1))
    designs = [b for b in _enclosing(text, site.start(1)) if b.name == DESIGN_KEY]
    if not designs:
        raise PreconditionError("%s: the site at line %d is not in a %s block" % (LIGHT_PART, line, DESIGN_KEY))
    types = _direct_values(text, designs[-1], _TYPE_RE)
    if len(types) != 1 or not LIGHT_TYPE_RE.fullmatch(types[0]):
        raise PreconditionError("%s: the design of the site at line %d has type %s, expected one type matching %s"
                                % (LIGHT_PART, line, types, LIGHT_TYPE_RE.pattern))
    return text[:site.start(1)] + clone + text[site.end(1):]
