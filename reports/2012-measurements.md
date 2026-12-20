# Mac mini 2012 measurements

[Individual runs](../data/2012) · [Method](../docs/method.md)

## Idle

300 one-second samples. Median CPU busy 1.02%, available memory 13,497.16 MiB, package 50.00 °C and fan 1,800.00 rpm. Peak sampled temperature 60 °C.

## Playback and cooldown

920 one-second samples. Median CPU busy 47.80%, available memory 13,264.65 MiB, package 70.00 °C and fan 2,268.00 rpm. Peak sampled temperature 75 °C.

![Package temperature, CPU busy and fan over time](../assets/2012.svg)

## Firefox scroll

6,752 animation callback intervals. Median 17.00 ms, p95 18.00 ms, p99 21.00 ms and maximum 259.56 ms. 22 exceeded 33.33 ms.

## Local file test

Median read 146.07 MiB/s, write 66.79 MiB/s and median of run-level p95 random read latencies 0.43 ms.

## Timing distributions

Elapsed milliseconds per invocation. CPU seconds cover child processes. Unmeasured entries use n/a. Failed groups remain in the data and are excluded from timing comparisons.

| Test | Runs | Median ms | p95 ms | Median CPU s |
|---|---:|---:|---:|---:|
| 1280x720-30.mp4/no | 3 | 390.87 | 433.24 | 0.84 |
| 1280x720-30.mp4/vaapi-copy | 3 | 518.89 | 519.84 | 0.44 |
| 1920x1080-30.mp4/no | 7 | 572.61 | 578.88 | 1.51 |
| 1920x1080-30.mp4/vaapi-copy | 7 | 746.96 | 782.65 | 0.53 |
| 1920x1080-60.mp4/no | 7 | 889.32 | 991.17 | 2.60 |
| 1920x1080-60.mp4/vaapi-copy | 7 | 1,179.30 | 1,235.92 | 0.75 |
| 3840x2160-30.mp4/no | 3 | 1,658.35 | 1,668.61 | 5.23 |
| 3840x2160-30.mp4/vaapi-copy | 3 | 1,465.72 | 1,504.05 | 0.95 |
| Python | 7 | 183.00 | 215.97 | n/a |
| Rust | 7 | 4.72 | 5.29 | n/a |
| all | 7 | 433.53 | 436.66 | 1.56 |
| compile | 7 | 114.51 | 534.23 | 0.08 |
| connect-cpu-1280x720 | 1 | 2,650.00 | 2,650.00 | n/a |
| connect-cpu-1920x1080 | 1 | 1,566.00 | 1,566.00 | n/a |
| connect-gpu-1280x720 | 1 | 1,750.00 | 1,750.00 | n/a |
| connect-gpu-1920x1080 | 1 | 1,897.00 | 1,897.00 | n/a |
| copy | 7 | 8,368.30 | 8,612.34 | 13.03 |
| default | 7 | 8,379.84 | 8,398.83 | 15.13 |
| download | 7 | 1,492.93 | 1,713.31 | n/a |
| floating disable | 50 | 1.35 | 4.72 | n/a |
| floating enable | 50 | 1.39 | 2.80 | n/a |
| foot | 100 | 51.91 | 56.40 | n/a |
| fullscreen disable | 50 | 1.30 | 4.05 | n/a |
| fullscreen enable | 50 | 1.32 | 5.16 | n/a |
| gliff-cpu-1080 | 3 | 2,283.90 | 2,291.61 | n/a |
| gliff-cpu-720 | 3 | 1,121.61 | 1,156.78 | n/a |
| gliff-gpu-1080 | 3 | 1,865.28 | 1,920.25 | n/a |
| gliff-gpu-720 | 3 | 948.91 | 955.03 | n/a |
| half | 7 | 379.33 | 380.22 | 0.71 |
| libsvtav1.mkv/no | 3 | 749.60 | 751.50 | 1.53 |
| libsvtav1.mkv/vaapi-copy | 3 | 752.23 | 757.24 | 1.54 |
| libvpx-vp9.mkv/no | 3 | 659.18 | 659.47 | 1.44 |
| libvpx-vp9.mkv/vaapi-copy | 3 | 659.64 | 713.43 | 1.46 |
| libx265.mkv/no | 3 | 549.40 | 608.47 | 1.42 |
| libx265.mkv/vaapi-copy | 3 | 551.77 | 573.36 | 1.43 |
| live-foot | 30 | 31.51 | 38.79 | n/a |
| live-mini-foot | 30 | 22.57 | 38.02 | n/a |
| long-copy | 1 | 306,779.47 | 306,779.47 | 489.34 |
| long-default | 1 | 307,063.39 | 307,063.39 | 563.12 |
| mixed-baseline | 3 | 303,614.28 | 304,673.83 | 340.82 |
| mixed-candidate | 3 | 303,522.58 | 303,528.02 | 299.57 |
| precise-all | 7 | 408.27 | 409.51 | 1.55 |
| precise-compile | 7 | 84.52 | 507.38 | 0.08 |
| precise-half | 7 | 360.02 | 368.66 | 0.72 |
| precise-python | 7 | 84.76 | 94.44 | 0.08 |
| precise-single | 7 | 340.45 | 352.74 | 0.34 |
| python | 7 | 114.46 | 114.60 | 0.08 |
| resize set 900 650 | 50 | 1.34 | 4.03 | n/a |
| shared | 30 | 31.19 | 35.19 | n/a |
| single | 7 | 376.43 | 378.32 | 0.34 |
| ssh-echo | 69 | 47.11 | 60.75 | n/a |
| standalone | 30 | 51.81 | 70.87 | n/a |
| upload | 7 | 501.61 | 792.99 | n/a |
| work-cycle-1 | 60 | 130.17 | 143.87 | n/a |
| work-cycle-2 | 60 | 129.56 | 144.74 | n/a |
| work-cycle-3 | 60 | 129.93 | 146.91 | n/a |
| work-cycle-4 | 60 | 139.25 | 155.98 | n/a |
| workspace | 100 | 1.50 | 3.96 | n/a |

## D-Bus helper memory

Median proportional memory after claiming the name.

- Python 18.80 MiB
- Rust 1.72 MiB
