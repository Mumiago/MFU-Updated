"""Give every tank, tank-module and tank-gun research bonus its ahead-of-time cut.

An `add_tech_bonus` block whose targets are all tank techs gets `ahead_reduction = 1.6 * bonus` years: a 100%
bonus cuts 1.6 years, a 75% bonus 1.2 years. An existing `ahead_reduction` is overwritten. A bonus of 5 (500%)
or more already finishes the research at once and is left alone (the mod holds 9.99, 100 and 100). A block that
also targets other techs is left alone. From the mod root:

    python tools/tank_bonus_cut/bonus_cut.py                         # count the edits still to make
    python tools/tank_bonus_cut/bonus_cut.py --apply --manifest M    # make them; M keeps the old bytes
    python tools/tank_bonus_cut/bonus_cut.py --revert --manifest M   # put the old bytes back

Only the `ahead_reduction` line changes; every other byte and the line ends stay as they are.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

CUT_PER_BONUS = Decimal("1.6")
MAX_BONUS = Decimal("5")
TANK_CATEGORIES = {"armor", "tank_upgrade", "cat_light_armor", "cat_medium_armor", "cat_heavy_armor"}
SKIP_DIRS = {
    "tools", "docs", ".git", ".superpowers", "gfx", "localisation", "interface", "map", "music", "sound",
}
TMP_SUFFIX = ".bctmp"
ROOT = Path(__file__).resolve().parents[2]
TOKEN = re.compile(rb'[ \t\r\n]+|#[^\n]*|"[^"]*"?|[{}=<>]|[^ \t\r\n#{}=<>"]+')
SPACE_OR_COMMENT = {0x20, 0x09, 0x0D, 0x0A, 0x23}


class PlanError(Exception):
    pass


class ManifestExists(PlanError):
    pass


@dataclass
class Block:
    start: int
    end: int
    pairs: dict


@dataclass
class Replacement:
    start: int
    end: int
    text: bytes


@dataclass
class FilePlan:
    name: str
    data: bytes
    replacements: list
    targets: dict


@dataclass
class Plan:
    files: list
    counts: dict


def tokens(data: bytes) -> list:
    """The words, braces and signs of the file as (bytes, start, end); blanks and comments are left out."""
    return [(m.group(), *m.span()) for m in TOKEN.finditer(data) if m.group()[0] not in SPACE_OR_COMMENT]


def text_of(token: bytes) -> str:
    return token.decode("utf-8", "replace").strip('"')


def find_blocks(data: bytes) -> list:
    """Every `add_tech_bonus = { ... }` block, with its depth-1 `key = value` pairs as {key: [(text, span)]}."""
    toks = tokens(data)
    found = []
    i = 0
    while i + 2 < len(toks):
        if toks[i][0] == b"add_tech_bonus" and toks[i + 1][0] == b"=" and toks[i + 2][0] == b"{":
            depth = 0
            j = i + 2
            while j < len(toks):
                if toks[j][0] == b"{":
                    depth += 1
                elif toks[j][0] == b"}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            else:
                raise PlanError(f"unclosed add_tech_bonus block at byte {toks[i][1]}")
            pairs = {}
            k = i + 3
            depth = 0
            while k < j:
                word = toks[k][0]
                if word == b"{":
                    depth += 1
                elif word == b"}":
                    depth -= 1
                elif depth == 0 and k + 2 < j + 1 and toks[k + 1][0] == b"=" and toks[k + 2][0] not in (b"{", b"}"):
                    pairs.setdefault(text_of(word), []).append((text_of(toks[k + 2][0]), (toks[k + 2][1], toks[k + 2][2])))
                    k += 3
                    continue
                k += 1
            found.append(Block(toks[i][1], toks[j][2], pairs))
            i = j + 1
        else:
            i += 1
    return found


def tank_tech_names(tech_dir: Path) -> set:
    """The names of all techs in `common/technologies` whose `categories` hold a tank category."""
    names = set()
    for path in sorted(tech_dir.glob("*.txt")):
        toks = tokens(path.read_bytes())
        i = 0
        while i + 2 < len(toks) and not (toks[i][0] == b"technologies" and toks[i + 1][0] == b"="):
            i += 1
        i += 3
        depth = 1
        name = None
        entry_depth = None
        while i < len(toks) and depth > 0:
            word = toks[i][0]
            if word == b"{":
                depth += 1
            elif word == b"}":
                depth -= 1
            elif depth == 1 and i + 2 < len(toks) and toks[i + 1][0] == b"=" and toks[i + 2][0] == b"{":
                name = text_of(word)
                entry_depth = 1
            elif depth == 2 and word == b"categories" and i + 2 < len(toks) and toks[i + 1][0] == b"=" and toks[i + 2][0] == b"{":
                j = i + 3
                while j < len(toks) and toks[j][0] != b"}":
                    if text_of(toks[j][0]) in TANK_CATEGORIES and name:
                        names.add(name)
                    j += 1
            i += 1
    return names


def classify(pairs: dict, tank_techs: set) -> str:
    """`tank` when every target is a tank category or tank tech, `mixed` when only some are, else `other`."""
    flags = [text in TANK_CATEGORIES for text, _ in pairs.get("category", [])]
    flags += [text in tank_techs for text, _ in pairs.get("technology", [])]
    if flags and all(flags):
        return "tank"
    return "mixed" if any(flags) else "other"


def number(text: str) -> Decimal | None:
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def cut_text(bonus: Decimal) -> str:
    """`1.6 * bonus` rounded to two places, without trailing zeros: 0.75 gives 1.2, 1.25 gives 2."""
    text = format((bonus * CUT_PER_BONUS).quantize(Decimal("0.01")), "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def line_end_bytes(data: bytes, at: int) -> bytes:
    """The line end used near `at`: the one of its own line, else the first one in the file, else LF."""
    end = data.find(b"\n", at)
    if end == -1:
        end = data.find(b"\n")
    if end == -1:
        return b"\n"
    return b"\r\n" if end > 0 and data[end - 1:end] == b"\r" else b"\n"


def insertion(data: bytes, block: Block, text: str) -> Replacement:
    """Where and what to insert so the block gets `ahead_reduction = text` on its own line after `bonus`."""
    start, end = block.pairs["bonus"][0][1]
    line_end = data.find(b"\n", end)
    line_end = len(data) if line_end == -1 else line_end
    rest_end = line_end - 1 if data[line_end - 1:line_end] == b"\r" else line_end
    rest = [t for t in tokens(data[end:rest_end])]
    line_start = data.rfind(b"\n", 0, start) + 1
    if rest:
        return Replacement(end, end, b" ahead_reduction = " + text.encode("ascii"))
    indent = re.match(rb"[ \t]*", data[line_start:start]).group()
    eol = line_end_bytes(data, start)
    return Replacement(rest_end, rest_end, eol + indent + b"ahead_reduction = " + text.encode("ascii"))


def walk(root: Path):
    for top in sorted(os.listdir(root)):
        path = root / top
        if path.is_dir() and top not in SKIP_DIRS:
            for dirpath, dirnames, filenames in os.walk(path):
                dirnames.sort()
                for name in sorted(filenames):
                    if name.endswith(".txt"):
                        yield Path(dirpath) / name
        elif path.is_file() and top.endswith(".txt"):
            yield path


def make_plan(root: Path) -> Plan:
    tank_techs = tank_tech_names(root / "common" / "technologies")
    counts = {"blocks": 0, "tank": 0, "mixed": 0, "other": 0, "huge": 0, "unusable": 0, "insert": 0, "overwrite": 0, "done": 0}
    files = []
    for path in walk(root):
        data = path.read_bytes()
        blocks = find_blocks(data)
        reps, targets = [], {}
        for index, block in enumerate(blocks):
            counts["blocks"] += 1
            kind = classify(block.pairs, tank_techs)
            counts[kind] += 1
            if kind != "tank":
                continue
            bonus_values = block.pairs.get("bonus", [])
            bonus = number(bonus_values[0][0]) if len(bonus_values) == 1 else None
            if bonus is None or bonus < 0:
                counts["unusable"] += 1
                continue
            if bonus >= MAX_BONUS:
                counts["huge"] += 1
                continue
            old = block.pairs.get("ahead_reduction", [])
            if len(old) > 1:
                raise PlanError(f"{path.relative_to(root)}: a block at byte {block.start} has {len(old)} ahead_reduction lines")
            target = cut_text(bonus)
            targets[index] = target
            if not old:
                reps.append(Replacement(*(lambda r: (r.start, r.end, r.text))(insertion(data, block, target))))
                counts["insert"] += 1
            elif number(old[0][0]) != Decimal(target):
                reps.append(Replacement(old[0][1][0], old[0][1][1], target.encode("ascii")))
                counts["overwrite"] += 1
            else:
                counts["done"] += 1
        if reps:
            files.append(FilePlan(path.relative_to(root).as_posix(), data, reps, targets))
    return Plan(files, counts)


def splice(data: bytes, reps: list) -> bytes:
    buf = bytearray(data)
    for rep in sorted(reps, key=lambda r: (r.start, r.end), reverse=True):
        buf[rep.start:rep.end] = rep.text
    return bytes(buf)


def build(file: FilePlan) -> bytes:
    """The new bytes of one file, read back and checked before anything is written."""
    reps = sorted(file.replacements, key=lambda r: (r.start, r.end))
    for prev, nxt in zip(reps, reps[1:]):
        if prev.end > nxt.start:
            raise PlanError(f"{file.name}: two edits overlap at byte {nxt.start}")
    new = splice(file.data, reps)
    moved, shift = [], 0
    for rep in reps:
        moved.append(Replacement(rep.start + shift, rep.start + shift + len(rep.text), file.data[rep.start:rep.end]))
        shift += len(rep.text) - (rep.end - rep.start)
    if splice(new, moved) != file.data:
        raise PlanError(f"{file.name}: putting the old bytes back does not give the old file")
    before, after = find_blocks(file.data), find_blocks(new)
    if len(before) != len(after):
        raise PlanError(f"{file.name}: the number of blocks changed")
    for index, (old_block, new_block) in enumerate(zip(before, after)):
        if index in file.targets:
            got = new_block.pairs.get("ahead_reduction", [])
            if len(got) != 1 or number(got[0][0]) != Decimal(file.targets[index]):
                raise PlanError(f"{file.name}: block {index} does not read back with ahead_reduction {file.targets[index]}")
            if new_block.pairs.get("bonus") and old_block.pairs["bonus"][0][0] != new_block.pairs["bonus"][0][0]:
                raise PlanError(f"{file.name}: block {index} changed its bonus")
        elif file.data[old_block.start:old_block.end] != new[new_block.start:new_block.end]:
            raise PlanError(f"{file.name}: block {index} changed but was not in the plan")
    return new


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_atomic(path: Path, data: bytes, expect: str) -> None:
    if sha256(path.read_bytes()) != expect:
        raise PlanError(f"{path.name}: changed since the plan was made")
    tmp = path.with_name(path.name + TMP_SUFFIX)
    if tmp.exists():
        raise PlanError(f"{tmp.name}: a leftover temporary file is in the way")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def apply_plan(root: Path, plan: Plan, manifest: Path) -> int:
    if manifest.exists():
        raise ManifestExists(f"{manifest}: already exists")
    built = {file.name: build(file) for file in plan.files}
    entries = {
        file.name: {
            "sha256_before": sha256(file.data),
            "sha256_after": sha256(built[file.name]),
            "old_bytes_b64": base64.b64encode(file.data).decode("ascii"),
        }
        for file in plan.files
    }
    manifest.write_text(json.dumps({"version": 1, "files": entries}, indent=1), encoding="utf-8")
    written = []
    try:
        for file in plan.files:
            write_atomic(root / file.name, built[file.name], entries[file.name]["sha256_before"])
            written.append(file)
    except BaseException:
        for file in written:
            try:
                (root / file.name).write_bytes(file.data)
            except OSError:
                pass
        raise
    return sum(len(f.replacements) for f in plan.files)


def revert(root: Path, manifest: Path) -> int:
    entries = json.loads(manifest.read_text(encoding="utf-8"))["files"]
    todo = []
    for name, entry in entries.items():
        old = base64.b64decode(entry["old_bytes_b64"])
        if sha256(old) != entry["sha256_before"]:
            raise PlanError(f"{manifest.name}: the old bytes of {name} do not match their hash")
        if name != Path(name).as_posix() or ".." in Path(name).parts or Path(name).is_absolute():
            raise PlanError(f"{manifest.name}: {name} is not a path inside the mod")
        current = sha256((root / name).read_bytes())
        if current == entry["sha256_after"]:
            todo.append((name, old))
        elif current != entry["sha256_before"]:
            raise PlanError(f"{name}: edited since the apply; nothing was reverted")
    for name, old in todo:
        (root / name).write_bytes(old)
    return len(todo)


def plural(count: int, word: str) -> str:
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description="Give tank, tank-module and tank-gun research bonuses their ahead-of-time cut.")
    parser.add_argument("--root", default=str(ROOT), help="the mod root (default: the mod that holds this tool)")
    parser.add_argument("--manifest", help="the file --apply creates and --revert reads")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="count the edits still to make (the default)")
    mode.add_argument("--apply", action="store_true", help="make the edits")
    mode.add_argument("--revert", action="store_true", help="put back the old bytes the manifest holds")
    args = parser.parse_args(argv)
    if (args.apply or args.revert) and not args.manifest:
        parser.error("--apply and --revert need --manifest")
    root = Path(args.root)
    try:
        if args.revert:
            print(f"reverted: {plural(revert(root, Path(args.manifest)), 'file')}")
            return 0
        plan = make_plan(root)
        c = plan.counts
        edits = c["insert"] + c["overwrite"]
        if args.apply:
            apply_plan(root, plan, Path(args.manifest))
            delta = sum(len(build(f)) - len(f.data) for f in plan.files)
            print(f"applied: {plural(edits, 'block')} in {plural(len(plan.files), 'file')}; bytes: {delta:+d}")
            return 0
        print(f"add_tech_bonus blocks: {c['blocks']}; tank: {c['tank']}; mixed (left alone): {c['mixed']}; other: {c['other']}")
        print(f"tank blocks left alone: {c['huge']} with a bonus of 5 or more, {c['unusable']} without a usable bonus; "
              f"already at target: {c['done']}")
        print(f"edits: {edits} ({c['insert']} to insert, {c['overwrite']} to overwrite) in {plural(len(plan.files), 'file')}")
        if edits == 0:
            print("all at target")
        return 0
    except (PlanError, OSError, ValueError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
