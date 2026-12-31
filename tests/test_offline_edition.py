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

class ReconstructionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(ROOT / "scripts", self.root / "scripts")
        shutil.copytree(ROOT / PROJECT, self.root / PROJECT)
        self.book = self.root / PROJECT / "09_output/porto_reconstruction"

    def replay(self, *args, error=None):
        proc = subprocess.run([sys.executable, "-IB", "-c", WORKER,
                               "scripts/replay_narrative.py", str(self.book), *args],
                              cwd=self.root, capture_output=True, text=True)
        if error is None:
            self.assertEqual(proc.returncode, 0, proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(error, proc.stderr)

    def protect_baseline(self):
        # Exercise candidate rebuilds in a disposable project with a distinct canonical text.
        state = self.root / PROJECT / "00_method/output_state.json"
        config = json.loads(state.read_text())
        config["canonical_markdown"] = config["baseline_markdown"]
        state.write_text(json.dumps(config))

    def test_approved_book_is_read_only(self):
        self.replay()
        self.replay("--write", error="unsafe edition output")

    def test_from_inputs_alone(self):
        self.protect_baseline()
        manifest = json.loads((self.book / "edition.json").read_text())
        self.replay()
        for _ in range(2):
            for name in manifest["outputs"]:
                (self.book / name).unlink()
            self.replay("--write")
            self.replay()

    def test_cumulative_checkpoints(self):
        history = json.loads((self.book / "journal.json").read_text())
        for n in range(1, 10):
            target = self.root / str(n)
            flags = ["--until", str(n)] if n <= 8 else ["--reviewed"]
            self.replay("--core", "--export", str(target), *flags)
            self.assertEqual(json.loads((target / "journal.json").read_text()), history[:n])
            self.assertNotIn("### Détour", (target / "recit.md").read_text())
        self.replay("--core", "--write", error="forbids")

    def change(self, name, mutate):
        path = self.book / name
        data = json.loads(path.read_text())
        mutate(data)
        path.write_text(json.dumps(data))
        manifest = self.book / "edition.json"
        config = json.loads(manifest.read_text())
        config["inputs"][str(path.relative_to(self.root / PROJECT))] = digest(path)
        manifest.write_text(json.dumps(config))

    def test_wrong_freeze(self):
        self.change("montage.json", lambda d: d.update(core="stale"))
        self.replay("--write", error="core changed after freeze")

    def test_circular_landing(self):
        def loop(data):
            story = next(iter(data["sides"].values()))
            story["return"] = story["after"]
        self.change("montage.json", loop)
        self.replay("--write", error="lost landing")

    def test_lost_paragraph(self):
        self.change("passes/01.json", lambda d: d["chapters"][0]["order"].pop())
        self.replay("--write", error="lost paragraph")

    def test_local_repin_insufficient(self):
        self.protect_baseline()
        self.change("montage.json", lambda d: d.update(note="unreviewed"))
        self.replay("--write", error="changed edition file edition.json")
