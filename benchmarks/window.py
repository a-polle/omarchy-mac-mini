"""Use only on the private compositor launched by desktop.sh."""

import http.server
import json
import os
import pathlib
import subprocess as sp
import tempfile
import time

from suite import guards

if os.environ.get("ODESK_PRIVATE") != "1":
    raise SystemExit("Use odesk run")
assert os.environ.get("WLR_BACKENDS") == "headless" and os.environ.get("SWAYSOCK")


def result(name, **k):
    print(json.dumps(dict(test=name, **k)), flush=True)


def sway(*args):
    return sp.check_output(["swaymsg", "-s", os.environ["SWAYSOCK"], *args], text=True)


def nodes(n):
    yield n
    for c in n["nodes"] + n["floating_nodes"]:
        yield from nodes(c)


def visible(pid):
    return any(
        x.get("pid") == pid and x.get("visible")
        for x in nodes(json.loads(sway("-t", "get_tree", "-r")))
    )


def terminals():
    for i in range(100):
        guards()
        t = time.monotonic()
        with sp.Popen(["foot", "-c", "/dev/null", "sleep", "10"]) as p:
            try:
                while not visible(p.pid):
                    if time.monotonic() - t > 3:
                        raise RuntimeError("foot timeout")
                result("foot", seconds=time.monotonic() - t)
                if i < 50:
                    for a in [
                        "floating enable",
                        "resize set 900 650",
                        "floating disable",
                        "fullscreen enable",
                        "fullscreen disable",
                    ]:
                        start = time.monotonic()
                        assert json.loads(sway("[pid=" + str(p.pid) + "] " + a, "-r"))[
                            0
                        ]["success"]
                        result(a, seconds=time.monotonic() - start)
                t = time.monotonic()
                sway("workspace " + str(i % 2 + 2))
                result("workspace", seconds=time.monotonic() - t)
            finally:
                p.terminate()


html = b"""<!doctype html><meta charset=utf-8><style>body{background:#222;color:white}div{height:24px}</style><body><script>
const start=performance.now();for(let i=0;i<3000;i++){let el=document.createElement('div');el.textContent=i+' station observations '+Math.sin(i);document.body.appendChild(el)}
const layout=document.body.offsetHeight, built=performance.now()-start,frames=[];
let last;function run(t){if(last!==undefined)frames.push(t-last);last=t;
scrollTo(0,(layout-1200)*(1-Math.cos(t/2500))/2);
if(t<120000)requestAnimationFrame(run);else fetch('/',{method:'POST',body:JSON.stringify({built,frames})});}requestAnimationFrame(run)</script>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(html)

    def do_POST(self):
        info = json.loads(
            self.rfile.read(min(int(self.headers["Content-Length"]), 200000))
        )
        result("scroll", **info)
        self.send_response(204)
        self.end_headers()
        self.server.done = True


def scroll():
    with (
        http.server.HTTPServer(("127.0.0.1", 0), Handler) as s,
        tempfile.TemporaryDirectory() as profile,
    ):
        s.timeout = 0.5
        s.done = False
        pathlib.Path(profile, "user.js").write_text(
            'user_pref("browser.shell.checkDefaultBrowser", false);\nuser_pref("browser.aboutwelcome.enabled", false);\n'
        )
        t = time.monotonic()
        with sp.Popen(
            [
                "firefox",
                "--no-remote",
                "--profile",
                profile,
                "http://127.0.0.1:" + str(s.server_port),
            ]
        ) as p:
            try:
                while not s.done and p.poll() is None and time.monotonic() - t < 155:
                    guards()
                    s.handle_request()
                if not s.done:
                    raise RuntimeError("scroll interrupted")
            finally:
                p.terminate()


try:
    terminals()
except Exception as e:
    result("foot-error", reason=type(e).__name__)
scroll()
