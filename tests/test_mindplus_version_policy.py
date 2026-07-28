import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MindPlusVersionPolicyTest(unittest.TestCase):
    def test_classroom_default_is_v181_rc30(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        board = (ROOT / "references" / "board-and-mindplus.md").read_text(encoding="utf-8")
        setup = (ROOT / "references" / "software-setup.md").read_text(encoding="utf-8")
        script = (ROOT / "scripts" / "classroom_software.ps1").read_text(encoding="utf-8-sig")

        for content in (skill, board, setup):
            self.assertIn("V1.8.1 RC3.0", content)
        self.assertIn('BaselineVersion = "1.8.1"', script)
        self.assertIn('RecommendedVersion = "V1.8.1 RC3.0"', script)
        self.assertNotIn("MindPlus_Setup_2.0.6", setup)

    def test_oled_rules_use_the_classroom_version(self):
        patterns = (ROOT / "references" / "code-patterns.md").read_text(encoding="utf-8")
        self.assertIn("Mind+ V1.8.1 RC3.0", patterns)
        self.assertNotRegex(patterns, r"Mind\+ 2\.0\.6[^\n]*(课堂|基线|优先|为准)")


if __name__ == "__main__":
    unittest.main()
