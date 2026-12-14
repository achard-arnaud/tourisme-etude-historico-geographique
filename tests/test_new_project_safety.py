import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'new_project.py'


class NewProjectSafetyTest(unittest.TestCase):
    def run_init(self, target):
        return subprocess.run([sys.executable, str(SCRIPT), '--name', 'Test', '--output', str(target)], capture_output=True, text=True)

    def test_existing_project_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / 'trip'
            self.assertEqual(self.run_init(target).returncode, 0)
            report = target / '09_output' / 'report.md'
            sources = target / '05_sources' / 'source_register.json'
            report.write_text('irreplaceable\n', encoding='utf-8')
            sources.write_text('[{"id":"original"}]\n', encoding='utf-8')
            self.assertNotEqual(self.run_init(target).returncode, 0)
            self.assertEqual(report.read_text(encoding='utf-8'), 'irreplaceable\n')
            self.assertEqual(sources.read_text(encoding='utf-8'), '[{"id":"original"}]\n')

    def test_nonempty_folder_without_project_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / 'trip'
            target.mkdir()
            sentinel = target / 'notes.txt'
            sentinel.write_text('notes', encoding='utf-8')
            self.assertNotEqual(self.run_init(target).returncode, 0)
            self.assertEqual(sentinel.read_text(encoding='utf-8'), 'notes')
            self.assertFalse((target / 'project.json').exists())

    def test_existing_empty_directory_is_supported(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(self.run_init(Path(temp)).returncode, 0)
            self.assertTrue((Path(temp) / 'project.json').is_file())

    def test_symlink_output_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / 'real'
            target.mkdir()
            link = Path(temp) / 'link'
            link.symlink_to(target, target_is_directory=True)
            self.assertNotEqual(self.run_init(link).returncode, 0)
            self.assertEqual(list(target.iterdir()), [])
