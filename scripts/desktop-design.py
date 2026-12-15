#!/usr/bin/env python3
"""Select a desktop profile; read Git snapshots without touching any checkout."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
STATE = Path.home() / ".local/state/charcoal-copper"
REGISTRY = ROOT / "experiments/charcoal-copper/designs.json"


def run(args, check=True, **kwargs):
    return subprocess.run(args, check=check, text=True, timeout=90, **kwargs)


def startup_design(designs):
    """Restore a visual design at login; Boring is session-only."""
    valid = {d["id"] for d in designs} - {"boring"}
    for name in ("design", "visual-design"):
        path = STATE / name
        if path.exists() and (choice := path.read_text().strip()) in valid:
            return choice
    try:
        previous = json.loads((STATE / "mode-restore.json").read_text()).get("design")
        if previous in valid:
            return previous
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    return "copper"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("design", nargs="?")
    parser.add_argument("--restore", action="store_true")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    designs = json.loads(REGISTRY.read_text())
    if args.list:
        print("\n".join(d["id"] + ": " + d["description"] for d in designs))
        return
    STATE.mkdir(parents=True, exist_ok=True)
    selected = STATE / "design"
    choice = args.design
    if args.restore:
        choice = startup_design(designs)
    if not choice:
        command = ["zenity", "--list", "--title=Desktop Designs", "--width=760",
                   "--height=330", "--column=ID", "--column=Design",
                   "--column=Description", "--hide-column=1", "--print-column=1"]
        for design in designs:
            command.extend([design["id"], design["name"], design["description"]])
        result = run(command, check=False, capture_output=True)
        if result.returncode:
            return
        choice = result.stdout.strip()
    design = next((d for d in designs if d["id"] == choice), None)
    if not design:
        raise SystemExit("Unknown desktop design: " + choice)
    with (STATE / "design.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        # Keep the last visual layout through manual/automatic Boring mode.
        if choice != "boring":
            (STATE / "visual-design").write_text(choice + "\n")
        mode = [sys.executable, str(ROOT / "scripts/desktop-mode.py")]
        # Explicit profiles decide timer state; direct leaf toggles preserve it.
        run(mode + ["--boring" if choice == "boring" else "--normal"])
        if choice in ("wallpaper", "graphite"):
            current = STATE / "current-wallpaper"
            image = current.read_text().strip() if current.exists() else str(Path.home() / "wallpapers/landscape.jpg")
            run([sys.executable, str(ROOT / "scripts/desktop-theme.py"), image]
                + (["--graphite"] if choice == "graphite" else []))
            run(["systemctl", "--user", "start", "charcoal-wallpaper.timer"])
        else:
            run(["systemctl", "--user", "stop", "charcoal-wallpaper.timer"])
            if choice != "boring":
                run([sys.executable, str(ROOT / "scripts/desktop-theme.py"),
                     "--graphite" if choice == "graphite" else "--copper"])
        config = ROOT / ".config/waybar/config.jsonc"
        visual = STATE / "visual-design"
        if choice == "graphite" or (choice == "boring" and visual.exists() and visual.read_text().strip() == "graphite"):
            config = ROOT / "experiments/graphite-minimal/waybar.jsonc"
        style = STATE / "waybar.css"
        if "ref" in design:
            snapshot = STATE / design["id"]
            snapshot.mkdir(exist_ok=True)
            for key, name in (("config", "config.jsonc"), ("style", "style.css")):
                result = run(["git", "--git-dir=" + str(Path.home() / ".cfg"),
                              "show", design["ref"] + ":" + design[key]], capture_output=True)
                text = result.stdout
                if key == "config":
                    # Snapshot visuals share the permanent compositor reservation.
                    text = text.replace("{", '{\n    "exclusive": false,\n    "reload_style_on_change": true,', 1)
                    text = text.replace('"margin-top": 8', '"margin-top": -38', 1)
                (snapshot / name).write_text(text)
            config, style = snapshot / "config.jsonc", snapshot / "style.css"
        command = ["waybar", "-c", str(config), "-s", str(style)]
        pids = run(["pgrep", "-x", "waybar"], check=False, capture_output=True).stdout.split()
        unchanged = False
        if len(pids) == 1:
            try:
                unchanged = (Path("/proc") / pids[0] / "cmdline").read_bytes().split(b"\0")[:-1] == [arg.encode() for arg in command]
            except FileNotFoundError:
                pass
        plan = STATE / "waybar-launch.tmp"
        plan.write_text(json.dumps({"config": str(config), "style": str(style)}) + "\n")
        os.replace(plan, STATE / "waybar-launch.json")
        managed = run(["systemctl", "--user", "is-active", "charcoal-waybar.service"],
                      check=False, capture_output=True).returncode == 0
        if not managed:
            # Adopt the old unsupervised process once; subsequent changes use systemd.
            run(["pkill", "-x", "waybar"], check=False)
            for _ in range(30):
                if run(["pgrep", "-x", "waybar"], check=False, capture_output=True).returncode:
                    break
                time.sleep(0.1)
            else:
                raise SystemExit("Waybar did not stop; refusing to start a duplicate.")
            run(["systemctl", "--user", "start", "charcoal-waybar.service"])
        elif not unchanged:
            run(["systemctl", "--user", "restart", "charcoal-waybar.service"])
        if not managed or not unchanged:
            time.sleep(1)
            if run(["systemctl", "--user", "is-active", "charcoal-waybar.service"],
                   check=False, capture_output=True).returncode:
                raise SystemExit("Waybar failed; inspect journalctl --user -u charcoal-waybar.service")
        temporary = STATE / "design.tmp"
        temporary.write_text(choice + "\n")
        os.replace(temporary, selected)
        print("Desktop design:", choice)


if __name__ == "__main__":
    main()
