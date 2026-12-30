#!/usr/bin/env python3
"""Build a compact casting index for the configured voice library.

Reads <root>/voice_catalog.csv and <root>/generic/manifest.csv, verifies the
audio paths, and writes voice-index.csv with stable K/U IDs, paths, labels,
and lightweight tags. The audio files themselves are not copied.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
DEFAULT_CONFIG = SKILL_DIR / "references" / "voice-library" / "config.json"
FIELDS = [
    "voice_id", "source_id", "section", "path", "label", "library_category",
    "language", "gender", "age_hint", "tone_tags", "role_tags", "license",
    "format", "duration_s",
]

AGE_TERMS = [
    ("孩童", r"孩童|孩子|儿童|幼|奶声|奶凶|小奶|萝莉|正太|岁\s*(?:[1-9]|1[0-2])\s*(?:岁|女孩|男孩)"),
    ("少年", r"少年|少女|青春|校园|学生|男大|女大|小伙|小师妹|小侠女|小公主|小王子|小天使"),
    ("青年", r"青年|年轻人|男主|女主|女友|男友|闺蜜|才俊"),
    ("中年", r"中年|大婶|阿姨|主妇|老板|掌柜|大叔"),
    ("老年", r"老年|老人|年长|奶奶|爷爷|老妇|老头|婆婆|阿婆|苍老|沧桑"),
    ("成年", r"御姐|霸总|总裁|女王|帝王|帝王高管|成熟|夫人|王爷|将军|皇帝|妃|太后"),
]
GENDER_MALE = r"男|先生|叔|大爷|爷爷|哥哥|弟弟|王子|少爷|公子|总裁|霸总|帝王|太监|和尚|父亲|爸爸|夫君|将军|士兵|剑魔"
GENDER_FEMALE = r"女|女士|姐|妹|妈|娘|姨|婶|奶|婆|公主|小姐|夫人|御姐|萝莉|少女|女王|母亲|女友|闺蜜|妃|太后"
TONE_TERMS = [
    ("温柔", r"温柔|温软|柔和|温暖|温和|温润|亲切|体贴"),
    ("活泼", r"活泼|俏皮|元气|开朗|阳光|可爱"), ("强势", r"强势|霸气|高傲|傲慢|威严|支配"),
    ("狡黠", r"狡猾|狡黠|腹黑|阴险|滑头|毒舌"), ("正经", r"正经|正气|正派|正直|严肃"),
    ("清冷", r"清冷|冷清|冷漠|冷淡"),
    ("冷酷", r"冷酷|冷面|冰山|高冷"), ("磁性", r"磁性|低音磁|质感叔音"),
    ("低沉", r"低沉|低音|浑厚|醇厚|沙哑|烟嗓|烟酒嗓"), ("明亮", r"明亮|清脆|清亮|活泼|甜美|甜"),
    ("可爱", r"可爱|软萌|萝莉|奶凶|奶声|萌"), ("御姐", r"御姐|成熟|性感|娇媚"),
    ("霸总", r"霸总|霸道|总裁|帝王|高管"), ("反派", r"反派|病娇|阴险|恶毒|疯癫|失去理智"),
    ("搞笑", r"搞笑|幽默|滑头|沙雕|毒舌"), ("播音", r"播音|播报|新闻|主持|解说|旁白|纪录"),
    ("虚弱", r"虚弱|疲惫|慵懒|无精打采"), ("稳重", r"稳重|正经|正气|正派|老成|儒雅"),
    ("方言", r"方言|台普|粤语|东北|四川|上海|北京|天津|河南|河北|山东|广西|湖南|重庆|西安|陕西|潮汕|江浙|长沙"),
]
ROLE_TERMS = [
    ("解说", r"解说"), ("旁白", r"旁白"), ("记录片", r"纪录片|记录片"), ("新闻", r"新闻|播报"),
    ("主持", r"主持|电台|有声书|朗读"), ("故事", r"故事|讲述"),
    ("年龄", r"孩童|老年|中年|青年|少年|少女"), ("学科", r"教师|老师|教授|学生|博士|医生|护士|律师"),
    ("主播", r"主播|带货|销售|客服|博主"), ("军人", r"军人|军士|士兵|将军|武将"),
    ("古装", r"皇帝|王爷|太监|公公|妃|皇后|太后|书生|侠客|掌门|老鸨|掌柜|小二"),
    ("职场", r"白领|经理|老板|职员|秘书|助理"), ("家庭", r"母亲|父亲|妈妈|爸爸|奶奶|爷爷|主妇|婶子|婆婆|媳妇"),
    ("怪物", r"怪物|疯|鬼|魔|妖|兽"), ("老人", r"老年|老人|奶奶|爷爷|老妇|老头|苍老"),
]

def norm(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "")).strip()

def detect_terms(pattern_list, text, limit=5):
    text = text or ""
    found = []
    for name, pattern in pattern_list:
        if re.search(pattern, text) and name not in found:
            found.append(name)
    return sorted(found, key=lambda x: [n for n, _ in pattern_list].index(x))[:limit]

def infer_gender(text: str) -> str:
    male = bool(re.search(GENDER_MALE, text))
    female = bool(re.search(GENDER_FEMALE, text))
    # Some strongly gendered youth terms imply gender even without 男/女.
    if re.search(r"萝莉|少女|小公主|小师妹|小侠女|女友|闺蜜|母亲|妈妈|奶奶|姐姐|妹妹", text):
        female = True
    if re.search(r"少年|小王子|小天使|小师弟|父子|父亲|爸爸|爷爷|哥哥|弟弟", text):
        male = True
    if male and female:
        return "unknown"
    if female:
        return "Female"
    if male:
        return "Male"
    return "unknown"

def infer_age(text: str) -> str:
    return ";".join(detect_terms(AGE_TERMS, text, 3))

def infer_language(label: str) -> str:
    if re.search(r"English|美式英语|英式英语|美英", label):
        if re.search(r"英式|英音|英国", label):
            return "en-gb"
        return "en-us"
    if re.search(r"普通话|中文|国语|方言|台普|粤语|上海|东北|四川|陕西|重庆|山东|河南|河北|广西|湖南|湖北|江浙|潮汕|天津|北京|西安|长沙", label):
        return "zh"
    return "zh"

def load_config(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--root", type=Path, help="voice library root; defaults to config root")
    ap.add_argument("--output", type=Path, help="output CSV; defaults to config index path")
    args = ap.parse_args()
    cfg = load_config(args.config)
    root = args.root or Path(cfg["root"])
    output = args.output or (args.config.parent / cfg.get("index", "voice-index.csv"))
    if not root.is_dir():
        print(f"音色库目录不存在：{root}", file=sys.stderr)
        return 2
    rows = []
    kokoro = root / "voice_catalog.csv"
    generic = root / "generic" / "manifest.csv"
    if not kokoro.is_file() or not generic.is_file():
        print("缺 voice_catalog.csv 或 generic/manifest.csv", file=sys.stderr)
        return 2

    with kokoro.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 1):
            label = norm(r.get("role_hint_reference_only") or r.get("id", ""))
            gender = norm(r.get("gender", "unknown")).lower()
            gender = {"female": "Female", "male": "Male"}.get(gender, "unknown")
            # Paths may contain meaningful repeated spaces. Never collapse
            # whitespace in a filesystem path.
            path = (r.get("audio_wav") or "").strip()
            if not path or not (root / path).is_file():
                print(f"Kokoro 音频不存在：{path}", file=sys.stderr)
                return 2
            rows.append({
                "voice_id": f"K{i:03d}",
                "source_id": norm(r.get("id", "")),
                "section": "kokoro",
                "path": path,
                "label": label,
                "library_category": "Kokoro",
                "language": norm(r.get("language", "zh")),
                "gender": gender,
                "age_hint": infer_age(label),
                "tone_tags": ";".join(detect_terms(TONE_TERMS, label)),
                "role_tags": ";".join(detect_terms(ROLE_TERMS, label)),
                "license": norm(r.get("license", "Apache-2.0")),
                "format": Path(path).suffix.lower().lstrip("."),
                "duration_s": norm(r.get("duration_s", "")),
            })
    with generic.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 1):
            # Keep internal spaces exactly; some filenames use two spaces.
            p = (r.get("path") or "").strip()
            if not p or not (root / "generic" / p).is_file():
                print(f"用户音色不存在：generic/{p}", file=sys.stderr)
                return 2
            label = norm(r.get("label") or Path(p).stem)
            full = p + " " + label
            rows.append({
                "voice_id": f"U{i:03d}",
                "source_id": Path(p).stem,
                "section": "user",
                "path": "generic/" + p,
                "label": label,
                "library_category": norm(r.get("category", "")),
                "language": infer_language(label),
                "gender": infer_gender(full),
                "age_hint": infer_age(full),
                "tone_tags": ";".join(detect_terms(TONE_TERMS, full)),
                "role_tags": ";".join(detect_terms(ROLE_TERMS, full)),
                "license": "user-provided (no license metadata)",
                "format": Path(p).suffix.lower().lstrip("."),
                "duration_s": norm(r.get("duration_s", "")),
            })
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    sections = {"kokoro": sum(r["section"] == "kokoro" for r in rows), "user": sum(r["section"] == "user" for r in rows)}
    print(f"音色索引：{output}；总计 {len(rows)}（Kokoro {sections['kokoro']}，用户 {sections['user']}）")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
