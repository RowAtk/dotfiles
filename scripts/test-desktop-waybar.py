"""Regression checks for booting the bar without wallpaper/theme services."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest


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


if __name__ == "__main__":
    unittest.main()
