"""Gun-only refit discount on top of Adam's package (kept share .50 for housing refits, clones, bans, fee 1.5).
For each chassis, the worst printing margin (IC, positive = printing) of three refit classes:
  GUNONLY  turret kept (turreted or variant), only the gun changes, same-family swap entry (discounted)
  STACK    turreted -> casemate/open-top variant AND gun changes by a discounted swap (both discounts add up)
  HOUSING  turreted -> variant, gun unchanged or priced in full (the established package)
Config: sg = share of the chassis fee that a gun-only refit still pays (2.2 = today, nothing discounted).
Mode 'exact': d_gun = floor((2.2 - sg) * chassis price); mode 'uniform': one value per gun from the cheapest chassis that can mount it."""
import copy
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("THREAT_TGT", "anti_tank,artillery,rocket,anti_air,flame")
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import pkg as P      # noqa: E402

E, S, TH = P.E, P.S, P.TH
SHARE_H = 0.50
BONUS = [("none", 0.0, 0.0, 0.0), ("target +10% (FCM)", 0.0, 0.10, 0.0), ("old -8% (Vickers)", -0.08, 0.0, 0.0), ("conv. speed +0.10", 0.0, 0.0, 0.10)]
ALL_ROLES = ("plain", "anti_tank", "artillery", "rocket", "anti_air", "flame", "amphibious")


def gun_names(mods):
    return [n for n, m in mods.items() if "main_armament" in m["cat"] and not n.startswith("lc_")]


def cmin_per_gun():
    """cheapest reachable chassis that can legally mount each gun in some role/turret."""
    mods = E.base_mods()
    out = {}
    for base in E.REACH:
        for role in E.roles_of(base):
            for t in E.legal(mods, base, "turret_type_slot", role):
                for g in E.legal(mods, base, "main_armament_slot", role, t):
                    c = E.C_of(base)
                    if g not in out or c < out[g]:
                        out[g] = c
    return out


def apply_gun_discount(mods, base, sg, mode, cmin):
    if sg is None:
        return mods
    for g in gun_names(mods):
        m = mods[g]
        new = []
        for (mn, mc, k) in m["ent"]:
            if mn is None and mc == m["cat"]:
                c = E.C_of(base) if mode == "exact" else cmin.get(g, E.C_of(base))
                d = math.floor((E.FEE - sg) * c * 10 + 1e-9) / 10.0
                new.append((mn, mc, k - d))
            else:
                new.append((mn, mc, k))
        m["ent"] = new
    return mods


def classify(p, which):
    """Return a copy of prep.tg holding only the refits of one class."""
    mods = p.mods
    out = []
    for k, (o, n, gun) in p.tg:
        tkind = k[0]
        t_var = mods[n]["cat"] in E.VARIANT_CATS
        o_tur = mods[o]["cat"] in E.TURRETED_CATS
        if which == "GUNONLY":
            if tkind != "U":
                continue
            g2 = {gk: v for gk, v in gun.items() if gk[0] == "M"}
        elif which == "STACK":
            if not (tkind == "M" and o_tur and t_var):
                continue
            g2 = {gk: v for gk, v in gun.items() if gk[0] == "M"}
        else:  # HOUSING
            if not (tkind == "M" and o_tur and t_var):
                continue
            g2 = {gk: v for gk, v in gun.items() if gk[0] in ("U", "N")}
        if g2:
            out.append((k, (o, n, g2)))
    return out


def job(args):
    base, sg, mode, cmin = args
    mods = P.build(base, SHARE_H)
    mods = apply_gun_discount(mods, base, sg, mode, cmin)
    res = {}
    for which in ("GUNONLY", "STACK", "HOUSING"):
        for ra in ALL_ROLES:
            for rt in ALL_ROLES:
                if ra not in E.roles_of(base) or rt not in E.roles_of(base):
                    continue
                p = S.Prep(mods, base, ra, rt)
                if not p.ok:
                    continue
                p.tg = classify(p, which)
                if not p.tg:
                    continue
                for name, ba, bt, xb in BONUS:
                    r = S.maximise(p, ba, bt, xbonus=xb)
                    if r is None:
                        continue
                    m = E.margin(mods, r[1], r[2], xb)
                    key = (which, name)
                    if key not in res or m > res[key][0]:
                        res[key] = (m, 100 * m / E.new_ic(mods, r[2]), ra, rt, S.short(r[1]), S.short(r[2]))
    return base, sg, mode, res


def klass(base):
    for k in ("super_heavy", "heavy", "medium", "light"):
        if base.startswith(k):
            return k
    return base


if __name__ == "__main__":
    sgs = [float(x) if x != "none" else None for x in (sys.argv[1].split(",") if len(sys.argv) > 1 else ["none", "0.5", "0.0"])]
    modes = sys.argv[2].split(",") if len(sys.argv) > 2 else ["exact"]
    cmin = cmin_per_gun()
    bases = TH.signatures()
    jobs = [(b, sg, md, cmin) for sg in sgs for md in modes for b in bases if not (sg is None and md != modes[0])]
    jobs.sort(key=lambda j: -E.C_of(j[0]))
    print("chassis signatures", len(bases), "jobs", len(jobs), flush=True)
    t0 = time.time()
    store = {}
    with ProcessPoolExecutor(max_workers=6) as ex:
        for f in as_completed([ex.submit(job, j) for j in jobs]):
            base, sg, md, res = f.result()
            store.setdefault((sg, md), {})[base] = res
    for (sg, md), per in sorted(store.items(), key=lambda kv: (kv[0][1], -1 if kv[0][0] is None else kv[0][0])):
        print("=== gun-only share sg=%s mode=%s (housing share %.2f)" % (sg, md, SHARE_H))
        for which in ("GUNONLY", "STACK", "HOUSING"):
            for bonus, *_ in BONUS:
                rows = [(r[(which, bonus)][0], b, r[(which, bonus)]) for b, r in per.items() if (which, bonus) in r]
                if not rows:
                    continue
                pos = sorted([x for x in rows if x[0] > 1e-9], reverse=True)
                worst = max(rows, key=lambda x: x[0])
                byk = {}
                for mg, b, full in rows:
                    k = klass(b)
                    if k not in byk or mg > byk[k][0]:
                        byk[k] = (round(mg, 2), b.replace("_tank_chassis_", " "))
                print("  %-8s %-18s printing chassis %2d/%2d | worst %+.2f on %s %s->%s | by class %s" % (
                    which, bonus, len(pos), len(rows), worst[0], worst[1].replace("_tank_chassis_", " "), worst[2][2], worst[2][3], byk))
    print("finished %.0fs" % (time.time() - t0))
