import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "mindplus18_bridge", ROOT / "scripts" / "mindplus18_bridge.py"
)
bridge = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(bridge)


class MindPlus18BridgeTests(unittest.TestCase):
    def test_real_mindplus18_installation_is_detected(self):
        root = bridge.discover_mindplus_root()
        if root is None:
            self.skipTest("Mind+ V1.8.1 is not installed on this machine")
        result = bridge.doctor_result(bridge.make_context())
        self.assertTrue(result["ready_for_compile"], result)
        self.assertEqual(result["backend"], "mindplus-1.8-arduino-builder")
        self.assertTrue(result["checks"]["mpython_header"])
        self.assertTrue(result["checks"]["esptool"])

    def test_project_names_are_sanitized(self):
        self.assertEqual(bridge._safe_project_name("你好 / demo!*"), "demo")
        self.assertEqual(bridge._safe_project_name(""), "starcore-project")

    def test_compile_failure_is_structured_for_workbuddy_retry(self):
        execution = {
            "stdout": "demo.ino:8:3: error: 'abc' was not declared in this scope",
            "stderr": "",
            "returncode": 1,
        }
        result = bridge.summarize_compile_failure(execution)
        self.assertEqual(result["error_type"], "cpp_syntax_or_name_error")
        self.assertTrue(result["error_lines"])
        self.assertTrue(result["suggestions"])

    def test_missing_header_is_classified(self):
        result = bridge.summarize_compile_failure(
            {
                "stdout": "fatal error: DFRobot_DHT.h: No such file or directory",
                "stderr": "",
                "returncode": 1,
            }
        )
        self.assertEqual(result["error_type"], "missing_header")

    def test_bluetooth_and_stale_ports_are_rejected(self):
        fake_ports = [
            {
                "address": "COM5",
                "device_name": r"\Device\BthModem1",
                "transport": "bluetooth",
                "is_bluetooth": True,
                "eligible_for_upload": False,
            },
            {
                "address": "COM10",
                "device_name": r"\Device\Serial2",
                "transport": "wired_or_unknown",
                "is_bluetooth": False,
                "eligible_for_upload": True,
            },
        ]
        with mock.patch.object(bridge, "_registry_ports", return_value=fake_ports):
            self.assertEqual(bridge._resolve_upload_port("COM5")[2], "bluetooth_port_rejected")
            self.assertEqual(
                bridge._resolve_upload_port("COM9")[2],
                "upload_port_not_currently_enumerated",
            )
            self.assertEqual(bridge._resolve_upload_port("COM10")[0], "COM10")

    def test_upload_requires_matching_second_confirmation(self):
        fake_scan = {
            "action": "ports",
            "success": True,
            "ports": [],
            "eligible_ports": ["COM10"],
            "excluded_bluetooth_ports": [],
            "recommended_port": "COM10",
            "hardware_pending": False,
        }
        with mock.patch.object(bridge, "ports_result", return_value=fake_scan):
            result = bridge.upload_result(
                bridge.make_context(),
                build_dir=tempfile.gettempdir(),
                sketch_name="demo",
                port="COM10",
                confirm_upload_to="COM9",
            )
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "upload_confirmation_port_mismatch")
        self.assertFalse(result["upload_executed"])

    def test_json_request_doctor_contract(self):
        result = bridge.execute_request({"action": "doctor"})
        self.assertEqual(result["bridge"], "starcore-mindplus18")
        self.assertEqual(result["schema_version"], 1)
        self.assertIn("ready_for_compile", result)


if __name__ == "__main__":
    unittest.main()
