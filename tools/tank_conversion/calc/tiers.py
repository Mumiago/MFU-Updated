"""StuG question: split the early medium casemate / open-top discount into chassis-price bands.
Checks (1) the StuG conversion price and (2) the worst printing margin on early medium chassis, with part-price variant F."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import gapscan as G  # noqa: E402
import samples as SM  # noqa: E402

E, S = G.E, G.S

EARLY = ("tank_medium_casemate_turret_early", "tank_medium_opentop_turret_early")
SRC_CAT = "tank_medium_turret_type"
BANDS = [(0, 8.0), (8.0, 11.0), (11.0, 99.0)]


def band_min(base):
    c = E.C_of(base)
    lo, hi = next(b for b in BANDS if b[0] <= c < b[1])
    return min(E.C_of(n) for n in E.REACH if n.startswith("medium_tank_chassis_193") or n.startswith("medium_tank_chassis_1940")
               if lo <= E.C_of(n) < hi)


def set_d(mods, d_of_module):
    for vm in EARLY:
        mods[vm]["ent"] = [(m, c, k) for (m, c, k) in mods[vm]["ent"] if not (m is None and c == SRC_CAT)]
        mods[vm]["ent"].append((None, SRC_CAT, -d_of_module))


def margin_scan(cfgname, d_fn):
    out = {}
    early = sorted(n for n in E.REACH if n.startswith("medium_tank_chassis_193") or n == "medium_tank_chassis_1940")
    seen = set()
    for base in early:
        mods = G.build(G.CONFIGS[cfgname])
        set_d(mods, d_fn(base))
        for ra in G.SRC:
            for rt in G.TGT:
                if ra not in E.roles_of(base) or rt not in E.roles_of(base):
                    continue
                p = S.Prep(mods, base, ra, rt)
                if not p.ok:
                    continue
                p.tg = [(k, v) for k, v in p.tg if mods[v[0]]["cat"] in E.TURRETED_CATS and mods[v[1]]["cat"] in E.VARIANT_CATS
                        and k[0] == "M"]
                if not p.tg:
                    continue
                r = S.maximise(p, 0.0, 0.0)
                if r is None:
                    continue
                v, a, t = r
                chk = E.margin(mods, a, t)
                if base not in out or chk > out[base][0]:
                    out[base] = (round(chk, 2), round(E.C_of(base), 1), ra, rt)
    return out


if __name__ == "__main__":
    s35 = E.discounts(0.35)
    d_single = s35[("tank_medium_casemate_turret_early", SRC_CAT)]
    print("single discount now:", d_single)
    tier = {}
    for base in E.REACH:
        if base.startswith("medium_tank_chassis_193") or base == "medium_tank_chassis_1940":
            tier[base] = int((2.2 - 0.35) * band_min(base) * 10 + 1e-9) / 10.0
    print("tier discounts by chassis price:", sorted({(E.C_of(b), d) for b, d in tier.items()}))

    # (1) StuG HV2 conversion price: Pz III H on medium 1940
    ch, name = "medium_tank_chassis_1940", "Panzer III Ausf.H"
    old = SM.donor_of(ch, name)
    new, _ = SM.variant_of(old, "anti_tank", "tank_medium_casemate_turret_early", "tank_high_velocity_cannon_2")
    for label, cfgname, d in (("single 11.2 (part prices as now)", "A_now", d_single),
                              ("tier 21.2 (part prices as now)", "A_now", tier[ch]),
                              ("single 11.2 + part-price variant F", "F_flat_big10_riv_compact_fee", d_single),
                              ("tier 21.2 + part-price variant F", "F_flat_big10_riv_compact_fee", tier[ch])):
        mods = G.build(G.CONFIGS[cfgname])
        set_d(mods, d)
        c = E.conv(mods, old, new)
        print("StuG HV2 %-36s convert %.2f  new build %.2f  = %.0f%%" % (label, c, E.new_ic(mods, new), 100 * c / E.new_ic(mods, new)))

    # (2) printing check on early medium chassis
    for cfgname in ("A_now", "F_flat_big10_riv_compact_fee"):
        for label, fn in (("single", lambda b: d_single), ("tier", lambda b: tier[b])):
            res = margin_scan(cfgname, fn)
            worst = max(res.items(), key=lambda kv: kv[1][0])
            print("%-30s %-7s worst margin %+.2f on %s (price %.1f, %s->%s)" % (cfgname, label, worst[1][0], worst[0], worst[1][1], worst[1][2], worst[1][3]))
            print("    per chassis:", {k.replace("medium_tank_chassis_", "m"): v[0] for k, v in sorted(res.items())})
