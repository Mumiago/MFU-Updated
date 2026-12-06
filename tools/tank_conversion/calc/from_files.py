"""From-files calculator (spec 9.2, 12.9 and 13.2.7): the study numbers read straight from a dataset built from the
changed files, with no discount model (E.base_mods()). The housing clones, their discount lines, the bans, the fee and
the gun copies are whatever the files say.
Usage: from_files.py --ds <dataset json> --json
Output keys:
  shares        13 pairs [label, percent]: refit price as a percent of the new variant, chapter-11 order. Each
                sample's turret is the variant of its part that the sample's chassis offers (the chassis' own clone).
  worst         one row [margin, chassis, target_role] per chassis signature (threat.signatures): the largest margin
                of a turreted -> casemate/open-top refit over the source roles plain and anti_air, the five variant
                target roles and upgrade caps 20 and 0, with no bonus (the loop of pkg.job).
  new_build_ic  label -> new-build IC of the 13 variants.
  classes       GUNONLY, STACK and HOUSING -> [margin, chassis, source_role, target_role]: the largest margin of that
                refit class (gunscan.classify) over every chassis signature and role pair, at upgrade cap 20 with no
                bonus (the search of gunscan.job); null when the class has no pair.
"""
import argparse
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

TARGET_ROLES = ("anti_tank", "artillery", "rocket", "anti_air", "flame")
CLASSES = ("GUNONLY", "STACK", "HOUSING")
WORST_CAPS = (20, 0)
CLASS_CAP = 20
TURRET_SLOT = "turret_type_slot"
WORKERS = 6

os.environ["THREAT_TGT"] = ",".join(TARGET_ROLES)     # threat reads it once, at import


def _search():
    """threat and gunscan (with eng and search), imported once TC_DATASET is set."""
    import threat as TH     # noqa: E402
    import gunscan as G     # noqa: E402
    assert tuple(TH.TGT) == TARGET_ROLES, "threat searches %s, not the five variant roles" % (TH.TGT,)
    return TH, G


def own_turret(E, mods, base, part):
    """The variant of housing part `part` that chassis `base` offers: the part itself or a `<part>_p<tenths>` clone
    whose category the chassis' turret slot lists. Exactly one must exist."""
    allowed = set(E.CH[base]["slots"].get(TURRET_SLOT, {}).get("allowed", []))
    pattern = re.compile(re.escape(part) + r"(?:_p\d+)?")
    found = sorted(n for n, m in mods.items() if pattern.fullmatch(n) and m["cat"] in allowed)
    if len(found) != 1:
        raise SystemExit("chassis %s offers %d variants of %s: %s" % (base, len(found), part, found))
    return found[0]


def samples(E, SM, mods):
    """(shares, new_build_ic) of the 13 samples."""
    shares, new_build = [], {}
    for label, chassis, name, role, turret, gun in SM.PAIRS:
        old = SM.donor_of(chassis, name)
        new, _dropped = SM.variant_of(old, role, own_turret(E, mods, old["base"], turret), gun)
        bad = E.problems(mods, new)
        if bad:
            raise SystemExit("sample %s is not a legal design: %s" % (label, bad))
        price = E.new_ic(mods, new)
        shares.append([label, 100.0 * E.conv(mods, old, new) / price])
        new_build[label] = price
    return shares, new_build


def _top(E, S, mods, p, caps, row):
    """[margin] + row for the largest E.margin of prep p over the upgrade caps; None when no design pair is legal."""
    best = None
    for cap in caps:
        r = S.maximise(p, 0.0, 0.0, xbonus=0.0, upg_cap=cap)
        if r is None:
            continue
        m = E.margin(mods, r[1], r[2])
        if best is None or m > best[0]:
            best = [m] + row
    return best


def _higher(a, b):
    return b if a is None or (b is not None and b[0] > a[0]) else a


def job(base):
    """(worst row or None, {class: row or None}) for one chassis signature. One Prep per role pair serves the worst
    search and the three classes."""
    import eng as E         # noqa: E402
    import search as S      # noqa: E402
    TH, G = _search()
    mods = E.base_mods()
    roles = E.roles_of(base)
    worst, classes = None, dict.fromkeys(CLASSES)
    for ra in G.ALL_ROLES:
        for rt in G.ALL_ROLES:
            if ra not in roles or rt not in roles:
                continue
            p = S.Prep(mods, base, ra, rt)
            if not p.ok:
                continue
            tg = p.tg
            if ra in TH.SRC and rt in TH.TGT:
                p.tg = [(k, v) for k, v in tg if mods[v[0]]["cat"] in E.TURRETED_CATS
                        and mods[v[1]]["cat"] in E.VARIANT_CATS and k[0] == "M"]
                if p.tg:
                    worst = _higher(worst, _top(E, S, mods, p, WORST_CAPS, [base, rt]))
            for which in CLASSES:
                p.tg = tg
                p.tg = G.classify(p, which)
                if p.tg:
                    classes[which] = _higher(classes[which], _top(E, S, mods, p, (CLASS_CAP,), [base, ra, rt]))
    return worst, classes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ds", required=True, help="dataset json")
    ap.add_argument("--json", action="store_true", help="print the result json on stdout")
    args = ap.parse_args()
    os.environ["TC_DATASET"] = os.path.abspath(args.ds)     # eng reads it once, at import; the workers inherit it
    TH, _G = _search()
    import samples as SM    # noqa: E402
    E = SM.E
    shares, new_build = samples(E, SM, E.base_mods())
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        results = list(ex.map(job, TH.signatures()))
    worst = [w for w, _ in results if w is not None]
    classes = {}
    for which in CLASSES:
        top = None
        for _, per in results:
            top = _higher(top, per[which])
        classes[which] = top
    result = {"shares": shares, "worst": worst, "new_build_ic": new_build, "classes": classes}
    if args.json:
        print(json.dumps(result))
    else:
        print("worst %s; classes %s" % (max(worst, key=lambda x: x[0]) if worst else None, classes))


if __name__ == "__main__":
    main()
