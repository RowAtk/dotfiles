# Boring at login and screensaver dismissal

2026-12-14: login now restores a visual design, even if the previous session
ended in manual or automatic Boring. Startup chooses a valid selected visual
design, then visual-design, then mode-restore.json's design, then Copper. An
explicit choice of Boring during a session still works. The load guard remains
enabled and can trigger Boring normally after login.

## Immediate saver exit

Logs showed saver starts followed by resume/stop about one second later,
repeating every five minutes. Dependencies loaded correctly and the saver
window reported inhibitingIdle=false. Changing the surface to a Kitty panel
did not solve it, so that exploratory change was reverted.

The running Hyprland commit is 11cbc6c577b84ffb1edf4df3fc5b6128c3ae6947.
Its input/IdleInhibitor.cpp calls idle->setInhibit(false) on a recheck even when
the state was already false. protocols/IdleNotify.cpp unconditionally updates
inhibit-aware notifications on that call, which resets an idled notification
and emits resumed. Window startup can trigger the recheck. This explains the
observed false-resume behavior without any active inhibitor.

Fix: keep the existing 300-second activation listener inhibitor-aware, without
its on-resume action. A separate 300-second listener uses ignore_inhibit=true
and on-timeout=true to arm real-input resume handling. It alone runs the wake/
dismiss helper, including after DPMS-off. This uses ext-idle-notify's input-only
notifications, unaffected by inhibitor rechecks. Actual activation and the
900-second screen-off listener still respect inhibitors. No startup grace period
or global disabling of inhibitors. The compositor can still re-arm its normal
inhibit-aware screen-off timer during a recheck; its exact physical-off timing
was not forced in testing.

Short idle comparison reproduced false resumes with both ordinary fullscreen
and layer-shell windows. With separate real-input dismissal, the saver stayed
running through those false resumes. A real-input notification also triggered
the stop action in the test log. Normal 300/900-second configuration restored.

## Empty workspace

The saver now selects an unused ordinary workspace from 9000–9999 and switches
there before creating Kitty. It does not use a special/scratchpad workspace.
On exit or service SIGTERM it terminates only its own child and restores the
original workspace if the saver workspace is still active. If the user has
deliberately moved elsewhere, cleanup leaves that choice alone. A lock prevents
overlapping previews/idle launches from competing over workspace restoration.

Live verification confirmed the saver was alone on a previously unused workspace,
with existing window sizes, positions and workspace membership unchanged. Stop
returned to the original workspace. Regression checks cover occupied-workspace
avoidance and respecting deliberate workspace changes, plus startup defaults.

No packages or new services added. Live hypridle config and tracked config are
kept together. Prior live idle config backup:
~/.local/state/charcoal-copper/hypridle-before-input-resume.conf.
Rollback by reviewing/reverting this change in the shared scripts and idle config,
then restarting hypridle.service. No need to remove dependencies or touch apps.
