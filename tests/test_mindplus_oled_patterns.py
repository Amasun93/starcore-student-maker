import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PATTERNS = (ROOT / "references" / "code-patterns.md").read_text(encoding="utf-8")


def section(title: str) -> str:
    match = re.search(
        rf"^## {re.escape(title)}\s*$([\s\S]*?)(?=^## |\Z)",
        PATTERNS,
        flags=re.MULTILINE,
    )
    if not match:
        raise AssertionError(f"missing section: {title}")
    return match.group(1)


class MindPlusOledPatternsTest(unittest.TestCase):
    def test_oled_uses_mpython_display_without_duplicate_driver_header(self):
        oled = section("OLED 1.3 寸（IDMD-0021）")
        self.assertIn("#include <MPython.h>", oled)
        self.assertNotIn("#include <DFRobot_SSD1306_I2C.h>", oled)
        self.assertNotIn("U8g2lib.h", oled)
        self.assertIn("display.begin(0x3C)", oled)
        self.assertIn('display.print("你好")', oled)

    def test_oled_documents_font_flash_and_forbids_u8g2(self):
        self.assertIn("0x400000", PATTERNS)
        self.assertIn("Noto_Sans_CJK_SC_Light16.xbf", PATTERNS)
        self.assertRegex(PATTERNS, r"禁止[^\n]*U8g2|U8g2[^\n]*禁止")
        self.assertRegex(PATTERNS, r"setChCode\(\)[^\n]*(不|不能|不会|无效|忽略)")

    def test_neopixel_uses_only_verified_mindplus_api(self):
        strip = section("三线 WS2812 灯带")
        self.assertIn("#include <MPython.h>", strip)
        self.assertNotIn("#include <DFRobot_NeoPixel.h>", strip)
        self.assertNotIn("ColorHSV", strip)
        self.assertIn("setPixelColor", strip)

    def test_linker_recovery_mentions_project_cache(self):
        self.assertIn("DFScratch", PATTERNS)
        self.assertIn("multiple definition", PATTERNS)
        self.assertIn("undefined reference", PATTERNS)


if __name__ == "__main__":
    unittest.main()
