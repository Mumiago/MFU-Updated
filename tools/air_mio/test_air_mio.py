"""Static checks for MFU air designers. Run with python tools/air_mio/test_air_mio.py."""

import re
import unittest
from pathlib import Path


COMMON = Path(__file__).resolve().parents[2] / "common"
MIO = COMMON / "military_industrial_organization"


def read(path):
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def blocks(text):
    """Yield immediate child blocks without losing repeated keys such as trait."""
    depth = 0
    for match in re.finditer(r'"[^"\n]*"|([\w.:]+)\s*=\s*\{|[{}]', text):
        if match[0].startswith('"'):
            continue
        if match[0] == "}":
            depth -= 1
            if depth < 0:
                raise ValueError("Unexpected closing brace")
            if depth == 0:
                yield key, text[start:match.start()]
        else:
            if depth == 0:
                key, start = match[1], match.end()
            depth += 1
    if depth:
        raise ValueError("Unclosed block")


def field(text, name):
    match = re.search(rf"\b{name}\s*=\s*(\w+)", text)
    return match[1] if match else None


def traits(name):
    body = ORGANIZATIONS[name]
    parent = field(body, "include")
    result = traits(parent) if parent else {}
    for kind, trait in blocks(body):
        if kind == "remove_trait":
            for token in trait.split():
                del result[token]
        if kind in {"trait", "add_trait", "override_trait"}:
            token = field(trait, "token")
            data = result[token].copy() if kind == "override_trait" else {}
            fields = dict(blocks(trait))
            for key in fields.get("delete_included_values", "").split():
                data.pop(key, None)
            data.update(fields)
            result[token] = data
    return result


ORGANIZATIONS = {}
for prefix in ("00_generic", "ENG", "SOV", "GER", "JAP"):
    ORGANIZATIONS.update(blocks(read(MIO / "organizations" / f"{prefix}_organization.txt")))

DESIGNERS = {
    "ENG_supermarine_organization_new_one": (25, "mfu_air_buy_sm"),
    "ENG_hawker_organization": (19, "mfu_air_buy_hw"),
    "SOV_mig_design_bureau_organization": (30, "mfu_sair_l_buy"),
    "SOV_yakovlev_design_bureau_organization": (25, "mfu_sair_y_buy"),
    "SOV_ilyushin_design_bureau_organization": (14, "mfu_sair_plan_purchase"),
    "SOV_tupolev_design_bureau_organization": (15, "mfu_sair_plan_purchase"),
}


class AirDesigners(unittest.TestCase):
    def test_purchase_callbacks(self):
        flags = set()
        for name, (count, effect) in DESIGNERS.items():
            paid = 0
            for token, trait in traits(name).items():
                with self.subTest(designer=name, trait=token):
                    callback = trait.get("on_complete", "")
                    if field(trait.get("visible", ""), "always") == "no":
                        self.assertFalse(callback)
                        continue
                    paid += 1
                    self.assertEqual(len(re.findall(rf"\b{effect}\s*=\s*yes", callback)), 1)
                    flag = field(callback, "set_country_flag")
                    self.assertTrue(flag)
                    self.assertNotIn(flag, flags)
                    self.assertRegex(callback, rf"NOT\s*=\s*\{{\s*has_country_flag\s*=\s*{flag}\s*\}}")
                    flags.add(flag)
            self.assertEqual(paid, count, name)

    def test_trait_links(self):
        for name in [*DESIGNERS, "GER_focke_wulf_organization", "GER_messerschmitt_organization_new_one"]:
            tree = traits(name)
            for token, trait in tree.items():
                for key in ("all_parents", "any_parent", "mutually_exclusive"):
                    links = trait.get(key, "").split()
                    self.assertEqual(len(links), len(set(links)), (name, token, key))
                    self.assertFalse(set(links) - tree.keys(), (name, token, key))
                    self.assertNotIn(token, links)

    def test_aircraft_research(self):
        groups = {}
        for file in ("mio_equipment_groups.txt", "MFU_soviet_fighters.txt"):
            for name, body in blocks(read(COMMON / "equipment_groups" / file)):
                groups[name] = set(dict(blocks(body))["equipment_type"].split())
        for country, category, group in [
            ("SOV", "mfu_sair_l_research", "mio_cat_eq_sov_lavochkin"),
            ("SOV", "mfu_sair_y_research", "mio_cat_eq_sov_yakovlev"),
            ("ENG", "mfu_supermarine_research", "mio_cat_eq_bf109"),
            ("ENG", "mfu_hawker_research", "mio_cat_eq_hawker_fighters"),
        ]:
            techs = dict(blocks(read(COMMON / "technologies" / f"{country}_air.txt")))["technologies"]
            for tech, body in blocks(techs):
                fields = dict(blocks(body))
                for model in fields.get("enable_equipments", "").split():
                    if re.fullmatch(r"(cv_)?fighter_equipment_\d{4}", model):
                        self.assertEqual(category in fields.get("categories", "").split(),
                                         model in groups[group], (category, tech))
        self.assertEqual(groups["mio_cat_eq_fw190"], {"fighter_equipment_1941", "fighter_equipment_1943"})
        for trait in traits("GER_focke_wulf_organization").values():
            if "limit_to_equipment_type" in trait:
                self.assertEqual(trait["limit_to_equipment_type"].split(), ["mio_cat_eq_fw190"])
        mitsubishi = dict(blocks(ORGANIZATIONS["JAP_mitsubishi_organization"]))
        self.assertNotIn("medium_plane_fighter_airframe", mitsubishi["equipment_type"].split())

    def test_soviet_dispatch(self):
        effects = read(COMMON / "scripted_effects/MFU_soviet_fighters.txt")
        dispatch = dict(blocks(effects))["mfu_sair_dispatch"]
        purchases = effects + read(MIO / "organizations/SOV_organization.txt")
        due = set(re.findall(r"add_to_variable\s*=\s*\{\s*(mfu_sair_\w+_due)", purchases))
        delivered = re.findall(r"subtract_from_variable\s*=\s*\{\s*(mfu_sair_\w+_due)", dispatch)
        self.assertCountEqual(due, delivered)
        checks = re.findall(r"free_building_slots\s*=\s*\{([^}]+)\}", dispatch)
        self.assertEqual(len(checks), 9)
        for check in checks:
            self.assertEqual(field(check, "include_locked"), "yes")
            self.assertIsNone(field(check, "include_constructions"))


if __name__ == "__main__":
    unittest.main()
