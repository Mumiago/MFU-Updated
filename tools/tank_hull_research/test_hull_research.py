"""Tests for hull_research: the tokenizer, the finders, the pre-shift years, and plan, apply and revert."""
import base64
import contextlib
import functools
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import hull_research as hr

REF = "9d358830714f311bf0fa631c44557c86e4638d36"

HULL_FILES = [
    "NSB_armor.txt", "NSB_BUL_armor.txt", "NSB_CAN_armor.txt", "NSB_FRA_armor.txt", "NSB_GER_armor.txt",
    "NSB_HUN_armor.txt", "NSB_ITA_armor.txt", "NSB_JAP_armor.txt", "NSB_POL_armor.txt", "NSB_ROM_armor.txt",
    "NSB_SLO_armor.txt", "NSB_SOV_armor.txt", "NSB_UK_armor.txt", "NSB_USA_armor.txt",
]

GUN_NAMES = {
    "automatic_gun", "automatic_gun2", "automatic_gun3", "automatic_gun4", "automatic_gun5",
    "rocket", "rocket2",
    "small_gun", "small_gun2", "small_gun3", "medium_gun2", "medium_gun3", "support_gun", "support_gun2",
    "support_gun3", "howizer", "howizer2", "siege_gun",
    "medium_gun4", "heavy_gun", "very_heavy_gun", "super_heavy_gun",
    "heavy_gun2", "very_heavy_gun2",
}


def text(data, span):
    return data[span[0]:span[1]]


def crlf(lines):
    return "\r\n".join(lines).encode("ascii")


def hull_lines(light_year="1937", decoys=(), lead_decoys=()):
    lines = [
        "technologies = {",
        "\t@1934 = 1",
        "\tt_light = {",
        "\t\tenable_equipments = {",
        "\t\t\tlight_tank_chassis_1",
        "\t\t}",
        "\t\tpath = { leads_to_tech = x research_cost_coeff = 7 }",
        *lead_decoys,
        "\t\tresearch_cost = 1",
        "\t\tstart_year = " + light_year,
    ]
    lines.extend(decoys)
    lines.extend([
        "\t}",
        "\tt_medium = {",
        "\t\tenable_equipments = {",
        "\t\t\tmedium_tank_chassis_1",
        "\t\t}",
        "\t\tstart_year = 1937 # note",
        "\t\tresearch_cost = 2.5",
        "\t}",
        "\tt_chassis_x = {",
        "\t\tenable_equipments = { t_chassis_x }",
        "\t\tfolder = {",
        "\t\t\tname = f",
        "\t\t\tposition = { x = -4 y = @1936 }",
        "\t\t}",
        "\t\tcategories = { all_armour",
        "\t\t\tcat_x",
        "\t\t}",
        "\t\tresearch_cost = 3",
        "\t\tstart_year = 1938",
        "\t}",
        "\tt_motor = {",
        "\t\tenable_equipments = {",
        "\t\t\tmotorized_equipment_1",
        "\t\t}",
        "\t\tresearch_cost = 1.5",
        "\t\tstart_year = 1936",
        "\t}",
        "}",
    ])
    return lines


GUN_LINES = [
    "technologies = {",
    "\t@1934 = 1",
    "\tsmall_gun = {",
    "\t\tpath = { leads_to_tech = x research_cost_coeff = 1 }",
    "\t\tdependencies = { medium_gun2 = 1 }",
    "\t\tresearch_cost = 1",
    "\t\tstart_year = 1934",
    "\t}",
    "\tmedium_gun2 = {",
    "\t\tresearch_cost = 1.2",
    "\t}",
    "\tt_radio = {",
    "\t\tresearch_cost = 5",
    "\t}",
    "}",
]


class HullResearchTests(unittest.TestCase):
    def test_find_hulls_ignores_research_cost_coeff(self):
        data = crlf(hull_lines())
        hulls = hr.find_hulls(data, "NSB_X.txt")
        self.assertEqual([h.name for h in hulls], ["t_light", "t_medium", "t_chassis_x"])
        light, medium, chassis_x = hulls
        self.assertEqual(light.file, "NSB_X.txt")
        self.assertEqual(text(data, light.year_span), b"1937")
        self.assertEqual(text(data, light.cost_span), b"1")
        self.assertEqual(light.cost_span[0], data.index(b"research_cost = 1") + len(b"research_cost = "))
        self.assertEqual(light.start_years, ["1937"])
        self.assertEqual(light.research_costs, ["1"])
        self.assertEqual(medium.start_years, ["1937"])
        self.assertEqual(text(data, medium.year_span), b"1937")
        self.assertEqual(text(data, medium.cost_span), b"2.5")
        self.assertEqual(text(data, chassis_x.year_span), b"1938")
        self.assertEqual(text(data, chassis_x.cost_span), b"3")

    def test_find_hulls_skips_non_hull(self):
        data = crlf(hull_lines())
        names = [h.name for h in hr.find_hulls(data, "NSB_X.txt")]
        self.assertNotIn("t_motor", names)

    def test_find_hulls_skips_decoys_in_nested_blocks_comments_strings(self):
        lead = ['\t\tname = "x { start_year = 1805"']
        decoys = [
            "\t\tallow = { research_cost = 99 start_year = 1800 }",
            "\t\tdependencies = { start_year = 1801 }",
            "\t\t# start_year = 1802",
            '\t\tname = "x # start_year = 1803 {"',
            '\t\tdesc = "} research_cost = 98 = y"',
        ]
        data = crlf(hull_lines(decoys=decoys, lead_decoys=lead))
        hulls = hr.find_hulls(data, "NSB_X.txt")
        self.assertEqual([h.name for h in hulls], ["t_light", "t_medium", "t_chassis_x"])
        self.assertEqual(hulls[0].start_years, ["1937"])
        self.assertEqual(hulls[0].research_costs, ["1"])
        self.assertEqual(text(data, hulls[0].year_span), b"1937")
        self.assertEqual(text(data, hulls[0].cost_span), b"1")

    def test_find_techs_by_name_ignores_nested_decoys(self):
        data = crlf(GUN_LINES)
        techs = hr.find_techs(data, "Tank_modules.txt", {"small_gun", "medium_gun2"})
        self.assertEqual([t.name for t in techs], ["small_gun", "medium_gun2"])
        self.assertEqual(techs[0].research_costs, ["1"])
        self.assertEqual(techs[1].research_costs, ["1.2"])
        self.assertEqual(text(data, techs[0].cost_span), b"1")
        self.assertEqual(text(data, techs[1].cost_span), b"1.2")
        self.assertNotIn("t_radio", [t.name for t in techs])
        self.assertEqual(hr.find_techs(data, "Tank_modules.txt", {"no_such_tech"}), [])

    def test_unbalanced_braces_raise_parseerror(self):
        data = crlf(hull_lines())
        broken = data[:data.rindex(b"}")]
        with self.assertRaises(hr.ParseError):
            hr.find_hulls(broken, "NSB_X.txt")

    def test_unmatched_closing_brace_raises_parseerror(self):
        data = crlf(hull_lines())
        for label, tail in (("at the end", b"\r\n}"), ("balanced again later", b"\r\n}\r\nx = {\r\n")):
            with self.subTest(label):
                with self.assertRaises(hr.ParseError) as cm:
                    hr.find_hulls(data + tail, "NSB_X.txt")
                self.assertIn(f"NSB_X.txt: unmatched '}}' at byte {len(data) + 2}", str(cm.exception))

    def test_module_tables_match_plan(self):
        guns = {
            "automatic_gun": ("1", "1"), "automatic_gun2": ("1", "1"), "automatic_gun3": ("1", "1"),
            "automatic_gun4": ("1", "1"),
            "automatic_gun5": ("0.2", "1"),
            "rocket": ("0.6", "1"), "rocket2": ("0.6", "1"),
            "small_gun": ("1", "2"), "small_gun2": ("1", "2"), "small_gun3": ("1", "2"),
            "medium_gun2": ("1", "2"), "medium_gun3": ("1", "2"),
            "support_gun": ("1", "2"), "support_gun2": ("1", "2"), "support_gun3": ("1", "2"),
            "howizer": ("1", "2"), "howizer2": ("1", "2"), "siege_gun": ("1", "2"),
            "medium_gun4": ("1.2", "2"), "heavy_gun": ("1.2", "2"), "very_heavy_gun": ("1.2", "2"),
            "super_heavy_gun": ("1.2", "2"),
            "heavy_gun2": ("1.3", "2"), "very_heavy_gun2": ("1.3", "2"),
        }
        self.assertEqual(hr.FILES, HULL_FILES)
        self.assertEqual(hr.GUNS, guns)
        self.assertEqual(set(guns), GUN_NAMES)
        self.assertEqual(hr.GUN_FILE, "Tank_modules.txt")
        self.assertEqual(hr.HULL_COST, "3.85")
        self.assertEqual(hr.LIGHT_HULL_COST, "1.925")

    def test_hull_cost_rule(self):
        cases = {
            "ger_1940_light_tank_chassis": "1.925",
            "gen_1934_light_tank_chassis": "1.925",
            "t_light": "1.925",
            "ger_1940_medium_tank_chassis": "3.85",
            "ger_1942_super_heavy_tank_chassis": "3.85",
            "amphibious_tank_chassis_bul": "3.85",
            "t_medium": "3.85",
            "highlight_tank_chassis": "3.85",
            "lightning_x": "3.85",
        }
        for name, cost in cases.items():
            with self.subTest(name):
                self.assertEqual(hr.hull_cost(name), cost)

    def test_original_years_reads_pre_shift_file(self):
        crlf_data = crlf(hull_lines(light_year="1936"))
        lf_data = crlf_data.replace(b"\r\n", b"\n")
        for fixture in (crlf_data, lf_data):
            calls = []

            def show(ref, path):
                calls.append((ref, path))
                return fixture

            years = hr.original_years(show, ["NSB_X.txt"])
            self.assertEqual(years[("NSB_X.txt", "t_light")], 1936)
            self.assertEqual(years[("NSB_X.txt", "t_medium")], 1937)
            self.assertEqual(years[("NSB_X.txt", "t_chassis_x")], 1938)
            self.assertNotIn(("NSB_X.txt", "t_motor"), years)
            self.assertEqual(calls, [(REF, "common/technologies/NSB_X.txt")])
        self.assertEqual(hr.PRE_SHIFT_REF, REF)

    def test_real_tree_smoke(self):
        root = Path(__file__).resolve().parents[2]
        tech_dir = root / "common" / "technologies"
        if not tech_dir.is_dir():
            self.skipTest("common/technologies not found at " + str(tech_dir))
        hull_count = 0
        for name in HULL_FILES:
            data = (tech_dir / name).read_bytes()
            for hull in hr.find_hulls(data, name):
                hull_count += 1
                self.assertEqual(hull.file, name)
                self.assertEqual(len(hull.start_years), 1, (name, hull.name))
                self.assertEqual(len(hull.research_costs), 1, (name, hull.name))
                self.assertIsNotNone(hull.year_span, (name, hull.name))
                self.assertIsNotNone(hull.cost_span, (name, hull.name))
                self.assertEqual(text(data, hull.year_span).decode("ascii"), hull.start_years[0])
                self.assertEqual(text(data, hull.cost_span).decode("ascii"), hull.research_costs[0])
        self.assertEqual(hull_count, 183)
        data = (tech_dir / "Tank_modules.txt").read_bytes()
        guns = hr.find_techs(data, "Tank_modules.txt", GUN_NAMES)
        self.assertEqual(len(guns), 24)
        self.assertEqual({g.name for g in guns}, GUN_NAMES)
        for gun in guns:
            self.assertEqual(len(gun.research_costs), 1, gun.name)
            self.assertIsNotNone(gun.cost_span, gun.name)
            self.assertEqual(text(data, gun.cost_span).decode("ascii"), gun.research_costs[0])

    def test_real_tree_is_at_the_target_state(self):
        root = Path(__file__).resolve().parents[2]
        tech_dir = root / "common" / "technologies"
        if not tech_dir.is_dir():
            self.skipTest("common/technologies not found at " + str(tech_dir))
        plan = hr.make_plan(
            tech_dir, hr.original_years(functools.partial(hr.git_show, root), HULL_FILES),
            year_offset=1, light_year_offset=0, late_from=1944, keep_years=(("amphibious", 1938), ("medium", 1938)),
            hull_cost_target="2", light_cost_target="1.5", guns=hr.gun_costs("0.8", "1.5"),
        )
        costs = {
            (name, hull.name): hull.research_costs[0]
            for name in HULL_FILES
            for hull in hr.find_hulls(plan.data[name], name)
        }
        lights = {key for key in costs if re.fullmatch(r"[a-z]{3}_[0-9]{4}_light_tank_chassis", key[1])}
        self.assertEqual(len(costs), 183)
        self.assertEqual(len(lights), 55)
        self.assertEqual({key for key in costs if "light" in key[1].split("_")}, lights)
        self.assertEqual({cost for key, cost in costs.items() if key not in lights}, {"2"})
        self.assertEqual(plan.edits, [])
        self.assertEqual({costs[key] for key in lights}, {"1.5"})
        guns = {t.name: t.research_costs[0] for t in hr.find_techs(plan.data["Tank_modules.txt"], "Tank_modules.txt", GUN_NAMES)}
        self.assertEqual(len(guns), 24)
        self.assertEqual({name for name, cost in guns.items() if cost == "0.8"},
                         {"automatic_gun", "automatic_gun2", "automatic_gun3", "automatic_gun4", "automatic_gun5", "rocket", "rocket2"})
        self.assertEqual({cost for name, cost in guns.items() if hr.is_auto_gun(name) is False}, {"1.5"})


FILES_XY = ["NSB_X.txt", "NSB_Y.txt"]
ORIGINALS = {("NSB_X.txt", "t_light"): 1936, ("NSB_X.txt", "t_medium"): 1939, ("NSB_Y.txt", "t_light"): 1936}
THREE_GUNS = {"small_gun": ("1", "2"), "rocket": ("0.6", "1"), "automatic_gun": ("1", "1")}
LIGHT_BODY = ["\t\tstart_year = 1937", "\t\tresearch_cost = 1"]


def encode(lines, eol="\r\n", final=True):
    return (eol.join(lines) + (eol if final else "")).encode("utf-8")


def x_lines(light_body=LIGHT_BODY, medium_year="1940", light_extra=(), medium_cost="2"):
    return [
        "technologies = {",
        "\tt_light = {",
        "\t\tenable_equipments = {",
        "\t\t\tlight_tank_chassis_1",
        "\t\t}",
        *light_body,
        *light_extra,
        "\t}",
        "\tt_medium = {",
        "\t\tenable_equipments = {",
        "\t\t\tmedium_tank_chassis_1",
        "\t\t}",
        "\t\tstart_year = " + medium_year + " # note",
        "\t\tresearch_cost = " + medium_cost,
        "\t}",
        "\tt_motor = {",
        "\t\tenable_equipments = {",
        "\t\t\tmotorized_equipment_1",
        "\t\t}",
        "\t\tstart_year = 1936",
        "\t\tresearch_cost = 1.5",
        "\t}",
        "}",
    ]


def y_lines(year="1937", cost="1"):
    return [
        "technologies = {",
        "\tt_light = {",
        "\t\tenable_equipments = {",
        "\t\t\tlight_tank_chassis_1",
        "\t\t}",
        "\t\tstart_year = " + year,
        "\t\tresearch_cost = " + cost,
        "\t}",
        "}",
    ]


def gun_lines(small_body=("\t\tresearch_cost = 1",), extra=()):
    return [
        "technologies = {",
        "\t@1934 = 1",
        "\tsmall_gun = {",
        "\t\tpath = { leads_to_tech = x research_cost_coeff = 1 }",
        "\t\tdependencies = { medium_gun2 = 1 }",
        *small_body,
        "\t\tstart_year = 1934",
        "\t}",
        "\tmedium_gun2 = {",
        "\t\tresearch_cost = 1.2",
        "\t}",
        "\tautomatic_gun = {",
        "\t\tresearch_cost = 1",
        "\t}",
        "\trocket = {",
        "\t\tresearch_cost = 0.6",
        "\t}",
        *extra,
        "\tt_radio = {",
        "\t\tresearch_cost = 5",
        "\t}",
        "}",
    ]


PRE_SHIFT = {
    "common/technologies/NSB_X.txt": encode(
        x_lines(light_body=["\t\tstart_year = 1936", "\t\tresearch_cost = 1"], medium_year="1939")
    ),
    "common/technologies/NSB_Y.txt": encode(y_lines("1936")),
}
X_AT_HULL_COST = encode(
    x_lines(light_body=["\t\tstart_year = 1936", "\t\tresearch_cost = 3.85"], medium_year="1939", medium_cost="3.85")
)
Y_AT_HULL_COST = encode(y_lines("1936", cost="3.85"))


def fake_show(ref, path):
    return PRE_SHIFT[path]


def item(data, name):
    start = data.index(b"\t" + name.encode("ascii") + b" = {")
    return data[start:data.index(b"\n\t}", start) + 3]


def changed_lines(before, after):
    old, new = before.split(b"\n"), after.split(b"\n")
    if len(old) != len(new):
        raise AssertionError(f"line count changed: {len(old)} to {len(new)}")
    return sorted(b for a, b in zip(old, new) if a != b)


def snapshot(folder):
    return {p.name: p.read_bytes() for p in sorted(folder.iterdir())}


def failing_replace(n, before_raise=None):
    """A stand-in for os.replace that calls the real one, except on call number n (or each number in a tuple n),
    where it raises OSError."""
    real = os.replace
    calls = []
    failing = (n,) if isinstance(n, int) else n

    def replace(src, dst, *args, **kwargs):
        calls.append((Path(src).name, Path(dst).name))
        if len(calls) in failing:
            if before_raise is not None:
                before_raise()
            raise OSError("injected failure")
        return real(src, dst, *args, **kwargs)

    replace.calls = calls
    return replace


def replace_then(n, action):
    """A stand-in for os.replace that calls the real one and runs action() once call number n has completed."""
    real = os.replace
    calls = []

    def replace(src, dst, *args, **kwargs):
        calls.append((Path(src).name, Path(dst).name))
        real(src, dst, *args, **kwargs)
        if len(calls) == n:
            action()

    replace.calls = calls
    return replace


def run_main(root, *argv, show=fake_show):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = hr.main(["--root", str(root), *argv], show=show, files=FILES_XY, guns={})
    return code, out.getvalue(), err.getvalue()


def manifest_entry(old, new):
    return {
        "sha256_before": hr.sha256(old),
        "sha256_after": hr.sha256(new),
        "old_bytes_b64": base64.b64encode(old).decode("ascii"),
    }


def hull_plan(tech, originals=ORIGINALS):
    return hr.make_plan(tech, originals, files=FILES_XY, guns={})


def full_plan(tech):
    return hr.make_plan(tech, ORIGINALS, files=FILES_XY, gun_file="Tank_modules.txt", guns=THREE_GUNS)


def gun_plan(tech, guns=THREE_GUNS):
    return hr.make_plan(tech, {}, files=[], gun_file="Tank_modules.txt", guns=guns)


class PlanApplyRevertTests(unittest.TestCase):
    def new_tree(self, hulls=True, guns=False, x=None, y=None, gun=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        tech = root / "common" / "technologies"
        tech.mkdir(parents=True)
        if hulls:
            (tech / "NSB_X.txt").write_bytes(encode(x_lines()) if x is None else x)
            (tech / "NSB_Y.txt").write_bytes(encode(y_lines()) if y is None else y)
        if guns:
            (tech / "Tank_modules.txt").write_bytes(encode(gun_lines(), final=False) if gun is None else gun)
        return root, tech

    def test_incomplete_hull_stops_plan(self):
        cases = {
            "no start_year": ["\t\tresearch_cost = 1"],
            "no research_cost": ["\t\tstart_year = 1937"],
            "duplicate start_year": ["\t\tstart_year = 1937", "\t\tstart_year = 1937", "\t\tresearch_cost = 1"],
            "start_year = @x": ["\t\tstart_year = @x", "\t\tresearch_cost = 1"],
        }
        for label, body in cases.items():
            with self.subTest(label):
                root, tech = self.new_tree(x=encode(x_lines(light_body=body)))
                before = snapshot(tech)
                with self.assertRaises(hr.IncompleteHull) as cm:
                    hull_plan(tech)
                self.assertIn("NSB_X.txt", str(cm.exception))
                self.assertIn("t_light", str(cm.exception))
                manifest = root / "m.json"
                err = io.StringIO()
                with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                    code = hr.main(
                        ["--root", str(root), "--apply", "--manifest", str(manifest)],
                        show=fake_show, files=FILES_XY, guns={},
                    )
                self.assertEqual(code, 1)
                self.assertIn("NSB_X.txt:t_light", err.getvalue())
                self.assertFalse(manifest.exists())
                self.assertEqual(snapshot(tech), before)

    def test_missing_original_year_stops_plan(self):
        root, tech = self.new_tree()
        originals = dict(ORIGINALS)
        del originals[("NSB_Y.txt", "t_light")]
        with self.assertRaises(hr.UnknownOriginalYear) as cm:
            hull_plan(tech, originals)
        self.assertIn("NSB_Y.txt", str(cm.exception))

    def test_year_delta_not_one_stops_plan(self):
        root, tech = self.new_tree(x=encode(x_lines(light_body=["\t\tstart_year = 1938", "\t\tresearch_cost = 1"])))
        with self.assertRaises(hr.UnexpectedYearDelta) as cm:
            hull_plan(tech)
        self.assertIn("t_light", str(cm.exception))

    def test_duplicate_hull_name_stops_plan(self):
        twin = [
            "\tt_light = {",
            "\t\tenable_equipments = {",
            "\t\t\tlight_tank_chassis_1",
            "\t\t}",
            "\t\tstart_year = 1937",
            "\t\tresearch_cost = 1",
            "\t}",
        ]
        lines = x_lines()
        root, tech = self.new_tree(x=encode(lines[:-1] + twin + lines[-1:]))
        with self.assertRaises(hr.IncompleteHull) as cm:
            hull_plan(tech)
        self.assertIn("NSB_X.txt:t_light:appears 2 times in the file", str(cm.exception))

    def test_year_must_be_plain_whole_number(self):
        for year in ("1937.5", "01937"):
            with self.subTest(year):
                body = ["\t\tstart_year = " + year, "\t\tresearch_cost = 1"]
                root, tech = self.new_tree(x=encode(x_lines(light_body=body)))
                with self.assertRaises(hr.IncompleteHull) as cm:
                    hull_plan(tech)
                self.assertIn(f"NSB_X.txt:t_light:start_year = {year} is not a plain whole year", str(cm.exception))

    def test_apply_preserves_bytes_outside_edits(self):
        extra = [
            "\t\t# Panzer für é",
            "\t\ton_research_complete = {",
            '\t\t\tname = "Gefechtsaufklärer"',
            "\t\t}",
        ]
        for eol in ("\r\n", "\n"):
            with self.subTest(eol=repr(eol)):
                before = encode(x_lines(light_extra=extra), eol=eol, final=False)
                root, tech = self.new_tree(x=before, y=encode(y_lines(), eol=eol))
                hr.apply_plan(tech, hull_plan(tech), root / "m.json")
                after = (tech / "NSB_X.txt").read_bytes()
                hulls = hr.find_hulls(after, "NSB_X.txt")
                self.assertEqual(
                    [(h.name, h.start_years, h.research_costs) for h in hulls],
                    [("t_light", ["1936"], ["1.925"]), ("t_medium", ["1939"], ["3.85"])],
                )
                cr = b"\r" if eol == "\r\n" else b""
                expected = [
                    b"\t\tstart_year = 1936" + cr,
                    b"\t\tstart_year = 1939 # note" + cr,
                    b"\t\tresearch_cost = 1.925" + cr,
                    b"\t\tresearch_cost = 3.85" + cr,
                ]
                self.assertEqual(changed_lines(before, after), sorted(expected))
                old_values = {"t_light": (b"1937", b"1"), "t_medium": (b"1940", b"2")}
                restored = bytearray(after)
                spans = []
                for h in hulls:
                    spans.append((h.year_span, old_values[h.name][0]))
                    spans.append((h.cost_span, old_values[h.name][1]))
                for (start, end), value in sorted(spans, reverse=True):
                    restored[start:end] = value
                self.assertEqual(bytes(restored), before)
                self.assertEqual(after.count(b"\r\n"), before.count(b"\r\n"))
                self.assertFalse(after.endswith(b"\n"))
                self.assertIn("é".encode("utf-8"), after)
                self.assertIn('"Gefechtsaufklärer"'.encode("utf-8"), after)
                if eol == "\n":
                    self.assertEqual(after.count(b"\r"), 0)

    def test_plan_gives_light_hulls_their_own_cost(self):
        for label, x, y, expected in (
            (
                "from the old costs", None, None,
                {
                    ("NSB_X.txt", "t_light"): (1937, 1936, "1", "1.925"),
                    ("NSB_X.txt", "t_medium"): (1940, 1939, "2", "3.85"),
                    ("NSB_Y.txt", "t_light"): (1937, 1936, "1", "1.925"),
                },
            ),
            (
                "from 3.85 at the pre-shift years", X_AT_HULL_COST, Y_AT_HULL_COST,
                {
                    ("NSB_X.txt", "t_light"): (1936, 1936, "3.85", "1.925"),
                    ("NSB_Y.txt", "t_light"): (1936, 1936, "3.85", "1.925"),
                },
            ),
        ):
            with self.subTest(label):
                root, tech = self.new_tree(x=x, y=y)
                edits = {
                    (e.file, e.name): (e.old_year, e.new_year, e.old_cost, e.new_cost) for e in hull_plan(tech).edits
                }
                self.assertEqual(edits, expected)

    def test_apply_writes_light_and_other_hull_costs(self):
        for label, x, y, lines, deltas in (
            (
                "from the old costs", None, None,
                {
                    "NSB_X.txt": [
                        b"\t\tresearch_cost = 1.925\r", b"\t\tresearch_cost = 3.85\r",
                        b"\t\tstart_year = 1936\r", b"\t\tstart_year = 1939 # note\r",
                    ],
                    "NSB_Y.txt": [b"\t\tresearch_cost = 1.925\r", b"\t\tstart_year = 1936\r"],
                },
                {"NSB_X.txt": 7, "NSB_Y.txt": 4},
            ),
            (
                "from 3.85 at the pre-shift years", X_AT_HULL_COST, Y_AT_HULL_COST,
                {"NSB_X.txt": [b"\t\tresearch_cost = 1.925\r"], "NSB_Y.txt": [b"\t\tresearch_cost = 1.925\r"]},
                {"NSB_X.txt": 1, "NSB_Y.txt": 1},
            ),
        ):
            with self.subTest(label):
                root, tech = self.new_tree(x=x, y=y)
                before = snapshot(tech)
                delta = hr.apply_plan(tech, hull_plan(tech), root / "m.json")
                after = snapshot(tech)
                values = {
                    (name, h.name): (h.start_years, h.research_costs)
                    for name in FILES_XY
                    for h in hr.find_hulls(after[name], name)
                }
                self.assertEqual(values, {
                    ("NSB_X.txt", "t_light"): (["1936"], ["1.925"]),
                    ("NSB_X.txt", "t_medium"): (["1939"], ["3.85"]),
                    ("NSB_Y.txt", "t_light"): (["1936"], ["1.925"]),
                })
                for name in FILES_XY:
                    self.assertEqual(changed_lines(before[name], after[name]), sorted(lines[name]), name)
                    self.assertEqual(after[name].count(b"\r\n"), before[name].count(b"\r\n"), name)
                    self.assertEqual(after[name].count(b"\n"), after[name].count(b"\r\n"), name)
                    self.assertEqual(len(after[name]) - len(before[name]), deltas[name], name)
                self.assertEqual(item(after["NSB_X.txt"], "t_motor"), item(before["NSB_X.txt"], "t_motor"))
                self.assertEqual(delta, sum(deltas.values()))

    def test_non_hull_untouched(self):
        root, tech = self.new_tree()
        before = (tech / "NSB_X.txt").read_bytes()
        hr.apply_plan(tech, hull_plan(tech), root / "m.json")
        after = (tech / "NSB_X.txt").read_bytes()
        self.assertNotEqual(after, before)
        self.assertEqual(item(after, "t_motor"), item(before, "t_motor"))

    def test_refuses_changed_file(self):
        root, tech = self.new_tree()
        plan = hull_plan(tech)
        first = (tech / "NSB_X.txt").read_bytes()
        second = tech / "NSB_Y.txt"
        second.write_bytes(second.read_bytes() + b"# changed\r\n")
        manifest = root / "m.json"
        with self.assertRaises(hr.ChangedSinceReview):
            hr.apply_plan(tech, plan, manifest)
        self.assertEqual((tech / "NSB_X.txt").read_bytes(), first)
        self.assertFalse(manifest.exists())

    def test_apply_failure_rolls_back(self):
        for label, guns, n, failing in (
            ("hulls, call 2", False, 2, "NSB_Y.txt"),
            ("hulls and guns, call 3", True, 3, "Tank_modules.txt"),
        ):
            with self.subTest(label):
                root, tech = self.new_tree(guns=guns)
                plan = full_plan(tech) if guns else hull_plan(tech)
                before = snapshot(tech)
                root_listing = sorted(os.listdir(root))
                manifest = root / "m.json"
                replace = failing_replace(n)
                with mock.patch.object(hr.os, "replace", replace):
                    with self.assertRaises(OSError):
                        hr.apply_plan(tech, plan, manifest)
                self.assertEqual(replace.calls[n - 1][1], failing)
                self.assertEqual(snapshot(tech), before)
                self.assertEqual(list(tech.glob("*.hrtmp")), [])
                self.assertFalse(manifest.exists())
                self.assertEqual(sorted(os.listdir(tech)), sorted(before))
                self.assertEqual(sorted(os.listdir(root)), root_listing)

    def test_rollback_spares_foreign_edit(self):
        root, tech = self.new_tree()
        plan = hull_plan(tech)
        before = snapshot(tech)
        manifest = root / "m.json"
        foreign = b"foreign edit\r\n"
        replace = failing_replace(2, lambda: (tech / "NSB_X.txt").write_bytes(foreign))
        with mock.patch.object(hr.os, "replace", replace):
            with self.assertRaises(OSError) as cm:
                hr.apply_plan(tech, plan, manifest)
        self.assertEqual((tech / "NSB_X.txt").read_bytes(), foreign)
        self.assertEqual((tech / "NSB_Y.txt").read_bytes(), before["NSB_Y.txt"])
        self.assertFalse(manifest.exists())
        self.assertIn("NSB_X.txt", str(cm.exception))
        self.assertEqual(list(tech.glob("*.hrtmp")), [])

    def test_apply_rechecks_hash_before_each_write(self):
        foreign = b"foreign edit\r\n"
        for label, guns, n, target in (
            ("hulls, after call 1", False, 1, "NSB_Y.txt"),
            ("hulls and guns, after call 2", True, 2, "Tank_modules.txt"),
        ):
            with self.subTest(label):
                root, tech = self.new_tree(guns=guns)
                plan = full_plan(tech) if guns else hull_plan(tech)
                before = snapshot(tech)
                manifest = root / "m.json"
                replace = replace_then(n, lambda: (tech / target).write_bytes(foreign))
                with mock.patch.object(hr.os, "replace", replace):
                    with self.assertRaises(hr.ChangedSinceReview) as cm:
                        hr.apply_plan(tech, plan, manifest)
                self.assertTrue(str(cm.exception).startswith(target + ":"), str(cm.exception))
                written = [dst for _, dst in replace.calls]
                self.assertEqual(written[:n], ["NSB_X.txt", "NSB_Y.txt"][:n])
                self.assertNotIn(target, written)
                self.assertEqual(snapshot(tech), {**before, target: foreign})
                self.assertEqual(list(tech.glob("*.hrtmp")), [])
                self.assertFalse(manifest.exists())

    def test_failed_restore_keeps_manifest(self):
        root, tech = self.new_tree()
        plan = hull_plan(tech)
        before = snapshot(tech)
        manifest = root / "m.json"
        replace = failing_replace((2, 3))
        with mock.patch.object(hr.os, "replace", replace):
            with self.assertRaises(OSError) as cm:
                hr.apply_plan(tech, plan, manifest)
        self.assertEqual([dst for _, dst in replace.calls], ["NSB_X.txt", "NSB_Y.txt", "NSB_X.txt"])
        self.assertTrue(manifest.exists())
        stuck = (tech / "NSB_X.txt").read_bytes()
        self.assertNotEqual(stuck, before["NSB_X.txt"])
        self.assertEqual(hr.sha256(stuck), json.loads(manifest.read_bytes())["files"]["NSB_X.txt"]["sha256_after"])
        self.assertEqual((tech / "NSB_Y.txt").read_bytes(), before["NSB_Y.txt"])
        message = str(cm.exception)
        self.assertIn("NSB_X.txt", message)
        self.assertIn(f"manifest kept at {manifest}; run --revert", message)
        self.assertEqual(list(tech.glob("*.hrtmp")), [])
        self.assertEqual(hr.revert(tech, manifest), 1)
        self.assertEqual(snapshot(tech), before)

    def test_stale_temp_file_stops_apply(self):
        root, tech = self.new_tree()
        (tech / "NSB_Y.txt.hrtmp").write_bytes(b"left over\r\n")
        plan = hull_plan(tech)
        before = snapshot(tech)
        manifest = root / "m.json"
        with self.assertRaises(FileExistsError) as cm:
            hr.apply_plan(tech, plan, manifest)
        self.assertIn("NSB_Y.txt.hrtmp", str(cm.exception))
        self.assertEqual(snapshot(tech), before)
        self.assertFalse(manifest.exists())

    def test_idempotent(self):
        root, tech = self.new_tree(guns=True)
        hr.apply_plan(tech, full_plan(tech), root / "m1.json")
        after = snapshot(tech)
        plan = full_plan(tech)
        self.assertEqual(plan.edits, [])
        manifest = root / "m2.json"
        with mock.patch.object(hr.os, "replace", side_effect=AssertionError("no write expected")):
            self.assertEqual(hr.apply_plan(tech, plan, manifest), 0)
        self.assertEqual(snapshot(tech), after)
        self.assertFalse(manifest.exists())

    def test_second_apply_keeps_manifest(self):
        root, tech = self.new_tree(guns=True)
        before = snapshot(tech)
        plan = full_plan(tech)
        manifest = root / "m.json"
        hr.apply_plan(tech, plan, manifest)
        hr.revert(tech, manifest)
        self.assertTrue(manifest.exists())
        kept = manifest.read_bytes()
        with self.assertRaises(hr.ManifestExists):
            hr.apply_plan(tech, plan, manifest)
        self.assertEqual(manifest.read_bytes(), kept)
        self.assertEqual(snapshot(tech), before)

    def test_revert_restores_bytes(self):
        for guns in (False, True):
            with self.subTest(guns=guns):
                root, tech = self.new_tree(guns=guns)
                before = snapshot(tech)
                manifest = root / "m.json"
                hr.apply_plan(tech, full_plan(tech) if guns else hull_plan(tech), manifest)
                self.assertNotEqual(snapshot(tech), before)
                self.assertEqual(hr.revert(tech, manifest), 3 if guns else 2)
                self.assertEqual(snapshot(tech), before)

    def test_revert_partial_state(self):
        root, tech = self.new_tree(guns=True)
        before = snapshot(tech)
        manifest = root / "m.json"
        hr.apply_plan(tech, full_plan(tech), manifest)
        (tech / "NSB_Y.txt").write_bytes(before["NSB_Y.txt"])
        self.assertEqual(hr.revert(tech, manifest), 2)
        self.assertEqual(snapshot(tech), before)

    def test_revert_refuses_edited_file(self):
        root, tech = self.new_tree(guns=True)
        manifest = root / "m.json"
        hr.apply_plan(tech, full_plan(tech), manifest)
        second = tech / "NSB_Y.txt"
        second.write_bytes(second.read_bytes() + b"# hand edit\r\n")
        edited = snapshot(tech)
        with mock.patch.object(hr.os, "replace", side_effect=AssertionError("no write expected")):
            with self.assertRaises(hr.ChangedSinceReview):
                hr.revert(tech, manifest)
        self.assertEqual(snapshot(tech), edited)

    def test_revert_rechecks_hash_before_each_restore(self):
        root, tech = self.new_tree(guns=True)
        before = snapshot(tech)
        manifest = root / "m.json"
        hr.apply_plan(tech, full_plan(tech), manifest)
        applied = snapshot(tech)
        foreign = b"foreign edit\r\n"

        def other_session():
            (tech / "NSB_Y.txt").write_bytes(before["NSB_Y.txt"])
            (tech / "Tank_modules.txt").write_bytes(foreign)

        replace = replace_then(1, other_session)
        with mock.patch.object(hr.os, "replace", replace):
            with self.assertRaises(hr.ChangedSinceReview) as cm:
                hr.revert(tech, manifest)
        self.assertTrue(str(cm.exception).startswith("Tank_modules.txt:"), str(cm.exception))
        self.assertEqual(replace.calls, [("NSB_X.txt.hrtmp", "NSB_X.txt")])
        self.assertEqual(snapshot(tech), {**before, "Tank_modules.txt": foreign})
        self.assertEqual(list(tech.glob("*.hrtmp")), [])
        (tech / "Tank_modules.txt").write_bytes(applied["Tank_modules.txt"])
        self.assertEqual(hr.revert(tech, manifest), 1)
        self.assertEqual(snapshot(tech), before)

    def test_revert_refuses_manifest_with_altered_old_bytes(self):
        root, tech = self.new_tree()
        manifest = root / "m.json"
        hr.apply_plan(tech, hull_plan(tech), manifest)
        record = json.loads(manifest.read_bytes())
        record["files"]["NSB_Y.txt"]["old_bytes_b64"] = base64.b64encode(b"not the old bytes\r\n").decode("ascii")
        manifest.write_bytes(json.dumps(record).encode("ascii"))
        applied = snapshot(tech)
        with self.assertRaises(hr.PlanError) as cm:
            hr.revert(tech, manifest)
        self.assertIn("the old bytes of NSB_Y.txt do not hash to its sha256_before", str(cm.exception))
        code, out, err = run_main(root, "--revert", "--manifest", str(manifest))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("NSB_Y.txt", err)
        self.assertEqual(snapshot(tech), applied)

    def test_revert_refuses_manifest_with_path_in_name(self):
        root, tech = self.new_tree()
        outside = tech.parent / "x.txt"
        outside.write_bytes(b"new outside\r\n")
        record = {
            "tech_dir": str(tech),
            "files": {
                "NSB_X.txt": manifest_entry(b"old x\r\n", (tech / "NSB_X.txt").read_bytes()),
                "../x.txt": manifest_entry(b"old outside\r\n", b"new outside\r\n"),
            },
        }
        manifest = root / "m.json"
        manifest.write_bytes(json.dumps(record).encode("ascii"))
        before = snapshot(tech)
        with self.assertRaises(hr.PlanError) as cm:
            hr.revert(tech, manifest)
        self.assertIn("'../x.txt' is not a plain file name", str(cm.exception))
        code, out, err = run_main(root, "--revert", "--manifest", str(manifest))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("../x.txt", err)
        self.assertEqual(outside.read_bytes(), b"new outside\r\n")
        self.assertEqual(snapshot(tech), before)

    def test_gun_costs_applied_and_other_techs_untouched(self):
        root, tech = self.new_tree(hulls=False, guns=True)
        before = (tech / "Tank_modules.txt").read_bytes()
        delta = hr.apply_plan(tech, gun_plan(tech), root / "m.json")
        after = (tech / "Tank_modules.txt").read_bytes()
        costs = {t.name: t.research_costs for t in hr.find_techs(after, "Tank_modules.txt", set(THREE_GUNS))}
        self.assertEqual(costs, {"small_gun": ["2"], "rocket": ["1"], "automatic_gun": ["1"]})
        self.assertEqual(
            changed_lines(before, after), sorted([b"\t\tresearch_cost = 2\r", b"\t\tresearch_cost = 1\r"])
        )
        self.assertEqual(item(after, "medium_gun2"), item(before, "medium_gun2"))
        self.assertEqual(item(after, "t_radio"), item(before, "t_radio"))
        self.assertFalse(before.endswith(b"\n"))
        self.assertFalse(after.endswith(b"\n"))
        self.assertEqual(delta, -2)
        self.assertEqual(len(after) - len(before), -2)

    def test_gun_missing_or_duplicate_stops_plan(self):
        cases = [
            ("absent from the file", gun_lines(), dict(THREE_GUNS, no_such_gun=("1", "2")), "no_such_gun"),
            (
                "duplicated at depth 1",
                gun_lines(extra=["\trocket = {", "\t\tresearch_cost = 0.6", "\t}"]),
                THREE_GUNS,
                "rocket",
            ),
            ("no research_cost", gun_lines(small_body=()), THREE_GUNS, "small_gun"),
            ("research_cost = @x", gun_lines(small_body=("\t\tresearch_cost = @x",)), THREE_GUNS, "small_gun"),
        ]
        for label, lines, guns, name in cases:
            with self.subTest(label):
                root, tech = self.new_tree(hulls=False, guns=True, gun=encode(lines, final=False))
                with self.assertRaises(hr.IncompleteGun) as cm:
                    gun_plan(tech, guns)
                self.assertIn("Tank_modules.txt:" + name, str(cm.exception))

    def test_gun_unexpected_cost_stops_plan(self):
        gun = encode(gun_lines(small_body=("\t\tresearch_cost = 1.5",)), final=False)
        root, tech = self.new_tree(hulls=False, guns=True, gun=gun)
        with self.assertRaises(hr.UnexpectedGunCost) as cm:
            gun_plan(tech)
        self.assertIn("small_gun", str(cm.exception))

    def test_main_output_and_exit_codes(self):
        root, tech = self.new_tree(guns=True)
        before = snapshot(tech)
        manifest = root / "out" / "m.json"

        def run(*argv):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = hr.main(
                    ["--root", str(root), *argv],
                    show=fake_show, files=FILES_XY, gun_file="Tank_modules.txt", guns=THREE_GUNS,
                )
            return code, out.getvalue().splitlines()

        pending = [
            "hulls: 3 in 2 files; start_year edits: 3; research_cost edits: 3",
            "guns: 3 in 1 file; research_cost edits: 2",
        ]
        self.assertEqual(run("--check"), (0, pending))
        self.assertEqual(run(), (0, pending))
        self.assertEqual(snapshot(tech), before)
        self.assertEqual(run("--apply", "--manifest", str(manifest)), (0, ["applied: 8 lines in 3 files; bytes: +9"]))
        self.assertTrue(manifest.exists())
        self.assertEqual(
            run("--check"),
            (0, [
                "hulls: 3 in 2 files; start_year edits: 0; research_cost edits: 0",
                "guns: 3 in 1 file; research_cost edits: 0",
                "all at target",
            ]),
        )
        self.assertEqual(run("--revert", "--manifest", str(manifest)), (0, ["reverted: 3 files"]))
        self.assertEqual(snapshot(tech), before)
        for mode in ("--apply", "--revert"):
            with self.subTest(mode):
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                    hr.main(
                        ["--root", str(root), mode],
                        show=fake_show, files=FILES_XY, gun_file="Tank_modules.txt", guns=THREE_GUNS,
                    )
                self.assertEqual(cm.exception.code, 2)

    def test_main_light_run_from_hull_cost(self):
        root, tech = self.new_tree(x=X_AT_HULL_COST, y=Y_AT_HULL_COST)
        before = snapshot(tech)
        manifest = root / "m.json"
        self.assertEqual(
            run_main(root, "--check"),
            (0, "hulls: 3 in 2 files; start_year edits: 0; research_cost edits: 2\n"
                "guns: 0 in 0 files; research_cost edits: 0\n", ""),
        )
        self.assertEqual(
            run_main(root, "--apply", "--manifest", str(manifest)),
            (0, "applied: 2 lines in 2 files; bytes: +2\n", ""),
        )
        self.assertEqual(
            run_main(root, "--check"),
            (0, "hulls: 3 in 2 files; start_year edits: 0; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\nall at target\n", ""),
        )
        self.assertEqual(run_main(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 2 files\n", ""))
        self.assertEqual(snapshot(tech), before)

    def test_undo_runs_newest_first(self):
        later = b"# a later session's edit\r\n"
        at_hull_cost = {"NSB_X.txt": X_AT_HULL_COST, "NSB_Y.txt": Y_AT_HULL_COST}
        applied_light = "applied: 2 lines in 2 files; bytes: +2\n"
        with self.subTest("each manifest, newest first"):
            root, tech = self.new_tree()
            old = snapshot(tech)
            main_manifest, light_manifest = root / "main.json", root / "light.json"
            with mock.patch.object(hr, "LIGHT_HULL_COST", hr.HULL_COST):
                self.assertEqual(
                    run_main(root, "--apply", "--manifest", str(main_manifest)),
                    (0, "applied: 6 lines in 2 files; bytes: +9\n", ""),
                )
            self.assertEqual(snapshot(tech), at_hull_cost)
            main_record = main_manifest.read_bytes()
            foreign = {name: data + later for name, data in at_hull_cost.items()}
            for name, data in foreign.items():
                (tech / name).write_bytes(data)
            with mock.patch.object(hr.os, "replace", side_effect=AssertionError("no write expected")):
                code, out, err = run_main(root, "--apply", "--manifest", str(main_manifest))
            self.assertEqual((code, out), (1, ""))
            self.assertIn(f"{main_manifest}: already exists; a manifest is never overwritten", err)
            self.assertEqual(main_manifest.read_bytes(), main_record)
            self.assertEqual(snapshot(tech), foreign)
            self.assertEqual(run_main(root, "--apply", "--manifest", str(light_manifest)), (0, applied_light, ""))
            lit = snapshot(tech)
            code, out, err = run_main(root, "--revert", "--manifest", str(main_manifest))
            self.assertEqual((code, out), (1, ""))
            self.assertIn("holds neither the bytes before nor the bytes after the apply", err)
            self.assertEqual(snapshot(tech), lit)
            self.assertEqual(
                run_main(root, "--revert", "--manifest", str(light_manifest)), (0, "reverted: 2 files\n", "")
            )
            self.assertEqual(snapshot(tech), foreign)
            for name, data in at_hull_cost.items():
                (tech / name).write_bytes(data)
            self.assertEqual(
                run_main(root, "--revert", "--manifest", str(main_manifest)), (0, "reverted: 2 files\n", "")
            )
            self.assertEqual(snapshot(tech), old)
        with self.subTest("a forward run when a later edit blocks the light manifest"):
            root, tech = self.new_tree(x=X_AT_HULL_COST, y=Y_AT_HULL_COST)
            light_manifest, undo_manifest = root / "light.json", root / "undo.json"
            self.assertEqual(run_main(root, "--apply", "--manifest", str(light_manifest)), (0, applied_light, ""))
            edited = snapshot(tech)
            edited["NSB_Y.txt"] += later
            (tech / "NSB_Y.txt").write_bytes(edited["NSB_Y.txt"])
            code, out, err = run_main(root, "--revert", "--manifest", str(light_manifest))
            self.assertEqual((code, out), (1, ""))
            self.assertIn("NSB_Y.txt: holds neither the bytes before nor the bytes after the apply", err)
            self.assertEqual(snapshot(tech), edited)
            with mock.patch.object(hr, "LIGHT_HULL_COST", hr.HULL_COST):
                self.assertEqual(
                    run_main(root, "--apply", "--manifest", str(undo_manifest)),
                    (0, "applied: 2 lines in 2 files; bytes: -2\n", ""),
                )
            self.assertEqual(snapshot(tech), {**at_hull_cost, "NSB_Y.txt": Y_AT_HULL_COST + later})

    def test_main_reports_git_and_os_errors(self):
        git_error = subprocess.CalledProcessError(128, ["git", "show"], output=b"", stderr=b"fatal: bad revision")
        for label, exc, expected in (
            ("git", git_error, ["returned non-zero exit status 128", "fatal: bad revision"]),
            ("os", OSError("the disk is gone"), ["the disk is gone"]),
        ):
            with self.subTest(label):
                root, tech = self.new_tree()
                before = snapshot(tech)
                manifest = root / "m.json"

                def show(ref, path, exc=exc):
                    raise exc

                code, out, err = run_main(root, "--apply", "--manifest", str(manifest), show=show)
                self.assertEqual((code, out), (1, ""))
                for text_part in expected:
                    self.assertIn(text_part, err)
                self.assertFalse(manifest.exists())
                self.assertEqual(snapshot(tech), before)

    def test_year_offset_one_sets_the_shifted_years(self):
        root, tech = self.new_tree(x=X_AT_HULL_COST, y=Y_AT_HULL_COST)
        before = snapshot(tech)
        manifest = root / "m.json"
        self.assertEqual(
            run_main(root, "--check", "--year-offset", "1"),
            (0, "hulls: 3 in 2 files; start_year edits: 3; research_cost edits: 2\n"
                "guns: 0 in 0 files; research_cost edits: 0\n", ""),
        )
        self.assertEqual(
            run_main(root, "--apply", "--year-offset", "1", "--manifest", str(manifest)),
            (0, "applied: 5 lines in 2 files; bytes: +2\n", ""),
        )
        x_after, y_after = (tech / "NSB_X.txt").read_bytes(), (tech / "NSB_Y.txt").read_bytes()
        self.assertEqual(
            [(t.name, t.start_years, t.research_costs) for t in hr.find_hulls(x_after, "NSB_X.txt")],
            [("t_light", ["1937"], ["1.925"]), ("t_medium", ["1940"], ["3.85"])],
        )
        self.assertEqual(
            [(t.name, t.start_years, t.research_costs) for t in hr.find_hulls(y_after, "NSB_Y.txt")],
            [("t_light", ["1937"], ["1.925"])],
        )
        self.assertEqual(
            run_main(root, "--check", "--year-offset", "1"),
            (0, "hulls: 3 in 2 files; start_year edits: 0; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\nall at target\n", ""),
        )
        self.assertEqual(run_main(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 2 files\n", ""))
        self.assertEqual(snapshot(tech), before)

    def test_year_offset_one_changes_only_the_year_numbers(self):
        x = encode(x_lines(light_body=["\t\tstart_year = 1936", "\t\tresearch_cost = 1.925"], medium_year="1939",
                           medium_cost="3.85"))
        y = encode(y_lines("1936", cost="1.925"))
        root, tech = self.new_tree(x=x, y=y)
        before = snapshot(tech)
        self.assertEqual(
            run_main(root, "--apply", "--year-offset", "1", "--manifest", str(root / "m.json")),
            (0, "applied: 3 lines in 2 files; bytes: +0\n", ""),
        )
        after = snapshot(tech)
        self.assertEqual(changed_lines(before["NSB_X.txt"], after["NSB_X.txt"]),
                         sorted([b"\t\tstart_year = 1937\r", b"\t\tstart_year = 1940 # note\r"]))
        self.assertEqual(changed_lines(before["NSB_Y.txt"], after["NSB_Y.txt"]), [b"\t\tstart_year = 1937\r"])

    def test_year_offset_zero_is_the_default_and_undoes_the_shift(self):
        x = encode(x_lines(light_body=["\t\tstart_year = 1937", "\t\tresearch_cost = 1.925"], medium_year="1940",
                           medium_cost="3.85"))
        y = encode(y_lines("1937", cost="1.925"))
        root, tech = self.new_tree(x=x, y=y)
        self.assertEqual(
            run_main(root, "--check"),
            (0, "hulls: 3 in 2 files; start_year edits: 3; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\n", ""),
        )
        self.assertEqual(
            run_main(root, "--check", "--year-offset", "1"),
            (0, "hulls: 3 in 2 files; start_year edits: 0; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\nall at target\n", ""),
        )

    def test_year_offset_keeps_the_delta_guard(self):
        root, tech = self.new_tree(x=encode(x_lines(light_body=["\t\tstart_year = 1938", "\t\tresearch_cost = 1"])))
        with self.assertRaises(hr.UnexpectedYearDelta) as cm:
            hr.make_plan(tech, ORIGINALS, files=FILES_XY, guns={}, year_offset=1)
        self.assertIn("t_light", str(cm.exception))

    def test_year_offset_other_than_zero_or_one_is_refused(self):
        root, tech = self.new_tree(x=X_AT_HULL_COST, y=Y_AT_HULL_COST)
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                run_main(root, "--check", "--year-offset", "2")
        self.assertEqual(cm.exception.code, 2)

    def test_light_year_offset_keeps_light_hulls_at_their_own_year(self):
        root, tech = self.new_tree(x=X_AT_HULL_COST, y=Y_AT_HULL_COST)
        before = snapshot(tech)
        manifest = root / "m.json"
        args = ("--year-offset", "1", "--light-year-offset", "0")
        self.assertEqual(
            run_main(root, "--check", *args),
            (0, "hulls: 3 in 2 files; start_year edits: 1; research_cost edits: 2\n"
                "guns: 0 in 0 files; research_cost edits: 0\n", ""),
        )
        self.assertEqual(
            run_main(root, "--apply", *args, "--manifest", str(manifest)),
            (0, "applied: 3 lines in 2 files; bytes: +2\n", ""),
        )
        years = {
            (name, t.name): t.start_years
            for name in ("NSB_X.txt", "NSB_Y.txt")
            for t in hr.find_hulls((tech / name).read_bytes(), name)
        }
        self.assertEqual(
            years,
            {("NSB_X.txt", "t_light"): ["1936"], ("NSB_X.txt", "t_medium"): ["1940"], ("NSB_Y.txt", "t_light"): ["1936"]},
        )
        self.assertEqual(
            run_main(root, "--check", *args),
            (0, "hulls: 3 in 2 files; start_year edits: 0; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\nall at target\n", ""),
        )
        self.assertEqual(run_main(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 2 files\n", ""))
        self.assertEqual(snapshot(tech), before)

    def test_light_year_offset_moves_shifted_light_hulls_back(self):
        x = encode(x_lines(light_body=["\t\tstart_year = 1937", "\t\tresearch_cost = 1.925"], medium_year="1940",
                           medium_cost="3.85"))
        y = encode(y_lines("1937", cost="1.925"))
        root, tech = self.new_tree(x=x, y=y)
        args = ("--year-offset", "1", "--light-year-offset", "0")
        self.assertEqual(
            run_main(root, "--check", *args),
            (0, "hulls: 3 in 2 files; start_year edits: 2; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\n", ""),
        )
        self.assertEqual(
            run_main(root, "--apply", *args, "--manifest", str(root / "m.json")),
            (0, "applied: 2 lines in 2 files; bytes: +0\n", ""),
        )
        self.assertIn("all at target", run_main(root, "--check", *args)[1])

    def test_light_year_offset_alone_leaves_other_hulls_at_the_year_offset(self):
        root, tech = self.new_tree(x=X_AT_HULL_COST, y=Y_AT_HULL_COST)
        self.assertEqual(
            run_main(root, "--check", "--light-year-offset", "1"),
            (0, "hulls: 3 in 2 files; start_year edits: 2; research_cost edits: 2\n"
                "guns: 0 in 0 files; research_cost edits: 0\n", ""),
        )

    def test_light_year_offset_other_than_zero_or_one_is_refused(self):
        root, tech = self.new_tree(x=X_AT_HULL_COST, y=Y_AT_HULL_COST)
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                run_main(root, "--check", "--light-year-offset", "2")
        self.assertEqual(cm.exception.code, 2)


LATE_HULLS = [
    ("ger_1943_medium_tank_chassis", 1944, 1943),
    ("ger_1944_medium_tank_chassis", 1945, 1944),
    ("ger_1945_heavy_tank_chassis", 1946, 1945),
    ("can_1945_heavy_tank_chassis", 1945, 1944),
    ("slo_1939_medium_tank_chassis", 1939, 1938),
    ("ger_1945_light_tank_chassis", 1945, 1945),
    ("amphibious_tank_chassis_bul", 1937, 1936),
    ("amphibious_tank_chassis_eng", 1939, 1938),
]


def late_lines(index):
    return spec_lines(LATE_HULLS, index)


def spec_lines(spec, index):
    lines = ["technologies = {"]
    for name, *years in spec:
        light = "light" in name.split("_")
        lines += [
            "\t" + name + " = {", "\t\tenable_equipments = {", "\t\t\tmedium_tank_chassis_1", "\t\t}",
            "\t\tstart_year = " + str(years[index]), "\t\tresearch_cost = " + ("1.925" if light else "3.85"), "\t}",
        ]
    return lines + ["}"]


LATE_NOW = encode(late_lines(0))
LATE_ORIGINAL = encode(late_lines(1))
LATE_ORIGINALS = {("NSB_L.txt", name): original for name, _, original in LATE_HULLS}
LATE_ARGS = ("--year-offset", "1", "--light-year-offset", "0", "--late-from", "1944", "--keep-year", "amphibious:1938")


def late_show(ref, path):
    return {"common/technologies/NSB_L.txt": LATE_ORIGINAL}[path]


def run_late(root, *argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = hr.main(["--root", str(root), *argv], show=late_show, files=["NSB_L.txt"], guns={})
    return code, out.getvalue(), err.getvalue()


class LateYearTests(unittest.TestCase):
    def new_tree(self, now=LATE_NOW):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        tech = root / "common" / "technologies"
        tech.mkdir(parents=True)
        (tech / "NSB_L.txt").write_bytes(now)
        return root, tech

    def plan(self, tech, **kwargs):
        return hr.make_plan(tech, LATE_ORIGINALS, files=["NSB_L.txt"], guns={}, year_offset=1, light_year_offset=0, **kwargs)

    def spec_plan(self, spec, light=0, **kwargs):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tech = Path(tmp.name) / "common" / "technologies"
        tech.mkdir(parents=True)
        (tech / "NSB_L.txt").write_bytes(encode(spec_lines(spec, 0)))
        originals = {("NSB_L.txt", name): years[1] for name, *years in spec}
        return hr.make_plan(tech, originals, files=["NSB_L.txt"], guns={}, year_offset=1, light_year_offset=light, **kwargs)

    def test_name_year_is_the_year_word_of_the_hull_name(self):
        self.assertEqual(hr.name_year("ger_1943_medium_tank_chassis"), 1943)
        self.assertEqual(hr.name_year("gen_1944_light_tank_chassis"), 1944)
        self.assertIsNone(hr.name_year("amphibious_tank_chassis_bul"))
        self.assertIsNone(hr.name_year("t_medium"))
        self.assertIsNone(hr.name_year("ger_19450_medium_tank_chassis"))

    def test_without_late_from_the_hulls_keep_their_pre_shift_year_plus_one(self):
        root, tech = self.new_tree()
        self.assertEqual(self.plan(tech).edits, [])

    def test_late_from_gives_late_hulls_their_name_year_and_other_hulls_name_year_plus_one(self):
        root, tech = self.new_tree()
        edits = self.plan(tech, late_from=1944).edits
        self.assertEqual(
            sorted((e.name, e.old_year, e.new_year) for e in edits),
            [("ger_1944_medium_tank_chassis", 1945, 1944), ("ger_1945_heavy_tank_chassis", 1946, 1945),
             ("slo_1939_medium_tank_chassis", 1939, 1940)],
        )
        self.assertEqual({(e.old_cost, e.new_cost) for e in edits}, {("3.85", "3.85")})

    def test_late_from_leaves_lights_and_hulls_without_a_name_year_alone(self):
        root, tech = self.new_tree()
        names = {e.name for e in self.plan(tech, late_from=1944).edits}
        self.assertNotIn("ger_1945_light_tank_chassis", names)
        self.assertNotIn("amphibious_tank_chassis_bul", names)
        self.assertNotIn("can_1945_heavy_tank_chassis", names)

    def test_late_from_keeps_the_delta_guard(self):
        bad = LATE_NOW.replace(b"start_year = 1945\r\n\t\tresearch_cost = 3.85", b"start_year = 1947\r\n\t\tresearch_cost = 3.85", 1)
        self.assertNotEqual(bad, LATE_NOW)
        root, tech = self.new_tree(bad)
        with self.assertRaises(hr.UnexpectedYearDelta):
            self.plan(tech, late_from=1944)

    def test_main_check_apply_check_revert(self):
        root, tech = self.new_tree()
        before = snapshot(tech)
        manifest = root / "m.json"
        self.assertEqual(
            run_late(root, "--check", *LATE_ARGS),
            (0, "hulls: 8 in 1 file; start_year edits: 4; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\n", ""),
        )
        self.assertEqual(run_late(root, "--apply", "--manifest", str(manifest), *LATE_ARGS),
                         (0, "applied: 4 lines in 1 file; bytes: +0\n", ""))
        years = {t.name: t.start_years[0] for t in hr.find_hulls((tech / "NSB_L.txt").read_bytes(), "NSB_L.txt")}
        self.assertEqual(
            years,
            {"ger_1943_medium_tank_chassis": "1944", "ger_1944_medium_tank_chassis": "1944",
             "ger_1945_heavy_tank_chassis": "1945", "can_1945_heavy_tank_chassis": "1945",
             "slo_1939_medium_tank_chassis": "1940", "ger_1945_light_tank_chassis": "1945",
             "amphibious_tank_chassis_bul": "1937", "amphibious_tank_chassis_eng": "1938"},
        )
        self.assertEqual(
            run_late(root, "--check", *LATE_ARGS),
            (0, "hulls: 8 in 1 file; start_year edits: 0; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\nall at target\n", ""),
        )
        self.assertEqual(run_late(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 1 file\n", ""))
        self.assertEqual(snapshot(tech), before)

    def test_keep_year_gives_matching_hulls_offset_zero_and_only_them(self):
        root, tech = self.new_tree()
        edits = self.plan(tech, late_from=1944, keep_years=(("amphibious", 1938),)).edits
        self.assertEqual(len(edits), 4)
        self.assertEqual([(e.name, e.old_year, e.new_year) for e in edits if "amphibious" in e.name],
                         [("amphibious_tank_chassis_eng", 1939, 1938)])

    def test_keep_year_works_without_late_from(self):
        root, tech = self.new_tree()
        edits = self.plan(tech, keep_years=(("amphibious", 1938),)).edits
        self.assertEqual([(e.name, e.old_year, e.new_year) for e in edits], [("amphibious_tank_chassis_eng", 1939, 1938)])

    def test_keep_year_must_be_a_word_and_a_year(self):
        root, tech = self.new_tree()
        for bad in ("amphibious", ":1938", "amphibious:soon"):
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    run_late(root, "--check", "--keep-year", bad)
            self.assertEqual(cm.exception.code, 2, bad)

    def test_two_year_words_stop_the_plan(self):
        with self.assertRaises(hr.AmbiguousHullName):
            hr.name_year("ger_1936_1943_medium_tank_chassis")
        with self.assertRaises(hr.AmbiguousHullName):
            self.spec_plan([("ger_1936_1943_medium_tank_chassis", 1944, 1943)], late_from=1944)

    def test_name_year_far_from_the_pre_shift_year_stops_the_plan(self):
        for spec in ([("ger_1943_medium_tank_chassis", 1936, 1936)], [("ger_1936_medium_tank_chassis", 1943, 1943)]):
            with self.assertRaises(hr.UnexpectedYearDelta) as cm:
                self.spec_plan(spec, late_from=1944)
            self.assertIn("more than one", str(cm.exception))

    def test_keep_year_that_matches_no_hull_stops_the_plan(self):
        for pair in (("amphibous", 1938), ("amphibious", 1940)):
            with self.assertRaises(hr.UnusedKeepYear) as cm:
                self.spec_plan(LATE_HULLS, late_from=1944, keep_years=(pair,))
            self.assertIn(f"{pair[0]}:{pair[1]}", str(cm.exception))
        root, tech = self.new_tree()
        code, out, err = run_late(root, "--check", "--year-offset", "1", "--late-from", "1944", "--keep-year", "amphibous:1938")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("amphibous:1938", err)

    def test_keep_year_matches_whole_words_and_the_base_year(self):
        spec = [("amphibiousx_tank_chassis", 1939, 1938), ("xamphibious_tank_chassis", 1939, 1938),
                ("amphibious_tank_chassis_a", 1939, 1938), ("amphibious_tank_chassis_b", 1937, 1936)]
        edits = self.spec_plan(spec, keep_years=(("amphibious", 1938),)).edits
        self.assertEqual([(e.name, e.old_year, e.new_year) for e in edits], [("amphibious_tank_chassis_a", 1939, 1938)])

    def test_keep_year_compares_the_base_year_not_the_pre_shift_year(self):
        spec = [("slo_1938_amphibious_tank_chassis", 1938, 1937)]
        self.assertEqual(self.spec_plan(spec, late_from=1944, keep_years=(("amphibious", 1938),)).edits, [])
        self.assertEqual([(e.old_year, e.new_year) for e in self.spec_plan(spec, late_from=1944).edits], [(1938, 1939)])

    def test_late_from_applies_to_light_hulls_too(self):
        spec = [("ger_1945_light_tank_chassis", 1946, 1945)]
        self.assertEqual(self.spec_plan(spec, light=1).edits, [])
        self.assertEqual([(e.old_year, e.new_year) for e in self.spec_plan(spec, light=1, late_from=1944).edits], [(1946, 1945)])

    def test_repeated_keep_year_options_all_count(self):
        root, tech = self.new_tree()
        args = ("--year-offset", "1", "--light-year-offset", "0", "--late-from", "1944")
        code, out, err = run_late(root, "--check", *args, "--keep-year", "amphibious:1938", "--keep-year", "amphibious:1936")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("start_year edits: 5;", out)

    def test_late_from_outside_the_game_years_is_refused(self):
        root, tech = self.new_tree()
        for bad in ("0", "194", "19440"):
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    run_late(root, "--check", "--late-from", bad)
            self.assertEqual(cm.exception.code, 2, bad)

    def test_late_from_must_be_a_whole_year(self):
        root, tech = self.new_tree()
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                run_late(root, "--check", "--late-from", "soon")
        self.assertEqual(cm.exception.code, 2)


class CostOptionTests(unittest.TestCase):
    def new_tree(self, guns=False):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        tech = root / "common" / "technologies"
        tech.mkdir(parents=True)
        if guns:
            (tech / "Tank_modules.txt").write_bytes(encode(gun_lines(small_body=("\t\tresearch_cost = 2",))))
        else:
            (tech / "NSB_L.txt").write_bytes(LATE_NOW)
        return root, tech

    def hull_values(self, tech):
        hulls = hr.find_hulls((tech / "NSB_L.txt").read_bytes(), "NSB_L.txt")
        return {t.name: (t.start_years[0], t.research_costs[0]) for t in hulls}

    def run_guns(self, root, *argv):
        out, err = io.StringIO(), io.StringIO()
        base = {"small_gun": ("1", "2"), "automatic_gun": ("1", "1")}
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = hr.main(["--root", str(root), *argv], show=fake_show, files=[], gun_file="Tank_modules.txt", guns=base)
        return code, out.getvalue(), err.getvalue()

    def test_hull_cost_options_set_the_two_costs_and_leave_the_years_alone(self):
        root, tech = self.new_tree()
        self.assertEqual(run_late(root, "--apply", "--manifest", str(root / "years.json"), *LATE_ARGS)[0], 0)
        before = snapshot(tech)
        values = self.hull_values(tech)
        args = (*LATE_ARGS, "--hull-cost", "2", "--light-hull-cost", "1.5")
        self.assertEqual(
            run_late(root, "--check", *args),
            (0, "hulls: 8 in 1 file; start_year edits: 0; research_cost edits: 8\n"
                "guns: 0 in 0 files; research_cost edits: 0\n", ""),
        )
        manifest = root / "m.json"
        self.assertEqual(run_late(root, "--apply", "--manifest", str(manifest), *args),
                         (0, "applied: 8 lines in 1 file; bytes: -23\n", ""))
        after = self.hull_values(tech)
        self.assertEqual({name: year for name, (year, _) in after.items()}, {name: year for name, (year, _) in values.items()})
        self.assertEqual({name: cost for name, (_, cost) in after.items() if "light" in name.split("_")}, {"ger_1945_light_tank_chassis": "1.5"})
        self.assertEqual({cost for name, (_, cost) in after.items() if "light" not in name.split("_")}, {"2"})
        self.assertEqual(
            run_late(root, "--check", *args),
            (0, "hulls: 8 in 1 file; start_year edits: 0; research_cost edits: 0\n"
                "guns: 0 in 0 files; research_cost edits: 0\nall at target\n", ""),
        )
        self.assertEqual(run_late(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 1 file\n", ""))
        self.assertEqual(snapshot(tech), before)

    def test_without_cost_options_the_plan_costs_stay_the_targets(self):
        root, tech = self.new_tree()
        code, out, err = run_late(root, "--check", *LATE_ARGS)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("research_cost edits: 0", out)

    def test_a_cost_that_is_not_a_plain_number_is_refused(self):
        root, tech = self.new_tree()
        for option in ("--hull-cost", "--light-hull-cost"):
            for bad in ("1,5", "two", "", "1.", "-2", "1e3"):
                with contextlib.redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as cm:
                        run_late(root, "--check", option, bad)
                self.assertEqual(cm.exception.code, 2, (option, bad))
        for bad in ("1,5", "x"):
            with self.assertRaises(hr.PlanError):
                hr.make_plan(tech, LATE_ORIGINALS, files=["NSB_L.txt"], guns={}, hull_cost_target=bad)
            with self.assertRaises(hr.PlanError):
                hr.make_plan(tech, LATE_ORIGINALS, files=["NSB_L.txt"], guns={}, light_cost_target=bad)

    def test_gun_cost_table_puts_automatic_guns_and_rockets_in_one_group(self):
        table = hr.gun_costs("0.8", "1.5")
        autos = {name for name, (_, new) in table.items() if new == "0.8"}
        self.assertEqual(autos, {"automatic_gun", "automatic_gun2", "automatic_gun3", "automatic_gun4", "automatic_gun5",
                                 "rocket", "rocket2"})
        self.assertEqual({new for name, (_, new) in table.items() if name not in autos}, {"1.5"})
        self.assertEqual(len(table), 24)
        self.assertEqual({today for today, _ in table.values()}, {"1", "2"})

    def test_gun_costs_edit_only_the_listed_guns(self):
        root, tech = self.new_tree(guns=True)
        before = snapshot(tech)
        table = hr.gun_costs("0.8", "1.5", base={"small_gun": ("1", "2"), "automatic_gun": ("1", "1")})
        self.assertEqual(table, {"small_gun": ("2", "1.5"), "automatic_gun": ("1", "0.8")})
        plan = gun_plan(tech, guns=table)
        self.assertEqual([(e.name, e.old_cost, e.new_cost) for e in plan.edits],
                         [("small_gun", "2", "1.5"), ("automatic_gun", "1", "0.8")])
        hr.apply_plan(tech, plan, root / "m.json")
        after = (tech / "Tank_modules.txt").read_bytes()
        costs = {t.name: t.research_costs for t in hr.find_techs(after, "Tank_modules.txt", {"small_gun", "automatic_gun", "medium_gun2", "rocket"})}
        self.assertEqual(costs, {"small_gun": ["1.5"], "automatic_gun": ["0.8"], "medium_gun2": ["1.2"], "rocket": ["0.6"]})
        self.assertEqual(gun_plan(tech, guns=table).edits, [])
        hr.revert(tech, root / "m.json")
        self.assertEqual(snapshot(tech), before)

    def test_a_gun_at_a_cost_that_is_neither_today_nor_the_target_stops_the_plan(self):
        root, tech = self.new_tree(guns=True)
        table = hr.gun_costs("0.8", "1.5", base={"small_gun": ("1", "1.7"), "automatic_gun": ("1", "1")})
        with self.assertRaises(hr.UnexpectedGunCost):
            gun_plan(tech, guns=table)

    def test_gun_costs_option_reaches_main(self):
        root, tech = self.new_tree(guns=True)
        before = snapshot(tech)
        self.assertEqual(
            self.run_guns(root, "--check", "--gun-costs", "0.8:1.5"),
            (0, "hulls: 0 in 0 files; start_year edits: 0; research_cost edits: 0\n"
                "guns: 2 in 1 file; research_cost edits: 2\n", ""),
        )
        manifest = root / "m.json"
        self.assertEqual(self.run_guns(root, "--apply", "--manifest", str(manifest), "--gun-costs", "0.8:1.5"),
                         (0, "applied: 2 lines in 1 file; bytes: +4\n", ""))
        self.assertEqual(
            self.run_guns(root, "--check", "--gun-costs", "0.8:1.5"),
            (0, "hulls: 0 in 0 files; start_year edits: 0; research_cost edits: 0\n"
                "guns: 2 in 1 file; research_cost edits: 0\nall at target\n", ""),
        )
        self.assertEqual(self.run_guns(root, "--revert", "--manifest", str(manifest)), (0, "reverted: 1 file\n", ""))
        self.assertEqual(snapshot(tech), before)

    def test_a_gun_cost_pair_needs_two_plain_numbers(self):
        root, tech = self.new_tree(guns=True)
        for bad in ("0.8", "0.8:", ":1.5", "0,8:1,5", "a:b", "0.8:1.5:2"):
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    self.run_guns(root, "--check", "--gun-costs", bad)
            self.assertEqual(cm.exception.code, 2, bad)


if __name__ == "__main__":
    unittest.main()
