# Mac mini 2018 measurements

[Individual runs](../data/2018) · [Method](../docs/method.md)

## Idle

300 one-second samples. Median CPU busy 0.92%, available memory 55,979.68 MiB, package 39.00 °C and fan 1,700.00 rpm. Peak sampled temperature 61 °C.

## Playback and cooldown

780 one-second samples. Median CPU busy 6.32%, available memory 55,212.62 MiB, package 53.00 °C and fan 1,709.00 rpm. Peak sampled temperature 81 °C.

![Package temperature, CPU busy and fan over time](../assets/2018.svg)

## Firefox scroll

7,437 animation callback intervals. Median 16.00 ms, p95 16.00 ms, p99 17.00 ms and maximum 217.02 ms. 7 exceeded 33.33 ms.

## Local file test

Median read 1,737.21 MiB/s, write 891.06 MiB/s and median of run-level p95 random read latencies 0.27 ms.

## Timing distributions

Elapsed milliseconds per invocation. CPU seconds cover child processes. Unmeasured entries use n/a. Failed groups remain in the data and are excluded from timing comparisons.

| Test | Runs | Median ms | p95 ms | Median CPU s |
|---|---:|---:|---:|---:|
| 1280x720-30.mp4/no | 3 | 214.04 | 214.21 | 0.55 |
| 1280x720-30.mp4/vaapi-copy | 3 | 214.01 | 214.04 | 0.24 |
| 1920x1080-30.mp4/no | 7 | 250.46 | 267.79 | 1.01 |
| 1920x1080-30.mp4/vaapi-copy | 7 | 375.20 | 377.58 | 0.38 |
| 1920x1080-60.mp4/no | 7 | 384.16 | 437.81 | 1.81 |
| 1920x1080-60.mp4/vaapi-copy | 7 | 588.04 | 652.35 | 0.64 |
| 3840x2160-30.mp4/no | 3 | 603.82 | 607.38 | 3.61 |
| 3840x2160-30.mp4/vaapi-copy | 3 | 2,041.88 | 2,048.92 | 2.09 |
| Python | 7 | 90.44 | 101.16 | n/a |
| Rust | 7 | 2.53 | 3.14 | n/a |
| all | 7 | 250.41 | 267.63 | 2.69 |
| compile | 7 | 63.80 | 251.31 | 0.05 |
| copy | 7 | 8,362.06 | 8,364.70 | 5.75 |
| default | 7 | 8,356.81 | 8,371.72 | 6.59 |
| download | 5 | 22,396.50 | 31,312.38 | n/a |
| floating disable | 50 | 1.16 | 1.66 | n/a |
| floating enable | 50 | 1.10 | 1.47 | n/a |
| foot | 100 | 34.91 | 40.30 | n/a |
| fullscreen disable | 50 | 1.16 | 1.71 | n/a |
| fullscreen enable | 50 | 1.19 | 2.90 | n/a |
| gliff-cpu-1080 | 3 | 1,053.16 | 1,061.31 | n/a |
| gliff-cpu-720 | 3 | 530.17 | 554.17 | n/a |
| gliff-gpu-1080 | 3 | 728.93 | 733.60 | n/a |
| gliff-gpu-720 | 3 | 376.41 | 393.54 | n/a |
| half | 7 | 250.40 | 250.46 | 1.30 |
| lan11-download | 7 | 53.91 | 80.83 | n/a |
| lan11-ssh-echo | 69 | 0.90 | 1.16 | n/a |
| lan11-upload | 7 | 68.23 | 152.55 | n/a |
| lan12-download | 7 | 37.19 | 101.51 | n/a |
| lan12-ssh-echo | 69 | 0.91 | 1.14 | n/a |
| lan12-upload | 7 | 38.07 | 114.69 | n/a |
| libsvtav1.mkv/no | 3 | 378.30 | 378.78 | 0.80 |
| libsvtav1.mkv/vaapi-copy | 3 | 378.73 | 379.50 | 0.80 |
| libvpx-vp9.mkv/no | 3 | 295.44 | 295.60 | 0.76 |
| libvpx-vp9.mkv/vaapi-copy | 3 | 585.42 | 589.07 | 0.60 |
| libx265.mkv/no | 3 | 250.43 | 250.45 | 0.88 |
| libx265.mkv/vaapi-copy | 3 | 635.64 | 636.70 | 0.62 |
| limited-mixed-baseline | 3 | 302,301.79 | 302,383.33 | 117.04 |
| limited-mixed-candidate | 3 | 302,268.30 | 302,314.43 | 103.26 |
| long-copy | 1 | 306,143.90 | 306,143.90 | 211.10 |
| long-default | 1 | 306,156.40 | 306,156.40 | 243.33 |
| mixed-baseline | 1 | 302,090.18 | 302,090.18 | 187.77 |
| precise-all | 7 | 236.31 | 238.48 | 2.69 |
| precise-compile | 7 | 47.54 | 48.31 | 0.05 |
| precise-half | 7 | 216.51 | 216.85 | 1.29 |
| precise-python | 7 | 46.80 | 48.73 | 0.05 |
| precise-single | 7 | 213.71 | 214.24 | 0.21 |
| private-foot | 30 | 18.46 | 18.63 | n/a |
| private-mini-foot | 30 | 8.88 | 9.99 | n/a |
| python | 7 | 63.83 | 63.85 | 0.05 |
| resize set 900 650 | 50 | 1.01 | 1.30 | n/a |
| shared | 30 | 15.36 | 17.83 | n/a |
| single | 7 | 250.39 | 250.42 | 0.21 |
| ssh-echo | 49 | 44.30 | 317.84 | n/a |
| standalone | 30 | 25.83 | 30.39 | n/a |
| upload | 5 | 2,285.23 | 4,888.07 | n/a |
| work-cycle-1 | 60 | 76.29 | 83.49 | n/a |
| work-cycle-2 | 60 | 76.50 | 80.45 | n/a |
| work-cycle-3 | 60 | 76.49 | 81.50 | n/a |
| work-cycle-4 | 60 | 76.01 | 79.24 | n/a |
| workspace | 100 | 1.07 | 1.60 | n/a |

## D-Bus helper memory

Median proportional memory after claiming the name.

- Python 17.25 MiB
- Rust 1.72 MiB
