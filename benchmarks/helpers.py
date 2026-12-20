"""Compare startup to D-Bus name ownership and proportional memory on a private bus."""

import json
import os
import pathlib
import subprocess as sp
import sys
import time


def measure(path, kind):
    cmd = (
        [path, "screensaver"]
        if kind == "Rust"
        else [
            sys.executable,
            "/usr/share/omarchy/shell/plugins/services/idle/screensaver.py",
        ]
    )
    t = time.monotonic()
    p = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE)
    try:
        while time.monotonic() - t < 3:
            res = sp.run(
                [
                    "busctl",
                    "--user",
                    "call",
                    "org.freedesktop.DBus",
                    "/org/freedesktop/DBus",
                    "org.freedesktop.DBus",
                    "GetConnectionUnixProcessID",
                    "s",
                    "org.freedesktop.ScreenSaver",
                ],
                capture_output=True,
                text=True,
            )
            if res.stdout.strip() == f"u {p.pid}":
                break
        else:
            raise RuntimeError("No ownership")
        ready = time.monotonic() - t
        time.sleep(0.15)
        pss = next(
            int(x.split()[1])
            for x in pathlib.Path(f"/proc/{p.pid}/smaps_rollup")
            .read_text()
            .splitlines()
            if x.startswith("Pss:")
        )
        print(json.dumps(dict(test=kind, pss=pss, seconds=ready)), flush=True)
    finally:
        p.terminate()
        p.wait(3)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        sp.run(
            [
                "dbus-run-session",
                "--",
                sys.executable,
                __file__,
                sys.argv[1],
                "private",
            ],
            check=True,
        )
    elif (
        len(sys.argv) == 3
        and "DBUS_SESSION_BUS_PID" not in os.environ
        and os.environ.get("DBUS_SESSION_BUS_ADDRESS", "").startswith("unix:path=/tmp/")
    ):
        for n in range(7):
            for k in ["Python", "Rust"][:: (-1) ** n]:
                measure(sys.argv[1], k)
