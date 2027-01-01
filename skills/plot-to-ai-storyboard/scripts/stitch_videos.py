#!/usr/bin/env python3
"""按顺序拼接多段视频；可裁掉每段尾部重叠（默认0.5秒，最后一段不裁）。

默认输出视频轨；若所有输入都有音频且 --keep-audio，则同时保留音频。
不同分辨率/帧率的素材先自行统一，脚本不做复杂混剪。
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def info(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
         "-of", "json", str(path)], text=True)
    return json.loads(out)


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs", nargs="+", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--trim-end", type=float, default=0.5, help="每个非最后一段裁掉尾部秒数")
    ap.add_argument("--keep-audio", action="store_true")
    ap.add_argument("--crf", type=int, default=18)
    args = ap.parse_args()
    for p in args.inputs:
        if not p.is_file():
            print(f"找不到输入：{p}", file=sys.stderr)
            return 2
    probes = [info(p) for p in args.inputs]
    has_audio = [any(s.get("codec_type") == "audio" for s in d.get("streams", [])) for d in probes]
    keep_audio = args.keep_audio and all(has_audio)
    if args.keep_audio and not keep_audio:
        print("提示：并非所有输入都有音频，输出只保留视频；音频请后期混。", file=sys.stderr)
    durations = [float(d.get("format", {}).get("duration", 0) or 0) for d in probes]
    with tempfile.TemporaryDirectory(prefix="stitch_") as td:
        tmp = Path(td)
        parts = []
        for i, (p, dur) in enumerate(zip(args.inputs, durations)):
            trim = args.trim_end if i < len(args.inputs) - 1 else 0.0
            end = max(0.001, dur - trim)
            out = tmp / f"part_{i:03d}.mp4"
            cmd = ["ffmpeg", "-y", "-ss", "0", "-i", str(p), "-t", f"{end:.3f}",
                   "-c:v", "libx264", "-preset", "fast", "-crf", str(args.crf),
                   "-pix_fmt", "yuv420p"]
            if keep_audio:
                cmd += ["-c:a", "aac", "-b:a", "192k"]
            else:
                cmd += ["-an"]
            cmd += [str(out)]
            run(cmd)
            parts.append(out)
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(args.out)])
    print(f"已拼接：{args.out}")
    print(f"裁尾：{args.trim_end}秒（最后一段不裁）；{'保留音频' if keep_audio else '仅视频'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
