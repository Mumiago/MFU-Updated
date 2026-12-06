"""Task 4 tests: the clone model (spec 6.1, 12.1, 12.2, 12.3, 12.7, 13.8).
All reads go through the pristine dataset, never the live tree."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_model  # noqa: E402

LIGHT = [40, 45, 50, 55, 65, 70, 80, 90]
LIGHT_LATE = [100, 105]
MEDIUM_EARLY = [61, 73, 91, 104, 115]
MEDIUM = [127, 130, 136]
MEDIUM_LATE = [131, 158, 170]
HEAVY = [190, 200, 235, 244, 257, 310, 348, 366, 377, 398]
HEAVY_LATE = [268, 278, 290, 300]

PRICES = {
    "tank_light_casemate_turret": LIGHT,
    "tank_light_opentop_turret": LIGHT,
    "tank_light_casemate_turret_late": LIGHT_LATE,
    "tank_light_opentop_turret_late": LIGHT_LATE,
    "tank_medium_casemate_turret_early": MEDIUM_EARLY,
    "tank_medium_opentop_turret_early": MEDIUM_EARLY,
    "tank_medium_casemate_turret": MEDIUM,
    "tank_medium_opentop_turret": MEDIUM,
    "tank_medium_casemate_turret_late": MEDIUM_LATE,
    "tank_medium_opentop_turret_late": MEDIUM_LATE,
    "tank_medium_special_casemate_turret": [91],
    "tank_medium_special_opentop_turret": [91],
    "tank_heavy_casemate_turret": HEAVY,
    "tank_heavy_opentop_turret": HEAVY,
    "tank_heavy_casemate_turret_late": HEAVY_LATE,
    "tank_heavy_opentop_turret_late": HEAVY_LATE,
    "oak_vickers_archer_mount": [73, 130],
}
LIGHT_D19 = ("tank_light_casemate_turret", "tank_light_opentop_turret")
TUNGSTEN_MINUS_2 = (("tungsten", -2),)

LEGACY_15 = (
    "heavy_tank_chassis_0", "heavy_tank_chassis_1", "heavy_tank_chassis_1937", "heavy_tank_chassis_2",
    "heavy_tank_chassis_3", "light_tank_chassis_0", "light_tank_chassis_1", "light_tank_chassis_2",
    "light_tank_chassis_3", "medium_tank_chassis_0", "medium_tank_chassis_1", "medium_tank_chassis_1937",
    "medium_tank_chassis_2", "medium_tank_chassis_3", "super_heavy_tank_chassis_1",
)
TURRETED_7 = frozenset([
    "tank_light_turret_type", "tank_medium_turret_type", "tank_medium_improved_three_man_tank_turret_type",
    "tank_medium_advanced_turret_type", "oak_vickers_turret_type", "tank_heavy_turret_type",
    "tank_heavy_advanced_turret_type",
])
EARLY_CASEMATE_SWAPPED = tuple("medium_tank_chassis_%s" % s for s in (
    "1936", "1938", "1938_b", "1939", "1940", "1940_b", "1940_c", "1940_d"))


class PlanCache:
    """One plan build per test run."""
    value = None

    @classmethod
    def get(cls):
        if cls.value is None:
            cls.value = tc_model.build_plan(helpers.pristine_ds())
        return cls.value


def clone_category(category, price10):
    return "%s_p%d_type" % (category[:-len("_type")], price10)


class TestModel(unittest.TestCase):
    def test_clone_counts_match_design_table(self):
        plan = PlanCache.get()
        got = {}
        for v in plan.variants:
            got.setdefault(v.part, []).append(v.price10)
        self.assertEqual(got, PRICES)
        self.assertEqual(sum(1 for v in plan.variants if v.is_clone), 59)
        self.assertEqual(len({v.part for v in plan.variants}), 17)
        self.assertEqual(sum(1 for v in plan.variants if not v.is_clone), 15)
        for part in LIGHT_D19:
            self.assertEqual(len(plan.clones_of(part)), 8, part)
        keys = [(v.part, v.price10) for v in plan.variants]
        self.assertEqual(keys, sorted(keys))
        for part, prices in PRICES.items():
            clones = plan.clones_of(part)
            self.assertEqual([v.price10 for v in clones], sorted(v.price10 for v in clones), part)
            self.assertTrue(all(v.part == part and v.is_clone for v in clones), part)
            expected = len(prices) if part in LIGHT_D19 else len(prices) - 1
            self.assertEqual(len(clones), expected, part)

    def test_light_hull_overrides(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        self.assertEqual(sorted(tc_model.RESOURCE_OVERRIDES), sorted((p, t) for p in LIGHT_D19 for t in (40, 45)))
        for value in tc_model.RESOURCE_OVERRIDES.values():
            self.assertEqual(value, TUNGSTEN_MINUS_2)
        for part in LIGHT_D19:
            cat = ds["modules"][part]["category"]
            for hull, price10 in (("light_tank_chassis_1934", 40), ("light_tank_chassis_1936", 45)):
                v = plan.variant(part, hull)
                self.assertEqual(v.price10, price10, (part, hull))
                self.assertTrue(v.is_clone, v)
                self.assertEqual(v.name, "%s_p%d" % (part, price10))
                self.assertEqual(v.category, clone_category(cat, price10))
                self.assertEqual(v.resources, TUNGSTEN_MINUS_2)
                self.assertEqual(plan.chassis_swaps[hull][cat], v.category)
            for keeper in ("light_tank_chassis_0", "light_tank_chassis_1", "light_tank_chassis_2",
                           "light_tank_chassis_3", "amphibious_tank_chassis_1"):
                self.assertNotIn(keeper, plan.chassis_swaps, keeper)
                with self.assertRaises(KeyError):
                    plan.variant(part, keeper)
        for v in plan.variants:
            if (v.part, v.price10) not in tc_model.RESOURCE_OVERRIDES:
                self.assertEqual(v.resources, (), v)

    def test_discount_tenths_no_float_error(self):
        self.assertEqual(tc_model.discount10(130), 221)
        self.assertEqual(tc_model.discount10(115), 195)
        self.assertEqual(tc_model.discount10(40), 68)
        self.assertIsInstance(tc_model.discount10(130), int)
        with self.assertRaises(TypeError):
            tc_model.discount10(13.0)
        self.assertEqual(tc_model.fmt10(220), "22.0")
        self.assertEqual(tc_model.fmt10(195), "19.5")
        self.assertEqual(tc_model.fmt10(5), "0.5")
        self.assertEqual(tc_model.fmt10(-195), "-19.5")
        self.assertEqual(tc_model.tenths(13.0), 130)
        self.assertEqual(tc_model.tenths(24.4), 244)
        self.assertIsInstance(tc_model.tenths(24.4), int)
        for v in PlanCache.get().variants:
            self.assertEqual(v.d10, tc_model.discount10(v.price10), v)

    def test_names_and_categories(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        v = plan.variant("tank_medium_casemate_turret_early", "medium_tank_chassis_1940")
        self.assertEqual(v.name, "tank_medium_casemate_turret_early_p115")
        self.assertEqual(v.category, "tank_medium_casemate_turret_early_p115_type")
        archer = plan.clones_of("oak_vickers_archer_mount")
        self.assertEqual([(a.name, a.category) for a in archer],
                         [("oak_vickers_archer_mount_p130", "oak_vickers_opentop_turret_p130_type")])
        for v in plan.variants:
            cat = ds["modules"][v.part]["category"]
            cheapest = min(PRICES[v.part])
            if v.price10 == cheapest and not v.resources:
                self.assertEqual((v.name, v.category), (v.part, cat), v)
            else:
                self.assertEqual(v.name, "%s_p%d" % (v.part, v.price10), v)
                self.assertEqual(v.category, clone_category(cat, v.price10), v)

    def test_clone_categories_keep_search_words(self):
        ds = helpers.pristine_ds()
        clones = [v for v in PlanCache.get().variants if v.is_clone]
        for v in clones:
            self.assertIn("turret", v.category, v)
            self.assertTrue("casemate" in v.category or "opentop" in v.category, v)
            self.assertNotIn("secondary", v.category, v)
        names = [v.name for v in clones]
        cats = [v.category for v in clones]
        self.assertEqual(len(set(names)), len(names))
        self.assertEqual(len(set(cats)), len(cats))
        known_cats = {m["category"] for m in ds["modules"].values()}
        for v in clones:
            self.assertNotIn(v.name, ds["modules"], v)
            self.assertNotIn(v.category, known_cats, v)

    def test_turreted_categories_are_seven(self):
        got = tc_model.turreted_categories(helpers.pristine_ds())
        self.assertIsInstance(got, frozenset)
        self.assertEqual(got, TURRETED_7)

    def test_sources_are_turreted_categories_on_offering_chassis(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        for v in plan.variants:
            offered = set()
            for name in v.chassis:
                offered.update(ds["chassis"][name]["slots"]["turret_type_slot"]["allowed"])
            self.assertEqual(v.sources, tuple(sorted(offered & TURRETED_7)), v)
            self.assertTrue(v.sources, v)
        v = plan.variant("tank_medium_casemate_turret_early", "medium_tank_chassis_1940")
        self.assertEqual(v.sources, ("tank_medium_improved_three_man_tank_turret_type", "tank_medium_turret_type"))

    def test_unreachable_is_the_15(self):
        self.assertEqual(PlanCache.get().unreachable, LEGACY_15)

    def test_skipped_chassis_have_no_swaps(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        offered = {name for v in plan.variants for name in v.chassis}
        skipped = set(LEGACY_15) | {"amphibious_tank_chassis_1"}
        skipped |= {n for n, c in ds["chassis"].items()
                    if c["is_archetype"] or c.get("role_of") or n.startswith("land_cruiser_chassis")}
        for name in sorted(skipped):
            self.assertNotIn(name, plan.chassis_swaps, name)
            self.assertNotIn(name, offered, name)
        for name in offered:
            c = ds["chassis"][name]
            self.assertTrue(c["unlocked_by"], name)
            self.assertEqual(c["type"], ["armor"], name)

    def test_early_casemate_swaps(self):
        plan = PlanCache.get()
        part = "tank_medium_casemate_turret_early"
        cat = "tank_medium_casemate_turret_early_type"
        swapped = sorted(n for n, swaps in plan.chassis_swaps.items() if cat in swaps)
        self.assertEqual(swapped, sorted(EARLY_CASEMATE_SWAPPED))
        self.assertNotIn(cat, plan.chassis_swaps.get("medium_tank_chassis_1934", {}))
        self.assertEqual(plan.variant(part, "medium_tank_chassis_1934").name, part)
        self.assertEqual(plan.chassis_swaps["medium_tank_chassis_1940"][cat], "tank_medium_casemate_turret_early_p115_type")
        self.assertEqual(plan.chassis_swaps["medium_tank_chassis_1936"][cat], "tank_medium_casemate_turret_early_p73_type")

    def test_swaps_match_clone_variants(self):
        ds = helpers.pristine_ds()
        plan = PlanCache.get()
        expected = {}
        for v in plan.variants:
            if v.is_clone:
                for name in v.chassis:
                    expected.setdefault(name, {})[ds["modules"][v.part]["category"]] = v.category
        self.assertEqual(plan.chassis_swaps, expected)

    def test_build_plan_refuses_after_dataset(self):
        early = "tank_medium_casemate_turret_early"
        ds = copy.deepcopy(helpers.pristine_ds())
        ds["modules"]["tank_light_casemate_turret"]["can_convert_from"] = [
            {"module_category": "tank_light_turret_type", "convert_cost_ic": -6.8}]
        with self.assertRaises(ValueError) as cm:
            tc_model.build_plan(ds)
        self.assertIn("tank_light_casemate_turret", str(cm.exception))

        ds = copy.deepcopy(helpers.pristine_ds())
        clone = dict(copy.deepcopy(ds["modules"][early]), name=early + "_p115", category=early + "_p115_type")
        ds["modules"][early + "_p115"] = clone
        with self.assertRaises(ValueError) as cm:
            tc_model.build_plan(ds)
        self.assertIn(early + "_p115", str(cm.exception))

        ds = copy.deepcopy(helpers.pristine_ds())
        odd = dict(copy.deepcopy(ds["modules"][early]), name="tank_odd_housing", category=early + "_p115_type")
        ds["modules"]["tank_odd_housing"] = odd
        with self.assertRaises(ValueError) as cm:
            tc_model.build_plan(ds)
        self.assertIn("tank_odd_housing", str(cm.exception))

        plan = tc_model.build_plan(helpers.pristine_ds())
        self.assertEqual(sum(1 for v in plan.variants if v.is_clone), 59)


if __name__ == "__main__":
    unittest.main()
