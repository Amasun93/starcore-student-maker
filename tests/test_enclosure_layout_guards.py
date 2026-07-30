import unittest
import importlib.util
import tempfile
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_generator():
    path = ROOT / "scripts" / "generate_student_enclosure.py"
    spec = importlib.util.spec_from_file_location("generate_student_enclosure", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


generator = load_generator()


class EnclosureLayoutGuardTests(unittest.TestCase):
    def test_template_contains_board_module_collision_assertions(self):
        template = (ROOT / "assets" / "starcore_student_enclosure.scad").read_text(
            encoding="utf-8"
        )
        self.assertIn("function rects_overlap", template)
        self.assertIn("starcore overlaps module1", template)
        self.assertIn("module1 overlaps module2", template)
        self.assertIn("exceeds inner shell", template)

    def test_skill_requires_template_reuse_and_layout_check(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        modeling = (ROOT / "references" / "modeling.md").read_text(encoding="utf-8")
        for content in (skill, modeling):
            self.assertIn("布局检查", content)
            self.assertIn("重叠", content)
        self.assertIn("禁止从零重写", skill)
        self.assertIn("generate_student_enclosure.py", skill)
        self.assertIn("starcore_locator_preview", skill)
        self.assertIn("不得只交付 JSON", modeling)
        self.assertIn("ERROR: Assertion", modeling)
        self.assertIn("顶层对象", skill)

    def test_generator_changes_parameters_without_losing_template_guards(self):
        source = generator.materialize(
            {
                "outer_width": 190,
                "project_name": "ENV BOX",
                "module1_x": -55,
            }
        )
        self.assertIn("outer_width = 190;", source)
        self.assertIn('project_name = "ENV BOX";', source)
        for signature in generator.REQUIRED_SIGNATURES:
            self.assertIn(signature, source)

    def test_lid_modules_get_four_mounting_holes(self):
        template = (ROOT / "assets" / "starcore_student_enclosure.scad").read_text(
            encoding="utf-8"
        )
        self.assertIn('module1_mount_surface = "lid"', template)
        self.assertIn("module module_lid_mount_holes", template)
        self.assertIn("x=[-pitch_x/2,pitch_x/2]", template)
        self.assertIn("y=[-pitch_y/2,pitch_y/2]", template)
        self.assertIn("module_lid_through_diameter", generator.ALLOWED_PARAMETERS)
        for index in range(1, 5):
            self.assertIn(f"module{index}_mount_surface", generator.ALLOWED_PARAMETERS)

    def test_generator_rejects_mechanical_truth_override(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "config.json"
            config.write_text(
                json.dumps({"starcore_mount_pitch_x": 99}), encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "不允许修改"):
                generator.read_config(config)

    def test_example_config_is_accepted(self):
        config = generator.read_config(ROOT / "assets" / "example_enclosure_config.json")
        source = generator.materialize(config)
        self.assertIn("outer_width = 190;", source)
        self.assertIn('project_name = "STARCORE BOX";', source)


if __name__ == "__main__":
    unittest.main()
