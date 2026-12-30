#!/usr/bin/env python3
"""Search the configured voice index by gender, age, tags, section, language."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
CONFIG = SKILL_DIR / "references" / "voice-library" / "config.json"

def load_index(config: Path, index_arg: Path | None):
    cfg = json.loads(config.read_text(encoding="utf-8"))
    index = index_arg or (config.parent / cfg.get("index", "voice-index.csv"))
    if not index.is_file():
        raise FileNotFoundError(index)
    with index.open(encoding="utf-8-sig", newline="") as f:
        return cfg, list(csv.DictReader(f))

def matches(row: dict, args) -> bool:
    hay = " ".join([
        row.get("label", ""), row.get("library_category", ""), row.get("path", ""),
        row.get("age_hint", ""), row.get("tone_tags", ""), row.get("role_tags", ""),
    ])
    if args.gender and row.get("gender", "").lower() != args.gender.lower():
        return False
    if args.age and args.age not in row.get("age_hint", ""):
        return False
    if args.language and args.language not in row.get("language", ""):
        return False
    if args.section and row.get("section") != args.section:
        return False
    if args.category and args.category not in row.get("library_category", ""):
        return False
    for tag in args.tag:
        if tag not in hay:
            return False
    if args.any_tag and not any(tag in hay for tag in args.any_tag):
        return False
    return True

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=CONFIG)
    ap.add_argument("--index", type=Path, help="override voice-index.csv")
    ap.add_argument("--id", dest="voice_id", help="look up one exact voice ID")
    ap.add_argument("--gender", choices=["Male", "Female", "unknown"], help="gender filter")
    ap.add_argument("--age", help="age_hint substring, e.g. 少年/中年/老年")
    ap.add_argument("--language", help="language substring, e.g. zh/en")
    ap.add_argument("--section", choices=["kokoro", "user"])
    ap.add_argument("--category", help="library_category substring")
    ap.add_argument("--tag", action="append", default=[], help="require this tag (repeatable)")
    ap.add_argument("--any-tag", action="append", default=[], help="require any of these tags (repeatable)")
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--json", action="store_true", help="print JSON array")
    args = ap.parse_args()

    try:
        cfg, rows = load_index(args.config, args.index)
    except Exception as exc:
        print(f"读取音色索引失败：{exc}", file=sys.stderr)
        return 2
    if args.voice_id:
        rows = [r for r in rows if r.get("voice_id") == args.voice_id]
    else:
        rows = [r for r in rows if matches(r, args)]
    rows = rows[:args.limit]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print("voice_id\tsection\tpath\tlabel\tgender\tage\ttone_tags\trole_tags\tlicense")
        for r in rows:
            print("\t".join(str(r.get(k, "")) for k in [
                "voice_id", "section", "path", "label", "gender", "age_hint",
                "tone_tags", "role_tags", "license",
            ]))
    if not rows:
        print("没有匹配的音色。", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
