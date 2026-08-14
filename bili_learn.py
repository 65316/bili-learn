# -*- coding: utf-8 -*-
"""bili-learn：B站学习字幕工具（搜索→你选→下载字幕，AI友好）

用法：
    python bili_learn.py login                扫码登录（二维码自动续期）
    python bili_learn.py status               查看登录状态
    python bili_learn.py search 关键词        搜索视频（列出候选让你选）
    python bili_learn.py download BV号 [--p 1-3] [--title 课程名]  下载字幕到桌面
"""
import argparse
import asyncio
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, r"C:\Users\luo\AppData\Roaming\uv\tools\bilibili-cli\Lib\site-packages")

import aiohttp
from bilibili_api import Credential, search, user, video

BASE_DIR = Path.home() / "Desktop" / "B站字幕"          # 主存放：桌面
BACKUP_BASE = Path(__file__).parent / "B站字幕"          # 备份：项目目录
CRED_FILE = Path.home() / ".bilibili-cli" / "credential.json"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"


# ---------------- 登录 ----------------

def http_get(url: str, with_cookie: bool = True) -> tuple[dict, dict]:
    headers = {"User-Agent": UA}
    if with_cookie:
        cred = load_cred_raw()
        headers["Cookie"] = f"SESSDATA={cred.get('sessdata','')}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8")), dict(r.headers)


def load_cred_raw() -> dict:
    if not CRED_FILE.exists():
        return {}
    return json.loads(CRED_FILE.read_text(encoding="utf-8"))


def load_cred() -> Credential:
    raw = load_cred_raw()
    return Credential(
        sessdata=raw.get("sessdata", ""),
        bili_jct=raw.get("bili_jct", ""),
        buvid3=raw.get("buvid3", ""),
        buvid4=raw.get("buvid4", ""),
        dedeuserid=raw.get("dedeuserid", ""),
        ac_time_value=raw.get("ac_time_value", ""),
    )


def qr_login():
    """扫码登录：二维码过期自动续期，登录成功后从 Set-Cookie 抓凭证"""
    try:
        import qrcode
    except ImportError:
        print("缺少 qrcode 库，请先 pip install qrcode")
        sys.exit(1)
    png = Path(__file__).parent / "bili_qr.png"
    print("二维码已生成（每3分钟自动换新，请用B站App扫码），等待扫码...")
    while True:
        body, _ = http_get(
            "https://passport.bilibili.com/x/passport-login/web/qrcode/generate",
            with_cookie=False,
        )
        if body.get("code") != 0:
            time.sleep(3)
            continue
        key = body["data"]["qrcode_key"]
        img = qrcode.make(body["data"]["url"])
        img.save(png)
        print("QR_REFRESHED ->", png)
        while True:
            r, headers = http_get(
                f"https://passport.bilibili.com/x/passport-login/web/qrcode/poll?qrcode_key={key}&source=main_web",
                with_cookie=False,
            )
            data = r.get("data", {})
            inner = data.get("code", 86101)  # 真实状态在内层 data.code
            if inner == 0:
                cookies = {}
                for k, v in headers.items():
                    if k.lower() == "set-cookie":
                        for part in v.split(","):
                            if "=" in part:
                                ck, _, rest = part.strip().partition("=")
                                cookies[ck.strip()] = rest.split(";")[0]
                payload = {
                    "sessdata": cookies.get("SESSDATA", ""),
                    "bili_jct": cookies.get("bili_jct", ""),
                    "dedeuserid": cookies.get("DedeUserID", ""),
                    "ac_time_value": data.get("refresh_token", ""),
                    "buvid3": "", "buvid4": "",
                    "saved_at": time.time(),
                }
                CRED_FILE.parent.mkdir(parents=True, exist_ok=True)
                CRED_FILE.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
                print("LOGIN_SUCCESS sessdata_len:", len(payload["sessdata"]))
                return
            elif inner == 86038:
                break  # 过期，重新生成
            time.sleep(2)


def status():
    if not CRED_FILE.exists() or not load_cred_raw().get("sessdata"):
        print("not_authenticated：尚未登录，请先运行 python bili_learn.py login")
        return
    cred = load_cred()
    try:
        info = asyncio.run(user.get_self_info(cred))
        print(f"authenticated: true")
        print(f"账号: {info.get('name','?')} (Lv{info.get('level',0)})")
        print(f"凭证: {CRED_FILE}")
    except Exception as e:
        print("登录态失效或网络错误:", e)


# ---------------- 搜索 ----------------

def clean_title(t: str) -> str:
    return re.sub(r"<[^>]+>", "", t or "").strip()


def do_search(keyword: str, max_n: int = 8):
    res = asyncio.run(search.search_by_type(keyword, search.SearchObjectType.VIDEO, page_size=max_n))
    items = res.get("result", [])
    print(f"共 {res.get('numResults', '?')} 个结果，展示前 {len(items)} 个：\n")
    for i, it in enumerate(items, 1):
        print(f"[{i}] {clean_title(it.get('title',''))}")
        print(f"    UP主: {it.get('author','')} | 播放: {it.get('play','')} | 时长: {it.get('duration','')}")
        print(f"    BV号: {it.get('bvid','')}")
        print()


# ---------------- 下载 ----------------

def clean_name(name: str) -> str:
    return re.sub(r'[\\/:*?"<>|]', "_", name or "").strip()


def do_download(bvid: str, p_range: str, title_hint: str = ""):
    cred = load_cred()
    v = video.Video(bvid=bvid, credential=cred)

    async def run():
        pages = await v.get_pages()
        if p_range:
            parts = [int(x) for x in p_range.split("-")]
            start, end = (parts[0], parts[1]) if len(parts) > 1 else (parts[0], parts[0])
            targets = [p for p in pages if start <= p["page"] <= end]
        else:
            targets = pages[:3] if len(pages) > 1 else pages

        info = await v.get_info()
        course = clean_name(title_hint or info.get("title", bvid))[:40]
        out_dir = BASE_DIR / course
        backup_dir = BACKUP_BASE / course
        out_dir.mkdir(parents=True, exist_ok=True)
        backup_dir.mkdir(parents=True, exist_ok=True)
        print(f"保存到: {out_dir}")
        print(f"备份到: {backup_dir}")
        print(f"该视频共 {len(pages)} 个分P，本次下载 {len(targets)} 个\n")

        async with aiohttp.ClientSession() as session:
            for p in targets:
                cid = p["cid"]
                part = clean_name(p.get("part", f"P{p['page']}"))
                try:
                    player = await v.get_player_info(cid=cid)
                except Exception as e:
                    print(f"P{p['page']} [{part}] 播放器信息失败: {e}")
                    continue
                subs = player.get("subtitle", {}).get("subtitles", [])
                if not subs:
                    print(f"P{p['page']} [{part}] 无字幕")
                    continue
                sub = next((s for s in subs if "zh" in s.get("lan", "").lower()), subs[0])
                url = sub.get("subtitle_url", "")
                if not url:
                    print(f"P{p['page']} [{part}] 字幕地址为空，跳过")
                    continue
                if url.startswith("//"):
                    url = "https:" + url
                async with session.get(url) as r:
                    data = await r.json(content_type=None)
                text = "\n".join(x.get("content", "") for x in data.get("body", []))
                name = f"P{p['page']}_{part}.md"
                content = f"# P{p['page']} {part}\n\n来源：https://www.bilibili.com/video/{bvid}\n\n{text}"
                (out_dir / name).write_text(content, encoding="utf-8")
                (backup_dir / name).write_text(content, encoding="utf-8")
                print(f"P{p['page']} [{part}] 字幕 {len(text)} 字 ✅ -> 桌面 + 项目备份")

        print("\n完成！")

    asyncio.run(run())


# ---------------- 主入口 ----------------

def main():
    parser = argparse.ArgumentParser(description="bili-learn：B站学习字幕工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_login = sub.add_parser("login", help="扫码登录")
    p_login.set_defaults(fn=lambda a: qr_login())

    p_status = sub.add_parser("status", help="查看登录状态")
    p_status.set_defaults(fn=lambda a: status())

    p_search = sub.add_parser("search", help="搜索视频")
    p_search.add_argument("keyword")
    p_search.set_defaults(fn=lambda a: do_search(a.keyword))

    p_dl = sub.add_parser("download", help="下载字幕")
    p_dl.add_argument("bvid")
    p_dl.add_argument("--p", default="", help="分P范围，如 1-3")
    p_dl.add_argument("--title", default="", help="保存目录名（可选）")
    p_dl.set_defaults(fn=lambda a: do_download(a.bvid, a.p, a.title))

    args = parser.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
