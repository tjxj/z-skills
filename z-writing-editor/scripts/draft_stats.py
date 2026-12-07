#!/usr/bin/env python3
"""
draft_stats.py — 零依赖写作初稿体检与 10% 瘦身对比脚本
用法：
  单稿体检：python3 draft_stats.py 03-draft.md
  对比修订：python3 draft_stats.py 03-draft.md --compare 05-revised.md
"""

import argparse
import re
import sys
from pathlib import Path

FILLER_PATTERNS = {
    "含糊留余地(Hedge)": [
        r"在一定程度上",
        r"从某种意义上[讲说]?",
        r"某种程度上",
        r"相对来说",
        r"总体而言",
        r"基本上可以说",
        r"\bsomewhat\b",
        r"\barguable\b",
        r"\barguably\b",
        r"\bto some extent\b",
        r"\bin a sense\b",
        r"\bsort of\b",
        r"\bkind of\b",
    ],
    "空洞程度副词(Intensifier)": [
        r"非常",
        r"极其",
        r"极大地",
        r"显著地",
        r"大幅度地",
        r"彻底地",
        r"全方位地?",
        r"\bvery\b",
        r"\breally\b",
        r"\bextremely\b",
        r"\bquite\b",
        r"\bliterally\b",
        r"\bdramatically\b",
    ],
    "空过渡报幕(Meta-announcement)": [
        r"接下来我们来(?:探讨|看看|聊聊|说说)",
        r"下面我将从",
        r"值得注意的是",
        r"需要指出的是",
        r"不得不说",
        r"综上所述",
        r"总而言之",
        r"话不多说",
        r"让我们一起来看看",
        r"毫无疑问",
        r"众所周知",
        r"翻译成人话",
        r"\blet'?s dive into\b",
        r"\bit is worth noting\b",
        r"\bin conclusion\b",
        r"\bneedless to say\b",
    ],
    "套话与代入式权威(Slop/Authority)": [
        r"很多人以为",
        r"大部分人觉得",
        r"你以为",
        r"你可能觉得",
        r"你可能会问",
        r"比你想的",
        r"你没想到的是",
        r"颠覆认知",
        r"打破常识",
        r"史诗级",
        r"划时代",
        r"先别急",
        r"其实",
        r"实际上",
        r"事实上",
    ],
}


def strip_non_prose(text: str) -> list[tuple[int, str]]:
    """剥离 YAML frontmatter、HTML 注释和代码块，保留原始行号。"""
    lines = text.splitlines()
    result: list[tuple[int, str]] = []
    in_frontmatter = False
    in_code = False
    in_html_comment = False

    for idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()

        if idx == 1 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
            continue

        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue

        if "<!--" in stripped:
            if "-->" not in stripped:
                in_html_comment = True
                continue
            cleaned = re.sub(r"<!--.*?-->", "", raw_line).strip()
            if not cleaned:
                continue
            raw_line = cleaned
            stripped = cleaned
        if in_html_comment:
            if "-->" in stripped:
                in_html_comment = False
            continue

        result.append((idx, raw_line))
    return result


def count_units(text: str) -> tuple[int, int, int]:
    """返回 (总字词数, 中文字数, 英文词数)。"""
    cleaned = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = re.sub(r"`[^`]+`", " word ", cleaned)
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", cleaned))
    en_words = len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", cleaned))
    return zh_chars + en_words, zh_chars, en_words


def analyze_file(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    prose_lines = strip_non_prose(raw)

    total_units = 0
    total_zh = 0
    total_en = 0
    paragraphs: list[tuple[int, int, str]] = []
    filler_hits: dict[str, list[tuple[int, str, str]]] = {k: [] for k in FILLER_PATTERNS}

    for lineno, line in prose_lines:
        stripped = line.strip()
        if not stripped:
            continue
        # 跳过纯标题行与表格分隔行、图片行
        if stripped.startswith("#") or re.match(r"^\|?[\s:-]+\|", stripped):
            continue
        if re.match(r"^!\[.*\]\(.*\)$", stripped):
            continue

        units, zh, en = count_units(stripped)
        if units == 0:
            continue
        total_units += units
        total_zh += zh
        total_en += en
        paragraphs.append((lineno, units, stripped))

        for category, patterns in FILLER_PATTERNS.items():
            for pat in patterns:
                for m in re.finditer(pat, stripped, flags=re.IGNORECASE):
                    snippet = stripped if len(stripped) <= 48 else stripped[:48] + "…"
                    filler_hits[category].append((lineno, m.group(0), snippet))

    long_paras = [p for p in paragraphs if p[1] >= 120]
    avg_para = round(total_units / len(paragraphs), 1) if paragraphs else 0.0
    total_fillers = sum(len(v) for v in filler_hits.values())

    return {
        "path": str(path),
        "total_units": total_units,
        "zh_chars": total_zh,
        "en_words": total_en,
        "para_count": len(paragraphs),
        "avg_para": avg_para,
        "long_paras": long_paras,
        "filler_hits": filler_hits,
        "total_fillers": total_fillers,
    }


def print_single_report(stats: dict) -> None:
    target_cut = max(1, round(stats["total_units"] * 0.10))
    target_after = stats["total_units"] - target_cut
    print("=" * 60)
    print(f"📝 文稿体检报告：{stats['path']}")
    print("=" * 60)
    print(
        f"有效体量：{stats['total_units']} 字词"
        f"（中文 {stats['zh_chars']} 字 + 英文/数字 {stats['en_words']} 词）"
    )
    print(f"段落统计：{stats['para_count']} 段 | 平均每段 {stats['avg_para']} 字词")
    print(
        f"斯蒂芬·金 10% 瘦身目标：建议至少砍掉 {target_cut} 字词"
        f"（压缩至 ≤ {target_after} 字词）"
    )
    print("-" * 60)

    if stats["long_paras"]:
        print(f"⚠️ 超长段落（≥120 字词）：共 {len(stats['long_paras'])} 处")
        for lineno, units, txt in stats["long_paras"][:8]:
            preview = txt if len(txt) <= 42 else txt[:42] + "…"
            print(f"  - 第 {lineno} 行（{units} 字词）：{preview}")
    else:
        print("✅ 超长段落：0 处，段落节奏清爽")

    print("-" * 60)
    print(f"🔍 高频水词与套话扫描：共命中 {stats['total_fillers']} 处")
    for cat, hits in stats["filler_hits"].items():
        if not hits:
            continue
        print(f"\n  【{cat}】({len(hits)} 处)")
        for lineno, term, snippet in hits[:10]:
            print(f"    - 第 {lineno} 行命中「{term}」：{snippet}")
        if len(hits) > 10:
            print(f"    … 其余 {len(hits) - 10} 处略")
    print("=" * 60)


def print_compare_report(before: dict, after: dict) -> None:
    diff_units = before["total_units"] - after["total_units"]
    pct = (diff_units / before["total_units"] * 100.0) if before["total_units"] else 0.0
    diff_fillers = before["total_fillers"] - after["total_fillers"]
    diff_long = len(before["long_paras"]) - len(after["long_paras"])

    print("=" * 60)
    print("✂️  初稿 vs 修订稿 瘦身对比报告")
    print("=" * 60)
    print(f"初稿：{before['path']}")
    print(f"修订：{after['path']}")
    print("-" * 60)
    print(
        f"有效体量：{before['total_units']} → {after['total_units']} 字词"
        f"（变化：{'-' if diff_units >= 0 else '+'}{abs(diff_units)}，削减 {pct:.1f}%）"
    )
    if pct >= 10.0:
        print("瘦身达标：✅ 已达成斯蒂芬·金 ≥10% 精简目标")
    elif pct > 0:
        need = max(1, round(before["total_units"] * 0.10) - diff_units)
        print(f"瘦身进度：🟡 已瘦身 {pct:.1f}%，距离 10% 目标还可再砍约 {need} 字词")
    else:
        print("瘦身进度：⚠️ 修订稿比初稿更长了，建议回头再做一轮删减")

    print(
        f"高频水词：{before['total_fillers']} → {after['total_fillers']} 处"
        f"（{'减少' if diff_fillers >= 0 else '增加'} {abs(diff_fillers)} 处）"
    )
    print(
        f"超长段落：{len(before['long_paras'])} → {len(after['long_paras'])} 处"
        f"（{'减少' if diff_long >= 0 else '增加'} {abs(diff_long)} 处）"
    )
    print("=" * 60)


def main() -> int:
    parser = argparse.ArgumentParser(description="写作初稿体检与 10% 瘦身对比工具")
    parser.add_argument("draft", help="初稿 Markdown 文件路径")
    parser.add_argument("--compare", "-c", help="可选：修订稿 Markdown 文件路径")
    args = parser.parse_args()

    draft_path = Path(args.draft)
    if not draft_path.exists():
        print(f"错误：找不到文件 {draft_path}", file=sys.stderr)
        return 1

    before = analyze_file(draft_path)
    if args.compare:
        rev_path = Path(args.compare)
        if not rev_path.exists():
            print(f"错误：找不到修订稿文件 {rev_path}", file=sys.stderr)
            return 1
        after = analyze_file(rev_path)
        print_compare_report(before, after)
    else:
        print_single_report(before)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
