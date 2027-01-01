#!/usr/bin/env python3
"""自检 skill 活动文档：旧术语、缺失本地引用、版本、默认规则。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
ACTIVE = [ROOT / 'SKILL.md'] + sorted((ROOT / 'references').glob('*.md')) + sorted((ROOT / 'templates').glob('*.md'))

FORBIDDEN = ['15秒大段', '4–8', '小段/镜头组', '镜头组', '每镜一条', 'F1', 'F2', '单镜头、无内部切镜', '30秒可排']


def main() -> int:
    errors = []
    for path in ACTIVE:
        text = path.read_text(encoding='utf-8')
        for term in FORBIDDEN:
            if term in text:
                errors.append(f'{path.relative_to(ROOT)}：残留旧术语 {term!r}')
        for m in re.finditer(r'(?<![A-Za-z0-9_./-])(?:references|templates|scripts|archive)/[A-Za-z0-9_./\-\u4e00-\u9fff]+\.(?:md|py)', text):
            ref = m.group(0)
            if not (ROOT / ref).exists():
                errors.append(f'{path.relative_to(ROOT)}：引用的文件不存在 {ref}')
    skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
    for needle in ['强默认15', '弱默认9', '大段内自动拆中段', '大段内直接拆小段，没有中段', '都只问大段数量和大段时长', '中段/小段/分镜数由剧情决定，不问']:
        if needle not in skill:
            errors.append(f'SKILL.md：缺少当前大段/中段/小段规则：{needle}')
    if '--segments' not in (ROOT / 'scripts/check_shot_chain.py').read_text(encoding='utf-8'):
        errors.append('check_shot_chain.py：缺少 --segments（按大段计数）')
    if '--segments' not in (ROOT / 'scripts/check_segments.py').read_text(encoding='utf-8'):
        errors.append('check_segments.py：缺少 --segments')
    # version consistency (best effort)
    versions = {}
    m = re.search(r'版本：(\d+\.\d+\.\d+)', skill)
    if m: versions['SKILL'] = m.group(1)
    for name, path, pat in [
        ('README', REPO / 'README.md', r'当前版本 \*\*v(\d+\.\d+\.\d+)\*\*'),
        ('AUDIT', REPO / 'AUDIT.md', r'Skill audit — v(\d+\.\d+\.\d+)'),
        ('CHANGELOG', REPO / 'CHANGELOG.md', r'## v(\d+\.\d+\.\d+)'),
        ('SOURCES', ROOT / 'references/sources.md', r'# 方法/来源（v(\d+\.\d+\.\d+)）'),
    ]:
        if path.exists():
            mm = re.search(pat, path.read_text(encoding='utf-8'))
            if mm: versions[name] = mm.group(1)
    if len(set(versions.values())) > 1:
        errors.append(f'版本文档不一致：{versions}')
    if errors:
        for e in errors:
            print('错误：' + e)
        return 1
    print(f'审计通过：{len(ACTIVE)} 个活动文档；旧术语0；本地引用存在；默认强15/弱9；版本一致 {set(versions.values())}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
