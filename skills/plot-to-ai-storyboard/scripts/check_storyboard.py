#!/usr/bin/env python3
"""检查中文 15 秒分镜稿的基础格式。只做结构检查，不替代人工穿帮审查。"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SHOT_RE = re.compile(r"^分镜头\s*[\w-]+?\s*（\s*15\s*秒\s*）\s*$")
TIME_TAGS = ["[0-4秒]", "[4-8秒]", "[8-12秒]", "[12-15秒]"]
REQUIRED = ["角色标签映射：", "衔接前置指令：", "场景：", "视频提示词："]


def shot_blocks(text: str) -> list[tuple[str, str]]:
    lines = text.splitlines()
    starts: list[int] = [i for i, line in enumerate(lines) if SHOT_RE.match(line.strip())]
    result: list[tuple[str, str]] = []
    for n, start in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(lines)
        result.append((lines[start].strip(), "\n".join(lines[start:end])))
    return result


def mapping_roles(block: str) -> set[str]:
    line = next((l for l in block.splitlines() if l.startswith("角色标签映射：")), "")
    if not line:
        return set()
    raw = line.split("：", 1)[1]
    roles: set[str] = set()
    for piece in re.split(r"[；、]", raw):
        piece = piece.strip()
        if not piece:
            continue
        name = piece.split("（", 1)[0].strip()
        if name:
            roles.add(name)
    return roles


def check(path: Path, require_frames: bool, require_purpose: bool) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []
    shots = shot_blocks(text)
    if not shots:
        return ["没有找到“分镜头X-X（15秒）”标题。"], []

    for title, block in shots:
        for tag in TIME_TAGS:
            count = block.count(tag)
            if count != 1:
                errors.append(f"{title}：时间段 {tag} 出现 {count} 次，应为 1 次。")
        for field in REQUIRED:
            if field not in block:
                errors.append(f"{title}：缺少字段“{field}”。")
        mapping_line = next((l for l in block.splitlines() if l.startswith("角色标签映射：")), "")
        if mapping_line and not mapping_line.split("：", 1)[1].strip():
            errors.append(f"{title}：角色标签映射为空。")
        roles = mapping_roles(block)
        for speaker in re.findall(r"台词（([^）]+)）", block):
            if speaker not in roles:
                errors.append(f"{title}：说话人“{speaker}”不在角色标签映射中。")
        if require_frames:
            for label in ("首帧", "尾帧"):
                if label not in block:
                    errors.append(f"{title}：缺少“{label}”锁定。")
        if "镜头目的：" not in block:
            if require_purpose:
                errors.append(f"{title}：缺少“镜头目的：”。")
            else:
                warnings.append(f"{title}：没有“镜头目的：”，建议补一句。")

    if text.count('"') > 0:
        errors.append(f"文件含英文双引号 {text.count(chr(34))} 处；中文台词应使用中文引号。")
    if any("背景音乐" not in l for l in text.splitlines() if "音乐" in l):
        warnings.append("文件出现“音乐”，确认是需要音乐还是仅写“无背景音乐”。")

    scenes = [l.split("：", 1)[1] for l in text.splitlines() if l.startswith("场景：")]
    if scenes:
        warnings.append(f"共 {len(set(scenes))} 种场景文案；请确认同场景文案逐字一致。")
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--require-frames", action="store_true", help="要求每镜含“首帧”和“尾帧”")
    parser.add_argument("--require-purpose", action="store_true", help="要求每镜含“镜头目的：”")
    args = parser.parse_args()
    if not args.file.is_file():
        print(f"找不到文件：{args.file}", file=sys.stderr)
        return 2
    errors, warnings = check(args.file, args.require_frames, args.require_purpose)
    for w in warnings:
        print("提示：" + w)
    for e in errors:
        print("错误：" + e)
    if errors:
        print(f"检查未通过：{len(errors)} 个错误。")
        return 1
    print("结构检查通过。人物左右、状态连续和穿帮仍需人工检查。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
