#!/usr/bin/env python3
"""Safe updater for the public Starcore student Skill release package."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tempfile
import time
from typing import Any, Optional
from urllib.parse import urlparse
from urllib.request import Request, urlopen
import zipfile


REPOSITORY = "Amasun93/starcore-student-maker"
RELEASE_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
MAX_DOWNLOAD_BYTES = 20 * 1024 * 1024
MAX_EXTRACTED_BYTES = 40 * 1024 * 1024
ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT / "assets" / "version.json"


def _version_tuple(value: str) -> tuple[int, int, int]:
    match = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", str(value).strip())
    if not match:
        raise ValueError(f"invalid_semver: {value}")
    return tuple(int(part) for part in match.groups())


def current_version(skill_dir: Path = ROOT) -> str:
    path = skill_dir / "assets" / "version.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("repository") != REPOSITORY:
        raise ValueError("unexpected_update_repository")
    _version_tuple(data["version"])
    return data["version"]


def _read_json_url(url: str, timeout: int = 15) -> dict[str, Any]:
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "starcore-student-updater/1",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urlopen(request, timeout=timeout) as response:
        if int(response.headers.get("Content-Length", 0) or 0) > 2_000_000:
            raise ValueError("release_metadata_too_large")
        return json.loads(response.read(2_000_001).decode("utf-8"))


def latest_release() -> dict[str, Any]:
    data = _read_json_url(RELEASE_API)
    tag = data.get("tag_name", "")
    version = tag[1:] if tag.startswith("v") else tag
    _version_tuple(version)
    expected_zip = f"starcore-student-maker-v{version}.zip"
    expected_hash = expected_zip + ".sha256"
    assets = {item.get("name"): item for item in data.get("assets", [])}
    if expected_zip not in assets or expected_hash not in assets:
        raise ValueError("release_assets_missing")
    return {
        "version": version,
        "tag": tag,
        "html_url": data.get("html_url"),
        "zip_name": expected_zip,
        "zip_url": assets[expected_zip]["browser_download_url"],
        "sha256_url": assets[expected_hash]["browser_download_url"],
    }


def check_update(skill_dir: Path = ROOT) -> dict[str, Any]:
    current = current_version(skill_dir)
    latest = latest_release()
    available = _version_tuple(latest["version"]) > _version_tuple(current)
    return {
        "action": "check-update",
        "success": True,
        "repository": REPOSITORY,
        "current_version": current,
        "latest_version": latest["version"],
        "update_available": available,
        "release": latest,
    }


def _download(url: str, destination: Path, timeout: int = 30) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in {
        "github.com", "objects.githubusercontent.com",
    }:
        raise ValueError("untrusted_download_host")
    request = Request(url, headers={"User-Agent": "starcore-student-updater/1"})
    with urlopen(request, timeout=timeout) as response, destination.open("wb") as output:
        declared = int(response.headers.get("Content-Length", 0) or 0)
        if declared > MAX_DOWNLOAD_BYTES:
            raise ValueError("update_download_too_large")
        total = 0
        while True:
            chunk = response.read(1024 * 256)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_DOWNLOAD_BYTES:
                raise ValueError("update_download_too_large")
            output.write(chunk)


def _safe_extract(archive: Path, destination: Path) -> None:
    total = 0
    with zipfile.ZipFile(archive) as package:
        for item in package.infolist():
            if "\\" in item.filename or ":" in item.filename or "\x00" in item.filename:
                raise ValueError("unsafe_archive_path")
            relative = PurePosixPath(item.filename)
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("unsafe_archive_path")
            unix_mode = item.external_attr >> 16
            if stat.S_ISLNK(unix_mode):
                raise ValueError("archive_symlink_rejected")
            total += item.file_size
            if total > MAX_EXTRACTED_BYTES:
                raise ValueError("update_archive_too_large")
        package.extractall(destination)


def _package_root(extracted: Path) -> Path:
    if (extracted / "SKILL.md").is_file():
        return extracted
    candidates = [path for path in extracted.iterdir() if path.is_dir()]
    if len(candidates) == 1 and (candidates[0] / "SKILL.md").is_file():
        return candidates[0]
    raise ValueError("skill_root_not_found_in_update")


def _validate_package(package_root: Path, expected_version: str) -> None:
    skill_text = (package_root / "SKILL.md").read_text(encoding="utf-8")
    if not re.search(r"(?m)^name:\s*starcore-student-maker\s*$", skill_text):
        raise ValueError("unexpected_skill_name")
    packaged = current_version(package_root)
    if packaged != expected_version:
        raise ValueError("release_version_mismatch")
    required = [
        package_root / "scripts" / "mindplus18_bridge.py",
        package_root / "scripts" / "workbuddy_mcp_server.py",
        package_root / "scripts" / "starcore_updater.py",
    ]
    if not all(path.is_file() for path in required):
        raise ValueError("required_bridge_files_missing")


def _backup_target(skill_dir: Path, version: str) -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", tempfile.gettempdir()))
    backup_dir = base / "StarCoreBridge" / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    archive = backup_dir / f"starcore-student-maker-v{version}-{int(time.time())}.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as output:
        for path in skill_dir.rglob("*"):
            if not path.is_file() or ".git" in path.parts:
                continue
            output.write(path, path.relative_to(skill_dir).as_posix())
    return archive


def _overlay(package_root: Path, skill_dir: Path) -> int:
    count = 0
    for source in package_root.rglob("*"):
        if not source.is_file():
            continue
        relative = source.relative_to(package_root)
        target = skill_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(target.name + ".starcore-update.tmp")
        shutil.copy2(source, temporary)
        os.replace(temporary, target)
        count += 1
    return count


def apply_update(skill_dir: Path = ROOT) -> dict[str, Any]:
    status = check_update(skill_dir)
    if not status["update_available"]:
        return {**status, "action": "apply-update", "updated": False}
    if (skill_dir / ".git").exists() and os.environ.get("STARCORE_ALLOW_GIT_UPDATE") != "1":
        return {
            **status,
            "action": "apply-update",
            "success": False,
            "updated": False,
            "error": "git_worktree_update_refused",
        }
    release = status["release"]
    with tempfile.TemporaryDirectory(prefix="starcore-update-") as temp_name:
        temp = Path(temp_name)
        package_zip = temp / release["zip_name"]
        checksum_file = temp / (release["zip_name"] + ".sha256")
        _download(release["zip_url"], package_zip)
        _download(release["sha256_url"], checksum_file)
        expected = checksum_file.read_text(encoding="utf-8").strip().split()[0].lower()
        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError("invalid_release_checksum")
        actual = hashlib.sha256(package_zip.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError("release_checksum_mismatch")
        extracted = temp / "extracted"
        extracted.mkdir()
        _safe_extract(package_zip, extracted)
        package_root = _package_root(extracted)
        _validate_package(package_root, release["version"])
        backup = _backup_target(skill_dir, status["current_version"])
        updated_files = _overlay(package_root, skill_dir)
    return {
        **status,
        "action": "apply-update",
        "success": True,
        "updated": True,
        "backup": str(backup),
        "updated_files": updated_files,
        "restart_required": True,
    }


def execute_request(request: dict[str, Any]) -> dict[str, Any]:
    action = request.get("action")
    skill_dir = Path(request.get("skill_dir", ROOT)).expanduser().resolve()
    if action == "check-update":
        return check_update(skill_dir)
    if action == "apply-update":
        return apply_update(skill_dir)
    raise ValueError("action_must_be_check-update_or_apply-update")


def main() -> int:
    parser = argparse.ArgumentParser(description="Starcore student Skill updater")
    parser.add_argument("--request-json", required=True, help="JSON object or '-' for stdin")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.request_json == "-" else args.request_json
        result = execute_request(json.loads(raw))
    except Exception as exc:
        result = {
            "success": False,
            "error": "update_failed",
            "detail": f"{type(exc).__name__}: {exc}",
        }
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("success") else 1


if __name__ == "__main__":
    raise SystemExit(main())
