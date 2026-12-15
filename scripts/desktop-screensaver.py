#!/usr/bin/env python3
"""Launch the arcade attract mode in a supervised native Wayland Kitty window."""
import argparse
import fcntl
import json
from pathlib import Path
import signal
import subprocess

FLAG = Path.home() / ".local/state/charcoal-copper/boring"
ROOT = Path(__file__).resolve().parent.parent
PYTHON = Path.home() / ".local/share/charcoal-arcade/venv/bin/python"
STATE = FLAG.parent


def query(name):
    return json.loads(subprocess.check_output(["hyprctl", "-j", name], text=True, timeout=5))


def focus(workspace):
    subprocess.run(["hyprctl", "dispatch", 'hl.dsp.focus({ workspace = "' + str(workspace) + '" })'],
                   check=True, capture_output=True, text=True, timeout=5)


def workspace_for_saver(workspaces):
    used = {workspace["id"] for workspace in workspaces}
    return next(number for number in range(9000, 10000) if number not in used)


def stop(signum, frame):
    raise SystemExit(0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    if FLAG.exists() and not args.preview:
        return
    if not PYTHON.exists():
        raise SystemExit("Arcade environment missing; see the experiment arcade ledger.")
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "screensaver.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        run_saver()


def run_saver():
    original = query("activeworkspace")["id"]
    workspace = workspace_for_saver(query("workspaces"))
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    process = None
    try:
        focus(workspace)
        process = subprocess.Popen([
            "kitty", "--config", "NONE", "--class", "charcoal-screensaver",
            "--title", "Midnight Maze", "--start-as", "fullscreen",
            "-o", "background=#080d17", "-o", "font_size=16",
            "-o", "cursor_blink_interval=0", "-o", "enable_audio_bell=no",
            "-o", "background_opacity=1", "-o", "confirm_os_window_close=0",
            "-o", "shell_integration=disabled",
            str(PYTHON), str(ROOT / "scripts/arcade-maze.py"),
        ])
        process.wait()
        if process.returncode:
            raise SystemExit(process.returncode)
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=1)
        # Respect deliberate workspace changes instead of pulling the user back.
        try:
            if query("activeworkspace")["id"] == workspace:
                focus(original)
        except (OSError, ValueError, subprocess.SubprocessError):
            pass  # The compositor may already be shutting down.


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
