#!/usr/bin/env python3
"""帧级连续性闸门：取上一段尾帧/下一段首帧，并排对照并生成检查报告。

不自动判定“通过”，因为脸/服装/左右/手/光必须人工或视觉模型看。脚本负责：
- 从视频抽取 first/last 帧（或接受图片）
- 生成 side-by-side 对照图
- 生成必须填写的检查报告
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv", ".m4v", ".avi"}


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def probe(path: Path) -> dict:
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(path)],
            text=True,
        )
        return json.loads(out)
    except Exception:
        return {}


def extract_video_frame(src: Path, dst: Path, last: bool) -> None:
    if not src.exists():
        raise FileNotFoundError(src)
    if src.suffix.lower() in VIDEO_EXTS:
        if last:
            # -sseof 比按时间戳夹尾更稳，短片段也尽量取最后一帧
            cmd = ["ffmpeg", "-y", "-sseof", "-0.12", "-i", str(src), "-frames:v", "1", "-q:v", "1", str(dst)]
            run(cmd)
            if not dst.exists() or dst.stat().st_size == 0:
                info = probe(src)
                dur = float(info.get("format", {}).get("duration", 0) or 0)
                ss = max(0.0, dur - 0.1)
                run(["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-i", str(src), "-frames:v", "1", "-q:v", "1", str(dst)])
        else:
            run(["ffmpeg", "-y", "-i", str(src), "-frames:v", "1", "-q:v", "1", str(dst)])
    else:
        shutil.copyfile(src, dst)


def make_comparison(left: Path | None, right: Path | None, out: Path) -> None:
    imgs = []
    for p, label in ((left, "PREV / LAST"), (right, "NEXT / FIRST")):
        if p and p.exists():
            im = Image.open(p).convert("RGB")
            # 保持完整画面，不裁切；统一高度
            h = 560
            w = max(1, round(im.width * h / im.height))
            im = im.resize((w, h), Image.Resampling.LANCZOS)
            imgs.append((im, label))
        else:
            imgs.append((None, label))
    pad, top = 24, 54
    widths = [im.width if im else 420 for im, _ in imgs]
    canvas = Image.new("RGB", (sum(widths) + pad * 3, 560 + top + pad), (18, 18, 20))
    draw = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except Exception:
        font = ImageFont.load_default()
    x = pad
    for (im, label), w in zip(imgs, widths):
        draw.text((x, 14), label, fill=(225, 225, 225), font=font)
        if im:
            canvas.paste(im, (x, top))
        else:
            draw.rectangle([x, top, x + w, top + 560], fill=(45, 45, 48))
            draw.text((x + 20, top + 250), "missing", fill=(180, 180, 180), font=font)
        x += w + pad
    canvas.save(out, quality=92)


def write_report(out: Path, prev: Path | None, next_: Path | None, prev_last: Path, next_first: Path, comparison: Path) -> None:
    report = f"""# 帧级连续性检查报告

> 脚本只抽帧/并排/生成报告，不自动判定通过。必须看 `comparison.jpg` 后填写结论。

## 输入
- 上一段/上一镜：`{prev if prev else '未提供'}`
- 下一段/下一镜：`{next_ if next_ else '未提供'}`
- 上一段尾帧：`{prev_last}`
- 下一段首帧：`{next_first}`
- 并排对照：`{comparison}`

## 闸门检查（逐项填：通过 / 失败 / 剪辑可救）
| 检查项 | 上一段尾帧 | 下一段首帧 | 结果 | 处理 |
| --- | --- | --- | --- | --- |
| 甲画左/乙画右（不换边） |  |  |  |  |
| 机位同侧/不越轴/不镜像 |  |  |  |  |
| 脸/发型/体型/服装/配饰一致 |  |  |  |  |
| 手/武器/道具在哪只手一致 |  |  |  |  |
| 光/场景/伤势/人数一致 |  |  |  |  |
| 屏幕方向/入画出画一致 |  |  |  |  |
| 接点动作/视线/声音能接 |  |  |  |  |
| 无多余/消失人物、无穿帮 |  |  |  |  |

## 结论
- [ ] 通过：把上一段尾帧上传作下一段参考（强）/下一镜首帧=此尾帧（弱），继续
- [ ] 不通过：重抽当前段/镜
- [ ] 不通过但可救：只重做首帧/参考图/尾帧，或后期剪辑/重叠
- [ ] 改轴/改站位：回改连续性锁与分镜，不进入下一段

## 备注
- 强路线：默认剪辑点；不强制首帧=上段尾帧，但必须用尾帧锁人物/手/光/场景/轴。
- 弱路线：连续镜头首帧=上一镜尾帧；换角度用尾帧作参考；换场景新首帧。
"""
    (out / "continuity_report.md").write_text(report, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prev", type=Path, help="上一段/上一镜视频或图片")
    ap.add_argument("--next", type=Path, dest="next_", help="下一段/下一镜视频或图片")
    ap.add_argument("--out", type=Path, default=Path("continuity_gate"), help="输出目录")
    args = ap.parse_args()
    if not args.prev and not args.next_:
        print("至少给 --prev 或 --next。", file=sys.stderr)
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    prev_last = args.out / "prev_last.jpg"
    next_first = args.out / "next_first.jpg"
    if args.prev:
        extract_video_frame(args.prev, prev_last, last=True)
    if args.next_:
        extract_video_frame(args.next_, next_first, last=False)
    comparison = args.out / "comparison.jpg"
    make_comparison(prev_last if args.prev else None, next_first if args.next_ else None, comparison)
    write_report(args.out, args.prev, args.next_, prev_last, next_first, comparison)
    print(f"已生成：{comparison}")
    print(f"报告：{args.out / 'continuity_report.md'}")
    print("注意：未自动判通过；必须看 comparison.jpg 填报告。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
