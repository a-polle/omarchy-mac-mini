# Mac mini 2011 measurements

[Individual runs](../data/2011) · [Method](../docs/method.md)

## Idle

300 one-second samples. Median CPU busy 2.03%, available memory 7,559.28 MiB, package 61.00 °C and fan 2,270.00 rpm. Peak sampled temperature 74 °C.

## Playback and cooldown

439 one-second samples. Median CPU busy 20.66%, available memory 7,116.89 MiB, package 66.00 °C and fan 3,531.00 rpm. Peak sampled temperature 86 °C.

![Package temperature, CPU busy and fan over time](../assets/2011.svg)

## Firefox scroll

6,223 animation callback intervals. Median 19.00 ms, p95 19.00 ms, p99 21.00 ms and maximum 1778.00 ms. 38 exceeded 33.33 ms.

## Local file test

Median read 439.49 MiB/s, write 384.26 MiB/s and median of run-level p95 random read latencies 0.29 ms.

## Timing distributions

Elapsed milliseconds per invocation. CPU seconds cover child processes. Unmeasured entries use n/a. Failed groups remain in the data and are excluded from timing comparisons.

| Test | Runs | Median ms | p95 ms | Median CPU s |
|---|---:|---:|---:|---:|
| 1920x1080-60.mp4/no | 5 | 946.21 | 991.41 | 2.71 |
| 1920x1080-60.mp4/vaapi-copy | 4 | failed | n/a | n/a |
| Python | 7 | 188.30 | 191.67 | n/a |
| Rust | 7 | 4.59 | 5.40 | n/a |
| all | 7 | 605.56 | 711.17 | 2.22 |
| compile | 7 | 114.62 | 429.11 | 0.09 |
| connect-cpu-1280x720 | 1 | 3,440.00 | 3,440.00 | n/a |
| connect-cpu-1920x1080 | 1 | 1,664.00 | 1,664.00 | n/a |
| default | 7 | 8,571.15 | 8,598.47 | 16.55 |
| download | 7 | 839.78 | 1,273.30 | n/a |
| floating disable | 50 | 1.36 | 6.40 | n/a |
| floating enable | 50 | 1.40 | 3.75 | n/a |
| foot | 100 | 57.40 | 65.81 | n/a |
| fullscreen disable | 50 | 1.32 | 5.42 | n/a |
| fullscreen enable | 50 | 1.36 | 5.99 | n/a |
| gliff-cpu-1080 | 3 | 2,485.19 | 2,491.06 | n/a |
| gliff-cpu-720 | 3 | 1,218.73 | 1,246.26 | n/a |
| half | 7 | 481.01 | 481.70 | 0.94 |
| initial-live-foot | 30 | 33.59 | 44.05 | n/a |
| initial-live-mini-foot | 30 | 30.53 | 53.76 | n/a |
| live-foot | 30 | 33.69 | 36.57 | n/a |
| live-mini-foot | 30 | 22.84 | 54.87 | n/a |
| mixed-baseline | 3 | 302,247.52 | 303,173.60 | 305.56 |
| mixed-candidate | 3 | 302,238.96 | 302,258.39 | 304.87 |
| precise-all | 7 | 588.70 | 642.31 | 2.22 |
| precise-compile | 7 | 90.76 | 532.12 | 0.09 |
| precise-half | 7 | 473.30 | 493.42 | 0.94 |
| precise-python | 7 | 86.60 | 94.71 | 0.08 |
| precise-single | 7 | 453.66 | 456.46 | 0.45 |
| python | 7 | 114.63 | 115.03 | 0.09 |
| resize set 900 650 | 50 | 1.32 | 4.30 | n/a |
| shared | 30 | 34.52 | 42.47 | n/a |
| single | 7 | 477.70 | 479.66 | 0.45 |
| ssh-echo | 69 | 49.05 | 61.98 | n/a |
| standalone | 30 | 57.11 | 60.88 | n/a |
| two-threads | 7 | 8,349.32 | 8,570.41 | 16.39 |
| upload | 7 | 592.22 | 914.38 | n/a |
| work-cycle-1 | 60 | 135.36 | 159.91 | n/a |
| work-cycle-2 | 60 | 141.20 | 165.97 | n/a |
| work-cycle-3 | 60 | 136.81 | 161.76 | n/a |
| work-cycle-4 | 60 | 142.60 | 164.87 | n/a |
| workspace | 100 | 1.63 | 4.32 | n/a |

## D-Bus helper memory

Median proportional memory after claiming the name.

- Python 16.89 MiB
- Rust 1.74 MiB
