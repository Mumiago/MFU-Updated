"""Adam's package: secondaries banned on all variants + 1.5 removal fee on riveted/compact + exact per-chassis housing clones.
Checks what is left: design-company bonuses, conversion-speed bonus, and the effect of a bigger kept share (buffer)."""
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("THREAT_TGT", "anti_tank,artillery,rocket,anti_air,flame")
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import threat as TH  # noqa: E402

E, S = TH.E, TH.S
PKG = TH.CONFIGS["BAN_sec_all_variants_plus_fee1.5"]
SHARES = (0.35, 0.40, 0.50)
BONUS = [("none", 0.0, 0.0, 0.0), ("target +10% (FCM)", 0.0, 0.10, 0.0), ("target +22%", 0.0, 0.22, 0.0),
         ("old -5% (Alkett)", -0.05, 0.0, 0.0), ("old -8% (Vickers)", -0.08, 0.0, 0.0), ("old -13%", -0.13, 0.0, 0.0),
         ("conv. speed +0.05", 0.0, 0.0, 0.05), ("conv. speed +0.10", 0.0, 0.0, 0.10)]


def build(base, share):
    mods = TH.build(PKG, base)
    d = math.floor((E.FEE - share) * E.C_of(base) * 10 + 1e-9) / 10.0
    for vm in E.VARIANT_MODS:
        mods[vm]["ent"] = [(mn, mc, (-d if (mn is None and k < 0) else k)) for (mn, mc, k) in mods[vm]["ent"]]
    return mods


def job(args):
    base, share = args
    mods = build(base, share)
    out = {}
    for ra in TH.SRC:
        for rt in TH.TGT:
            if ra not in E.roles_of(base) or rt not in E.roles_of(base):
                continue
            p = S.Prep(mods, base, ra, rt)
            if not p.ok:
                continue
            p.tg = [(k, v) for k, v in p.tg if mods[v[0]]["cat"] in E.TURRETED_CATS and mods[v[1]]["cat"] in E.VARIANT_CATS and k[0] == "M"]
            if not p.tg:
                continue
            for name, ba, bt, xb in BONUS:
                r = S.maximise(p, ba, bt, xbonus=xb)
                if r is None:
                    continue
                if name not in out or r[0] > out[name][0]:
                    out[name] = (r[0], ra, rt)
    return base, share, out


if __name__ == "__main__":
    bases = TH.signatures()
    jobs = [(b, s) for s in SHARES for b in bases]
    jobs.sort(key=lambda j: -E.C_of(j[0]))
    res = {}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=6) as ex:
        for f in as_completed([ex.submit(job, j) for j in jobs]):
            base, share, out = f.result()
            res.setdefault(share, {})[base] = out
    for share in SHARES:
        print("=== kept share %.2f" % share)
        for name, *_ in BONUS:
            rows = [(o[name][0], b, o[name][2]) for b, o in res[share].items() if name in o]
            pos = sorted([r for r in rows if r[0] > 1e-9], reverse=True)
            worst = max(rows)
            print("  %-22s printing chassis %2d | worst %+.2f on %s (%s) | top: %s" % (
                name, len(pos), worst[0], worst[1], worst[2], [(round(m, 2), b.replace("_tank_chassis_", " "), rt) for m, b, rt in pos[:6]]))
    print("finished %.0fs" % (time.time() - t0))
