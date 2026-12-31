#!/usr/bin/env python3
"""对照原文与改编稿中的引号文本，帮助人工检查“漏台词/新增台词”。

只做引文候选的比对：原文和改编稿都可能把引号用于书名、标识、音效等非台词内容，
所以报告是“候选”，不能证明主体情节保真。默认只报告；--strict 时有候选就返回1。
对白在原文中不用引号时，本脚本无法检查。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

QUOTE_PATTERNS = (
    re.compile(r"“([^”]+)”", re.S),
    re.compile(r"「([^」]+)」", re.S),
    re.compile(r"『([^』]+)』", re.S),
    re.compile(r'"([^"\n]{1,500})"', re.S),
)


def quotes(text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for pattern in QUOTE_PATTERNS:
        for raw in pattern.findall(text):
            value = re.sub(r"\s+", " ", raw).strip()
            if value and value not in seen:
                seen.add(value)
                found.append(value)
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", required=True, type=Path)
    ap.add_argument("--adapted", required=True, type=Path)
    ap.add_argument("--strict", action="store_true", help="有候选项时返回1")
    args = ap.parse_args()
    for p in (args.source, args.adapted):
        if not p.is_file():
            print(f"找不到文件：{p}", file=sys.stderr)
            return 2
    source_q = quotes(args.source.read_text(encoding="utf-8"))
    adapted_q = quotes(args.adapted.read_text(encoding="utf-8"))
    source_set, adapted_set = set(source_q), set(adapted_q)
    missing = [q for q in source_q if q not in adapted_set]
    added = [q for q in adapted_q if q not in source_set]

    print(f"原文引文候选：{len(source_q)} 条；改编稿引文候选：{len(adapted_q)} 条。")
    if not source_q:
        print("提示：原文没有引号文本，无法用本脚本检查台词；请按原文/台词与表演表人工核对。")

    if missing:
        print("\n原文有、改编稿未找到的引文候选（可能漏台词/对白，也可能是书名、标识等）：")
        for q in missing:
            print("  - " + q)
    if added:
        print("\n改编稿有、原文未找到的引文候选（可能新增台词，也可能是新写的标识/音效）：")
        for q in added:
            print("  - " + q)
    if not missing and not added and source_q:
        print("引文候选一致；仍请人工核对无引号台词和主体事件。")
    if args.strict and (missing or added):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
