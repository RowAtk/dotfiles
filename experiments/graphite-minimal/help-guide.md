# Shared desktop guide

2026-11-16: Copper and Graphite both show a question-circle help icon directly
in their right-hand status row. Hover for a compact cheatsheet; click for a
scrollable guide. Super+F1 opens the same guide. The window floats centered at
960x720, so opening it does not rearrange tiled applications. Escape or closing
the window dismisses it. A nonblocking file lock avoids duplicate guide windows.

Content lives in scripts/desktop-help.py, reviewed against the actual Hyprland
Lua bindings and bar actions. Update that shared content when shortcuts change;
the guide intentionally does not list unconfigured generic Hyprland defaults.
The helper exposes --text for plain text and --waybar for JSON/Pango tooltip.
The on-click guide is rendered to state/hyprland-guide.txt under charcoal-copper.
No background guide process runs while closed. The tooltip helper runs at bar
startup and hourly; reloading bar config refreshes it after content edits.

Move/resize/floating controls are now prominent in both hover and full guides.
New repeating Super+Ctrl+arrows resize width/height in 20px steps. Existing
Super+Shift+number moves and follows; new Super+Ctrl+Shift+number sends without
following. Number 0 means workspace 10. Existing Super+Shift+V toggles floating;
Super+left/right drag moves/resizes. All bindings live in the shared Lua source.

Existing Zenity supplies the native Wayland text window. No package additions.
All documented keyboard combinations checked against hyprctl -j binds;
tooltip markup parsed successfully. Live preview confirmed floating=true,
xwayland=false,size=960x720 and was stopped after verification. Reload completed
with empty hyprctl configerrors. Both profiles share the same help module and
icon sizing; Graphite inherits its definition from Copper.

Remove custom/help from both modules-right lists to hide it. If retiring the
guide entirely, also remove the Super+F1 binding, float-desktop-guide rule and
helper script. Keep pre-existing Zenity installed. Pre-change live Lua backup:
~/.local/state/charcoal-copper/hyprland-before-guide.lua; compare for subsequent
changes before restoring. No services or system-wide settings changed.
