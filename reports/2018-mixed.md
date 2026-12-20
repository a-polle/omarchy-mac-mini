# 2018 mixed desktop trials

Each row covers one five-minute browser scroll and 30 terminal launches. The two Intel graphics machines also played H.264 in a second tile. The 2011 runs omit playback after the thermal stop. The last two rows give medians across complete runs. See the [measurement method](../docs/method.md) and [individual samples](../data/2018/bounded.jsonl).

The 2018 comparisons share a two-core affinity and 180% CPU quota. The separate unrestricted run hit a temperature guard during the next launch. It is excluded from both groups.

| Run | Command p50 ms | Command p95 ms | Callback p95 ms | Callback p99 ms | Gaps over 33.33 ms | Child CPU s | Peak °C |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 baseline | 22.08 | 26.97 | 17.00 | 18.00 | 59.00 | 117.04 | 79.00 |
| 2 candidate | 4.29 | 9.50 | 17.00 | 17.00 | 46.00 | 103.16 | 81.00 |
| 3 candidate | 4.49 | 11.71 | 17.00 | 17.00 | 55.00 | 103.50 | 79.00 |
| 4 baseline | 21.82 | 28.55 | 17.00 | 18.00 | 56.00 | 117.55 | 75.00 |
| 5 baseline | 21.74 | 27.83 | 17.00 | 18.00 | 59.00 | 115.99 | 82.00 |
| 6 candidate | 4.16 | 10.84 | 17.00 | 17.00 | 46.00 | 103.26 | 81.00 |
| Median baseline | 21.82 | 27.83 | 17.00 | 18.00 | 59.00 | 117.04 | 79.00 |
| Median candidate | 4.29 | 10.84 | 17.00 | 17.00 | 46.00 | 103.26 | 81.00 |
