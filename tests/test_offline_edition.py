"""Reassemble an edition twice with no pre-existing reader outputs."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PROJECT = Path("examples/portugal_norte")
WORKER = """
import runpy, sys

def offline(event, args):
    if event.startswith("socket.") or event in {"subprocess.Popen", "os.system", "os.posix_spawn"}:
        raise RuntimeError("offline rebuild: " + event)

sys.addaudithook(offline)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class OfflineEditionTests(unittest.TestCase):
    def rebuild(self, directory):
        project = directory / PROJECT
        ignore = shutil.ignore_patterns("__pycache__")
        shutil.copytree(ROOT / "scripts", directory / "scripts", ignore=ignore)
        shutil.copytree(ROOT / PROJECT, project, ignore=ignore)
        edition = project / "09_output/porto_traversees"
        outputs = json.loads((edition / "edition.json").read_text(encoding="utf-8"))["outputs"]
        paths = {name: edition / name for name in [*outputs, "edition.json"]}
        for path in paths.values():
            self.assertEqual(path.parent, edition)
            path.unlink()  # temporary copy only
        subprocess.run([sys.executable, "-IB", "-c", WORKER,
                        str(PROJECT / "00_method/check_r24.py"), "--write"],
                       cwd=directory, check=True)
        return {name: digest(file) for name, file in paths.items()}

    def test_isolated_rebuilds_match_each_other_and_checkout(self):
        with tempfile.TemporaryDirectory() as work:
            a = self.rebuild(Path(work) / "first")
            b = self.rebuild(Path(work) / "second")
            self.assertEqual(a, b)
            self.assertEqual(a, {k: digest(ROOT / PROJECT / "09_output/porto_traversees" / k)
                                 for k in a})

    def test_worker_rejects_network(self):
        with tempfile.TemporaryDirectory() as work:
            probe = Path(work) / "probe.py"
            probe.write_text("import socket; socket.socket()", encoding="utf-8")
            result = subprocess.run([sys.executable, "-IB", "-c", WORKER, str(probe)],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("offline rebuild: socket.", result.stderr)
