import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import zipfile


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import install_workbuddy_bridge as installer
import starcore_updater as updater
import workbuddy_mcp_server as mcp_server


class WorkBuddyInstallerTests(unittest.TestCase):
    def test_installer_preserves_existing_mcp_servers(self):
        with tempfile.TemporaryDirectory() as temp_name:
            config = Path(temp_name) / "mcp.json"
            config.write_text(
                json.dumps(
                    {
                        "mcpServers": {
                            "existing-local": {
                                "type": "stdio",
                                "command": "existing.exe",
                            },
                            "existing-remote": {
                                "type": "http",
                                "url": "https://example.invalid/mcp",
                            },
                        }
                    }
                ),
                encoding="utf-8",
            )
            result = installer.install(config)
            installed = json.loads(config.read_text(encoding="utf-8"))
        self.assertTrue(result["success"])
        self.assertEqual(result["preserved_other_servers"], 2)
        self.assertIn("existing-local", installed["mcpServers"])
        self.assertIn("existing-remote", installed["mcpServers"])
        starcore = installed["mcpServers"]["starcore-local-bridge"]
        self.assertEqual(starcore["type"], "stdio")
        self.assertFalse(starcore["disabled"])


class StarcoreUpdaterTests(unittest.TestCase):
    def test_version_parser_is_strict(self):
        self.assertEqual(updater._version_tuple("v1.5.0"), (1, 5, 0))
        with self.assertRaises(ValueError):
            updater._version_tuple("latest")

    def test_latest_release_requires_versioned_zip_and_checksum(self):
        release = {
            "tag_name": "v1.5.0",
            "html_url": "https://github.com/Amasun93/starcore-student-maker/releases/tag/v1.5.0",
            "assets": [
                {
                    "name": "starcore-student-maker-v1.5.0.zip",
                    "browser_download_url": "https://github.com/example.zip",
                },
                {
                    "name": "starcore-student-maker-v1.5.0.zip.sha256",
                    "browser_download_url": "https://github.com/example.sha256",
                },
            ],
        }
        with mock.patch.object(updater, "_read_json_url", return_value=release):
            result = updater.latest_release()
        self.assertEqual(result["version"], "1.5.0")

    def test_safe_extract_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as temp_name:
            temp = Path(temp_name)
            archive = temp / "bad.zip"
            with zipfile.ZipFile(archive, "w") as output:
                output.writestr("../outside.txt", "bad")
            with self.assertRaisesRegex(ValueError, "unsafe_archive_path"):
                updater._safe_extract(archive, temp / "out")

    def test_safe_extract_rejects_windows_separator(self):
        with tempfile.TemporaryDirectory() as temp_name:
            temp = Path(temp_name)
            archive = temp / "bad-windows.zip"
            with zipfile.ZipFile(archive, "w") as output:
                output.writestr("..\\outside.txt", "bad")
            with self.assertRaisesRegex(ValueError, "unsafe_archive_path"):
                updater._safe_extract(archive, temp / "out")

    def test_download_rejects_untrusted_host_before_network(self):
        with tempfile.TemporaryDirectory() as temp_name:
            with self.assertRaisesRegex(ValueError, "untrusted_download_host"):
                updater._download(
                    "https://attacker.invalid/starcore.zip",
                    Path(temp_name) / "download.zip",
                )


class WorkBuddyMcpTests(unittest.TestCase):
    def test_initialize_and_tool_list_follow_mcp_contract(self):
        startup = {"success": True, "update_available": False}
        initialized = mcp_server.handle(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2024-11-05"},
            },
            startup,
        )
        self.assertEqual(initialized["result"]["serverInfo"]["name"], "starcore-local-bridge")
        listed = mcp_server.handle(
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, startup
        )
        names = {item["name"] for item in listed["result"]["tools"]}
        self.assertIn("starcore_compile_upload", names)
        self.assertIn("starcore_apply_update", names)
        upload_tool = next(
            item for item in listed["result"]["tools"]
            if item["name"] == "starcore_compile_upload"
        )
        self.assertEqual(upload_tool["inputSchema"]["required"], ["code"])
        self.assertIn("confirm_board_change", upload_tool["inputSchema"]["properties"])
        self.assertNotIn("confirm_upload_to", upload_tool["inputSchema"]["properties"])

    def test_compile_failure_is_returned_to_workbuddy_as_tool_error(self):
        failure = {
            "success": False,
            "error": "compile_failed",
            "diagnostics": {
                "error_type": "cpp_syntax_or_name_error",
                "error_lines": ["error: demo was not declared"],
            },
        }
        with mock.patch.object(
            mcp_server.bridge, "execute_request", return_value=failure
        ):
            result = mcp_server._tool_result(
                "starcore_compile", {"code": "void setup(){ demo(); }"}
            )
        self.assertTrue(result["isError"])
        payload = json.loads(result["content"][0]["text"])
        self.assertEqual(payload["diagnostics"]["error_type"], "cpp_syntax_or_name_error")


if __name__ == "__main__":
    unittest.main()
