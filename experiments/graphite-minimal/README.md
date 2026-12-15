# Graphite Minimal

Started 2026-11-16 on experiment/graphite-minimal, based on Copper c6143ef.
The existing isolated worktree path remains ~/projects/wm-charcoal-copper so
installed service and startup paths keep working. Home's bare-repo worktree
stays on main. Copper's published branch is preserved.

## Design

- One continuous, opaque slate strip, 30px high instead of three 38px glass pills.
- Compact numbered workspaces with an underline for the active workspace.
- Wider app-title area without mixed application artwork; music in the center.
- Right: audio, network, Bluetooth, notifications, Boring, controls drawer, clock.
- Hover the ellipsis for designs, wallpaper, idle inhibitor, CPU/RAM/temperature,
  updates, power profile, application tray and session power action.
- Existing consistent icon font, fixed numeric widths and long-track scrolling.
- Ice/slate accents shared with Kitty, SwayNC and focused-window borders.
- Window corners 4px instead of 8px; full opacity, no blur/shadows/animations.
  Existing tiling gaps and border widths are retained to preserve window geometry.
- Existing wallpaper rotation continues every ten minutes, with fixed Graphite
  accents. The wallpaper button changes the image without recolouring Graphite.
- Animated idle saver remains available. Boring uses existing dim/display-off.

No new packages, fonts, daemons, extensions or downloaded assets. CPU/RAM guard
retains the same 95%/90% pressure policy and recovery hysteresis.

## Controls and persistence

Waybar is now supervised independently of theme restoration. See startup-fix.md
for startup retries, journal logs, validation and rollback.

Both designs have a help icon (hover for shortcuts, click for a full guide) and
Super+F1. See help-guide.md for content maintenance, validation and cleanup.

Use the existing Super+Alt+T design selector, or:

    python3 ~/projects/wm-charcoal-copper/scripts/desktop-design.py graphite
    python3 ~/projects/wm-charcoal-copper/scripts/desktop-design.py copper
    python3 ~/projects/wm-charcoal-copper/scripts/desktop-design.py wallpaper

Graphite appears as its own profile. Login restores the last visual design;
Boring mode is reset off at login. The resource guard may enable it later under
sustained load, and manual Boring still remains available during a session.
Runtime visual-design stores the last visual layout independently of Boring's
flag, so manual and automatic Boring retain the Graphite bar and return to the
correct compositor settings. Automatic recovery uses mode-restore.json as before.

waybar.jsonc includes the accepted Copper config for actions/state indicators,
overriding only layout and selected modules; Waybar recursively merges objects.
The profile's CSS is rendered to the existing watched state/waybar.css file.
Colour/CSS updates retain the bar process. Changing layout restarts only Waybar.

Graphite reserves 38px (30px bar plus 8px top inset); Copper reserves 46px.
Graphite uses margin-top=-30 to compensate for its reserved work area, keeping
bar geometry x=12,y=8,w=1896,h=30. Switching designs adjusts the work area to
match their respective bar heights. Restarting or hiding a bar within the same
design does not change window geometry. Boring retains the last visual design's
reservation, so pressure-mode toggles do not move windows.

## Validation

Python/config parsing passed. Live compositor reported rounding=4 and blur=false;
Waybar loaded its 30px layout with no config/style errors. Check subsequent
hyprctl configerrors after each reload. Round-trip tests cover Copper/Graphite
layout changes and automatic Boring entry/restoration without stressing CPU/RAM.
Check real hover-drawer interaction, music scrolling and appearance during use.

## Cleanup and rollback

Select Copper or Wallpaper Colours through the switcher. This restores the
original bar, rounded windows and visual effects; it does not close applications.
No packages need removal. Preserve the shared worktree path while installed
services/startup hooks reference it.

Pre-activation live Lua and design/palette state are under:
~/.local/state/charcoal-copper/graphite-before/
Compare for subsequent changes before restoring any backup. If retiring Graphite
entirely, select another profile first, then remove its registry entry, template
and config, plus its conditional handling in the shared scripts/Lua. Never
remove the whole worktree while Copper's services still reference shared scripts.
Do not overwrite unrelated home changes or check out branches in the home worktree.
