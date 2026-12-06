"""Task 8A tests: the gun copy model (spec 13.2, 13.2.11; ruling of 2026-12-03).
All reads go through the pristine dataset, never the live tree."""
import copy
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_guns  # noqa: E402
import tc_model  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

PLAIN = ("armor",)
MEDIUM = "tank_medium_main_armament"
HEAVY = "tank_heavy_main_armament"
VERY_HEAVY = "tank_very_heavy_main_armament"

VARIANT_ONLY_8 = (
    "tank_anti_air_cannon", "tank_anti_air_cannon_2", "tank_anti_air_cannon_3", "tank_early_heavy_howitzer",
    "tank_heavy_howitzer", "tank_heavy_rocket_mortar", "tank_medium_howitzer", "tank_medium_howitzer_2",
)
FAMILY_GUNS = {
    MEDIUM: ("tank_high_velocity_cannon_2", "tank_high_velocity_cannon_3", "tank_medium_cannon_2",
             "tank_medium_close_support_gun"),
    HEAVY: ("tank_heavy_cannon", "tank_heavy_cannon_2", "tank_heavy_close_support_gun"),
    VERY_HEAVY: ("tank_very_heavy_cannon", "tank_very_heavy_cannon_2"),
}
UNCOVERED = ("heavy_smoothbore_cannon",)
SMALL_PLAIN_5 = ("tank_close_support_gun", "tank_heavy_machine_gun", "tank_high_velocity_cannon",
                 "tank_small_cannon", "tank_small_cannon_2")


def _names(prefix, suffixes):
    return tuple(prefix + s for s in suffixes)


HEAVY_1934_1940 = _names("heavy_tank_chassis_", ("1934", "1936", "1939", "1939_b", "1940", "1940_b", "1940_c"))
SHARED_TABLE = {
    (MEDIUM, 91): ("tank_medium_improved_three_man_tank_turret",
                   _names("medium_tank_chassis_", ("1938", "1938_b", "1940", "1940_b", "1940_c", "1940_d"))),
    (HEAVY, 190): ("tank_heavy_four_man_tank_turret", HEAVY_1934_1940),
    (HEAVY, 127): ("tank_medium_advanced_three_man_tank_turret",
                   _names("medium_tank_chassis_", ("1941", "1941_b", "1942", "1942_b", "1942_c", "1942_d", "1942_e"))),
    (VERY_HEAVY, 190): ("tank_heavy_four_man_tank_turret",
                        HEAVY_1934_1940 + _names("heavy_tank_chassis_", ("1941", "1942", "1942_b", "1942_c", "1942_d",
                                                                         "1942_e"))
                        + ("super_heavy_tank_chassis_1934",)),
    (HEAVY, 244): ("tank_heavy_advanced_three_man_tank_turret",
                   _names("heavy_tank_chassis_", ("1940", "1940_b", "1940_c"))),
}
EXACT_PREFERRED_7 = (
    ("common/ai_equipment/USA_tank.txt", "USA_heavy_tanks/advanced_heavy_tank_default"),
    ("common/technologies/NSB_FRA_armor.txt", "ARL 44"),
    ("common/technologies/NSB_FRA_armor.txt", "FCM F1"),
    ("common/technologies/NSB_GER_armor.txt", "Panzer VII L\u00f6we"),
    ("common/technologies/NSB_GER_armor.txt", "E-100"),
    ("common/technologies/NSB_SOV_armor.txt", "KV-5"),
    ("common/technologies/NSB_USA_armor.txt", "M29 Heavy"),
)
KEPT_4 = (
    ("common/ai_equipment/USA_tank.txt", "USA_medium_tanks/basic_medium_tank_improved", "medium_tank_chassis_1940",
     "tank_medium_casemate_turret", "tank_medium_cannon_2"),
    ("common/technologies/NSB_ITA_armor.txt", "M11/39", "medium_tank_chassis_1936", "tank_medium_casemate_turret",
     "tank_small_cannon"),
    ("common/technologies/NSB_POL_armor.txt", "M24 Chaffee", "light_tank_chassis_1943",
     "tank_light_three_man_tank_turret", "tank_medium_cannon_2"),
    ("common/technologies/NSB_ROM_armor.txt", "Maresal", "light_tank_chassis_1943", "tank_light_casemate_turret",
     "tank_medium_cannon_2"),
)
FIXTURE_CHASSIS = "fixture_tank_chassis_1"


class PlanCache:
    """One housing plan and one gun plan per test run."""
    housing = None
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            ds = helpers.pristine_ds()
            cls.housing = tc_model.build_plan(ds)
            cls.value = tc_guns.build_gun_plan(ds, cls.housing)
        return cls.value


def in_scope(ds):
    return sorted(n for n, c in ds["chassis"].items()
                  if not c["is_archetype"] and not c.get("role_of") and not n.startswith("land_cruiser_chassis")
                  and c["unlocked_by"] and c["type"] == ["armor"])


def turret_options(ds, name):
    turreted = tc_model.turreted_categories(ds)
    allowed = ds["chassis"][name]["slots"].get("turret_type_slot", {}).get("allowed", [])
    return sorted(t for t, m in ds["modules"].items()
                  if m["category"] in allowed and m["category"] in turreted and tc_model.role_is_legal(PLAIN, m))


def swappable(ds):
    """Main-slot modules (chassis lists and turret grants), not lc_, with a same-family can_convert_from entry."""
    cats = set()
    for c in ds["chassis"].values():
        cats.update(c["slots"].get("main_armament_slot", {}).get("allowed", []))
    for m in ds["modules"].values():
        cats.update(m["allowed_module_categories"].get("main_armament_slot", []))
    return {n for n, m in ds["modules"].items() if m["category"] in cats and not n.startswith("lc_")
            and any(e.get("module_category") == m["category"] for e in m["can_convert_from"])}


def plain_swappable_designs(ds):
    """(path, name, chassis, turret, gun) of each design on a base chassis of type armor that names a swappable gun."""
    guns = swappable(ds)
    out = []
    for d in ds["designs"]:
        c = ds["chassis"].get(d["type"])
        gun = d["modules"].get("main_armament_slot")
        if c is None or c.get("role_of") or c["type"] != ["armor"] or gun not in guns:
            continue
        out.append((d["file"], d["name"], d["type"], d["modules"].get("turret_type_slot"), gun))
    return out


def fixture_ds(gun):
    """The pristine dataset plus an out-of-scope copy of light_tank_chassis_1936 (no unlocking tech) and one design
    on it with the given gun and a light two-man turret."""
    ds = copy.deepcopy(helpers.pristine_ds())
    chassis = copy.deepcopy(ds["chassis"]["light_tank_chassis_1936"])
    chassis.update(name=FIXTURE_CHASSIS, unlocked_by=[])
    ds["chassis"][FIXTURE_CHASSIS] = chassis
    ds["designs"].append({"source": "fixture", "file": "fixture/designs.txt", "name": "Fixture Tank",
                          "type": FIXTURE_CHASSIS, "countries": [], "upgrades": {},
                          "modules": {"main_armament_slot": gun, "turret_type_slot": "tank_light_two_man_tank_turret"}})
    return ds


class TestGuns(unittest.TestCase):
    def test_swappable_guns_are_25_and_plain_guns_16(self):
        ds = helpers.pristine_ds()
        swappable = tc_guns.swappable_guns(ds)
        self.assertIsInstance(swappable, tuple)
        self.assertEqual(len(swappable), 25)
        self.assertEqual(list(swappable), sorted(swappable))
        for g in swappable:
            m = ds["modules"][g]
            self.assertFalse(g.startswith("lc_"), g)
            self.assertTrue(any(e.get("module_category") == m["category"] for e in m["can_convert_from"]), g)
        plain = tc_guns.plain_guns(ds)
        self.assertIsInstance(plain, tuple)
        self.assertEqual(len(plain), 16)
        self.assertEqual(tuple(g for g in swappable if g not in plain and g not in UNCOVERED), VARIANT_ONLY_8)
        self.assertEqual(set(plain), set(SMALL_PLAIN_5) | {g for guns in FAMILY_GUNS.values() for g in guns}
                         | {"tank_medium_cannon_2_for_lights", "tank_medium_close_support_gun_for_lights"})

    def test_special_project_gun_left_out(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        self.assertEqual(tc_guns.uncovered_guns(ds), UNCOVERED)
        smoothbore = ds["modules"]["heavy_smoothbore_cannon"]
        self.assertEqual(smoothbore["unlocked_by"], [])
        self.assertIn("sp_land_smoothbore", smoothbore["unlocked_by_special_project"])
        self.assertNotIn("heavy_smoothbore_cannon", tc_guns.plain_guns(ds))
        self.assertEqual(plan.copies_of("heavy_smoothbore_cannon"), ())
        for offered in plan.offers.values():
            self.assertFalse([n for n in offered if n.startswith("heavy_smoothbore_cannon")], offered)
        self.assertFalse([r for r in plan.renames if r.old == "heavy_smoothbore_cannon"])
        self.assertFalse([k for k in plan.kept if k[4] == "heavy_smoothbore_cannon"])

        gun = "tank_heavy_cannon_2"
        fixture = copy.deepcopy(ds)
        fixture["modules"][gun]["unlocked_by"].append({"tech": "fixture_tech", "file": "fixture_outside.txt",
                                                       "start_year": 1940})
        self.assertNotEqual(fixture["modules"][gun]["unlocked_by"][0]["file"], "fixture_outside.txt")
        self.assertEqual(tc_guns.uncovered_guns(fixture), tuple(sorted(UNCOVERED + (gun,))))
        self.assertNotIn(gun, tc_guns.plain_guns(fixture))
        other = tc_guns.build_gun_plan(fixture, PlanCache.housing)
        self.assertEqual(other.copies_of(gun), ())
        self.assertFalse([r for r in other.renames if r.old == gun])
        self.assertEqual(other.kept, KEPT_4)
        named = sum(1 for r in plan.renames if r.old == gun)
        self.assertTrue(named)
        self.assertEqual(len(other.renames), len(plan.renames) - named)
        for change in ({"unlocked_by_special_project": ["sp_fixture"]}, {"unlocked_by": []}):
            mods = copy.deepcopy(ds["modules"])
            mods[gun].update(change)
            self.assertEqual(tc_guns.uncovered_guns(dict(ds, modules=mods)), tuple(sorted(UNCOVERED + (gun,))), change)

    def test_non_plain_types(self):
        self.assertEqual(tc_guns.non_plain_types(helpers.pristine_ds()),
                         ("amphibious", "anti_air", "anti_tank", "artillery", "flame", "rocket"))

    def test_exact_copy_count(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        exact = [c for c in plan.copies if not c.shared]
        shared = [c for c in plan.copies if c.shared]
        self.assertEqual(len(exact), 319)
        self.assertEqual(len(shared), 15)
        for c in exact:
            family = ds["modules"][c.gun]["category"]
            self.assertEqual(c.turrets, (), c.name)
            self.assertTrue(c.chassis, c.name)
            for name in c.chassis:
                self.assertEqual(tc_model.tenths(float(ds["chassis"][name]["stats"]["build_cost_ic"])), c.price10, c.name)
                self.assertIn(family, ds["chassis"][name]["slots"]["main_armament_slot"]["allowed"], c.name)
        for c in shared:
            self.assertTrue(c.turrets, c.name)
        self.assertEqual(len({c.name for c in plan.copies}), len(plan.copies))
        self.assertEqual([(c.gun, c.price10) for c in plan.copies], sorted((c.gun, c.price10) for c in plan.copies))
        self.assertEqual(set(c.gun for c in plan.copies), set(tc_guns.plain_guns(ds)))

    def test_shared_copies_match_spec_table(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        got = {}
        for c in plan.copies:
            if c.shared:
                key = (ds["modules"][c.gun]["category"], c.price10)
                got.setdefault(key, set()).add(c.gun)
                turret, chassis = SHARED_TABLE[key]
                self.assertEqual(c.turrets, (turret,), c.name)
                self.assertEqual(c.chassis, tuple(sorted(chassis)), c.name)
        self.assertEqual(got, {key: set(FAMILY_GUNS[key[0]]) for key in SHARED_TABLE})
        for (family, price10), (turret, chassis) in SHARED_TABLE.items():
            for name in chassis:
                self.assertNotIn(family, ds["chassis"][name]["slots"]["main_armament_slot"]["allowed"], name)
                for gun in FAMILY_GUNS[family]:
                    self.assertIn("%s_p%d" % (gun, price10), plan.offers[(name, turret)], (name, gun))
        for name, family in plan.duplicates:
            self.assertIn(family, ds["chassis"][name]["slots"]["main_armament_slot"]["allowed"], name)
            self.assertTrue(any(c.shared and ds["modules"][c.gun]["category"] == family
                                and c.name in plan.offers[(name, t)]
                                for c in plan.copies for t in turret_options(ds, name)), (name, family))
        self.assertEqual(list(plan.duplicates), sorted(set(plan.duplicates)))

    def test_copy_price_arithmetic(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        gun = "tank_high_velocity_cannon_3"
        hv3 = {c.name: c for c in plan.copies_of(gun)}
        exact, shared = hv3[gun + "_p127"], hv3[gun + "_p91"]
        self.assertEqual(exact.k10, 60)
        self.assertFalse(exact.shared)
        self.assertEqual(exact.d10, 215)
        self.assertEqual(tc_model.fmt10(exact.k10 - exact.d10), "-15.5")
        self.assertTrue(shared.shared)
        self.assertEqual(tc_model.fmt10(shared.k10 - shared.d10), "-9.4")
        self.assertNotIn(gun + "_p115", hv3)
        self.assertNotIn(gun + "_p115", {c.name for c in plan.copies})
        for c in plan.copies:
            entries = [e for e in ds["modules"][c.gun]["can_convert_from"]
                       if e.get("module_category") == ds["modules"][c.gun]["category"]]
            self.assertEqual(c.k10, tc_model.tenths(float(entries[-1]["convert_cost_ic"])), c.name)
            self.assertEqual(c.d10, tc_model.discount10(c.price10), c.name)
            self.assertEqual(c.entry10, c.k10 - c.d10, c.name)

    def test_names_and_categories(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        by_name = {c.name: c for c in plan.copies}
        self.assertEqual(by_name["tank_high_velocity_cannon_3_p127"].category, "tank_medium_main_armament_p127")
        known_cats = {m["category"] for m in ds["modules"].values()}
        for c in plan.copies:
            self.assertEqual(c.name, "%s_p%d" % (c.gun, c.price10))
            self.assertEqual(c.category, "%s_p%d" % (ds["modules"][c.gun]["category"], c.price10))
            self.assertNotIn(c.name, ds["modules"], c.name)
            self.assertNotIn(c.category, known_cats, c.name)
        clash = copy.deepcopy(ds)
        clash["chassis"]["medium_tank_chassis_1938_b"]["slots"]["main_armament_slot"]["allowed"].append(MEDIUM)
        with self.assertRaises(ValueError) as cm:
            tc_guns.build_gun_plan(clash, PlanCache.housing)
        self.assertIn("_p91", str(cm.exception))

    def test_exact_copy_preferred(self):
        plan = PlanCache.get()
        by_name = {c.name: c for c in plan.copies}
        both = []
        for r in plan.renames:
            offered = [by_name[n] for n in plan.offers[(r.chassis, r.turret)] if by_name[n].gun == r.old]
            if len(offered) > 1:
                both.append((r.path, r.design_name))
                self.assertEqual(sorted(c.shared for c in offered), [False, True], r)
                self.assertFalse(by_name[r.new].shared, r)
                self.assertIn(r.chassis, by_name[r.new].chassis, r)
        self.assertEqual(sorted(both), sorted(EXACT_PREFERRED_7))

    def test_illegal_designs_keep_original(self):
        plan = PlanCache.get()
        self.assertEqual(plan.kept, KEPT_4)
        kept_keys = {(k[0], k[1]) for k in KEPT_4}
        self.assertFalse([r for r in plan.renames if (r.path, r.design_name) in kept_keys])

    def test_plain_chassis_always_offered_a_gun(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        scope = in_scope(ds)
        self.assertEqual(len(scope), 74)
        self.assertIn("amphibious_tank_chassis_1", scope)
        expected = {(name, t) for name in scope for t in turret_options(ds, name)}
        self.assertEqual(set(plan.offers), expected)
        names = {c.name for c in plan.copies}
        by_name = {c.name: c for c in plan.copies}
        for (name, turret), offered in plan.offers.items():
            self.assertTrue(offered, (name, turret))
            for n in offered:
                self.assertIn(n, names)
                c = by_name[n]
                if c.shared:
                    self.assertIn(turret, c.turrets, (name, turret, n))
                else:
                    self.assertIn(name, c.chassis, (name, turret, n))

    def test_variant_roles_offer_no_copy(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        roles = sorted(n for n, c in ds["chassis"].items() if c.get("role_of"))
        self.assertTrue(roles)
        turrets = sorted(t for t, m in ds["modules"].items() if "turret" in m["category"])
        for name in roles:
            for t in turrets:
                self.assertNotIn((name, t), plan.offers)
        scope = set(in_scope(ds))
        sampled = [n for n in roles[::25] if ds["chassis"][n]["role_of"] in scope]
        self.assertTrue(sampled)
        for name in sampled:
            base = ds["chassis"][name]["role_of"]
            options = turret_options(ds, base)
            self.assertTrue(options, base)
            for t in options:
                self.assertTrue(plan.offers[(base, t)], (base, t))
                for gun in tc_guns.plain_guns(ds):
                    with self.assertRaises(KeyError):
                        plan.copy_for(gun, name, t)
        for c in plan.copies:
            for name in c.chassis:
                self.assertFalse(ds["chassis"][name].get("role_of"), (c.name, name))
                self.assertEqual(ds["chassis"][name]["type"], ["armor"], (c.name, name))
        swappable = set(tc_guns.swappable_guns(ds))
        role_designs = [d for d in ds["designs"] if ds["chassis"].get(d["type"], {}).get("role_of")
                        and d["modules"].get("main_armament_slot") in swappable]
        self.assertTrue(role_designs)
        renamed = {(r.path, r.design_name, r.chassis) for r in plan.renames}
        for d in role_designs:
            self.assertNotIn((d["file"], d["name"], d["type"]), renamed)

    def test_renames_cover_plain_designs_only(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        designs = [k for k in plain_swappable_designs(ds) if k[4] not in UNCOVERED]
        self.assertEqual(len(designs), 229 + len(KEPT_4))
        expected = Counter(k for k in designs if k not in KEPT_4)
        got = Counter((r.path, r.design_name, r.chassis, r.turret, r.old) for r in plan.renames)
        self.assertEqual(got, expected)
        for r in plan.renames:
            self.assertFalse(ds["chassis"][r.chassis].get("role_of"), r)
            self.assertEqual(ds["chassis"][r.chassis]["type"], ["armor"], r)
            self.assertEqual(r.new, plan.copy_for(r.old, r.chassis, r.turret).name, r)
            self.assertIn(r.new, plan.offers[(r.chassis, r.turret)], r)
            self.assertTrue(r.new.startswith(r.old + "_p"), r)
        self.assertEqual(plan.design_paths, frozenset(r.path for r in plan.renames))
        self.assertIsInstance(plan.design_paths, frozenset)

    def test_rename_without_copy_raises(self):
        housing = tc_model.build_plan(helpers.pristine_ds())
        with self.assertRaises(PreconditionError) as cm:
            tc_guns.build_gun_plan(fixture_ds("tank_small_cannon"), housing)
        self.assertIn("Fixture Tank", str(cm.exception))
        self.assertIn("fixture/designs.txt", str(cm.exception))
        plan = tc_guns.build_gun_plan(fixture_ds("tank_heavy_cannon"), housing)
        self.assertIn(("fixture/designs.txt", "Fixture Tank", FIXTURE_CHASSIS, "tank_light_two_man_tank_turret",
                       "tank_heavy_cannon"), plan.kept)
        self.assertEqual(len(plan.kept), 5)

    def test_renames_count(self):
        plan = PlanCache.get()
        self.assertEqual(len(plan.renames), 229)
        self.assertEqual(len(plan.design_paths), 48)
        amph = [c for c in plan.copies if "amphibious_tank_chassis_1" in c.chassis]
        self.assertEqual(sorted(c.gun for c in amph), sorted(SMALL_PLAIN_5))
        for c in amph:
            self.assertEqual((c.price10, c.shared), (94, False), c.name)
        t37 = [r for r in plan.renames if r.design_name == "T-37A"]
        self.assertEqual([(r.path, r.chassis, r.old, r.new) for r in t37],
                         [("history/countries/SOV - Soviet union.txt", "amphibious_tank_chassis_1",
                           "tank_heavy_machine_gun", "tank_heavy_machine_gun_p94")])


if __name__ == "__main__":
    unittest.main()
