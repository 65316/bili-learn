# -*- coding: utf-8 -*-
"""qa_note.py —— bili-learn 第⑤步：小白笔记评分卡（可读性验收）

用法：
    python qa_note.py <笔记.md> [--json]

输出：
    总分（0~100）+ 等级（S/A/B/C/D）+ 6 项分项得分 + 扣分明细（按小节定位，不报行号）

评分卡（6 项，满分 100）：
    A 结构完整   20：九个结构块是否齐全
    B 小白语言   25：这一节讲什么不许上公式/英文；段落人话开头；知识点有数字例子、有坑
    C 引导式     15：有没有 > [!答案]- 折叠块，且不过量
    D 反模板化   15：正文不许出现 ①②③④ 🧭 🙋 标签词
    E 不跳步     10：不许 同上 / 同理可得 / 显然 / 易得 / 不难看出 / 由上题
    F 篇幅与密度 15：总字数 500~12000；知识点 2~12 个

说明：脚本只能量硬指标。等级最终要配合 SKILL 里的「小白 6 问」人工（AI）默读自检。
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

SECTIONS = ["这一节讲什么", "学完你能干什么", "先打个比方", "知识点", "速查表", "必背清单", "易错点", "记忆口诀", "导航"]
BANNED_LABELS = ["①", "②", "③", "④", "🧭", "🙋"]
JUMP_WORDS = ["同上", "同理可得", "显然", "易得", "不难看出", "由上题"]

GRADES = [(90, "S"), (80, "A"), (70, "B"), (60, "C"), (0, "D")]


def grade(score: int) -> str:
    for lo, g in GRADES:
        if score >= lo:
            return g
    return "D"


def parse_sections(text: str):
    """按 ### / #### 标题切块，返回 {标题: 正文}"""
    blocks = {}
    cur = "(开头)"
    buf = []
    for line in text.splitlines():
        if re.match(r"#{2,4}\s+", line):
            blocks.setdefault(cur, "\n".join(buf))
            cur = re.sub(r"^#{2,4}\s+", "", line).strip()
            buf = []
        else:
            buf.append(line)
    blocks.setdefault(cur, "\n".join(buf))
    return blocks


def score_note(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    blocks = parse_sections(text)
    # 知识点 = 正文里 —— 以 "### " 开头的二级
    kp_titles = re.findall(r"^###\s+(.+)$", text, re.M)
    n_kp = len(kp_titles)

    deductions = []  # (分项, 扣分, 说明)

    def sub(cat, points, msg):
        nonlocal deductions
        deductions.append((cat, points, msg))

    # --- A 结构完整 20 ---
    a = 20
    miss = [s for s in SECTIONS if s not in text]
    for s in miss:
        a -= 3
        sub("A结构", -3, f"缺结构块「{s}」")
    a = max(0, a)

    # --- B 小白语言 25 ---
    b = 25
    m = re.search(r"## 这一节讲什么\s*\n(.*?)(?=\n## )", text, re.S)
    if m:
        head = m.group(1)
        if "$" in head:
            b -= 6
            sub("B小白化", -6, "「这一节讲什么」里上了公式")
        eng = re.findall(r"[A-Za-z]{2,}", head)
        if eng:
            b -= 3
            sub("B小白化", -3, "「这一节讲什么」里有英文词：" + "、".join(eng[:5]))
        if len(re.sub(r"\s", "", head)) > 150:
            b -= 2
            sub("B小白化", -2, "「这一节讲什么」偏长（>150 字）")
    else:
        sub("B小白化", 0, "找不到「这一节讲什么」小节，无法判语言")

    # 段落符号/公式开头
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", ">", "|", "-", "*", "```", "!", "---", "$$")):
            continue
        if s[0] in "$~＝=+*/^()":
            b -= 5
            sub("B小白化", -5, f"有段落用符号开头：{s[:26]}…")
            break

    # 每个知识点：无数字例子 / 无用坑
    for title in kp_titles:
        body = blocks.get(title, "")
        if not re.search(r"\d", body):
            b -= 3
            sub("B小白化", -3, f"知识点「{title}」没有数字/例子")
        if not any(k in body for k in ("什么时候用", "坑", "⚠")):
            b -= 2
            sub("B小白化", -2, f"知识点「{title}」没写「什么时候用/坑在哪」")
    b = max(0, b)

    # --- C 引导式 15 ---
    c = 15
    folds = text.count("[!答案]-")
    if folds == 0:
        c -= 10
        sub("C引导式", -10, "没有折叠答案块（> [!答案]-）")
    elif folds > max(2, n_kp * 2):
        c -= 3
        sub("C引导式", -3, f"折叠块偏多（{folds} 个）")
    c = max(0, c)

    # --- D 反模板化 15 ---
    d = 15
    for lab in BANNED_LABELS:
        if lab in text:
            d -= 5
            sub("D反模板化", -5, f"出现禁用标签「{lab}」")
    d = max(0, d)

    # --- E 不跳步 10 ---
    e = 10
    for w in JUMP_WORDS:
        if w in text:
            e -= 3
            sub("E不跳步", -3, f"出现跳步话术「{w}」")
    e = max(0, e)

    # --- F 篇幅与密度 15 ---
    f = 15
    plain = re.sub(r"[#>*|`\-\[\]()]", "", text)
    nchars = len(re.sub(r"\s", "", plain))
    if nchars < 500:
        f -= 8
        sub("F篇幅", -8, f"全文仅 {nchars} 字，偏薄")
    elif nchars > 12000:
        f -= 3
        sub("F篇幅", -3, f"全文 {nchars} 字，偏长")
    if n_kp < 2:
        f -= 5
        sub("F篇幅", -5, f"知识点只有 {n_kp} 个（至少 2 个）")
    elif n_kp > 12:
        f -= 2
        sub("F篇幅", -2, f"知识点 {n_kp} 个，偏多")
    f = max(0, f)

    total = a + b + c + d + e + f
    return {
        "file": str(path),
        "score": total,
        "grade": grade(total),
        "n_chars": nchars,
        "n_kp": n_kp,
        "parts": {"A结构": a, "B小白化": b, "C引导式": c, "D反模板化": d, "E不跳步": e, "F篇幅": f},
        "deductions": deductions,
    }


def main():
    ap = argparse.ArgumentParser(description="小白笔记评分卡")
    ap.add_argument("file", help="笔记 md 路径")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    p = Path(args.file)
    if not p.exists():
        print("文件不存在:", p)
        sys.exit(1)
    r = score_note(p)
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return

    print(f"📄 {p.name}（{r['n_chars']} 字，{r['n_kp']} 个知识点）")
    print(f"📊 小白可读性评分：{r['score']} / 100   等级 {r['grade']}")
    print("-" * 50)
    for k, v in r["parts"].items():
        full = {"A结构": 20, "B小白化": 25, "C引导式": 15, "D反模板化": 15, "E不跳步": 10, "F篇幅": 15}[k]
        bar = "█" * round(v / full * 14) if full else ""
        print(f"  {k:<8}{v:>3}/{full:<3} {bar}")
    if r["deductions"]:
        print("-" * 50)
        print("扣分明细：")
        for cat, pts, msg in r["deductions"]:
            print(f"  [{cat}] {msg}（{pts}）")
    else:
        print("-" * 50)
        print("✅ 无扣分项")
    print("-" * 50)
    print("⚠️ 评分卡只是硬指标；还要按 SKILL 的「小白 6 问」默读一遍（有问答否 → 重写那一段）。")


if __name__ == "__main__":
    main()
