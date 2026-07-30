#!/usr/bin/env python3
"""Mind+ V1.8.1 RC3.0 compile/upload bridge for the Starcore board.

The module uses only Python's standard library and prints one JSON document for
each CLI request.  It is also imported by the local WorkBuddy MCP server.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import locale
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from typing import Any, Optional


BRIDGE_NAME = "starcore-mindplus18"
SCHEMA_VERSION = 1
DEFAULT_FQBN = (
    "dfrobot:mpython:mpython:"
    "FlashMode=dio,FlashFreq=80,UploadSpeed=1500000,DebugLevel=none"
)
DEFAULT_UPLOAD_BAUD = 1_500_000
PATH_OVERRIDE_ENV = "STARCORE_ALLOW_TOOL_PATH_OVERRIDE"
TRUSTED_BOARD_FILE_ENV = "STARCORE_TRUSTED_BOARD_FILE"
ROOT = Path(__file__).resolve().parents[1]


def _override_allowed() -> bool:
    return os.environ.get(PATH_OVERRIDE_ENV, "").strip().lower() in {
        "1", "true", "yes", "on"
    }


def _decode(data: bytes) -> str:
    for encoding in dict.fromkeys(
        ["utf-8", locale.getpreferredencoding(False), "gb18030", "mbcs"]
    ):
        try:
            return data.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", errors="replace")


def _run(command: list[str], timeout: int = 600) -> dict[str, Any]:
    started = time.monotonic()
    try:
        process = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
            timeout=timeout,
        )
        return {
            "command": command,
            "returncode": process.returncode,
            "stdout": _decode(process.stdout).strip(),
            "stderr": _decode(process.stderr).strip(),
            "duration_seconds": round(time.monotonic() - started, 3),
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "command": command,
            "returncode": None,
            "stdout": _decode(exc.stdout or b"").strip(),
            "stderr": _decode(exc.stderr or b"").strip(),
            "duration_seconds": round(time.monotonic() - started, 3),
            "timed_out": True,
        }
    except OSError as exc:
        return {
            "command": command,
            "returncode": None,
            "stdout": "",
            "stderr": str(exc),
            "duration_seconds": round(time.monotonic() - started, 3),
            "launch_error": True,
        }


def discover_mindplus_root(explicit: Optional[str] = None) -> Optional[Path]:
    if explicit and not _override_allowed():
        raise ValueError(
            f"explicit_tool_path_override_disabled: set {PATH_OVERRIDE_ENV}=1 "
            "only in a teacher-controlled shell"
        )
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    if os.environ.get("MINDPLUS18_ROOT"):
        candidates.append(Path(os.environ["MINDPLUS18_ROOT"]).expanduser())
    candidates.extend([Path(r"E:\Mind+"), Path(r"C:\Mind+"), Path(r"D:\Mind+")])
    for drive in "FGHIJKLMNOPQRSTUVWXYZ":
        candidates.append(Path(f"{drive}:\\Mind+"))
    for candidate in candidates:
        builder = candidate / "Arduino" / "arduino-builder" / "arduino-builder.exe"
        if builder.is_file():
            return candidate.resolve()
    return None


def make_context(explicit_root: Optional[str] = None) -> dict[str, Any]:
    root = discover_mindplus_root(explicit_root)
    arduino = root / "Arduino" if root else None
    hardware = arduino / "hardware" if arduino else None
    platform = hardware / "dfrobot" / "mpython" if hardware else None
    return {
        "mindplus_root": root,
        "arduino": arduino,
        "builder": arduino / "arduino-builder" / "arduino-builder.exe" if arduino else None,
        "hardware": hardware,
        "tools": hardware / "tools" if hardware else None,
        "libraries": arduino / "libraries" if arduino else None,
        "platform": platform,
        "esptool": hardware / "tools" / "mpython" / "esptool.exe" if hardware else None,
        "fqbn": DEFAULT_FQBN,
    }


def _registry_ports() -> list[dict[str, Any]]:
    if os.name != "nt":
        return []
    try:
        import winreg

        ports: list[dict[str, Any]] = []
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DEVICEMAP\SERIALCOMM"
        ) as key:
            index = 0
            while True:
                try:
                    device, value, _ = winreg.EnumValue(key, index)
                except OSError:
                    break
                index += 1
                port = str(value).upper()
                lowered = device.lower()
                bluetooth = "bth" in lowered or "bluetooth" in lowered
                ports.append(
                    {
                        "address": port,
                        "device_name": device,
                        "transport": "bluetooth" if bluetooth else "wired_or_unknown",
                        "is_bluetooth": bluetooth,
                        "eligible_for_upload": bool(port) and not bluetooth,
                    }
                )
        return sorted(ports, key=lambda item: item["address"])
    except OSError:
        return []


def ports_result() -> dict[str, Any]:
    by_address: dict[str, dict[str, Any]] = {}
    for item in _registry_ports():
        address = item["address"]
        previous = by_address.get(address)
        if previous is None or (
            previous["is_bluetooth"] and not item["is_bluetooth"]
        ):
            by_address[address] = item
    ports = sorted(by_address.values(), key=lambda item: item["address"])
    eligible = [item["address"] for item in ports if item["eligible_for_upload"]]
    return {
        "action": "ports",
        "success": True,
        "ports": ports,
        "eligible_ports": eligible,
        "excluded_bluetooth_ports": [
            item["address"] for item in ports if item["is_bluetooth"]
        ],
        "recommended_port": eligible[0] if len(eligible) == 1 else None,
        "hardware_pending": not eligible,
    }


def doctor_result(context: dict[str, Any]) -> dict[str, Any]:
    checks = {
        "mindplus_root": bool(context.get("mindplus_root")),
        "builder": bool(context.get("builder") and context["builder"].is_file()),
        "hardware": bool(context.get("hardware") and context["hardware"].is_dir()),
        "libraries": bool(context.get("libraries") and context["libraries"].is_dir()),
        "mpython_header": bool(
            context.get("libraries")
            and (context["libraries"] / "MPython" / "MPython.h").is_file()
        ),
        "esptool": bool(context.get("esptool") and context["esptool"].is_file()),
    }
    ports = ports_result()
    ready = all(checks.values())
    return {
        "action": "doctor",
        "success": ready,
        "ready_for_compile": ready,
        "ready_for_upload": ready and bool(ports["eligible_ports"]),
        "hardware_pending": not bool(ports["eligible_ports"]),
        "backend": "mindplus-1.8-arduino-builder",
        "fqbn": context["fqbn"],
        "paths": {
            key: str(context[key]) if context.get(key) else None
            for key in ("mindplus_root", "builder", "platform", "esptool")
        },
        "checks": checks,
        "ports": ports,
    }


def _safe_project_name(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "-", value.strip()).strip("-")
    if not cleaned:
        cleaned = "starcore-project"
    return cleaned[:48]


def _prepare_code(code: str, project_name: str) -> Path:
    if not isinstance(code, str) or not code.strip():
        raise ValueError("code_required")
    safe_name = _safe_project_name(project_name)
    digest = hashlib.sha256(code.encode("utf-8")).hexdigest()[:12]
    sketch_dir = (
        Path(tempfile.gettempdir())
        / "starcore-workbuddy-sketches"
        / f"{safe_name}-{digest}"
    )
    sketch_dir.mkdir(parents=True, exist_ok=True)
    source = sketch_dir / f"{sketch_dir.name}.ino"
    source.write_text(code, encoding="utf-8")
    return sketch_dir


def _validate_sketch(value: str) -> tuple[Optional[Path], Optional[str]]:
    path = Path(value).expanduser().resolve()
    sketch_dir = path.parent if path.is_file() and path.suffix.lower() == ".ino" else path
    if not sketch_dir.is_dir():
        return None, "sketch_path_not_found"
    expected = sketch_dir / f"{sketch_dir.name}.ino"
    if not expected.is_file():
        return None, f"arduino_sketch_missing: expected {expected.name}"
    return sketch_dir, None


def _dependency_catalog() -> dict[str, Any]:
    candidates = [
        ROOT / "assets" / "hardware" / "mindplus_extension_dependencies.json",
        ROOT / "assets" / "mindplus_extension_dependencies.json",
    ]
    for path in candidates:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
    return {"headers": {}, "board_bundled_headers": []}


def _included_headers(sketch_dir: Path) -> list[str]:
    pattern = re.compile(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', re.MULTILINE)
    headers: set[str] = set()
    for suffix in ("*.ino", "*.h", "*.cpp"):
        for source in sketch_dir.glob(suffix):
            headers.update(
                pattern.findall(source.read_text(encoding="utf-8", errors="replace"))
            )
    return sorted(headers)


def _header_installed(libraries: Optional[Path], header: str) -> bool:
    if not libraries or not libraries.is_dir():
        return False
    return any(libraries.glob(f"*/{header}")) or any(libraries.glob(f"*/src/{header}"))


def dependency_preflight(sketch_dir: Path, libraries: Optional[Path]) -> dict[str, Any]:
    catalog = _dependency_catalog()
    mapping = catalog.get("headers", {})
    bundled = set(catalog.get("board_bundled_headers", []))
    includes = _included_headers(sketch_dir)
    known = [header for header in includes if header in mapping]
    missing = [
        header for header in known
        if header not in bundled and not _header_installed(libraries, header)
    ]
    names: list[str] = []
    ids: list[str] = []
    for header in missing:
        item = mapping.get(header, {})
        names.extend(item.get("ui_names", []))
        if item.get("ui_name"):
            names.append(item["ui_name"])
        ids.extend(item.get("extension_ids", []))
        if item.get("extension_id"):
            ids.append(item["extension_id"])
    return {
        "ready": not missing,
        "includes": includes,
        "missing_headers": missing,
        "missing_extensions": list(dict.fromkeys(ids)),
        "missing_ui_names": list(dict.fromkeys(names)),
    }


def summarize_compile_failure(execution: dict[str, Any]) -> dict[str, Any]:
    raw = "\n".join(
        item for item in (execution.get("stdout", ""), execution.get("stderr", "")) if item
    )
    error_lines = [
        line.strip() for line in raw.splitlines()
        if re.search(r"(?i)(fatal error|error:|undefined reference|multiple definition)", line)
    ][:20]
    missing_match = re.search(r"fatal error:\s*([^:\r\n]+):\s*No such file", raw)
    if missing_match:
        error_type = "missing_header"
        suggestions = ["在 Mind+ 上传模式的扩展页面添加缺失模块扩展后重试。"]
    elif "undefined reference" in raw:
        error_type = "linker_error"
        suggestions = ["检查是否混用了另一套显示屏或模块库，并清理旧项目缓存后重试。"]
    elif re.search(r"(?i)expected .+ before|was not declared in this scope", raw):
        error_type = "cpp_syntax_or_name_error"
        suggestions = ["根据首条编译错误修正代码，后续错误通常会随之消失。"]
    elif execution.get("timed_out"):
        error_type = "compile_timeout"
        suggestions = ["关闭占用编译目录的程序并重试；仍超时时检查安全软件。"]
    else:
        error_type = "compile_failed"
        suggestions = ["把 error_lines 和 diagnostic_excerpt 交回 WorkBuddy 修改代码。"]
    return {
        "error_type": error_type,
        "error_lines": error_lines,
        "diagnostic_excerpt": raw[-12_000:],
        "suggestions": suggestions,
    }


def _build_dir(sketch_dir: Path) -> Path:
    digest = hashlib.sha256(str(sketch_dir).encode("utf-8")).hexdigest()[:12]
    return Path(tempfile.gettempdir()) / "starcore-mindplus18-builds" / digest


def compile_result(
    context: dict[str, Any], *, sketch: Optional[str] = None,
    code: Optional[str] = None, project_name: str = "starcore-project",
    timeout: int = 600,
) -> dict[str, Any]:
    doctor = doctor_result(context)
    if not doctor["ready_for_compile"]:
        return {"action": "compile", "success": False, "error": "mindplus18_not_ready", "doctor": doctor}
    try:
        if code is not None:
            sketch_dir = _prepare_code(code, project_name)
        elif sketch:
            sketch_dir, error = _validate_sketch(sketch)
            if error or not sketch_dir:
                return {"action": "compile", "success": False, "error": error}
        else:
            return {"action": "compile", "success": False, "error": "sketch_or_code_required"}
    except (OSError, ValueError) as exc:
        return {"action": "compile", "success": False, "error": str(exc)}

    build_dir = _build_dir(sketch_dir)
    build_dir.mkdir(parents=True, exist_ok=True)
    command = [
        str(context["builder"]), "-compile", "-logger=machine",
        "-hardware", str(context["hardware"]),
        "-tools", str(context["tools"]),
        "-built-in-libraries", str(context["libraries"]),
        "-libraries", str(context["libraries"]),
        f"-fqbn={context['fqbn']}", "-ide-version=10819",
        "-build-path", str(build_dir), str(sketch_dir / f"{sketch_dir.name}.ino"),
    ]
    preflight = dependency_preflight(sketch_dir, context.get("libraries"))
    execution = _run(command, timeout=timeout)
    binaries = sorted(str(path) for path in build_dir.glob("*.bin"))
    success = execution.get("returncode") == 0 and bool(binaries)
    result = {
        "action": "compile",
        "success": success,
        "backend": "mindplus-1.8-arduino-builder",
        "sketch": str(sketch_dir),
        "build_dir": str(build_dir),
        "binaries": binaries,
        "dependency_preflight": preflight,
        "execution": execution,
    }
    if not success:
        result["error"] = "compile_failed"
        result["diagnostics"] = summarize_compile_failure(execution)
    return result


def _resolve_upload_port(
    requested: Optional[str], *, allow_multiple: bool = False,
) -> tuple[Optional[str], dict[str, Any], Optional[str]]:
    scan = ports_result()
    eligible = {item.upper(): item for item in scan["eligible_ports"]}
    bluetooth = {item.upper() for item in scan["excluded_bluetooth_ports"]}
    if not requested:
        if not eligible:
            return None, scan, "no_wired_upload_port_found"
        if len(eligible) > 1:
            return None, scan, "multiple_wired_ports_require_selection"
        return next(iter(eligible.values())), scan, None
    normalized = requested.strip().upper()
    if normalized in bluetooth:
        return None, scan, "bluetooth_port_rejected"
    if normalized not in eligible:
        return None, scan, "upload_port_not_currently_enumerated"
    if len(eligible) > 1 and not allow_multiple:
        return None, scan, "multiple_wired_ports_require_selection"
    return eligible[normalized], scan, None


def _trusted_board_path() -> Path:
    override = os.environ.get(TRUSTED_BOARD_FILE_ENV)
    if override:
        return Path(override).expanduser().resolve()
    local_app_data = os.environ.get("LOCALAPPDATA")
    root = Path(local_app_data) if local_app_data else Path.home() / "AppData" / "Local"
    return root / "StarCoreBridge" / "trusted_board.json"


def _read_trusted_board() -> Optional[dict[str, Any]]:
    try:
        data = json.loads(_trusted_board_path().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict) or not data.get("mac") or not data.get("port"):
        return None
    return data


def _write_trusted_board(identity: dict[str, Any]) -> bool:
    path = _trusted_board_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "board": "esp32-starcore",
        "port": str(identity["port"]).upper(),
        "mac": str(identity["mac"]).lower(),
        "verified_at": int(time.time()),
    }
    temporary: Optional[str] = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", delete=False, dir=path.parent,
            prefix="trusted-board-", suffix=".json.tmp",
        ) as output:
            json.dump(payload, output, ensure_ascii=False, indent=2)
            output.write("\n")
            temporary = output.name
        os.replace(temporary, path)
        return True
    except OSError:
        if temporary:
            try:
                Path(temporary).unlink(missing_ok=True)
            except OSError:
                pass
        return False


def identify_esp32_board(
    context: dict[str, Any], port: str, timeout: int = 30,
) -> dict[str, Any]:
    esptool = context.get("esptool")
    if not esptool or not Path(esptool).is_file():
        return {
            "success": False,
            "error": "esptool_not_found",
            "port": port,
        }
    execution = _run(
        [
            str(esptool), "--chip", "esp32", "--port", str(port),
            "--baud", "115200", "chip_id",
        ],
        timeout=timeout,
    )
    raw = "\n".join(
        item for item in (execution.get("stdout", ""), execution.get("stderr", ""))
        if item
    )
    mac_match = re.search(
        r"(?i)\bMAC:\s*([0-9a-f]{2}(?::[0-9a-f]{2}){5})\b", raw
    )
    if execution.get("returncode") != 0:
        return {
            "success": False,
            "error": "board_identity_probe_failed",
            "port": port,
            "execution": execution,
        }
    if "esp32" not in raw.lower() or not mac_match:
        return {
            "success": False,
            "error": "connected_device_not_verified_as_esp32",
            "port": port,
            "execution": execution,
        }
    return {
        "success": True,
        "board": "esp32-starcore",
        "chip": "ESP32",
        "port": str(port).upper(),
        "mac": mac_match.group(1).lower(),
        "execution": execution,
    }


def upload_result(
    context: dict[str, Any], *, build_dir: str, sketch_name: str,
    port: Optional[str] = None, confirm_upload_to: Optional[str] = None,
    confirm_board_change: bool = False,
    baud: int = DEFAULT_UPLOAD_BAUD, timeout: int = 180,
) -> dict[str, Any]:
    selected, scan, error = _resolve_upload_port(
        port, allow_multiple=bool(confirm_board_change)
    )
    if error:
        return {"action": "upload", "success": False, "error": error, "upload_executed": False, "port_scan": scan}
    if confirm_upload_to and confirm_upload_to.strip().upper() != str(selected).upper():
        return {"action": "upload", "success": False, "error": "upload_confirmation_port_mismatch", "upload_executed": False, "port": selected}
    if not (115_200 <= int(baud) <= 1_500_000):
        return {"action": "upload", "success": False, "error": "unsafe_upload_baud", "upload_executed": False}

    build = Path(build_dir).resolve()
    project = _safe_project_name(sketch_name)
    candidates = list(build.glob("*.ino.bin"))
    app_bin = candidates[0] if len(candidates) == 1 else build / f"{project}.ino.bin"
    partition_bin = build / app_bin.name.replace(".bin", ".partitions.bin")
    platform = context["platform"]
    files = {
        "boot_app0": platform / "tools" / "partitions" / "boot_app0.bin",
        "bootloader": platform / "tools" / "sdk" / "bin" / "bootloader_dio_80m.bin",
        "application": app_bin,
        "partitions": partition_bin,
    }
    missing = [name for name, path in files.items() if not path.is_file()]
    if missing:
        return {"action": "upload", "success": False, "error": "compiled_binary_not_found", "missing": missing, "upload_executed": False}

    identity = identify_esp32_board(context, str(selected))
    if not identity.get("success"):
        return {
            "action": "upload", "success": False,
            "error": identity.get("error", "board_identity_probe_failed"),
            "upload_executed": False, "port": selected,
            "board_identity": identity,
        }
    trusted = _read_trusted_board()
    changed_fields: list[str] = []
    if trusted:
        if str(trusted.get("port", "")).upper() != str(selected).upper():
            changed_fields.append("port")
        if str(trusted.get("mac", "")).lower() != str(identity["mac"]).lower():
            changed_fields.append("board_identity")
    if changed_fields and not confirm_board_change:
        return {
            "action": "upload", "success": False,
            "error": "board_change_confirmation_required",
            "upload_executed": False, "port": selected,
            "changed_fields": changed_fields,
            "previous_board": trusted,
            "current_board": {
                key: identity[key] for key in ("board", "chip", "port", "mac")
            },
            "retry_with": {"port": selected, "confirm_board_change": True},
        }
    if not trusted:
        trust_status = "first_board_registered"
    elif changed_fields:
        trust_status = "board_change_confirmed"
    else:
        trust_status = "trusted_board_matched"
    trust_state_saved = _write_trusted_board(identity)
    if (not trusted or changed_fields) and not trust_state_saved:
        return {
            "action": "upload", "success": False,
            "error": "trusted_board_state_write_failed",
            "upload_executed": False, "port": selected,
            "board_identity": {
                key: identity[key] for key in ("board", "chip", "port", "mac")
            },
        }

    command = [
        str(context["esptool"]), "--chip", "esp32", "--port", str(selected),
        "--baud", str(int(baud)), "--before", "default_reset", "--after", "hard_reset",
        "write_flash", "-z", "--flash_mode", "dio", "--flash_freq", "80m",
        "--flash_size", "detect",
        "0xe000", str(files["boot_app0"]),
        "0x1000", str(files["bootloader"]),
        "0x10000", str(files["application"]),
        "0x8000", str(files["partitions"]),
    ]
    execution = _run(command, timeout=timeout)
    success = execution.get("returncode") == 0 and "Hash of data verified" in execution.get("stdout", "")
    return {
        "action": "upload",
        "success": success,
        "upload_executed": True,
        "firmware_written": success,
        "hardware_runtime_verified": False,
        "port": selected,
        "port_auto_selected": port is None,
        "board_identity": {
            key: identity[key] for key in ("board", "chip", "port", "mac")
        },
        "trust_status": trust_status,
        "trust_state_saved": trust_state_saved,
        "baud": int(baud),
        "application_sha256": hashlib.sha256(app_bin.read_bytes()).hexdigest(),
        "execution": execution,
        "note": "上传成功只证明固件写入；项目效果仍需观察传感器和输出模块。",
    }


def compile_upload_result(context: dict[str, Any], request: dict[str, Any]) -> dict[str, Any]:
    compiled = compile_result(
        context,
        sketch=request.get("sketch"),
        code=request.get("code"),
        project_name=request.get("project_name", "starcore-project"),
        timeout=int(request.get("timeout", 600)),
    )
    if not compiled.get("success"):
        return {"action": "compile-upload", "success": False, "stage": "compile", "compile": compiled, "upload": None}
    uploaded = upload_result(
        context,
        build_dir=compiled["build_dir"],
        sketch_name=Path(compiled["sketch"]).name,
        port=request.get("port"),
        confirm_upload_to=request.get("confirm_upload_to"),
        confirm_board_change=bool(request.get("confirm_board_change", False)),
        baud=int(request.get("baud", DEFAULT_UPLOAD_BAUD)),
        timeout=int(request.get("upload_timeout", 180)),
    )
    return {
        "action": "compile-upload",
        "success": bool(uploaded.get("success")),
        "stage": "complete" if uploaded.get("success") else "upload",
        "compile": compiled,
        "upload": uploaded,
    }


def execute_request(request: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(request, dict):
        raise ValueError("request_must_be_object")
    context = make_context(request.get("mindplus_root"))
    action = request.get("action")
    if action == "doctor":
        result = doctor_result(context)
    elif action == "ports":
        result = ports_result()
    elif action == "compile":
        result = compile_result(
            context, sketch=request.get("sketch"), code=request.get("code"),
            project_name=request.get("project_name", "starcore-project"),
            timeout=int(request.get("timeout", 600)),
        )
    elif action == "upload":
        result = upload_result(
            context, build_dir=request["build_dir"], sketch_name=request["sketch_name"],
            port=request.get("port"), confirm_upload_to=request.get("confirm_upload_to"),
            confirm_board_change=bool(request.get("confirm_board_change", False)),
            baud=int(request.get("baud", DEFAULT_UPLOAD_BAUD)),
            timeout=int(request.get("timeout", 180)),
        )
    elif action == "compile-upload":
        result = compile_upload_result(context, request)
    else:
        raise ValueError("action_must_be_doctor_ports_compile_upload_or_compile-upload")
    result.setdefault("bridge", BRIDGE_NAME)
    result.setdefault("schema_version", SCHEMA_VERSION)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Mind+ 1.8 Starcore local bridge")
    parser.add_argument("--request-json", help="JSON object or '-' for stdin")
    args = parser.parse_args()
    try:
        if not args.request_json:
            raise ValueError("--request-json is required")
        raw = sys.stdin.read() if args.request_json == "-" else args.request_json
        result = execute_request(json.loads(raw))
    except Exception as exc:
        result = {
            "success": False,
            "error": "unexpected_bridge_error",
            "detail": f"{type(exc).__name__}: {exc}",
            "bridge": BRIDGE_NAME,
            "schema_version": SCHEMA_VERSION,
        }
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
