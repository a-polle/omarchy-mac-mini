import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import kit


class Commands(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.enterContext(
            patch.dict(
                os.environ,
                {
                    "HOME": str(self.home),
                    "XDG_DATA_HOME": str(self.home / "data"),
                    "XDG_CONFIG_HOME": str(self.home / "config"),
                    "MPV_HOME": "",
                },
            )
        )
        self.enterContext(patch("os.geteuid", return_value=1000))
        self.enterContext(redirect_stdout(io.StringIO()))

    def invoke(self, model, *flags):
        profile = kit.profile(model)
        report = dict(
            profile=profile,
            h264=True,
            driver=profile.get("driver", ""),
            packages=["mpv"],
        )
        with (
            patch.object(kit, "inventory", return_value=report),
            patch("sys.argv", ["setup.sh", *flags]),
            patch.object(kit, "capture", return_value="available"),
            patch.object(Path, "exists", autospec=True, side_effect=self.exists),
        ):
            kit.main()

    def exists(self, p):
        if str(p).startswith("/usr/bin/"):
            return True
        return os.path.exists(p)

    def test_settings(self):
        f = self.home / "config/mpv/mpv.conf"
        for model in ("Macmini6,1", "Macmini8,1"):
            self.invoke(model, "--dry-run")
            self.assertFalse(f.exists())
            self.invoke(model, "--recommended")
            self.invoke(model, "--verify")
            self.invoke(model, "--rollback")
            self.assertFalse(f.exists())

    def test_block(self):
        for model in ("Macmini5,2", "unsupported"):
            with self.assertRaises(SystemExit):
                self.invoke(model, "--recommended")

    def test_terminal(self):
        for model in ("Macmini5,2", "Macmini6,1", "Macmini8,1"):
            self.invoke(model, "--recommended", "--terminal")
            self.invoke(model, "--verify", "--terminal")
            self.invoke(model, "--rollback", "--terminal")
        self.invoke("Macmini5,2", "--recommended", "--terminal")
        (self.home / "data/applications/mini-foot.desktop").write_text("edited")
        with self.assertRaises(SystemExit):
            self.invoke("Macmini5,2", "--rollback", "--terminal")
        self.assertTrue((self.home / ".local/bin/mini-foot").is_file())
