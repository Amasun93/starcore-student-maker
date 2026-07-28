import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "classroom_software.ps1"


class WindowsPowerShellCompatibilityTest(unittest.TestCase):
    def test_script_has_utf8_bom_for_windows_powershell_51(self):
        self.assertTrue(
            SCRIPT.read_bytes().startswith(b"\xef\xbb\xbf"),
            "classroom_software.ps1 must be UTF-8 with BOM for Chinese literals in powershell.exe 5.1",
        )


if __name__ == "__main__":
    unittest.main()
