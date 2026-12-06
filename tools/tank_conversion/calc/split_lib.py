"""Hull-split model: move DELTA IC of a hull's price into the required engine, suspension and turret-slot parts of that hull.
Hull price falls by DELTA; every legal engine, suspension and turret-slot part (turret, casemate, open-top) of the hull rises by its share
of DELTA, in price and in removal price (core parts: removal = own price). Every design has exactly one part in each of those three
required slots, so every new price stays the same (checked by check_new_prices). Per job: one hull base, its own copy of the part prices.
Worked-out model of the proposal; nothing in the mod files changes."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("TC_DATASET", os.path.join(HERE, "final_2026-12-04.json"))
CALC = "C:/Users/adamg/Documents/Paradox Interactive/Hearts of Iron IV/mod/MFU-Updated/tools/tank_conversion/calc"
sys.path.insert(0, CALC)
import eng as E  # noqa: E402

SHARES = {"engine": 1 / 3, "susp": 1 / 3, "turret": 1 / 3}
SLOTS = {"engine": "engine_type_slot", "susp": "suspension_type_slot", "turret": "turret_type_slot"}


def slot_modules(M, base, slot):
    """Every part legal in this slot of this hull on any role (turret grants do not touch these three slots)."""
    out = set()
    for role in E.roles_of(base):
        out.update(E.legal(M, base, slot, role))
    return sorted(out)


def apply_split(M, base, delta, shares=None):
    """Patch the part prices in M (one job's own copy) and the hull price of base. Returns the premium per part kind."""
    shares = shares or SHARES
    prem = {}
    for kind, slot in SLOTS.items():
        p = delta * shares.get(kind, 0.0)
        prem[kind] = p
        for n in slot_modules(M, base, slot):
            M[n]["ic"] += p
            M[n]["dis"] += p
    E.CH[base]["stats"]["build_cost_ic"] = float(E.CH[base]["stats"]["build_cost_ic"]) - delta
    return prem


def apply_light(M, base, light):
    """Adam 2026-12-05 light-tank change on one job's own copy: hull price +light['hull']; every part legal in the turret slot
    (turrets, casemate, open-top) of this hull -light['turret'], every engine -light['engine'], in price and removal price.
    Light-only copies of shared parts are modelled by patching the per-job copy of M only."""
    for kind, slot in (("turret", "turret_type_slot"), ("engine", "engine_type_slot")):
        d = light.get(kind, 0.0)
        for n in slot_modules(M, base, slot):
            M[n]["ic"] -= d
            M[n]["dis"] -= d
    E.CH[base]["stats"]["build_cost_ic"] = float(E.CH[base]["stats"]["build_cost_ic"]) + light.get("hull", 0.0)


def is_light(base):
    return base.startswith("light_tank_chassis")


def parse_split(text):
    """'heavy=5.6,super_heavy=11.8' -> {'heavy': 5.6, 'super_heavy': 11.8}"""
    out = {}
    for part in (text or "").split(","):
        if part.strip():
            k, v = part.split("=")
            out[k.strip()] = float(v)
    return out


def klass_delta(base, split):
    for k in ("super_heavy", "heavy"):
        if base.startswith(k + "_tank_chassis"):
            return split.get(k, 0.0)
    return 0.0


def parse_shares(text):
    if not text:
        return dict(SHARES)
    out = {}
    for part in text.split(","):
        k, v = part.split("=")
        out[k.strip()] = float(v)
    return out
