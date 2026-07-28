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
        self.assertIn('display.printLine("你好")', oled)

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

    def test_official_wiki_scope_does_not_override_local_mindplus_evidence(self):
        self.assertIn("https://wiki.dfrobot.com.cn/_SKU_DFR0608_掌控板", PATTERNS)
        self.assertIn("https://wiki.dfrobot.com.cn/_SKU_DFR0486_Gravity_I2C_OLED-2864显示屏", PATTERNS)
        self.assertRegex(PATTERNS, r"通用[^\n]*U8g2")
        self.assertRegex(PATTERNS, r"Mind\+ V1\.8\.1 RC3\.0[^\n]*(优先|基线|为准)")


if __name__ == "__main__":
    unittest.main()
