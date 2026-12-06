"""Small parser for Paradox script. A block is a list of (key, op, value) tuples.
Bare list items are stored as (None, None, value)."""
import re

TOKEN_RE = re.compile(
    r'"(?:\\.|[^"\\])*"'      # quoted string
    r'|#[^\n]*'               # comment
    r'|<=|>=|!=|==|[{}=<>]'   # operators and braces
    r'|[^\s{}=<>#"!]+'        # bare word
)


def tokenize(text):
    return [t for t in TOKEN_RE.findall(text) if not t.startswith('#')]


def read_text(path):
    with open(path, 'rb') as f:
        raw = f.read()
    for enc in ('utf-8-sig', 'cp1252'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode('utf-8', 'replace')


def coerce(tok):
    if tok.startswith('"'):
        return tok[1:-1]
    try:
        if re.fullmatch(r'-?\d+', tok):
            return int(tok)
        if re.fullmatch(r'-?\d*\.\d+|-?\d+\.\d*', tok):
            return float(tok)
    except ValueError:
        pass
    return tok


def parse_tokens(toks):
    pos = 0
    n = len(toks)

    def block():
        nonlocal pos
        items = []
        while pos < n:
            t = toks[pos]
            if t == '}':
                pos += 1
                return items
            if t == '{':
                pos += 1
                items.append((None, None, block()))
                continue
            if pos + 1 < n and toks[pos + 1] in ('=', '<', '>', '<=', '>=', '!=', '=='):
                key = coerce(t)
                op = toks[pos + 1]
                pos += 2
                if pos >= n:
                    break
                v = toks[pos]
                if v == '{':
                    pos += 1
                    val = block()
                else:
                    pos += 1
                    val = coerce(v)
                    # constructs such as  rgb { 1 2 3 }
                    if pos < n and toks[pos] == '{' and v in ('rgb', 'hsv'):
                        pos += 1
                        val = block()
                items.append((key, op, val))
            else:
                items.append((None, None, coerce(t)))
                pos += 1
        return items

    out = []
    while pos < n:
        out.extend(block())
    return out


def parse_file(path):
    return parse_tokens(tokenize(read_text(path)))


# ---------- helpers ----------

def get(block, key, default=None):
    """Last value for key (engine behaviour for scalar keys is assumed to be last-wins)."""
    val = default
    for k, _, v in block:
        if k == key:
            val = v
    return val


def get_all(block, key):
    return [v for k, _, v in block if k == key]


def bare(block):
    return [v for k, _, v in block if k is None]


def pairs(block):
    """Block of scalar key=value into dict; repeated keys are listed."""
    d = {}
    for k, op, v in block:
        if k is None:
            continue
        if k in d:
            if not isinstance(d[k], list):
                d[k] = [d[k]]
            d[k].append(v)
        else:
            d[k] = v
    return d


def to_obj(block):
    """Generic conversion for dumping odd blocks."""
    if not isinstance(block, list):
        return block
    if all(k is None for k, _, _ in block):
        return [to_obj(v) for _, _, v in block]
    out = {}
    for k, op, v in block:
        key = '_' if k is None else str(k)
        val = to_obj(v)
        if op not in (None, '='):
            val = {'op': op, 'value': val}
        if key in out:
            if not (isinstance(out[key], dict) and '__multi__' in out[key]):
                out[key] = {'__multi__': [out[key]]}
            out[key]['__multi__'].append(val)
        else:
            out[key] = val
    return out
