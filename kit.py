"""Conservative post-install checks for Intel Mac minis."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def capture(*args):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=10)
        return p.stdout.strip() if p.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def profile(model):
    if model not in ("Macmini5,2", "Macmini6,1", "Macmini8,1"):
        return {}
    return json.loads(
        (ROOT / "profiles" / (model.replace(",", "-") + ".json")).read_text()
    )


def inventory():
    model = capture("cat", "/sys/class/dmi/id/product_name")
    info = capture("vainfo", "--display", "drm", "--device", "/dev/dri/renderD128")
    return dict(
        model=model,
        kernel=platform.release(),
        packages=capture(
            "pacman", "-Q", "omarchy", "hyprland", "mesa", "mpv"
        ).splitlines(),
        h264=any("H264High " in s and "VLD" in s for s in info.splitlines()),
        driver=next(
            (s.strip() for s in info.splitlines() if "Driver version:" in s), ""
        ),
        profile=profile(model),
    )


def change(path, content, action):
    if path.is_symlink() or path.parent.is_symlink():
        raise SystemExit("Refusing a linked configuration")
    if path.exists():
        if not path.is_file() or path.read_bytes() != content:
            raise SystemExit("Existing settings differ. Preserving the file.")
        if action == "rollback":
            backup = path.with_name(path.name + ".mini-disabled")
            number = 1
            while backup.exists() or backup.is_symlink():
                number += 1
                backup = path.with_name(f"{path.name}.mini-disabled.{number}")
            path.rename(backup)
            return "Disabled and archived the managed configuration"
        return "Managed settings match"
    if action == "rollback":
        return "Already absent"
    if action == "verify":
        raise SystemExit("Managed configuration missing")
    if action == "preview":
        return "Would create " + str(path) + "\n" + content.decode()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(content)
    return "Installed " + str(path)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    for key in ("check", "report", "recommended", "verify", "rollback", "benchmark"):
        group.add_argument("--" + key, action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--terminal",
        action="store_true",
        help="Select the shared foot launcher instead of the player profile",
    )
    argv = sys.argv[1:]
    if argv == ["--dry-run"]:
        argv.append("--recommended")
    a = parser.parse_args(argv)
    if a.dry_run and not a.recommended and not a.check:
        parser.error("Use --dry-run with --recommended or --check")
    inv = inventory()
    if a.check or a.report:
        print(json.dumps(inv, indent=2))
        return
    if a.benchmark:
        if not inv["profile"] or not shutil.which("gcc"):
            raise SystemExit("Benchmark requires a supported model and GCC")
        if shutil.disk_usage(Path.home()).free < 1024**3:
            raise SystemExit("Less than 1 GiB free. Skipping the local file test.")
        with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
            shutil.copyfile(ROOT / "benchmarks/work.c", Path(tmp) / "work.c")
            subprocess.run(
                [sys.executable, str(ROOT / "benchmarks/sample.py"), "30"], check=True
            )
            subprocess.run(
                [sys.executable, str(ROOT / "benchmarks/suite.py"), "storage", "apps"],
                cwd=tmp,
                check=True,
            )
        return
    if os.geteuid() == 0:
        raise SystemExit("Run as the desktop user")
    action = (
        "rollback"
        if a.rollback
        else "preview"
        if a.dry_run
        else "verify"
        if a.verify
        else "apply"
    )
    if a.terminal:
        if not a.rollback and not (
            inv["profile"].get("terminal")
            and Path("/usr/bin/footclient").exists()
            and Path("/usr/bin/foot").exists()
            and Path("/usr/bin/systemd-run").exists()
        ):
            raise SystemExit("No verified foot socket profile")
        exe = Path.home() / ".local/bin/mini-foot"
        entry = (
            Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
            / "applications/mini-foot.desktop"
        )
        items = [
            (exe, (ROOT / "mini-foot").read_bytes()),
            (entry, (ROOT / "mini-foot.desktop").read_bytes()),
        ]
        for f, body in items:
            change(f, body, "preview")
        for f, body in items:
            print(change(f, body, action))
            if f == exe and action == "apply":
                f.chmod(0o755)
            if f == exe and action == "verify" and not os.access(f, os.X_OK):
                raise SystemExit("Not executable")
        return
    path = (
        Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config") / "mpv/mpv.conf"
    )
    content = b"# omarchy-mac-mini v1\nhwdec=vaapi-copy\nhwdec-codecs=h264\n"
    if a.rollback:
        print(change(path, content, "rollback"))
        return
    cfg = inv["profile"]
    if not (
        cfg.get("enabled")
        and Path("/usr/bin/mpv").exists()
        and inv["h264"]
        and cfg["driver"] in inv["driver"]
        and inv["packages"]
    ):
        raise SystemExit("No verified recommendation for this hardware and driver")
    if (
        os.environ.get("MPV_HOME")
        or (Path.home() / ".mpv/config").exists()
        or (Path.home() / ".mpv/mpv.conf").exists()
    ):
        raise SystemExit("Custom mpv setup detected")
    action = "preview" if a.dry_run else "verify" if a.verify else "apply"
    print(change(path, content, action))
    if a.verify and not capture("mpv", "--list-options"):
        raise SystemExit("Player unavailable")


if __name__ == "__main__":
    main()
