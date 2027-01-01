# -*- coding: utf-8 -*-
"""qa_sub.py —— bili-learn 第③步：字幕质量检查（乱码 / 重复 / 完整性）

用法：
    python qa_sub.py <字幕目录> [--range 1-3] [--report]

检查项：
    1. 乱码：U+FFFD、「锟斤拷」、UTF-8 被当 Latin-1 读的 mojibake（æ•°/å¤/çš„…）
    2. 完整：空文件 / 字数过短 / 分P编号缺口（P1 P2 P4 → 缺 P3）
    3. 重复：重复行比例过高 / 相邻分P内容高度相似（串P）
输出：每个文件 ✅ / ⚠️ / ❌，最后汇总；--report 会把报告写成 _qa_report.md
"""
import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# 典型 mojibake 片段（UTF-8 字节被 Latin-1/GBK 错解）
MOJIBAKE_HINTS = ("锟斤拷", "烫烫烫", "æ•°", "å¤", "çš", "è¿", "é”", "ä¸", "ã€", "ï¼", "â€", "Ã©", "Ã¤", "Ã¦", "Â·", "Â ")


def load_subtitle(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def body_text(text: str) -> str:
    """去掉文件头的 # 标题 和 来源： 行，返回正文。"""
    lines = []
    for i, ln in enumerate(text.splitlines()):
        if i < 4 and (ln.startswith("# ") or ln.startswith("来源：") or not ln.strip()):
            continue
        lines.append(ln)
    return "\n".join(lines).strip()


def check_mojibake(text: str) -> list:
    issues = []
    n = max(len(text), 1)
    bad_repl = text.count("\ufffd")
    if bad_repl:
        issues.append(f"含 {bad_repl} 个乱码替换符 U+FFFD")
    latin1 = sum(1 for c in text if "\u0080" <= c <= "\u00ff")
    ratio = latin1 / n
    if ratio > 0.02:
        issues.append(f"Latin-1 乱码字符占比 {ratio*100:.1f}%（UTF-8 被错码）")
    hits = [h for h in MOJIBAKE_HINTS if h in text]
    if hits:
        issues.append("疑似 mojibake 片段：" + "、".join(hits[:4]))
    return issues


def check_repeat(text: str) -> list:
    issues = []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) >= 10:
        dup = sum(1 for ln in lines if lines.count(ln) > 1)
        ratio = dup / len(lines)
        if ratio > 0.25:
            issues.append(f"重复行比例 {ratio*100:.0f}%（{dup}/{len(lines)}）")
    if re.search(r"([\u4e00-\u9fff]{1,4})\1{5,}", text):
        issues.append("存在超长重复片段（如「嗯嗯嗯嗯嗯」）")
    return issues


def similarity(a: str, b: str) -> float:
    """粗比相似度：按 100 字切片做集合 Jaccard。"""
    def chunks(s):
        return {s[i:i + 100] for i in range(0, max(0, len(s) - 100), 100)}
    ca, cb = chunks(a), chunks(b)
    if not ca or not cb:
        return 0.0
    return len(ca & cb) / len(ca | cb)


def pnum(name: str):
    m = re.match(r"P(\d+)[_\-]", name)
    return int(m.group(1)) if m else None


def check_dir(root_str: str, rng: str, report: bool):
    root = Path(root_str)
    if not root.exists():
        print("目录不存在:", root)
        return None
    files = sorted(root.glob("P*_*.md"), key=lambda p: (pnum(p.name) or 0, p.name))
    if not files:
        print("没找到 P*.md 字幕文件:", root)
        return None

    print(f"📁 {root}")
    print(f"字幕文件 {len(files)} 个\n" + "-" * 60)

    rows = []
    bodies = {}
    for f in files:
        text = load_subtitle(f)
        body = body_text(text)
        bodies[f.name] = body
        chars = len(re.sub(r"\s", "", body))
        nlines = len([l for l in body.splitlines() if l.strip()])
        issues = []
        if chars == 0:
            verdict = "❌"
            issues.append("空文件/无正文")
        else:
            issues += check_mojibake(body)
            issues += check_repeat(body)
            if chars < 80:
                issues.append(f"正文过短（{chars} 字）")
            level = "❌" if any("U+FFFD" in x or "mojibake" in x or "错码" in x for x in issues) else ("⚠️" if issues else "✅")
            verdict = level
        rows.append((f.name, chars, nlines, verdict, issues))
        print(f"{verdict} {f.name}")
        print(f"    字数 {chars} | 行 {nlines}" + (f" | 问题: {'; '.join(issues)}" if issues else " | 无乱码/无重复"))

    nums = [pnum(f.name) for f in files if pnum(f.name) is not None]
    gaps = []
    if nums:
        missing = sorted(set(range(min(nums), max(nums) + 1)) - set(nums))
        if missing:
            gaps = missing
    if rng:
        try:
            a, b = [int(x) for x in rng.split("-")]
            miss2 = [i for i in range(a, b + 1) if i not in nums]
            gaps = sorted(set(gaps) | set(miss2))
        except ValueError:
            print("--range 格式不对（例: 1-3）")

    dup_pairs = []
    names = list(bodies)
    for i in range(len(names) - 1):
        sim = similarity(bodies[names[i]], bodies[names[i + 1]])
        if sim > 0.7:
            dup_pairs.append((names[i], names[i + 1], sim))

    print("-" * 60)
    if gaps:
        print(f"⚠️ 分P编号缺口：缺 {', '.join('P%d' % g for g in gaps)}")
    if dup_pairs:
        for a, b, s in dup_pairs:
            print(f"⚠️ 相邻两P高度相似（{s*100:.0f}%）：{a} ↔ {b}（可能串P重复）")
    if not gaps and not dup_pairs and not any(r[3] == "❌" for r in rows):
        print("（完整性：无编号缺口，无相邻串P）")

    ok = sum(1 for r in rows if r[3] == "✅")
    warn = sum(1 for r in rows if r[3] == "⚠️")
    bad = sum(1 for r in rows if r[3] == "❌")
    print(f"\n汇总：✅ {ok} / ⚠️ {warn} / ❌ {bad}" + (" + 分P缺口" if gaps else ""))

    if report:
        rpt = root / "_qa_report.md"
        out = ["# 字幕质量检查报告", f"目录: {root}", f"文件数: {len(files)}", ""]
        out.append("| 文件 | 字数 | 行数 | 判定 | 问题 |")
        out.append("|---|---:|---:|---|---|")
        for n, c, l, v, iss in rows:
            out.append(f"| {n} | {c} | {l} | {v} | {'; '.join(iss) or '无'} |")
        if gaps:
            out.append(f"\n⚠️ 分P编号缺口: {', '.join('P%d' % g for g in gaps)}")
        for a, b, s in dup_pairs:
            out.append(f"⚠️ 相邻相似 {s*100:.0f}%: {a} ↔ {b}")
        rpt.write_text("\n".join(out) + "\n", encoding="utf-8")
        print("报告已写:", rpt)
    return (ok, warn, bad, bool(gaps))


def main():
    ap = argparse.ArgumentParser(description="bili-learn 字幕质量检查（可一次检查多个目录）")
    ap.add_argument("dir", nargs="+", help="字幕目录（可多个）：各目录含 P1_xxx.md ...")
    ap.add_argument("--range", default="", help="期望分P范围，如 1-3（可选）")
    ap.add_argument("--report", action="store_true", help="每个目录写 _qa_report.md")
    args = ap.parse_args()

    results = []
    for d in args.dir:
        r = check_dir(d, args.range, args.report)
        if r:
            results.append((Path(d).name, r))
        print()

    if len(results) > 1:
        print("=" * 60)
        print("批量汇总：")
        for name, (ok, warn, bad, gap) in results:
            flag = "❌" if bad else ("⚠️" if (warn or gap) else "✅")
            print(f"  {flag} {name}：✅{ok} ⚠️{warn} ❌{bad}" + (" + 缺口" if gap else ""))


if __name__ == "__main__":
    main()
