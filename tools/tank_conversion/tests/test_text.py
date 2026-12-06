"""Task 3 tests: bytes-safe text helpers (tc_text). Fixtures are CRLF, like the mod's files."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import helpers  # noqa: E402
import tc_paths  # noqa: E402
import tc_text  # noqa: E402
from tc_text import PreconditionError  # noqa: E402

BRACES = helpers.crlf(
    "equipments = {\n"
    "\talpha = {\n"
    "\t\tdesc = \"a } b { c\"   # } comment brace {\n"
    "\t\t# }\n"
    "\t\t# gamma = {\n"
    "\t\tname = \"x # not a comment } delta = {\"\n"
    "\t\tvalue = 1\n"
    "\t}\n"
    "\tbeta = {\n"
    "\t\tvalue = 2\n"
    "\t}\n"
    "}\n"
)

NESTED = helpers.crlf(
    "equipments = {\n"
    "\touter = {\n"
    "\t\tinner = {\n"
    "\t\t\tx = 1\n"
    "\t\t}\n"
    "\t\tflat = { a b c }\n"
    "\t\tpair = { left = { 1 } right = { 2 } }\n"
    "\t}\n"
    "\tsibling = {\n"
    "\t\tkid = {\n"
    "\t\t}\n"
    "\t}\n"
    "}\n"
)

OTHER_VALUE = helpers.crlf(
    "holder = { target = { a = 1 } }\n"
    "other = {\n"
    "\tmodule_category = target\n"
    "\tallowed = { target }\n"
    "\tpair = { target = { b = 2 } }\n"
    "}\n"
    "target = {\n"
    "\tc = 3\n"
    "}\n"
)

UNLOCKS = helpers.crlf(
    "tech = {\n"
    "\tenable_equipment_modules = {\n"
    "\t\t\ttank_tab\n"
    "            tank_spaces\n"
    "\t\t\ttank_trailing \n"
    "\t\t}\n"
    "}\n"
)

PARTS = helpers.crlf(
    "equipments = {\n"
    "\ttank_medium_casemate_turret_late = {\n"
    "\t\tbuild_cost_resources = {\n"
    "\t\t\tsteel = -3\n"
    "\t\t}\n"
    "    }\n"
    "\ttank_medium_opentop_turret_early = {\n"
    "\t\tforbid_equipment_type = { anti_air amphibious  }\n"
    "\t}\n"
    "}\n"
)

SIBLINGS = helpers.crlf(
    "equipments = {\n"
    "\ta = {\n"
    "\t\tv = 1\n"
    "\t}\n"
    "\tb = {\n"
    "\t\tc = {\n"
    "\t\t}\n"
    "\t\tw = 123\n"
    "\t}\n"
    "}\n"
)


class TestFindBlock(unittest.TestCase):
    def test_find_block_skips_braces_in_comments_and_strings(self):
        text = BRACES
        alpha = tc_text.find_block(text, "alpha")
        self.assertIsNotNone(alpha)
        self.assertEqual(alpha.name, "alpha")
        self.assertEqual(alpha.start, text.index("alpha"))
        self.assertEqual(alpha.open, text.index("{", alpha.start))
        alpha_close = text.index("\t}\r\n\tbeta") + 1
        self.assertEqual(alpha.end, alpha_close + 1)
        beta = tc_text.find_block(text, "beta")
        self.assertEqual(text[beta.start:beta.end], "beta = {\r\n\t\tvalue = 2\r\n\t}")
        equipments = tc_text.find_block(text, "equipments")
        self.assertEqual(equipments.end, len(text) - 2)
        self.assertIsNone(tc_text.find_block(text, "gamma"))
        self.assertIsNone(tc_text.find_block(text, "delta"))
        with self.assertRaises(PreconditionError):
            tc_text.find_block(helpers.crlf("a = {\n\tb = \"open\n}\n"), "a")
        with self.assertRaises(PreconditionError):
            tc_text.find_block(helpers.crlf("a = {\n\tb = 1\n"), "a")

    def test_find_block_nested_and_inline(self):
        text = NESTED
        outer = tc_text.find_block(text, "outer")
        inner = tc_text.find_block(text, "inner")
        self.assertEqual(text[inner.start:inner.end], "inner = {\r\n\t\t\tx = 1\r\n\t\t}")
        flat = tc_text.find_block(text, "flat")
        self.assertEqual(text[flat.start:flat.end], "flat = { a b c }")
        self.assertEqual(text[flat.open:flat.end], "{ a b c }")
        pair = tc_text.find_block(text, "pair")
        self.assertEqual(text[pair.start:pair.end], "pair = { left = { 1 } right = { 2 } }")
        self.assertIsNone(tc_text.find_block(text, "left"))
        self.assertIsNone(tc_text.find_block(text, "right"))
        self.assertEqual(text[outer.end - 1], "}")
        self.assertTrue(text.startswith("\r\n\tsibling = {", outer.end))
        self.assertIsNone(tc_text.find_block(text, "inner", inner.end))
        self.assertIsNone(tc_text.find_block(text, "flat", 0, flat.start))
        self.assertEqual(tc_text.find_block(text, "flat", outer.open + 1, outer.end - 1), flat)
        self.assertEqual([b.name for b in tc_text.all_blocks(text)], ["equipments"])
        self.assertEqual([b.name for b in tc_text.all_blocks(text, outer.open + 1)], ["inner", "flat", "pair"])
        equipments = tc_text.find_block(text, "equipments")
        self.assertEqual([b.name for b in tc_text.all_blocks(text, equipments.open + 1)], ["outer", "sibling"])
        self.assertEqual(tc_text.all_blocks(text, outer.open + 1)[0], inner)
        self.assertEqual([b.name for b in tc_text.all_blocks(text, pair.open + 1, pair.end - 1)], ["left", "right"])

    def test_find_block_ignores_key_inside_other_value(self):
        text = OTHER_VALUE
        target = tc_text.find_block(text, "target")
        self.assertIsNotNone(target)
        self.assertEqual(target.start, text.index("target = {\r\n\tc = 3"))
        self.assertEqual(text[target.start:target.end], "target = {\r\n\tc = 3\r\n}")
        self.assertIsNone(tc_text.find_block(text, "target", target.end))
        self.assertIsNone(tc_text.find_block(text, "target", 0, target.start))


class TestInsert(unittest.TestCase):
    def test_insert_copies_indent_and_crlf(self):
        text = UNLOCKS
        self.assertEqual(tc_text.detect_eol(text), "\r\n")
        expected = {
            "tank_tab": helpers.crlf(
                "tech = {\n\tenable_equipment_modules = {\n"
                "\t\t\ttank_tab\n\t\t\ttank_tab_x\n\t\t\ttank_tab_y\n"
                "            tank_spaces\n\t\t\ttank_trailing \n\t\t}\n}\n"),
            "tank_spaces": helpers.crlf(
                "tech = {\n\tenable_equipment_modules = {\n\t\t\ttank_tab\n"
                "            tank_spaces\n            tank_spaces_x\n            tank_spaces_y\n"
                "\t\t\ttank_trailing \n\t\t}\n}\n"),
            "tank_trailing": helpers.crlf(
                "tech = {\n\tenable_equipment_modules = {\n\t\t\ttank_tab\n            tank_spaces\n"
                "\t\t\ttank_trailing \n\t\t\ttank_trailing_x\n\t\t\ttank_trailing_y\n"
                "\t\t}\n}\n"),
        }
        indents = {"tank_tab": "\t\t\t", "tank_spaces": " " * 12, "tank_trailing": "\t\t\t"}
        for token, want in expected.items():
            pos = text.index(token) + 2
            indent = tc_text.indent_of(text, pos)
            self.assertEqual(indent, indents[token], token)
            self.assertEqual(tc_text.line_start(text, pos), text.index(token) - len(indent))
            self.assertEqual(text[tc_text.line_end(text, pos) - 2:tc_text.line_end(text, pos)], "\r\n")
            out = tc_text.insert_lines_after(text, pos, [token + "_x", token + "_y"], indent)
            self.assertEqual(out, want, token)
            self.assertEqual(out.count("\n"), out.count("\r\n"))
        self.assertEqual(tc_text.insert_lines_after(text, 0, [], "\t"), text)
        with self.assertRaises(ValueError):
            tc_text.insert_lines_after(text, 0, ["a\r\nb"], "\t")

    def test_insert_before_close_four_space_brace(self):
        text = PARTS
        late = tc_text.find_block(text, "tank_medium_casemate_turret_late")
        self.assertEqual(tc_text.indent_of(text, late.end - 1), "    ")
        lines = ["can_convert_from = {", "\tmodule_category = tank_medium_turret_type", "}"]
        out = tc_text.insert_lines_before_close(text, late, lines, "\t\t")
        want = helpers.crlf(
            "equipments = {\n"
            "\ttank_medium_casemate_turret_late = {\n"
            "\t\tbuild_cost_resources = {\n"
            "\t\t\tsteel = -3\n"
            "\t\t}\n"
            "\t\tcan_convert_from = {\n"
            "\t\t\tmodule_category = tank_medium_turret_type\n"
            "\t\t}\n"
            "    }\n"
            "\ttank_medium_opentop_turret_early = {\n"
            "\t\tforbid_equipment_type = { anti_air amphibious  }\n"
            "\t}\n"
            "}\n"
        )
        self.assertEqual(out, want)
        after = tc_text.find_block(out, "tank_medium_casemate_turret_late")
        self.assertEqual(after.end, late.end + len(out) - len(text))
        inline = tc_text.find_block(text, "forbid_equipment_type")
        with self.assertRaises(PreconditionError):
            tc_text.insert_lines_before_close(text, inline, ["x"], "\t\t")
        shared = helpers.crlf("a = {\n\tb = {\n\t\tx = 1\n\t} }\n")
        with self.assertRaises(PreconditionError):
            tc_text.insert_lines_before_close(shared, tc_text.find_block(shared, "a"), ["y = 2"], "\t")

    def test_insert_before_close_refuses_stale_block(self):
        text = SIBLINGS
        lines = ["ee = {", "}"]
        blk_b = tc_text.find_block(text, "b")
        shift = len("\t\tee = {\r\n\t\t}\r\n")
        c_close = tc_text.find_block(text, "c").end - 1
        self.assertEqual(blk_b.end - 1 - c_close, shift)
        t2 = tc_text.insert_lines_before_close(text, tc_text.find_block(text, "a"), lines, "\t\t")
        self.assertEqual(t2[blk_b.end - 1], "}")
        self.assertEqual(tc_text.indent_of(t2, blk_b.end - 1), "\t\t")
        with self.assertRaises(PreconditionError):
            tc_text.insert_lines_before_close(t2, blk_b, ["x = 1"], "\t\t")
        fresh = tc_text.find_block(t2, "b")
        self.assertEqual(fresh, tc_text.Block("b", blk_b.start + shift, blk_b.open + shift, blk_b.end + shift))
        out = tc_text.insert_lines_before_close(t2, fresh, ["x = 1"], "\t\t")
        self.assertEqual(out, t2.replace("\t\tw = 123\r\n", "\t\tw = 123\r\n\t\tx = 1\r\n"))
        t3 = tc_text.insert_lines_after(text, blk_b.open, lines, "\t\t")
        self.assertEqual(t3[blk_b.end - 1], "}")
        with self.assertRaises(PreconditionError):
            tc_text.insert_lines_before_close(t3, blk_b, ["x = 1"], "\t\t")
        with self.assertRaises(PreconditionError):
            tc_text.insert_lines_before_close(text.replace("\tb = {", "\td = {"), blk_b, ["x = 1"], "\t\t")


class TestLineNoAndRefuse(unittest.TestCase):
    def test_line_no(self):
        text = "a = {\r\n\tb\r\n}"
        self.assertEqual(tc_text.line_no(text, 0), 1)
        self.assertEqual(tc_text.line_no(text, text.index("b")), 2)
        self.assertEqual(tc_text.line_no(text, len(text)), 3)

    def test_refuse_present(self):
        text = "t = {\r\n\ttank_a\r\n\ttank_a_p40_type # tank_a_p400\r\n\t# note tank_a_p45\r\n}\r\n"
        self.assertIsNone(tc_text.refuse_present(text, ["tank_a_p40", "tank_b"]))
        self.assertIsNone(tc_text.refuse_present(text, []))
        with self.assertRaises(PreconditionError) as cm:
            tc_text.refuse_present(text, ["tank_b", "tank_a_p45"])
        self.assertEqual(str(cm.exception), "tank_a_p45 is already in the file, at line 4")


class TestRoundTrip(unittest.TestCase):
    def test_roundtrip_bom_and_cr(self):
        raw = (b"\xef\xbb\xbfequipments = {\r\n"
               b"\tpart = {\r\n"
               b"\t\tsteel = -3\r\r\n"
               b"\t\tname = \"\xc2\xa7Ycopy\xc2\xa7!\"\r\n"
               b"\t\t# odd byte \xff here\r\n"
               b"\t}\r\n"
               b"}\r\n")
        root = helpers.tmp_root(self)
        helpers.write_tree(root, {"in.txt": raw})
        text = tc_text.read_text(root / "in.txt")
        self.assertTrue(text.startswith("\ufeffequipments = {"))
        self.assertIn("-3\r\r\n", text)
        tc_text.write_text(root / "same.txt", text)
        self.assertEqual((root / "same.txt").read_bytes(), raw)
        self.assertEqual(tc_text.detect_eol(text), "\r\n")
        equipments = tc_text.find_block(text, "equipments")
        self.assertEqual(equipments.start, 1)
        self.assertEqual(tc_text.indent_of(text, equipments.start), "")
        self.assertEqual(tc_text.indent_of(text[0] + "\tx = 1\r\n", 3), "\t")
        self.assertEqual(tc_text.find_block(text, "part").end, text.index("\t}\r\n}") + 2)
        out = tc_text.insert_lines_after(text, text.index("steel"), ["tungsten = -2"], "\t\t")
        tc_text.write_text(root / "out.txt", out)
        self.assertEqual((root / "out.txt").read_bytes(),
                         raw.replace(b"-3\r\r\n", b"-3\r\r\n\t\ttungsten = -2\r\n"))

    def test_roundtrip_without_final_eol(self):
        raw = b"tech = {\r\n\tenable_equipment_modules = {\r\n\t\ttank_a\r\n\t}\r\n}"
        root = helpers.tmp_root(self)
        helpers.write_tree(root, {"in.txt": raw})
        text = tc_text.read_text(root / "in.txt")
        tc_text.write_text(root / "same.txt", text)
        self.assertEqual((root / "same.txt").read_bytes(), raw)
        tech = tc_text.find_block(text, "tech")
        self.assertEqual(tech.end, len(text))
        self.assertEqual(tc_text.line_end(text, len(text) - 1), len(text))
        out = tc_text.insert_lines_after(text, len(text) - 1, ["other = {", "}"], "")
        self.assertEqual(out, text + "\r\nother = {\r\n}")
        out2 = tc_text.insert_lines_before_close(text, tech, ["x = 1"], "\t")
        self.assertEqual(out2, "tech = {\r\n\tenable_equipment_modules = {\r\n\t\ttank_a\r\n\t}\r\n\tx = 1\r\n}")
        tc_text.write_text(root / "out.txt", out2)
        self.assertEqual((root / "out.txt").read_bytes(), out2.encode("utf-8"))


class TestSnapshotSmoke(unittest.TestCase):
    def test_snapshot_early_casemate_found_once(self):
        root = helpers.pristine_root()
        name = "tank_medium_casemate_turret_early"
        text = tc_text.read_text(root / tc_paths.MODULE_FILES[0])
        blk = tc_text.find_block(text, name)
        self.assertIsNotNone(blk)
        self.assertIsNone(tc_text.find_block(text, name, blk.end))
        self.assertIsNone(tc_text.find_block(text, name, 0, blk.start))
        first = text[tc_text.line_start(text, blk.start):tc_text.line_end(text, blk.start)]
        self.assertEqual(first, tc_text.indent_of(text, blk.start) + name + " = {\r\n")
        self.assertTrue(text.startswith(name + " = {", blk.start))
        self.assertEqual(text[blk.end - 1], "}")
        self.assertIn("category = %s_type\r\n" % name, text[blk.open:blk.end])
        tmp = helpers.tmp_root(self)
        for rel in (tc_paths.MODULE_FILES[0], tc_paths.LOC_FILE, "common/technologies/NSB_BUL_armor.txt"):
            tc_text.write_text(tmp / "copy.txt", tc_text.read_text(root / rel))
            self.assertEqual((tmp / "copy.txt").read_bytes(), (root / rel).read_bytes(), rel)


if __name__ == "__main__":
    unittest.main()
