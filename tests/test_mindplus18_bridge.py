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

    def test_only_wired_port_is_auto_selected_without_confirmation(self):
        fake_scan = {
            "action": "ports", "success": True, "ports": [],
            "eligible_ports": ["COM10"], "excluded_bluetooth_ports": [],
            "recommended_port": "COM10", "hardware_pending": False,
        }
        with mock.patch.object(bridge, "ports_result", return_value=fake_scan):
            selected, _, error = bridge._resolve_upload_port(None)
        self.assertEqual(selected, "COM10")
        self.assertIsNone(error)

    def test_zero_or_multiple_wired_ports_require_exception_handling(self):
        no_port = {
            "action": "ports", "success": True, "ports": [],
            "eligible_ports": [], "excluded_bluetooth_ports": [],
            "recommended_port": None, "hardware_pending": True,
        }
        multiple = dict(no_port, eligible_ports=["COM9", "COM10"], hardware_pending=False)
        with mock.patch.object(bridge, "ports_result", return_value=no_port):
            self.assertEqual(
                bridge._resolve_upload_port(None)[2], "no_wired_upload_port_found"
            )
        with mock.patch.object(bridge, "ports_result", return_value=multiple):
            self.assertEqual(
                bridge._resolve_upload_port(None)[2],
                "multiple_wired_ports_require_selection",
            )
            self.assertEqual(
                bridge._resolve_upload_port("COM10", allow_multiple=True)[0], "COM10"
            )

    def test_esp32_identity_probe_extracts_mac(self):
        with tempfile.TemporaryDirectory() as temp_name:
            esptool = Path(temp_name) / "esptool.exe"
            esptool.write_bytes(b"")
            with mock.patch.object(bridge, "_run", return_value={
                "returncode": 0,
                "stdout": "Chip is ESP32D0WDQ6 (revision 3)\nMAC: aa:bb:cc:dd:ee:ff",
                "stderr": "",
            }):
                result = bridge.identify_esp32_board(
                    {"esptool": esptool}, "COM10"
                )
        self.assertTrue(result["success"])
        self.assertEqual(result["mac"], "aa:bb:cc:dd:ee:ff")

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

    def _fake_upload_tree(self, root: Path):
        build = root / "build"
        platform = root / "platform"
        build.mkdir()
        (build / "demo.ino.bin").write_bytes(b"application")
        (build / "demo.ino.partitions.bin").write_bytes(b"partitions")
        (platform / "tools" / "partitions").mkdir(parents=True)
        (platform / "tools" / "sdk" / "bin").mkdir(parents=True)
        (platform / "tools" / "partitions" / "boot_app0.bin").write_bytes(b"boot0")
        (platform / "tools" / "sdk" / "bin" / "bootloader_dio_80m.bin").write_bytes(b"boot")
        esptool = root / "esptool.exe"
        esptool.write_bytes(b"")
        return build, {"platform": platform, "esptool": esptool}

    def test_first_unique_esp32_uploads_without_confirmation_and_is_remembered(self):
        fake_scan = {
            "action": "ports", "success": True, "ports": [],
            "eligible_ports": ["COM10"], "excluded_bluetooth_ports": [],
            "recommended_port": "COM10", "hardware_pending": False,
        }
        identity = {
            "success": True, "board": "esp32-starcore", "chip": "ESP32",
            "port": "COM10", "mac": "aa:bb:cc:dd:ee:ff", "execution": {},
        }
        with tempfile.TemporaryDirectory() as temp_name:
            root = Path(temp_name)
            build, context = self._fake_upload_tree(root)
            state = root / "trusted_board.json"
            with mock.patch.dict(os.environ, {bridge.TRUSTED_BOARD_FILE_ENV: str(state)}), \
                    mock.patch.object(bridge, "ports_result", return_value=fake_scan), \
                    mock.patch.object(bridge, "identify_esp32_board", return_value=identity), \
                    mock.patch.object(bridge, "_run", return_value={
                        "returncode": 0, "stdout": "Hash of data verified", "stderr": ""
                    }):
                result = bridge.upload_result(
                    context, build_dir=str(build), sketch_name="demo"
                )
            saved = json.loads(state.read_text(encoding="utf-8"))
        self.assertTrue(result["success"])
        self.assertTrue(result["port_auto_selected"])
        self.assertEqual(result["trust_status"], "first_board_registered")
        self.assertEqual(saved["mac"], identity["mac"])

    def test_changed_board_pauses_until_exception_is_confirmed(self):
        fake_scan = {
            "action": "ports", "success": True, "ports": [],
            "eligible_ports": ["COM10"], "excluded_bluetooth_ports": [],
            "recommended_port": "COM10", "hardware_pending": False,
        }
        identity = {
            "success": True, "board": "esp32-starcore", "chip": "ESP32",
            "port": "COM10", "mac": "11:22:33:44:55:66", "execution": {},
        }
        with tempfile.TemporaryDirectory() as temp_name:
            root = Path(temp_name)
            build, context = self._fake_upload_tree(root)
            state = root / "trusted_board.json"
            state.write_text(
                json.dumps({"port": "COM9", "mac": "aa:bb:cc:dd:ee:ff"}),
                encoding="utf-8",
            )
            with mock.patch.dict(os.environ, {bridge.TRUSTED_BOARD_FILE_ENV: str(state)}), \
                    mock.patch.object(bridge, "ports_result", return_value=fake_scan), \
                    mock.patch.object(bridge, "identify_esp32_board", return_value=identity):
                result = bridge.upload_result(
                    context, build_dir=str(build), sketch_name="demo"
                )
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "board_change_confirmation_required")
        self.assertEqual(set(result["changed_fields"]), {"port", "board_identity"})
        self.assertFalse(result["upload_executed"])

    def test_first_board_is_not_uploaded_when_identity_state_cannot_be_saved(self):
        fake_scan = {
            "action": "ports", "success": True, "ports": [],
            "eligible_ports": ["COM10"], "excluded_bluetooth_ports": [],
            "recommended_port": "COM10", "hardware_pending": False,
        }
        identity = {
            "success": True, "board": "esp32-starcore", "chip": "ESP32",
            "port": "COM10", "mac": "aa:bb:cc:dd:ee:ff", "execution": {},
        }
        with tempfile.TemporaryDirectory() as temp_name:
            build, context = self._fake_upload_tree(Path(temp_name))
            with mock.patch.object(bridge, "ports_result", return_value=fake_scan), \
                    mock.patch.object(bridge, "identify_esp32_board", return_value=identity), \
                    mock.patch.object(bridge, "_read_trusted_board", return_value=None), \
                    mock.patch.object(bridge, "_write_trusted_board", return_value=False), \
                    mock.patch.object(bridge, "_run") as upload:
                result = bridge.upload_result(
                    context, build_dir=str(build), sketch_name="demo"
                )
        self.assertEqual(result["error"], "trusted_board_state_write_failed")
        self.assertFalse(result["upload_executed"])
        upload.assert_not_called()

    def test_json_request_doctor_contract(self):
        result = bridge.execute_request({"action": "doctor"})
        self.assertEqual(result["bridge"], "starcore-mindplus18")
        self.assertEqual(result["schema_version"], 1)
        self.assertIn("ready_for_compile", result)


if __name__ == "__main__":
    unittest.main()
