# Three Intel Mac minis on Omarchy

**20–21 December 2026 · Omarchy 4.6.1 · Individual field tests**

If I had all three machines on the same desk, I would start with the 2012 for a light desktop and the 2018 for programming alongside background services. The 2011 is still interesting if you already have one. Check graphics initialization and cooling before relying on it for video.

[2011 review](mac-mini-2011.md) · [2012 review](mac-mini-2012.md) · [2018 review](mac-mini-2018.md) · [Method](../docs/method.md)

[21 December follow-up on desktop performance and remote Screen sessions](desktop-and-screen.md)

## What changed

Every machine got a separate terminal launcher that reuses a foot server. The two Intel graphics machines also got an H.264-only mpv setting. The 2011 machine remains on software video decoding. The existing desktop theme, blur, animations and keybindings are intact.

The older machines returned from a restart with their expected graphics drivers. I left the 2018 machine running to preserve active user sessions. The changes on that machine took effect on application launch.

![Terminal window opening times](../assets/terminals.svg)

| Median, same isolated window workload | 2011 | 2012 | 2018 |
|---|---:|---:|---:|
| Standalone foot | 57.11 ms | 51.8 ms | 25.83 ms |
| Shared foot | 34.52 ms | 31.2 ms | 15.36 ms |
| Approximate reduction | 40% | 40% | 41% |

These figures time a window becoming visible in a private compositor. The live launcher test on the 2011 Mini showed a slower 95th percentile despite its lower median. Standalone foot remains the safer choice for unrelated long-running sessions.

## Browsing and programming

![Firefox median and 99th percentile animation callback spacing](../assets/scroll.svg)

| Task | 2011 | 2012 | 2018 |
|---|---:|---:|---:|
| Firefox local table build | 167 ms | 138 ms | 61 ms |
| Callback gaps over 33.33 ms | 38 / 6,223 | 22 / 6,752 | 7 / 7,437 |
| Python CSV process | 86.60 ms | 84.76 ms | 46.80 ms |
| Compile one C file | 90.76 ms | 84.52 ms | 47.54 ms |
| One integer worker | 453.66 ms | 340.45 ms | 213.71 ms |
| One worker per logical CPU | 588.70 ms | 408.27 ms | 236.31 ms |
| Logical CPUs | 4 | 4 | 12 |

Each worker performs the same amount of work, so the last timing represents three times as much total work on the 2018. These are generated workloads. Browser callbacks describe a software-rendered test session. Neither test measures performance in a real scientific case or on a physical display.

## Video, streaming and heat

![Player CPU time during long H.264 playback](../assets/player.svg)

The 2012 and 2018 Minis both saved about 13% of player CPU time in five-minute playback. A similar change on the 2011 would be a mistake. Three hardware decode attempts crashed and the longer software playback reached the thermal stop. Its lower-duty 20-minute test passed.

![Time for 15 test frames through Gliff's CPU path](../assets/codec.svg)

At 1080p the GPU-requested Gliff test took 1.87 seconds on the 2012 and 0.73 seconds on the 2018. Vulkan initialization failed on the 2011. The test includes image comparison. For actual remote use the network is just as important. The 2018 Mini transferred over 100 MiB/s with the 2012 on Ethernet but under 0.2 MiB/s back to the laptop during a separate evening test.

## Background costs

| Observation | 2011 | 2012 | 2018 |
|---|---:|---:|---:|
| Idle CPU busy, median | 2.03% | 1.02% | 0.92% |
| Idle package temperature | 61 °C | 50 °C | 39 °C |
| Completed low-duty work cycles | 240 | 240 | 240 |
| Peak post-burst package reading | 71 °C | 65 °C | 66 °C |
| Local file read | 439 MiB/s | 146 MiB/s | 1,737 MiB/s |
| Local synchronized write | 384 MiB/s | 67 MiB/s | 891 MiB/s |

Installed services, memory and storage differ across the three units. The slowest SSD result came from the 2012. Do not infer storage performance from the model year.

![Proportional memory of the two screen-inhibition helpers](../assets/helper.svg)

The Rust helper saved about 15 to 17 MiB of proportional memory per computer in isolated comparisons. The gain is real but small alongside the installed RAM. The input-method helper already uses Rust. I kept the current screen-inhibition service because replacing it inside the running lock service requires separate integration and recovery work.

## Which results travel well?

Owners can repeat the short CPU, application, playback, memory and file tests using the scripts. The measured machines were already configured for remote access and had preserved home directories. This study does not benchmark a fresh stock install. There was no physical monitor, wall power meter, camera-based latency measurement, sleep test or continuous all-core thermal qualification. Moonlight and VNC were not timed against Gliff. No automatic clock, firmware or system network change is included.

See the [2011](2011-measurements.md), [2012](2012-measurements.md) and [2018](2018-measurements.md) tables for individual groups, sample sizes and data links.

## Five minutes of work, repeated six times per computer

This was the most useful test for deciding whether to keep the new launcher. Every ten seconds a terminal ran a short command during continuous Firefox scrolling. The two Intel graphics machines also played 1080p30 H.264. The candidate used a prestarted terminal server and, on the Intel machines, hardware decoding. The numbers below are medians of three run-level medians per condition.

| Private desktop | Command before | Command after | Firefox gaps over 33.33 ms before and after |
|---|---:|---:|---:|
| [2011, no video](2011-mixed.md) | 46.98 ms | 11.41 ms | 33 to 38 |
| [2012, with video](2012-mixed.md) | 40.56 ms | 9.76 ms | 89 to 96 |
| [2018, with video and test CPU limit](2018-mixed.md) | 21.82 ms | 4.29 ms | 59 to 46 |

The shared process made frequent commands faster in every pair. The browser result was mixed. On the two older machines, p95 and p99 callback spacing stayed constant while long gaps increased slightly. The 2018 result applies only under the matched two-core limit, introduced after the unrestricted trial reached the temperature stop. The individual reports explain the different workloads. Compare each machine with itself.
