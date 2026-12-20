"""Twenty minute, low duty cycle interactive work and cooldown sample."""

import csv
import io
import json
import math
import statistics
import time
import zlib

from sample import thermal
from suite import guards


def burst():
    f = io.StringIO()
    csv.writer(f).writerows((i, math.sin(i / 50), i % 97) for i in range(26400))
    content = f.getvalue().encode()
    blob = zlib.compress(content, 3)
    assert zlib.decompress(blob) == content
    f.seek(0)
    assert 47 < statistics.mean(int(r[2]) for r in csv.reader(f)) < 49
    return len(blob)


def run():
    guards()
    src = bytes(range(256)) * 131072
    out = bytearray(len(src))
    view = memoryview(out)
    start = time.monotonic()
    for i in range(240):
        guards()
        if thermal() >= 80:
            raise SystemExit("Cooling required")
        phase = min(i // 60, 3)
        a = time.monotonic()
        size = burst()
        b = time.monotonic()
        for _ in range(8):
            view[:] = src
        end = time.monotonic()
        if out != src:
            raise SystemExit("Copy mismatch")
        print(
            json.dumps(
                dict(
                    test="work-cycle-" + str(phase + 1),
                    seconds=b - a,
                    copy=256 / (end - b),
                    compressed=size,
                    temp=thermal(),
                    elapsed=end - start,
                )
            ),
            flush=True,
        )
        while time.monotonic() - start < (i + 1) * 5:
            time.sleep(0.5)
            guards()


if __name__ == "__main__":
    run()
