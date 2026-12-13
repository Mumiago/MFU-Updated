"""Adds China to the shared Vickers files. Run again after vickers_build.py regenerates them."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOM = b"\xef\xbb\xbf"
ENG_MIO = "mio:ENG_vickers_armstrong_eng_organization = {"
CHI_MIO = "mio:CHI_vickers_armstrong_eng_organization = {"
OLD_LIST = "original_tag = SAF original_tag = RAJ }"
NEW_LIST = "original_tag = SAF original_tag = RAJ original_tag = CHI }"
OLD_TEXT = "§YCommonwealth§! partners in our faction also get this trait."
NEW_TEXT = "§YCommonwealth§! partners and §YChina§! in our faction also get this trait."


def read(relative):
    path = ROOT / relative
    raw = path.read_bytes()
    return path, raw.decode("utf-8-sig"), raw.startswith(BOM)


def write(path, text, bom):
    path.write_bytes((BOM if bom else b"") + text.encode("utf-8"))


def replace_once(text, old, new, label):
    if new in text:
        return text
    if text.count(old) != 1:
        raise SystemExit("%s: expected one %r, found %d" % (label, old, text.count(old)))
    return text.replace(old, new)


def branch_on_china(text, label, expected):
    if CHI_MIO in text:
        return text
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(newline)
    out, index, found = [], 0, 0
    while index < len(lines):
        body = lines[index].lstrip("\t")
        if not body.startswith(ENG_MIO):
            out.append(lines[index])
            index += 1
            continue
        indent = lines[index][: len(lines[index]) - len(body)]
        block, depth = [], 0
        while True:
            code = lines[index].split("#")[0]
            depth += code.count("{") - code.count("}")
            block.append(lines[index])
            index += 1
            if depth == 0:
                break
        china = [block[0].replace(ENG_MIO, CHI_MIO)] + block[1:]
        out += [indent + "if = {", indent + "\tlimit = { original_tag = CHI }"]
        out += ["\t" + line for line in china]
        out += [indent + "}", indent + "else = {"]
        out += ["\t" + line for line in block]
        out += [indent + "}"]
        found += 1
    if found != expected:
        raise SystemExit("%s: expected %d partner blocks, found %d" % (label, expected, found))
    return newline.join(out)


def main():
    changes = []

    path, text, bom = read("common/scripted_triggers/zzz_oak_vickers_triggers.txt")
    changes.append((path, replace_once(text, OLD_LIST, NEW_LIST, path.name), bom))

    path, text, bom = read("common/scripted_effects/zzz_oak_vickers_effects.txt")
    copies = text.count("\nENG_vickers_copy_")
    changes.append((path, branch_on_china(text, path.name, copies + 3), bom))

    path, text, bom = read("common/on_actions/zzz_oak_vickers_on_actions.txt")
    text = replace_once(text, OLD_LIST, NEW_LIST, path.name)
    changes.append((path, branch_on_china(text, path.name, 1), bom))

    path, text, bom = read("localisation/english/military_industrial_organization_l_english.yml")
    changes.append((path, replace_once(text, OLD_TEXT, NEW_TEXT, path.name), bom))

    for path, text, bom in changes:
        write(path, text, bom)
        print("written", path.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
