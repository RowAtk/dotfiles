#!/usr/bin/env python3
"""Start the saved bar without depending on wallpaper or palette services."""
import json
import os
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
STATE = Path.home() / ".local/state/charcoal-copper"


def command():
    STATE.mkdir(parents=True, exist_ok=True)
    visual = STATE / "visual-design"
    selected = STATE / "design"
    profile = visual.read_text().strip() if visual.exists() else selected.read_text().strip() if selected.exists() else "copper"
    graphite = profile == "graphite"
    config = ROOT / ("experiments/graphite-minimal/waybar.jsonc" if graphite else ".config/waybar/config.jsonc")
    style = STATE / "waybar.css"
    plan = STATE / "waybar-launch.json"
    if plan.exists():
        try:
            saved = json.loads(plan.read_text())
            candidate_config, candidate_style = Path(saved["config"]), Path(saved["style"])
            if candidate_config.is_file() and candidate_style.is_file():
                return ["waybar", "-c", str(candidate_config), "-s", str(candidate_style)]
        except (ValueError, KeyError, TypeError):
            print("Invalid saved Waybar launch plan; using the selected visual layout.", flush=True)
    if not style.is_file():
        # Bootstrap from local constants; no IPC, image generation or Matugen needed.
        from runpy import run_path
        palettes = run_path(str(ROOT / "scripts/desktop-theme.py"))
        colors = palettes["GRAPHITE" if graphite else "COPPER"].copy()
        for key in ("bg", "primary", "surface"):
            colors[key + "_rgb"] = ", ".join(str(int(colors[key][i:i+2], 16)) for i in (1, 3, 5))
        template = ROOT / ("experiments/graphite-minimal/waybar.css" if graphite else "experiments/charcoal-copper/templates/waybar.css")
        style.write_text(Template(template.read_text()).substitute(colors))
    return ["waybar", "-c", str(config), "-s", str(style)]


if __name__ == "__main__":
    args = command()
    print("Starting saved bar:", " ".join(args), flush=True)
    os.execvp(args[0], args)
