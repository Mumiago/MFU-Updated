"""Real-width gap scan with the hull split: same search as route_final.py, but on heavy and super-heavy hulls a hull cut is moved
into the engine, suspension and turret-slot parts (split_lib.py). Env: TC_DATASET, TC_FEE, TC_SPLIT ('heavy=7,super_heavy=14'),
TC_SHARES ('engine=0.3333,susp=0.3333,turret=0.3333'), TC_OUT. Cases: the six real company pairs.
python -B route_split.py [--one BASE] [BASE ...]
Fee layer (plan 2026-12-05): TC_LAYER=1, TC_LISTED_FEE, TC_AUDIT_FEE and TC_RUN=tables|identical|all."""
import ctypes
import json
import os
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("TC_DEFINES", "C:/Users/adamg/Documents/Paradox Interactive/Hearts of Iron IV/mod/MFU-Updated/common/defines/00_defines.lua")
if not os.environ.get("TC_DATASET"):
    raise SystemExit("TC_DATASET is not set")
sys.path.insert(0, HERE)
import split_lib as SL  # noqa: E402  (puts the calc folder on the path and imports eng)
import threat as TH  # noqa: E402
import search_dis as S  # noqa: E402
import special  # noqa: E402


def idle():
    """Lowest priority for this process (the owner may be playing)."""
    kernel = ctypes.windll.kernel32
    kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x40)


idle()
E = SL.E
LAYER = os.environ.get("TC_LAYER", "") not in ("", "0")
LISTED_FEE = float(os.environ.get("TC_LISTED_FEE", special.LISTED_FEE))
AUDIT_FEE = float(os.environ.get("TC_AUDIT_FEE", special.AUDIT_FEE))
RUN = os.environ.get("TC_RUN", "tables")
if RUN not in ("tables", "identical", "all"):
    raise SystemExit("TC_RUN must be tables, identical or all, not %r" % RUN)
if LAYER:
    special.require_special(E)
if os.environ.get("TC_FEE"):
    E.FEE = float(os.environ["TC_FEE"])
SPLIT = SL.parse_split(os.environ.get("TC_SPLIT", ""))
SHARES = SL.parse_shares(os.environ.get("TC_SHARES", ""))
LIGHT = SL.parse_split(os.environ.get("TC_LIGHT", ""))  # 'hull=2,turret=0.5,engine=1' -> light-tank change
CASES = [("SPR 65 pt: old -35% / new +30%", -0.35, 0.30), ("USA/CAN 48 pt: old -14% / new +34%", -0.14, 0.34),
         ("SOV 38 pt: old -27.5% / new +10%", -0.275, 0.10), ("FRA 32 pt: old -10% / new +22%", -0.10, 0.22),
         ("GER 31 pt: old -13% / new +18%", -0.13, 0.18), ("ENG 21 pt: old -11% / new +10%", -0.11, 0.10)]
OUT_JSON = os.environ.get("TC_OUT") or os.path.join(tempfile.gettempdir(), "route_split.json")


def changes(a, t):
    out = []
    for s in sorted(set(a["mods"]) | set(t["mods"])):
        o, n = a["mods"].get(s), t["mods"].get(s)
        if o != n:
            out.append("%s: %s -> %s" % (s.replace("_slot", ""), o, n))
    return out


def klass(base):
    for k in ("super_heavy", "heavy", "medium", "light", "amphibious", "modern"):
        if base.startswith(k):
            return k
    return base


SLOPING = float(os.environ.get("TC_SLOPING", "0") or 0)  # sloping removal fee (live since 2026-12-05: 100)


def parts_for(base):
    """One job's own part table: sloping fee, hull split, light change, then the fee layer when TC_LAYER is on."""
    M = E.base_mods()
    if SLOPING:
        for n in ("unsloped_armor", "rounded_armor", "sloped_armor", "advanced_sloped_armor"):
            if n in M:
                M[n]["dis"] = SLOPING
    delta = SL.klass_delta(base, SPLIT)
    if delta:
        SL.apply_split(M, base, delta, SHARES)
    if LIGHT and SL.is_light(base):
        SL.apply_light(M, base, LIGHT)
    if LAYER:
        M = special.model(M, LISTED_FEE, AUDIT_FEE)
    return M


def record(M, a, t, bound, ex):
    return {"exact": ex, "bound": bound, "changes": changes(a, t), "new_ic": E.new_ic(M, t), "new_old": E.new_ic(M, a),
            "source": dict(a["mods"]), "target": dict(t["mods"]), "ups_source": dict(a["ups"]), "ups_target": dict(t["ups"]),
            "refit": E.new_ic(M, t) - E.new_ic(M, a) - ex}


def job_layer(base):
    """One hull shape on the fee-layer model: per case and kind the best pair over every role pair, plus the loose and under runs."""
    M = parts_for(base)
    kinds = {"tables": ("floor", "changed"), "identical": ("floor",), "all": ("all",)}[RUN]
    out, loose, under, unfilled = {}, [], [], []
    for ra in E.roles_of(base):
        for rt in E.roles_of(base):
            for kind in kinds:
                opts = {"floor": {"identical_specials": True}, "changed": {"changed_only": True}, "all": {}}[kind]
                p = S.Prep(M, base, ra, rt, none_in_targets=True, **opts)
                if not p.ok:
                    continue
                for name, ba, bt in CASES:
                    r = S.maximise(p, ba, bt, xbonus=0.0)
                    if r is None:
                        continue
                    bound, a, t = r
                    ex = E.margin(M, a, t, xbonus=0.0)
                    try:
                        ex_off = E.margin(M, a, S.refill_target(p, t, False), xbonus=0.0)
                    except LookupError as exc:
                        ex_off = None
                        unfilled.append([name, kind, ra + ">" + rt, str(exc)])
                    if ex - bound > 1e-6:
                        under.append([name, kind, ra + ">" + rt, bound, ex])
                    if bound - ex > 1e-6:
                        loose.append([name, kind, ra + ">" + rt, bound, ex])
                    o = out.setdefault(name, {}).setdefault(kind, {"exact": -1e9, "bound_max": -1e9})
                    if ex > o["exact"]:
                        o.update(record(M, a, t, bound, ex), pair=ra + ">" + rt, exact_off=ex_off)
                    o["bound_max"] = max(o["bound_max"], bound)
    return base, out, {"loose": loose, "under": under, "unfilled": unfilled}


def job(base):
    if LAYER:
        return job_layer(base)
    M = parts_for(base)
    out, mism = {}, 0
    for ra in E.roles_of(base):
        for rt in E.roles_of(base):
            p = S.Prep(M, base, ra, rt, none_in_targets=False)
            if not p.ok:
                continue
            for name, ba, bt in CASES:
                r = S.maximise(p, ba, bt, xbonus=0.0)
                if r is None:
                    continue
                bound, a, t = r
                ex = E.margin(M, a, t, xbonus=0.0)
                if abs(ex - bound) > 1e-6:
                    mism += 1
                o = out.setdefault(name, {"exact": -1e9})
                if ex > o["exact"]:
                    o.update(exact=ex, pair=ra + ">" + rt, changes=changes(a, t), new_ic=E.new_ic(M, t), new_old=E.new_ic(M, a))
    return base, out, mism


def report(res):
    for name, *_ in CASES:
        rows = sorted(((o[name]["exact"], b, o[name]) for b, o in res.items() if name in o), key=lambda r: -r[0])
        pos = [r for r in rows if r[0] > 1e-9]
        worst = {}
        for ex, b, o in rows:
            k = klass(b)
            if k not in worst:
                worst[k] = (round(ex, 2), o["pair"])
        print("== %-30s gain on %2d of %d hull shapes | best per class %s" % (name, len(pos), len(rows), worst))
        for ex, b, o in rows[:3]:
            print("     %+7.2f IC (%4.1f%% of new %.2f) %-30s %-24s %s" % (
                ex, 100 * ex / o["new_ic"] if o["new_ic"] else 0, o["new_ic"], b, o["pair"], "; ".join(o["changes"])[:150]))


def write_json(res, mism, issues):
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump({"res": res, "cases": CASES, "fee": E.FEE, "split": SPLIT, "shares": SHARES, "mismatches": mism,
                   "layer": LAYER, "run": RUN, "listed_fee": LISTED_FEE, "audit_fee": AUDIT_FEE, "issues": issues}, fh, indent=1, default=str)


if __name__ == "__main__":
    print("FEE", E.FEE, "SPLIT", SPLIT, "SHARES", SHARES, "dataset", os.environ["TC_DATASET"], flush=True)
    if LAYER:
        print("LAYER on: run %s, listed fee %s, audit fee %s" % (RUN, LISTED_FEE, AUDIT_FEE), flush=True)
    args = sys.argv[1:]
    if args and args[0] == "--one":
        t0 = time.time()
        b, o, mm = job(args[1])
        print("one job %.0fs mismatches %s" % (time.time() - t0, mm))
        if LAYER:
            write_json({b: o}, 0, {b: mm})
        else:
            report({b: o})
        sys.exit()
    if args and args[0] == "--class":
        args = [b for b in TH.signatures() if klass(b) == args[1]]
        print("class shapes:", len(args), args, flush=True)
    bases = [b for b in TH.signatures() if not args or b in args]
    res, mism, issues = {}, 0, {}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=2, initializer=idle) as ex:
        futs = [ex.submit(job, b) for b in sorted(bases, key=lambda b: -E.C_of(b))]
        for i, f in enumerate(as_completed(futs)):
            b, o, mm = f.result()
            res[b] = o
            if LAYER:
                issues[b] = mm
            else:
                mism += mm
            print("done %d/%d %.0fs %s" % (i + 1, len(futs), time.time() - t0, b), flush=True)
    write_json(res, mism, issues)
    if LAYER:
        print("loose runs %d, under runs %d, unfilled %d" % tuple(sum(len(v[k]) for v in issues.values()) for k in ("loose", "under", "unfilled")))
    else:
        print("search/price mismatches:", mism)
        report(res)
    print("finished %.0fs" % (time.time() - t0))
