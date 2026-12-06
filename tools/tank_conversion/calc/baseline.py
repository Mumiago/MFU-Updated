"""Baseline of today's numbers, taken before any change (spec 12.10).
Usage: baseline.py --ds <dataset json> [--out FILE] [--json]
Output keys:
  today_shares     13 pairs [label, percent]: conversion price as a percent of the new variant, chapter-11 order
  invalid_designs  sorted strings source|file|name|type of designs with problems
  new_build_ic     label -> new-build IC of the 13 variants
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ds", required=True, help="dataset json")
    ap.add_argument("--out", help="write the result json to this file")
    ap.add_argument("--json", action="store_true", help="print the result json on stdout")
    args = ap.parse_args()
    if not args.out and not args.json:
        ap.error("give --out FILE and/or --json")
    os.environ["TC_DATASET"] = os.path.abspath(args.ds)     # eng reads it once, at import
    import samples as SM    # noqa: E402
    E = SM.E
    today = SM.base_m
    shares, new_build = [], {}
    for label, chassis, name, role, turret, gun in SM.PAIRS:
        old = SM.donor_of(chassis, name)
        new, _dropped = SM.variant_of(old, role, turret, gun)
        bad = E.problems(today, new)
        if bad:
            raise SystemExit("sample %s is not a legal design: %s" % (label, bad))
        price = E.new_ic(today, new)
        shares.append([label, 100.0 * E.conv(today, old, new) / price])
        new_build[label] = price
    invalid = sorted("%s|%s|%s|%s" % (d["source"], d["file"], d["name"], d["type"])
                     for d in E.DS["designs"] if d["problems"])
    result = {"today_shares": shares, "invalid_designs": invalid, "new_build_ic": new_build}
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1)
    if args.json:
        print(json.dumps(result))
    else:
        print("baseline written: %s (%d shares, %d invalid designs)" % (args.out, len(shares), len(invalid)))


if __name__ == "__main__":
    main()
