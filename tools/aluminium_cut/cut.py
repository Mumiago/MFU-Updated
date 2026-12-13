import io
import json
import os
import re
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(os.path.dirname(HERE))
MANIFEST = os.path.join(HERE, "manifest.json")
KEEP = Fraction(95, 100)

TOKEN = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|[{}]|[<>]=|!=|[=<>]|[^\s{}=<>#"!]+')
NUMBER = re.compile(r"\d+(\.\d+)?$")
TOOLTIPS = {
    "localisation/english/focus_l_english.yml": {
        "HOL_increase_colonial_resource_extraction_tt": ("§G40§! §YAluminium§!", "§G38§! §YAluminium§!"),
        "HOL_increase_suriname_bauxite_tt": ("§G40§! §YAluminium§!", "§G38§! §YAluminium§!"),
    },
}


def load(path):
    with io.open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8", "cp1252"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            pass
    raise SystemExit("cannot decode " + path)


def save(path, text, enc):
    with io.open(path, "wb") as f:
        f.write(text.encode(enc))


def grants(rel, text):
    toks = [(m.group(0), m.start()) for m in TOKEN.finditer(text) if not m.group(0).startswith("#")]
    found = []
    stack = [{"key": "", "pairs": {}}]
    i = 0
    while i < len(toks):
        tok = toks[i][0]
        if tok == "}":
            block = stack.pop() if len(stack) > 1 else None
            if block and block["key"] == "add_resource":
                kind = block["pairs"].get("type")
                amount = block["pairs"].get("amount")
                if kind and amount and kind[0].startswith("alumin"):
                    found.append(("add_resource", amount))
            i += 1
            continue
        if i + 2 < len(toks) and toks[i + 1][0] == "=":
            key = tok.lower()
            value, pos = toks[i + 2]
            if value == "{":
                stack.append({"key": key, "pairs": {}})
            else:
                stack[-1]["pairs"][key] = (value, pos)
                if key == "aluminium" and stack[-1]["key"] == "resources" and rel.startswith("history/states/"):
                    found.append(("state_start", (value, pos)))
            i += 3
            continue
        if tok == "{":
            stack.append({"key": "", "pairs": {}})
        i += 1
    return found


def reduced(value):
    exact = Fraction(value) * KEEP
    new = -(-exact.numerator // exact.denominator)
    if "." in value:
        return "%d.%s" % (new, "0" * len(value.split(".")[1]))
    return str(new)


def script_files():
    for base in ("common", "events", "history"):
        for d, _, names in os.walk(os.path.join(MOD, base)):
            for name in sorted(names):
                if name.lower().endswith(".txt"):
                    full = os.path.join(d, name)
                    yield os.path.relpath(full, MOD).replace("\\", "/"), full


def plan():
    rows, pending = [], []
    for rel, full in script_files():
        text, enc = load(full)
        if "alumin" not in text:
            continue
        edits = []
        for kind, (value, pos) in grants(rel, text):
            if not NUMBER.match(value):
                continue
            new = reduced(value)
            line = text.count("\n", 0, pos) + 1
            rows.append({"file": rel, "line": line, "kind": kind, "old": value, "new": new})
            if float(new) != float(value):
                edits.append((pos, value, new))
        if edits:
            for pos, old, new in sorted(edits, reverse=True):
                if text[pos:pos + len(old)] != old:
                    raise SystemExit("position mismatch in " + rel)
                text = text[:pos] + new + text[pos + len(old):]
            pending.append((full, text, enc))
    for rel, keys in TOOLTIPS.items():
        full = os.path.join(MOD, rel)
        text, enc = load(full)
        lines = text.split("\n")
        for key, (old, new) in keys.items():
            hits = [n for n, l in enumerate(lines) if l.lstrip().startswith(key + ":")]
            if len(hits) != 1 or lines[hits[0]].count(old) != 1:
                raise SystemExit("tooltip not as expected: " + key)
            lines[hits[0]] = lines[hits[0]].replace(old, new)
            rows.append({"file": rel, "line": hits[0] + 1, "kind": "tooltip", "old": old, "new": new})
        pending.append((full, "\n".join(lines), enc))
    return rows, pending


def main():
    apply = "--apply" in sys.argv
    if apply and os.path.exists(MANIFEST):
        raise SystemExit("manifest.json exists: the cut is already applied, running again would cut twice")
    rows, pending = plan()
    for kind in ("state_start", "add_resource"):
        group = [r for r in rows if r["kind"] == kind]
        changed = [r for r in group if float(r["old"]) != float(r["new"])]
        before = sum(float(r["old"]) for r in group)
        after = sum(float(r["new"]) for r in group)
        print("%s entries=%d changed=%d total %g -> %g (%.2f%%)"
              % (kind, len(group), len(changed), before, after, 100 * (after - before) / before))
    print("files to write:", len(pending))
    if apply:
        for full, text, enc in pending:
            save(full, text, enc)
        with io.open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
            json.dump([r for r in rows if r["old"] != r["new"]], f, indent=1, ensure_ascii=False)
        print("applied")


main()
