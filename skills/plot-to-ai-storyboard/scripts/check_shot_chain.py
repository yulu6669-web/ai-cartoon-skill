#!/usr/bin/env python3
"""弱/轻量路线检查：15秒大段按剧情拍点拆4-8秒镜头；每镜一条首尾帧视频提示词；帧链接续。"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SEG_RE = re.compile(r"^##\s*生成大段\s*([A-Za-z0-9_-]+)\s*（[^）]*?(\d+(?:\.\d+)?)\s*秒[^）]*）\s*$", re.M)
SHOT_RE = re.compile(r"^###\s*镜头\s*([A-Za-z0-9_-]+)\s*[（(]\s*(\d+(?:\.\d+)?)\s*秒\s*[）)]\s*$", re.M)
TIME_RE = re.compile(r"\[\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒\s*\]")


def segments(text: str):
    starts = list(SEG_RE.finditer(text))
    out = []
    for i, m in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        out.append((m.group(1), float(m.group(2)), text[m.start():end]))
    return out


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
    ap.add_argument("--segments", type=int, default=None, help="全片大段总数")
    ap.add_argument("--fixed-seconds", type=float, default=None)
    ap.add_argument("--min-seconds", type=float, default=None)
    ap.add_argument("--max-seconds", type=float, default=None)
    ap.add_argument("--target-seconds", type=float, default=None)
    args = ap.parse_args()
    if not args.file.is_file():
        print(f"找不到文件：{args.file}", file=sys.stderr)
        return 2
    text = args.file.read_text(encoding="utf-8")
    segs = segments(text)
    errors: list[str] = []
    warnings: list[str] = []
    if not segs:
        print("错误：没有找到“## 生成大段 X（约N秒）”标题。")
        return 1
    if args.segments is not None and len(segs) != args.segments:
        errors.append(f"全片分成 {len(segs)} 个大段，不满足用户指定总大段数 {args.segments} 个。")
    if args.min_seconds is not None and args.max_seconds is not None and args.min_seconds > args.max_seconds:
        errors.append(f"段长设置冲突：最低 {args.min_seconds:g} 秒 > 最高 {args.max_seconds:g} 秒。")

    previous_last_end = ""
    for sid, duration, block in segs:
        title = f"生成大段 {sid}"
        if duration <= 0:
            errors.append(f"{title}：时长必须为正数。")
        if args.fixed_seconds is not None and abs(duration - args.fixed_seconds) > 0.01:
            errors.append(f"{title}：段长 {duration:g} 秒不满足固定 {args.fixed_seconds:g} 秒。")
        if args.min_seconds is not None and duration < args.min_seconds - 0.01:
            errors.append(f"{title}：段长 {duration:g} 秒少于最低 {args.min_seconds:g} 秒。")
        if args.max_seconds is not None and duration > args.max_seconds + 0.01:
            errors.append(f"{title}：段长 {duration:g} 秒超过最高 {args.max_seconds:g} 秒。")
        if args.target_seconds is not None and abs(duration - args.target_seconds) > max(3.0, args.target_seconds * 0.25):
            warnings.append(f"{title}：段长 {duration:g} 秒离目标约 {args.target_seconds:g} 秒较远。")
        if args.fixed_seconds is None and args.min_seconds is None and args.max_seconds is None and args.target_seconds is None and not (10 <= duration <= 20):
            warnings.append(f"{title}：默认约15秒，但本段 {duration:g} 秒；确认是否适合剧情/模型。")

        if "关键帧参考图" not in block:
            errors.append(f"{title}：缺少“关键帧参考图”表；首尾帧图像模型需要参考图。")
        sh = shots(block)
        if not sh:
            errors.append(f"{title}：没有“### 镜头 ...”卡；弱路线每镜单独生成。")
            continue
        total = 0.0
        for i, (shot_id, sdur, shot) in enumerate(sh):
            stitle = f"镜头 {shot_id}"
            total += sdur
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
                errors.append(f"{stitle}：缺少“本镜出镜”登记；首尾帧要按本镜可见内容生成，不能把全部参考图当合照。")
            if "本镜画外" not in shot:
                errors.append(f"{stitle}：缺少“本镜画外/后续复用”；不在本帧但后面要用的资产必须记录。")
            ranges = TIME_RE.findall(shot)
            if len(ranges) > 1:
                errors.append(f"{stitle}：一个镜头里出现 {len(ranges)} 段时间块；弱路线单镜头不得再有内部切镜。")
            if i > 0:
                prev_id, prev_dur, prev_shot = sh[i - 1]
                prev_end = field(prev_shot, "尾帧文件")
                if "承接" not in shot:
                    errors.append(f"{stitle}：缺少承接上一镜/尾帧的字段。")
                if first and prev_end and first != prev_end and prev_end not in shot:
                    errors.append(f"{stitle}：首帧未接上一镜尾帧，也没有把上一镜尾帧作为参考（{prev_end}）。")
            else:
                if previous_last_end and "上段尾帧" not in shot:
                    errors.append(f"{stitle}：同场景跨段首镜缺少“上段尾帧”；不能只写“承接上段”。")
                if previous_last_end and first and first != previous_last_end and previous_last_end not in shot:
                    carry = field(shot, "上段尾帧")
                    if "新场景" not in carry and "无" not in carry:
                        errors.append(f"{stitle}：首帧未接上段尾帧，也没有把上段尾帧作为参考（{previous_last_end}）；若换场景请写明“新场景”。")
                if not previous_last_end and "上段尾帧" not in shot:
                    warnings.append(f"{stitle}：首段首镜建议写上段尾帧：无。")
        if abs(total - duration) > 1.0:
            errors.append(f"{title}：镜头时长合计 {total:g} 秒，与大段 {duration:g} 秒相差较大。")
        if sh:
            previous_last_end = field(sh[-1][2], "尾帧文件")

    for e in errors:
        print("错误：" + e)
    for w in warnings:
        print("提示：" + w)
    if errors:
        print(f"检查未通过：{len(errors)} 个错误。")
        return 1
    print("结构检查通过。弱/轻量路线：镜头级首尾帧链；具体身份/遮挡仍需看成片。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
