# How the measurements were made

Field runs started on 20 December 2026, Japan time. These are three particular upgraded Macs with existing services, not a representative sample of every Apple configuration. The baseline is the installed Omarchy system after migration. No factory installation was timed.

## Repeat the tests

Use a fresh private directory with a few GiB available on the drive of interest. Review the scripts first. This suite expects Linux, an Intel coretemp sensor, Python 3, GCC, ffmpeg, mpv, foot, Sway, Firefox, dbus-run-session and the Gliff utilities. It needs an existing user session. Do not run as root. The normal setup command never runs stress tests.

From the repository root, copy the benchmark sources into a new directory. The following commands are independent phases. Inspect exit status, thermal data and logs between phases.

```bash
mkdir -m 700 -p runs
dir=$(mktemp -d runs/repeat.XXXXXXXX)
cp benchmarks/*.* "$dir/"
cd "$dir"
python3 sample.py 300 > idle.jsonl
bash media.sh
python3 suite.py video > video.jsonl
python3 suite.py storage apps > work.jsonl
bash desktop.sh
bash terminals.sh
python3 codec.py > codec.jsonl 2> codec.log
python3 sample.py 920 > thermal.jsonl &
sampler=$!
bash play.sh
wait "$sampler"
python3 review.py .
```

Keep screen and browser tests inside the provided isolated wrappers. Run phases separately if a machine is busy. The numerical sample code polls coretemp. The workload guard aborts on missing readings, a reading at or above 85 °C or selected backup and research processes. It cannot prevent a short temperature overshoot. Stop manually for abnormal fan behavior, unrelated jobs, driver faults or memory pressure. The field runs also used transient systemd user units with runtime and memory limits. The public scripts are intended for supervised use.

Generated clips are four seconds of ffmpeg testsrc2. The checksums in data refer to the exact files copied from one source to all machines. Other encoders or builds may produce different streams. The codec matrix includes H.264 at four sizes or rates, plus 1080p30 transcodes to HEVC, VP9 and AV1. The 2011 failure led to a software-only guard for that model and an immediate stop on player errors. Do not repeat the failed driver path.

## What the fields mean

- The idle sample includes installed services, SSH checks, telemetry and staging of the clips. CPU busy is the change in the first eight aggregate CPU counters excluding idle and I/O wait. Available memory and swap come from procfs. MHz averages readable policy frequencies at sample time. Package temperature uses coretemp. The fan series uses the first available fan1 reading. No wall-power meter was connected.
- The player matrix uses untimed mpv with a null video output. This isolates decode and copy cost. CPU seconds add child user and system time across cores. A four-second file can require more than four CPU seconds. The vaapi field requires an explicit player confirmation. Requesting the decoder does not prove its use.
- Real-time playback uses a 1920 × 1080 Sway output, Pixman software composition and the shared-memory mpv output. Seven pairs alternate order. One loop means two passes. The longer run requests 75 repeats. The default goes first. The drop metric is the largest sum of frame-drop-count and decoder-frame-drop-count on a sampled status line. It is not a total across loop resets. The monitoring period may also include cooldown and later tests.
- The Firefox test scrolls a local 3,000-row page for approximately two minutes in a new profile. Results are animation callback spacing, not physical display timing. The first frame and startup stalls remain in the file. The 100 isolated foot runs time spawn until Sway reports a visible window. Workspace, floating, resize and fullscreen results measure command acknowledgement only. The extra paired trials compare foot with footclient after the server starts.
- Live terminal trials launch a temporary marker command behind the locked Hyprland session. The harness checks lock before every launch, waits for a marker in the user runtime directory and closes only the generated command. The first server startup stays in the sample. The private session test requires a sibling kit directory with the launcher. The older mm11 prototype used the packaged socket and checked the service environment on every invocation.
- Each integer worker performs 140 million xorshift iterations. The number of workers changes the amount of work. The compile test builds that C file with GCC -O2. Python creates, reads and checks a 26,400-row in-memory CSV. Short wall times include subprocess polling delay.
- The storage task writes and synchronizes 64 MiB, advises eviction of only its own file, reads 256 seeded random 4 KiB blocks at queue depth one, then reads and verifies the file sequentially. Seven repetitions rewrite 448 MiB in total. Results include Python, cache effects and competing activity. The test cannot establish long-run SSD throughput.
- The helper comparison uses a private session bus, waits for observed D-Bus name ownership, then samples proportional memory 150 ms later. It requires the separate omarchy-shell-dbus screensaver implementation. Run python3 helpers.py with the path to the release binary. The source snapshot used here identifies revision d463244. No helper replaces the real inhibition service.
- Gliff roundtrip processes 15 synthetic frames, including reference image and quality checks and process startup. See codec.jsonl for wall times. The separate SSH test connects the client probe to gliff-server over standard input and output. A private headless output on a locked desktop provides very little motion. The first decoded frame includes connection setup and resizing. Negative one-way measurements indicated clock uncertainty, so they are excluded from conclusions.

## Scope and limitations

Each run uses its own computer's monotonic clock. Comparisons use medians and nearest-rank percentiles. For three or seven observations p95 is the maximum. Raw results retain outliers. Clock rates, cache warmth, traffic and background work varied. Long playback trials are single observations. No confidence claim is made for a single comparison.

The isolated Sway test exercises applications without touching the owner's running windows. A nested Hyprland attempt on the client failed because the parent exposed xdg_wm_base version 5 and the child requested 6. No desktop smoothness claim relies on that attempt. No camera-based input timing, physical monitor tests or battery-life estimates are included.

Run `python3 benchmarks/publish.py` at the repository root to rebuild the numeric reports and SVG plots.

## Additional runs

The private display wrappers use [odesk](https://github.com/a-polle/omarchy-desktop) and Sway. The first two machines used a dedicated Sway instance directly. The current wrappers use odesk run with the same 1920 × 1080 mode. Each invocation uses a disposable display. Do not use the graphical scripts in your normal session.

For the 20-minute check, run `python3 endurance.py > cycles.jsonl` from the test directory. A work cycle generates 26,400 rows with a sine column and an integer check, compresses and verifies the contents, then copies a 32 MiB buffer eight times. One cycle starts every five seconds. The four work-cycle groups are consecutive five-minute blocks. Copy rate divides 256 MiB by elapsed copy time. The temperature reading follows each burst. The test stops at a reading of 80 °C before a burst. The two older machines used a 90% single-core quota and 400 MiB memory limit. This is a repeated productivity task with pauses, not continuous full CPU load.

The network script accepts an existing trusted SSH alias and transfers seven 4 MiB random blocks in each direction, verifying every echoed payload. It measures 69 small round trips after excluding the initial handshake. Upload and download are relative to the client. Encryption, the access network and the overlay are included. No network listener is installed on the Minis.

## Timing correction

The first process harness used repeated timed waits. On short tasks the wait could finish well after the child had exited. Several timings on the fastest machine landed close to 250 ms. I kept the original values, then ran all five programming and CPU tasks again with a Linux process file descriptor and select. The methods in the current suite use that correction. Use rows beginning with **precise-** for cross-device programming comparisons. Original null-output player elapsed times include polling overhead. Their CPU figures come from resource accounting. Live terminal measurements used a separate marker throughout.

## Recreating the extra comparisons

Use `python3 benchmarks/charts.py` to generate the five comparison plots. Each plot reads the underlying JSON Lines files. A data row is one trial or one observation as indicated by the file name. The numeric tables use nearest-rank p95 and p99. Figures are rounded only for display.

For a session-isolated launcher comparison, create a kit directory inside the test directory, copy the executable mini-foot there, and run `odesk run -- python3 session.py`. The current harness warms the server before timing. The 2011 and 2012 live marker runs instead included startup and used the locked existing session. Those historical results are preserved separately. Do not compare marker data directly to window-tree visibility.

To repeat the synthetic client network test, run `python3 benchmarks/network.py HOST` from the client, replacing HOST with a trusted SSH alias. The optional locked-output Gliff probe needs a copy of source.sh on the server and a locked Hyprland session. Run `python3 benchmarks/link.py HOST REMOTE_FOLDER cpu 1920x1080 sample` on the client. Inspect output state afterwards. This probe can leave a temporary output on the tested Gliff release. Skip it on a desktop in use. The original client ran Gliff 0.5.1 and servers ran 0.5.0. The probe does not enter passwords or submit input.

The 2018 stability job ran locally while the controller disconnected. The final corrected CPU, private marker and network tests were made in the evening. The laptop route timed out after five complete pairs there. The two later wired tests finished separately. In data/2018, lan11 and lan12 identify the other end by model year. The 2018 Mini is the client on those links. The SSH laptop comparisons were not simultaneous and should not be used to rank the three network adapters.

The helper tests used an existing prototype. The [separate helper project](https://github.com/a-polle/omarchy-shell-dbus) describes the two implementations. No helper executable is distributed here. The measured revision identifier refers to the local source snapshot. Verify source availability and behavior before attempting an exact replication.

## Mixed desktop workload

The mixed test runs Firefox against a generated 1,000-row document for 300 seconds. The page scrolls in both directions. A terminal opens after five seconds and every ten seconds thereafter. Each opens a local marker command for 0.20 seconds. The marker times startup of the command. Animation callbacks measure browser scheduling and include layout changes when a terminal opens.

On the 2011 machine the only candidate change is a shared foot server. On the Intel graphics machines a second tile plays generated H.264 at 1080p30. The candidate uses both the prestarted terminal server and VA-API copy-back. These are combined results, so the trial cannot apportion effects between the two changes. The earlier isolated trials tested each mechanism separately.

Run `bash mixed.sh` from a fresh study directory containing the benchmark scripts, a kit subdirectory with mini-foot and the generated 1920x1080-30.mp4. Use odesk on PATH. The order is baseline, candidate, candidate, baseline, baseline, candidate. There is a 15-second pause between runs. Compare paired changes and medians over runs. The CPU value comes from child accounting and does not include the host compositor. Each trial records only the largest one-second sampled package temperature. Partial runs do not submit a completed row.

On the 2018 Mini the first unrestricted baseline finished, then a subsequent run reached the thermal guard during startup. Both conditions were rerun inside the same temporary resource limits. Two different physical cores were selected according to the local topology. The service used CPUAffinity set to CPUs 0 and 1, CPUQuota of 180% and CPUQuotaPeriodSec of 10ms. These settings applied only to the test and are absent from the installable profiles. Compare the 2018 limited runs within the same machine. The older machines used the full processor. No test changed the fan policy or thermal trip point.

Run `python3 benchmarks/mixreport.py` from the repository root to regenerate the mixed workload tables.

A repeat of the 2018 mixed workload should use a private study directory and the two-core test limits. The harness now checks CPU affinity. Use different physical cores according to `lscpu -p=cpu,core` on your machine. If CPUs 0 and 1 belong to different cores and odesk is on your session PATH, the following runs the limited comparison.

```bash
systemd-run --user --wait --collect --working-directory="$PWD" \
  --property="CPUAffinity=0 1" --property=CPUQuota=180% \
  --property=CPUQuotaPeriodSec=10ms --property=MemoryMax=1700M \
  --property=RuntimeMaxSec=35min bash mixed.sh
```

For fresh runs the shell script writes mixed.jsonl. The published 2018 limited run is named bounded.jsonl to keep the earlier unrestricted observation separate. Use a new directory for each repeat. Do not append to the publication data.
