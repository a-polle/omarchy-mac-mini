"""Print comparable medians from individual run files."""

import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path


def summarize(root):
    groups = defaultdict(list)
    for file in sorted(root.glob("*.jsonl")):
        for line in file.read_text().splitlines():
            row = json.loads(line)
            groups[row.get("test", file.stem)].append(row)
    for k, records in groups.items():
        if k in (
            "floating enable",
            "floating disable",
            "resize set 900 650",
            "fullscreen enable",
            "fullscreen disable",
        ):
            continue
        med = {
            col: round(st.median(r[col] for r in records), 4)
            for col, n in records[0].items()
            if type(n) in (float, int) and all(r.get(col) is not None for r in records)
        }
        if k == "scroll":
            a = sorted(records[0]["frames"])
            med.update(
                n=len(a),
                p50=st.median(a),
                p95=a[int(0.95 * len(a))],
                over33=sum(x > 33.33 for x in a),
            )
        if "exit" in med:
            med.update(
                bad=sum(
                    not r.get("ended") if "/" in k else r["exit"] != 0 for r in records
                ),
                HW=sum(r["vaapi"] for r in records),
            )
        print(k, len(records), *["%s=%s" % item for item in med.items()])


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(a)
        summarize(Path(a))
