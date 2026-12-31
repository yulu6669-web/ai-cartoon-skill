#!/usr/bin/env python3
"""检查 v2.3 的“生成大段 → 段内分镜 → 台词与表演 → 每段一条多镜提示词”。

只做结构和基础对账：音色 ID/音频路径不得进入视频提示词；台词归属、内心/旁白
口型、切镜理由、运镜/分镜是否合理和模型是否支持多镜仍需人工判断。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SEGMENT_RE = re.compile(
    r"^#{0,3}\s*生成大段\s*([A-Za-z0-9_-]+)\s*（\s*约?\s*(\d+(?:\.\d+)?)\s*秒\s*）\s*$"
)
TIME_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒")
PROMPT_RANGE_RE = re.compile(r"\[\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒\s*\]")
REF_RE = re.compile(r"REF-[A-Za-z0-9_-]+")
# 视频模型看不懂的音频/音色标识：ID、文件扩展名、库名、参考音频参数。
AUDIO_REF_RE = re.compile(
    r"(?<![A-Za-z0-9])[KU]\d{3}(?![A-Za-z0-9])"
    r"|\.(?:wav|mp3|m4a|ogg|flac|aac)\b"
    r"|voice-index|voice-library|参考音频|音色音频|音色库|【声音与音色】|音色：",
    re.IGNORECASE,
)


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


def segment_rows(block: str) -> list[list[str]]:
    """只读“段内分镜”表；打斗节拍表不等于生成切镜表。"""
    lines = block.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip().startswith("段内分镜：")), None)
    if start is None:
        return []
    section = []
    for line in lines[start + 1:]:
        stripped = line.strip()
        if stripped.startswith(("视频提示词", "大段首帧", "大段尾帧", "分镜图提示词", "场景", "打斗节拍")):
            break
        section.append(line)
    return table_rows("\n".join(section))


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


def check_file(path: Path) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []
    segments_ = segments(text)
    if not segments_:
        return ["没有找到“生成大段 X（约N秒）”标题。"], []

    for sid, block, duration in segments_:
        title = f"生成大段 {sid}"
        if duration <= 0:
            errors.append(f"{title}：时长必须为正数。")
        for label in ("大段剧情任务：", "场次/地点", "段内分镜：", "参考图绑定：", "大段首帧锁定：", "大段尾帧锁定："):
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
            for label in ("【全局】", "【参考图】", "【本段开头】", "【本段结束】", "【台词与表演】"):
                if label not in prompt:
                    errors.append(f"{title}：视频提示词缺少自足区块“{label}”。")
            if "音色" in prompt:
                warnings.append(f"{title}：视频提示词出现“音色”。确认它只是表演描述，而不是音色 ID/文件/选声线；直接交给视频模型时应只留台词与情绪。")

        # 音色 ID/路径/参考音频不得进入视频提示词；大段卡/分镜表也不应携带音色 ID。
        prompt_refs = sorted(set(AUDIO_REF_RE.findall(prompt or "")))
        if prompt_refs:
            errors.append(
                f"{title}：视频提示词含音频/音色标识 {prompt_refs}；视频模型看不懂，"
                "应删除，音色放 `_人物音色分配.txt` 供用户试听。"
            )
        block_refs = sorted(set(AUDIO_REF_RE.findall(block)))
        if block_refs:
            errors.append(f"{title}：大段卡含音频/音色标识 {block_refs}；分镜文件不应出现音色 ID/音频路径。")
        refs = set(REF_RE.findall(block))
        if refs:
            missing_refs = sorted(ref for ref in refs if ref not in (prompt or ""))
            if missing_refs:
                warnings.append(f"{title}：参考图槽位 {missing_refs} 出现在大段卡但未写进视频提示词的【参考图】；确认平台能按槽位绑定。")

        ranges = [(float(a), float(b)) for a, b in PROMPT_RANGE_RE.findall(prompt)]
        for a, b in ranges:
            if a >= b:
                errors.append(f"{title}：时间范围 {a:g}-{b:g} 无效。")
            if b > duration + 0.6:
                errors.append(f"{title}：时间范围 {a:g}-{b:g} 超出段长约 {duration:g} 秒。")
        # 画面轨和台词轨各自都有时间轴，分别检查递增；不能把两条轨的时间混成一条。
        dialogue_at = prompt.find("【台词与表演】")
        tracks = [("画面轨", prompt[:dialogue_at] if dialogue_at >= 0 else prompt)]
        if dialogue_at >= 0:
            tracks.append(("台词轨", prompt[dialogue_at:]))
        for track_name, section in tracks:
            track_ranges = [(float(a), float(b)) for a, b in PROMPT_RANGE_RE.findall(section)]
            if any(track_ranges[i][0] < track_ranges[i - 1][0] for i in range(1, len(track_ranges))):
                errors.append(f"{title}：{track_name}时间范围不是递增的。")

        # 内部切镜表：有时间列的行要能看出覆盖；无内部切镜时允许一行都没有。
        rows = segment_rows(block)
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

    if text.count('"') > 0:
        errors.append(f"文件含英文双引号 {text.count(chr(34))} 处；中文台词应使用中文引号。")
    if any("背景音乐" not in l for l in text.splitlines() if "音乐" in l):
        warnings.append("文件出现“音乐”，确认是需要音乐还是仅写“无背景音乐”。")
    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    args = ap.parse_args()
    if not args.file.is_file():
        print(f"找不到文件：{args.file}", file=sys.stderr)
        return 2
    errors, warnings = check_file(args.file)
    for w in warnings:
        print("提示：" + w)
    for e in errors:
        print("错误：" + e)
    if errors:
        print(f"检查未通过：{len(errors)} 个错误。")
        return 1
    print("结构检查通过。台词归属/口型、大段/分镜是否合理、模型是否支持多镜仍需人工判断。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
