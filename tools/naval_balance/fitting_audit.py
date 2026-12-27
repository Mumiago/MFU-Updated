"""MFU surface-ship audits. Run from the mod root with Python 3.12 or later.

The grids use equal construction cost, including size/detection positioning, mean
damage variation and direct criticals. Neither fleet has escorts or air support.
The search covers module counts rather than permutations of interchangeable slots.
"""
import argparse
import csv
import itertools
from math import exp, log
from collections import Counter, defaultdict
from pathlib import Path

from check_matchups import Model, clauses, legal, resolved_slots
from exposure_audit import check_roles, designs
from torpedo_trials import positioning, sample, volleys

TC = "ship_hull_torpedo_cruiser"
SH = "ship_hull_super_heavy_1"
COST = "build_cost_ic"
HP = "max_strength"
SPEED = "naval_speed"
TD = "naval_torpedo_damage_reduction_factor"
SEC = "ship_secondaries_2"
PLANE = "ship_airplane_launcher_2"
BELT = "ship_heavy_torpedo_bulges"
LIGHT = "ship_light_battery"
MEDIUM = "ship_light_medium_battery"
TORP = "ship_torpedo"
GUNS = {LIGHT, MEDIUM}


def slots(model, hull):
    return dict(resolved_slots(model.hulls, hull))


def arrangements(model, hull, inventory, *, bare=False):
    """All distinct module multisets using these choices, skipping optional slots if bare."""
    by_cat = defaultdict(list)
    for k in inventory:
        by_cat[model.modules[k]["category"]].append(k)
    sets = {()}
    for slot in slots(model, hull).values():
        required = slot["required"] == "yes"
        if bare and not required:
            continue
        choices = [item for cat in slot["allowed_module_categories"]["_items"] for item in by_cat[cat]]
        options = {tuple(sorted((*fit, item))) for fit in sets for item in choices}
        sets = options if required else sets | options
    for fit in sorted(sets):
        if legal(model.hulls, model.modules, hull, fit):
            yield fit


def check_slots(m):
    layout = slots(m, TC)
    required = {key for key, slot in layout.items() if slot["required"] == "yes"}
    for i in range(1, 5):
        key = f"rear_{i}_custom_slot"
        assert key in required and layout[key]["allowed_module_categories"]["_items"] == [TORP]
    categories = [set(s["allowed_module_categories"]["_items"]) for s in layout.values()]
    assert sum(bool(c & GUNS) for c in categories) == 2
    assert sum(TORP in c for c in categories) == 7
    assert sum(bool(c & {"ship_secondaries", "ship_dp_secondaries"}) for c in categories) == 1
    assert not any(c & {"ship_medium_battery", "ship_heavy_battery", "ship_bb_medium_battery"}
                   for c in categories)
    defaults = m.hulls[TC]["default_modules"]
    for key in required:
        assert defaults.get(key, "empty") != "empty"
    for key, item in defaults.items():
        if item != "empty":
            assert m.modules[item]["category"] in layout[key]["allowed_module_categories"]["_items"]
    assert legal(m.hulls, m.modules, TC, [v for v in defaults.values() if v != "empty"])
    base = ["ship_fire_control_system_0", "cruiser_ship_engine_1", "ship_armor_cruiser_1"]
    for main in [k for k, item in m.modules.items() if item.get("category") in GUNS]:
        for tube in [k for k, item in m.modules.items() if item.get("category") == TORP]:
            for n in range(9):
                for guns in range(4):
                    fit = base + [main]*guns + [tube]*n
                    assert legal(m.hulls, m.modules, TC, fit) == (4 <= n and 1 <= guns <= 2 and n+guns <= 8)
    mixed = base + ["ship_light_battery_2", "ship_light_medium_battery_3", SEC] + ["ship_torpedo_3"]*4
    for parts in ([BELT, PLANE], ["ship_torpedo_3", PLANE], ["ship_torpedo_3"]*2):
        assert legal(m.hulls, m.modules, TC, mixed + parts)
    for parts in ([SEC], ["dp_ship_secondaries_3"], [PLANE]*2, [BELT]*2, ["ship_medium_battery_1"]):
        assert not legal(m.hulls, m.modules, TC, mixed + parts)
    dd = "ship_hull_light_4"
    parts = ["ship_light_battery_1", "ship_torpedo_1", "light_ship_engine_1"]
    for i in range(5):
        assert legal(m.hulls, m.modules, dd, parts + ["ship_depth_charge_1"]*i) == (i == 4)
    assert minimum(m, dd)[0] > minimum(m, "ship_hull_light_3")[0]
    for hull, h in m.hulls.items():
        if hull.startswith("ship_hull_") and h.get("archetype") and "module_slots" in h:
            assert not legal(m.hulls, m.modules, hull, [])
            must = {key for key, slot in slots(m, hull).items() if slot["required"] == "yes"}
            assert {"fixed_ship_engine_slot", "fixed_ship_battery_slot"} <= must, hull
    for kind in ("submarine", "carrier"):
        hs = clauses(Path(f"common/units/equipment/ship_hull_{kind}.txt"))["equipments"]
        for hull, h in hs.items():
            if hull.startswith("ship_hull_") and h.get("archetype") and "module_slots" in h:
                must = {key for key, slot in resolved_slots(hs, hull) if slot.get("required") == "yes"}
                assert "fixed_ship_engine_slot" in must, (hull, must)
                assert ("fixed_ship_torpedo_slot" if kind == "submarine" else "fixed_ship_deck_slot_1") in must


def category(hull, fit):
    if "hull_light" in hull:
        return "destroyer"
    if "cruiser" in hull:
        return ("heavy_cruiser" if any(k.startswith(("ship_medium_battery_", "ship_heavy_battery_"))
                                     for k in fit) else "light_cruiser")
    return "battle_cruiser" if any(k.startswith("ship_armor_bc_") for k in fit) else "battleship"


def minimum(m, hull):
    # All required slots, cheapest item per category, including low-tech fillers.
    by_cat = defaultdict(list)
    for k, module in m.modules.items():
        if "category" in module:
            by_cat[module["category"]].append(k)
    def price(k):
        q = m.modules[k]
        return (q.get("add_stats", {}).get(COST, 0), q.get("multiply_stats", {}).get(COST, 0), k)
    pool = [min(items, key=price) for items in by_cat.values()]
    return min((m.design(hull, fit, category(hull, fit))[COST], fit)
               for fit in arrangements(m, hull, pool, bare=True))


def rate(m, x, y):
    """Expected percent of starting target fleet HP lost over the first day."""
    d = m.defs
    ratio = y[COST] / x[COST]
    pos = positioning(d, x, y, ratio, 1)
    power = max(0, 1 - d["DAMAGE_PENALTY_ON_MINIMUM_POSITIONING"] * (1-pos))
    hp = sum(n*p*hit*(1+c*(severity-1)) for n, p, hit, c, severity in volleys(m, x, y))
    return hp * (1 - d["COMBAT_DAMAGE_RANDOMNESS"]/2) * power * ratio * 100 / y[HP]


def exchange(m, x, y):
    out, back = rate(m, x, y), rate(m, y, x)
    return out, back, out / back if back else 0


def extra(m, tier):
    """Additional weapons, hybrids, minimum outfits and special-project alternatives."""
    answers = designs(m, tier)
    dd, lc, ca, torp = [f"ship_{k}_{tier}" for k in ("light_battery", "light_medium_battery",
                                                     "medium_battery", "torpedo")]
    aa = f"ship_anti_air_{tier}"
    def add(name, hull, fit):
        answers[name] = m.design(hull, fit, category(hull, fit))
    for ar in range(1, tier+1):
        support = [f"cruiser_ship_engine_{tier}", f"ship_fire_control_system_{min(tier,3)}",
                   f"ship_radar_{tier}", aa, f"ship_armor_cruiser_{ar}", SEC]
        for name, guns in [("Two CL guns", [lc]*2 + [dd]*tier), ("Two CA guns", [ca]*2 + [aa]*tier),
                           ("CA secondary stack", [ca] + [SEC]*(tier+1))]:
            add(f"{name} A{ar}", f"ship_hull_cruiser_{tier}", support + [PLANE] + guns)
        if tier < 3:
            continue
        for label, weapons in [
                ("6", [dd, PLANE]), ("6 CL gun", [lc, PLANE]), ("5", [dd, dd, PLANE]),
                ("4 belt", [dd, dd, PLANE, BELT]), ("4 mixed", [dd, lc, PLANE, BELT]),
                ("4 CL guns", [lc, lc, PLANE, BELT]), ("4 utility", [dd, dd, PLANE, aa])]:
            name = f"TC {label} A{ar}"
            add(name, TC, support + weapons + [torp]*(8-len(weapons)))
        for label in ("6", "5", "4 mixed"):
            name = f"TC {label} A{ar}"
            for stat, change, suffix in [(SPEED, 1.15, "speed"), ("torpedo_attack", 1.1, "attack")]:
                x = answers[name].copy()
                x[stat] *= change
                answers[name+" "+suffix] = x
    for hull in [f"ship_hull_{kind}_{tier}" for kind in ("light", "cruiser", "heavy")] + (
            [TC, SH] if tier >= 3 else []):
        add("Minimum "+hull.removeprefix("ship_hull_"), hull, minimum(m, hull)[1])
    return answers


def matrix(old, new, path):
    all_fleets = []
    for m in (old, new):
        all_fleets.append({(tier, k): ship for tier in (2, 3, 4) for k, ship in extra(m, tier).items()})
    old_fleet, fleet = all_fleets
    assert fleet.keys() == old_fleet.keys()
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Shooter tier", "Shooter", "Opponent tier", "Opponent", "Old damage %/day",
                         "Old return %/day", "Old exchange", "Damage %/day", "Return %/day", "Exchange"])
        for a, b in itertools.product(fleet, repeat=2):
            values = exchange(old, old_fleet[a], old_fleet[b]) + exchange(new, fleet[a], fleet[b])
            writer.writerow([*a, *b, *(round(x, 5) for x in values)])
    print(len(fleet), "designs,", len(fleet)**2, "ordered pairs")


def outfits(m, hull, tier):
    """Scan all counts with representative current weapons, bare or full support, and refits."""
    fcs = f"ship_fire_control_system_{min(tier,3)}"
    pool = [f"ship_light_battery_{tier}", f"ship_torpedo_{tier}", f"hb_light_battery_{tier-1}",
            f"ship_light_medium_battery_{tier}", f"ship_medium_battery_{tier}", "ship_anti_air_1",
            f"bb_medium_battery_{tier-1}", f"ship_heavy_battery_{tier}", "ship_super_heavy_battery_1",
            PLANE, SEC, BELT]
    if "hull_light" in hull:
        engine = "light_ship_engine_"
        belts = [None]
        pool += [f"dp_light_battery_{tier}"]
    elif "cruiser" in hull:
        engine = "cruiser_ship_engine_"
        belts = [f"ship_armor_cruiser_{k}" for k in range(1, tier+1)]
    else:
        engine = "heavy_ship_engine_"
        belts = (["ship_armor_shbb"] if hull == SH else
                 [f"ship_armor_bb_{tier}", f"ship_armor_bc_{min(tier,3)}"])
    if hull == TC:
        pool += ["dp_ship_medium_1", f"dp_ship_secondaries_{tier}", "ship_oxigen_torpedo"]
    pool += [engine+str(tier), fcs, f"ship_radar_{tier}"]
    if belts[0]:
        pool.append(belts[0])
    # Armor versions have identical slot restrictions. Revalidate each refit separately.
    for parts in arrangements(m, hull, pool):
        counts = Counter(parts)
        for belt in belts:
            fit = tuple(belt if k == belts[0] else k for k in parts)
            yield fit
        # Also stress cheap engines and stripped electronics, obsolete tubes and DP mixes.
        if counts[f"ship_radar_{tier}"] or counts["ship_anti_air_1"] > 1:
            continue
        if "hull_light" in hull and fcs in parts:
            continue
        for old in (True, False):
            swaps = {engine+str(tier): engine+"1", fcs: "ship_fire_control_system_0"}
            if old:
                swaps.update({f"ship_light_battery_{tier}": "ship_light_battery_1",
                              f"ship_torpedo_{tier}": "ship_torpedo_1",
                              f"ship_heavy_battery_{tier}": "ship_heavy_battery_1"})
            else:
                swaps[SEC] = f"dp_ship_secondaries_{tier}"
            replacement = tuple(sorted(swaps.get(k, k) for k in parts))
            # Some special hulls accept DP secondaries only in the fixed position.
            if legal(m.hulls, m.modules, hull, replacement):
                yield replacement


def compact(fit):
    return ", ".join((f"{n}x " if n > 1 else "") + key for key, n in sorted(Counter(fit).items()))


def scan(m, tier, path, only=None):
    """Find cheap, lopsided and versatile builds. Recheck finalists with the casualty model."""
    fleet = m.fleet(tier)
    test = ["Gun DD", "Torp DD", "DD gun CL A1", "Mixed CL A1", f"Heavy CL A{tier}",
            "Light CA A1", f"Heavy CA A{tier}", "BB regular", "BB", "BC"]
    if tier >= 3:
        test += ["Torp cruiser A2", "SHBB 5"]
    hulls = [f"ship_hull_{kind}_{i}" for kind in ("light", "cruiser", "heavy") for i in range(1,tier+1)]
    if tier >= 3:
        hulls += [TC, SH, "ship_hull_cruiser_panzerschiff", "ship_hull_cruiser_coastal_defense_ship"]
    if tier == 4:
        hulls.append("ship_hull_heavy_modern")
    hulls.append("ship_hull_pre_dreadnought")
    total = 0
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Hull", "Fits tested", "Ranking", "Selected modules", "IC", "HP", "Speed",
                         "Armor", "Visibility", "Wins", *[n+" "+s for n in test for s in ("out", "in")]])
        for hull in hulls:
            if only and hull != only:
                continue
            best = {}
            seen = set()
            simple = minimum(m, hull)[1]
            for fit in itertools.chain([simple], outfits(m, hull, tier)):
                if fit in seen:
                    continue
                seen.add(fit)
                ship = m.design(hull, fit, category(hull, fit))
                assert min(ship[k] for k in (COST, HP, SPEED, "armor_value", "surface_visibility")) > 0, (hull, fit)
                # Special cruiser hulls fit BB turrets without a BB belt. Their protection
                # can be negative. Model the displayed modifier and keep these rows separate.
                floor = {"ship_hull_cruiser_panzerschiff": -.2,
                         "ship_hull_cruiser_coastal_defense_ship": -.1}.get(hull, 0)
                assert floor - 1e-8 <= ship[TD] < 1, (hull, fit, ship[TD])
                exchanges = [exchange(m, ship, fleet[k]) for k in test]
                wins = sum(r > 1 for _, _, r in exchanges)
                # Cap the value of one-sided victories and discount low-damage stalemates.
                index = sum(log(max(.1, min(4, r)*min(1, out/5))) for out, _, r in exchanges)
                ranks = {"Minimum cost": -ship[COST], "Most HP per IC": ship[HP]/ship[COST],
                         "Most favorable exchanges": wins + exp(index/len(test))/10,
                         "Best across targets": index}
                for key, (out, back, ratio) in zip(test, exchanges):
                    ranks["Highest damage to "+key] = out
                for key, score in ranks.items():
                    if key not in best or score > best[key][0]:
                        best[key] = (score, fit, ship, wins, exchanges)
            for label, (_, fit, ship, wins, exchanges) in best.items():
                stats = [ship[k] for k in (COST, HP, SPEED, "armor_value", "surface_visibility")]
                writer.writerow([hull, len(seen), label, compact(fit), *(round(v, 3) for v in stats),
                                 wins, *(round(z, 4) for pair in exchanges for z in pair[:2])])
            total += len(seen)
            print(tier, hull, len(seen), best["Most favorable exchanges"][3], "of", len(test), flush=True)
    print("Fits and comparisons", total, total*len(test))


def finalists(m, source, output):
    """Rebuild and compare the selected outfits within each tier, counting duplicates once."""
    ranked = []
    comparisons = 0
    for tier in (2, 3, 4):
        ships, labels, ranks = {}, {}, []
        with (source / f"tier-{tier}.csv").open(encoding="utf-8-sig") as file:
            for entry in csv.DictReader(file):
                row = {"Tier": tier}
                for k, v in entry.items():
                    k = k.replace("Wins", "Favorable exchanges")
                    for kind in ("Heavy CL", "Heavy CA"):
                        k = k.replace(f"{kind} A{tier} ", f"{kind} max ")
                    row[k] = v
                key = row["Hull"], row["Selected modules"]
                if key not in ships:
                    fit = []
                    for group in key[1].split(", "):
                        n, sep, part = group.partition("x ")
                        fit.extend([part]*int(n) if sep else [group])
                    ship = m.design(key[0], fit, category(key[0], fit))
                    for k, stat in zip(("IC", "HP", "Speed", "Armor", "Visibility"),
                                       (COST, HP, SPEED, "armor_value", "surface_visibility")):
                        assert abs(float(row[k]) - ship[stat]) < .00051, (key, k)
                    ships[key] = ship
                    labels[key] = f"F{len(ranked) + len(ranks) + 1:03d}"
                ranks.append((key, row))
        results = {}
        for key, x in ships.items():
            pairs = [(exchange(m, x, y), foe) for foe, y in ships.items() if foe != key]
            comparisons += len(pairs)
            worst, opponent = min(pairs, key=lambda item: item[0][2])
            results[key] = {"Fit ID": labels[key], "Other finalists": len(pairs),
                            "Ahead": sum(v[2] > 1.000001 for v, _ in pairs),
                            "Behind": sum(v[2] < .999999 for v, _ in pairs),
                            "Worst exchange vs": labels[opponent], "Worst out": round(worst[0], 4),
                            "Worst in": round(worst[1], 4)}
        for key, row in ranks:
            ranked.append({**row, **results[key]})
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=ranked[-1].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(ranked)
    print(comparisons, "same-tier finalist comparisons")


def probes(m):
    """Deliberate low-cost fits and high-performance alternatives at 1940 technology."""
    g = extra(m, 3)
    for kind in ("light", "cruiser", "heavy"):
        for tier in (1, 2, 4):
            hull = f"ship_hull_{kind}_{tier}"
            fit = minimum(m, hull)[1]
            g[f"Minimum {kind}_{tier}"] = m.design(hull, fit, category(hull, fit))
    for tier in (1, 2, 3):
        parts = ["light_ship_engine_1", "ship_light_battery_3", "ship_radar_3"] + [
            "ship_torpedo_3"] * (4 if tier == 3 else 3)
        g[f"DD {tier} refit"] = m.design(f"ship_hull_light_{tier}", parts, "destroyer")
    for name, guns in [("DD", ["ship_light_battery_3"]*2),
                       ("mixed", ["ship_light_battery_3", "ship_light_medium_battery_3"]),
                       ("CL", ["ship_light_medium_battery_3"]*2)]:
        for oxygen in (False, True):
            tube = "ship_oxigen_torpedo" if oxygen else "ship_torpedo_3"
            parts = ["cruiser_ship_engine_3", "ship_radar_3", "ship_fire_control_system_3",
                     "ship_armor_cruiser_1", SEC, PLANE] + guns + [tube]*4
            k = f"Hybrid {name}" + (" oxygen" if oxygen else "")
            g[k] = m.design(TC, parts, "light_cruiser")
            boost = g[k].copy()
            boost[SPEED] *= 1.15
            g[k+" speed"] = boost
    return g


def trial_cases():
    for ship in ("TC 6 A1", "TC 5 A1", "TC 4 belt A1", "Torp cruiser A2"):
        for enemy in ("Gun DD", "DD gun CL A1", "Mixed CL A1", "Heavy CL A3", "Heavy CA A3",
                      "BB regular", "BB", "SHBB 5"):
            yield ship, enemy
    for ship in ("TC 6 A1 speed", "TC 6 A1 attack", "Hybrid DD", "Hybrid mixed",
                 "Hybrid CL oxygen", "Hybrid CL oxygen speed"):
        for enemy in ("Torp DD", "DD gun CL A1", "Two CL guns A1", "Heavy CL A3", "Heavy CA A1",
                      "CA secondary stack A1", "BB"):
            yield ship, enemy
    for ship in ("Minimum light_1", "Minimum light_4", "DD 1 refit", "DD 3 refit", "Torp DD"):
        for enemy in ("Gun DD", "DD gun CL A1", "BB regular", "SHBB 5"):
            yield ship, enemy
    for ship in ("Minimum cruiser_3", "Minimum heavy_4", "Minimum torpedo_cruiser",
                 "Minimum super_heavy_1", "SHBB 1 lean"):
        for enemy in ("Heavy CL A3", "Heavy CA A3", "BB"):
            yield ship, enemy
    for enemy in ("SHBB 3 bulges", "SHBB 5", "SHBB 5 bulges", "SHBB 7", "SHBB 8"):
        yield "Torp DD", enemy


def trials(old, new, n, path):
    initial, current = probes(old), probes(new)
    count = 0
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Version", "First", "Second", "Trials", "First count", "Second count",
                         "Hours", "Enemy HP lost %", "Own HP lost %", "Mean enemy sunk",
                         "Mean own sunk", "Any enemy sunk %", "Neither loses a ship %"])
        for index, (a, b) in enumerate(dict.fromkeys(trial_cases())):
            same = initial[a] == current[a] and initial[b] == current[b]
            for label, model, fleet in ([("Both", new, current)] if same else
                                        [("Before", old, initial), ("After", new, current)]):
                for row in sample(model, fleet[a], fleet[b], n, .25, True, 900+index):
                    writer.writerow([label, a, b, n, *row])
                count += n
    print(count, "independent engagements")


def stress(m, path, n):
    """Targeted follow-up to the broad search. Vary concentration, engine and project equipment."""
    g = probes(m)
    for tube in ("ship_torpedo_1", "ship_oxigen_torpedo"):
        g["Early DD " + tube] = m.design("ship_hull_light_1",
            ["light_ship_engine_1", "ship_rocket_arty"] + [tube]*3, "destroyer")
    g["Hybrid CA"] = m.design("ship_hull_cruiser_3",
        ["cruiser_ship_engine_3", PLANE, "ship_armor_cruiser_1", "ship_fire_control_system_3",
         "ship_radar_3", SEC] + ["ship_medium_battery_3"]*3 + ["ship_torpedo_3"]*2, "heavy_cruiser")
    g["BC anti-cruiser"] = m.design("ship_hull_heavy_3",
        ["heavy_ship_engine_3", PLANE, "ship_anti_air_1", "ship_armor_bc_3", "ship_heavy_battery_3",
         "ship_fire_control_system_3", "ship_radar_3"] + ["bb_medium_battery_2"]*2 + [SEC]*3, "battle_cruiser")
    late = extra(m, 4)
    for name, belt, mains, tubes, engine in [
            ("Modern BC", "bc_3", 1, 4, "heavy_ship_engine_4"),
            ("Modern BC nuclear", "bc_3", 1, 4, "heavy_ship_nuclear_engine_1"),
            ("Modern BC two tubes", "bc_3", 1, 2, "heavy_ship_engine_4"),
            ("Modern BB three", "bb_4", 3, 0, "heavy_ship_engine_4"),
            ("Modern BB five", "bb_4", 5, 0, "heavy_ship_engine_4"),
            ("Modern BB five nuclear", "bb_4", 5, 0, "heavy_ship_nuclear_engine_1")]:
        fit = [engine, PLANE, "ship_anti_air_1", "ship_armor_"+belt, "ship_fire_control_system_3",
               "ship_radar_4"] + ["ship_heavy_battery_4"]*mains + [SEC]*(8-mains-tubes) + ["ship_torpedo_4"]*tubes
        late[name] = m.design("ship_hull_heavy_modern", fit, category("ship_hull_heavy_modern", fit))
    cases = []
    for name in ("Modern BC", "Modern BC nuclear", "Modern BC two tubes"):
        for enemy in ("BB regular", "BB", "BB bulges", "Modern BB three", "Modern BB five",
                      "SHBB 5", "Torp DD", "Modern BB five nuclear"):
            cases.append((4, name, enemy, .25))
    for name in ("Early DD ship_torpedo_1", "Early DD ship_oxigen_torpedo"):
        for enemy in ("Gun DD", "DD gun CL A1", "BB regular", "SHBB 5"):
            cases.append((3, name, enemy, .25))
    for name in ("Hybrid CL oxygen", "Hybrid CL oxygen speed", "Hybrid CA"):
        for enemy in ("Hybrid CA", "BC anti-cruiser", "DD gun CL A1", "Heavy CL A3", "Torp DD"):
            if name != enemy:
                cases.append((3, name, enemy, .25))
    for name in ("TC 6 A1", "TC 6 A1 speed", "TC 6 A1 attack", "Torp cruiser A2", "Torp DD"):
        for enemy in ("SHBB 5", "Heavy CL A3", "BB regular"):
            for focus in (0, .25, .50):
                cases.append((3, name, enemy, focus))
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["Tier", "First", "Second", "Trials", "Focus", "First IC", "Second IC", "First count",
                    "Second count", "Hours", "Enemy HP lost %", "Own HP lost %", "Mean enemy sunk",
                    "Mean own sunk", "Any enemy sunk %", "Neither loses a ship %"])
        for index, (tier, a, b, focus) in enumerate(cases):
            fleet = late if tier == 4 else g
            x, y = fleet[a], fleet[b]
            for row in sample(m, x, y, n, focus, True, 3001+index):
                w.writerow([tier, a, b, n, focus, round(x[COST], 2), round(y[COST], 2), *row])
    print(len(cases)*n, "follow-up engagements")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--matrix", type=Path)
    parser.add_argument("--trials", type=Path)
    parser.add_argument("--stress", type=Path)
    parser.add_argument("--repeats", type=int, default=1000)
    parser.add_argument("--scan", type=Path, help="Existing directory for the three tier summaries")
    parser.add_argument("--finalists", type=Path, help="Combined output after --scan")
    args = parser.parse_args()
    if (args.matrix or args.trials) and not args.before:
        parser.error("Pass --before with the earlier mod tree for a comparison")
    if args.repeats < 1:
        parser.error("Use a positive repeat count")
    if args.finalists and not args.scan:
        parser.error("Pass --scan DIRECTORY with --finalists FILE")
    current = Model(Path("."))
    check_slots(current)
    check_roles(current)
    print("Hull and role checks passed")
    if args.stress:
        stress(current, args.stress, args.repeats)
    if args.before:
        old = Model(args.before)
        if args.matrix:
            matrix(old, current, args.matrix)
        if args.trials:
            trials(old, current, args.repeats, args.trials)
    if args.scan:
        for i in (2, 3, 4):
            scan(current, i, args.scan / f"tier-{i}.csv")
        if args.finalists:
            finalists(current, args.scan, args.finalists)


if __name__ == "__main__":
    main()
