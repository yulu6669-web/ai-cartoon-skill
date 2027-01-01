#!/usr/bin/env python3
"""弱/轻量路线检查：直接镜头级首尾帧链，不要求分大段。"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SHOT_RE = re.compile(r"^###\s*(?:大段|镜头组|镜头)\s*([A-Za-z0-9_-]+)\s*[（(]\s*(\d+(?:\.\d+)?)\s*秒\s*[）)]\s*$", re.M)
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
    ap.add_argument("--segments", "--shots", "--groups", dest="shots", type=int, default=None, help="用户确认的大段总数（强/弱都只问大段；小段不计）")
    ap.add_argument("--fixed-seconds", type=float, default=None, help="每个大段固定秒数")
    ap.add_argument("--min-seconds", type=float, default=None, help="每个大段最低秒数")
    ap.add_argument("--max-seconds", type=float, default=None, help="每个大段最高秒数")
    ap.add_argument("--target-seconds", type=float, default=None, help="目标约多少秒（弱默认约9秒）")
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
        print("错误：没有找到“### 大段 01（9秒）”或旧“### 镜头组 01（9秒）”卡。弱路线也按大段，只在内部写小段。")
        return 1
    if args.shots is not None and len(sh) != args.shots:
        errors.append(f"全片有 {len(sh)} 个镜头/小段，不满足用户确认的 {args.shots} 个。")
    if "关键帧参考图" not in text:
        errors.append("缺少“关键帧参考图”表；首尾帧图像模型需要参考图。")

    previous_last_end = ""
    for i, (shot_id, sdur, shot) in enumerate(sh):
        stitle = f"大段 {shot_id}"
        if sdur < 4 or sdur > 15:
            errors.append(f"{stitle}：时长 {sdur:g} 秒不在弱路线大段4–15秒范围。")
        if args.fixed_seconds is not None and abs(sdur - args.fixed_seconds) > 0.01:
            errors.append(f"{stitle}：时长 {sdur:g} 秒不满足固定 {args.fixed_seconds:g} 秒。")
        if args.min_seconds is not None and sdur < args.min_seconds:
            errors.append(f"{stitle}：时长 {sdur:g} 秒低于最低 {args.min_seconds:g} 秒。")
        if args.max_seconds is not None and sdur > args.max_seconds:
            errors.append(f"{stitle}：时长 {sdur:g} 秒超过最高 {args.max_seconds:g} 秒。")
        if args.target_seconds is not None and abs(sdur - args.target_seconds) > max(3.0, args.target_seconds * 0.25):
            warnings.append(f"{stitle}：时长 {sdur:g} 秒离目标约 {args.target_seconds:g} 秒较远；确认是否符合用户“约”的要求。")
        ranges_for_warn = TIME_RE.findall(shot)
        if len(ranges_for_warn) > 1 and "中间关键帧" not in shot:
            warnings.append(f"{stitle}：大段内 {len(ranges_for_warn)} 个小段但只有首/尾关键帧；弱模型多镜容易换脸/大小漂。建议拆大段、补每小段关键帧，或改强模型。")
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
        if "本镜出镜" not in shot and "本组出镜" not in shot and "本大段出镜" not in shot and "本段出镜" not in shot:
            errors.append(f"{stitle}：缺少“本大段出镜/本组出镜”登记；首尾帧不能把全部参考图当合照。")
        if "本镜画外" not in shot and "本组画外" not in shot and "本大段画外" not in shot and "本段画外" not in shot:
            errors.append(f"{stitle}：缺少“本大段画外/本组画外/后续复用”；不在本帧但后面要用的资产必须记录。")
        if "【连续性锁】" not in shot:
            errors.append(f"{stitle}：缺少【连续性锁】；轴线/左右/手/光/伤势必须锁。")
        if "【上镜尾帧】" not in shot:
            errors.append(f"{stitle}：缺少【上镜尾帧】；不能只写“承接上镜”。")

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
    print("结构检查通过。弱/轻量路线：大段首尾帧链，内部小段可多镜头；大段数/秒数已核；身份/遮挡仍需看成片。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
