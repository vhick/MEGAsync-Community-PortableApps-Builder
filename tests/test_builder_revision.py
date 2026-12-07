"""Guard against stale source-build revision markers after updates."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from verify_builder_revision import validate


class BuilderRevisionTests(unittest.TestCase):
    files = (
        'README.md',
        '.github/workflows/build-portableapps.yml',
        '.github/workflows/refresh-icons-only.yml',
        '.github/workflows/packaging-only.yml',
        'scripts/stage.py',
        'scripts/detect_msvc_qt_compat.py',
        'scripts/ensure_winrt_link.py',
    )

    def fixture(self, destination):
        for item in self.files:
            target = destination/item
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT/item, target)

    def test_current_kit_has_one_consistent_build_revision(self):
        self.assertRegex(validate(ROOT), r'^b1r\d+$')

    def test_rejects_outdated_stage_revision_as_in_uploaded_run(self):
        with TemporaryDirectory() as folder:
            dest=Path(folder)
            self.fixture(dest)
            file=dest/'scripts/stage.py'
            file.write_text(file.read_text(encoding='utf-8').replace("REV='b1r18'", "REV='b1r15'"),encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'Builder revision mismatch'):
                validate(dest)

    def test_rejects_stale_launcher_workflow(self):
        with TemporaryDirectory() as folder:
            dest=Path(folder)
            self.fixture(dest)
            file=dest/'.github/workflows/refresh-icons-only.yml'
            file.write_text(file.read_text(encoding='utf-8').replace('MEGA-launcher-only-b1r18-installer-failed', 'MEGA-launcher-only-b1r15-installer-failed'),encoding='utf-8')
            with self.assertRaisesRegex(RuntimeError, 'Builder revision mismatch'):
                validate(dest)

    def test_rejects_incomplete_extraction(self):
        with TemporaryDirectory() as folder:
            with self.assertRaisesRegex(RuntimeError, 'missing scripts/stage.py'):
                validate(Path(folder))

    def test_source_workflow_checks_consistency_before_running_tests(self):
        workflow=(ROOT/'.github/workflows/build-portableapps.yml').read_text(encoding='utf-8')
        self.assertLess(workflow.index('python scripts/verify_builder_revision.py'), workflow.index('python -m unittest discover'))
        self.assertLess(workflow.index('python scripts/verify_builder_revision.py'), workflow.index('python scripts/resolve.py'))

if __name__ == '__main__':
    unittest.main()
