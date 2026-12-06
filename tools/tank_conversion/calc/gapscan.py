"""Worst printing margin (turreted tank -> casemate/open-top variant) per chassis class under route-1 discounts (share 0.35),
with different handling of percentage-priced parts. Positive margin = printing. Static, own calculator (eng.py + search.py)."""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import eng as E      # noqa: E402
import search as S   # noqa: E402

BIG = ("amphibious_drive", "secondary_turret_hmg", "secondary_turret_hmg_small", "secondary_turret_hmg_big",
       "secondary_turret_small_cannon_small", "secondary_turret_small_cannon", "secondary_turret_small_cannon_big",
       "secondary_cannon_support_cannon_small", "secondary_cannon_support_cannon", "secondary_cannon_support_cannon_big")
SRC = ("plain", "anti_air")
TGT = ("anti_tank", "artillery", "rocket")

CONFIGS = {
    "A_now": {},                                         # files as they stand after the drive fix
    "B_norocketdrive": {"drive_rocket_forbid": True},    # drive also barred on assault guns
    "C_flat_big10": {"flat_names": BIG},                 # flat price only for the 10 biggest percentage parts
    "D_flat_big10_nodrive_rocket": {"flat_names": BIG, "drive_rocket_forbid": True},
    "E_full_flatten": {"flat": "full"},                  # first study's option C
    "F_flat_big10_riv_compact_fee": {"flat_names": BIG, "dismantle": ("tank_riveted_armor", "compact_design")},
    "G_flat_all_positives_only": {"flat_names": BIG + ("tank_petrol_electric_engine", "tank_cast_armor", "basket", "frontal_engine", "auto_loader", "auto_loader2")},
    "H_only_riv_compact_fee": {"dismantle": ("tank_riveted_armor", "compact_design")},
}


def build(cfg):
    mods = E.with_discounts(E.discounts(0.35), flat=cfg.get("flat"))
    if cfg.get("drive_rocket_forbid"):
        mods["amphibious_drive"]["forbid"] = set(mods["amphibious_drive"]["forbid"]) | {"rocket"}
    for name in cfg.get("flat_names", ()):
        mods[name]["ic"] = float(E.FLAT_POS[name])
        mods[name]["mu"] = 0.0
    for name in cfg.get("dismantle", ()):
        mods[name]["dis"] = 1.5
    return mods


def signatures():
    sig = {}
    for n in E.REACH:
        c = E.CH[n]
        key = json.dumps([c["slots"], c["limits"], c["stats"].get("build_cost_ic"), c["type"]], sort_keys=True)
        sig.setdefault(key, []).append(n)
    return [(v[0], v) for v in sig.values()]


def job(args):
    base, cname = args
    mods = build(CONFIGS[cname])
    roles = E.roles_of(base)
    best = None
    for ra in SRC:
        for rt in TGT:
            if ra not in roles or rt not in roles:
                continue
            p = S.Prep(mods, base, ra, rt)
            if not p.ok:
                continue
            keep = []
            for k, v in p.tg:
                o, n = v[0], v[1]
                if mods[o]["cat"] in E.TURRETED_CATS and mods[n]["cat"] in E.VARIANT_CATS and k[0] == "M":
                    keep.append((k, v))
            p.tg = keep
            if not p.tg:
                continue
            r = S.maximise(p, 0.0, 0.0)
            if r is None:
                continue
            v, a, t = r
            chk = E.margin(mods, a, t)
            cand = (chk, 100 * chk / E.new_ic(mods, t), ra, rt, S.short(a), S.short(t), E.new_ic(mods, t))
            if best is None or chk > best[0]:
                best = cand
    return base, cname, best


def klass(base):
    for k in ("super_heavy", "heavy", "medium", "light"):
        if base.startswith(k):
            return k
    return base


if __name__ == "__main__":
    only = sys.argv[1:] or list(CONFIGS)
    sigs = signatures()
    jobs = [(b, c) for b, _ in sigs for c in only]
    jobs.sort(key=lambda j: -E.C_of(j[0]))
    print("signatures", len(sigs), "jobs", len(jobs), flush=True)
    res = {}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(job, j) for j in jobs]
        for i, f in enumerate(as_completed(futs)):
            base, cname, best = f.result()
            res.setdefault(cname, {})[base] = best
            if i % 10 == 0:
                print("done", i + 1, "/", len(jobs), "%.0fs" % (time.time() - t0), flush=True)
    out_dir = os.environ.get("TC_CALC_OUT")      # nothing is written unless this folder is named
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "gapscan.json"), "w", encoding="utf-8") as fh:
            json.dump(res, fh)
    print("worst margin by class (IC, % of target price):")
    for cname in only:
        row = {}
        for base, best in res[cname].items():
            if best is None:
                continue
            k = klass(base)
            if k not in row or best[0] > row[k][0]:
                row[k] = (best[0], best[1], base, best[2], best[3])
        print(cname, {k: (round(v[0], 2), round(v[1], 1), v[2], v[3], v[4]) for k, v in sorted(row.items())})
    print("finished %.0fs" % (time.time() - t0))
