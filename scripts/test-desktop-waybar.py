"""Regression checks for booting the bar without wallpaper/theme services."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest import mock


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.state = Path(self.temporary.name)
        module = runpy.run_path(str(Path(__file__).with_name("desktop-waybar.py")))
        self.command = module["command"]
        self.command.__globals__["STATE"] = self.state

    def test_missing_cache_bootstraps_graphite_without_ipc(self):
        (self.state / "visual-design").write_text("graphite\n")
        args = self.command()
        self.assertIn("graphite-minimal/waybar.jsonc", args[2])
        css = (self.state / "waybar.css").read_text()
        self.assertIn("#141820", css)
        self.assertNotIn("${", css)

    def test_invalid_plan_falls_back_to_selected_layout(self):
        (self.state / "waybar-launch.json").write_text("{broken")
        (self.state / "design").write_text("copper\n")
        self.assertIn(".config/waybar/config.jsonc", self.command()[2])

    def test_saved_snapshot_does_not_require_theme_generation(self):
        config = self.state / "classic.jsonc"
        style = self.state / "classic.css"
        config.write_text("{}")
        style.write_text("* {}")
        (self.state / "waybar-launch.json").write_text(json.dumps({"config": str(config), "style": str(style)}))
        self.assertEqual(self.command(), ["waybar", "-c", str(config), "-s", str(style)])

    def restore_choice(self):
        module = runpy.run_path(str(Path(__file__).with_name("desktop-design.py")))
        choose = module["startup_design"]
        choose.__globals__["STATE"] = self.state
        return choose([{"id": name} for name in ("copper", "graphite", "wallpaper", "classic", "boring")])

    def test_login_leaves_boring_for_last_visual_design(self):
        (self.state / "design").write_text("boring\n")
        (self.state / "visual-design").write_text("graphite\n")
        self.assertEqual(self.restore_choice(), "graphite")

    def test_login_recovers_previous_design_from_older_state(self):
        (self.state / "design").write_text("boring\n")
        (self.state / "mode-restore.json").write_text('{"design":"wallpaper"}')
        self.assertEqual(self.restore_choice(), "wallpaper")

    def test_login_never_defaults_to_boring(self):
        (self.state / "design").write_text("boring\n")
        (self.state / "visual-design").write_text("boring\n")
        (self.state / "mode-restore.json").write_text("broken")
        self.assertEqual(self.restore_choice(), "copper")

    def test_login_preserves_normal_selected_design(self):
        (self.state / "design").write_text("copper\n")
        (self.state / "visual-design").write_text("graphite\n")
        self.assertEqual(self.restore_choice(), "copper")


class ScreensaverWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.module = runpy.run_path(str(Path(__file__).with_name("desktop-screensaver.py")))

    def test_does_not_reuse_occupied_workspace(self):
        choose = self.module["workspace_for_saver"]
        self.assertEqual(choose([{"id": 9000}, {"id": 9001}, {"id": 1}]), 9002)

    def test_cleanup_respects_a_deliberate_workspace_change(self):
        import sys
        with tempfile.TemporaryDirectory() as folder:
            main = self.module["main"]
            environment = main.__globals__
            environment["STATE"] = Path(folder)
            environment["FLAG"] = Path(folder) / "boring"
            environment["PYTHON"] = Path(sys.executable)
            environment["query"] = mock.Mock(side_effect=[{"id": 3}, [{"id": 3}], {"id": 42}])
            environment["focus"] = mock.Mock()
            child = mock.Mock(returncode=0)
            child.poll.return_value = 0
            with mock.patch.object(sys, "argv", ["desktop-screensaver"]), \
                 mock.patch.object(environment["subprocess"], "Popen", return_value=child), \
                 mock.patch.object(environment["signal"], "signal"):
                main()
            environment["focus"].assert_called_once_with(9000)


if __name__ == "__main__":
    unittest.main()
