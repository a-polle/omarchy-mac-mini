"""Read public numeric telemetry only. All CPU percentages cover the whole machine."""

import json
import pathlib
import sys
import time

P = pathlib.Path


def read(p):
    try:
        return int(P(p).read_text())
    except (OSError, ValueError):
        return None


def thermal():
    return (
        max(
            (
                read(p.parent / "temp1_input") or 0
                for p in P("/sys/class/hwmon").glob("hwmon*/name")
                if p.read_text().strip() == "coretemp"
            ),
            default=0,
        )
        / 1000
    )


def ticks():
    a = list(map(int, P("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    return sum(a), sum(a[3:5])


def observe(count):
    last = ticks()
    start = time.monotonic()
    for i in range(1, count + 1):
        time.sleep(max(0, start + i - time.monotonic()))
        t = ticks()
        mem = {
            s.split(":")[0]: int(s.split()[1])
            for s in P("/proc/meminfo").read_text().splitlines()
        }
        freq = [
            read(x)
            for x in P("/sys/devices/system/cpu/cpufreq").glob(
                "policy*/scaling_cur_freq"
            )
        ]
        print(
            json.dumps(
                dict(
                    s=time.monotonic() - start,
                    cpu=100 * (1 - (t[1] - last[1]) / max(1, t[0] - last[0])),
                    temp=thermal(),
                    available=mem["MemAvailable"] / 1024,
                    swap=(mem["SwapTotal"] - mem["SwapFree"]) / 1024,
                    fan=next(
                        (
                            read(x)
                            for x in P("/sys/class/hwmon").glob("hwmon*/fan1_input")
                        ),
                        None,
                    ),
                    MHz=sum(filter(None, freq)) / 1000 / max(len(freq), 1),
                    throttle=read(
                        "/sys/devices/system/cpu/cpu0/thermal_throttle/package_throttle_count"
                    ),
                )
            ),
            flush=True,
        )
        last = t


if __name__ == "__main__":
    observe(int(sys.argv[1]))
