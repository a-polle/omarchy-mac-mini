"""Generate tables and plots from reviewed numeric measurements."""

import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def median(rows, key):
    return statistics.median(x[key] for x in rows if x.get(key) is not None)


def pct(x, n):
    return sorted(x)[math.ceil(len(x) * n / 100) - 1]


def graph(year, rows):
    fields = [
        ("temp", "Package temperature (°C)", 100, "#be4820"),
        ("cpu", "CPU busy (%)", 100, "#006879"),
        ("fan", "Fan reading (rpm)", 6500, "#6553a8"),
    ]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="780" height="560" viewBox="0 0 780 560" role="img">',
        f"<title>{year} Mac mini playback monitoring including any cooldown</title>",
        '<rect width="780" height="560" fill="#f9faf9"/>',
        '<g font-family="sans-serif" font-size="14" fill="#132837">',
        f'<text x="25" y="36" font-size="21" font-weight="bold">Mac mini {year}  /  Playback monitoring</text>',
    ]
    end = rows[-1]["s"]
    for i, (k, title, scale, color) in enumerate(fields):
        base = 180 + 145 * i
        vals = [(r["s"], r[k]) for r in rows if r.get(k) != None]
        if not vals:
            continue
        scale = max(scale, max(x[1] for x in vals))
        svg.append(f'<text x="72" y="{base - 108}">{title}</text>')
        for f in [0, 0.5, 1]:
            y = base - f * 94
            svg.append(
                f'<path stroke="#d7dede" d="M70 {y}H750"/><text x="63" text-anchor="end" y="{y + 4}">{f * scale:g}</text>'
            )
        pts = " ".join(
            f"{70 + t * 680 / end:.1f},{base - v * 94 / scale:.1f}" for t, v in vals
        )
        svg.append(
            f'<polyline stroke="{color}" fill="none" stroke-width="1.7" points="{pts}"/>'
        )
    for i in range(6):
        svg.append(
            f'<text x="{70 + i * 136}" y="500" text-anchor="middle">{end * i / 5:.0f}</text>'
        )
    svg.append(
        '<text x="410" y="535" text-anchor="middle">Elapsed seconds including setup and cooldown</text></g></svg>'
    )
    (ROOT / "assets" / f"{year}.svg").write_text("\n".join(svg))


def report(year):
    folder = ROOT / "data" / str(year)
    groups = defaultdict(list)
    for file in sorted(folder.glob("*.jsonl")):
        for line in file.read_text().splitlines():
            row = json.loads(line)
            key = row.get("test", file.stem)
            if file.stem == "bounded":
                key = "limited-" + key
            if file.stem.startswith("lan"):
                key = file.stem + "-" + key
            if file.stem == "precise":
                key = "precise-" + key
            if file.stem == "session":
                key = "initial-" + key
            groups[key].append(row)

    def summary(key, col, scale=1):
        x = [r[col] * scale for r in groups[key] if r.get(col) is not None]
        return "unavailable" if not x else f"{statistics.median(x):,.2f}"

    out = [
        f"# Mac mini {year} measurements",
        "",
        f"[Individual runs](../data/{year}) · [Method](../docs/method.md)",
        "",
    ]
    for key in ["idle", "thermal"]:
        if not groups[key]:
            continue
        s = groups[key]
        out.extend(
            [
                f"## {'Idle' if key == 'idle' else 'Playback and cooldown'}",
                "",
                f"{len(s)} one-second samples. Median CPU busy {summary(key, 'cpu')}%, available memory {summary(key, 'available')} MiB, package {summary(key, 'temp')} °C and fan {summary(key, 'fan')} rpm. Peak sampled temperature {max(x['temp'] for x in s):g} °C.",
                "",
            ]
        )
        if key == "thermal":
            graph(year, s)
            out.extend(
                [
                    f"![Package temperature, CPU busy and fan over time](../assets/{year}.svg)",
                    "",
                ]
            )
    if groups["scroll"]:
        a = groups["scroll"][0]["frames"]
        out.extend(
            [
                "## Firefox scroll",
                "",
                f"{len(a):,} animation callback intervals. Median {statistics.median(a):.2f} ms, p95 {pct(a, 95):.2f} ms, p99 {pct(a, 99):.2f} ms and maximum {max(a):.2f} ms. {sum(t > 33.33 for t in a)} exceeded 33.33 ms.",
                "",
            ]
        )
    if groups["storage"]:
        out.extend(
            [
                "## Local file test",
                "",
                f"Median read {summary('storage', 'read')} MiB/s, write {summary('storage', 'write')} MiB/s and median of run-level p95 random read latencies {summary('storage', 'p95')} ms.",
                "",
            ]
        )
    out += [
        "## Timing distributions",
        "",
        "Elapsed milliseconds per invocation. CPU seconds cover child processes. Unmeasured entries use n/a. Failed groups remain in the data and are excluded from timing comparisons.",
        "",
        "| Test | Runs | Median ms | p95 ms | Median CPU s |",
        "|---|---:|---:|---:|---:|",
    ]
    for key, s in sorted(groups.items()):
        if not s or "seconds" not in s[0]:
            continue
        if any(x.get("exit", 0) or x.get("status", 0) for x in s):
            out.append(f"| {key} | {len(s)} | failed | n/a | n/a |")
            continue
        cpu = summary(key, "cpu") if "cpu" in s[0] else "n/a"
        out.append(
            f"| {key} | {len(s)} | {summary(key, 'seconds', 1000)} | {pct([r['seconds'] for r in s], 95) * 1000:,.2f} | {cpu} |"
        )
    out.extend(
        [
            "",
            "## D-Bus helper memory",
            "",
            "Median proportional memory after claiming the name.",
            "",
        ]
    )
    for name in ["Python", "Rust"]:
        out.append(f"- {name} {summary(name, 'pss', 1 / 1024)} MiB")
    (ROOT / "reports" / f"{year}-measurements.md").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    for y in (2011, 2012, 2018):
        if (ROOT / "data" / str(y)).is_dir():
            report(y)
