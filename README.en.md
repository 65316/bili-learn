<div align="center">

<img src="docs/banner.svg" alt="bili-learn banner" width="100%">

# bili-learn

**Bilibili courses → subtitles → AI notes even a beginner can read**

[![License](https://img.shields.io/badge/license-MIT-50fa7b)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-3776AB?logo=python&logoColor=white)](README.en.md#install)
[![Agent Skill](https://img.shields.io/badge/agent%20skill-compatible-bd93f9)](#install)
[![Stars](https://img.shields.io/github/stars/65316/bili-learn?color=ff79c6)](https://github.com/65316/bili-learn/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/65316/bili-learn?color=8be9fd)](https://github.com/65316/bili-learn/commits/master)

[简体中文](README.md) · **English** · [Workflow](#five-step-workflow) · [Install](#install) · [Scoring](#scoring-qa_note)

</div>

<div align="center">
<img src="docs/demo.svg" alt="bili-learn demo" width="100%">
</div>

---

## What is this

Videos are hard to feed to an AI; **subtitles** are not — they're just a few KB of plain text. The real problems: search results are noisy, the API returns poisoned "honeypot" subtitles without signing, and the notes AI writes are usually written for people who already understand the topic.

**bili-learn turns the whole chain into five steps**: search → download subtitles → subtitle QA → write notes → readability scoring.

- Ships as an **Agent Skill** (works with Claude Code, Codex, Cursor, OpenCode, …)
- Also a **standalone Python CLI**

## Why

| Problem | How bili-learn handles it |
|---|---|
| Bilibili search is full of cram-courses & look-alikes | Ranks by **play count**; prints **rank / title / uploader / duration / views / BV id**; course cards without a BV id are skipped |
| Unsigned requests get "honeypot" subtitles | Uses the official library + your login credential to fetch the **real** AI/CC subtitles |
| Subtitles are raw speech text — mojibake, repeats, missing parts | `qa_sub.py` checks **mojibake / duplicate lines / missing episode numbers / duplicated adjacent parts** |
| AI notes read like they're for someone who already knows | Fixed **beginner-first template** + a **100-point readability rubric**; must score ≥ 80 (A) to ship |
| One teacher is incomplete; teachers disagree | `prep_merge.py` builds a merge pack → **aligned by topic + conflict resolution with reasons + single-source items kept** |

## Five-step workflow

```
① search   search by keyword, ranked by views; shows rank/title/uploader/duration/views/BV
      ↓   you pick (can pick several at once)
② download download subtitles (multiple BVs / part range) → Desktop/B站字幕/<course>/P*.md
      ↓
③ qa_sub   subtitle QA: mojibake / duplicate lines / missing parts / duplicated parts
      ↓
④ notes    beginner-first template, or the merged multi-teacher template
      ↓
⑤ qa_note  readability rubric (100 pts, A ≥ 80 to ship) + the six beginner questions
```

## Install

### A. As a skill (recommended)

**1) Get the skill**

```bash
# one command (skills CLI — auto-detects Claude Code / Codex / Cursor / OpenCode, 70+ agents)
npx skills add 65316/bili-learn

# or manually: clone into your skills directory (folder name bili-learn)
git clone https://github.com/65316/bili-learn.git ~/.claude/skills/bili-learn
```

Common skills directories:

| Agent | skills dir |
|---|---|
| Claude Code | `~/.claude/skills/bili-learn/` |
| Codex / Cursor / OpenCode | their own skills dirs (`npx skills add` detects them) |
| ZCode | `~/.zcode/skills/bili-learn/` |
| Qoder | `~/.qoder/skills/bili-learn/` |
| dsh | `~/.dsh/skills/bili-learn/` |
| Doubao Work (豆包工作) | `<home>/DoubaoWork/skills/bili-learn/` |

**2) Install Python deps first** (the skill runs local scripts)

```bash
pip install -r requirements.txt
# or: uv venv && uv pip install -r requirements.txt
```

> Missing deps produce a clear `缺少依赖…` message pointing back to this README — no silent failure.

**3) First run: scan the QR to log in**

```bash
python scripts/bili_learn.py login
# it saves a QR image at scripts/bili_qr.png — scan it with the Bilibili app
```

**4) Restart the session, then just talk:**

> **help me learn X** ｜ **make one note from these teachers**

> ⚠️ If GitHub is unreachable, use a proxy (`git -c http.proxy=http://127.0.0.1:7897 clone ...`) or download the ZIP from the web page.

### B. Standalone CLI

```bash
# 1. deps (Python ≥ 3.10; a venv is recommended)
uv venv && uv pip install -r requirements.txt
# or: pip install -r requirements.txt

# 2. log in once (scan the QR with the Bilibili app)
python scripts/bili_learn.py login

# 3. check login state
python scripts/bili_learn.py status
```

> On Windows, if Chinese text is garbled, set `PYTHONIOENCODING=utf-8` and `PYTHONUTF8=1` first.
> The credential lives at `~/.bilibili-cli/credential.json` — **never commit it**.

## Usage

```bash
# ① search (default: sort by most views)
python scripts/bili_learn.py search "digital logic EDA" --n 10
#   --order click|totalrank|dm|pubdate|stow

# ② download subtitles (multiple BV ids ok; --p part range; defaults to first 3 parts)
python scripts/bili_learn.py download BV1A3411z7Mf --p 1-3 --title logic
python scripts/bili_learn.py download BV1A3411z7Mf BV1NE411r7dr --p 1

# ③ subtitle QA (several folders at once)
python scripts/qa_sub.py "Desktop/B站字幕/courseA" "Desktop/B站字幕/courseB" --report

# ④-B merge pack for multi-teacher notes (optional)
python scripts/prep_merge.py "folderA" "folderB" --out "_merge_digest.md"

# ⑤ note readability rubric (--json for machine-readable output)
python scripts/qa_note.py "Desktop/B站字幕/courseA/_笔记_ch1.md"
```

Output defaults to `Desktop/B站字幕/<course>/`; set `BILI_LEARN_OUT` to change it.

## Scoring (`qa_note.py`)

100 points, six categories:

| Category | Max | Checks |
|---|---:|---|
| A Structure | 20 | all nine sections present |
| B Plain language | 25 | no formulas/English in the opening section; paragraphs start with plain talk; every concept has a concrete example and a pitfall |
| C Guided style | 15 | has `> [!answer]-` foldable answers, not too many |
| D Anti-template | 15 | no ①②③④ 🧭 🙋 label words |
| E No hand-waving | 10 | no "by the same argument / obviously / from above" |
| F Length | 15 | 500–12000 chars; 2–12 concepts |

Grades: **S ≥ 90 · A ≥ 80 · B ≥ 70 · C ≥ 60 · D < 60**. **Must reach A (≥ 80) to ship.**
The script only checks hard rules; the human-style check is the six beginner questions in `SKILL.md`.

## Templates

- `templates/通用模板.md` — beginner-first note structure
- `templates/合并模板.md` — multi-teacher merged note (comparison table, pick-why, single-source list)

## Repo layout

```
bili-learn/
├── SKILL.md              # five-step SOP (for the agent)
├── README.md / README.en.md
├── LICENSE               # MIT
├── docs/                 # banner + demo SVG
├── scripts/
│   ├── bili_learn.py     # search / download / login / status
│   ├── qa_sub.py         # subtitle QA
│   ├── qa_note.py        # note readability rubric
│   └── prep_merge.py     # multi-source merge pack
└── templates/
```

## Notes

- Only videos **with subtitles** (AI or CC) work; others are reported and skipped
- Course cards (no BV id) are skipped — they can't be fetched
- Subtitles are raw AI transcripts: no punctuation, one sentence per line
- Respect Bilibili's terms of service; personal study only

## Contributing

- Ideas / bugs → open an [Issue](https://github.com/65316/bili-learn/issues)
- Templates / script fixes → fork + PR, see [CONTRIBUTING.md](CONTRIBUTING.md)

## 📈 Star History

[![Star History Chart](https://api.star-history.com/svg?repos=65316/bili-learn&type=Timeline)](https://star-history.com/#65316/bili-learn&Timeline)

## License

[MIT](LICENSE)
