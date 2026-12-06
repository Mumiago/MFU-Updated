"""Shared test helpers. Tests read the pristine snapshot of Task 1, not the live mod tree. One exception (ruled at
ledger line 255): test_check copies the live ENG_organization.txt, which the snapshot does not hold, into its temp
trees and only reads the live file."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import tc_dataset  # noqa: E402
import tc_paths  # noqa: E402

_DS_CACHE = {}


def crlf(text):
    """Text with every line end CRLF (existing CRLF stays a single CRLF)."""
    return text.replace("\r\n", "\n").replace("\n", "\r\n")


def pristine_root():
    """Folder that holds the pristine snapshot. Skips the test when no snapshot exists."""
    root = Path(tc_paths.SNAPSHOT_ROOT)
    if not (root / "snapshot.json").is_file():
        raise unittest.SkipTest("no pristine snapshot at %s (run tc_dataset.py snapshot)" % root)
    return root


def pristine_ds_path():
    """Path of the dataset built from the snapshot. Rebuilt when missing, or older than the snapshot or any calc/*.py file."""
    root = pristine_root()
    out = Path(tc_paths.DATASET_DIR) / "pristine.json"
    inputs = [root / "snapshot.json"] + sorted(Path(tc_dataset.CALC_DIR).glob("*.py"))
    if not out.is_file() or out.stat().st_mtime < max(p.stat().st_mtime for p in inputs):
        tc_paths.ensure_dir(out.parent)
        tc_dataset.build(root, out)
    return out


def pristine_ds():
    """The pristine dataset as a dict. Shared between tests: read it, never change it (deepcopy first)."""
    path = pristine_ds_path()
    key = (str(path), path.stat().st_mtime_ns)
    if key not in _DS_CACHE:
        _DS_CACHE.clear()
        _DS_CACHE[key] = tc_dataset.load(path)
    return _DS_CACHE[key]


PROBE_HEAD = (
    "import json, sys\n"
    "sys.path.insert(0, %r)\n"
    "import eng as E\n"
    "result = None\n"
)
PROBE_TAIL = "\nprint(json.dumps(result))\n"


def eng_probe(body, ds_path, env=None):
    """Run body (code that sets `result`, with calc/eng.py imported as E) in its own subprocess with TC_DATASET = ds_path.
    env adds more environment variables (for example TC_DEFINES).
    The code goes into a temp script file. Returns `result` decoded from the JSON the script prints."""
    folder = Path(tempfile.mkdtemp(prefix="tc_probe_"))
    try:
        script = folder / "probe.py"
        script.write_text(PROBE_HEAD % str(tc_dataset.CALC_DIR) + body + PROBE_TAIL, encoding="utf-8")
        child = tc_dataset._child_env(TC_DATASET=str(Path(ds_path).resolve()), **(env or {}))
        proc = subprocess.run([sys.executable, "-B", str(script)], capture_output=True, env=child)
        if proc.returncode != 0:
            raise RuntimeError("eng probe failed with exit %d\n%s" % (proc.returncode, proc.stderr.decode("utf-8", "replace")[-2000:]))
        return json.loads(proc.stdout.decode("utf-8"))
    finally:
        shutil.rmtree(str(folder), True)


def tmp_root(testcase):
    """An empty temp folder named MFU-Updated. Removed when the test case ends."""
    parent = Path(tempfile.mkdtemp(prefix="tc_test_"))
    testcase.addCleanup(shutil.rmtree, str(parent), True)
    root = parent / "MFU-Updated"
    root.mkdir()
    return root


def write_tree(root, files):
    """Write {relative path: str or bytes} under root. Text is written as given, no line-end change."""
    for rel, content in files.items():
        path = Path(root) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
