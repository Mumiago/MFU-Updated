"""Measure armor changes using MFU ship definitions, keeping the shooter fixed.

Run from the mod root with python -B tools/naval_balance/armor_stacks.py OUTPUT_DIR.
This model reports expected damage. It does not launch the game.
"""
import argparse
import bisect
import csv
import itertools
import re
import statistics
from functools import lru_cache
from pathlib import Path

from check_matchups import Model, clauses
from fitting_audit import extra


class SurfaceModel(Model):
    def __init__(self, root):
        super().__init__(root)
        data = (root / "common/defines/00_defines.lua").read_text(encoding="utf-8-sig")
        raw = data.split("NAVY_PIERCING_THRESHOLD_CRITICAL_VALUES = {")[1].split("}")[0]
        self.crits = [float(t) for t in re.sub(r"--.*", "", raw).split(",") if t.strip()]
        self.thresholds = [-t for t, _ in self.curve]
        assert len(self.crits) == len(self.curve)
        self.ca_profile = clauses(root / "common/units/heavy_cruiser.txt")["sub_units"]["heavy_cruiser"]["hit_profile_mult"]
        traits = clauses(root / "common/unit_leader/00_traits.txt")["leader_traits"]["ironside"]
        self.ironside = traits["modifier"]["navy_capital_ship_defence_factor"]
        self.visibility = {k: v["navy_visibility"] for k, v in traits["sub_unit_modifiers"].items()}
        # Navy, corps commander and field marshal levels share the same numeric keys.
        levels = clauses(root / "common/unit_leader/00_defense_skills.txt",
                         repeated={str(n) for n in range(1, 13)})["leader_defense_skills"]
        self.skills = {int(n): s["modifier"] for n, entries in levels.items()
                       for s in entries if s["type"] == "navy"}
        self.experience = clauses(root / "common/modifiers/00_static_modifiers.txt")
        self.crit_cut = -self.skills[5]["naval_critical_effect_factor"]

    def design(self, hull_id, parts, category):
        ship = super().design(hull_id, parts, category)
        ship["_class"] = category
        return ship

    @lru_cache(maxsize=131072)
    def gun(self, r):
        n = bisect.bisect_left(self.thresholds, -r - 1e-8)
        dmg = self.curve[n][1] * (1 + self.defs["COMBAT_ARMOR_PIERCING_DAMAGE_REDUCTION"] * max(0, 1-r))
        return dmg, self.crits[n]

    def channel(self, x, y, j, armor, vis, crit_cut):
        d = self.defs
        gun = ("hg", "torpedo", "lg")[j]
        attack = x[gun+"_attack"]
        if attack <= 0:
            return 0., 0.
        key = ("heavy_gun", "torpedo", "light_gun")[j]
        profile = d["HIT_PROFILE_MULT"] * y["surface_visibility"] * (1+vis)
        profile *= self.ca_profile if y["_class"] == "heavy_cruiser" else 1
        profile /= d["HIT_PROFILE_SPEED_BASE"] + d["HIT_PROFILE_SPEED_FACTOR"] * y["naval_speed"]
        p = d["COMBAT_BASE_HIT_CHANCE"] * (1+x["naval_"+key+"_hit_chance_factor"])
        chance = max(d["COMBAT_MIN_HIT_CHANCE"], p*min(1, (profile/self.profiles[j])**2))
        if gun == "torpedo":
            mult = 1-y["naval_torpedo_damage_reduction_factor"]
            crit = d["COMBAT_TORPEDO_CRITICAL_CHANCE"] * (1+y["naval_torpedo_enemy_critical_chance_factor"])
            excess = crit * (d["COMBAT_TORPEDO_CRITICAL_DAMAGE_MULT"]-1)
        else:
            mult, cm = self.gun(x[gun+"_armor_piercing"]/(y["armor_value"]*(1+armor)))
            excess = d["COMBAT_BASE_CRITICAL_CHANCE"] * cm * d["COMBAT_CRITICAL_DAMAGE_MULT"] * max(0, 1-y["reliability"])**2
        loss = attack * chance * 24/self.cooldowns[j] * d["COMBAT_DAMAGE_TO_STR_FACTOR"]
        loss *= mult * (1-d["COMBAT_DAMAGE_RANDOMNESS"]/2)
        return loss, loss*(1+excess*(1-crit_cut))

    def measure(self, x, y, armor, vis=0., crit_cut=None):
        if crit_cut is None:
            crit_cut = self.crit_cut
        values = [self.channel(x, y, j, armor, vis, crit_cut) for j in range(3)]
        return (*[p for p, _ in values], sum(p for p, _ in values), sum(p for _, p in values))


def change(new, old):
    return 100*(new/old-1) if old > 0 else None


COLUMNS = ["Shooter tier", "Shooter", "Target tier", "Target", "Shooter class", "Target class",
           "Original armor", "Final armor", "Armor added %", "Visibility added %", "Heavy AP", "Light AP",
           "Base heavy HP/day", "Final heavy HP/day", "Heavy change %", "Light change %", "Torpedo change %",
           "Base total HP/day", "Final total HP/day", "Total change %", "Total with crits change %",
           "Ironside alone change %", "15 armor only change %", "25 armor only change %",
           "25 armor only heavy change %", "Stack multiplicative sensitivity %", "Armor change on gun hits only %"]


def comparison(m, a, b, x, y):
    vis = m.visibility.get(y["_class"], 0.)
    iron = m.ironside if y["_class"] in m.visibility else 0.
    net = iron+.15
    initial = m.measure(x, y, 0)
    final = m.measure(x, y, net, vis)
    extra15 = m.measure(x, y, .15) if iron else final
    extra25 = m.measure(x, y, .25)
    separate = m.measure(x, y, iron, vis) if iron else initial
    sensitivity = m.measure(x, y, (1+iron)*1.15-1, vis) if iron else final
    gunonly = extra25 if iron else extra15
    stats = (y["armor_value"], y["armor_value"]*(1+net), net*100, vis*100,
             x["hg_armor_piercing"], x["lg_armor_piercing"], initial[0], final[0],
             change(final[0], initial[0]), change(final[2], initial[2]), change(final[1], initial[1]),
             initial[3], final[3], change(final[3], initial[3]), change(final[4], initial[4]),
             change(separate[3], initial[3]), change(extra15[3], initial[3]), change(extra25[3], initial[3]),
             change(extra25[0], initial[0]), change(sensitivity[3], initial[3]),
             change(gunonly[0]+gunonly[2], initial[0]+initial[2]))
    return [*a, *b, x["_class"], y["_class"], *(round(v, 6) if v is not None else "" for v in stats)]


def bounds(m, folder):
    rows = []
    for inc in (.1, .15, .25, .265):
        k = 1+inc
        # Both endpoints of each interval. Underpenetration is monotone as armor rises.
        points = {u+offset for t, _ in m.curve if t>0 for u in (t,t*k) for offset in (-1e-6,0,1e-6)}
        worst, ratio = max((change(m.gun(p/k)[0], m.gun(p)[0]), p) for p in points)
        rows.append([inc*100, ratio, ratio/k, m.gun(ratio)[0], m.gun(ratio/k)[0], worst,
                     ((1+worst/100)*1.02**2-1)*100])
    write(folder/"ratio-limits.csv", ["Extra armor %","Initial P/A","Final P/A","Initial multiplier",
          "Final multiplier","Gun damage upper bound %","With 2% visibility upper bound %"], rows)


def write(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


def progression(m, folder, ships):
    """Separate script values from the conditional direct-HP model for crits."""
    assert set(m.skills) == set(range(1, 9))
    recovery = "naval_morale_factor"
    critical = "naval_critical_effect_factor"
    xp = m.experience
    bonus = xp["ship_experience_bonus_max"]
    penalty = xp["ship_experience_malus_min"]
    carrier = xp["carrier_experience_bonus_max"]
    assert bonus == {"naval_damage_factor": .3, recovery: .2}
    assert carrier == {"navy_carrier_air_attack_factor": .1,
                       "navy_carrier_air_targetting_factor": .1,
                       "navy_carrier_air_agility_factor": .1}
    assert all("naval_defense_factor" not in v for v in (bonus, penalty, carrier))
    for level, effects in m.skills.items():
        assert effects == {critical: -level/50, recovery: level/50}
    base = m.defs["SHIP_MORALE_TO_ORG_REGAIN_BASE"]
    crews = [("Minimum", penalty[recovery]), ("Neutral", 0), ("Maximum", bonus[recovery]),
             ("Carrier maximum", bonus[recovery]+carrier.get(recovery, 0))]
    rows = []
    for level, (crew, factor), outside in itertools.product(range(9), crews, (0, .3, .5)):
        per_hour = base*(1+m.skills.get(level, {}).get(recovery, 0)+factor+outside)
        rows.append([level, crew, outside*100, round(per_hour, 6), round(20/per_hour, 3),
                     round(20/(.2*(1+outside)), 3)])
    write(folder/"org-time.csv", ["Defense", "XP", "Other recovery %", "Estimated org/hour",
          "Hours for 20 org", "Previous hours for 20 org"], rows)
    shares = []
    for x, y in itertools.product(ships.values(), repeat=2):
        *_, normal, with_crits = m.measure(x, y, 0, crit_cut=0)
        if with_crits:
            shares.append(1-normal/with_crits)
    rows = []
    for level, effects in sorted(m.skills.items()):
        severity = -effects[critical]*100
        cuts = [v*severity for v in shares]
        rows.append([level, severity, len(cuts), statistics.median(cuts),
                     statistics.quantiles(cuts, n=10)[8], max(cuts)])
    write(folder/"critical-sensitivity.csv", ["Defense", "Critical effect reduction %",
          "Pairs", "Median estimated HP saved %", "90th percentile %", "Highest %"], rows)


def run(folder):
    folder.mkdir(exist_ok=True, parents=True)
    m = SurfaceModel(Path.cwd())
    bounds(m, folder)
    ships = {(tier, name): ship for tier in (2,3,4) for name,ship in extra(m, tier).items()}
    progression(m, folder, ships)
    rows = (comparison(m, a, b, ships[a], ships[b]) for a,b in itertools.product(ships, repeat=2))
    write(folder/"armor-all.csv", COLUMNS, rows)
    # 1940 checks use radar II, matched shell research and every CA gun count.
    m.modules["ship_radar_3"] = m.modules["ship_radar_2"]
    choices = extra(m,3)
    for n, belt in itertools.product(range(1,6), range(1,4)):
        parts = ["ship_anti_air_3","ship_fire_control_system_3","ship_radar_2","cruiser_ship_engine_3",
                 "ship_armor_cruiser_"+str(belt),"ship_airplane_launcher_2","ship_secondaries_2"]
        fit = parts+["ship_medium_battery_3"]*n+["ship_anti_air_3"]*(5-n)
        choices[f"CA {n} A{belt}"] = m.design("ship_hull_cruiser_3",fit,"heavy_cruiser")
    for ship in choices.values():
        if ship["_class"] in ("battle_cruiser","battleship"):
            ship["hg_attack"] *= 1.2/1.15
            ship["lg_attack"] *= 1.2/1.15
        elif ship["_class"]=="destroyer":
            ship["lg_attack"] *= 1.05
        else:
            ship["lg_attack"] *= 1.25/1.15
    assert choices["Light CA A1"] == choices["CA 1 A1"]
    assert choices["Heavy CA A3"] == choices["CA 5 A3"]
    attack = ["BB","BB regular","BB two heavy","BC","BC regular","BC two heavy","SHBB 4","SHBB 5",
              "Heavy CA A1","Heavy CL A3","Gun DD"]
    targets = [k for k in choices if k.startswith(("CA ","Heavy CL A","Mixed CL A","DD gun CL A"))]
    targets += ["BB","BC","SHBB 5","Torp DD"]
    write(folder/"armor-1940.csv", COLUMNS, (comparison(m,(3,a),(3,b),choices[a],choices[b])
         for a,b in itertools.product(attack,targets)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    run(parser.parse_args().folder)
