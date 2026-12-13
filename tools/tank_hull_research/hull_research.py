"""Put every tank hull in common/technologies back to its `start_year` of the pre-shift commit with
`research_cost` 3.85, or 1.925 for a light hull, and give the tank gun techs in Tank_modules.txt their new
`research_cost`. From the mod root:

    python tools/tank_hull_research/hull_research.py                          # count the edits still to make
    python tools/tank_hull_research/hull_research.py --apply --manifest M     # make them; M keeps the old bytes
    python tools/tank_hull_research/hull_research.py --revert --manifest M    # put the old bytes back

Only those numbers change; every other byte, the line ends and a missing final newline stay as they are.
--year-offset, --light-year-offset, --late-from and --keep-year pick the year rule (see make_plan).
--hull-cost, --light-hull-cost and --gun-costs pick other costs than the defaults.
--root (default: this mod), --git-root (default: --root) and --ref (default: the pre-shift commit) pick other trees.
"""
import argparse
import base64
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

PRE_SHIFT_REF = "9d358830714f311bf0fa631c44557c86e4638d36"
HULL_COST = "3.85"
LIGHT_HULL_COST = "1.925"
FILES = [
    "NSB_armor.txt", "NSB_BUL_armor.txt", "NSB_CAN_armor.txt", "NSB_FRA_armor.txt", "NSB_GER_armor.txt",
    "NSB_HUN_armor.txt", "NSB_ITA_armor.txt", "NSB_JAP_armor.txt", "NSB_POL_armor.txt", "NSB_ROM_armor.txt",
    "NSB_SLO_armor.txt", "NSB_SOV_armor.txt", "NSB_UK_armor.txt", "NSB_USA_armor.txt",
]
GUN_FILE = "Tank_modules.txt"
GUNS = {
    "automatic_gun": ("1", "1"), "automatic_gun2": ("1", "1"), "automatic_gun3": ("1", "1"),
    "automatic_gun4": ("1", "1"),
    "automatic_gun5": ("0.2", "1"),
    "rocket": ("0.6", "1"), "rocket2": ("0.6", "1"),
    "small_gun": ("1", "2"), "small_gun2": ("1", "2"), "small_gun3": ("1", "2"), "medium_gun2": ("1", "2"),
    "medium_gun3": ("1", "2"), "support_gun": ("1", "2"), "support_gun2": ("1", "2"), "support_gun3": ("1", "2"),
    "howizer": ("1", "2"), "howizer2": ("1", "2"), "siege_gun": ("1", "2"),
    "medium_gun4": ("1.2", "2"), "heavy_gun": ("1.2", "2"), "very_heavy_gun": ("1.2", "2"),
    "super_heavy_gun": ("1.2", "2"),
    "heavy_gun2": ("1.3", "2"), "very_heavy_gun2": ("1.3", "2"),
}
SHOWN_YEARS = {("NSB_SLO_armor.txt", "slo_1939_medium_tank_chassis"): 1938}
TMP_SUFFIX = ".hrtmp"
ROOT = Path(__file__).resolve().parents[2]

BOM = b"\xef\xbb\xbf"
NUMERIC = re.compile(rb"[0-9]+(\.[0-9]+)?")
TOKEN = re.compile(rb'[ \t\r\n]+|#[^\n]*|"[^"]*"?|[{}=<>]|[^ \t\r\n#{}=<>"]+')
KINDS = {0x7B: "{", 0x7D: "}", 0x3D: "=", 0x3C: "op", 0x3E: "op", 0x22: "str"}
SKIPPED = {0x20, 0x09, 0x0D, 0x0A, 0x23}


class PlanError(Exception):
    pass


class ParseError(PlanError):
    pass


class IncompleteHull(PlanError):
    pass


class IncompleteGun(PlanError):
    pass


class UnknownOriginalYear(PlanError):
    pass


class UnexpectedYearDelta(PlanError):
    pass


class AmbiguousHullName(PlanError):
    pass


class UnusedKeepYear(PlanError):
    pass


class UnexpectedGunCost(PlanError):
    pass


class ChangedSinceReview(PlanError):
    pass


class ManifestExists(PlanError):
    pass


@dataclass
class Tech:
    file: str
    name: str
    start_years: list[str]
    research_costs: list[str]
    year_span: tuple[int, int] | None
    cost_span: tuple[int, int] | None


@dataclass
class Edit:
    file: str
    name: str
    old_year: int | None
    new_year: int | None
    old_cost: str
    new_cost: str
    year_span: tuple[int, int] | None
    cost_span: tuple[int, int]


@dataclass
class Plan:
    edits: list[Edit]
    sha256: dict[str, str]
    data: dict[str, bytes]
    files: list[str]
    gun_file: str | None
    guns: dict[str, tuple[str, str]]


def tokenize(data: bytes) -> list[tuple[str, int, int]]:
    """Return (kind, start, end) for every token; whitespace and `#` comments are dropped, quoted text is one token."""
    toks = []
    pos = len(BOM) if data.startswith(BOM) else 0
    for m in TOKEN.finditer(data, pos):
        first = data[m.start()]
        if first in SKIPPED:
            continue
        toks.append((KINDS.get(first, "word"), m.start(), m.end()))
    return toks


def number_span(data: bytes, spans: list[tuple[int, int]]) -> tuple[int, int] | None:
    numeric = [s for s in spans if NUMERIC.fullmatch(data[s[0]:s[1]])]
    return numeric[0] if len(numeric) == 1 else None


def scan(data: bytes, file: str) -> list[tuple[Tech, bool]]:
    """One pass over the data. Return (tech, is_hull) for each depth-1 item of the top-level `technologies` block.

    The `technologies` body is depth 1, an item's key sits at depth 1 and its own keys at depth 2. Keys at depth 3
    and deeper never count as the item's own.
    """
    toks = tokenize(data)
    found = []
    depth = 0
    in_tech = False
    name = None
    block_key = None
    hull = False
    year_spans = []
    cost_spans = []
    i = 0
    n = len(toks)
    while i < n:
        kind, s, e = toks[i]
        if kind == "word" and depth <= 2 and i + 1 < n and toks[i + 1][0] == "=":
            key = data[s:e]
            opens = i + 2 < n and toks[i + 2][0] == "{"
            if opens:
                if depth == 0 and key == b"technologies":
                    in_tech = True
                elif depth == 1 and in_tech:
                    name = key.decode("latin-1")
                    block_key = None
                    hull = False
                    year_spans = []
                    cost_spans = []
                elif depth == 2 and name is not None:
                    block_key = key
                depth += 1
                i += 3
                continue
            if depth == 2 and name is not None and i + 2 < n and toks[i + 2][0] in ("word", "str"):
                span = (toks[i + 2][1], toks[i + 2][2])
                if key == b"start_year":
                    year_spans.append(span)
                elif key == b"research_cost":
                    cost_spans.append(span)
                i += 3
                continue
            i += 2
            continue
        if kind == "{":
            if depth == 2:
                block_key = None
            depth += 1
        elif kind == "}":
            depth -= 1
            if depth < 0:
                raise ParseError(f"{file}: unmatched '}}' at byte {s}")
            if depth == 2:
                block_key = None
            elif depth == 1 and name is not None:
                tech = Tech(
                    file, name,
                    [data[a:b].decode("latin-1") for a, b in year_spans],
                    [data[a:b].decode("latin-1") for a, b in cost_spans],
                    number_span(data, year_spans), number_span(data, cost_spans),
                )
                found.append((tech, hull))
                name = None
            elif depth == 0:
                in_tech = False
        elif kind == "word" and depth >= 3 and block_key == b"enable_equipments" and b"chassis" in data[s:e]:
            hull = True
        i += 1
    if depth != 0:
        raise ParseError(f"{file}: unbalanced braces, {depth} still open at the end of the data")
    return found


def find_hulls(data: bytes, file: str) -> list[Tech]:
    """The hulls: items whose `enable_equipments` block holds a word containing `chassis`, in file order."""
    return [tech for tech, hull in scan(data, file) if hull]


def find_techs(data: bytes, file: str, names: set[str]) -> list[Tech]:
    """The depth-1 items whose key is in `names`, in file order; a name absent from the data is absent here."""
    return [tech for tech, _ in scan(data, file) if tech.name in names]


def git_show(git_root: Path, ref: str, path: str) -> bytes:
    result = subprocess.run(["git", "-C", str(git_root), "show", f"{ref}:{path}"], capture_output=True, check=True)
    return result.stdout


def original_years(
    show: Callable[[str, str], bytes], files: list[str], ref: str = PRE_SHIFT_REF
) -> dict[tuple[str, str], int]:
    """Map (file, hull name) to the whole-number `start_year` the hull had at `ref`.

    A hull without exactly one numeric whole-number year in that file is left out of the result.
    """
    years = {}
    for file in files:
        data = show(ref, f"common/technologies/{file}")
        for hull in find_hulls(data, file):
            if hull.year_span is None:
                continue
            year = data[hull.year_span[0]:hull.year_span[1]]
            if year.isdigit():
                years[(file, hull.name)] = int(year)
    return years


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_light(name: str) -> bool:
    """True when `light` is one of the `_`-separated words of a hull name, such as `ger_1936_light_tank_chassis`."""
    return "light" in name.split("_")


NAME_YEAR = re.compile(r"(?<![^_])(19[0-9]{2})(?![^_])")


def name_year(name: str) -> int | None:
    """The year that is one `_`-separated word of a hull name, such as 1943 in `ger_1943_medium_tank_chassis`."""
    years = NAME_YEAR.findall(name)
    if len(years) > 1:
        raise AmbiguousHullName(f"{name}: more than one year word in the name")
    return int(years[0]) if years else None


def hull_cost(name: str) -> str:
    """The target `research_cost` of a hull: LIGHT_HULL_COST when `light` is one of the `_`-separated words of its
    name, else HULL_COST."""
    return LIGHT_HULL_COST if is_light(name) else HULL_COST


COST = re.compile(r"[0-9]+([.][0-9]+)?")


def check_cost(value: str, what: str) -> str:
    """`value` when it is one plain decimal number such as 2 or 1.5; else raise PlanError."""
    if not COST.fullmatch(value):
        raise PlanError(f"{what}: {value!r} is not a plain number such as 2 or 1.5")
    return value


def is_auto_gun(name: str) -> bool:
    """True for the automatic guns and the rockets, the guns that share one cost."""
    return name.startswith("automatic_gun") or name in ("rocket", "rocket2")


def gun_costs(auto: str, other: str, base: dict[str, tuple[str, str]] | None = None) -> dict[str, tuple[str, str]]:
    """The gun table with every target cost set to `auto` (automatic guns and rockets) or `other` (all other guns).
    A gun may sit at its cost in `base` (where the tree is now) or at the target."""
    base = GUNS if base is None else base
    return {name: (new, check_cost(auto if is_auto_gun(name) else other, "gun cost")) for name, (_, new) in base.items()}


def value_problems(where: str, key: str, values: list[str], span: tuple[int, int] | None, whole: bool = False):
    """Why a value is not exactly one plain number, as `file:name:reason` lines; empty when it is one."""
    if not values:
        return [f"{where}:no {key}"]
    if len(values) > 1:
        return [f"{where}:{len(values)} {key} entries, need exactly one"]
    if span is None:
        return [f"{where}:{key} = {values[0]} is not a number"]
    if whole and not (values[0].isdigit() and values[0] == str(int(values[0]))):
        return [f"{where}:{key} = {values[0]} is not a plain whole year"]
    return []


def make_plan(
    tech_dir: Path,
    originals: dict[tuple[str, str], int],
    files: list[str] | None = None,
    gun_file: str | None = None,
    guns: dict[str, tuple[str, str]] | None = None,
    year_offset: int = 0,
    light_year_offset: int | None = None,
    late_from: int | None = None,
    keep_years: tuple[tuple[str, int], ...] = (),
    hull_cost_target: str | None = None,
    light_cost_target: str | None = None,
) -> Plan:
    """Read each file once and list the edits that bring every hull and gun to its target; raise on anything odd.

    A hull's target `start_year` is its pre-shift year plus `year_offset` (0 undoes the shift, 1 keeps it); a light
    hull uses `light_year_offset` instead when that is given. With `late_from`, the year the offset counts from is
    the year in the hull's name (its pre-shift year when the name has none), and a hull from that year on gets offset 0.
    A hull with the word of a `keep_years` pair in its name and that year as its base year also gets offset 0.
    Every hull gets `research_cost` HULL_COST, and a light hull LIGHT_HULL_COST, unless `hull_cost_target` or
    `light_cost_target` names another plain number.
    """
    files = list(FILES if files is None else files)
    guns = dict(GUNS if guns is None else guns)
    gun_file = (GUN_FILE if gun_file is None else gun_file) if guns else None
    names = files + ([gun_file] if gun_file is not None else [])
    if len(set(names)) != len(names):
        raise PlanError(f"a file is named twice: {', '.join(names)}")
    data = {name: (tech_dir / name).read_bytes() for name in names}

    hulls = []
    problems = []
    for file in files:
        found = find_hulls(data[file], file)
        counts = Counter(hull.name for hull in found)
        for hull in found:
            where = f"{file}:{hull.name}"
            if counts[hull.name] > 1:
                problems.append(f"{where}:appears {counts[hull.name]} times in the file")
            problems += value_problems(where, "start_year", hull.start_years, hull.year_span, whole=True)
            problems += value_problems(where, "research_cost", hull.research_costs, hull.cost_span)
        hulls += found
    if problems:
        raise IncompleteHull("\n".join(dict.fromkeys(problems)))

    hull_target = check_cost(HULL_COST if hull_cost_target is None else hull_cost_target, "hull cost")
    light_target = check_cost(LIGHT_HULL_COST if light_cost_target is None else light_cost_target, "light hull cost")
    edits = []
    used_keep = set()
    for hull in hulls:
        where = f"{hull.file}:{hull.name}"
        if (hull.file, hull.name) not in originals:
            raise UnknownOriginalYear(f"{where}: no whole-number start_year found for it at the pre-shift commit")
        original = originals[(hull.file, hull.name)]
        year = int(hull.start_years[0])
        cost = hull.research_costs[0]
        target = light_target if is_light(hull.name) else hull_target
        offset = year_offset if light_year_offset is None or not is_light(hull.name) else light_year_offset
        base = original
        if late_from is not None:
            base = SHOWN_YEARS.get((hull.file, hull.name)) or name_year(hull.name) or original
            if abs(base - original) > 1:
                raise UnexpectedYearDelta(f"{where}: the year in its name, {base}, is more than one from the pre-shift {original}")
            if base >= late_from:
                offset = 0
        for pair in keep_years:
            if pair[0] in hull.name.split("_") and base == pair[1]:
                offset = 0
                used_keep.add(pair)
        target_year = base + offset
        if year not in (original, original + 1, target_year):
            raise UnexpectedYearDelta(
                f"{where}: start_year {year} is not the pre-shift {original}, one above, or the target {target_year}"
            )
        if year != target_year or cost != target:
            edits.append(Edit(hull.file, hull.name, year, target_year, cost, target, hull.year_span, hull.cost_span))

    unused = [f"{word}:{kept}" for word, kept in keep_years if (word, kept) not in used_keep]
    if unused:
        raise UnusedKeepYear(f"no hull matches --keep-year {', '.join(unused)}")

    if guns:
        found = find_techs(data[gun_file], gun_file, set(guns))
        counts = Counter(tech.name for tech in found)
        problems = []
        for name in guns:
            if counts[name] == 0:
                problems.append(f"{gun_file}:{name}:not found at depth 1")
            elif counts[name] > 1:
                problems.append(f"{gun_file}:{name}:appears {counts[name]} times at depth 1")
        for tech in found:
            if counts[tech.name] == 1:
                where = f"{gun_file}:{tech.name}"
                problems += value_problems(where, "research_cost", tech.research_costs, tech.cost_span)
        if problems:
            raise IncompleteGun("\n".join(problems))
        for tech in found:
            today, new = guns[tech.name]
            cost = tech.research_costs[0]
            if cost not in (today, new):
                raise UnexpectedGunCost(
                    f"{gun_file}:{tech.name}: research_cost {cost} is neither {today} (today) nor {new} (new)"
                )
            if cost != new:
                edits.append(Edit(gun_file, tech.name, None, None, cost, new, None, tech.cost_span))

    return Plan(edits, {name: sha256(raw) for name, raw in data.items()}, data, files, gun_file, guns)


def changes(edit: Edit) -> list[tuple[tuple[int, int], bytes, bytes]]:
    """(span, old text, new text) for each value of the edit that changes."""
    out = []
    if edit.year_span is not None and edit.old_year != edit.new_year:
        out.append((edit.year_span, str(edit.old_year).encode("ascii"), str(edit.new_year).encode("ascii")))
    if edit.old_cost != edit.new_cost:
        out.append((edit.cost_span, edit.old_cost.encode("ascii"), edit.new_cost.encode("ascii")))
    return out


def splice(data: bytes, replacements: list[tuple[tuple[int, int], bytes]]) -> bytes:
    """Put each text at its span, from the end toward the start, so the spans not yet edited keep their offsets."""
    buf = bytearray(data)
    for (start, end), value in sorted(replacements, key=lambda r: r[0], reverse=True):
        buf[start:end] = value
    return bytes(buf)


def build(name: str, old: bytes, edits: list[Edit], plan: Plan) -> bytes:
    """The new bytes of one file, read back and checked before anything is written."""
    reps = sorted(rep for edit in edits for rep in changes(edit))
    for (start, end), before, _ in reps:
        if old[start:end] != before:
            raise PlanError(f"{name}: bytes {start}-{end} hold {old[start:end]!r}, the plan expected {before!r}")
    for (prev, _, _), (nxt, _, _) in zip(reps, reps[1:]):
        if prev[1] > nxt[0]:
            raise PlanError(f"{name}: the edits at bytes {prev} and {nxt} overlap")
    new = splice(old, [(span, after) for span, _, after in reps])
    moved = []
    shift = 0
    for (start, end), before, after in reps:
        moved.append(((start + shift, start + shift + len(after)), before))
        shift += len(after) - (end - start)
    if splice(new, moved) != old:
        raise PlanError(f"{name}: putting the old values back does not give the old bytes")

    if name == plan.gun_file:
        found_before, found_after = (find_techs(raw, name, set(plan.guns)) for raw in (old, new))
    else:
        found_before, found_after = (find_hulls(raw, name) for raw in (old, new))
    if [t.name for t in found_before] != [t.name for t in found_after]:
        raise PlanError(f"{name}: the items found are not the same after the edit")
    by_name = {t.name: t for t in found_after}
    for edit in edits:
        tech = by_name.get(edit.name)
        if edit.old_year is None:
            ok = tech is not None and tech.cost_span is not None and tech.research_costs == [edit.new_cost]
        else:
            ok = (
                tech is not None and tech.year_span is not None and tech.cost_span is not None
                and tech.start_years == [str(edit.new_year)] and tech.research_costs == [edit.new_cost]
            )
        if not ok:
            raise PlanError(f"{name}:{edit.name}: the values read back after the edit are not the targets")
    return new


def write_atomic(path: Path, data: bytes, expect: str) -> None:
    """Write `<name>.hrtmp` beside the file, then move it over the file; the temp file never outlives a failure.

    Right before the move the file must still hash to `expect`; otherwise raise `ChangedSinceReview` and do not move.
    """
    tmp = path.with_name(path.name + TMP_SUFFIX)
    created = False
    try:
        with open(tmp, "xb") as handle:
            created = True
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if sha256(path.read_bytes()) != expect:
            raise ChangedSinceReview(f"{path.name}: changed since it was checked; it was not overwritten")
        os.replace(tmp, path)
    except BaseException:
        if created:
            try:
                tmp.unlink()
            except OSError:
                pass
        raise


def add_to_message(exc: BaseException, extra: str) -> None:
    if isinstance(exc, OSError) and exc.strerror is not None:
        exc.strerror = f"{exc.strerror} ({extra})"
    if extra not in str(exc):
        if len(exc.args) == 1 and isinstance(exc.args[0], str):
            exc.args = (f"{exc.args[0]}; {extra}",)
        else:
            exc.args = (*exc.args, extra)


def read_hash(path: Path) -> str | None:
    try:
        return sha256(path.read_bytes())
    except OSError:
        return None


def roll_back(
    tech_dir: Path, attempted: list[str], plan: Plan, after_hash: dict[str, str]
) -> tuple[list[str], list[str]]:
    """Restore each attempted file that holds exactly the bytes this run wrote.

    Return the files left alone because they hold bytes this run did not write, and the files that still hold this
    run's bytes (or could not be read) because their restore failed.
    """
    foreign = []
    stuck = []
    for name in reversed(attempted):
        path = tech_dir / name
        if read_hash(path) == after_hash[name]:
            try:
                write_atomic(path, plan.data[name], after_hash[name])
            except Exception:
                pass
        current = read_hash(path)
        if current == plan.sha256[name]:
            continue
        (stuck if current in (None, after_hash[name]) else foreign).append(name)
    return foreign, stuck


def apply_plan(tech_dir: Path, plan: Plan, manifest: Path) -> int:
    """Write the plan's edits and return the byte delta; any failure puts back what this run wrote.

    Each file's hash is checked again right before it is replaced; without file locks an edit after that can be lost.
    """
    if not plan.edits:
        return 0
    for name, digest in plan.sha256.items():
        if sha256(plan.data[name]) != digest:
            raise PlanError(f"{name}: the plan's bytes do not match the plan's sha256")
        if sha256((tech_dir / name).read_bytes()) != digest:
            raise ChangedSinceReview(f"{name}: changed since the plan was made; make a new plan")
    order = [n for n in (*plan.files, plan.gun_file) if n is not None and any(e.file == n for e in plan.edits)]
    stray = {e.file for e in plan.edits} - set(order)
    if stray:
        raise PlanError(f"edits for files outside the plan: {', '.join(sorted(stray))}")
    new_data = {name: build(name, plan.data[name], [e for e in plan.edits if e.file == name], plan) for name in order}
    after_hash = {name: sha256(new_data[name]) for name in order}
    record = {
        "tech_dir": str(tech_dir),
        "files": {
            name: {
                "sha256_before": plan.sha256[name],
                "sha256_after": after_hash[name],
                "old_bytes_b64": base64.b64encode(plan.data[name]).decode("ascii"),
            }
            for name in order
        },
    }

    manifest.parent.mkdir(parents=True, exist_ok=True)
    try:
        handle = open(manifest, "xb")
    except FileExistsError:
        raise ManifestExists(f"{manifest}: already exists; a manifest is never overwritten") from None
    attempted = []
    try:
        with handle:
            handle.write(json.dumps(record, indent=1).encode("ascii"))
            handle.flush()
            os.fsync(handle.fileno())
        for name in order:
            attempted.append(name)
            write_atomic(tech_dir / name, new_data[name], plan.sha256[name])
    except BaseException as exc:
        notes = []
        foreign, stuck = roll_back(tech_dir, attempted, plan, after_hash)
        if foreign:
            notes.append("rollback left these files alone, they do not hold their old bytes: " + ", ".join(foreign))
        if stuck:
            notes.append(
                "rollback could not restore these files, they may still hold this run's bytes: "
                + ", ".join(stuck) + f"; manifest kept at {manifest}; run --revert"
            )
        else:
            try:
                manifest.unlink()
            except OSError:
                notes.append(f"could not delete the manifest {manifest}")
        if notes:
            add_to_message(exc, "; ".join(notes))
        raise
    return sum(len(new_data[name]) - len(plan.data[name]) for name in order)


def revert(tech_dir: Path, manifest: Path) -> int:
    """Put back the old bytes of each file that holds the bytes the apply wrote; return how many were restored.

    Each file's hash is checked again right before it is restored; without file locks an edit after that can be lost.
    """
    raw = manifest.read_bytes()
    try:
        entries = {
            name: (
                base64.b64decode(entry["old_bytes_b64"], validate=True),
                entry["sha256_before"],
                entry["sha256_after"],
            )
            for name, entry in json.loads(raw)["files"].items()
        }
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise PlanError(f"{manifest}: not a manifest of this tool ({exc!r})") from None
    for name, (old, before, _) in entries.items():
        if name in ("", ".", "..") or Path(name).name != name:
            raise PlanError(f"{manifest}: {name!r} is not a plain file name")
        if sha256(old) != before:
            raise PlanError(f"{manifest}: the old bytes of {name} do not hash to its sha256_before")
    todo = []
    for name, (old, before, after) in entries.items():
        current = sha256((tech_dir / name).read_bytes())
        if current == after:
            todo.append((name, old, before, after))
        elif current != before:
            raise ChangedSinceReview(f"{name}: holds neither the bytes before nor the bytes after the apply")
    restored = 0
    for name, old, before, after in todo:
        path = tech_dir / name
        if sha256(path.read_bytes()) == before:
            continue
        write_atomic(path, old, after)
        restored += 1
    return restored


def keep_year(text: str) -> tuple[str, int]:
    word, _, year = text.partition(":")
    if not word or not (year.isascii() and year.isdigit()):
        raise argparse.ArgumentTypeError(f"{text!r} is not WORD:YEAR")
    return word, int(year)


def cost_arg(text: str) -> str:
    if not COST.fullmatch(text):
        raise argparse.ArgumentTypeError(f"{text!r} is not a plain number such as 2 or 1.5")
    return text


def gun_cost_pair(text: str) -> tuple[str, str]:
    auto, _, other = text.partition(":")
    return cost_arg(auto), cost_arg(other)


def plural(count: int, word: str) -> str:
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def main(
    argv: list[str],
    show: Callable[[str, str], bytes] | None = None,
    files: list[str] | None = None,
    gun_file: str | None = None,
    guns: dict[str, tuple[str, str]] | None = None,
) -> int:
    parser = argparse.ArgumentParser(description="Set the tank hull years and costs and the tank gun costs.")
    parser.add_argument("--root", default=str(ROOT), help="the mod root (default: the mod that holds this tool)")
    parser.add_argument("--git-root", help="the git checkout that holds --ref (default: --root)")
    parser.add_argument("--ref", default=PRE_SHIFT_REF, help="the commit that holds the hull years to restore")
    parser.add_argument("--manifest", help="the file --apply creates and --revert reads")
    parser.add_argument("--year-offset", type=int, choices=(0, 1), default=0,
                        help="0: hulls get their pre-shift years (the default); 1: one year later, the shifted years")
    parser.add_argument("--light-year-offset", type=int, choices=(0, 1), default=None,
                        help="the same for light hulls only (default: the value of --year-offset)")
    parser.add_argument("--late-from", type=int, default=None, metavar="YEAR",
                        help="count the offsets from the year in the hull name; hulls named YEAR or later get offset 0")
    parser.add_argument("--keep-year", type=keep_year, action="append", metavar="WORD:YEAR",
                        help="hulls with WORD in their name and base year YEAR get offset 0 (repeatable)")
    parser.add_argument("--hull-cost", type=cost_arg, default=None, metavar="COST",
                        help=f"research_cost of every hull that is not light (default: {HULL_COST})")
    parser.add_argument("--light-hull-cost", type=cost_arg, default=None, metavar="COST",
                        help=f"research_cost of every light hull (default: {LIGHT_HULL_COST})")
    parser.add_argument("--gun-costs", type=gun_cost_pair, default=None, metavar="AUTO:OTHER",
                        help="research_cost of the automatic guns and rockets, then of all other guns")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="count the edits still to make (the default)")
    mode.add_argument("--apply", action="store_true", help="make the edits")
    mode.add_argument("--revert", action="store_true", help="put back the old bytes the manifest holds")
    args = parser.parse_args(argv)
    if (args.apply or args.revert) and not args.manifest:
        parser.error("--apply and --revert need --manifest")
    if args.late_from is not None and not 1930 <= args.late_from <= 1950:
        parser.error("--late-from must be a year from 1930 to 1950")
    files = FILES if files is None else files
    gun_file = GUN_FILE if gun_file is None else gun_file
    guns = GUNS if guns is None else guns
    if args.gun_costs is not None:
        guns = gun_costs(*args.gun_costs, base=guns)
    if show is None:
        show = functools.partial(git_show, Path(args.git_root or args.root))
    tech_dir = Path(args.root) / "common" / "technologies"
    try:
        if args.revert:
            print(f"reverted: {plural(revert(tech_dir, Path(args.manifest)), 'file')}")
            return 0
        plan = make_plan(tech_dir, original_years(show, files, args.ref), files, gun_file, guns,
                         args.year_offset, args.light_year_offset, args.late_from, tuple(args.keep_year or ()),
                         args.hull_cost, args.light_hull_cost)
        hull_edits = [e for e in plan.edits if e.old_year is not None]
        years = sum(e.old_year != e.new_year for e in hull_edits)
        costs = sum(e.old_cost != e.new_cost for e in hull_edits)
        gun_edits = len(plan.edits) - len(hull_edits)
        if args.apply:
            delta = apply_plan(tech_dir, plan, Path(args.manifest))
            lines = plural(years + costs + gun_edits, "line")
            print(f"applied: {lines} in {plural(len({e.file for e in plan.edits}), 'file')}; bytes: {delta:+d}")
            return 0
        hulls = sum(len(find_hulls(plan.data[name], name)) for name in plan.files)
        gun_count = len(find_techs(plan.data[plan.gun_file], plan.gun_file, set(plan.guns))) if plan.gun_file else 0
        print(f"hulls: {hulls} in {plural(len(plan.files), 'file')}; "
              f"start_year edits: {years}; research_cost edits: {costs}")
        print(f"guns: {gun_count} in {plural(1 if plan.guns else 0, 'file')}; research_cost edits: {gun_edits}")
        if years == costs == gun_edits == 0:
            print("all at target")
        return 0
    except (PlanError, subprocess.CalledProcessError, OSError) as exc:
        message = str(exc)
        if isinstance(exc, subprocess.CalledProcessError) and exc.stderr:
            message += "\n" + exc.stderr.decode("utf-8", "replace").strip()
        print(message, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
