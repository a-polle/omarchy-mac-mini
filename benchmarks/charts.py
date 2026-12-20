"""Draw portable SVG plots from the field samples using the Python standard library."""

import json
import statistics
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(year, name):
    return [
        json.loads(line)
        for line in (ROOT / "data" / str(year) / (name + ".jsonl"))
        .read_text()
        .splitlines()
    ]


def measure(year, file, test, column, factor=1):
    return statistics.median(
        r[column] * factor for r in rows(year, file) if r["test"] == test
    )


def paired(filename, title, unit, labels, pairs, years):
    peak = max(max(p) for p in pairs)
    heights = 116 + len(years) * 89
    colors = ["#415871", "#087c6c"]
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {heights}" width="760" height="{heights}" role="img"><title>{escape(title)}</title>',
        '<rect width="100%" height="100%" fill="#fafafa"/><g font-family="sans-serif" font-size="15" fill="#142a39">',
        f'<text x="28" y="32" font-weight="bold" font-size="20">{escape(title)}</text>',
        f'<text x="28" y="57">{escape(unit)} · Lower is better</text>',
    ]
    for j, label in enumerate(labels):
        x = 28 + j * 320
        elements.append(
            f'<rect x="{x}" y="71" width="13" height="13" fill="{colors[j]}"/><text x="{x + 21}" y="83">{escape(label)}</text>'
        )
    for i, (year, vals) in enumerate(zip(years, pairs)):
        y = 107 + 89 * i
        elements.append(f'<text x="28" y="{y + 30}" font-weight="bold">{year}</text>')
        for j, value in enumerate(vals):
            w = 550 * value / peak
            h = y + 29 * j
            elements.append(
                f'<rect x="96" y="{h}" width="{w:.2f}" height="22" fill="{colors[j]}"/><text x="{104 + w:.2f}" y="{h + 17}">{value:.2f}</text>'
            )
    elements.append("</g></svg>")
    (ROOT / "assets" / (filename + ".svg")).write_text("\n".join(elements))


def generate():
    years = [2011, 2012, 2018]
    paired(
        "terminals",
        "Opening a terminal in a private desktop",
        "Median milliseconds over 30 launches",
        ["Standalone foot", "footclient with a running server"],
        [
            [
                measure(y, "terminals", t, "seconds", 1000)
                for t in ["standalone", "shared"]
            ]
            for y in years
        ],
        years,
    )
    paired(
        "helper",
        "Screen-inhibition helper memory",
        "Median proportional memory in MiB over seven runs",
        ["Python", "Rust"],
        [
            [measure(y, "helpers", t, "pss", 1 / 1024) for t in ["Python", "Rust"]]
            for y in years
        ],
        years,
    )
    paired(
        "player",
        "Playing 1080p60 H.264 for five minutes",
        "Player CPU seconds, one run per method",
        ["Software decoding", "VA-API copy-back"],
        [
            [measure(y, "play", t, "cpu") for t in ["long-default", "long-copy"]]
            for y in years[1:]
        ],
        years[1:],
    )
    paired(
        "codec",
        "Gliff synthetic round trip on the CPU",
        "Median milliseconds to test 15 frames including verification",
        ["1280 × 720", "1920 × 1080"],
        [
            [
                measure(y, "codec", t, "seconds", 1000)
                for t in ["gliff-cpu-720", "gliff-cpu-1080"]
            ]
            for y in years
        ],
        years,
    )
    paired(
        "scroll",
        "Firefox animation callback intervals",
        "Milliseconds in a two-minute private desktop scroll",
        ["Median", "99th percentile"],
        [
            [statistics.median(a), sorted(a)[int(0.99 * len(a))]]
            for a in (rows(y, "window")[-1]["frames"] for y in years)
        ],
        years,
    )


if __name__ == "__main__":
    generate()
