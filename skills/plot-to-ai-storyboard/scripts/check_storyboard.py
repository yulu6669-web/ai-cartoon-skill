#!/usr/bin/env python3
"""检查中文分镜稿的基础格式（支持任意镜头时长和可选的内部时间标签）。

只做结构检查，不替代人工穿帮审查。
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

SHOT_RE = re.compile(r"^分镜头\s*[\w-]+?\s*（\s*(\d+(?:\.\d+)?)\s*秒\s*）\s*$")
REQUIRED = ["角色标签映射：", "衔接前置指令：", "场景："]
TIME_RANGE_RE = re.compile(r"\[\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*秒\s*\]")


def fmt_duration(value: float) -> str:
    return str(int(value)) if value.is_integer() else f"{value:g}"


def shot_blocks(text: str) -> list[tuple[str, str, float]]:
    lines = text.splitlines()
    starts: list[tuple[int, float]] = []
    for i, line in enumerate(lines):
        match = SHOT_RE.match(line.strip())
        if match:
            starts.append((i, float(match.group(1))))
    result: list[tuple[str, str, float]] = []
    for n, (start, duration) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        result.append((lines[start].strip(), "\n".join(lines[start:end]), duration))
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


def video_prompt_text(block: str) -> str:
    lines = block.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip().startswith("视频提示词")), None)
    if start is None:
        return ""
    result: list[str] = []
    first = lines[start].strip()
    if "：" in first:
        tail = first.split("：", 1)[1].strip()
        if tail:
            result.append(tail)
    for line in lines[start + 1:]:
        stripped = line.strip()
        if re.match(r"^(尾帧锁定|场景|首帧锁定|首帧画面提示词|镜头目的|角色标签映射|衔接前置指令|对应文案)：", stripped):
            break
        result.append(line)
    return "\n".join(result).strip()


def voice_map(block: str) -> dict[str, str]:
    """Parse `音色：角色=K005（基础）；旁白=K006（基础）`.

    Returns {} for an explicit `音色：无（本镜无对白）`.
    """
    line = next((l for l in block.splitlines() if l.strip().startswith("音色：")), "")
    if not line:
        return {}
    raw = line.split("：", 1)[1].strip()
    if raw.startswith("无"):
        return {}
    result: dict[str, str] = {}
    for piece in re.split(r"[；;]", raw):
        piece = piece.strip()
        if not piece:
            continue
        match = re.match(r"^([^=＝]+?)\s*[=＝]\s*([A-Za-z0-9_-]+)", piece)
        if match:
            result[match.group(1).strip()] = match.group(2)
    return result


def voice_speakers(block: str) -> set[str]:
    speakers = set(re.findall(r"台词（([^）]+)）", block))
    if "旁白（画外）" in block:
        speakers.add("旁白")
    if "群声（画外）" in block:
        speakers.add("群声")
    for name in re.findall(r"画外音（([^）]+?)(?:内心)?）", block):
        speakers.add(name.strip())
    return speakers


def load_voice_ids(path: Path) -> set[str]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {row.get("voice_id", "").strip() for row in csv.DictReader(f) if row.get("voice_id")}


def check_self_contained(title: str, prompt: str, errors: list[str]) -> None:
    checks = [
        (r"画左|画右|画面左|画面右|左半|右半|居中|中央|前景|背景|空镜|无人物", "缺少画面位置（画左/画右/前中后景/空镜）"),
        (r"镜头|机位|摄影机|构图", "缺少镜头/机位"),
        (r"开场|承接|上一镜|本镜开头|接上|延续|新场景|时间跳跃|瞬移", "缺少起始/衔接状态"),
        (r"尾帧|结束|最后|停在|定格|收在", "缺少结束状态"),
        (r"音效|旁白|台词|群声|无对白|无声|静音", "缺少声音/对白说明"),
        (r"主光|灯光|天光|晨光|暖光|冷光|光源|照明|从画面[左右上下]方?来", "缺少光线说明"),
    ]
    if not prompt:
        errors.append(f"{title}：缺少视频提示词。")
        return
    for pattern, message in checks:
        if not re.search(pattern, prompt):
            errors.append(f"{title}：视频提示词自足检查失败：{message}。")


def check(
    path: Path,
    require_frames: bool,
    require_purpose: bool,
    require_self_contained: bool,
    require_voices: bool,
    voice_index: Path | None,
) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []
    voice_ids = load_voice_ids(voice_index) if voice_index else None
    shots = shot_blocks(text)
    if not shots:
        return ["没有找到“分镜头X（N秒）”这样的标题。"], []

    for title, block, duration in shots:
        for field in REQUIRED:
            if field not in block:
                errors.append(f"{title}：缺少字段“{field}”。")
        prompt = video_prompt_text(block)
        if not prompt:
            errors.append(f"{title}：缺少视频提示词。")
        # 时间标签是可选的；不要求固定段数。若写了，必须是有效、递增且不超出镜长的区间。
        ranges = [(float(a), float(b)) for a, b in TIME_RANGE_RE.findall(prompt)]
        for a, b in ranges:
            if a >= b:
                errors.append(f"{title}：时间区间 {a:g}-{b:g} 秒无效。")
            if b > duration + 0.01:
                errors.append(f"{title}：时间区间 {a:g}-{b:g} 秒超出本镜时长 {fmt_duration(duration)} 秒。")
        if any(ranges[i][0] < ranges[i-1][0] for i in range(1, len(ranges))):
            errors.append(f"{title}：时间区间顺序不是递增的。")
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
        if require_self_contained:
            check_self_contained(title, prompt, errors)
        if require_voices:
            voice_line = next((l for l in block.splitlines() if l.strip().startswith("音色：")), "")
            if not voice_line:
                errors.append(f"{title}：缺少“音色：”字段。")
            else:
                vmap = voice_map(block)
                speakers = voice_speakers(block)
                if speakers and not vmap:
                    errors.append(f"{title}：有说话单位但“音色：”没有分配音色。")
                for speaker in sorted(speakers):
                    if speaker not in vmap:
                        errors.append(f"{title}：说话单位“{speaker}”缺少音色分配。")
        # Validate IDs even when the caller only supplies the index.
        if voice_ids is not None:
            for speaker, vid in voice_map(block).items():
                if vid not in voice_ids:
                    errors.append(f"{title}：音色“{speaker}={vid}”不在音色索引中。")

    if text.count('"') > 0:
        errors.append(f"文件含英文双引号 {text.count(chr(34))} 处；中文台词应使用中文引号。")
    if any("背景音乐" not in l for l in text.splitlines() if "音乐" in l):
        warnings.append("文件出现“音乐”，确认是需要音乐还是仅写“无背景音乐”。")

    scenes = [l.split("：", 1)[1] for l in text.splitlines() if l.startswith("场景：")]
    if scenes:
        warnings.append(f"共 {len(set(scenes))} 种场景文案；请确认同场景文案逐字一致。")
    for word in ("Seedance", "满血", "波次事件流", "全局150%", "运镜14-16倍"):
        if word in text:
            warnings.append(f"出现模型/内部控制词“{word}”；应放参数或删除。")
    if "不得停顿" in text and ("稳如泰山" in text or "岿然不动" in text or "站定" in text):
        warnings.append("同时出现“不得停顿”和“稳如泰山/岿然不动/站定”，检查是否矛盾。")
    if "不得CG感过重" in text and ("写实CG" in text or "真人写实CG" in text):
        warnings.append("同时要求“写实CG”和“不得CG感过重”，检查是否矛盾。")
    if re.search(r"严禁[^。\n]*正后方", text) and "背影" in text:
        warnings.append("全局禁止正后方但分镜有“背影”，检查是否需要声明例外。")
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--require-frames", action="store_true", help="要求每镜含“首帧”和“尾帧”")
    parser.add_argument("--require-purpose", action="store_true", help="要求每镜含“镜头目的：”")
    parser.add_argument("--require-self-contained", action="store_true", help="要求每镜的视频提示词自身包含位置、镜头、衔接、结束、声音和光线")
    parser.add_argument("--require-voices", action="store_true", help="要求每镜含“音色：”，覆盖当前说话单位；旁白/群声也检查")
    parser.add_argument("--voice-index", type=Path, help="校验音色 ID 的 voice-index.csv")
    args = parser.parse_args()
    if not args.file.is_file():
        print(f"找不到文件：{args.file}", file=sys.stderr)
        return 2
    errors, warnings = check(
        args.file,
        args.require_frames,
        args.require_purpose,
        args.require_self_contained,
        args.require_voices,
        args.voice_index,
    )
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
