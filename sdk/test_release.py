"""Exercise release preparation on copies of the tracked version fields."""

import shutil
import tempfile
import unittest
from pathlib import Path

from release import FIELDS, ROOT, check_or_prepare, parse


class VersionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for name in ["VERSION", *FIELDS]:
            destination = self.root / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, destination)
        self.version = check_or_prepare(self.root)
        major, minor, patch = parse(self.version)
        self.next_patch = f"{major}.{minor}.{patch + 1}"
        self.next_minor = f"{major}.{minor + 1}.0"

    def test_patch_then_minor(self):
        for target in (self.next_patch, self.next_minor):
            check_or_prepare(self.root, target)
            self.assertEqual(check_or_prepare(self.root), target)
            for name in FIELDS:
                expected = (
                    target.rsplit(".", 1)[0] if name == "rust/README.md" else target
                )
                self.assertIn(expected, (self.root / name).read_text())

    def test_invalid_versions(self):
        for value in (
            "1.2",
            "v1.2.3",
            "0.02.1",
            "1.1.1-rc1",
            "2.0.0",
            "0.0.0",
            self.version,
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                check_or_prepare(self.root, value)
        self.assertEqual(self.version, check_or_prepare(self.root))

    def test_version_drift_does_not_partially_update_files(self):
        path = self.root / "java/pom.xml"
        path.write_text(path.read_text().replace(self.version, self.next_patch, 1))
        with self.assertRaisesRegex(ValueError, "java/pom.xml"):
            check_or_prepare(self.root, self.next_minor)
        for name in ["VERSION", *FIELDS]:
            if name != "java/pom.xml":
                self.assertEqual(
                    (self.root / name).read_bytes(), (ROOT / name).read_bytes()
                )
