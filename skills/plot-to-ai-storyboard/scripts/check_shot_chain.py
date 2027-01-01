#!/usr/bin/env python3
"""弱/轻量路线检查：直接镜头级首尾帧链，不要求分大段。"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SHOT_RE = re.compile(r"^###\s*镜头\s*([A-Za-z0-9_-]+)\s*[（(]\s*(\d+(?:\.\d+)?)\s*秒\s*[）)]\s*$", re.M)
TIME_RE = re.compile(r"\[\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒\s*\]")


def shots(block: str):
    starts = list(SHOT_RE.finditer(block))
    out = []
    for i, m in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(block)
        out.append((m.group(1), float(m.group(2)), block[m.start():end]))
    return out


def field(block: str, name: str) -> str:
    m = re.search(rf"(?m)^\s*-\s*{re.escape(name)}\s*[：:]\s*(.+)$", block)
    return m.group(1).strip() if m else ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--shots", type=int, default=None, help="用户确认的镜头/小段总数")
    args = ap.parse_args()
    path = args.file
    if not path.is_file():
        print(f"找不到文件：{path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    sh = shots(text)
    errors: list[str] = []
    warnings: list[str] = []

    if not sh:
        print("错误：没有找到“### 镜头 01（5秒）”卡。弱路线直接按镜头，不用先分大段。")
        return 1
    if args.shots is not None and len(sh) != args.shots:
        errors.append(f"全片有 {len(sh)} 个镜头/小段，不满足用户确认的 {args.shots} 个。")
    if "关键帧参考图" not in text:
        errors.append("缺少“关键帧参考图”表；首尾帧图像模型需要参考图。")

    previous_last_end = ""
    for i, (shot_id, sdur, shot) in enumerate(sh):
        stitle = f"镜头 {shot_id}"
        if sdur < 4 or sdur > 8:
            errors.append(f"{stitle}：时长 {sdur:g} 秒不在弱路线4–8秒范围。")
        first = field(shot, "首帧文件")
        last = field(shot, "尾帧文件")
        if not first or not last:
            errors.append(f"{stitle}：缺少首帧文件/尾帧文件。")
        for name in ("首帧画面提示词", "尾帧画面提示词"):
            if name not in shot:
                errors.append(f"{stitle}：缺少{name}；弱路线要先生成首尾帧。")
        vcount = len(re.findall(r"视频提示词", shot))
        if vcount != 1:
            errors.append(f"{stitle}：必须有且只有一条视频提示词（有 {vcount} 条）。")
        if "【首帧】" not in shot or "【尾帧】" not in shot:
            errors.append(f"{stitle}：视频提示词缺少【首帧】/【尾帧】。")
        if "本镜出镜" not in shot:
            errors.append(f"{stitle}：缺少“本镜出镜”登记；首尾帧不能把全部参考图当合照。")
        if "本镜画外" not in shot:
            errors.append(f"{stitle}：缺少“本镜画外/后续复用”；不在本帧但后面要用的资产必须记录。")
        if "【连续性锁】" not in shot:
            errors.append(f"{stitle}：缺少【连续性锁】；轴线/左右/手/光/伤势必须锁。")
        if "【上镜尾帧】" not in shot:
            errors.append(f"{stitle}：缺少【上镜尾帧】；不能只写“承接上镜”。")
        ranges = TIME_RE.findall(shot)
        if len(ranges) > 1:
            errors.append(f"{stitle}：一个镜头里出现 {len(ranges)} 段时间块；弱路线单镜头不得再有内部切镜。")

        if i > 0:
            prev_end = previous_last_end
            if "承接" not in shot:
                errors.append(f"{stitle}：缺少承接上一镜/尾帧的字段。")
            if first and prev_end and first != prev_end and prev_end not in shot:
                errors.append(f"{stitle}：首帧未接上一镜尾帧，也没有把上一镜尾帧作为参考（{prev_end}）。")
        elif not previous_last_end:
            if "上段尾帧" not in shot:
                warnings.append(f"{stitle}：第一镜建议写上段尾帧：无。")
        previous_last_end = last or previous_last_end

    for e in errors:
        print("错误：" + e)
    for w in warnings:
        print("提示：" + w)
    if errors:
        print(f"检查未通过：{len(errors)} 个错误。")
        return 1
    print("结构检查通过。弱/轻量路线：直接镜头首尾帧链，不要求大段；身份/遮挡仍需看成片。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
