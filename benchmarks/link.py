"""Bridge one local Gliff probe to SSH stdio. Use with source.sh in a test directory."""

import re
import socket
import subprocess as sp
import sys

host, folder, mode, size, label = sys.argv[1:]
if not re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9.-]*", host):
    raise SystemExit("Invalid SSH alias")
if not re.fullmatch("[a-zA-Z0-9_./-]+", folder):
    raise SystemExit("Invalid directory")
if mode not in ("cpu", "gpu") or size not in ("1920x1080", "1280x720"):
    raise SystemExit("Invalid stream parameters")
with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    s.listen(1)
    s.settimeout(5)
    addr = "127.0.0.1:" + str(s.getsockname()[1])
    with sp.Popen(
        [
            "timeout",
            "55",
            "gliff-probe",
            "stream-bench",
            "--connect",
            addr,
            "--seconds",
            "8",
            "--width",
            size.split("x")[0],
            "--height",
            size.split("x")[1],
            "--csv",
            label + ".csv",
        ]
    ) as p:
        with s.accept()[0] as link:
            s.close()
            cmd = f"cd {folder} && timeout -k 3 44 bash source.sh {mode} {size}"
            child = sp.Popen(
                [
                    "ssh",
                    "-S",
                    "none",
                    "-o",
                    "StrictHostKeyChecking=yes",
                    "-T",
                    "-o",
                    "BatchMode=yes",
                    host,
                    cmd,
                ],
                stdin=link,
                stdout=link,
            )
        code = p.wait()
        try:
            child.wait(timeout=5)
        except sp.TimeoutExpired:
            child.terminate()
            child.wait()
        sys.exit(code)
