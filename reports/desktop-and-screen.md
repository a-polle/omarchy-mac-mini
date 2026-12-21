# Local scrolling and remote Screen sessions

**21 December 2026 · One headless Mac mini per model · Gliff 0.5.1**

All three machines kept the 95th percentile of Firefox frame intervals below 20 ms in the local test. The remote experience varied much more. On the 2011 Mini, one run averaged 27.7 frames per second but went 1.57 seconds without a new frame. I would check the longest gap as well as the average before choosing a streaming profile.

These are follow-up measurements. The setup script does not install the experimental server, change the network route or change display resolution.

## Fifteen minutes on each desktop

I scrolled a local page in Firefox on a private Wayland display and launched 90 terminals through a running foot server. The Intel graphics machines also looped a silent 1080p H.264 clip in mpv. I left video out on the 2011 machine after earlier Radeon crashes. Browser timings measure animation callbacks. Terminal timings end when the command starts.

| Model | Browser median / p95 | Intervals over 50 ms | Terminal median | Peak sampled CPU temperature |
|---|---:|---:|---:|---:|
| 2011 | 16 / 17 ms | 13 | 10.6 ms | 84°C |
| 2012 | 17 / 18 ms | 96 | 9.9 ms | 72°C |
| 2018 | 17 / 18 ms | 93 | 19.5 ms | 82°C |

The 2018 test ran on two logical CPUs with a combined allowance of 105% of one core. A previous run with a 145% allowance reached the 85°C stop. The limit applied only to the test processes, so the terminal times are unsuitable for ranking the processors. Each machine also opened Files, Chrome and Papers and passed a LibreOffice text-to-PDF content check.

## Background helpers

Each column of CPU readings covers ten minutes, including child processes, as a percentage of one logical core. The [hardware monitor](https://github.com/a-polle/omarchy-hw-status) checked the power profile every five seconds. When no saved profile was available it used to start a Python command. The new fallback reads the active profile over D-Bus. The 2018 system already had a readable saved profile.

| Model | Monitor CPU before | After | Repeat | ScreenSaver helper memory before / after |
|---|---:|---:|---:|---:|
| 2011 | 3.757% | 0.047% | 0.047% | 17.37 / 1.81 MiB |
| 2012 | 5.660% | 0.040% | 0.040% | 17.36 / 1.79 MiB |
| 2018 | 0.027% | 0.038% | 0.040% | 16.61 / 1.79 MiB |

Memory is median proportional set size, which divides shared pages between processes. The [Rust ScreenSaver helper](https://github.com/a-polle/omarchy-shell-dbus) replaced the Python helper. Other workloads varied between samples, including a large transfer during the first window. These measurements describe the individual helpers only.

## One-minute Screen trials

I used software H.264 at 1280 × 720 on the older machines and Intel hardware encoding at 1920 × 1080 on the 2018 model. The 2012 and 2018 streams had ceilings of 1 and 2 Mbit/s respectively. I kept the 2012 desktop at 720p after repeated stalls at 1600 × 900 with hardware encoding. The 2012 playback recommendation for mpv still applies.

Each pair used the same SSH route and a terminal scrolling at about 30 updates per second. The two older machines used a separate virtual output to leave existing windows alone. The 2018 machine used its usual virtual desktop. I connected the probe to a local socket bridged to the server over SSH.

```sh
gliff-probe stream-bench --seconds 60 --connect "127.0.0.1:$PORT" --width 0 --height 0 --timeline --csv frames.csv
```

The first number in each cell is the packaged server. The second is an experimental build that pauses encoding at six outstanding frames or when the oldest unacknowledged frame exceeds a time budget of twice the base round trip, bounded to 140–400 ms. Each transfer trial added a separate SSH stream targeting 2 Mbit/s. The longest gap includes any silence at the end of the test. Delay estimates use the probe clock correction and exclude keyboard and physical display latency.

| Model and route | Frames/s | Longest gap (ms) | Median delay (ms) | p95 delay (ms) |
|---|---:|---:|---:|---:|
| 2011 direct, first | 27.9 / 16.8 | 737 / 1547 | 26 / 24 | 389 / 94 |
| 2011 direct, second | 27.8 / 25.0 | 691 / 753 | 31 / 29 | 155 / 77 |
| 2011 direct with transfer | 27.7 / 27.0 | 1570 / 544 | 34 / 32 | 116 / 80 |
| 2012 through 2011 | 25.2 / 16.6 | 1274 / 603 | 333 / 250 | 1247 / 344 |
| 2012 through 2018 | 27.8 / 20.8 | 212 / 421 | 68 / 152 | 118 / 202 |
| 2012 through 2018 with transfer | 27.9 / 19.6 | 178 / 560 | 92 / 79 | 134 / 128 |
| 2018 direct, first | 18.8 / 27.6 | 801 / 369 | 36 / 31 | 1006 / 84 |
| 2018 direct, second | 29.0 / 25.7 | 214 / 516 | 34 / 34 | 82 / 80 |
| 2018 direct with transfer | 28.0 / 27.8 | 277 / 141 | 40 / 40 | 85 / 60 |

I repeated one incomplete transfer pair on the 2011 machine and one pair on the 2018 machine that hit the temperature cutoff during a separate CPU benchmark. Static sessions are excluded. The runs were sequential, so network variation and concurrent maintenance limit comparisons.

I kept the packaged server on all three. The experimental build sometimes shortened a freeze but delivered fewer frames in eight of nine pairs. All three decoded the first frame on five consecutive viewer connections each. The two older machines also showed the lock screen after a reboot. Physical displays and speaker output were outside this test.
