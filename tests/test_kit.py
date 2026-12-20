import tempfile
import unittest
from pathlib import Path

from kit import change, profile


class Settings(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "mpv.conf"
            change(f, b"one", "preview")
            self.assertFalse(f.exists())
            for a in ("apply", "apply", "verify"):
                change(f, b"one", a)
            for a in ("apply", "verify", "rollback"):
                with self.assertRaises(SystemExit):
                    change(f, b"two", a)
            change(f, b"one", "rollback")
            self.assertFalse(f.exists())
            self.assertEqual(f.with_suffix(".conf.mini-disabled").read_bytes(), b"one")

    def test_hardware(self):
        self.assertFalse(profile("Macmini5,1"))
        for m in ("Macmini5,2", "Macmini6,1", "Macmini8,1"):
            self.assertIn("driver", profile(m))
