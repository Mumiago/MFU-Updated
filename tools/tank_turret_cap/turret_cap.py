"""Cap the improved three-man tank turret at the Medium High-Velocity Cannon.

The gun `tank_high_velocity_cannon_3` (Improved Medium High-Velocity Cannon) moves from the gun class
`tank_medium_main_armament` to the new class `tank_medium_main_armament_late`. Every gun list that names the old
class also gets the new one, except the list of `tank_medium_improved_three_man_tank_turret`. So every other turret
and hull keeps the gun, and the improved turret keeps the other medium guns, the Smoothbore among them.
A gun in RESTORED_GUNS (`medium_smoothbore_cannon`) stays in, or goes back to, the old class; an earlier run moved it.
From the mod root:

    python tools/tank_turret_cap/turret_cap.py                         # count the edits still to make
    python tools/tank_turret_cap/turret_cap.py --apply --manifest M    # make them; M keeps the old bytes
    python tools/tank_turret_cap/turret_cap.py --revert --manifest M   # put the old bytes back
    python tools/tank_turret_cap/turret_cap.py --remove --apply --manifest M   # take the cap away again, by words

--remove plans the opposite: it deletes the late class from every gun list and puts the moved guns back in the old
class, so all medium guns share one class again. It works by words, so it also works after other edits to the same files,
where --revert refuses. Only those words change; every other byte and the line ends stay as they are.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tank_bonus_cut"))
import bonus_cut as bc  # noqa: E402

OLD_CLASS = "tank_medium_main_armament"
NEW_CLASS = "tank_medium_main_armament_late"
MOVED_GUNS = ("tank_high_velocity_cannon_3",)
RESTORED_GUNS = ("medium_smoothbore_cannon",)
CAPPED_TURRET = "tank_medium_improved_three_man_tank_turret"
MODULE_FILE = "common/units/equipment/modules/00_tank_modules.txt"
FILES = [
    MODULE_FILE,
    "common/units/equipment/modules/zzz_oak_vickers_modules.txt",
    "common/units/equipment/tank_chassis.txt",
    "common/units/equipment/vanilla_chassis.txt",
]
ROOT = Path(__file__).resolve().parents[2]


def block_range(toks: list, name: str) -> tuple:
    """Token indexes (open, close) of the one block `name = { ... }`; raise unless there is exactly one."""
    found = []
    for i in range(len(toks) - 2):
        if toks[i][0] == name.encode() and toks[i + 1][0] == b"=" and toks[i + 2][0] == b"{":
            depth, j = 0, i + 2
            while j < len(toks):
                depth += (toks[j][0] == b"{") - (toks[j][0] == b"}")
                if depth == 0:
                    break
                j += 1
            else:
                raise bc.PlanError(f"{name}: the block is not closed")
            found.append((i + 2, j))
    if len(found) != 1:
        raise bc.PlanError(f"{name}: found {len(found)} blocks, expected 1")
    return found[0]


def gun_category(toks: list, gun: str) -> int:
    """Token index of the one `category = X` value inside the block of `gun`."""
    lo, hi = block_range(toks, gun)
    found = [i + 2 for i in range(lo, hi) if toks[i][0] == b"category" and toks[i + 1][0] == b"="]
    if len(found) != 1:
        raise bc.PlanError(f"{gun}: expected one category line, found {len(found)}")
    return found[0]


def insert_after(data: bytes, start: int, end: int, text: str) -> bc.Replacement:
    """Put `text` after the word at [start, end): on a new line of its own when the rest of the line is empty."""
    line_end = data.find(b"\n", end)
    line_end = len(data) if line_end == -1 else line_end
    rest_end = line_end - 1 if data[line_end - 1:line_end] == b"\r" else line_end
    if bc.tokens(data[end:rest_end]):
        return bc.Replacement(end, end, b" " + text.encode("ascii"))
    line_start = data.rfind(b"\n", 0, start) + 1
    indent = re.match(rb"[ \t]*", data[line_start:start]).group()
    return bc.Replacement(rest_end, rest_end, bc.line_end_bytes(data, start) + indent + text.encode("ascii"))


def make_plan(root: Path) -> bc.Plan:
    counts = {"lists": 0, "moved": 0, "restored": 0, "capped": 0, "done": 0}
    files = []
    for name in FILES:
        data = (root / name).read_bytes()
        toks = bc.tokens(data)
        skip = range(0)
        reps = []
        if name == MODULE_FILE:
            lo, hi = block_range(toks, CAPPED_TURRET)
            skip = range(lo, hi + 1)
            for guns, before, after, key in ((MOVED_GUNS, OLD_CLASS, NEW_CLASS, "moved"),
                                             (RESTORED_GUNS, NEW_CLASS, OLD_CLASS, "restored")):
                for gun in guns:
                    i = gun_category(toks, gun)
                    word, start, end = toks[i]
                    if word == before.encode():
                        reps.append(bc.Replacement(start, end, after.encode("ascii")))
                        counts[key] += 1
                    elif word == after.encode():
                        counts["done"] += 1
                    else:
                        raise bc.PlanError(f"{gun}: its category is {word.decode('ascii', 'replace')}, "
                                           f"expected {before} or {after}")
        for i, (word, start, end) in enumerate(toks):
            if word != OLD_CLASS.encode():
                continue
            if i + 1 < len(toks) and toks[i + 1][0] == b"=":
                continue
            if i >= 2 and toks[i - 1][0] == b"=" and toks[i - 2][0] == b"category":
                continue
            if i in skip:
                counts["capped"] += 1
            elif i + 1 < len(toks) and toks[i + 1][0] == NEW_CLASS.encode():
                counts["done"] += 1
            else:
                reps.append(insert_after(data, start, end, NEW_CLASS))
                counts["lists"] += 1
        if reps:
            files.append(bc.FilePlan(name, data, reps, {}))
    return bc.Plan(files, counts)


def remove_word(data: bytes, start: int, end: int) -> bc.Replacement:
    """The edit that takes the word at [start, end) out of a gun list, the inverse of insert_after: the word's own
    line break, indent and word when it stands alone on its line, else the blanks before it and the word."""
    line_start = data.rfind(b"\n", 0, start) + 1
    line_end = data.find(b"\n", end)
    line_end = len(data) if line_end == -1 else line_end
    before, after = data[line_start:start], data[end:line_end].rstrip(b"\r")
    if before.strip():
        return bc.Replacement(start - (len(before) - len(before.rstrip(b" \t"))), end, b"")
    if after.strip() or line_start == 0:
        raise bc.PlanError(f"{NEW_CLASS} at byte {start} starts its line and is followed by more text; not a list of ours")
    cut = line_start - 1
    if data[cut - 1:cut] == b"\r":
        cut -= 1
    return bc.Replacement(cut, end, b"")


def make_removal_plan(root: Path) -> bc.Plan:
    """The edits that take the late class away: every list word and every gun category that holds it."""
    counts = {"lists": 0, "moved": 0}
    files = []
    for name in FILES:
        data = (root / name).read_bytes()
        toks = bc.tokens(data)
        homes = {gun_category(toks, gun) for gun in MOVED_GUNS} if name == MODULE_FILE else set()
        reps = []
        for i, (word, start, end) in enumerate(toks):
            if word != NEW_CLASS.encode():
                continue
            if i in homes:
                reps.append(bc.Replacement(start, end, OLD_CLASS.encode("ascii")))
                counts["moved"] += 1
            elif i >= 2 and toks[i - 1][0] == b"=" and toks[i - 2][0] == b"category":
                raise bc.PlanError(f"{name}: a gun other than {', '.join(MOVED_GUNS)} has the category {NEW_CLASS}")
            elif i == 0 or toks[i - 1][0] != OLD_CLASS.encode():
                raise bc.PlanError(f"{name}: {NEW_CLASS} at byte {start} does not follow {OLD_CLASS}")
            else:
                reps.append(remove_word(data, start, end))
                counts["lists"] += 1
        if reps:
            files.append(bc.FilePlan(name, data, reps, {}))
    return bc.Plan(files, counts)


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(description="Cap the improved three-man tank turret at the Medium High-Velocity Cannon.")
    parser.add_argument("--root", default=str(ROOT), help="the mod root (default: the mod that holds this tool)")
    parser.add_argument("--manifest", help="the file --apply creates and --revert reads")
    parser.add_argument("--remove", action="store_true",
                        help="plan the opposite: take the late class away and put the moved guns back in the old class")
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
            print(f"reverted: {bc.plural(bc.revert(root, Path(args.manifest)), 'file')}")
            return 0
        plan = make_removal_plan(root) if args.remove else make_plan(root)
        c = plan.counts
        edits = c["lists"] + c["moved"] + c.get("restored", 0)
        if args.apply:
            bc.apply_plan(root, plan, Path(args.manifest))
            delta = sum(len(bc.build(f)) - len(f.data) for f in plan.files)
            print(f"applied: {bc.plural(edits, 'edit')} in {bc.plural(len(plan.files), 'file')}; bytes: {delta:+d}")
            return 0
        if args.remove:
            print(f"gun lists to shorten: {c['lists']}; guns to move back: {c['moved']}")
        else:
            print(f"gun lists to extend: {c['lists']}; guns to move: {c['moved']}; guns to restore: {c['restored']}; "
                  f"already done: {c['done']}; capped turret lists left alone: {c['capped']}")
        print(f"edits: {edits} in {bc.plural(len(plan.files), 'file')}")
        if edits == 0:
            print("all at target")
        return 0
    except (bc.PlanError, OSError, ValueError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
