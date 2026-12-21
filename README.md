# Omarchy on three Intel Mac minis

**2011, 2012 and 2018 · Omarchy 4.6.1 · Community field tests, 20–21 December 2026**

These three headless Macs run the same desktop with very different graphics hardware. The 2011 Radeon draws the desktop but crashed during hardware video decoding. The 2012 Intel chip saved CPU time playing H.264. The 2018 Mini ran a desktop alongside storage and container services.

I kept the visual effects and tested two small changes anyone with matching hardware can try. The first opens a new terminal through a shared process. The second is an mpv setting for the two tested Intel graphics models. This is a post-install kit. It assumes Omarchy already boots and keeps your existing kernel and bootloader.

| Read the field report | Tested machine | What to try |
|---|---|---|
| [2011 Mac mini](reports/mac-mini-2011.md) | Macmini5,2 · i5-2520M · Radeon HD 6630M | Optional terminal launcher. Keep software video decoding |
| [2012 Mac mini](reports/mac-mini-2012.md) | Macmini6,1 · i5-3210M · HD 4000 | H.264 playback and optional terminal launcher |
| [2018 Mac mini](reports/mac-mini-2018.md) | Macmini8,1 · i7-8700B · UHD 630 | H.264 playback and optional terminal launcher |

[Compare the three machines](reports/comparison.md) · [Methods and limitations](docs/method.md) · [Recovery](docs/recovery.md)

![Terminal window visibility measured on all three computers](assets/terminals.svg)

[21 December follow-up on desktop performance and remote Screen sessions](reports/desktop-and-screen.md)

## Check your machine first

Read the scripts, then run them as your desktop user. They use Python 3 and existing system tools. No package installation, remote connection or restart is part of setup.

```bash
./setup.sh --check
./setup.sh --report
```

Both commands print a small JSON inventory. Check the model, kernel, video driver, H.264 support and package versions. Other hardware revisions can report their inventory but cannot install a profile. The recommendations are based on one machine per model.

### Intel graphics and mpv

The player profile is for Macmini6,1 with i965 or Macmini8,1 with iHD. It requires mpv and vainfo. It creates a user mpv configuration only if one is absent or already matches. Other player settings remain yours to manage.

```bash
./setup.sh --dry-run --recommended
./setup.sh --recommended
./setup.sh --verify
```

Play a local H.264 file from the terminal using mpv and look for `Using hardware decoding (vaapi-copy)`. This does not change Firefox, the compositor or the remote desktop encoder.

### All three models and foot

Use this separately if you open many terminal windows. It creates **Mini Terminal** in the application menu and the `mini-foot` command. The traditional terminal and keybindings are unchanged. Ensure your desktop includes ~/.local/bin on PATH. The launcher requires foot, footclient and a graphical systemd user session.

```bash
./setup.sh --dry-run --recommended --terminal
./setup.sh --recommended --terminal
./setup.sh --verify --terminal
```

A shared process is a tradeoff. The first launch starts the server, and a server crash can affect every client. For sessions that must be independent, open standalone foot.

### Undo changes

Run the command matching the component you installed. Matching files are archived alongside the originals. The kit refuses to overwrite differing user settings.

```bash
./setup.sh --rollback --terminal
./setup.sh --rollback
```

## Reproduce the measurements

`./setup.sh --benchmark` collects a 30-second sample and runs bounded local file, Python, GCC and integer tests. Allow at least 1 GiB of free space. The file test writes 448 MiB in a temporary home directory. Avoid running these during important work. See the [method](docs/method.md) for the separate browser, media, terminal, streaming and sustained trials.

## Where things are

- `profiles/` holds model and driver eligibility. `kit.py` applies and checks the changes.
- `benchmarks/` contains executable tests and report generators.
- `reports/`, `data/` and `assets/` hold the articles, reviewed numeric samples and SVG plots.
- `docs/` covers reproduction and rollback. `runs/` is ignored local scratch space.

Run `python3 -m unittest discover tests` to test the kit. See [contributing](CONTRIBUTING.md) before sharing measurements.

### Mixed desktop results

For the combined five-minute browser, terminal and video workload, see the [2011](reports/2011-mixed.md), [2012](reports/2012-mixed.md) and [2018](reports/2018-mixed.md) tables. There are three paired comparisons per machine. The 2011 test omitted video after a thermal stop. Both sides of the 2018 comparison used the same test-only two-core limit.
