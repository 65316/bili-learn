<div align="center">

<img src="docs/banner.svg" alt="bili-learn banner" width="100%">

# bili-learn

**B 站网课 → 字幕 → 小白也能看懂的 AI 笔记**

[![License](https://img.shields.io/badge/license-MIT-50fa7b)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-3776AB?logo=python&logoColor=white)](README.md#安装)
[![Agent Skill](https://img.shields.io/badge/agent%20skill-compatible-bd93f9)](#方式-a作为-skill推荐)
[![Stars](https://img.shields.io/github/stars/65316/bili-learn?color=ff79c6)](https://github.com/65316/bili-learn/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/65316/bili-learn?color=8be9fd)](https://github.com/65316/bili-learn/commits/master)

[简体中文](README.md) · [English](README.en.md) · [五步工作流](#五步工作流) · [安装](#安装) · [评分卡](#评分卡qa_note)

</div>

<div align="center">
<img src="docs/demo.svg" alt="bili-learn demo" width="100%">
</div>

---

## 这是什么

想用 B 站网课学习，视频不好喂给 AI，但**字幕**只要几十 KB 纯文本。难点在于搜不准、抓不到真字幕、整理出的笔记小白读不懂。

**bili-learn 把整条链固定成五步**：搜索 → 下载字幕 → 字幕质检 → 写笔记 → 可读性评分。

- 是 **Agent Skill**（Claude Code / Codex / Cursor / OpenCode 等都能用）
- 也是**一套可独立跑的 CLI 脚本**（Python）

## 为什么用它

| 痛点 | bili-learn 怎么解决 |
|---|---|
| B 站搜索全是期末速成、同名不同科 | 默认**按播放量排名**，直接显示 **排名 / 标题 / UP主（老师）/ 时长 / 播放量 / BV号**；没有 BV 号的课程卡片自动略过 |
| B 站无签名请求会给「蜜罐字幕」（内容张冠李戴） | 用官方库 + 登录凭证，拿**真的** AI/CC 字幕 |
| 字幕是口语原文、动不动乱码/重复/缺分P | `qa_sub.py` 检查**乱码 / 重复 / 分P编号缺口 / 相邻串P** |
| AI 生成的笔记「写给懂的人看」 | 固定**小白第一遍模板** + **100 分制可读性评分卡**，A 以上才能交 |
| 一位老师讲不全、两位老师讲法不同 | `prep_merge.py` 生成合并输入包 → **多老师对齐 + 冲突取优写理由 + 单源收录不丢** |

## 五步工作流

```
① search   按关键词搜，按播放量排名，展示 排名/标题/UP主/时长/播放/BV
      ↓  你点名（可一次选多个）
② download 下载字幕（多个 BV / 分P范围）→ 桌面/B站字幕/<课程名>/P*.md
      ↓
③ qa_sub   字幕质量检查：乱码 / 重复 / 分P缺口 / 串P
      ↓
④ 写笔记   通用模板（小白第一遍）或 合并模板（多老师取优）
      ↓
⑤ qa_note  小白可读性评分卡（100 分制，A≥80 才能交）+ 小白 6 问自检
```

## 安装

### 方式 A：作为 Skill（推荐）

**1）拿到 skill**

```bash
# 一条命令（skills CLI，自动识别 Claude Code / Codex / Cursor / OpenCode 等 70+ 个 agent）
npx skills add 65316/bili-learn

# 或手动：把仓库克隆到你的 skills 目录（目录名 bili-learn）
git clone https://github.com/65316/bili-learn.git ~/.claude/skills/bili-learn
```

手动放的话，各家 skills 目录：

| Agent | skills 目录 |
|---|---|
| Claude Code | `~/.claude/skills/bili-learn/` |
| Codex / Cursor / OpenCode | 各自的 skills 目录（`npx skills add` 会自动识别） |
| ZCode | `~/.zcode/skills/bili-learn/` |
| Qoder | `~/.qoder/skills/bili-learn/` |
| dsh | `~/.dsh/skills/bili-learn/` |
| 豆包工作（DoubaoWork） | `<用户目录>/DoubaoWork/skills/bili-learn/` |

**2）先装依赖**（skill 里的脚本要跑）

```bash
pip install -r requirements.txt
# 或： uv venv && uv pip install -r requirements.txt
```

> 依赖没装时脚本会直接提示 `缺少依赖…` 并让你看 README「安装」，不会静默失败。

**3）第一次用：扫码登录**

```bash
python scripts/bili_learn.py login
# 屏幕上会显示二维码图片路径 scripts/bili_qr.png，用 B 站 App 扫码
```

**4）重启会话，然后直接用日常语言说：**

> **帮我学 XX** ｜ **用这几个老师整理一份 XX 笔记**

> ⚠️ 网络连不上 GitHub 时（国内常见）：用代理（如 `git -c http.proxy=http://127.0.0.1:7897 clone ...`）或直接在网页点 Code → Download ZIP。

### 方式 B：命令行直接跑

```bash
# 1. 装依赖（Python ≥ 3.10；建议单独 venv）
uv venv && uv pip install -r requirements.txt
# 或： pip install -r requirements.txt

# 2. 第一次扫码登录（生成二维码图片，用 B 站 App 扫）
python scripts/bili_learn.py login

# 3. 看登录状态
python scripts/bili_learn.py status
```

> Windows 下中文乱码时，先设 `PYTHONIOENCODING=utf-8` 和 `PYTHONUTF8=1`（PowerShell 用 `$env:`）。
> 登录凭证存在 `~/.bilibili-cli/credential.json`，**不要提交它**。

## 用法

```bash
# ① 搜索（默认按最多播放排名）
python scripts/bili_learn.py search "数字逻辑 EDA" --n 10
#   --order click|totalrank|dm|pubdate|stow

# ② 下载字幕（可多个 BV；--p 指定分P范围；默认下前 3P）
python scripts/bili_learn.py download BV1A3411z7Mf --p 1-3 --title 数电
python scripts/bili_learn.py download BV1A3411z7Mf BV1NE411r7dr --p 1

# ③ 字幕质检（可一次多个目录）
python scripts/qa_sub.py "桌面/B站字幕/课程A" "桌面/B站字幕/课程B" --report

# ④-B 多老师合并输入包（可选）
python scripts/prep_merge.py "目录A" "目录B" --out "_merge_digest.md"

# ⑤ 笔记评分卡（--json 出机器可读结果）
python scripts/qa_note.py "桌面/B站字幕/课程A/_笔记_第1章.md"
```

字幕与笔记默认写到 `桌面/B站字幕/<课程名>/`；可用环境变量 `BILI_LEARN_OUT` 换位置。

## 评分卡（`qa_note.py`）

满分 100 分，6 项：

| 分项 | 满分 | 检查什么 |
|---|---:|---|
| A 结构 | 20 | 九个结构块（这一节讲什么 / 学完你能干什么 / 先打个比方 / 知识点 / 速查表 / 必背清单 / 易错点 / 记忆口诀 / 导航）齐不齐 |
| B 小白化 | 25 | 第一节不许上公式/英文；段落人话开头；每个知识点有数字例子 + 「什么时候用 / 坑在哪」 |
| C 引导式 | 15 | 有没有 `> [!答案]-` 折叠块，且不过量 |
| D 反模板化 | 15 | 正文禁止 ①②③④ 🧭 🙋 这类标签词 |
| E 不跳步 | 10 | 禁止「同上 / 同理可得 / 显然 / 易得 / 由上题」 |
| F 篇幅 | 15 | 500～12000 字；知识点 2～12 个 |

等级：**S ≥ 90 · A ≥ 80 · B ≥ 70 · C ≥ 60 · D < 60**。**A 以上才能交**。
评分只是硬指标，最终还要按 SKILL 的 **小白 6 问** 默读自检（有一问答否 → 重写那一段）。

## 模板

| 文件 | 用途 |
|---|---|
| `templates/通用模板.md` | 小白第一遍：这一节讲什么 → 学完你能干什么 → 先打个比方 → 知识点（问题 → 折叠答案 → 人话 / 例子 / 符号 → 坑）→ 速查表 → 必背清单 → 易错点 → 记忆口诀 → 导航 |
| `templates/合并模板.md` | 多老师取优：多老师讲法对照表 + 每个知识点「各老师怎么讲 + 取优理由」+ 单源收录 + 没讲到的 |

## 目录

```
bili-learn/
├── SKILL.md              # 五步工作流 SOP（给 AI 看）
├── README.md             # 中文
├── README.en.md          # English
├── LICENSE               # MIT
├── requirements.txt
├── docs/
│   ├── banner.svg
│   └── demo.svg
├── scripts/
│   ├── bili_learn.py     # 搜索 / 下载 / 登录 / 状态
│   ├── qa_sub.py         # 字幕质量检查
│   ├── qa_note.py        # 笔记可读性评分卡
│   └── prep_merge.py     # 多来源合并输入包
└── templates/
    ├── 通用模板.md
    └── 合并模板.md
```

## 注意

- 只抓**有字幕**的视频（AI 字幕或 CC 字幕）；无字幕的视频会提示并跳过
- 搜索结果里的「课程卡片」（无 BV 号）自动略过（抓不了字幕）
- 字幕是 B 站 AI 字幕原文：**没有标点、一句一行**，写笔记时自己断句
- 请遵守 B 站使用条款，仅用于个人学习

## 参与

- 有想法 / 发现 bug → 直接开 [Issue](https://github.com/65316/bili-learn/issues)
- 想加模板 / 修脚本 → fork + PR，细则见 [CONTRIBUTING.md](CONTRIBUTING.md)

## 📈 Star History

[![Star History Chart](https://api.star-history.com/svg?repos=65316/bili-learn&type=Timeline)](https://star-history.com/#65316/bili-learn&Timeline)

## License

[MIT](LICENSE)
