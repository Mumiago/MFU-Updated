"""Gun unlock lines and design renames (spec 13.2; rulings of 2026-12-03), as text edits for a GunPlan of tc_guns
built from the before dataset. It returns text only; Task 9 applies it.

transform_gun_unlocks: in every enable_equipment_modules block of a technology file, each word naming a gun that has
copies (the plain guns) also unlocks every copy of it, exact and shared, in ascending price (tc_techs.add_unlocks).

rename_designs: every Rename whose path is the file's path. A design is found by its full key: name, chassis `type`,
`turret_type_slot` and `main_armament_slot = old`, never by its name alone, and the renames of one key pair with the
blocks of that key by count, in file order. The design's one main_armament_slot value becomes the copy.
A design of a technology, history, focus or decision file is a create_equipment_variant block at any depth.
A design of a common/ai_equipment file is the block `design` in the top-level group `group` (name "group/design"),
read through its target_variant; each word of its allowed_modules that names a plain gun becomes the copy that the
design's chassis and turret offer (GunPlan.copy_for), and stays when none is offered.
Where the name, type or turret_type_slot key, the target_variant block or the modules block appears more than once
in a design, the last one counts, as in the dataset. A renamed design that names main_armament_slot more than once
raises PreconditionError. Every allowed_modules block of a renamed AI design is edited, not only the last.

Every edit is a span of the input; the spans are replaced from the end of the text to the start."""
import re
from collections import defaultdict
from dataclasses import dataclass

import tc_techs
import tc_text
from tc_text import PreconditionError, line_no, refuse_present

DESIGN_KEY = "create_equipment_variant"
TARGET_KEY = "target_variant"
ALLOWED_KEY = "allowed_modules"
MODULES_KEY = "modules"
NAME_KEY = "name"
TYPE_KEY = "type"
MAIN_SLOT = "main_armament_slot"
TURRET_SLOT = "turret_type_slot"
AI_DIR = "common/ai_equipment/"

_TOKEN_RE = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|[{}=]|[^\s{}=#"]+')
_WORD_RE = re.compile(r"#[^\n]*|([{}])|([^\s#{}]+)")
_BAD_WORD_RE = re.compile(r'["=<>!]')
_PUNCT = ("{", "}", "=")


@dataclass(frozen=True)
class _Site:
    """One design: its key parts and the spans of its main_armament_slot values; allowed holds the AI design's
    allowed_modules blocks."""
    name: str
    chassis: object
    turret: object
    guns: tuple
    allowed: tuple
    line: int


def _apply(text, edits):
    """text with each (start, end, new) span replaced, from the end of the text to the start.
    Spans must not overlap."""
    edits = sorted(edits)
    for a, b in zip(edits, edits[1:]):
        if a[1] > b[0]:
            raise ValueError("edits overlap at offsets %d and %d" % (a[0], b[0]))
    for start, end, new in reversed(edits):
        text = text[:start] + new + text[end:]
    return text


def _assignments(text, blk):
    """(key, value, start, end) of each `key = value` at the top level of the block's body, value a word or a
    string. A string value is read without its quotes, and start and end span the text inside them."""
    toks = [(m.group(), m.start(), m.end()) for m in _TOKEN_RE.finditer(text, blk.open + 1, blk.end - 1)
            if not m.group().startswith("#")]
    out = []
    depth = 0
    for i, (tok, start, end) in enumerate(toks):
        if tok == "{":
            depth += 1
        elif tok == "}":
            depth -= 1
        elif tok == "=" and depth == 0 and 0 < i < len(toks) - 1:
            key, (value, v_start, v_end) = toks[i - 1][0], toks[i + 1]
            if key in _PUNCT or value in _PUNCT:
                continue
            if value.startswith('"'):
                value, v_start, v_end = value[1:-1], v_start + 1, v_end - 1
            out.append((key, value, v_start, v_end))
    return out


def _values(assigns, key):
    return [a for a in assigns if a[0] == key]


def _last_value(assigns, key):
    found = _values(assigns, key)
    return found[-1][1] if found else None


def _children(text, blk, name):
    return [b for b in tc_text.all_blocks(text, blk.open + 1, blk.end - 1) if b.name == name]


def _site(text, name, variant, design, allowed):
    """The _Site of a design whose type and modules sit in the block variant."""
    assigns = _assignments(text, variant)
    modules = _children(text, variant, MODULES_KEY)
    slots = _assignments(text, modules[-1]) if modules else []
    return _Site(name=name, chassis=_last_value(assigns, TYPE_KEY), turret=_last_value(slots, TURRET_SLOT),
                 guns=tuple((v, s, e) for _, v, s, e in _values(slots, MAIN_SLOT)), allowed=tuple(allowed),
                 line=line_no(text, design.start))


def _variant_blocks(text, start=0, end=None):
    """Every create_equipment_variant block, wherever its key sits, not looking inside one; in file order."""
    out = []
    for b in tc_text.all_blocks(text, start, end):
        if b.name == DESIGN_KEY:
            out.append(b)
        elif text.find(DESIGN_KEY, b.open, b.end) >= 0:
            out.extend(_variant_blocks(text, b.open + 1, b.end - 1))
    return out


def _variant_sites(text):
    return [_site(text, _last_value(_assignments(text, b), NAME_KEY), b, b, ()) for b in _variant_blocks(text)]


def _ai_sites(text):
    """Each design of an AI file: a block, in a top-level group, that holds a target_variant block."""
    sites = []
    for group in tc_text.all_blocks(text):
        for design in tc_text.all_blocks(text, group.open + 1, group.end - 1):
            targets = _children(text, design, TARGET_KEY)
            if targets:
                sites.append(_site(text, "%s/%s" % (group.name, design.name), targets[-1], design,
                                   _children(text, design, ALLOWED_KEY)))
    return sites


def _key_text(rel, key):
    return "%s: design %r (type %s, %s %s, %s = %s)" % (rel, key[0], key[1], TURRET_SLOT, key[2], MAIN_SLOT, key[3])


def _allowed_edits(text, site, rename, gplan, plain):
    """(start, end, copy) for each word of the site's allowed_modules blocks that names a plain gun with a copy
    offered on the rename's chassis and turret."""
    edits = []
    for blk in site.allowed:
        for m in _WORD_RE.finditer(text, blk.open + 1, blk.end - 1):
            brace, word = m.group(1), m.group(2)
            if brace or (word and _BAD_WORD_RE.search(word)):
                raise PreconditionError("%s block of design %r at line %d holds %r, expected only module names"
                                        % (ALLOWED_KEY, site.name, line_no(text, m.start()), brace or word))
            if word not in plain:
                continue
            try:
                copy = gplan.copy_for(word, rename.chassis, rename.turret)
            except KeyError:
                continue
            edits.append((m.start(2), m.end(2), copy.name))
    return edits


def transform_gun_unlocks(text, gplan):
    """The new text of one technology file: every plain gun in an enable_equipment_modules block also unlocks its
    copies in ascending price. Raises PreconditionError when a copy key is already in the text (comments included)
    or a block does not have the expected shape."""
    refuse_present(text, [c.name for c in gplan.copies])
    additions = defaultdict(list)
    for c in sorted(gplan.copies, key=lambda c: (c.gun, c.price10)):
        additions[c.gun].append(c.name)
    return tc_techs.add_unlocks(text, additions)


def rename_designs(rel_path, text, gplan):
    """The new text of the file at rel_path (relative to the mod root, forward slashes) with every Rename of that
    path applied. Any other file's text comes back unchanged.
    Raises PreconditionError naming the file, design and key when the number of blocks with a rename's full key is
    not the number of renames with that key (a missing block, a changed gun, a second run), or when such a block
    names main_armament_slot more than once."""
    rel = rel_path.replace("\\", "/")
    renames = [r for r in gplan.renames if r.path == rel]
    if not renames:
        return text
    ai = rel.startswith(AI_DIR)
    sites = _ai_sites(text) if ai else _variant_sites(text)
    wanted = defaultdict(list)
    for r in renames:
        wanted[(r.design_name, r.chassis, r.turret, r.old)].append(r)
    heads = {key[:3] for key in wanted}
    found = defaultdict(list)
    for site in sites:
        values = [v for v, _, _ in site.guns]
        if (site.name, site.chassis, site.turret) in heads and len(values) > 1:
            hit = [k for k in wanted if k[:3] == (site.name, site.chassis, site.turret) and k[3] in values]
            if hit:
                raise PreconditionError("%s: its block at line %d names %s %d times"
                                        % (_key_text(rel, hit[0]), site.line, MAIN_SLOT, len(values)))
        if len(values) == 1:
            found[(site.name, site.chassis, site.turret, values[0])].append(site)
    for key, rs in wanted.items():
        if len(found[key]) != len(rs):
            raise PreconditionError("%s: %d rename(s) but %d block(s) with that key"
                                    % (_key_text(rel, key), len(rs), len(found[key])))
    plain = {c.gun for c in gplan.copies}
    edits = []
    for key, rs in wanted.items():
        for site, r in zip(found[key], rs):
            _, start, end = site.guns[0]
            edits.append((start, end, r.new))
            if ai:
                edits += _allowed_edits(text, site, r, gplan, plain)
    return _apply(text, edits)
