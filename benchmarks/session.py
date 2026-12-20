"""Measure spawn to command start on a disposable display with a warmed-up server."""

import json
import os
import pathlib
import subprocess as sp
import tempfile
import time

from suite import guards

if os.getenv("ODESK_PRIVATE") != "1":
    raise SystemExit(
        "Use odesk run -- python3 session.py inside the benchmark directory"
    )
env = os.environ
sock = pathlib.Path(
    env["XDG_RUNTIME_DIR"], "mini-foot-" + env["WAYLAND_DISPLAY"] + ".sock"
)
server = sp.Popen(["foot", "--server=" + str(sock)])
for _ in range(100):
    if sock.is_socket():
        break
    time.sleep(0.02)
if not sock.is_socket():
    raise RuntimeError("No private foot socket")
with tempfile.TemporaryDirectory(dir=os.environ["XDG_RUNTIME_DIR"]) as d:
    for i in range(30):
        for name in ["foot", "mini-foot"][:: (-1) ** i]:
            guards()

            start = time.monotonic()
            exe = "/usr/bin/foot" if name == "foot" else "./kit/mini-foot"
            marker = pathlib.Path(d, name + str(i))
            with sp.Popen(
                [
                    exe,
                    "--app-id=mini-study",
                    "/bin/sh",
                    "-c",
                    'echo ok > "$1"; sleep .09',
                    "test",
                    str(marker),
                ]
            ) as p:
                while not marker.exists():
                    if time.monotonic() - start > 3 or p.poll() is not None:
                        raise RuntimeError("Launch failure")
                    time.sleep(0.001)
                elapsed = time.monotonic() - start
                if p.wait(timeout=4) != 0:
                    raise RuntimeError("Terminal exit")
            if name == "mini-foot":
                assert pathlib.Path(
                    os.environ["XDG_RUNTIME_DIR"],
                    "mini-foot-" + env["WAYLAND_DISPLAY"] + ".sock",
                ).is_socket()
            print(json.dumps(dict(test="private-" + name, seconds=elapsed)), flush=True)
            time.sleep(0.14)
server.terminate()
