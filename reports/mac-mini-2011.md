# Omarchy on the 2011 Mac mini

**Macmini5,2 · Core i5-2520M · 10 GB RAM · Radeon HD 6630M · KIOXIA EXCERIA SATA SSD**

[All measurements](2011-measurements.md) · [Individual runs](../data/2011) · [Test method](../docs/method.md)

The most useful result on this Mini was a failure. The Radeon can draw the desktop. It also tells applications it can decode H.264. When I actually asked mpv to decode my 1080p60 clip through VA-API, three of four attempts crashed. That distinction changed what I would install on another 2011 Mini.

## How the graphics came back

This machine went through an in-place conversion with a preserved home directory and existing services. It runs Omarchy 4.6.1, kernel 7.3.6-17-omarchy, Hyprland 0.57.2 and Mesa 26.3.1. These observations come from the converted system. They do not establish how a clean installer behaves.

Three earlier boots logged an invalid PCI ROM signature followed by “Unable to locate a BIOS ROM”. The kernel's virtual display driver, VKMS, provided the fallback. The next five boots initialized Radeon. Both groups include Apple EFI 1.10 boots. Switching from BIOS to EFI alone cannot explain the difference.

The clue I look for now is what follows the ROM warning. A working boot still printed invalid signatures, then found **ATOM BIOS: Apple** and initialized Radeon. The current system boots through Limine. There were differences in the early boot image and command line during recovery, and I have no controlled evidence isolating a single cause.

### Checks for a blank desktop

From a second computer with existing SSH access, or a local text console, inspect the current boot.

```bash
journalctl -b -k | grep -Ei 'radeon|ATOM BIOS|vkms|firmware'
ls -l /dev/dri
hyprctl instances
```

Inside the intended graphical session run the following.

```bash
omarchy-hw-software-rendering --print
hyprctl monitors
hyprctl configerrors
```

Mine reports AMD TURKS with the radeon driver. If the machine only has a virtual display and reports a software renderer, keep the working recovery path. A virtual output alone tells you little about acceleration. My installed recovery check requests VKMS when no render node is available. That is a local fallback and the public kit leaves boot files alone.

On 20 December 2026, a warm restart returned to a locked 1920 × 1080 desktop at 60 Hz with AMD TURKS. Startup took 53.027 seconds, including 31.603 seconds in firmware and 14.116 seconds in userspace. The previous boot took 52.883 seconds. I would leave the network and storage startup sequence intact. This test covered neither unplugging the machine nor plugging in a physical monitor.

## How quickly does it open a terminal?

I measured two different things. In an isolated compositor I waited until a new window appeared in the window tree. In the real locked Hyprland session I waited for the command inside the terminal to write a marker. Each comparison alternated 30 launches per method.

| Test | Standalone foot | Shared process |
|---|---:|---:|
| Isolated window visible, median | 57.11 ms | 34.52 ms |
| Live command start, first launcher | 33.59 ms | 30.53 ms |
| Live command start, revised launcher | 33.69 ms | 22.84 ms |
| Live command start, revised launcher p95 | 36.57 ms | 54.87 ms |

The first launcher queried the service manager on every call. The revision checks for a socket named after the Wayland display and starts the server only when needed. Typical launches got faster, while occasional slow launches got worse. The shared process also means a server failure could take several windows with it. For that reason I made **Mini Terminal** a separate launcher and kept the usual terminal for important long-running work.

The installer passed apply, rollback, reapply and post-restart file verification. The remote desktop, wired cluster worker, AirPlay, fan control and drive monitoring came back. A recording station was already offline before these tests. Its missing data remains an operational issue.

## Browsing and development

Firefox built the 3,000-row page in 167 ms. During the scroll test, 38 of 6,223 animation callback intervals exceeded 33.33 ms. The median was 19 ms. These are browser callbacks in a software-rendered test desktop. They cannot tell you how smooth Radeon scanout looks on a monitor.

A fresh Python process generated and checked a 26,400-row table in a median 87 ms. One integer worker took 454 ms, two took 473 ms and four took 589 ms. Each worker did the same amount of work. For two independent tasks the extra worker cost very little elapsed time. Four workers increased throughput but occupied the logical CPUs for longer.

The local file test returned 439 MiB/s reads and 384 MiB/s writes, with a median run-level p95 random read of 0.29 ms. The 64 MiB test is deliberately small. It does not measure a sustained drive fill.

## Video, heat and remote work

mpv 0.42.0 completed all five software decode trials. The three failures in the VA-API group exited with signal 11. The recorded stack included r600_drv_video.so and vaDeriveImage. The remaining attempt finished without confirmed hardware decoding. I stopped the test and excluded this path from the kit. If an owner has forced hardware decoding, compare with `mpv --no-config --hwdec=no video.mp4` using a local clip.

Limiting the software decoder to two threads changed median playback CPU time from 16.55 to 16.39 CPU seconds. The median maximum reported drop count went from 30 to 31. I kept the default. The longer playback attempt hit the temperature guard. The sampler saw 86 °C, up from an idle median of 61 °C. This was software presentation on a private desktop, an expensive workload. I cannot claim sustained 1080p60 playback from this test.

![Temperature, CPU and fan through playback and recovery](../assets/2011.svg)

Gliff could not initialize Vulkan on this configuration. Its CPU path completed the synthetic encode and decode test in a median 1.22 seconds at 720p and 2.49 seconds at 1080p for 15 frames. A real SSH connection delivered a first decoded locked frame in 3.44 seconds with a resize to 720p and 1.66 seconds at the initial 1080p size. The resize confounds that comparison. I would try 720p for motion and 1080p for reading. Neither test establishes interactive streaming frame rate.

## Where Rust helped

The input-method helper was already native. I tested the separate screen-inhibition helper on a private D-Bus. Python occupied 16.89 MiB of proportional memory and Rust 1.74 MiB. Median startup to observed bus ownership fell from 188 to 4.6 ms. Both operations are infrequent. Changing the lock service for this saving needs integration testing, so it remains an experiment.

## Recommendation

Keep Radeon for the desktop, use software decoding with this driver combination and try the optional terminal shortcut. Test cooling before assigning sustained media work. Physical monitor output, Bluetooth peripherals, Wi-Fi throughput, sleep and wall power remain unmeasured.

## Twenty minutes after restart

The software video stress test stopped early, so I checked a different workload separately. The Mini completed all 240 low-duty cycles of CSV construction, compression, verification and copying. The first five-minute block took a median 135 ms per CSV and compression task and the last 143 ms. The highest sampled package reading during those bursts was 71 °C. The copy loop moved a median 3,900 MiB/s. This is a Python buffer-copy rate, not a hardware memory specification.

Over the existing SSH route I measured a median 49 ms echo, 6.75 MiB/s to the Mini and 4.76 MiB/s back. Network path and encryption contribute. Those rates are not measurements of the Ethernet adapter alone.

## Opening terminals while scrolling

I repeated a five-minute scroll six times, opening a terminal every ten seconds. The longer video test had already reached the temperature guard, so I left video out on this Mini. Each run opened 30 terminals. The first launch of the server was outside the timed section.

Across the three pairs, the median of run-level command medians went from 46.98 ms to 11.41 ms. The corresponding p95 went from 66.66 ms to 16.15 ms. Firefox p99 stayed at 18 ms. The median count of gaps longer than 33.33 ms rose from 33 to 38. Peak readings were close to the temperature guard. I would use the shortcut for frequent commands and keep an eye on cooling. [All six runs](2011-mixed.md)

## Follow-up on 21 December 2026

The 15-minute scrolling test peaked at 84°C without video, just below the 85°C stop. Software encoding at 720p delivered about 28 frames per second, with occasional long gaps. [Desktop and Screen measurements](desktop-and-screen.md)
