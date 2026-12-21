# Omarchy on the 2012 Mac mini

**Macmini6,1 · Core i5-3210M · 16 GB RAM · Intel HD 4000 · 512 GB SATA SSD**

[All measurements](2012-measurements.md) · [Individual runs](../data/2012) · [Test method](../docs/method.md)

This is the closest desktop relative to my 2012 Air in the study. The two changes I kept cost nothing in desktop effects. One gives frequently opened terminals a shared process. The other delegates H.264 decoding to the Intel video engine. They solve different problems.

## The configuration I tested

Omarchy 4.6.1 runs on kernel 7.3.6-17-omarchy with Hyprland 0.57.2 and Mesa 26.3.1. The current EFI setup uses Limine with a separate kernel and initial filesystem. The i915 kernel driver provides a 1920 × 1080 headless display at 60 Hz, scale 1. Animations and blur were already active. I left them that way.

The CPU uses intel_cpufreq with schedutil and a 3.1 GHz maximum. The balanced power setting, thermal daemon and fan service remained enabled. I measured 1.02% median CPU busy across all four logical CPUs over five minutes. The package sat at a median 50 °C and the fan at 1,800 rpm. Installed services were running.

## Picking the right video path

The first VA-API probe printed an initialization error from iHD. Continuing through the output showed that the older i965 driver then opened successfully. On this machine it advertised H.264 decode and encode. I left driver selection alone because forcing an environment variable across every application would be a much broader change.

I started with mpv 0.42.0 and a four-second generated H.264 clip. Here is what happened at 1080p60 over seven alternating pairs with video output disabled.

| Method | Time to finish | CPU seconds |
|---|---:|---:|
| Software | 0.889 s | 2.597 |
| VA-API with copy back | 1.179 s | 0.752 |

Software finished the file faster. Hardware decoding freed more CPU time. Both finished faster than real time. This is why I also ran the player against a desktop at normal speed.

| Playback | Software CPU seconds | Hardware CPU seconds |
|---|---:|---:|
| Short runs, median of seven | 15.14 | 13.03 |
| Just over five minutes, one run each | 563.12 | 489.34 |

The long hardware run used 13.1% less player CPU time. The largest reported drop count was 14 in software and 15 in hardware. I would expect more processor time available for other work, but I cannot claim visibly smoother playback from that difference. The display here used software composition and shared memory. Actual monitor presentation can differ.

The 4K H.264 clip also activated hardware decoding. The HEVC, VP9 and AV1 clips did not. I therefore limited the profile to H.264 in mpv. This leaves browsers and other players untouched. The thermal sampler peaked at 75 °C across the monitored period.

![CPU, fan and package temperature during playback and cooldown](../assets/2012.svg)

## Opening terminals and browsing

In the isolated window test the median fell from 51.8 ms to 31.2 ms with footclient. Behind the real lock screen I measured command startup in 30 paired launches. The ordinary terminal took 31.51 ms at the median and 38.79 ms at p95. The optional Mini Terminal took 22.57 and 38.02 ms respectively. A single process serves its windows. Keep a standalone terminal for work you want independent of that process.

The 3,000-row Firefox workload built its page in 138 ms. Its 6,752 callback intervals had a median of 17 ms and p99 of 21 ms. Twenty-two exceeded 33.33 ms. One reached 260 ms. Reporting an average alone would hide that stall. The test used a fresh profile and local content, without network loading or extensions.

## Development and storage

The Python CSV task took 85 ms at the median. The integer workload went from 340 ms for one worker to 360 ms for two and 408 ms for four, each doing the same amount of work. For quick command-line tasks, keeping both physical cores available for the foreground is worth testing before changing CPU policy.

The 64 MiB local file test measured 146 MiB/s read and 67 MiB/s write. Median run-level p95 random-read latency was 0.43 ms. These figures were lower than on the older Mini. They describe this SSD and workload. SMART passed, and this small sample cannot establish an SSD fault.

The Rust screen-inhibition helper used 1.72 MiB proportional memory versus 18.80 MiB for Python on a private bus. Median startup fell from 183 ms to 4.7 ms. This service starts infrequently. I kept the working lock integration and the already installed Rust input helper.

## Working remotely

Gliff reported incomplete Ivy Bridge Vulkan support, but the synthetic GPU pipeline passed the round trips. Fifteen 1080p frames took 1.87 seconds with the GPU requested and 2.28 seconds on the CPU, including reference conversion and verification. At 720p the corresponding medians were 0.95 and 1.12 seconds.

A separate locked connection over SSH delivered its first 1080p frame in 1.57 seconds in CPU mode and 1.90 seconds with the GPU requested. At 720p, including a resize, the figures were 2.65 and 1.75 seconds. These are single connections with little motion. One test left a temporary output behind after the server exited. Restarting cleared it, which is a recovery observation rather than a permanent fix.

## Restart and recommendation

The machine returned to a single locked display. The renderer still reported Intel HD Graphics 4000. The terminal files matched, and ordinary mpv playback of the test clip reported vaapi-copy. Startup was 19.258 seconds compared with 19.516 seconds previously. One pair is insufficient for a speed claim.

I would start with the unmodified desktop and add the H.264 profile for local playback and the terminal launcher for frequent short commands. Physical displays, Bluetooth devices, Wi-Fi throughput, sleep, wall power and continuous 4K presentation remain unverified.

## Twenty minutes after restart

All 240 low-duty cycles passed their data checks. The first five-minute block took a median 130 ms per CSV and compression task and the last 139 ms. The highest sampled package reading during those bursts was 65 °C. Python buffer copies reached a median 8,535 MiB/s. The copy loop and desktop workload differ from a dedicated memory bandwidth test.

The existing SSH route gave a median 47 ms echo, 7.97 MiB/s to the Mini and 2.68 MiB/s back. These figures include transport overhead and the wider network path. They do not describe the wired port in isolation.

## What happened when I used both changes?

I tiled a 1080p30 video beside a scrolling local Firefox page, then opened a terminal every ten seconds. In three five-minute pairs, the median command start fell from 40.56 ms to 9.76 ms with a prestarted terminal server and H.264 hardware decoding. Median child CPU time went from 340.82 to 299.57 seconds, a 12.1% reduction.

The browser p99 stayed at 19 ms. The median count of intervals longer than 33.33 ms went from 89 to 96. I found a faster path into a shell and lower CPU use while video was playing. I would not describe scrolling as faster. [All six runs](2012-mixed.md)

## Follow-up on 21 December 2026

I kept hardware decoding for local H.264 playback and chose software encoding at 720p for remote control. In two trials routed through the 2018 Mini, the longest gaps were 212 and 178 ms. [Desktop and Screen measurements](desktop-and-screen.md)
