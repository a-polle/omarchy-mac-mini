"""Time synthetic SSH transfers and interactive echo. Use a trusted SSH host."""

import json
import os
import re
import subprocess as sp
import sys
import time

host = sys.argv[1]
if not re.fullmatch(r"[a-zA-Z0-9][A-Za-z0-9.-]*", host):
    raise SystemExit("Provide an SSH alias")
cmd = [
    "ssh",
    "-T",
    "-o",
    "BatchMode=yes",
    "-o",
    "StrictHostKeyChecking=yes",
    "-o",
    "ConnectTimeout=8",
    "-S",
    "none",
    "-o",
    "Compression=no",
    host,
]
remote = """import sys
r=sys.stdin.buffer
w=sys.stdout.buffer
for i in range(7):
 for j in range(10):
  w.write(r.read(1))
  w.flush()
 data=r.read(4194304)
 if len(data)!=4194304:break
 w.write(b'A')
 w.flush()
 if r.read(1)!=b'D':break
 w.write(data)
 w.flush()
"""
payload = os.urandom(4194304)
import shlex

with sp.Popen(
    cmd + ["python3 -u -c " + shlex.quote(remote)], stdin=sp.PIPE, stdout=sp.PIPE
) as p:

    def put(x):
        p.stdin.write(x)
        p.stdin.flush()

    for i in range(7):
        for j in range(10):
            t = time.monotonic()
            put(b"x")
            if p.stdout.read(1) != b"x":
                raise RuntimeError("Echo failed")
            if i or j:
                print(json.dumps(dict(test="ssh-echo", seconds=time.monotonic() - t)))
        t = time.monotonic()
        put(payload)
        if p.stdout.read(1) != b"A":
            raise RuntimeError("Upload failed")
        upload = time.monotonic() - t
        t = time.monotonic()
        put(b"D")
        buf = p.stdout.read(len(payload))
        download = time.monotonic() - t
        if buf != payload:
            raise RuntimeError("Payload mismatch")
        print(
            json.dumps(dict(test="upload", seconds=upload, MiBps=4 / upload)),
            flush=True,
        )
        print(
            json.dumps(dict(test="download", seconds=download, MiBps=4 / download)),
            flush=True,
        )
        time.sleep(1)
