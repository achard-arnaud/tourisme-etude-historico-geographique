import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from audit_workflow import latest_manifest


class WorkflowProjectSelectionTest(unittest.TestCase):
    def test_selects_latest_only_for_requested_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / 'docs').mkdir()
            for name, roots in [('RUN1_MANIFEST.json', ['examples/lille']), ('RUN2_MANIFEST.json', ['examples/other'])]:
                (repo / 'docs' / name).write_text(json.dumps({'project_roots': roots}), encoding='utf-8')
            self.assertEqual(latest_manifest(repo, 'examples/lille').name, 'RUN1_MANIFEST.json')
            self.assertEqual(latest_manifest(repo, 'examples/other').name, 'RUN2_MANIFEST.json')
            with self.assertRaises(FileNotFoundError):
                latest_manifest(repo, 'examples/missing')
