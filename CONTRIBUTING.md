# 参与贡献

欢迎提 Issue / PR。几条约定：

## 提 Issue

- **bug**：贴出你运行的命令 + 报错（或截图）、系统、Python 版本
- **新需求**：先说清想解决什么问题，再提建议做法

## 提 PR

- 只动一件事；提交说明写清「改了什么、为什么」
- 脚本改完请在本地跑一遍；`qa_note.py` / `qa_sub.py` 的改动加示例输出
- 新模板放 `templates/`，新脚本放 `scripts/`，文件名用小写加下划线
- 不要提交 `credential.json`、`__pycache__/`、下载的字幕或笔记
- 提交信息用中文或英文都行

## 提交前的自检

```bash
python -m py_compile scripts/*.py
python scripts/qa_note.py "你的样例笔记.md"
```

与你的改动无关的大范围格式化请分开提交。
