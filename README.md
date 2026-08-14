# bili-learn 🎓

**B站学习字幕工具**：搜索视频 → 你亲自选 → 下载字幕存桌面。专为"AI 辅助学习"场景设计，字幕只有几 KB 纯文本，不下载视频本体。

## 为什么有这个东西

想用 B站网课学习时，字幕比视频方便得多：几 KB 的文本，可以喂给任何 AI 整理成结构化笔记（概念/公式/代码/坑点），token 消耗极低。

本项目解决三个实际问题：
1. **搜索**：一条命令列出候选视频（标题/UP主/播放量/时长/BV号）
2. **选择权在你**：搜索完**必须由你确认**才下载，绝不自动下载
3. **字幕是真的**：B站对无签名请求会返回"蜜罐字幕"（内容张冠李戴），本项目用官方库 + WBI 签名接口拿到真实字幕

## 安装

```bash
# 1. 安装 bilibili-api-python 及相关依赖
pip install bilibili-api-python aiohttp qrcode pillow

# 2. 登录（二维码自动续期，过期不用重新跑，等新码即可）
python bili_learn.py login
```

> Windows 中文乱码时，先执行：`$env:PYTHONIOENCODING="utf-8"; $env:PYTHONUTF8="1"`

## 使用

```bash
# 查看登录状态
python bili_learn.py status

# 搜索视频（列 8 个候选给你选）
python bili_learn.py search 数据结构

# 下载字幕（你选好后，填 BV 号；合集默认前3P）
python bili_learn.py download BV1b7411N798 --p 1-3

# 指定保存目录名（可选）
python bili_learn.py download BV1b7411N798 --title 数据结构_王道
```

## 输出位置

| 位置 | 说明 |
|---|---|
| `~/Desktop/B站字幕/<课程名>/` | 主存放（字幕 md 文件） |
| 项目目录 `B站字幕/<课程名>/` | 自动备份一份 |

## 与 AI 配合（推荐工作流）

```
你说"帮我学数据结构"
  → python bili_learn.py search 数据结构     （AI 执行，0 token）
  → 你挑选视频                                （下载前必问你）
  → python bili_learn.py download BV号 --p 1-3 （AI 执行，0 token）
  → 把字幕 md 喂给 AI："按教学笔记格式整理"     （唯一花 token 的环节）
```

## 技术说明

- 搜索：B站 `search_by_type` 接口，无需登录
- 字幕：`bilibili-api-python` 库 + WBI 签名接口（`x/player/wbi/v2`）获取真实字幕 URL，绕过蜜罐
- 登录：直连 passport 接口，扫码成功后从**响应头 Set-Cookie** 解析凭证（新版接口不再把 cookies 放 url 里），凭证存 `~/.bilibili-cli/credential.json`
- 凭证文件已 gitignore，不会上传，隐私安全

## 常见问题

**Q: 字幕下载出来内容不对（讲的是别的视频）？**
A: 那是 B站防爬的蜜罐字幕。确认你用的本项目的 download（走 WBI 签名接口），不要手动拼老接口请求。

**Q: 某分P没有字幕？**
A: 部分视频没有 AI 字幕，会提示"无字幕"并跳过，不影响其他分P。

## 免责声明

本项目仅用于个人学习交流。请尊重 UP 主版权，字幕内容请勿二次传播牟利。
