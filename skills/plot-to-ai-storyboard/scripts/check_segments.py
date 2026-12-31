#!/usr/bin/env python3
"""检查 v2.4.1 的“生成大段 → 段内分镜 → 台词与表演 → 每段一条多镜提示词”。

只做结构和基础对账：音色 ID/音频路径不得进入视频提示词；台词归属、内心/旁白
口型、切镜理由、运镜/分镜是否合理和模型是否支持多镜仍需人工判断。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SEGMENT_RE = re.compile(
    r"^#{0,3}\s*生成大段\s*([A-Za-z0-9_-]+)\s*（\s*(?:固定|目标约|目标|约)?\s*(\d+(?:\.\d+)?)\s*秒\s*）\s*$"
)
TIME_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒")
PROMPT_RANGE_RE = re.compile(r"\[\s*(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)\s*秒\s*\]")
REF_RE = re.compile(r"REF-[A-Za-z0-9_-]+")
ZONE_RE = re.compile(r"(?:[A-Z]+-)?[FG]\d+")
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


def reference_table(block: str) -> tuple[list[str], list[list[str]], bool]:
    """返回（表头, 数据行, 是否明确无参考图）。"""
    lines = block.splitlines()
    field = next(
        (i for i, line in enumerate(lines)
         if line.strip().startswith(("出镜实体与参考图：", "参考图绑定："))),
        None,
    )
    if field is None:
        return [], [], False
    head = lines[field].split("：", 1)[1].strip() if "：" in lines[field] else ""
    if head.startswith("无"):
        return [], [], True
    header: list[str] = []
    section = []
    for line in lines[field + 1:]:
        stripped = line.strip()
        if stripped.startswith(("大段", "视频提示词", "【", "段内分镜")):
            break
        if stripped.startswith("|"):
            row = [c.strip() for c in stripped.strip("|").split("|")]
            if not header and row and "图号" in row[0]:
                header = row
                continue
            section.append(stripped)
    rows = []
    for row in table_rows("\n".join(section)):
        if not row:
            continue
        first = row[0]
        if first in {"图号", "分镜", "---", ":---"} or set(first) <= {"-", ":"}:
            continue
        rows.append(row)
    return header, rows, False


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


def entity_names(path: Path) -> list[tuple[str, str]]:
    """从实体提取文件读 类型/名称。只用于提示覆盖，不改变主结构校验。"""
    names = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^■\s*(人物|场景|道具)\s*\d+\s*[：:]\s*(.+?)\s*$", line.strip())
        if match:
            names.append((match.group(1), match.group(2)))
    return names


def check_file(path: Path, entities_path: Path | None = None, fixed_seconds: float | None = None, min_seconds: float | None = None, max_seconds: float | None = None, target_seconds: float | None = None, shots_per_segment: int | None = None, min_shots: int | None = None, max_shots: int | None = None, total_shots: int | None = None) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    names = entity_names(entities_path) if entities_path else []
    errors: list[str] = []
    warnings: list[str] = []
    total_shot_count = 0
    if min_seconds is not None and max_seconds is not None and min_seconds > max_seconds:
        errors.append(f"段长设置冲突：最低 {min_seconds:g} 秒 > 最高 {max_seconds:g} 秒。")
    if fixed_seconds is not None:
        if min_seconds is not None and fixed_seconds < min_seconds:
            errors.append(f"段长设置冲突：固定 {fixed_seconds:g} 秒 < 最低 {min_seconds:g} 秒。")
        if max_seconds is not None and fixed_seconds > max_seconds:
            errors.append(f"段长设置冲突：固定 {fixed_seconds:g} 秒 > 最高 {max_seconds:g} 秒。")
        if target_seconds is not None and abs(fixed_seconds - target_seconds) > 0.01:
            errors.append(f"段长设置冲突：固定 {fixed_seconds:g} 秒 ≠ 目标 {target_seconds:g} 秒。")
    if target_seconds is not None:
        if min_seconds is not None and target_seconds < min_seconds:
            errors.append(f"段长设置冲突：目标 {target_seconds:g} 秒 < 最低 {min_seconds:g} 秒。")
        if max_seconds is not None and target_seconds > max_seconds:
            errors.append(f"段长设置冲突：目标 {target_seconds:g} 秒 > 最高 {max_seconds:g} 秒。")
    segments_ = segments(text)
    if not segments_:
        return ["没有找到“生成大段 X（约N秒/固定N秒）”标题。"], []

    for sid, block, duration in segments_:
        title = f"生成大段 {sid}"
        if duration <= 0:
            errors.append(f"{title}：时长必须为正数。")
        if fixed_seconds is not None and abs(duration - fixed_seconds) > 0.01:
            errors.append(f"{title}：段长 {duration:g} 秒不满足固定 {fixed_seconds:g} 秒。")
        if min_seconds is not None and duration < min_seconds - 0.01:
            errors.append(f"{title}：段长 {duration:g} 秒少于最低 {min_seconds:g} 秒。")
        if max_seconds is not None and duration > max_seconds + 0.01:
            errors.append(f"{title}：段长 {duration:g} 秒超过最高 {max_seconds:g} 秒。")
        if target_seconds is not None:
            tolerance = max(3.0, target_seconds * 0.25)
            if abs(duration - target_seconds) > tolerance:
                warnings.append(f"{title}：段长 {duration:g} 秒离目标约 {target_seconds:g} 秒较远；确认是否符合用户“约”的要求。")
        elif fixed_seconds is None and min_seconds is None and max_seconds is None:
            # 默认约15秒；沿用默认软范围10–20秒，不作为硬限制。
            if duration < 10 or duration > 20:
                warnings.append(f"{title}：默认约15秒大段，但本段 {duration:g} 秒；确认是否适合剧情/模型。")
        for label in ("大段剧情任务：", "场次/地点", "段内分镜：", "大段首帧锁定：", "大段尾帧锁定："):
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
            for label in ("【场景站位】", "【全局】", "【参考图】", "【本段开头】", "【本段结束】", "【台词与表演】"):
                if label not in prompt:
                    errors.append(f"{title}：视频提示词缺少自足区块“{label}”。")
            for token in ("场景框：", "起点：", "终点：", "路线："):
                if token not in prompt:
                    errors.append(f"{title}：视频提示词的【场景站位】缺少“{token}”；要写场景框、起点、终点和人物路线。")
            for label in ("【本段开头】", "【本段结束】"):
                line = next((l for l in prompt.splitlines() if l.strip().startswith(label)), "")
                if not ZONE_RE.search(line):
                    errors.append(f"{title}：{label} 行没有写场景框（如 F1/A-F1/G1）；段首/段尾必须锁定谁在哪个框。")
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
        if "出镜实体与参考图：" not in block and "参考图绑定：" not in block:
            errors.append(f"{title}：缺少字段“出镜实体与参考图：”。")
        header, ref_rows, no_refs = reference_table(block)
        if not no_refs:
            needed = ["图号", "槽位", "类型", "实体", "应上传图片文件", "只继承", "忽略"]
            if header:
                missing_cols = [c for c in needed if c not in header]
                if missing_cols:
                    errors.append(f"{title}：出镜实体与参考图表缺少列 {missing_cols}；需要列出每个实体的槽位和应上传图片。")
            if not header or not ref_rows:
                errors.append(f"{title}：缺少“出镜实体与参考图”表，或表内没有数据行；不能只在字段里提一句参考图。")
            else:
                table_refs: set[str] = set()
                table_figs: set[str] = set()
                for row in ref_rows:
                    if len(row) < 5:
                        errors.append(f"{title}：参考图表数据行列数不足：{row}。")
                        continue
                    fig, slot, kind, entity, file = row[:5]
                    if not re.fullmatch(r"图\d+", fig):
                        errors.append(f"{title}：参考图表图号“{fig}”应像“图1”。")
                    if not slot.startswith("REF-"):
                        errors.append(f"{title}：参考图表“{fig}”槽位“{slot}”不是 REF-...。")
                    if not kind or not entity:
                        errors.append(f"{title}：参考图表“{fig}”缺少类型或实体名。")
                    if not file or file in {"待生成", "用户填", "TBD"}:
                        errors.append(f"{title}：参考图表“{fig}”缺少应上传图片文件；用户需要知道放哪张图。")
                    table_refs.add(slot)
                    table_figs.add(fig)
                prompt_refs = set(REF_RE.findall(prompt or ""))
                missing_slots = sorted(slot for slot in table_refs if slot not in (prompt or ""))
                if missing_slots:
                    errors.append(f"{title}：这些参考槽位在表里但没有写进【参考图】：{missing_slots}。")
                extra_prompt_refs = sorted(ref for ref in prompt_refs if ref not in table_refs)
                if extra_prompt_refs:
                    errors.append(f"{title}：提示词引用了表里没有的参考槽位：{extra_prompt_refs}。")
                missing_figures = sorted(fig for fig in table_figs if fig not in (prompt or ""))
                if missing_figures:
                    warnings.append(f"{title}：参考图表图号未出现在【参考图】里：{missing_figures}。")

        if names and prompt:
            visual = prompt.split("【台词与表演】")[0]
            table_entities = []
            if not no_refs:
                for row in ref_rows:
                    if len(row) >= 4:
                        table_entities.append(row[3])
            for kind, name in names:
                if name and name in visual:
                    if not any(name in ent or ent in name for ent in table_entities):
                        errors.append(f"{title}：视频画面部分出现{kind}“{name}”，但“出镜实体与参考图”表里没有对应行；必须补参考行。")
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
            shot_count = len(rows)
        elif "无内部切镜" in block:
            shot_count = 1
        else:
            shot_count = 0
        total_shot_count += shot_count
        if shots_per_segment is not None and shot_count != shots_per_segment:
            errors.append(f"{title}：本段有 {shot_count} 个分镜（一镜到底=1），不满足每段固定 {shots_per_segment} 个。")
        if min_shots is not None and shot_count < min_shots:
            errors.append(f"{title}：本段有 {shot_count} 个分镜，少于每段最低 {min_shots} 个。")
        if max_shots is not None and shot_count > max_shots:
            errors.append(f"{title}：本段有 {shot_count} 个分镜，超过每段最高 {max_shots} 个。")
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

    if total_shots is not None and total_shot_count != total_shots:
        errors.append(f"全片共 {total_shot_count} 个分镜（一镜到底=1），不满足用户指定总分镜 {total_shots} 个。")
    if text.count('"') > 0:
        errors.append(f"文件含英文双引号 {text.count(chr(34))} 处；中文台词应使用中文引号。")
    if any("背景音乐" not in l for l in text.splitlines() if "音乐" in l):
        warnings.append("文件出现“音乐”，确认是需要音乐还是仅写“无背景音乐”。")
    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--entities", type=Path, default=None, help="人物场景道具提取文件；校验画面出现的实体都有参考行")
    ap.add_argument("--fixed-seconds", type=float, default=None, help="每段固定多少秒；例如 --fixed-seconds 12")
    ap.add_argument("--min-seconds", type=float, default=None, help="每段最低秒数")
    ap.add_argument("--max-seconds", type=float, default=None, help="每段最高秒数")
    ap.add_argument("--target-seconds", type=float, default=None, help="目标约多少秒（非硬性；默认约15秒）")
    ap.add_argument("--shots-per-segment", type=int, default=None, help="每个大段固定分镜数（一镜到底=1）")
    ap.add_argument("--min-shots", type=int, default=None, help="每个大段最低分镜数")
    ap.add_argument("--max-shots", type=int, default=None, help="每个大段最高分镜数")
    ap.add_argument("--total-shots", type=int, default=None, help="全片总分镜数（一镜到底=1）")
    args = ap.parse_args()
    if not args.file.is_file():
        print(f"找不到文件：{args.file}", file=sys.stderr)
        return 2
    errors, warnings = check_file(args.file, args.entities, args.fixed_seconds, args.min_seconds, args.max_seconds, args.target_seconds, args.shots_per_segment, args.min_shots, args.max_shots, args.total_shots)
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
