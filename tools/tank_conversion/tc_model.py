"""Clone model: for each casemate / open-top housing part, one variant per chassis price band.

Reads a dataset from tc_dataset.load. Prices and discounts are integer tenths (spec 12.3).
Names and categories follow spec 12.7; the light-hull tungsten overrides follow spec 13.8 (D19).
"""
import re
from collections import defaultdict
from dataclasses import dataclass

HOUSING_WORDS = ("casemate", "opentop")
BASE_TYPE = "armor"
TURRET_SLOT = "turret_type_slot"
LAND_CRUISER_PREFIX = "land_cruiser_chassis"
CATEGORY_SUFFIX = "_type"
CLONE_NAME_RE = re.compile(r"_p\d+$")
CLONE_CATEGORY_RE = re.compile(r"_p\d+_type$")

_TUNGSTEN_MINUS_2 = (("tungsten", -2),)
RESOURCE_OVERRIDES = {
    ("tank_light_casemate_turret", 40): _TUNGSTEN_MINUS_2,
    ("tank_light_casemate_turret", 45): _TUNGSTEN_MINUS_2,
    ("tank_light_opentop_turret", 40): _TUNGSTEN_MINUS_2,
    ("tank_light_opentop_turret", 45): _TUNGSTEN_MINUS_2,
}


def tenths(price):
    """A price as whole tenths: 24.4 -> 244."""
    return round(price * 10)


def discount10(price10):
    """The discount in tenths for a chassis price in tenths: (17 * price10) // 10, integer math only."""
    if not isinstance(price10, int):
        raise TypeError("discount10 takes integer tenths, got %r" % (price10,))
    return (17 * price10) // 10


def fmt10(t):
    """Integer tenths as script text: 220 -> "22.0", -195 -> "-19.5"."""
    if not isinstance(t, int):
        raise TypeError("fmt10 takes integer tenths, got %r" % (t,))
    whole, rest = divmod(abs(t), 10)
    return "%s%d.%d" % ("-" if t < 0 else "", whole, rest)


def is_housing_category(category):
    return any(word in category for word in HOUSING_WORDS)


def housing_parts(ds):
    """Names of the housing parts, found by the words in their category, sorted."""
    return sorted(n for n, m in ds["modules"].items() if is_housing_category(m["category"]))


def turreted_categories(ds):
    """Turret categories that are not secondary turrets and not housings."""
    return frozenset(
        m["category"] for m in ds["modules"].values()
        if "turret" in m["category"] and "secondary" not in m["category"] and not is_housing_category(m["category"])
    )


def clone_category(category, price10):
    if not category.endswith(CATEGORY_SUFFIX):
        raise ValueError("category does not end in %s: %s" % (CATEGORY_SUFFIX, category))
    return "%s_p%d%s" % (category[:-len(CATEGORY_SUFFIX)], price10, CATEGORY_SUFFIX)


def is_base_chassis(name, chassis):
    """Not an archetype, not a role copy, not a land cruiser."""
    return not chassis["is_archetype"] and not chassis.get("role_of") and not name.startswith(LAND_CRUISER_PREFIX)


def role_types(ds):
    """Base chassis name -> sorted last types of its role copies."""
    out = defaultdict(set)
    for c in ds["chassis"].values():
        if c.get("role_of"):
            out[c["role_of"]].add(c["type"][-1])
    return {name: tuple(sorted(types)) for name, types in out.items()}


def role_is_legal(role, module):
    if any(t in module["forbid_equipment_type"] for t in role):
        return False
    return not (role == (BASE_TYPE,) and BASE_TYPE in module["forbid_equipment_type_exact_match"])


def can_mount(chassis, module, extra_types):
    """Some role (plain armor, or armor plus one role copy's last type) is legal, and the turret slot takes the category."""
    roles = [(BASE_TYPE,)] + [(BASE_TYPE, t) for t in extra_types]
    if not any(role_is_legal(role, module) for role in roles):
        return False
    return module["category"] in chassis["slots"].get(TURRET_SLOT, {}).get("allowed", [])


@dataclass(frozen=True)
class Variant:
    part: str
    price10: int
    name: str
    category: str
    d10: int
    sources: tuple
    chassis: tuple
    resources: tuple = ()

    @property
    def is_clone(self):
        return self.name != self.part


@dataclass(frozen=True)
class ClonePlan:
    variants: tuple
    chassis_swaps: dict
    unreachable: tuple

    def variant(self, part, chassis):
        """The variant of part that chassis offers. KeyError when chassis offers none."""
        for v in self.variants:
            if v.part == part and chassis in v.chassis:
                return v
        raise KeyError((part, chassis))

    def clones_of(self, part):
        return tuple(v for v in self.variants if v.part == part and v.is_clone)


def after_dataset_parts(ds):
    """Housing parts that show the change was already applied: a can_convert_from entry
    (as tc_dataset.housing_with_convert_lines, but on a dataset), a clone name or a clone category. Sorted."""
    return sorted(
        n for n, m in ds["modules"].items()
        if is_housing_category(m["category"])
        and (m.get("can_convert_from") or CLONE_NAME_RE.search(n) or CLONE_CATEGORY_RE.search(m["category"]))
    )


def build_plan(ds):
    """The clone plan for a before dataset. Raises ValueError on a dataset that already holds the change."""
    applied = after_dataset_parts(ds)
    if applied:
        raise ValueError("build_plan needs the before dataset; housing part(s) already converted or cloned: %s"
                         % ", ".join(applied))
    modules, all_chassis = ds["modules"], ds["chassis"]
    turreted = turreted_categories(ds)
    roles = role_types(ds)
    variants, swaps, unreachable = [], {}, set()
    for part in housing_parts(ds):
        module = modules[part]
        bands = defaultdict(list)
        for name in sorted(all_chassis):
            c = all_chassis[name]
            if not is_base_chassis(name, c) or not can_mount(c, module, roles.get(name, ())):
                continue
            if not c["unlocked_by"]:
                unreachable.add(name)
                continue
            bands[tenths(float(c["stats"]["build_cost_ic"]))].append(name)
        if not bands:
            continue
        cheapest = min(bands)
        for price10 in sorted(bands):
            resources = RESOURCE_OVERRIDES.get((part, price10), ())
            clone = price10 != cheapest or bool(resources)
            names = tuple(bands[price10])
            sources = sorted({cat for n in names for cat in all_chassis[n]["slots"][TURRET_SLOT]["allowed"]} & turreted)
            v = Variant(
                part=part,
                price10=price10,
                name="%s_p%d" % (part, price10) if clone else part,
                category=clone_category(module["category"], price10) if clone else module["category"],
                d10=discount10(price10),
                sources=tuple(sources),
                chassis=names,
                resources=resources,
            )
            variants.append(v)
            if clone:
                for n in names:
                    swaps.setdefault(n, {})[module["category"]] = v.category
    return ClonePlan(variants=tuple(variants), chassis_swaps=swaps, unreachable=tuple(sorted(unreachable)))
