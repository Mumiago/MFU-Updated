"""Model MFU opening damage rates. Use --before PATH to compare with a saved tree.

Run from the mod root. No game files are modified. Outcomes assume equal IC, exposed
targets, equal positioning and basic gunnery/torpedo tech. They exclude critical
rolls, weather, screening, retreat, aircraft, doctrines and officer effects.
"""
import argparse
import csv
import itertools
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path


def clauses(path, *, repeated=()):
    """Read the subset of Clausewitz syntax used in the ship and MIO definitions."""
    text = path.read_text(encoding="utf-8-sig")
    tokens = [s for s in re.findall(r'#[^\n]*|"[^"]*"|[{}=<>]|[^\s{}=<>#"]+', text)
              if not s.startswith("#")]
    pos = 0

    def group():
        nonlocal pos
        data = {}
        while pos < len(tokens) and tokens[pos] != "}":
            name = tokens[pos]
            pos += 1
            if pos == len(tokens) or tokens[pos] not in ("=", "<", ">"):
                data.setdefault("_items", []).append(name)
                continue
            op, value = tokens[pos:pos+2]
            pos += 2
            if value == "{":
                value = group()
                assert tokens[pos] == "}", (path, name)
                pos += 1
            else:
                try:
                    value = float(value)
                except ValueError:
                    pass
            if name in repeated or name in ("module_count_limit", "trait", "add_trait", "override_trait",
                        "can_convert_from", "path", "create_equipment_variant"):
                data.setdefault(name, []).append(value)
            else:
                data[name if op == "=" else name + op] = value
        return data

    result = group()
    assert pos == len(tokens), (path, pos)
    return result


def numeric(d):
    return {k: v for k, v in d.items() if isinstance(v, float)}


def navy_defines(path):
    clean = re.sub(r"--.*", "", path.read_text(encoding="utf-8-sig"))

    def array(name):
        values = re.search(r"\b" + name + r"\s*=\s*\{([^}]+)\}", clean)[1]
        return [float(v) for v in values.split(",") if v.strip()]

    ratios, damage, critical = [array(k) for k in (
        "NAVY_PIERCING_THRESHOLDS", "NAVY_PIERCING_THRESHOLD_DAMAGE_VALUES",
        "NAVY_PIERCING_THRESHOLD_CRITICAL_VALUES")]
    assert len(ratios) == len(damage) == len(critical)
    assert ratios[-1] == 0 and all(a > b for a, b in zip(ratios, ratios[1:]))
    values = {k: float(v) for k, v in re.findall(r"^\s*(\w+)\s*=\s*(-?[\d.]+)\s*,", clean, re.M)}
    return values, list(zip(ratios, damage)), array("BASE_GUN_COOLDOWNS"), array("GUN_HIT_PROFILES")


def load_tree(root):
    equipment = root / "common/units/equipment"
    hulls = {}
    for kind in ("light", "cruiser", "heavy"):
        hulls.update(clauses(equipment / f"ship_hull_{kind}.txt")["equipments"])
    modules = clauses(equipment / "modules/00_ship_modules.txt")["equipment_modules"]
    return hulls, modules


def resolved_slots(hulls, kind):
    """Resolve whole-layout inheritance as well as individual slots and aliases."""
    hull = hulls[kind]
    base = hulls[hull["archetype"]]
    slots = hull["module_slots"]
    if slots == "inherit":
        slots = base["module_slots"]
    for key, slot in slots.items():
        owner, name = slots, key
        while isinstance(slot, str):
            if slot == "inherit":
                owner = base["module_slots"]
            else:
                name = slot
            slot = owner[name]
        yield key, slot


def legal(hulls, modules, kind, parts):
    """Match module categories to mandatory and optional slots, including aliases."""
    hull = hulls[kind]
    base = hulls[hull["archetype"]]
    cats = Counter(modules[k]["category"] for k in parts)
    for k in parts:
        if set(modules[k].get("forbid_module_categories", {}).get("_items", [])) & cats.keys():
            return False
    for limit in base.get("module_count_limit", []) + hull.get("module_count_limit", []):
        n = cats[limit["category"]]
        if n >= limit.get("count<", 999) or n <= limit.get("count>", -1):
            return False
    choices = []
    for key, slot in resolved_slots(hulls, kind):
        allowed = set(slot["allowed_module_categories"]["_items"]) & cats.keys()
        choices.append((slot["required"] == "yes", sorted(allowed)))
    choices.sort(key=lambda t: (not t[0], len(t[1])))

    @lru_cache(None)
    def fit(i, remaining):
        if i == len(choices):
            return not any(remaining)
        must, allowed = choices[i]
        counts = dict(zip(cats, remaining))
        for cat in allowed:
            if counts[cat]:
                counts[cat] -= 1
                if fit(i+1, tuple(counts.values())):
                    return True
                counts[cat] += 1
        return not must and fit(i+1, remaining)

    return fit(0, tuple(cats.values()))


class Model:
    def __init__(self, root):
        self.hulls, self.modules = load_tree(root)
        self.defs, self.curve, self.cooldowns, self.profiles = navy_defines(root / "common/defines/00_defines.lua")
        self.tech = clauses(root / "common/technologies/MTG_naval.txt")["technologies"]
        self.max_belt = 4 if "ship_armor_bb_4" in self.modules else 3

    def design(self, hull_id, parts, category):
        if not legal(self.hulls, self.modules, hull_id, parts):
            raise ValueError(f"Check slots for {hull_id} {parts}")
        hull = self.hulls[hull_id]
        stats = Counter({**numeric(self.hulls[hull["archetype"]]), **numeric(hull)})
        factors, avg, count = Counter(), Counter(), Counter()
        for k in parts:
            m = self.modules[k]
            stats.update(m.get("add_stats", {}))
            factors.update(m.get("multiply_stats", {}))
            average = m.get("add_average_stats", {})
            avg.update(average)
            count.update(average.keys())
        for k in avg:
            stats[k] += avg[k]/count[k]
        for k in factors:
            stats[k] *= 1 + factors[k]
        for tech in ("early_ship_hull_heavy", "early_ship_hull_cruiser", "basic_torpedo"):
            for k, v in self.tech[tech].get(category, {}).items():
                if k == "naval_torpedo_hit_chance_factor":
                    stats[k] += v
                elif k in ("hg_attack", "lg_attack", "torpedo_attack"):
                    stats[k] *= 1+v
        return stats

    def damage(self, x, y):
        d = self.defs
        profile = (y["surface_visibility"]*d["HIT_PROFILE_MULT"] /
                   (d["HIT_PROFILE_SPEED_BASE"]+y["naval_speed"]*d["HIT_PROFILE_SPEED_FACTOR"]))
        factors = ["naval_heavy_gun_hit_chance_factor", "naval_torpedo_hit_chance_factor",
                   "naval_light_gun_hit_chance_factor"]
        components = []
        for j, weapon in enumerate(("hg", "torpedo", "lg")):
            hit = d["COMBAT_BASE_HIT_CHANCE"]*(1+x[factors[j]])*min(1, (profile/self.profiles[j])**2)
            hit = max(d["COMBAT_MIN_HIT_CHANCE"], hit)
            if weapon == "torpedo":
                mult = 1-y["naval_torpedo_damage_reduction_factor"]
            else:
                ratio = x[weapon+"_armor_piercing"]/y["armor_value"]
                step = next(m for t, m in self.curve if ratio+1e-8 >= t)
                mult = step*(1+d["COMBAT_ARMOR_PIERCING_DAMAGE_REDUCTION"]*max(0, 1-ratio))
            components.append(max(0, x[weapon+"_attack"])*hit*mult*24/self.cooldowns[j]*d["COMBAT_DAMAGE_TO_STR_FACTOR"])
        return sum(components)*100*y["build_cost_ic"]/(x["build_cost_ic"]*y["max_strength"])

    def fight(self, x, y):
        out, inc = self.damage(x, y), self.damage(y, x)
        return out, inc, out/inc

    def fleet(self, i):
        fleet = {}
        aa = f"ship_anti_air_{i}"
        sec = "ship_secondaries_2"
        hs = f"bb_medium_battery_{i-1}"
        floatplane = "ship_airplane_launcher_2"
        belt = "ship_heavy_torpedo_bulges"
        dd, hc, lc = (f"ship_{k}_battery_{i}" for k in ("light", "medium", "light_medium"))
        torp = f"ship_torpedo_{i}"
        base = [aa, f"ship_fire_control_system_{min(i,3)}", f"ship_radar_{i}"]

        def add(label, kind, category, parts, hull=None):
            hull = hull or f"ship_hull_{kind}_{i}"
            parts = base + [f"{kind}_ship_engine_{i}"] + parts
            fleet[label] = self.design(hull, parts, category)

        for name, guns in [("Gun DD", [dd]*(i+1)+[torp]), ("Torp DD", [dd]+[torp]*(i+1)),
                           ("Heavy DD", [f"hb_light_battery_{i-1}"]*(i+1)+[torp])]:
            add(name, "light", "destroyer", guns)
        for ar in range(1, i+1):
            armor = [f"ship_armor_cruiser_{ar}", sec]
            n = i+2
            for name, guns in [("DD gun CL", [dd]*n), ("Heavy CL", [lc]*n),
                               ("Mixed CL", [lc]+[dd]*(n-1)), ("Torp CL", [dd]+[torp]*(n-1)),
                               ("Heavy CA", [hc]*n), ("Light CA", [hc]+[aa]*(n-1)),
                               ("Torp CA", [hc]+[torp]*3+[aa]*(n-4))]:
                cat = "heavy_cruiser" if hc in guns else "light_cruiser"
                add(f"{name} A{ar}", "cruiser", cat, armor+[floatplane]+guns)
            add(f"Heavy CL A{ar} bulges", "cruiser", "light_cruiser", armor+[belt]+[lc]*n)
            if i >= 3:
                add(f"Torp cruiser A{ar}", "cruiser", "light_cruiser",
                    armor+[dd]+[torp]*7, "ship_hull_torpedo_cruiser")
        for cat, kind in [("battleship", "BB"), ("battle_cruiser", "BC")]:
            ar = min(i, self.max_belt if kind == "BB" else 3)
            for label, protection in [("", hs), (" bulges", belt), (" regular", sec)]:
                add(kind+label, "heavy", cat, [f"ship_armor_{kind.lower()}_{ar}", sec,
                    floatplane, protection]+[f"ship_heavy_battery_{i}"]*(i+1))
        if i >= 3:
            for n in range(1, 9):
                for bulge in range(2):
                    if n+bulge > 8:
                        continue
                    fit = ["ship_armor_shbb", sec]+["ship_super_heavy_battery_1"]*n+[belt]*bulge
                    if n+bulge < 8:
                        fit += [floatplane]+[aa]*(7-n-bulge)
                    add(f"SHBB {n}"+(" bulges" if bulge else ""), "heavy", "battleship", fit,
                        "ship_hull_super_heavy_1")
            fleet["SHBB 1 lean"] = self.design("ship_hull_super_heavy_1", base[1:]+[
                "ship_armor_shbb", "ship_super_heavy_battery_1", floatplane, f"heavy_ship_engine_{i}"], "battleship")
        return fleet


def traits(root, country="00_generic"):
    base = "common/military_industrial_organization/organizations/"
    names = {"00_generic": "generic_battle_line_ship_organization",
             "USA": "USA_norfolk_naval_yard_organization", "JAP": "JAP_kure_arsenal_organization",
             "ENG": "ENG_cammell_laird_organization"}
    org = clauses(root / base / (country+"_organization.txt"))[names[country]]
    result = traits(root) if org.get("include") == names["00_generic"] else {}
    for kind in ("trait", "add_trait", "override_trait"):
        for t in org.get(kind, []):
            assert (t["token"] in result) == (kind == "override_trait"), (country, kind, t["token"])
            result.setdefault(t["token"], {}).update(t)
    return result


HEAVY = "mio_cat_eq_all_battleship"
CRUISER = "mio_cat_eq_all_cruiser"
EXTERNAL = "generic_mio_trait_external_armor_belt"
DISCOUNT = "mfu_naval_external_heavy_discount"


def with_mio(design, tree, *tokens, equipment=HEAVY):
    """Apply the shared choice and any linked bonus for the requested hull group."""
    values = Counter()
    selected = dict.fromkeys(name if name in tree else "generic_mio_trait_"+name for name in tokens)
    if EXTERNAL in selected and DISCOUNT in tree:
        selected[DISCOUNT] = None
    for key in selected:
        if equipment in tree[key]["limit_to_equipment_type"]["_items"]:
            values.update(numeric(tree[key]["equipment_bonus"]))
    new = design.copy()
    for stat, change in values.items():
        new[stat] *= 1+change
    return new


def bb_test(model, i, plate):
    support = (["ship_secondaries_1", "ship_airplane_launcher_1", "ship_secondaries_1"] if i == 1
               else ["ship_secondaries_2", "ship_airplane_launcher_2", f"bb_medium_battery_{i-1}"])
    return model.design(f"ship_hull_heavy_{i}", [f"ship_anti_air_{i}",
        f"ship_fire_control_system_{min(i,3)}", f"ship_radar_{i}", f"heavy_ship_engine_{i}",
        *support, f"ship_armor_bb_{plate}"] + [f"ship_heavy_battery_{i}"]*max(i+1, 3), "battleship")


def early_comparisons(model, tree):
    """Vary the target belt, with stock guns and no target MIO. Both hulls take three guns."""
    for tier in (1, 2):
        ship = bb_test(model, tier, tier)
        fits = [with_mio(ship, tree, "primary_battery_layout", *choice) for choice in
                ((), ("super_heavy_shells",), ("high_velocity_guns",))]
        for belt in range(1, 5):
            target = bb_test(model, 3-tier, belt)
            base, attack, pierce = [model.fight(x, target)[2] for x in fits]
            yield (tier, 3-tier, belt, target["armor_value"], ship["hg_armor_piercing"],
                   fits[2]["hg_armor_piercing"], base, attack, pierce,
                   100*(attack/base-1), 100*(pierce/base-1))


def comparisons(model, fleets, tree, extra=()):
    for i, fleet in fleets.items():
        ship = fleet["BB"]
        tests = {f"BB {j}": fleets[j]["BB"] for j in fleets}
        if i >= 3:
            tests["BB 3 armor IV"] = bb_test(model, 3, 4)
            tests["SHBB 5 bulges"] = fleet["SHBB 5 bulges"]
        tests["BC"] = fleet["BC"]
        tests["Heavy CA"] = fleet[f"Heavy CA A{i}"]
        tests["Light CA"] = fleet["Light CA A1"]
        variants = [("external_armor_belt",), ("external_armor_belt", "super_heavy_shells"),
                    ("external_armor_belt", "high_velocity_guns"), ("internal_armor_belt",),
                    ("internal_armor_belt", "high_velocity_guns")]
        for name, target in tests.items():
            outcomes = [model.fight(with_mio(ship, tree, "primary_battery_layout",
                                            "advanced_hydrodynamic_design", *v, *extra), target)[2]
                        for v in variants]
            yield i, name, outcomes[0], *(100*(e/outcomes[0]-1) for e in outcomes[1:])


def check_tree(tree, country):
    """Enumerate legal choices, assuming the national focus conditions have been met."""
    helper = tree[DISCOUNT]
    assert helper["visible"] == {"always": "no"}
    assert helper["limit_to_equipment_type"]["_items"] == [HEAVY]
    assert helper["equipment_bonus"] == {"build_cost_ic": -0.03}
    assert tree[EXTERNAL]["on_complete"]["hidden_effect"]["mfu_naval_apply_external_discount"] == "yes"
    shared = {"generic_mio_trait_advanced_hydrodynamic_design", EXTERNAL,
              "generic_mio_trait_internal_armor_belt", "mfu_naval_compartmentation"}
    assert {k for k, node in tree.items()
            if set(node["limit_to_equipment_type"]["_items"]) == {HEAVY, CRUISER}} == shared
    assert tree["generic_mio_trait_advanced_armor_design"]["limit_to_equipment_type"]["_items"] == [CRUISER]
    dummy = Counter(build_cost_ic=100, armor_value=100, naval_speed=100)
    for category, price in ((HEAVY, 97), (CRUISER, 100)):
        test = with_mio(dummy, tree, "advanced_hydrodynamic_design",
                        EXTERNAL, "advanced_armor_design", equipment=category)
        assert round(test["build_cost_ic"], 4) == price
        assert round(test["naval_speed"], 4) == 107.5
        assert round(test["armor_value"], 4) == (112.5 if category == CRUISER else 105)

    # This trait is granted by script, never bought on the visible tree.
    tree = {k: v for k, v in tree.items() if k != DISCOUNT}
    def links(token, field):
        return set(tree[token].get(field, {}).get("_items", []))

    positions = {}
    for key, node in tree.items():
        pos = node["position"]
        x, y = pos["x"], pos["y"]
        assert not node.get("relative_position_id") and 0 <= x <= 8 and 0 <= y <= 4
        assert (x, y) not in positions, (country, key, positions.get((x, y)))
        positions[x, y] = key
        for parent in links(key, "all_parents") | links(key, "any_parent"):
            assert tree[parent]["position"]["y"] + 1 == y, (country, key, parent)
        for other in links(key, "mutually_exclusive"):
            assert key in links(other, "mutually_exclusive"), (country, key, other)
        if key not in shared:
            assert node["limit_to_equipment_type"]["_items"] in ([HEAVY], [CRUISER])
    states = {frozenset()}
    for pos, key in sorted(positions.items(), key=lambda item: item[0][1]):
        parents = links(key, "any_parent")
        states |= {s | {key} for s in states if links(key, "all_parents") <= s
                   and (not parents or parents & s) and not links(key, "mutually_exclusive") & s}
    assert set().union(*states) == set(tree), country
    # Identify choices by trait, so a change to the diagram cannot change the comparison.
    groups = [
        ("generic_mio_trait_external_armor_belt", "generic_mio_trait_internal_armor_belt",
         "mfu_naval_compartmentation"),
        ("generic_mio_trait_super_heavy_shells", "generic_mio_trait_high_velocity_guns",
         "generic_mio_trait_semi_armor_piercing_shells"),
        ("generic_mio_trait_anti_air_layout", "generic_mio_trait_hardened_critical_components",
         "generic_mio_trait_secondary_fire_director_control"),
        ("generic_mio_trait_gyro_stabilized_mounts", "mfu_mio_trait_cruiser_piercing"),
    ]
    for group in groups:
        assert all(len(s.intersection(group)) <= 1 for s in states)
        row = {tree[t]["position"]["y"] for t in group}
        xs = [tree[t]["position"]["x"] for t in group]
        assert len(row) == 1
        assert all(t in group for (x, y), t in positions.items() if y in row and min(xs) < x < max(xs))
    for combo in itertools.product(*groups):
        assert any(set(combo) <= s for s in states), (country, combo)
    for belt, guns in itertools.product(groups[0], groups[3]):
        assert any({belt, guns, "generic_mio_trait_advanced_armor_design"} <= s for s in states)
    print(country, len(tree), "reachable traits, 27 heavy-hull combinations and six cruiser protection routes")


def check_battleship_classification(root, model):
    """A legal armor slot alone does not make the design a battleship."""
    path = root / "common/units/battleship.txt"
    assert path.is_file(), "The base game's battleship definition omits Armor IV"
    bb = clauses(path)["sub_units"]["battleship"]
    assert bb["active"] == "yes" and bb["need_equipment"] == {"ship_hull_heavy": 1}
    belts = {name for name in model.modules if name.startswith("ship_armor_bb_")}
    belts.add("ship_armor_shbb")
    accepted = bb["need_equipment_modules"]["any"]
    assert accepted == dict.fromkeys(belts, 1), ("Battleship armor requirements", belts, accepted)
    print("Verified battleship classification for all BB and SHBB belts")


def check_balance(model, fleets, mio_results):
    """Check the Armor IV rush and the intended gun choices on current files."""
    armor_id = "advanced_heavy_armor_scheme"
    armor = model.tech[armor_id]
    hull = model.tech["advanced_ship_hull_heavy"]
    parents = [name for name, tech in model.tech.items() if isinstance(tech, dict)
               and any(p["leads_to_tech"] == armor_id for p in tech.get("path", []))]
    unlocks = [name for name, tech in model.tech.items() if isinstance(tech, dict)
               and "ship_armor_bb_4" in tech.get("enable_equipment_modules", {}).get("_items", [])]
    assert parents == ["improved_heavy_armor_scheme"] and unlocks == [armor_id]
    assert not any(key in armor for key in ("dependencies", "allow", "allow_branch"))
    assert armor["start_year"] < hull["start_year"] and armor["research_cost"] < hull["research_cost"]
    assert armor["xp_research_type"] == "navy"
    for kind in ("ship_hull_pre_dreadnought", "ship_hull_heavy_1", "ship_hull_heavy_2",
                 "ship_hull_heavy_3", "ship_hull_heavy_4", "ship_hull_heavy_modern"):
        parts = ["ship_armor_bb_4", "ship_heavy_battery_1", "heavy_ship_engine_1",
                 "ship_fire_control_system_0", "ship_anti_air_1", "ship_anti_air_1",
                 "ship_anti_air_1", "ship_anti_air_1"]
        assert legal(model.hulls, model.modules, kind, parts), kind
    # A stock ship now has the former Defense 5 armor. On the lightest BB I
    # belt the BB II gun has 73.8 piercing against 73.7 armor, not 67.
    early = list(early_comparisons(model, traits(Path("."))))
    assert len(early) == 8
    for src, dst, plate, armor, ap, *_, attack, piercing in early:
        if (src, dst, plate) == (2, 1, 1):
            assert (round(armor, 2), round(ap, 2)) == (73.7, 73.8)
        assert piercing > attack, (src, dst, plate, attack, piercing)
    print("Verified Armor IV on all six standard hulls and eight early BB matchups")
    regular, rushed = fleets[3]["BB"], bb_test(model, 3, 4)
    assert regular["armor_value"] < rushed["armor_value"] and regular["build_cost_ic"] == rushed["build_cost_ic"]
    print("BB III opening exchanges with Armor III and IV")
    for name, target in [("BB III", regular), ("BB IV", fleets[4]["BB"]),
                         ("BC III", fleets[3]["BC"]), ("SHBB 5 bulges", fleets[3]["SHBB 5 bulges"])]:
        before, after = model.fight(regular, target), model.fight(rushed, target)
        assert after[2] >= before[2], (name, before, after)
        print(name, round(before[2], 3), round(after[2], 3))
    for org, tier, target, _, attack, piercing, *_ in mio_results:
        # As in the previous Defense 5 benchmark, BB IV benefits more
        # from piercing against an 88-armor BB III even with its stock belt.
        prefer_piercing = (target.startswith("SHBB") or target.startswith("BB") and
                           (int(target.split()[1]) >= tier or target.endswith("armor IV")
                            or (tier == 4 and target == "BB 3")))
        assert (piercing > attack if prefer_piercing else attack > piercing), (org, tier, target)
    print("Verified gun choices:", len(mio_results))
    for tier in (3, 4):
        ships = fleets[tier]
        sh, bb, bc = (ships[key] for key in ("SHBB 5 bulges", "BB", "BC"))
        assert model.fight(sh, bb)[2] > model.fight(sh, bc)[2] > 1
        assert model.fight(bb, ships["SHBB 1 lean"])[2] > 1
        assert model.fight(bb, bc)[2] > 1
    print("Capital ship matchup checks passed")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, help="Pre-edit mod directory")
    parser.add_argument("--csv", type=Path, help="Write full before/after matchup grid")
    parser.add_argument("--mio", type=Path, help="Write Battle Line trait comparisons")
    parser.add_argument("--early", type=Path, help="Write BB I and II gun choices against all four belts")
    parser.add_argument("--check", action="store_true", help="Check research and balance targets")
    args = parser.parse_args()
    root = Path(".")
    current = Model(root)
    tiers = (2, 3, 4)
    fleets = {i: current.fleet(i) for i in tiers}
    print("Validated designs:", sum(map(len, fleets.values())))
    mio_results = []
    for country in ("00_generic", "USA", "JAP", "ENG"):
        tree = traits(root, country)
        if args.check:
            check_tree(tree, country)
        extra = (("combat_information_center", "hardened_critical_components",
                  "ENG_mio_trait_super_charges") if country == "ENG" else ())
        print(country, "tier, target, external exchange, attack %, piercing %, internal %, internal + piercing %")
        for i, name, base, *deltas in comparisons(current, fleets, tree, extra):
            print(i, name, round(base, 3), *(round(p, 1) for p in deltas))
            mio_results.append([country, i, name, round(base, 5), *(round(p, 3) for p in deltas)])
    if args.check:
        check_battleship_classification(root, current)
        check_balance(current, fleets, mio_results)
    if args.early:
        with args.early.open("w", newline="", encoding="utf-8-sig") as file:
            table = csv.writer(file)
            table.writerow(["Attacking BB tier", "Target BB tier", "Target belt", "Target armor",
                            "Base piercing", "Upgraded piercing", "Primary Battery Layout exchange",
                            "Attack exchange", "Piercing exchange", "Attack change %", "Piercing change %"])
            for row in early_comparisons(current, traits(root)):
                table.writerow([round(value, 5) for value in row])
    if args.mio:
        with args.mio.open("w", newline="", encoding="utf-8-sig") as file:
            table = csv.writer(file)
            table.writerow(["MIO", "BB tier", "Target", "External armor baseline exchange",
                            "Super Heavy Shells change %", "High Velocity Guns change %",
                            "Internal Armor Belt change %", "Internal + High Velocity change %"])
            table.writerows(mio_results)
    if args.csv:
        if not args.before:
            parser.error("--csv requires --before")
        old = Model(args.before)
        with args.csv.open("w", newline="", encoding="utf-8-sig") as file:
            table = csv.writer(file)
            table.writerow(["Tier", "First fleet", "Second fleet", "Before enemy HP lost % per day",
                            "Before own HP lost % per day", "Before equal IC exchange",
                            "After enemy HP lost % per day", "After own HP lost % per day",
                            "After equal IC exchange"])
            for i, fleet in fleets.items():
                previous = old.fleet(i)
                for a, b in itertools.product(fleet, repeat=2):
                    values = old.fight(previous[a], previous[b])+current.fight(fleet[a], fleet[b])
                    table.writerow([i, a, b, *(round(x, 5) for x in values)])


if __name__ == "__main__":
    run()
