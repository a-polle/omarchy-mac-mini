# A 2018 Mac mini as a workstation and server

**Macmini8,1 · Core i7-8700B · 64 GB RAM · Intel UHD 630 · Apple 1 TB NVMe**

[Measurements](2018-measurements.md) · [Individual runs](../data/2018) · [Method](../docs/method.md)

The 2018 Mini has a different job from the two older machines. It hosts a desktop, containers, network storage and numerical workloads. Saving CPU time while a video plays is useful here even when the video looks the same. Keeping existing work safe matters more than a short peak score.

## What was already working

The installation runs Omarchy 4.6.1 with kernel 7.3.6-arch1-5-t2, Hyprland 0.57.2, Mesa 26.3.1 and Intel iHD 26.3.5. Firmware startup, the T2 controller and cooling setup are specific to this installation. A stock kernel was not part of the comparison.

I kept the existing T2 fan controller, adaptive CPU clock cap and independent thermal watchdog. The desktop reported the performance power profile while the Intel P-state driver reported powersave. Those readings describe different controls. I checked the active cap instead of overriding either setting. During playback the controller reported different caps at different times. Its protection limits were unchanged.

I waited for a continuous 30-minute quiet interval before load tests and checked processes, containers, scheduled work and changes to research output. The larger workloads ran under a separate user unit with a memory limit. A companion monitor checked for returning research and backup activity. This protected the running system but limits what I can claim about responsiveness during a real simulation.

The five-minute baseline had median CPU use of 0.92% across twelve logical CPUs, about 55,980 MiB of memory available, 39 °C package temperature and a fan reading of 1,700 rpm. On this boot, systemd accounted for 25.588 seconds from firmware through userspace. Detached sessions and a remote editor were open, so I did not restart this machine for a second boot measurement.

## Browser and terminal work

Firefox built the local 3,000-row page in 61 ms. Of 7,437 animation callback intervals, seven exceeded 33.33 ms. The median was 16 ms, p99 was 17 ms and the maximum was 217 ms. The maximum matters when reading these figures. There was still a visible timing gap in the trace even though most callbacks arrived regularly.

The private window test used a 1920 × 1080 Sway display with software rendering. In 30 paired launches, standalone foot became visible in a median 25.83 ms and footclient in 15.36 ms. The 95th percentiles were 30.39 and 17.83 ms. A reused process helps with many short terminal launches. Separate processes remain useful for independent sessions.

I tested a Rust screen-inhibition helper on a private bus, leaving the real lock service untouched. Median startup to observed name ownership was 2.53 ms versus 90.44 ms with Python. Proportional memory fell from 17.25 to 1.72 MiB. The existing input-method helper was already native. Lower memory for a service that starts at login does not establish faster workspace transitions.

## Video and remote access

The most useful video result came from presenting the clip at normal speed. Seven alternating pairs at 1080p60 gave median CPU times of 6.59 seconds for software decoding and 5.75 seconds with H.264 hardware decoding. Each short test covered two plays of a four-second clip.

| Five-minute playback | Software | VA-API copy-back |
|---|---:|---:|
| Elapsed seconds | 306.16 | 306.14 |
| Player CPU seconds | 243.33 | 211.10 |
| Maximum reported drops | 0 | 0 |

This saved 32.24 CPU seconds, about 13.2%. Both paths delivered the same nominal playback duration. I limited the player change to H.264. HEVC and VP9 also activated hardware decoding in the untimed matrix, but they did not receive the same real-time comparison. The AV1 sample used software.

![Playback monitoring on the T2 Mini](../assets/2018.svg)

Gliff's synthetic 15-frame test took a median 0.73 seconds with the GPU requested at 1080p and 1.05 seconds on the CPU. At 720p those times fell to 0.38 and 0.53 seconds. These include reference checking and cannot be converted into interactive streaming frame rates. The existing desktop was unlocked. I did not use it to capture a remote session.

## Storage and services

The NVMe test reached 1,737 MiB/s reading and 891 MiB/s writing a 64 MiB file, with a median run-level p95 random read of 0.27 ms. The drive reported 3% used life and zero media integrity errors at inspection. The root filesystem was 84% full with 137 GiB available. Space for data is the practical constraint. No existing files were removed to improve the result.

Both Kubernetes nodes reported Ready. The four Nextcloud containers were running, and the application reported maintenance mode off. Service availability was checked during the study. There was no simulated user load against the production database.

## What remains open

Two earlier FLEXPART processes crashed at 05:13 and 05:15 JST on 20 December 2026. A separate WRF process was killed at its memory-group limit. Subsequent validation jobs completed. Completion of later jobs does not establish why the earlier runs failed. The study did not modify or rerun those scientific cases.

A previous Sunshine crash and repeated power-supply telemetry errors also remain diagnostic findings. I have no controlled evidence connecting them to the measured changes. The public profile contains no firmware replacement, clock override or changes to research services.

For this configuration I would keep the existing thermal controls, use the tested video path for H.264 and keep a standalone terminal available for independent work. Physical monitor hot-plug, Bluetooth peripherals, Wi-Fi throughput, sleep and power at the wall still need testing.

## Post-install verification and longer runs

The private display test used the actual launcher with a warmed server. Thirty paired command starts took a median 8.88 ms through Mini Terminal versus 18.46 ms in standalone foot. The respective 95th percentiles were 9.99 and 18.63 ms. This is the time to execute a marker inside the terminal. The first server launch is extra. Both launcher and player passed rollback and reapplication checks. A direct player check confirmed H.264 hardware decoding.

The corrected programming test took a median 46.80 ms for the Python CSV process and 47.54 ms to compile the small C task. One integer worker took 213.71 ms, six took 216.51 ms and twelve took 236.31 ms. Each worker completed its own full workload.

All 240 lower-duty cycles passed over 20 minutes. Median task time was 76.29 ms in the first block and 76.01 ms in the last. The peak post-burst temperature was 66 °C. Buffer copies reached a median 15,333 MiB/s. The workstation connection dropped during monitoring, but the local log retained every cycle.

## How fast was the connection?

The evening SSH test from the laptop hit its 140-second limit after five complete pairs. Median transfer from this Mini to the laptop was only 0.18 MiB/s. In the other direction it was 1.75 MiB/s. The echo median was 44.3 ms. I kept the partial series because it illustrates how much a remote session can depend on its route.

I then used the same generated 4 MiB blocks between the Minis over wired Ethernet. All seven pairs completed on each link.

| Other end | Sent by 2018 Mini | Received by 2018 Mini | Echo |
|---|---:|---:|---:|
| 2011 Mini | 58.62 MiB/s | 74.19 MiB/s | 0.90 ms |
| 2012 Mini | 105.06 MiB/s | 107.55 MiB/s | 0.91 ms |

The wired port reported full gigabit speed and no receive or transmit errors. Its cumulative receive-drop counter increased by 14 during the check. That counter alone cannot identify the affected traffic. The laptop path and the wired tests used different routes. Neither identifies the cause of the slow laptop transfer.

## Mixed desktop work with a CPU budget

The unrestricted mixed baseline finished, but a startup temperature spike stopped the next trial. I repeated both conditions with the test restricted to two physical cores and a CPU budget of 180% of one logical CPU. The rest of the machine retained its usual settings. This measures a desktop with limited CPU time. It does not simulate the full system running a forecast.

I scrolled a local Firefox page for five minutes beside a 1080p30 video, launching a terminal every ten seconds. With the server already running and H.264 offload enabled, median command startup went from 21.82 to 4.29 ms. Median child CPU time fell from 117.04 to 103.26 seconds. Browser p99 improved from 18 to 17 ms and the median number of gaps above 33.33 ms fell from 59 to 46. Median peak temperature rose from 79 to 81 °C. The package throttle counter still read zero at the end.

The two changes ran together. I cannot assign the improvement to either alone. [All six limited runs](2018-mixed.md) and the [earlier unrestricted baseline](../data/2018/mixed.jsonl) are available separately.

## Follow-up on 21 December 2026

I kept hardware encoding at 1080p. The packaged server delivered 18.8–29.0 frames per second across three remote trials. A simultaneous CPU benchmark triggered the temperature guard during a separate pair. [Desktop and Screen measurements](desktop-and-screen.md)
