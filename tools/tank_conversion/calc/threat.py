"""Which +x% part drives tank printing? Exact per-chassis clones (share .35), amphibious drive barred on every variant.
Each config neutralises some percentage parts; result = worst margin per class and number of chassis that print."""
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import eng as E      # noqa: E402
import search as S   # noqa: E402

SRC = ("plain", "anti_air")
TGT = tuple(os.environ.get("THREAT_TGT", "anti_tank,artillery,rocket").split(","))
GUN_VARIANTS = ("anti_tank", "artillery", "rocket")
ALL_VARIANTS = ("anti_tank", "artillery", "rocket", "anti_air", "flame")
SEC = ("secondary_turret_hmg", "secondary_turret_hmg_small", "secondary_turret_hmg_big", "secondary_turret_small_cannon_small",
       "secondary_turret_small_cannon", "secondary_turret_small_cannon_big", "secondary_cannon_support_cannon_small",
       "secondary_cannon_support_cannon", "secondary_cannon_support_cannon_big")
NEG = ("tank_riveted_armor", "compact_design")
OTHER_POS = ("tank_petrol_electric_engine", "tank_cast_armor", "basket", "frontal_engine", "auto_loader", "auto_loader2")
ALL_PCT = SEC + NEG + OTHER_POS

CONFIGS = {"ALL_as_now": {"keep": ALL_PCT}, "NONE": {"keep": ()}}
for m in ALL_PCT:
    CONFIGS["ONLY_" + m] = {"keep": (m,)}
CONFIGS["ONLY_riveted+compact"] = {"keep": NEG}
CONFIGS["NO_secondaries"] = {"keep": NEG + OTHER_POS}
CONFIGS["NO_riveted_compact"] = {"keep": SEC + OTHER_POS}
CONFIGS["riveted_compact_fee1.5"] = {"keep": ALL_PCT, "fee": NEG}
CONFIGS["NO_sec_and_riveted_compact_fee1.5"] = {"keep": NEG + OTHER_POS, "fee": NEG}
CONFIGS["SENSIBLE_no_sec_on_variants"] = {"keep": ALL_PCT, "ban_sec": True}
CONFIGS["SENSIBLE_plus_fee1.5"] = {"keep": ALL_PCT, "ban_sec": True, "fee": NEG}
CONFIGS["SENSIBLE_no_riveted_compact"] = {"keep": SEC + OTHER_POS, "ban_sec": True}
CONFIGS["BAN_sec_all_variants_plus_fee1.5"] = {"keep": ALL_PCT, "ban_sec": ALL_VARIANTS, "fee": NEG}
CONFIGS["BAN_sec_all_variants_only"] = {"keep": ALL_PCT, "ban_sec": ALL_VARIANTS}


def build(cfg, base):
    mods = E.with_discounts(E.discounts(0.35))
    mods["amphibious_drive"]["forbid"] = set(mods["amphibious_drive"]["forbid"]) | {"rocket"}
    keep = set(cfg["keep"])
    for m in ALL_PCT:
        if m in keep:
            continue
        if m in NEG:
            mods[m]["mu"] = 0.0
        else:
            mods[m]["ic"] = float(E.FLAT_POS[m])
            mods[m]["mu"] = 0.0
    for m in cfg.get("fee", ()):
        mods[m]["dis"] = 1.5
    if cfg.get("ban_sec"):
        roles = GUN_VARIANTS if cfg["ban_sec"] is True else cfg["ban_sec"]
        for m in SEC:
            mods[m]["forbid"] = set(mods[m]["forbid"]) | set(roles)
    d = math.floor((E.FEE - 0.35) * E.C_of(base) * 10 + 1e-9) / 10.0
    for vm in E.VARIANT_MODS:
        mods[vm]["ent"] = [(mn, mc, (-d if (mn is None and k < 0) else k)) for (mn, mc, k) in mods[vm]["ent"]]
    return mods


def signatures():
    sig = {}
    for n in E.REACH:
        c = E.CH[n]
        key = json.dumps([c["slots"], c["limits"], c["stats"].get("build_cost_ic"), c["type"]], sort_keys=True)
        sig.setdefault(key, []).append(n)
    return [v[0] for v in sig.values()]


def job(args):
    base, cname = args
    mods = build(CONFIGS[cname], base)
    best = None
    for ra in SRC:
        for rt in TGT:
            if ra not in E.roles_of(base) or rt not in E.roles_of(base):
                continue
            p = S.Prep(mods, base, ra, rt)
            if not p.ok:
                continue
            p.tg = [(k, v) for k, v in p.tg if mods[v[0]]["cat"] in E.TURRETED_CATS and mods[v[1]]["cat"] in E.VARIANT_CATS and k[0] == "M"]
            if not p.tg:
                continue
            r = S.maximise(p, 0.0, 0.0)
            if r is None:
                continue
            m = E.margin(mods, r[1], r[2])
            if best is None or m > best[0]:
                pct = {s: x for s, x in r[2]["mods"].items() if mods[x]["mu"]}
                pcs = {s: x for s, x in r[1]["mods"].items() if mods[x]["mu"]}
                best = (m, 100 * m / E.new_ic(mods, r[2]), ra, rt, pcs, pct)
    return base, cname, best


def klass(base):
    for k in ("super_heavy", "heavy", "medium", "light"):
        if base.startswith(k):
            return k
    return base


if __name__ == "__main__":
    bases = signatures()
    only = sys.argv[1:]
    if only:
        for c in list(CONFIGS):
            if c not in only:
                del CONFIGS[c]
    print("targets", TGT, flush=True)
    jobs = [(b, c) for c in CONFIGS for b in bases]
    jobs.sort(key=lambda j: -E.C_of(j[0]))
    print("jobs", len(jobs), flush=True)
    res = {}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(job, j) for j in jobs]
        for i, f in enumerate(as_completed(futs)):
            base, cname, best = f.result()
            res.setdefault(cname, {})[base] = best
            if i % 100 == 0:
                print("done", i + 1, "/", len(jobs), "%.0fs" % (time.time() - t0), flush=True)
    out_dir = os.environ.get("TC_CALC_OUT")      # nothing is written unless this folder is named
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "threat.json"), "w", encoding="utf-8") as fh:
            json.dump(res, fh)
    for cname in CONFIGS:
        rows = [(b, best) for b, best in res[cname].items() if best]
        pos = [(b, best) for b, best in rows if best[0] > 1e-9]
        worst = {}
        for b, best in rows:
            k = klass(b)
            if k not in worst or best[0] > worst[k][0]:
                worst[k] = (round(best[0], 2), round(best[1], 1))
        top = max(rows, key=lambda r: r[1][0])
        print("%-38s printing chassis %2d | worst %s | top %s %+.2f src%%%s tgt%%%s" % (
            cname, len(pos), {k: worst[k] for k in ("light", "medium", "heavy") if k in worst}, top[0], top[1][0], top[1][4], top[1][5]))
    print("finished %.0fs" % (time.time() - t0))
