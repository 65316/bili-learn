# -*- coding: utf-8 -*-
"""prep_merge.py —— bili-learn 第④-B 步（多老师合并）的输入整理

用法：
    python prep_merge.py <字幕目录1> <字幕目录2> [更多目录] [--out _merge_digest.md]

做两件事：
  1. 把每个目录的 P*.md 正文拼成一份《合并输入包》（带来源标注），给 AI 读
  2. 粗算各来源之间的「覆盖差异」：只出现在某一位老师里的可疑术语（n-gram 热度）

说明：合并取优本身（对齐知识点 / 冲突选优）由 AI 读这份包完成，不在这里。
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# 停用词 / 泛词（不当作「知识点术语」）
STOP = set("""我们 你们 就是 这个 那个 什么 可以 这里 那里 一个 不是 所以 然后 因为 如果 大家
你们 这种 那种 时候 一些 非常 或者 没有 已经 非常 那么 这样 那样 还是 但是 其实 意思 一下
需要 来说 叫做 叫做 称为 称为 图 表 例子 我们 这门 后面 前面 当然 可能 必须 一定 只有 全部
""".split())


def read_dir(d: Path):
    files = sorted(d.glob("P*_*.md"), key=lambda p: (int(re.match(r"P(\d+)", p.name).group(1)) if re.match(r"P(\d+)", p.name) else 0))
    parts = []
    for f in files:
        t = f.read_text(encoding="utf-8", errors="replace")
        lines = [ln for ln in t.splitlines() if ln.strip() and not ln.startswith("#") and not ln.startswith("来源")]
        parts.append((f.name, "\n".join(lines)))
    return parts


def extract_terms(text: str):
    """粗提 2~6 字的中文串，按出现次数加权。"""
    runs = re.findall(r"[\u4e00-\u9fff]{2,6}", text)
    c = Counter(r for r in runs if r not in STOP)
    return c


def main():
    ap = argparse.ArgumentParser(description="合并多份字幕的输入整理")
    ap.add_argument("dirs", nargs="+", help="字幕目录（每个目录 = 一位老师/一门课）")
    ap.add_argument("--out", default="", help="输出到指定文件（默认写在第一个目录下的 _merge_digest.md）")
    args = ap.parse_args()

    sources = []
    for d in map(Path, args.dirs):
        if not d.exists():
            print("跳过不存在的目录:", d)
            continue
        parts = read_dir(d)
        bv = ""
        for f in d.glob("P*_*.md"):
            m = re.search(r"video/(BV\w+)", f.read_text(encoding="utf-8", errors="replace"))
            if m:
                bv = m.group(1)
                break
        nchars = sum(len(re.sub(r"\s", "", body)) for _, body in parts)
        sources.append({"dir": d, "name": d.name, "bv": bv, "parts": parts, "chars": nchars})

    if len(sources) < 2:
        print("至少要有 2 个有效目录才能合并，现有:", len(sources))
        sys.exit(1)

    out = []
    out.append("# 合并输入包（多老师）\n")
    out.append("| # | 来源 | BV | 分P数 | 字数 |")
    out.append("|---|---|---|---:|---:|")
    for i, s in enumerate(sources, 1):
        out.append(f"| {i} | {s['name']} | {s['bv'] or '-'} | {len(s['parts'])} | {s['chars']} |")
    out.append("")

    # 覆盖差异：只在某一位老师里高频出现的词组（粗略）
    if len(sources) >= 2:
        per = []
        for s in sources:
            alltext = "\n".join(body for _, body in s["parts"])
            per.append(extract_terms(alltext))
        union = Counter()
        for c in per:
            for k in c:
                union[k] += 1
        only_one = {}
        for c in per:
            for k, n in c.items():
                if union[k] == 1:
                    only_one[k] = max(only_one.get(k, 0), n)
        top = [k for k, _ in Counter(only_one).most_common(30)]
        out.append("## 可疑「只有一位老师讲到」的词（粗筛，只是线索）\n")
        out.append("、".join(top[:30]) if top else "（无明显差异）")
        out.append("")

    out.append("## 正文（按来源分开，读的时候按知识点对齐）\n")
    for i, s in enumerate(sources, 1):
        out.append(f"\n### 【来源 {i}】{s['name']}（{s['bv']}）\n")
        for fname, body in s["parts"]:
            out.append(f"\n#### {fname}\n\n{body}\n")

    text = "\n".join(out)
    outp = Path(args.out) if args.out else sources[0]["dir"] / "_merge_digest.md"
    outp.write_text(text, encoding="utf-8")
    print(f"✅ 输入包已写: {outp}  （{len(text)} 字符，{len(sources)} 个来源）")


if __name__ == "__main__":
    main()
