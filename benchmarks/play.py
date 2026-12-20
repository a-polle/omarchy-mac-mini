"""Real-time 1080p playback to a private Wayland output, no sound."""

import json
import os
import pathlib
import re
import resource
import subprocess as sp
import time

from suite import guards


def play(label, flags, loops):
    guards()
    cmd = [
        "mpv",
        "--no-config",
        "--vo=wlshm",
        "--audio=no",
        "--no-input-terminal",
        "--loop-file=" + str(loops),
        "--term-status-msg=frame=${estimated-frame-number} dropped=${frame-drop-count} late=${decoder-frame-drop-count}",
        *flags,
        "1920x1080-60.mp4",
    ]
    t = time.monotonic()

    def cpu():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime + r.ru_stime

    c = cpu()
    with open("play.log", "wb") as f:
        with sp.Popen(cmd, stdout=f, stderr=sp.STDOUT) as p:
            try:
                while p.poll() is None:
                    guards()
                    if time.monotonic() - t > loops * 6 + 10:
                        raise TimeoutError()
                    time.sleep(0.25)
            finally:
                if p.poll() is None:
                    p.terminate()
    text = pathlib.Path("play.log").read_text(errors="replace")
    drops = re.findall(r"frame=(\d+) dropped=(\d+) late=(\d+)", text)
    print(
        json.dumps(
            dict(
                test=label,
                seconds=time.monotonic() - t,
                cpu=cpu() - c,
                exit=p.returncode,
                samples=len(drops),
                maxdrop=max((int(b) + int(c) for a, b, c in drops), default=None),
                vaapi="Using hardware decoding (vaapi" in text,
            )
        ),
        flush=True,
    )
    if p.returncode or "End of file" not in text:
        raise SystemExit("mpv error")


if os.environ.get("ODESK_PRIVATE") != "1":
    raise SystemExit("Use odesk run")
assert os.environ.get("WLR_BACKENDS") == "headless" and os.environ.get("SWAYSOCK")
m = pathlib.Path("/sys/class/dmi/id/product_name").read_text().strip()
alt = (
    ("two-threads", ["--hwdec=no", "--vd-lavc-threads=2"])
    if m == "Macmini5,2"
    else ("copy", ["--hwdec=vaapi-copy"])
)
for i in range(7):
    for lab, opt in [("default", []), alt][:: (-1) ** i]:
        play(lab, opt, 1)
for lab, opt in [("default", []), alt]:
    play("long-" + lab, opt, 75)
    time.sleep(15)
