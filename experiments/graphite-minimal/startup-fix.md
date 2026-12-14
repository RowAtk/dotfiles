# Managed Waybar startup

2026-12-13: Waybar was absent after session startup, and its old log contained
no entry for the new session. Manually restoring the saved design succeeded.
The original exception was not captured, so its exact cause is unconfirmed.
Previously, wallpaper/theme/timer commands ran before Waybar; any error could
prevent reaching the bar launch, and no supervisor retried it.

## Current startup

Hyprland imports its Wayland/session variables and restarts the user unit
charcoal-desktop-restore.service. That unit first starts charcoal-waybar.service,
then restores the selected desktop design. Restore failures are logged and
retried every 5 seconds, limited to six attempts per three minutes.

The bar's launcher reads waybar-launch.json under the existing state directory.
Without that plan it selects the saved visual layout and existing CSS. Without
CSS it renders a default Copper/Graphite palette from local templates, with no
wallpaper IPC, Matugen or network dependency. The launcher execs Waybar, leaving
no resident Python wrapper. Waybar restarts on failure after two seconds, with
a ten-attempt/minute crash-loop limit. Both units stop with graphical-session.

Units are static, deliberately started by the Lua session hook after importing
the environment rather than enabled before Wayland is available. Both live
home Lua and the tracked experiment Lua contain the same hook.

Profile changes save an atomic launch plan and use systemd to start/restart the
bar. Same-layout palette changes retain the bar process. A one-time migration
stops the former unmanaged bar before starting the managed one, preventing
duplicates. Logs now go to the journal instead of the old state/waybar.log.

Long-lived apps and profile/theme actions launched from the Copper/Graphite bar
run in separate transient user scopes. This keeps settings dialogs, update
terminals, the design chooser and wallpaper children outside the bar's cleanup
group. Stopping/restarting the bar cleans up its own module workers.

## Validation

Three regression tests passed: missing CSS bootstraps Graphite without IPC;
corrupt launch plan falls back; saved snapshot loads without palette generation.
Both systemd units verified, and live startup restore completed successfully.
Simulating a Waybar SIGKILL produced one automatic restart and exactly one live
bar, with unchanged tiled geometry and empty hyprctl configerrors. No logout or
reboot forced. Confirm the next actual login; errors are now retained for review.

## Inspection and cleanup

    systemctl --user status charcoal-waybar.service charcoal-desktop-restore.service
    journalctl --user -b -u charcoal-waybar.service -u charcoal-desktop-restore.service

No packages installed. To revert, first restore the old direct design command
in both Lua startup hooks and the old Popen bar handling from commit 7e15654.
Then stop both new units, remove their files and desktop-waybar.py, and run
systemctl --user daemon-reload. Restart the chosen design only after the old
launcher is restored. Keep unrelated services, packages and home changes.
