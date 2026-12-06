"""13 sample refits under Adam's package, kept share .35 / .50, and what the package does to new-build prices of normal designs."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("THREAT_TGT", "anti_tank,artillery,rocket,anti_air,flame")
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import pkg as P      # noqa: E402
import tiers as T    # noqa: E402

E, SM = P.E, T.SM
today = E.with_discounts(None)
for label, chassis, name, role, turret, gun in SM.PAIRS:
    old = SM.donor_of(chassis, name)
    new, _ = SM.variant_of(old, role, turret, gun)
    row = ["%-24s today %5.1f (%3.0f%%)" % (label, E.conv(today, old, new), 100 * E.conv(today, old, new) / E.new_ic(today, new))]
    for share in (0.35, 0.50):
        mods = P.build(old["base"], share)
        c, n = E.conv(mods, old, new), E.new_ic(mods, new)
        row.append("share %.2f: %5.1f (%3.0f%%)" % (share, c, 100 * c / n))
    mods = P.build(old["base"], 0.35)
    row.append("new build today %.2f -> package %.2f" % (E.new_ic(today, new), E.new_ic(mods, new)))
    print(" | ".join(row))
