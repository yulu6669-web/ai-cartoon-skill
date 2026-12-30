#!/usr/bin/env python3
"""Stitch ordered shot keyframes into one text-free storyboard sheet.

The sheet is intended for video models that only accept a first/last-frame
image (the Kling 4.5 single-image storyboard workaround). It does not draw
numbers, captions, or borders. The reading order is left-to-right, top-to-bottom
and the final frame should have exactly the target video aspect ratio.
"""
from __future__ import annotations

import argparse
import csv
import glob
import re
import sys
from pathlib import Path

from PIL import Image, ImageColor, ImageOps

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def natural_key(value: str):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", value)]


def parse_aspect(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"\s*(\d+)\s*[:/xX]\s*(\d+)\s*", value)
    if not match:
        raise argparse.ArgumentTypeError("画幅要写成 16:9 这样的比例")
    w, h = int(match.group(1)), int(match.group(2))
    if w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError("画幅比例必须为正数")
    return w, h


def collect_images(args) -> list[Path]:
    if args.images:
        images = [Path(x).expanduser() for x in args.images]
    else:
        pattern = args.pattern or "*"
        images = [Path(x) for x in glob.glob(str(Path(args.dir).expanduser() / pattern))]
    images = [p for p in images if p.is_file() and p.suffix.lower() in IMAGE_SUFFIXES]
    images = sorted(images, key=lambda p: natural_key(p.name))
    return images


def fit_image(img: Image.Image, size: tuple[int, int], mode: str, background) -> Image.Image:
    img = img.convert("RGB")
    if mode == "cover":
        return ImageOps.fit(img, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    canvas = Image.new("RGB", size, background)
    thumb = ImageOps.contain(img, size, method=Image.Resampling.LANCZOS)
    canvas.paste(thumb, ((size[0] - thumb.width) // 2, (size[1] - thumb.height) // 2))
    return canvas


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--images", nargs="+", help="按镜头顺序给出的关键帧文件")
    src.add_argument("--dir", type=Path, help="关键帧目录；按文件名自然排序")
    ap.add_argument("--pattern", help="配合 --dir 使用的 glob，默认 *")
    ap.add_argument("--cols", type=int, required=True, help="列数（左到右）")
    ap.add_argument("--rows", type=int, required=True, help="行数（上到下）")
    ap.add_argument("--out", type=Path, required=True, help="输出故事板图片路径")
    ap.add_argument("--aspect", type=parse_aspect, default=(16, 9), help="整张故事板比例，默认 16:9")
    ap.add_argument("--height", type=int, default=2160, help="输出图片高度，默认 2160（4K 竖高）")
    ap.add_argument("--fit", choices=["contain", "cover"], default="contain", help="单格内完整保留或裁切填满")
    ap.add_argument("--gap", type=int, default=0, help="分隔像素；默认 0，不额外加故事板边框")
    ap.add_argument("--background", default="#000000", help="contain/间隙的底色，默认黑")
    ap.add_argument("--manifest", type=Path, help="可选：保存分镜顺序/行列，不画在图片上")
    args = ap.parse_args()

    if args.cols <= 0 or args.rows <= 0:
        print("列数和行数必须为正整数。", file=sys.stderr)
        return 2
    images = collect_images(args)
    expected = args.cols * args.rows
    if len(images) != expected:
        print(f"图片数量为 {len(images)}，但 {args.cols} 列 × {args.rows} 行需要 {expected} 张；不要留空格。", file=sys.stderr)
        return 2
    if args.height < 100:
        print("输出高度太小。", file=sys.stderr)
        return 2

    ratio_w, ratio_h = args.aspect
    width = round(args.height * ratio_w / ratio_h)
    left, top = 0, 0
    cell_w = (width - args.gap * (args.cols - 1)) // args.cols
    cell_h = (args.height - args.gap * (args.rows - 1)) // args.rows
    if cell_w <= 0 or cell_h <= 0:
        print("格子和分隔太大，无法排版。", file=sys.stderr)
        return 2
    try:
        background = ImageColor.getrgb(args.background)
    except Exception as exc:
        print(f"背景颜色无效：{exc}", file=sys.stderr)
        return 2

    sheet = Image.new("RGB", (width, args.height), background)
    rows = []
    for i, path in enumerate(images):
        col, row = i % args.cols, i // args.cols
        x = col * (cell_w + args.gap)
        y = row * (cell_h + args.gap)
        try:
            with Image.open(path) as img:
                img.load()
                cell = fit_image(img, (cell_w, cell_h), args.fit, background)
        except Exception as exc:
            print(f"无法读取图片 {path}: {exc}", file=sys.stderr)
            return 2
        sheet.paste(cell, (x, y))
        rows.append({"order": i + 1, "row": row + 1, "column": col + 1, "source": str(path)})

    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.out.suffix.lower() in {".jpg", ".jpeg"}:
        sheet.save(args.out, quality=95, subsampling=0)
    else:
        sheet.save(args.out)
    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        with args.manifest.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["order", "row", "column", "source"])
            writer.writeheader()
            writer.writerows(rows)
    print(f"故事板：{args.out}；{args.cols} 列 × {args.rows} 行 = {expected} 镜；{width}×{args.height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
