"""Build, load and snapshot the tank dataset, and run the study calculator scripts.

The calculator reads its dataset once at import, so every calculator entry point runs in its own
subprocess with the env var TC_DATASET set. Tool code never imports calc/eng.py.

CLI:
    python -B tc_dataset.py build --root R --out F
    python -B tc_dataset.py snapshot [--root R]
"""
import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import tc_paths  # noqa: E402

CALC_DIR = HERE / "calc"
SNAPSHOT_FILE = "snapshot.json"
MODULE_FILE_NAMES = ("00_tank_modules.txt", "zzz_oak_alkett_modules.txt", "zzz_oak_vickers_modules.txt")
ARCHER_MOUNT = "oak_vickers_archer_mount"


def is_housing(name, category):
    """A housing part: the 16 casemate and open-top parts plus the Vickers archer mount (spec 6.1)."""
    return "casemate" in category or "opentop" in category or name == ARCHER_MOUNT


def _child_env(**extra):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env.update(extra)
    return env


def _run(cmd, env):
    proc = subprocess.run(cmd, capture_output=True, env=env)
    out = proc.stdout.decode("utf-8", "replace")
    err = proc.stderr.decode("utf-8", "replace")
    if proc.returncode != 0:
        raise RuntimeError("%s failed with exit %d\n%s" % (Path(cmd[2]).name, proc.returncode, err[-2000:] or out[-2000:]))
    return out


def build(root, out):
    """Run calc/build_dataset.py on the mod tree (or snapshot) at root and write the dataset json to out. The builder
    writes a temp file next to out, which replaces out only when the builder succeeds; on failure the temp file is
    removed and out is left as it was."""
    out = Path(out)
    tc_paths.ensure_dir(out.parent)
    fd, tmp = tempfile.mkstemp(prefix=out.name + ".", suffix=".tmp", dir=str(out.parent))
    os.close(fd)
    try:
        _run([sys.executable, "-B", str(CALC_DIR / "build_dataset.py"), "--mod", str(root), "--out", tmp],
             _child_env())
        os.replace(tmp, str(out))
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return out


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def run_calc(script, ds_path):
    """Run calc/<script>.py --ds <path> --json in its own subprocess and return its JSON output."""
    if Path(script).name != script:
        raise ValueError("script must be a bare name: %s" % (script,))
    ds_path = Path(ds_path).resolve()
    out = _run([sys.executable, "-B", str(CALC_DIR / (script + ".py")), "--ds", str(ds_path), "--json"],
               _child_env(TC_DATASET=str(ds_path)))
    return json.loads(out)


def _load_pdx():
    spec = importlib.util.spec_from_file_location("tc_calc_pdx", CALC_DIR / "pdx.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def housing_with_convert_lines(root):
    """Names of housing parts in the module files under root that already carry a can_convert_from line."""
    pdx = _load_pdx()
    found = []
    for fn in MODULE_FILE_NAMES:
        path = Path(root) / "common" / "units" / "equipment" / "modules" / fn
        for key, _op, value in pdx.parse_file(str(path)):
            if key != "equipment_modules":
                continue
            for name, _op2, body in value:
                if not isinstance(body, list) or name == "limit":
                    continue
                if is_housing(name, str(pdx.get(body, "category", ""))) and pdx.get_all(body, "can_convert_from"):
                    found.append(name)
    return sorted(found)


def snapshot(root, dest=tc_paths.SNAPSHOT_ROOT):
    """Copy SOURCE_DIRS, ASSET_FILES and TITLE_SOURCE_FILE from root to dest, byte for byte, and write
    dest/snapshot.json (SHA-256 per file).
    Raises ValueError if a housing part already has a can_convert_from line (a Step 0 test line is still in the tree).
    Raises FileExistsError if dest already holds a finished snapshot."""
    root, dest = Path(root), Path(dest)
    if (dest / SNAPSHOT_FILE).exists():
        raise FileExistsError("a snapshot already exists at %s" % dest)
    bad = housing_with_convert_lines(root)
    if bad:
        raise ValueError("housing part(s) already carry a can_convert_from line: %s" % ", ".join(bad))
    rels = []
    for d in tc_paths.SOURCE_DIRS:
        base = root / d
        if not base.is_dir():
            raise FileNotFoundError("source folder missing: %s" % base)
        rels.extend(p.relative_to(root).as_posix() for p in sorted(base.rglob("*")) if p.is_file())
    for rel in tc_paths.ASSET_FILES + (tc_paths.TITLE_SOURCE_FILE,):
        if not (root / rel).is_file():
            raise FileNotFoundError("%s missing: %s" % ("title source file" if rel == tc_paths.TITLE_SOURCE_FILE
                                                        else "asset file", root / rel))
        rels.append(rel)
    hashes = {}
    for rel in rels:
        data = (root / rel).read_bytes()
        hashes[rel] = hashlib.sha256(data).hexdigest()
        target = dest / rel
        tc_paths.ensure_dir(target.parent)
        target.write_bytes(data)
    manifest = {"source_root": str(root), "taken_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "files": hashes}
    (dest / SNAPSHOT_FILE).write_text(json.dumps(manifest, indent=1, sort_keys=True), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build a dataset json from a mod tree or snapshot")
    b.add_argument("--root", required=True)
    b.add_argument("--out", required=True)
    s = sub.add_parser("snapshot", help="copy the clean mod inputs to the backup folder")
    s.add_argument("--root", default=str(tc_paths.MOD_ROOT))
    args = ap.parse_args(argv)
    if args.cmd == "build":
        out = build(Path(args.root), Path(args.out))
        print("dataset written: %s" % out)
        return 0
    root = Path(args.root)
    try:
        tc_paths.assert_mfu_root(root)
        snapshot(root)
    except (ValueError, FileExistsError, FileNotFoundError) as exc:
        print("snapshot refused: %s" % exc, file=sys.stderr)
        return 2
    manifest = load(tc_paths.SNAPSHOT_ROOT / SNAPSHOT_FILE)
    print("snapshot written: %d files to %s" % (len(manifest["files"]), tc_paths.SNAPSHOT_ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
