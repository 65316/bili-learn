# bili-learn 🎓

**B站学习字幕工具 + AI 笔记工作流**：搜索 → 你选 → 下载字幕 → 字幕质检 → 写小白能看懂的笔记 → 可读性评分。

是一个 **Agent Skill**（Claude Code / Codex / Cursor / OpenCode 等都能用），也是一套可独立跑的命令行脚本。

## 它解决什么问题

想用 B 站网课学习时，视频本身不好喂给 AI，但**字幕**只要几十 KB 的纯文本。难点在于：

- 搜出来的东西榜上全是随便的（期末速成、杂谈、同名不同科）
- B 站接口对无签名请求会返回「蜜罐字幕」（内容张冠李戴），需要登录 + 官方库
- AI 直接字幕生成笔记，往往**写得像给懂的人看的**，对小白一点不友好

bili-learn 把这一整条链固定下来：

```
① 搜索（按播放量排名，显示 排名/标题/UP主/时长/播放/BV）
② 下载字幕（AI字幕/CC字幕 → 本地 md）
③ 字幕质量检查（乱码 / 重复 / 分P缺口）
④ 写笔记（小白第一遍模板；可选 多老师合并取优）
⑤ 可读性评分（100 分制评分卡 + 小白 6 问）
```

## 安装

**方式 A：作为 skill（推荐）**

```bash
# 手动：把本仓库放进 skill 目录（目录名 bili-learn）
# Claude Code / Codex / Cursor 等各自有 skills 目录，放进去重启即可
```

**方式 B：直接命令行用**

```bash
# 1. 装依赖（任意 python ≥ 3.10；建议单独 venv）
uv venv && uv pip install -r requirements.txt
# 或： pip install -r requirements.txt

# 2. 第一次扫码登录（会生成二维码图片，用 B站 App 扫）
python scripts/bili_learn.py login

# 3. 看登录状态
python scripts/bili_learn.py status
```

> Windows 下中文乱码时，先设：`set PYTHONIOENCODING=utf-8` 和 `set PYTHONUTF8=1`（PowerShell 用 `$env:`）。
> 登录凭证存在 `~/.bilibili-cli/credential.json`，**不要提交它**。

## 用法（五步）

```bash
# ① 搜索：默认按「最多播放」排名，列出候选
python scripts/bili_learn.py search "数字逻辑 EDA" --n 10
#   --order click|totalrank|dm|pubdate|stow

# ② 下载字幕：支持一次多个 BV；--p 指定分P范围
python scripts/bili_learn.py download BV1A3411z7Mf --p 1-3 --title 数电
python scripts/bili_learn.py download BV1A3411z7Mf BV1NE411r7dr --p 1

# ③ 字幕检查：乱码 / 重复 / 分P编号缺口（可一次多个目录）
python scripts/qa_sub.py "桌面/B站字幕/课程A" "桌面/B站字幕/课程B" --report

# ④-B 多老师合并输入包（可选）
python scripts/prep_merge.py "目录A" "目录B" --out "_merge_digest.md"

# ⑤ 笔记评分卡（100 分制；A 以上才能交）
python scripts/qa_note.py "桌面/B站字幕/课程A/_笔记_第1章.md"
```

字幕和笔记默认写到 `桌面/B站字幕/<课程名>/`；想换地方就设环境变量 `BILI_LEARN_OUT`。

## 评分卡（qa_note.py）

满分 100，6 项：

| 分项 | 满分 | 检查 |
|---|---:|---|
| A 结构 | 20 | 九个结构块齐不齐 |
| B 小白化 | 25 | 第一节不上公式/英文；段落人话开头；每个知识点有数字例子 + 坑 |
| C 引导式 | 15 | 有 `> [!答案]-` 折叠、不过量 |
| D 反模板化 | 15 | 禁止 ①②③④ 🧭 🙋 这类标签词 |
| E 不跳步 | 10 | 禁止「同理可得 / 显然 / 由上题」 |
| F 篇幅 | 15 | 500～12000 字；知识点 2～12 个 |

等级：S ≥ 90 / A ≥ 80 / B ≥ 70 / C ≥ 60 / D < 60。`--json` 输出机器可读结果。
评分只是硬指标，最终还要对照 SKILL 里的「小白 6 问」读一遍。

## 目录

```
bili-learn/
├── SKILL.md              # 五步工作流 SOP（给 AI 看）
├── README.md
├── requirements.txt
├── scripts/
│   ├── bili_learn.py     # 搜索 / 下载 / 登录 / 状态
│   ├── qa_sub.py         # 字幕质量检查
│   ├── qa_note.py        # 笔记可读性评分卡
│   └── prep_merge.py     # 多来源合并输入包
└── templates/
    ├── 通用模板.md        # 小白第一遍版（固定）
    └── 合并模板.md        # 多老师取优版
```

## 注意

- 字幕只抓**有字幕的**视频（AI 字幕或 CC）；无字幕的视频会提示「无字幕」并跳过
- 搜索结果的「课程卡片」（无 BV 号）自动略过（抓不了字幕）
- 字幕是 B 站 AI 字幕原文：**没有标点、一句一行**，写笔记时自己断句
- 请遵守 B 站使用条款，仅用于个人学习

## License

MIT
