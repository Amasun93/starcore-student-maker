#!/usr/bin/env python3
"""Dependency-free stdio MCP server for WorkBuddy Starcore development."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys
from typing import Any

import mindplus18_bridge as bridge
import starcore_updater as updater


SERVER_NAME = "starcore-local-bridge"
SERVER_VERSION = "1.5.1"
PROTOCOL_VERSION = "2024-11-05"
ROOT = Path(__file__).resolve().parents[1]


TOOLS = [
    {
        "name": "starcore_doctor",
        "description": "检测 Mind+ V1.8.1 RC3.0、星核板有线串口和本地编译上传环境。生成或上传代码前先调用。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "starcore_ports",
        "description": "列出当前串口，排除蓝牙端口，并返回可上传的有线端口。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "starcore_compile",
        "description": "把完整星核板 Arduino/C++ 代码交给 Mind+ V1.8.1 编译。失败结果包含可直接交回模型修改的结构化日志。",
        "inputSchema": {
            "type": "object",
            "required": ["code"],
            "properties": {
                "code": {"type": "string", "description": "完整 Arduino/C++ 程序"},
                "project_name": {"type": "string", "default": "student-project"},
                "timeout": {"type": "integer", "minimum": 30, "maximum": 900, "default": 600},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "starcore_compile_upload",
        "description": "编译并上传完整代码。只有一个有线 ESP32 时自动识别并直接上传，不需要端口确认；出现多个有线端口、端口变化或换板时才根据结构化错误询问，并用 confirm_board_change 重试。编译失败时根据 diagnostics 修改代码后重试。",
        "inputSchema": {
            "type": "object",
            "required": ["code"],
            "properties": {
                "code": {"type": "string"},
                "project_name": {"type": "string", "default": "student-project"},
                "port": {"type": "string", "pattern": "^COM[0-9]+$", "description": "仅在检测到多个有线端口或处理异常时指定"},
                "confirm_board_change": {"type": "boolean", "default": False, "description": "仅在学生确认端口变化、换板或多串口选择后设为 true"},
                "baud": {"type": "integer", "minimum": 115200, "maximum": 1500000, "default": 1500000},
                "timeout": {"type": "integer", "minimum": 30, "maximum": 900, "default": 600},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "starcore_check_update",
        "description": "检查已安装学生版 Skill 是否为 GitHub 官方仓库的最新 Release。每次开始星核板项目时调用一次。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "starcore_apply_update",
        "description": "从固定仓库下载最新学生版 Skill，验证版本、SHA-256、压缩包路径与 Skill 名称后更新，并保留回滚备份。",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]


def _startup_update() -> dict[str, Any]:
    if os.environ.get("STARCORE_AUTO_UPDATE", "1").strip().lower() in {"0", "false", "no", "off"}:
        return {"success": True, "auto_update": False, "reason": "disabled"}
    try:
        status = updater.check_update(ROOT)
        if status.get("update_available") and not (ROOT / ".git").exists():
            return updater.apply_update(ROOT)
        return status
    except Exception as exc:
        return {
            "success": False,
            "auto_update": True,
            "error": "startup_update_check_failed",
            "detail": f"{type(exc).__name__}: {exc}",
        }


def _tool_result(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "starcore_doctor":
        result = bridge.execute_request({"action": "doctor"})
    elif name == "starcore_ports":
        result = bridge.execute_request({"action": "ports"})
    elif name == "starcore_compile":
        result = bridge.execute_request({
            "action": "compile",
            "code": arguments.get("code"),
            "project_name": arguments.get("project_name", "student-project"),
            "timeout": arguments.get("timeout", 600),
        })
    elif name == "starcore_compile_upload":
        result = bridge.execute_request({
            "action": "compile-upload",
            "code": arguments.get("code"),
            "project_name": arguments.get("project_name", "student-project"),
            "port": arguments.get("port"),
            "confirm_board_change": arguments.get("confirm_board_change", False),
            "baud": arguments.get("baud", 1_500_000),
            "timeout": arguments.get("timeout", 600),
        })
    elif name == "starcore_check_update":
        result = updater.check_update(ROOT)
    elif name == "starcore_apply_update":
        result = updater.apply_update(ROOT)
    else:
        raise ValueError(f"unknown_tool: {name}")
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(result, ensure_ascii=False),
            }
        ],
        "isError": not bool(result.get("success")),
    }


def handle(request: dict[str, Any], startup_status: dict[str, Any]) -> dict[str, Any] | None:
    method = request.get("method")
    request_id = request.get("id")
    if method and str(method).startswith("notifications/"):
        return None
    if method == "initialize":
        requested = request.get("params", {}).get("protocolVersion")
        protocol = requested if requested in {"2024-11-05", "2025-03-26"} else PROTOCOL_VERSION
        result = {
            "protocolVersion": protocol,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            "instructions": (
                "默认板型为星核板，Mind+ 选择掌控板。先调用 starcore_check_update，"
                "再调用 starcore_doctor。编译失败时读取 diagnostics，修改完整代码后重试；"
                "只有一个有线 ESP32 时直接编译上传，不要索要端口确认；仅在多串口、"
                "端口变化或板卡身份变化时询问并用 confirm_board_change 重试。startup_update="
                + json.dumps(startup_status, ensure_ascii=False)
            ),
        }
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = request.get("params", {})
        result = _tool_result(params.get("name", ""), params.get("arguments", {}) or {})
    elif method == "ping":
        result = {}
    else:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def main() -> int:
    startup_status = _startup_update()
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle(request, startup_status)
        except Exception as exc:
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32603,
                    "message": "Internal error",
                    "data": f"{type(exc).__name__}: {exc}",
                },
            }
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
