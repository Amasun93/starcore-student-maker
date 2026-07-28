import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "classroom_software.ps1"


def version_tuple(text: str):
    values = [int(value) for value in re.findall(r"\d+", text or "")[:4]]
    return tuple((values + [0, 0, 0, 0])[:4]) if values else None


@unittest.skipUnless(sys.platform == "win32", "Windows PowerShell integration test")
class ClassroomSoftwareRuntimeTest(unittest.TestCase):
    def test_reported_version_is_not_older_than_display_name(self):
        environment = os.environ.copy()
        windows_modules = r"C:\Windows\System32\WindowsPowerShell\v1.0\Modules"
        environment["PSModulePath"] = windows_modules + ";" + environment.get("PSModulePath", "")
        completed = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(SCRIPT),
                "-Action",
                "check",
            ],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8-sig",
            timeout=30,
            env=environment,
        )
        payload = json.loads(completed.stdout)
        for product in payload["products"]:
            if not product["installed"]:
                continue
            display_version = version_tuple(product.get("display_name"))
            reported_version = version_tuple(product.get("version"))
            if display_version and reported_version:
                self.assertGreaterEqual(
                    reported_version,
                    display_version,
                    f'{product["product"]} reported an older executable version than its install entry',
                )


if __name__ == "__main__":
    unittest.main()
