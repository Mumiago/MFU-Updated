"""Compare direct damage, return fire and exposed fleet losses using two MFU trees.

Run from the mod root with Python 3.12+ and pass the initial mod tree as --before.
The trial assumptions and limitations in torpedo_trials.py apply here as well.
"""
import argparse
import csv
import itertools
from pathlib import Path

from check_matchups import Model
from torpedo_trials import positioning, sample


def designs(model, tier):
    fleet = model.fleet(tier)
    for kind in ("BB", "BC"):
        aa = f"ship_anti_air_{tier}"
        hull = f"ship_hull_heavy_{tier}"
        category = "battleship" if kind == "BB" else "battle_cruiser"
        armor = min(tier, model.max_belt if kind == "BB" else 3)
        common = [aa, f"ship_fire_control_system_{min(tier, 3)}", f"ship_radar_{tier}",
                  f"heavy_ship_engine_{tier}", f"ship_armor_{kind.lower()}_{armor}",
                  f"bb_medium_battery_{tier-1}", f"bb_medium_battery_{tier-1}"]
        for label, guns, extra in [
                ("two heavy", tier + 1, []),
                ("two heavy + regular", tier, ["ship_secondaries_2", "ship_airplane_launcher_2"]),
                ("one main + two heavy", 1, ["ship_airplane_launcher_2"] + [aa] * (tier - 1))]:
            parts = common + [f"ship_heavy_battery_{tier}"] * guns + extra
            fleet[kind + " " + label] = model.design(hull, parts, category)
    return fleet


def opening(model, x, y):
    ratio = y["build_cost_ic"] / x["build_cost_ic"]
    pos = positioning(model.defs, x, y, ratio, 1)
    power = max(0, 1 - model.defs["DAMAGE_PENALTY_ON_MINIMUM_POSITIONING"] * (1 - pos))
    rates = []
    for weapon in ("hg_attack", "lg_attack", "torpedo_attack"):
        only = x.copy()
        only["hg_attack"] = only["lg_attack"] = only["torpedo_attack"] = 0
        only[weapon] = x[weapon]
        rates.append(model.damage(only, y))
    total = sum(rates)
    assert abs(total - model.damage(x, y)) < 1e-8
    return [*rates, total, pos * 100, total * power]


def check_roles(model):
    """Check damage in each direction so weak return fire cannot pass as a damage buff."""
    for tier in (2, 3, 4):
        fleet = designs(model, tier)
        for name, ship in fleet.items():
            assert 0 <= ship["naval_torpedo_damage_reduction_factor"] < 1, (tier, name)
            assert min(ship[k] for k in ("max_strength", "naval_speed", "build_cost_ic")) > 0
        screen = fleet[f"Heavy CL A{tier}"]
        ca = fleet[f"Heavy CA A{tier}"]
        dd = fleet["Torp DD"]
        regular, mixed, specialist = (fleet[k] for k in
                                      ("BC regular", "BC", "BC two heavy + regular"))
        heavy, light, *_ = opening(model, mixed, screen)
        assert light > heavy
        assert model.damage(specialist, screen) > model.damage(mixed, screen) > 2 * model.damage(regular, screen)
        assert model.damage(mixed, dd) < model.damage(regular, dd)
        assert model.damage(mixed, ca) > model.damage(mixed, screen)
        assert model.damage(dd, fleet["BB regular"]) > model.damage(dd, fleet["BB bulges"])
        if tier >= 3:
            order = ("SHBB 3 bulges", "SHBB 5 bulges", "BB regular", "SHBB 5", "SHBB 7", "SHBB 8")
            damage = [opening(model, dd, fleet[k])[-1] for k in order]
            assert all(a < b for a, b in zip(damage, damage[1:])), (tier, damage)
            assert model.damage(fleet["SHBB 5"], fleet["BB"]) > model.damage(fleet["SHBB 5"], mixed)


def grid(models, path):
    columns = ["Heavy guns", "Light guns", "Torpedoes", "All weapons", "Positioning %",
               "All weapons with positioning", "Return fire", "Return with positioning",
               "Exchange", "Exchange with positioning"]
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Tier", "Shooter", "Target"] +
                        [f"{version} {c}" for version in models for c in columns])
        for tier in (2, 3, 4):
            rates = {}
            for version, model in models.items():
                fleet = designs(model, tier)
                rates[version] = {(i, j): opening(model, fleet[i], fleet[j])
                                  for i, j in itertools.product(fleet, repeat=2)}
            for i, j in rates["After"]:
                row = [tier, i, j]
                for values in rates.values():
                    fx, fy = values[i, j], values[j, i]
                    row.extend(round(x, 5) for x in
                               [*fx, fy[3], fy[5], fx[3] / fy[3], fx[5] / fy[5]])
                writer.writerow(row)


def cases():
    for striker in ("Torp DD", "Torp CL A2", "Torp cruiser A2", "Torp CA A2"):
        for target in ("BB regular", "BB", "BB bulges", "BC", "SHBB 3 bulges", "SHBB 5",
                       "SHBB 5 bulges", "SHBB 7", "Heavy CL A3", "Heavy CA A3"):
            yield striker, target, .25
    for target in ("SHBB 5", "SHBB 5 bulges", "SHBB 7", "BB regular", "Heavy CA A3"):
        for focus in (0, .50):
            yield "Torp DD", target, focus
    for striker in ("BC regular", "BC", "BC two heavy + regular"):
        for target in ("Heavy CL A1", "Heavy CL A3", "Heavy CA A3", "BB"):
            yield striker, target, .25
    for striker, target in [("Torp DD", "SHBB 8"), ("Torp DD", "Heavy CL A1"),
                            ("Torp cruiser A1", "Heavy CL A3"), ("Torp cruiser A3", "Heavy CL A3"),
                            ("SHBB 5", "BB"), ("SHBB 5", "BC"), ("SHBB 5", "Heavy CL A3"),
                            ("BB regular", "Heavy CL A3"), ("Gun DD", "Torp DD"),
                            ("Heavy CA A3", "Heavy CL A3")]:
        yield striker, target, .25


def losses(models, trials, path):
    fleets = {version: designs(m, 3) for version, m in models.items()}
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Version", "Attacker", "Defender", "Trials", "Focus", "Attackers",
                         "Defenders", "Hours", "Defender HP loss %", "Attacker HP loss %",
                         "Mean defenders sunk", "Mean attackers sunk", "Any defender sunk %",
                         "Neither side loses a ship %"])
        for index, (attacker, defender, focus) in enumerate(cases()):
            for version, model in models.items():
                f = fleets[version]
                for row in sample(model, f[attacker], f[defender], trials, focus, True, 303 + index):
                    writer.writerow([version, attacker, defender, trials, focus, *row])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--grid", type=Path, required=True)
    parser.add_argument("--losses", type=Path, required=True)
    parser.add_argument("--trials", type=int, default=2000)
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("--trials must be positive")
    models = {"Before": Model(args.before), "After": Model(Path("."))}
    check_roles(models["After"])
    grid(models, args.grid)
    losses(models, args.trials, args.losses)
