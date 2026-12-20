# Recovering an installation

The kit only adds files when the destination is free. It refuses differing files. No bootloader, kernel, user account, security setting, fan controller or system service is part of the installation.

Run from the same desktop account and repository version used for installation.

```bash
./setup.sh --verify --terminal
./setup.sh --rollback --terminal
./setup.sh --rollback
```

Omit the last line if the player profile was never installed. The rollback operation renames matching files with a .mini-disabled suffix and adds a number when necessary. It does not terminate open applications. Close shared terminal windows normally after saving work. The server belongs to the graphical session.

The terminal component consists of `~/.local/bin/mini-foot` and `mini-foot.desktop` under your XDG applications directory. If the entry does not show up immediately, check that the launcher can find mini-foot on PATH. Open your original terminal at any time to work independently of the shared process. A shared server exit can close all its clients. The first launch also incurs startup overhead.

The video component adds mpv/mpv.conf in your XDG configuration directory. It requests VA-API copy-back for H.264 only. Use `mpv --hwdec=no video.mp4` to play one file with software decoding. Test with local media and check the terminal for the decoder in use.

If a managed file changed, compare it with the kit before adjusting it. Rollback preserves changed files. A verification result confirms the installed bytes and local capability checks. It cannot promise that an individual file uses a specific decoder.

After an Omarchy update, rerun the check and the relevant tests. Unsupported models can collect inventory without applying a profile. The three machines in these reports are individual test units.
