"""Short-fight sensitivity test for MFU. Run from the mod root with Python 3.12+.

This samples volleys against exposed ships. It is not a game replay. Compare
dispersed and focused fire instead of assuming a particular engine target weight.
No retreat, component loss, organisation, weather, admirals, doctrines or air.
"""
import argparse
import csv
import math
import random
from pathlib import Path

from check_matchups import Model


def positioning(d, fleet, enemy, count, theirs):
    bonus = min(d["MAX_POSITIONING_BONUS_FROM_SURFACE_DETECTION"],
                max(0, fleet["surface_detection"] - enemy["surface_detection"]) *
                d["RELATIVE_SURFACE_DETECTION_TO_POSITIONING_FACTOR"])
    penalty = min(d["MAX_POSITIONING_PENALTY_FROM_HIGHER_SHIP_RATIO"],
                  max(0, count / theirs - 1) * d["HIGHER_SHIP_RATIO_POSITIONING_PENALTY_FACTOR"])
    return min(1., max(0., d["BASE_POSITIONING"] + bonus - penalty))


def volleys(model, attacker, target):
    """Recover hit frequency from the existing estimator for each weapon class."""
    d = model.defs
    for j, weapon in enumerate(("hg", "torpedo", "lg")):
        attack = attacker[weapon + "_attack"]
        if attack <= 0:
            continue
        only = attacker.copy()
        for other in ("hg", "torpedo", "lg"):
            if other != weapon:
                only[other + "_attack"] = 0
        direct = (model.damage(only, target) * attacker["build_cost_ic"] * target["max_strength"] /
                  (target["build_cost_ic"] * 100))
        if weapon == "torpedo":
            mult = 1 - target["naval_torpedo_damage_reduction_factor"]
            chance = d["COMBAT_TORPEDO_CRITICAL_CHANCE"] * (1 + target["naval_torpedo_enemy_critical_chance_factor"])
            severity = d["COMBAT_TORPEDO_CRITICAL_DAMAGE_MULT"]
        else:
            ratio = attacker[weapon + "_armor_piercing"] / target["armor_value"]
            mult = next(m for t, m in model.curve if ratio + 1e-8 >= t)
            mult *= 1 + d["COMBAT_ARMOR_PIERCING_DAMAGE_REDUCTION"] * max(0, 1 - ratio)
            # Approximate direct gun criticals without magazine or other module effects.
            unreliable = max(0, 1 - target["reliability"])
            chance = d["COMBAT_BASE_CRITICAL_CHANCE"] * unreliable
            if ratio > 1:
                chance *= d["COMBAT_ARMOR_PIERCING_CRITICAL_BONUS"]
            severity = 1 + d["COMBAT_CRITICAL_DAMAGE_MULT"] * unreliable
        damage = attack * mult * d["COMBAT_DAMAGE_TO_STR_FACTOR"]
        if damage <= 0:
            continue
        attempts = 24 / model.cooldowns[j]
        p = direct / damage / attempts
        assert 0 < p <= 1
        yield attempts, p, damage, chance, severity


def sample(model, first, second, trials, focus, use_size, seed=303):
    """Count surviving ships every 6 hours. Both fleets fire before losses take effect."""
    d = model.defs
    rng = random.Random(seed)
    nx = round(10 * second["build_cost_ic"] / first["build_cost_ic"])
    ny = 10
    pairs = ((first, second), (second, first))
    shots = [list(volleys(model, x, y)) for x, y in pairs]
    results = {h: [0.] * 6 for h in (24, 72, 120)}
    random_fraction = d["COMBAT_DAMAGE_RANDOMNESS"]
    for _ in range(trials):
        live = [[first["max_strength"]] * nx, [second["max_strength"]] * ny]
        for hour in range(6, 121, 6):
            counts = list(map(len, live))
            if min(counts) > 0:
                for side, (x, y) in enumerate(pairs):
                    pos = positioning(d, x, y, counts[side], counts[1-side]) if use_size else 1.
                    power = max(0, 1 - d["DAMAGE_PENALTY_ON_MINIMUM_POSITIONING"] * (1 - pos))
                    foes = live[1-side]
                    for attempts, prob, hit, critical, severity in shots[side]:
                        rolls = math.floor(attempts * counts[side] / 4 + rng.random())
                        for _hit in range(rng.binomialvariate(rolls, prob)):
                            if not foes:
                                break
                            # The focused share always follows one selected ship until it sinks.
                            index = 0 if rng.random() < focus else rng.randrange(len(foes))
                            value = power * hit * (1 - random_fraction * rng.random())
                            if rng.random() < critical:
                                value *= severity
                            foes[index] -= value
                            if foes[index] <= 0:
                                foes.pop(index)
            if hour in results:
                lost_x, lost_y = nx - len(live[0]), ny - len(live[1])
                row = results[hour]
                row[0] += 100 * (1 - sum(live[1]) / (ny * second["max_strength"]))
                row[1] += 100 * (1 - sum(live[0]) / (nx * first["max_strength"]))
                row[2] += lost_y
                row[3] += lost_x
                row[4] += 100 * (lost_y > 0)
                row[5] += 100 * (lost_y + lost_x == 0)
    for hour, row in results.items():
        yield nx, ny, hour, *(round(item / trials, 3) for item in row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=2000)
    parser.add_argument("--csv", type=Path, required=True)
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("Use a positive number of trials")
    model = Model(Path("."))
    fleet = model.fleet(3)
    with args.csv.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["Attacking design", "Defending design", "Trials", "Positioning", "Focused share",
                         "Attackers", "Defenders", "Hours", "Defender HP loss %", "Attacker HP loss %",
                         "Mean defenders sunk", "Mean attackers sunk", "At least one defender sunk %",
                         "Neither side loses a ship %"])
        for attacker in ("Torp DD", "Torp CL A2", "Torp cruiser A2", "Torp CA A2"):
            for defender in ("BB regular", "BB bulges", "BB"):
                scenarios = [(True, 0), (True, .25)]
                if attacker == "Torp DD":
                    scenarios += [(False, 0), (True, .50), (True, 1)]
                for size, focus in scenarios:
                    for row in sample(model, fleet[attacker], fleet[defender], args.trials, focus, size):
                        writer.writerow([attacker, defender, args.trials, "size" if size else "full", focus, *row])


if __name__ == "__main__":
    main()
