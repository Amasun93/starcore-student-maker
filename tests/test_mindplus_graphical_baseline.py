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


class MindPlusGraphicalBaselineTest(unittest.TestCase):
    def test_graphical_reference_records_real_display_api(self):
        reference = (ROOT / "references" / "mindplus-graphical-baseline.md").read_text(encoding="utf-8")
        for call in (
            "display.point(",
            "display.fillScreen(",
            "display.fillInLine(",
            "display.setCursorLine(",
            "display.printLine(",
            "display.line(",
            "display.rect(",
        ):
            self.assertIn(call, reference)
        self.assertIn("禁止生成 `display.drawPixel()`", reference)
        self.assertIn("禁止生成 `display.clear()`", reference)
        self.assertIn("MicroPython", reference)

    def test_dht_classroom_pattern_uses_p0_and_detects_zero_failure(self):
        dht = section("DHT11（IDMS-0008）")
        self.assertIn("const int DHT_PIN = P0;", dht)
        self.assertIn("delay(2500)", dht)
        self.assertIn(">= 5.0f", dht)
        self.assertNotIn("if (isnan", dht)
        board = (ROOT / "references" / "board-and-mindplus.md").read_text(encoding="utf-8")
        self.assertIn("DHT11 | SIG=P0", board)

    def test_oled_pattern_uses_graphical_refresh_names(self):
        oled = section("OLED 1.3 寸（IDMD-0021）")
        for call in ("display.setCursorLine(", "display.printLine(", "display.fillInLine("):
            self.assertIn(call, oled)
        self.assertNotIn("display.drawPixel(", oled)
        self.assertNotIn("display.clear()", oled)


if __name__ == "__main__":
    unittest.main()
