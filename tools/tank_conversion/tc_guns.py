"""Gun copy model: per-price copies of the swappable main guns (spec 13.2, D15 and D15b; 13.2.11).

Reads a dataset from tc_dataset.load and the housing ClonePlan of tc_model. Prices are integer tenths.
It edits no file: Tasks 8B to 8D write the text, Task 9 applies it.

The model holds the bars of spec 13.2.4: copies are offered on plain designs of in-scope base chassis only.
Role copies share their base chassis' slot lists, but the copy bar refuses every non-plain type, so they are
offered no copy and their designs keep the original guns.
"""
import dataclasses
from collections import defaultdict
from dataclasses import dataclass

import tc_model
import tc_paths
from tc_text import PreconditionError

MAIN_SLOT = "main_armament_slot"
TURRET_SLOT = tc_model.TURRET_SLOT
PLAIN_ROLE = (tc_model.BASE_TYPE,)
LC_PREFIX = "lc_"
TECH_FILE_NAMES = frozenset(p.rsplit("/", 1)[-1] for p in tc_paths.TECH_FILES)


def _main_categories(ds):
    """Every category that a main_armament_slot takes: chassis lists and module grants."""
    cats = set()
    for c in ds["chassis"].values():
        cats.update(c["slots"].get(MAIN_SLOT, {}).get("allowed", []))
    for m in ds["modules"].values():
        cats.update(m["allowed_module_categories"].get(MAIN_SLOT, []))
    return cats


def _family_entries(module):
    """The module's can_convert_from entries keyed on its own category."""
    return [e for e in module["can_convert_from"] if e.get("module_category") == module["category"]]


def _own(chassis):
    return set(chassis["slots"].get(MAIN_SLOT, {}).get("allowed", []))


def _grant(module):
    return set(module["allowed_module_categories"].get(MAIN_SLOT, []))


def _turret_list(chassis):
    return set(chassis["slots"].get(TURRET_SLOT, {}).get("allowed", []))


def swappable_guns(ds):
    """Main-slot modules, not lc_, with a same-family can_convert_from entry. Sorted."""
    cats = _main_categories(ds)
    return tuple(sorted(n for n, m in ds["modules"].items()
                        if m["category"] in cats and not n.startswith(LC_PREFIX) and _family_entries(m)))


def non_plain_types(ds):
    """Every chassis type other than the plain one. Sorted."""
    return tuple(sorted({t for c in ds["chassis"].values() for t in c["type"]} - {tc_model.BASE_TYPE}))


def _turret_options(ds, excluded=frozenset()):
    """In-scope chassis -> sorted turret modules it can mount on a plain design.
    In scope: tech-unlocked base chassis (not archetype, role copy or land cruiser) of plain type."""
    turreted = tc_model.turreted_categories(ds)
    out = {}
    for name, c in sorted(ds["chassis"].items()):
        if not tc_model.is_base_chassis(name, c) or not c["unlocked_by"] or c["type"] != list(PLAIN_ROLE):
            continue
        allowed = _turret_list(c)
        out[name] = tuple(sorted(t for t, m in ds["modules"].items()
                                 if m["category"] in allowed and m["category"] in turreted and t not in excluded
                                 and tc_model.role_is_legal(PLAIN_ROLE, m)))
    return out


def _mountable_guns(ds):
    """The swappable guns that some plain turreted design of an in-scope chassis can mount. Sorted."""
    mods = ds["modules"]
    reach = set()
    for name, turrets in _turret_options(ds).items():
        for t in turrets:
            reach |= _own(ds["chassis"][name]) | _grant(mods[t])
    return tuple(g for g in swappable_guns(ds)
                 if mods[g]["category"] in reach and tc_model.role_is_legal(PLAIN_ROLE, mods[g]))


def _unlockable_as_copies(module):
    """Only technologies in TECH_FILES unlock the module, so the tool can unlock its copies there too."""
    techs = module["unlocked_by"]
    return (bool(techs) and not module.get("unlocked_by_special_project")
            and all(t["file"] in TECH_FILE_NAMES for t in techs))


def uncovered_guns(ds):
    """Mountable guns whose copies the tool could not unlock (spec 13.2.12): they get no copy, bar or rename. Sorted."""
    return tuple(g for g in _mountable_guns(ds) if not _unlockable_as_copies(ds["modules"][g]))


def plain_guns(ds):
    """The mountable guns that take copies: uncovered guns left out. Sorted."""
    uncovered = set(uncovered_guns(ds))
    return tuple(g for g in _mountable_guns(ds) if g not in uncovered)


@dataclass(frozen=True)
class GunCopy:
    gun: str
    price10: int
    name: str
    category: str
    k10: int
    d10: int
    shared: bool
    chassis: tuple
    turrets: tuple

    @property
    def entry10(self):
        """The copy's only can_convert_from price, in tenths: K - d."""
        return self.k10 - self.d10


@dataclass(frozen=True)
class Rename:
    path: str
    design_name: str
    chassis: str
    turret: str
    old: str
    new: str


@dataclass(frozen=True)
class GunPlan:
    copies: tuple
    offers: dict
    renames: tuple
    design_paths: frozenset
    duplicates: tuple
    kept: tuple

    def copies_of(self, gun):
        return tuple(c for c in self.copies if c.gun == gun)

    def copy_for(self, gun, chassis, turret):
        """The copy of gun that chassis offers with turret; the exact copy when there are two.
        KeyError when none is offered, and for any chassis outside offers (role copies included)."""
        names = self.offers.get((chassis, turret), ())
        found = [c for c in self.copies if c.gun == gun and c.name in names]
        if not found:
            raise KeyError((gun, chassis, turret))
        return min(found, key=lambda c: c.shared)


def _copy(mods, gun, price10, shared, chassis, turrets):
    module = mods[gun]
    k10 = tc_model.tenths(float(_family_entries(module)[-1]["convert_cost_ic"]))
    return GunCopy(gun=gun, price10=price10, name="%s_p%d" % (gun, price10),
                   category="%s_p%d" % (module["category"], price10), k10=k10,
                   d10=tc_model.discount10(price10), shared=shared,
                   chassis=tuple(sorted(chassis)), turrets=tuple(sorted(turrets)))


def _legal_today(ds, chassis, turret, gun):
    """The original gun with this turret is legal on a plain design of chassis, as the files stand."""
    t, g = ds["modules"].get(turret), ds["modules"].get(gun)
    if t is None or g is None or t["category"] not in _turret_list(chassis):
        return False
    if g["category"] not in _own(chassis) | _grant(t):
        return False
    return tc_model.role_is_legal(PLAIN_ROLE, t) and tc_model.role_is_legal(PLAIN_ROLE, g)


def _renames(ds, plan):
    """Renames for designs on plain chassis that name an original swappable gun, in dataset order, and the
    sorted designs that keep their original because it is already illegal there. Uncovered guns are left alone."""
    swappable = set(swappable_guns(ds)) - set(uncovered_guns(ds))
    renames, kept = [], []
    for d in ds["designs"]:
        gun = d["modules"].get(MAIN_SLOT)
        c = ds["chassis"].get(d["type"])
        if gun not in swappable or c is None or c.get("role_of") or c["type"] != list(PLAIN_ROLE):
            continue
        turret = d["modules"].get(TURRET_SLOT)
        try:
            new = plan.copy_for(gun, d["type"], turret).name
        except KeyError:
            if _legal_today(ds, c, turret, gun):
                raise PreconditionError("design %r in %s (chassis %s, turret %s) names %s, which is legal there, "
                                        "but no gun copy reaches it" % (d["name"], d["file"], d["type"], turret, gun))
            kept.append((d["file"], d["name"], d["type"], turret, gun))
            continue
        renames.append(Rename(path=d["file"], design_name=d["name"], chassis=d["type"], turret=turret,
                              old=gun, new=new))
    return tuple(renames), tuple(sorted(kept))


def build_gun_plan(ds, housing):
    """The gun copy plan for a before dataset. Housing parts (housing.variants) are never turret options."""
    mods, all_chassis = ds["modules"], ds["chassis"]
    housing_names = frozenset(v.part for v in housing.variants) | frozenset(v.name for v in housing.variants)
    options = _turret_options(ds, housing_names)
    price = {n: tc_model.tenths(float(all_chassis[n]["stats"]["build_cost_ic"])) for n in options}
    own = {n: _own(all_chassis[n]) for n in options}
    guns_of = defaultdict(list)
    for g in plain_guns(ds):
        guns_of[mods[g]["category"]].append(g)

    exact = defaultdict(list)
    for name, turrets in options.items():
        if turrets:
            for family in own[name]:
                for g in guns_of.get(family, ()):
                    exact[(g, price[name])].append(name)

    groups = {}
    for t in sorted({t for turrets in options.values() for t in turrets}):
        for family in sorted(_grant(mods[t])):
            sharing = [n for n, turrets in options.items() if t in turrets and family not in own[n]]
            if sharing and family in guns_of:
                groups[(t, family)] = (min(price[n] for n in sharing), sharing)
    shared_turrets, shared_chassis = defaultdict(set), defaultdict(set)
    for (t, family), (price10, sharing) in groups.items():
        for g in guns_of[family]:
            shared_turrets[(g, price10)].add(t)
            shared_chassis[(g, price10)].update(sharing)

    clash = sorted("%s_p%d" % key for key in set(exact) & set(shared_turrets))
    if clash:
        raise ValueError("an exact and a shared gun copy would share a name: %s" % ", ".join(clash))
    copies = [_copy(mods, g, p, False, names, ()) for (g, p), names in exact.items()]
    copies += [_copy(mods, g, p, True, shared_chassis[(g, p)], shared_turrets[(g, p)]) for g, p in shared_turrets]
    copies.sort(key=lambda c: (c.gun, c.price10))

    offers = {}
    for name, turrets in options.items():
        mine = [c.name for c in copies if not c.shared and name in c.chassis]
        for t in turrets:
            offers[(name, t)] = tuple(sorted(mine + [c.name for c in copies if c.shared and t in c.turrets]))
    duplicates = tuple(sorted({(n, family) for n, turrets in options.items() for t in turrets
                               for family in _grant(mods[t]) if family in own[n] and (t, family) in groups}))

    plan = GunPlan(copies=tuple(copies), offers=offers, renames=(), design_paths=frozenset(),
                   duplicates=duplicates, kept=())
    renames, kept = _renames(ds, plan)
    return dataclasses.replace(plan, renames=renames, design_paths=frozenset(r.path for r in renames), kept=kept)
