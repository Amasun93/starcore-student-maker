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

    def test_ultrasonic_uses_verified_urm10_and_starcore_h_o_ports(self):
        ultrasonic = section("超声波（IDMS-0009）")
        self.assertIn("#include <DFRobot_URM10.h>", ultrasonic)
        self.assertIn("getDistanceCM(P_H, P_O)", ultrasonic)
        self.assertNotIn("unsigned long us = pulseIn", ultrasonic)
        self.assertNotIn("TRIG_PIN = P13", ultrasonic)
        self.assertNotIn("ECHO_PIN = P2", ultrasonic)

        board = (ROOT / "references" / "board-and-mindplus.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("TRIG=H、ECHO=O", board)
        self.assertIn("`P_H` / `P_O`", board)
        self.assertTrue(
            (ROOT / "tests" / "fixtures" / "ultrasonic_h_o" / "ultrasonic_h_o.ino").is_file()
        )

    def test_mp3_uses_verified_graphical_library_and_uart_pins(self):
        mp3 = section("串口 MP3（IDMD-0002）")
        self.assertIn("#include <DFRobot_SerialMp3.h>", mp3)
        self.assertIn("serialMp3.begin(&Serial1, P15, P16)", mp3)
        self.assertIn("serialMp3.playList(1)", mp3)
        self.assertNotIn("DFPlayer", mp3)
        self.assertTrue(
            (ROOT / "tests" / "fixtures" / "mindplus_graphical_mp3" / "mindplus_graphical_mp3.ino").is_file()
        )


if __name__ == "__main__":
    unittest.main()
