"""Synthetic Gliff codec round trips. No captures and no network access."""

import json
import subprocess
import sys
import time
from pathlib import Path

from suite import guards

model = Path("/sys/class/dmi/id/product_name").read_text().strip()
for width, height in [(1280, 720), (1920, 1080)]:
    for mode in ["cpu", "gpu"] if model in ("Macmini6,1", "Macmini8,1") else ["cpu"]:
        for run in range(3):
            guards()
            start = time.monotonic()
            with subprocess.Popen(
                [
                    "gliff-probe",
                    "roundtrip",
                    "--video",
                    mode,
                    "--width",
                    str(width),
                    "--height",
                    str(height),
                    "--frames",
                    "15",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            ) as p:
                try:
                    while True:
                        try:
                            output = p.communicate(timeout=0.3)[0]
                            break
                        except subprocess.TimeoutExpired:
                            guards()
                        if time.monotonic() - start > 30:
                            raise TimeoutError()
                finally:
                    if p.poll() is None:
                        p.terminate()
            print(
                json.dumps(
                    dict(
                        test=f"gliff-{mode}-{height}",
                        seconds=time.monotonic() - start,
                        status=p.returncode,
                    )
                ),
                flush=True,
            )
            print(output, file=sys.stderr)
            if p.returncode:
                break
            time.sleep(3)
