"""Run in a private scratch directory with clips from media.sh."""

import json
import os
import random
import resource
import select
import statistics
import subprocess as sp
import sys
import tempfile
import time
from pathlib import Path

from sample import thermal


def guards():
    temp = thermal()
    if not 0 < temp < 85:
        raise SystemExit("Temperature guard")
    for p in Path("/proc").glob("[0-9]*/comm"):
        try:
            name = p.read_text().strip().lower()
        except OSError:
            continue
        if name.startswith(
            ("flexwrf", "flexpart", "wrf.exe", "mpirun", "restic", "rclone")
        ):
            raise SystemExit("Workload guard")


def trial(label, args, limit=30):
    guards()
    start = time.monotonic()

    def cpu():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime + r.ru_stime

    c = cpu()
    with tempfile.TemporaryFile() as out:
        with sp.Popen(args, stdout=out, stderr=sp.STDOUT, start_new_session=True) as p:
            fd = os.pidfd_open(p.pid)
            try:
                while not select.select([fd], [], [], 0.2)[0]:
                    guards()
                    if time.monotonic() - start > limit:
                        raise TimeoutError(label)
                p.wait()
            finally:
                os.close(fd)
                if p.poll() is None:
                    os.killpg(p.pid, 9)
        wall = time.monotonic() - start
        out.seek(0)
        data = out.read()
    print(
        json.dumps(
            dict(
                test=label,
                seconds=wall,
                cpu=cpu() - c,
                exit=p.returncode,
                temp=thermal(),
                vaapi=b"Using hardware decoding (vaapi" in data,
                ended=b"End of file" in data,
            )
        ),
        flush=True,
    )

    if p.returncode != 0:
        raise SystemExit(f"{label} failed, stopping this phase")


def video():
    model = Path("/sys/class/dmi/id/product_name").read_text().strip()
    methods = ["no", "vaapi-copy"] if model in ("Macmini6,1", "Macmini8,1") else ["no"]
    for file in [
        "1920x1080-60.mp4",
        "1920x1080-30.mp4",
        "1280x720-30.mp4",
        "3840x2160-30.mp4",
        "libx265.mkv",
        "libvpx-vp9.mkv",
        "libsvtav1.mkv",
    ]:
        if not Path(file).exists():
            continue
        for n in range(7 if file.startswith("1920") else 3):
            for decoder in methods[:: (-1) ** n]:
                trial(
                    file + "/" + decoder,
                    [
                        "mpv",
                        "--no-config",
                        "--vo=null",
                        "--audio=no",
                        "--untimed",
                        "--no-input-terminal",
                        "--hwdec=" + decoder,
                        file,
                    ],
                )


def storage():
    with tempfile.TemporaryDirectory(dir=".") as d:
        block = os.urandom(1024 * 1024)
        with open(d + "/sample", "w+b", buffering=0) as f:
            for i in range(7):
                guards()
                f.seek(0)
                start = time.monotonic()
                for j in range(64):
                    f.write(block)
                os.fdatasync(f.fileno())
                written = time.monotonic() - start
                os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
                lat = []
                for pos in random.Random(i).sample(range(16384), 256):
                    t = time.monotonic_ns()
                    assert len(os.pread(f.fileno(), 4096, pos * 4096)) == 4096
                    lat.append((time.monotonic_ns() - t) / 1e6)
                f.seek(0)
                os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
                start = time.monotonic()
                for j in range(64):
                    assert f.read(len(block)) == block
                print(
                    json.dumps(
                        dict(
                            test="storage",
                            read=64 / (time.monotonic() - start),
                            write=64 / written,
                            p50=statistics.median(lat),
                            p95=sorted(lat)[243],
                            p99=sorted(lat)[253],
                        )
                    ),
                    flush=True,
                )


def apps():
    for i in range(7):
        for name, cmd in [
            (
                "python",
                [
                    "python3",
                    "-c",
                    "import csv,io,statistics; s=io.StringIO();csv.writer(s).writerows((i,i%97) for i in range(26400));s.seek(0);assert statistics.mean(int(y) for x,y in csv.reader(s))>47",
                ],
            ),
            ("compile", ["gcc", "-O2", "-x", "c", "work.c", "-o", "work"]),
            ("single", ["./work", "1"]),
            ("half", ["./work", str(os.cpu_count() // 2)]),
            ("all", ["./work", str(os.cpu_count())]),
        ]:
            trial(name, cmd)
        time.sleep(2)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        {"storage": storage, "apps": apps, "video": video}[k]()
