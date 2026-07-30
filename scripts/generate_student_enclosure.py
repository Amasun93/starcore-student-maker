#!/usr/bin/env python3
"""Materialize the verified student OpenSCAD template from JSON parameters."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "assets" / "starcore_student_enclosure.scad"

ALLOWED_PARAMETERS = {
    "part",
    "outer_width", "outer_depth", "base_height", "wall",
    "floor_thickness", "corner_radius", "lid_thickness",
    "lid_lip_height", "lid_lip_wall", "fit_clearance_per_side",
    "opening_clearance_per_side", "module_mount_hole_mode",
    "m3_self_tap_pilot_diameter", "m3_free_clearance_diameter",
    "custom_mount_hole_diameter", "module_lid_through_diameter",
    "starcore_mount", "starcore_x",
    "starcore_y", "starcore_rotation", "project_name", "text_mode",
    "text_x", "text_y", "text_rotation", "text_size", "text_depth",
    "text_font", "case_fasteners", "case_fastener_inset_x",
    "case_fastener_inset_y", "case_post_outer_diameter",
    "case_post_pilot_diameter", "case_lid_through_diameter",
    "case_screw_head_diameter", "case_screw_head_depth",
}
for index in range(1, 5):
    ALLOWED_PARAMETERS.update(
        {
            f"module{index}_type", f"module{index}_mount_surface",
            f"module{index}_x", f"module{index}_y",
            f"module{index}_rotation", f"module{index}_pitch_x",
            f"module{index}_pitch_y", f"module{index}_width",
            f"module{index}_depth", f"opening{index}_type",
            f"opening{index}_x", f"opening{index}_y",
            f"opening{index}_rotation", f"opening{index}_width",
            f"opening{index}_depth", f"opening{index}_clearance_per_side",
        }
    )
for index in range(1, 3):
    ALLOWED_PARAMETERS.update(
        {
            f"side_opening{index}_face", f"side_opening{index}_position",
            f"side_opening{index}_z", f"side_opening{index}_width",
            f"side_opening{index}_height",
            f"side_opening{index}_clearance_per_side",
        }
    )

REQUIRED_SIGNATURES = (
    'starcore_fastener_status = "UNVERIFIED_WITH_BLUE_LOCATOR"',
    "function rects_overlap",
    'part == "tolerance_coupon"',
    "starcore_locator_preview",
)


def scad_literal(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    raise TypeError(f"不支持的参数类型：{type(value).__name__}")


def read_config(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("配置文件顶层必须是 JSON 对象")
    unknown = sorted(set(data) - ALLOWED_PARAMETERS)
    if unknown:
        raise ValueError("不允许修改的参数：" + ", ".join(unknown))
    return data


def materialize(config: dict[str, Any]) -> str:
    source = TEMPLATE.read_text(encoding="utf-8")
    for key, value in config.items():
        pattern = re.compile(
            rf"(?m)^{re.escape(key)}\s*=\s*.*?;\s*(?://[^\n]*)?$"
        )
        source, count = pattern.subn(
            f"{key} = {scad_literal(value)};", source, count=1
        )
        if count != 1:
            raise ValueError(f"模板中没有唯一参数：{key}")
    missing = [signature for signature in REQUIRED_SIGNATURES if signature not in source]
    if missing:
        raise ValueError("模板签名缺失：" + ", ".join(missing))
    return source


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        source = materialize(read_config(args.config))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(source, encoding="utf-8")
        result = {
            "ok": True,
            "output": str(args.output.resolve()),
            "required_signatures": list(REQUIRED_SIGNATURES),
            "next": "OpenSCAD F5 preview; reject ERROR: Assertion or empty top level",
        }
    except Exception as exc:
        result = {"ok": False, "error": str(exc)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
