#!/usr/bin/env python3
"""把运动参考裁成短、轻量、无音频的片段（默认4秒/720宽/24fps）。"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--duration", type=float, default=4.0)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--keep-audio", action="store_true")
    args = ap.parse_args()
    if not args.input.is_file():
        print(f"找不到输入：{args.input}")
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    vf = f"scale={args.width}:-2,fps={args.fps}"
    cmd = ["ffmpeg", "-y", "-ss", f"{args.start:.3f}", "-i", str(args.input),
           "-t", f"{args.duration:.3f}", "-vf", vf,
           "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p"]
    if args.keep_audio:
        cmd += ["-c:a", "aac", "-b:a", "160k"]
    else:
        cmd += ["-an"]
    cmd += [str(args.out)]
    run(cmd)
    print(f"已生成运动参考：{args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
