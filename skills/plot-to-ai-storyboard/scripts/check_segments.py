#!/usr/bin/env python3
"""检查 v2 的“生成大段 → 段内分镜 → 每段一条多镜提示词”格式。

只做结构和基础对账；切镜理由、运镜/分镜是否合理、模型是否支持多镜仍需人工判断。
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

SEGMENT_RE = re.compile(
    r"^#{0,3}\s*生成大段\s*([A-Za-z0-9_-]+)\s*（\s*约?\s*(\d+(?:\.\d+)?)\s*秒\s*）\s*$"
)
TIME_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒")
PROMPT_RANGE_RE = re.compile(r"\[\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒\s*\]")


def segments(text: str) -> list[tuple[str, str, float]]:
    lines = text.splitlines()
    starts: list[tuple[int, str, float]] = []
    for i, line in enumerate(lines):
        match = SEGMENT_RE.match(line.strip())
        if match:
            starts.append((i, match.group(1), float(match.group(2))))
    result = []
    for n, (start, sid, duration) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        result.append((sid, "\n".join(lines[start:end]), duration))
    return result


def line_value(block: str, label: str) -> str:
    for line in block.splitlines():
        if line.strip().startswith(label):
            return line.split("：", 1)[1].strip() if "：" in line else ""
    return ""


def table_rows(block: str) -> list[list[str]]:
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or cells[0] in {"分镜", "---", ":---"} or set(cells[0]) <= {"-", ":"}:
            continue
        rows.append(cells)
    return rows


def prompt_text(block: str) -> str:
    lines = block.splitlines()
    starts = [i for i, line in enumerate(lines) if line.strip().startswith("视频提示词")]
    if len(starts) != 1:
        return ""
    start = starts[0]
    out = []
    first = lines[start].strip()
    if "：" in first:
        tail = first.split("：", 1)[1].strip()
        if tail:
            out.append(tail)
    for line in lines[start + 1:]:
        stripped = line.strip()
        if re.match(r"^(大段首帧锁定|大段尾帧锁定|大段首帧画面提示词|大段尾帧画面提示词|分镜图提示词|场景)：", stripped):
            break
        out.append(line)
    return "\n".join(out).strip()


def load_voice_ids(path: Path) -> set[str]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {r.get("voice_id", "").strip() for r in csv.DictReader(f) if r.get("voice_id")}


def voice_speakers(block: str) -> set[str]:
    speakers = set(re.findall(r"台词（([^）]+)）", block))
    if "旁白（画外）" in block:
        speakers.add("旁白")
    if "群声（画外）" in block:
        speakers.add("群声")
    for name in re.findall(r"画外音（([^）]+?)(?:内心)?）", block):
        speakers.add(name.strip())
    return speakers


def check_file(path: Path, require_voices: bool, voice_index: Path | None) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []
    segments_ = segments(text)
    if not segments_:
        return ["没有找到“生成大段 X（约N秒）”标题。"], []
    ids = load_voice_ids(voice_index) if voice_index else None

    for sid, block, duration in segments_:
        title = f"生成大段 {sid}"
        if duration <= 0:
            errors.append(f"{title}：时长必须为正数。")
        for label in ("大段剧情任务：", "场次/地点", "段内分镜：", "大段音色：", "大段首帧锁定：", "大段尾帧锁定："):
            if label not in block:
                errors.append(f"{title}：缺少字段“{label}”。")
        prompt_count = sum(1 for l in block.splitlines() if l.strip().startswith("视频提示词"))
        if prompt_count == 0:
            errors.append(f"{title}：缺少整段“视频提示词”。")
        elif prompt_count > 1:
            errors.append(f"{title}：有 {prompt_count} 条视频提示词；默认每大段只允许一条多镜提示词。")
        prompt = prompt_text(block)
        if not prompt:
            errors.append(f"{title}：视频提示词为空或没有唯一定位。")
        else:
            for label in ("【全局】", "【本段开头】", "【本段结束】", "【声音与音色】"):
                if label not in block:
                    errors.append(f"{title}：提示词缺少自足区块“{label}”。")
            # 段首/段尾内容必须在视频提示词里，而不是只写在策划字段里。
            for label in ("本段开头", "本段结束"):
                if label not in prompt:
                    warnings.append(f"{title}：视频提示词没有复述“{label}”；确认不是只写在策划表里。")
        ranges = [(float(a), float(b)) for a, b in PROMPT_RANGE_RE.findall(prompt)]
        for a, b in ranges:
            if a >= b:
                errors.append(f"{title}：时间范围 {a:g}-{b:g} 无效。")
            if b > duration + 0.6:
                errors.append(f"{title}：时间范围 {a:g}-{b:g} 超出段长约 {duration:g} 秒。")
        if any(ranges[i][0] < ranges[i - 1][0] for i in range(1, len(ranges))):
            errors.append(f"{title}：段内时间范围不是递增的。")

        # 内部切镜表：有时间列的行要能看出覆盖；无内部切镜时允许一行都没有。
        rows = table_rows(block)
        if "无内部切镜" not in block and not rows:
            errors.append(f"{title}：段内分镜既没有分镜表，也没有声明“无内部切镜（一镜到底）”。")
        if rows:
            spans = []
            for cells in rows:
                if len(cells) < 2:
                    continue
                match = TIME_RE.search(cells[1])
                if match:
                    spans.append((float(match.group(1)), float(match.group(2))))
            if spans:
                if any(spans[i][0] < spans[i - 1][1] - 0.01 for i in range(1, len(spans))):
                    errors.append(f"{title}：段内分镜时间有重叠。")
                total = sum(b - a for a, b in spans)
                if abs(total - duration) > 1.0:
                    warnings.append(f"{title}：段内分镜总时长 {total:g} 秒与标题约 {duration:g} 秒相差较大；确认是否漏镜或凑时长。")

        if require_voices:
            voice_line = line_value(block, "大段音色：")
            if not voice_line:
                errors.append(f"{title}：缺少“大段音色：”。")
            for speaker in sorted(voice_speakers(block)):
                if speaker != "无" and f"{speaker}=" not in voice_line:
                    errors.append(f"{title}：说话单位“{speaker}”没有在大段音色中出现。")
            if "无（本段无对白）" in voice_line or "无对白" in voice_line:
                if voice_speakers(block):
                    errors.append(f"{title}：写了无对白，但提示词里有台词/旁白/群声。")
        if ids is not None:
            for vid in re.findall(r"[A-Za-z]+[A-Za-z0-9_-]*\d{3}", block):
                if vid.startswith(("K", "U")) and vid not in ids:
                    errors.append(f"{title}：音色 ID “{vid}”不在音色索引中。")

    if text.count('"') > 0:
        errors.append(f"文件含英文双引号 {text.count(chr(34))} 处；中文台词应使用中文引号。")
    if any("背景音乐" not in l for l in text.splitlines() if "音乐" in l):
        warnings.append("文件出现“音乐”，确认是需要音乐还是仅写“无背景音乐”。")
    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--require-voices", action="store_true", help="要求“大段音色：”并覆盖本段说话单位")
    ap.add_argument("--voice-index", type=Path, help="校验音色 ID 的 voice-index.csv")
    args = ap.parse_args()
    if not args.file.is_file():
        print(f"找不到文件：{args.file}", file=sys.stderr)
        return 2
    errors, warnings = check_file(args.file, args.require_voices, args.voice_index)
    for w in warnings:
        print("提示：" + w)
    for e in errors:
        print("错误：" + e)
    if errors:
        print(f"检查未通过：{len(errors)} 个错误。")
        return 1
    print("结构检查通过。大段/分镜是否合理、模型是否支持多镜仍需人工判断。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
