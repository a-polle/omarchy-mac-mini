"""Compare three paired desktop runs without pooling individual frame samples."""

import json
from math import ceil
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]


def measures(row):
    a = sorted(row["frames"])
    b = sorted(row["markers"])
    return [
        median(b),
        b[ceil(0.95 * len(b)) - 1],
        a[ceil(0.95 * len(a)) - 1],
        a[ceil(0.99 * len(a)) - 1],
        sum(t > 33.33 for t in a),
        row["cpu"],
        row["temp"],
    ]


def report(year):
    source = "bounded.jsonl" if year == 2018 else "mixed.jsonl"
    src = ROOT / "data" / str(year) / source
    out = [
        f"# {year} mixed desktop trials",
        "",
        "Each row covers one five-minute browser scroll and 30 terminal launches. The two Intel graphics machines also played H.264 in a second tile. The 2011 runs omit playback after the thermal stop. The last two rows give medians across complete runs. See the [measurement method](../docs/method.md) and [individual samples](../data/"
        + str(year)
        + "/"
        + source
        + ").",
        "",
        "| Run | Command p50 ms | Command p95 ms | Callback p95 ms | Callback p99 ms | Gaps over 33.33 ms | Child CPU s | Peak °C |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    if year == 2018:
        out.insert(
            4,
            "The 2018 comparisons share a two-core affinity and 180% CPU quota. The separate unrestricted run hit a temperature guard during the next launch. It is excluded from both groups.\n",
        )
    grouped = {"baseline": [], "candidate": []}

    def add(label, v):
        out.append("| " + label + " | " + " | ".join(f"{x:.2f}" for x in v) + " |")

    for i, line in enumerate(src.read_text().splitlines()):
        r = json.loads(line)
        assert len(r["markers"]) == 30 and sum(r["frames"]) > 299900
        v = measures(r)
        k = r["test"].split("-")[-1]
        grouped[k].append(v)
        add(f"{i + 1} {k}", v)
    for k, values in grouped.items():
        if values:
            add(f"Median {k}", list(map(median, zip(*values))))
    (ROOT / "reports" / f"{year}-mixed.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    for year in [2011, 2012, 2018]:
        report(year)
