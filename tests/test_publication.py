import json
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from kit import change, profile


class Kit(unittest.TestCase):
    def test_no_hardware_override_for_radeon(self):
        self.assertFalse(profile("Macmini5,2")["enabled"])

    def test_repeat(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "file"
            for _ in range(3):
                change(f, b"content", "apply")
                change(f, b"content", "rollback")
            self.assertEqual(len(list(Path(t).iterdir())), 3)

    def test_link(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "file"
            f.symlink_to("absent")
            with self.assertRaises(SystemExit):
                change(f, b"content", "apply")

    def test_local_links(self):
        for d in ["reports", "docs", "."]:
            for f in Path(d).glob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", f.read_text()):
                    if "://" not in link:
                        self.assertTrue((f.parent / link.split("#")[0]).exists(), link)

    def test_data(self):
        for folder in Path("data").glob("20*"):
            self.assertEqual(len((folder / "idle.jsonl").read_text().splitlines()), 300)
            for file in folder.glob("*.jsonl"):
                for line in file.read_text().splitlines():
                    for k, v in json.loads(line).items():
                        if k == "test":
                            self.assertRegex(v, r"^[A-Za-z0-9./ -]+$")
                        elif k in ("frames", "markers"):
                            self.assertTrue(all(type(n) in (int, float) for n in v))
                        else:
                            self.assertTrue(v is None or type(v) in (int, float, bool))
        for file in Path("assets").glob("*.svg"):
            ET.parse(file)

    def test_syntax(self):
        for f in [
            Path("setup.sh"),
            Path("mini-foot"),
            *Path("benchmarks").glob("*.sh"),
        ]:
            subprocess.run(["bash", "-n", f], check=True)

    def test_mixed_pairs(self):
        for year in [2011, 2012, 2018]:
            folder = Path("data") / str(year)
            path = folder / ("bounded.jsonl" if year == 2018 else "mixed.jsonl")
            runs = list(map(json.loads, path.read_text().splitlines()))
            self.assertEqual(len(runs), 6)
            for a, b in zip(runs[::2], runs[1::2]):
                self.assertEqual(
                    {a["test"], b["test"]}, {"mixed-baseline", "mixed-candidate"}
                )
            for r in runs:
                self.assertGreaterEqual(sum(r["frames"]), 299900)
                self.assertEqual(len(r["markers"]), 30)
