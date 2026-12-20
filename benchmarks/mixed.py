"""Run one 300 s private browser session alongside terminal and optional player activity."""

import http.server
import json
import os
import resource
import subprocess as sp
import sys
import tempfile
import time
from pathlib import Path

from sample import thermal
from suite import guards

if os.environ.get("ODESK_PRIVATE") != "1" or not os.environ.get(
    "SWAYSOCK", ""
).startswith(os.environ["XDG_RUNTIME_DIR"] + "/"):
    raise SystemExit("Use odesk run")
model = Path("/sys/class/dmi/id/product_name").read_text().strip()
mode = sys.argv[1]
if model == "Macmini8,1" and len(os.sched_getaffinity(0)) > 2:
    raise SystemExit("Apply the documented two-core test limit first")
if mode not in ("baseline", "candidate") or model not in (
    "Macmini5,2",
    "Macmini6,1",
    "Macmini8,1",
):
    raise SystemExit("Unknown comparison")
sp.run(["swaymsg", "-q", "output", "*", "mode", "1920x1080@60Hz"], check=True)
page = b"""<!doctype html><meta charset=utf-8><style>body{background:#202832;color:#fff;font:17px monospace}div{height:23px}</style><body><script>
for(let i=0;i<1000;i++){const d=document.createElement('div');d.textContent='Site '+i+'   '+Math.sin(i).toFixed(6);document.body.appendChild(d)}
let begin,last,frames=[];const height=document.body.offsetHeight-1200;
function go(t){if(begin===undefined){begin=t;fetch('/start')}else frames.push(t-last);last=t;
scrollTo(0,height*(1-Math.cos((t-begin)/1800))/2);
if(t-begin<300000)requestAnimationFrame(go);else fetch('/result',{method:'POST',body:JSON.stringify(frames)})}requestAnimationFrame(go)</script>"""


class Web(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/start":
            self.server.begin = time.monotonic()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        if self.path == "/":
            self.wfile.write(page)

    def do_POST(self):
        if self.path == "/result":
            self.server.frames = json.loads(
                self.rfile.read(min(512000, int(self.headers["Content-Length"])))
            )
        self.send_response(204)
        self.end_headers()


def stop(p):
    if p.poll() is None:
        p.terminate()
    try:
        p.wait(4)
    except sp.TimeoutExpired:
        p.kill()
        p.wait()


def run():
    procs = []
    markers = []
    temps = []
    guards()
    start = time.monotonic()
    with (
        http.server.HTTPServer(("127.0.0.1", 0), Web) as server,
        tempfile.TemporaryDirectory() as d,
    ):
        server.timeout = 0.25
        server.begin = server.frames = None
        root = Path(d)
        try:
            if mode == "candidate":
                sock = Path(
                    os.environ["XDG_RUNTIME_DIR"],
                    "mini-foot-" + os.environ["WAYLAND_DISPLAY"] + ".sock",
                )
                procs.append(sp.Popen(["foot", "--server=" + str(sock)]))
                for _ in range(100):
                    if sock.is_socket():
                        break
                    time.sleep(0.02)
                if not sock.is_socket():
                    raise RuntimeError("Server unavailable")
            if model != "Macmini5,2":
                flags = (
                    ["--hwdec=vaapi-copy", "--hwdec-codecs=h264"]
                    if mode == "candidate"
                    else ["--hwdec=no"]
                )
                procs.append(
                    sp.Popen(
                        [
                            "mpv",
                            "--no-config",
                            "--audio=no",
                            "--loop-file=inf",
                            "--vo=wlshm",
                            "--no-input-terminal",
                            "--no-terminal",
                            *flags,
                            "1920x1080-30.mp4",
                        ]
                    )
                )
                time.sleep(1)
            (root / "user.js").write_text(
                'user_pref("browser.shell.checkDefaultBrowser", false);\nuser_pref("browser.aboutwelcome.enabled", false);\n'
            )
            procs.append(
                sp.Popen(
                    [
                        "firefox",
                        "--no-remote",
                        "--profile",
                        d,
                        "http://127.0.0.1:" + str(server.server_port),
                    ]
                )
            )
            while server.frames is None:
                guards()
                if time.monotonic() - start > 335 or any(
                    p.poll() != None for p in procs
                ):
                    raise RuntimeError("Interrupted")
                server.handle_request()
                if server.begin is None:
                    continue
                elapsed = time.monotonic() - server.begin
                if elapsed >= len(temps):
                    temps.append(thermal())
                if len(markers) < 30 and elapsed >= 5 + 10 * len(markers):
                    f = root / ("ready" + str(len(markers)))
                    cmd = "./kit/mini-foot" if mode == "candidate" else "/usr/bin/foot"
                    t = time.monotonic()
                    with sp.Popen(
                        [
                            cmd,
                            "/bin/sh",
                            "-c",
                            'echo ok > "$1"; sleep .20',
                            "test",
                            str(f),
                        ]
                    ) as p:
                        while not f.exists():
                            if p.poll() != None or time.monotonic() - t > 3:
                                raise RuntimeError("Marker timeout")
                            time.sleep(0.001)
                        markers.append(1000 * (time.monotonic() - t))
                        p.wait(3)
            frames = server.frames
            if len(markers) != 30 or sum(frames) < 299900:
                raise RuntimeError("Incomplete trace")
        finally:
            for p in reversed(procs):
                stop(p)
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    print(
        json.dumps(
            dict(
                test="mixed-" + mode,
                seconds=time.monotonic() - start,
                cpu=r.ru_utime + r.ru_stime,
                temp=max(temps),
                frames=frames,
                markers=markers,
            )
        ),
        flush=True,
    )


run()
