import subprocess
import sys
import unittest
from pathlib import Path


class TranslationStatusTest(unittest.TestCase):
    def test_readme_coverage_is_current(self):
        root = Path(__file__).resolve().parents[1]
        subprocess.run(
            [sys.executable, str(root / "scripts" / "translation_status.py"), "--check"],
            cwd=root,
            check=True,
        )
