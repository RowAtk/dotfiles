#!/usr/bin/env python3
"""Shared Waybar tooltip and on-demand guide for the configured desktop."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess

STATE = Path.home() / ".local/state/charcoal-copper"

# Reviewed against .config/hypr/hyprland.lua; do not list unconfigured defaults.
SECTIONS = [
    ("MOVE, RESIZE AND FLOAT", [
        ("Super + Shift + V", "Toggle the focused window between floating and tiled"),
        ("Super + left-button drag", "Move a window with the mouse"),
        ("Super + right-button drag", "Resize a window with the mouse"),
        ("Super + Ctrl + Left / Right", "Shrink / grow width in 20px steps; hold to repeat"),
        ("Super + Ctrl + Up / Down", "Shrink / grow height in 20px steps; hold to repeat"),
        ("Tiled resizing", "Adjusts the shared split; floating resizing changes the window size"),
        ("Super + Shift + 1–9 / 0", "Move window to workspace 1–9 / 10 and follow it"),
        ("Super + Ctrl + Shift + 1–9 / 0", "Send window there while staying on this workspace"),
    ]),
    ("APPLICATIONS AND WINDOWS", [
        ("Super + Enter", "Open Kitty terminal"),
        ("Super + Space", "Open Vicinae launcher"),
        ("Super + B", "Open Firefox"),
        ("Super + Q", "Close the focused window"),
        ("Super + Arrow keys", "Focus the window in that direction"),
        ("Super + Ctrl + M", "Open the session power dialog"),
    ]),
    ("WORKSPACES", [
        ("Super + 1–9 / 0", "Switch to workspace 1–9 / 10"),
        ("Super + Tab", "Return to the previous workspace"),
        ("Super + mouse wheel", "Cycle workspaces"),
        ("Three-finger horizontal swipe", "Switch workspace on a touchpad"),
    ]),
    ("HELP AND DESIGNS", [
        ("Super + F1", "Open this guide"),
        ("Super + Alt + T", "Choose Graphite, Copper, Wallpaper Colours or Boring"),
        ("? icon: hover / click", "Quick shortcuts / full guide"),
        ("Leaf / lightning button", "Toggle Boring mode"),
        ("Palette button", "Choose a desktop design"),
        ("Wallpaper button: left click", "Next wallpaper"),
        ("Wallpaper button: right click", "Restore fixed accents for the current design"),
    ]),
    ("BAR CONTROLS", [
        ("Graphite: hover the ellipsis", "Reveal designs, wallpaper, system and application tray"),
        ("Copper: hover the sliders", "Reveal CPU, memory, temperature, updates and power profile"),
        ("Copper: hover the ellipsis", "Reveal application tray icons"),
        ("Music: left / right / middle click", "Play-pause / next track / previous track"),
        ("Audio: wheel / left / right click", "Change volume / mixer / toggle mute"),
        ("Network / Bluetooth: click", "Open connection / pairing settings"),
        ("Bell: left / right click", "Notification center / toggle Do Not Disturb"),
        ("Clock: click / hover", "Alternate date display / calendar"),
        ("Eye button", "Toggle idle inhibition"),
        ("Updates: click", "Open the package updater in Kitty"),
    ]),
    ("COPY, PASTE AND HARDWARE", [
        ("GUI applications", "Use Ctrl+C / Ctrl+V"),
        ("Kitty", "Use Ctrl+Shift+C / Ctrl+Shift+V"),
        ("Volume / mic keys", "Change volume or toggle speaker / microphone mute"),
        ("Playback keys", "Play-pause, previous and next track"),
        ("Brightness keys", "Change brightness where supported by the hardware"),
    ]),
    ("IDLE AND AUTOMATIC BORING MODE", [
        ("After 5 minutes idle", "Animated maze saver; Boring uses dimming instead"),
        ("After 15 minutes idle", "Displays turn off; activity wakes them"),
        ("Idle inhibitor active", "Idle actions are inhibited"),
        ("CPU ≥95% OR memory ≥90%", "Boring after ~15 seconds of sustained system pressure"),
        ("Automatic recovery", "CPU <75% AND memory <80% for 60s; at least 90s in Boring"),
        ("Manual Boring", "Stays selected this session; login restores the last visual design"),
    ]),
]


def guide():
    lines = ["HYPRLAND GUIDE", "Super = the Windows / logo key. Shared by Copper and Graphite.",
             "Shortcuts match this desktop's Hyprland Lua configuration.", ""]
    for title, entries in SECTIONS:
        lines.extend([title, "─" * 78])
        for keys, action in entries:
            lines.extend(["  " + keys, "      " + action])
        lines.append("")
    lines.append("No automatic session locking is configured.")
    return "\n".join(lines) + "\n"


def tooltip():
    return ("<b>Hyprland shortcuts</b>\n"
            "Super + Enter     Terminal\nSuper + Space     Launcher\n"
            "Super + Q         Close window\nSuper + arrows    Focus window\n"
            "\n<b>Move, resize and float</b>\n"
            "Super + left drag     Move window\nSuper + right drag    Resize window\n"
            "Super + Ctrl + arrows     Resize in 20px steps\n"
            "Super + Shift + V     Toggle floating\n"
            "Super + 1–9 / 0       Switch workspace\n"
            "Super + Shift + 1–9 / 0    Move and follow\n"
            "Super + Ctrl + Shift + 1–9 / 0    Send without following\n\n"
            "Super + Alt + T   Desktop designs\n"
            "Super + F1        Full guide\n\nClick for all shortcuts and bar controls.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--waybar", action="store_true")
    parser.add_argument("--text", action="store_true")
    args = parser.parse_args()
    if args.waybar:
        print(json.dumps({"text": "󰘥", "tooltip": tooltip()}, ensure_ascii=False))
        return
    if args.text:
        print(guide(), end="")
        return
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "help.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return  # Don't open a second guide on repeated clicks.
        path = STATE / "hyprland-guide.txt"
        path.write_text(guide())
        subprocess.run(["zenity", "--text-info", "--title=Hyprland Guide",
                        "--filename=" + str(path), "--font=Monospace 11",
                        "--width=960", "--height=720"], check=False)


if __name__ == "__main__":
    main()
