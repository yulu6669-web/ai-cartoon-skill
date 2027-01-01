#!/usr/bin/env python3
"""从视频抽音频（给后期/复用；不改原视频）。"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    if not args.input.is_file():
        print(f"找不到输入：{args.input}", file=sys.stderr)
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(["ffmpeg", "-y", "-i", str(args.input), "-vn", "-c:a", "copy", str(args.out)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        print("没有可抽取的音轨，或格式不支持。", file=sys.stderr)
        return 1
    print(f"已抽取音频：{args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
