"""Bytes-safe text helpers for Paradox script files.

Text is read and written as UTF-8 with surrogateescape and no newline translation, so every byte
survives a round trip (BOM as \\ufeff, CRLF, a stray bare CR, a missing final EOL, odd bytes).
A line ends at "\\n"; a bare "\\r" is ordinary whitespace inside a line.

All brace and key reading goes through one scanner, _tokens: it reads `#` comments (to the end of
the line) and `"` strings (which may span lines; backslash escapes the next character) as whole
tokens, so braces, keys and `#` inside them are never seen.
"""
import re
from dataclasses import dataclass
from pathlib import Path


class PreconditionError(Exception):
    """Raised when a transform finds an already-changed or unexpected input."""


@dataclass(frozen=True)
class Block:
    """`name = { ... }`: start is the key's first character, open the `{`, end one past the matching `}`."""
    name: str
    start: int
    open: int
    end: int


_WS = " \t\r\n\f\v\ufeff"
_TOKEN = re.compile(
    r'(?P<ws>[%(ws)s]+)'
    r'|(?P<comment>#[^\n]*)'
    r'|(?P<str>"(?:\\.|[^"\\])*")'
    r'|(?P<badstr>")'
    r'|(?P<open>\{)'
    r'|(?P<close>\})'
    r'|(?P<op>[=<>!]+)'
    r'|(?P<word>[^%(ws)s#"{}=<>!]+)' % {"ws": _WS},
    re.S,
)


def read_text(path):
    return Path(path).read_bytes().decode("utf-8", "surrogateescape")


def write_text(path, text):
    Path(path).write_bytes(text.encode("utf-8", "surrogateescape"))


def line_start(text, offset):
    """Index of the first character of the line holding offset."""
    return text.rfind("\n", 0, offset) + 1


def line_end(text, offset):
    """Index after the EOL of the line holding offset (len(text) on a last line without EOL)."""
    i = text.find("\n", offset)
    return len(text) if i < 0 else i + 1


def indent_of(text, offset):
    """The spaces and tabs that start the line holding offset (a BOM at file start is not indent)."""
    i = line_start(text, offset)
    if i == 0 and text.startswith("\ufeff"):
        i = 1
    j = i
    while j < len(text) and text[j] in " \t":
        j += 1
    return text[i:j]


def line_no(text, pos):
    """1-based number of the line holding pos."""
    return text.count("\n", 0, pos) + 1


def refuse_present(text, names):
    """Raise when any of the names already stands in the text as a whole word (comments included)."""
    names = sorted(set(names), key=len, reverse=True)
    if not names:
        return
    m = re.search(r"(?<!\w)(%s)(?!\w)" % "|".join(map(re.escape, names)), text)
    if m:
        raise PreconditionError("%s is already in the file, at line %d" % (m.group(1), line_no(text, m.start())))


def detect_eol(text):
    """The file's EOL: "\\r\\n" unless bare "\\n" ends more lines. A text with no EOL counts as CRLF."""
    crlf = text.count("\r\n")
    return "\n" if text.count("\n") - crlf > crlf else "\r\n"


def _tokens(text, start, end):
    """(kind, start, stop) for each token in text[start:end], comments and whitespace left out."""
    for m in _TOKEN.finditer(text, start, end):
        kind = m.lastgroup
        if kind in ("ws", "comment"):
            continue
        if kind == "badstr":
            raise PreconditionError("unterminated string at line %d" % (text.count("\n", 0, m.start()) + 1))
        yield kind, m.start(), m.end()


def _begins_line(text, pos):
    i = line_start(text, pos)
    if i == 0 and text.startswith("\ufeff"):
        i = 1
    return not text[i:pos].strip(" \t")


def _key_before(text, a, b):
    """The key text when tokens a, b read `key =`, else None."""
    if a is None or b is None or a[0] not in ("word", "str") or b[0] != "op" or text[b[1]:b[2]] != "=":
        return None
    return text[a[1]:a[2]]


def _close_after(text, tokens, open_pos):
    """Consume tokens up to the `}` that matches the `{` at open_pos; return one past it."""
    depth = 1
    for kind, _, stop in tokens:
        if kind == "open":
            depth += 1
        elif kind == "close":
            depth -= 1
            if depth == 0:
                return stop
    raise PreconditionError("no closing brace for the block opened at line %d" % (text.count("\n", 0, open_pos) + 1))


def find_block(text, name, start=0, end=None):
    """First `name = {` in text[start:end], at any depth, whose key begins its line after indent.
    The block must close inside the range."""
    tokens = _tokens(text, start, len(text) if end is None else end)
    a = b = None
    for tok in tokens:
        if tok[0] == "open" and _key_before(text, a, b) == name and _begins_line(text, a[1]):
            return Block(name, a[1], tok[1], _close_after(text, tokens, tok[1]))
        a, b = b, tok
    return None


def all_blocks(text, start=0, end=None):
    """Direct children shaped `key = {` in text[start:end], wherever the key sits on its line.
    Stops at a `}` that closes the block holding start, so all_blocks(text, b.open + 1) lists b's children."""
    tokens = _tokens(text, start, len(text) if end is None else end)
    out = []
    depth = 0
    a = b = None
    for tok in tokens:
        kind = tok[0]
        if kind == "open":
            key = _key_before(text, a, b)
            if depth == 0 and key is not None:
                out.append(Block(key, a[1], tok[1], _close_after(text, tokens, tok[1])))
                a = b = None
                continue
            depth += 1
        elif kind == "close":
            depth -= 1
            if depth < 0:
                break
        a, b = b, tok
    return out


def _check_current(text, block):
    """Raise PreconditionError unless text still reads `name = {` at block.start..block.open and the
    `}` matching that `{` ends at block.end."""
    head = list(_tokens(text, block.start, block.open + 1))
    shape = [(kind, text[pos:stop]) for kind, pos, stop in head]
    if (shape not in ([("word", block.name), ("op", "="), ("open", "{")], [("str", block.name), ("op", "="), ("open", "{")])
            or head[0][1] != block.start or head[2][1] != block.open):
        raise PreconditionError("block %s is stale: its key, = and { are not at the stored offsets" % block.name)
    if _close_after(text, _tokens(text, block.open + 1, len(text)), block.open) != block.end:
        raise PreconditionError("block %s is stale: its closing brace is not at the stored offset" % block.name)


def _check_lines(lines):
    for line in lines:
        if "\n" in line or "\r" in line:
            raise ValueError("a line to insert holds a line break: %r" % (line,))


def insert_lines_after(text, offset, lines, indent):
    """Add each line, with indent and the file's EOL, after the line holding offset.
    On a last line without EOL the lines go after a new EOL, and the file still ends without one."""
    _check_lines(lines)
    if not lines:
        return text
    eol = detect_eol(text)
    pos = line_end(text, offset)
    if pos == len(text) and not text.endswith("\n"):
        return text + "".join(eol + indent + line for line in lines)
    return text[:pos] + "".join(indent + line + eol for line in lines) + text[pos:]


def insert_lines_before_close(text, block, lines, indent):
    """Add each line, with indent and the file's EOL, just before the line that holds the block's
    closing brace. That brace must be the first thing on its line (so an inline block is refused).
    The block must still match the text (key, `=`, `{` and matching `}` at its offsets), so a Block
    made before an earlier edit is refused."""
    _check_lines(lines)
    _check_current(text, block)
    close = block.end - 1
    pos = line_start(text, close)
    if text[pos:close].strip(" \t"):
        raise PreconditionError("closing brace of block %s is not the first thing on its line" % block.name)
    if not lines:
        return text
    eol = detect_eol(text)
    return text[:pos] + "".join(indent + line + eol for line in lines) + text[pos:]
