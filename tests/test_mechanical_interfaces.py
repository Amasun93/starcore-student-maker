import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class StudentMechanicalInterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (ROOT / "assets" / "mechanical_profiles.json").read_text(encoding="utf-8")
        )
        cls.profiles = {item["id"]: item for item in cls.data["profiles"]}
        cls.scad = (ROOT / "assets" / "starcore_module_interfaces.scad").read_text(
            encoding="utf-8"
        )

    def test_classroom_subset_has_sourced_rigid_modules(self):
        self.assertEqual(len(self.data["source_hashes"]["starcore-gallery-v3-dxf"]), 64)
        self.assertEqual(
            set(self.profiles),
            {"IDMC-0001", "IDMD-0002", "IDMD-0021", "IDMS-0008", "IDMS-0009", "IDMM-0007"},
        )
        for item in self.profiles.values():
            self.assertEqual(item["mounting"]["count"], 4)
            self.assertTrue(item["source_ids"])

    def test_oled_and_ultrasonic_have_four_hole_panel_contract(self):
        for module_id in ("IDMD-0021", "IDMS-0009"):
            item = self.profiles[module_id]
            self.assertEqual(item["default_mount_surface"], "lid")
            self.assertEqual(item["mounting"]["pattern_x"], 45)
            self.assertEqual(item["mounting"]["pattern_y"], 20)
            self.assertFalse(item["physical_fit_verified"])
        self.assertIn("four_mount_holes(45,20", self.scad)

    def test_dxf_verified_function_geometry_is_bundled(self):
        self.assertIn("mp3_idmd_0002_panel_cutout", self.scad)
        self.assertIn("speaker_diameter=23", self.scad)
        self.assertIn("window_width=37", self.scad)
        self.assertIn("window_height=25", self.scad)
        self.assertIn("probe_diameter=15.8", self.scad)
        self.assertIn("probe_center_spacing=25.525", self.scad)
        self.assertIn("dht11_idms_0008_panel_cutout", self.scad)

    def test_unprofiled_flexible_and_motion_parts_are_disclosed(self):
        names = {item["name"] for item in self.data["unprofiled_classroom_parts"]}
        self.assertIn("三线 WS2812 灯带", names)
        self.assertIn("普通三线 PWM 舵机", names)


if __name__ == "__main__":
    unittest.main()
