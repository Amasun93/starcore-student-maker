import unittest
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class WiringOutputContractTest(unittest.TestCase):
    def test_programming_reply_uses_two_required_code_blocks_without_html(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        output = (ROOT / "references" / "student-output.md").read_text(encoding="utf-8")
        language = (ROOT / "references" / "student-language-and-page.md").read_text(encoding="utf-8")
        agent = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")

        for content in (skill, output, language):
            self.assertIn("两个代码块", content)
            self.assertNotIn("接线操作.html", content)
        self.assertIn("第一个", output)
        self.assertIn("第二个", output)
        self.assertNotIn("接线网页", agent)
        self.assertFalse((ROOT / "assets" / "student_wiring_guide.html").exists())

    def test_i2c_modules_use_signal_board_ports_by_default(self):
        board = (ROOT / "references" / "board-and-mindplus.md").read_text(encoding="utf-8")
        modules = (ROOT / "references" / "classroom-modules.md").read_text(encoding="utf-8")
        patterns = (ROOT / "references" / "code-patterns.md").read_text(encoding="utf-8")

        for content in (board, modules):
            self.assertIn("6 个", content)
            self.assertIn("3.3V", content)
            self.assertIn("5V", content)
            self.assertRegex(content, r"任意一个|任意空闲")
        self.assertNotIn("外接 IDMD-0021 OLED 仍接 SCL=P19、SDA=P20", board)
        self.assertNotIn("| SCL | P19 |", modules)
        self.assertIn("信号板", patterns)

    def test_first_block_includes_mindplus_extension_setup(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        output = (ROOT / "references" / "student-output.md").read_text(encoding="utf-8")
        for content in (skill, output):
            self.assertIn("Mind+ 扩展准备", content)
            self.assertIn("缺少扩展库", content)
        self.assertIn("第一行必须是“先拔掉 USB 和外部电源”", skill)

    def test_filtered_dependency_catalog_covers_student_modules(self):
        catalog = json.loads(
            (ROOT / "assets" / "mindplus_extension_dependencies.json").read_text(
                encoding="utf-8"
            )
        )
        headers = catalog["headers"]
        self.assertEqual(headers["DFRobot_URM10.h"]["extension_id"], "sen0001")
        self.assertEqual(headers["DFRobot_DHT.h"]["extension_id"], "dhtTHSensor")
        self.assertEqual(headers["DFRobot_Servo.h"]["extension_id"], "steer")
        self.assertEqual(headers["DFRobot_SerialMp3.h"]["extension_id"], "serialMp3")


if __name__ == "__main__":
    unittest.main()
