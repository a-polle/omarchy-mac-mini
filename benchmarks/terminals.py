"""Time standalone and reused foot from spawn to first observed visible window."""

import json
import os
import pathlib
import subprocess as sp
import time

from suite import guards

if os.environ.get("ODESK_PRIVATE") != "1":
    raise SystemExit("Use odesk run")
assert os.environ.get("WLR_BACKENDS") == "headless" and os.environ.get("SWAYSOCK")
sock = os.environ["XDG_RUNTIME_DIR"] + "/test.sock"


def walk(n):
    yield n
    for x in n["nodes"] + n["floating_nodes"]:
        yield from walk(x)


def tree():
    return list(walk(json.loads(sp.check_output(["swaymsg", "-r", "-t", "get_tree"]))))


def run(reuse, i):
    guards()
    label = "shared" if reuse else "standalone"
    name = label + str(i)
    cmd = (
        ["footclient", "--server-socket=" + sock]
        if reuse
        else ["foot", "-c", "/dev/null"]
    )
    start = time.monotonic()
    with sp.Popen(cmd + ["-a", name, "sleep", "4"]):
        while time.monotonic() - start < 2:
            if any(n.get("app_id") == name and n.get("visible") for n in tree()):
                print(
                    json.dumps(dict(test=label, seconds=time.monotonic() - start)),
                    flush=True,
                )
                sp.run(
                    ["swaymsg", '[app_id="^' + name + '$"] kill'],
                    stdout=sp.DEVNULL,
                    check=True,
                )
                return
        raise RuntimeError("No test window")


with sp.Popen(["foot", "-c", "/dev/null", "--server=" + sock]) as server:
    try:
        for i in range(100):
            if pathlib.Path(sock).is_socket():
                break
            time.sleep(0.02)
        for i in range(30):
            for reuse in [True, False][:: (-1) ** i]:
                run(reuse, i)
    finally:
        server.terminate()
