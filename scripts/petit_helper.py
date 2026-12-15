#!/usr/bin/env python3
"""
Petit Planet (星布谷地) Advisor CLI helper.
Zero-dependency Python 3 script querying:
1. XingGuang Station (xbgd.sanha2333.cn) public JSON APIs (no login required)
2. Gameta.gg Petit Planet zh-hans SSR wiki pages (only with prior written permission)
3. PetitMaker (petitmaker.com.cn) changelog & local JSON map inspection
"""

import argparse
import gzip
import html
import http.client
import json
import re
import ssl
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict

UA = "PetitPlanetHelper/1.0 (+https://github.com/AusertDream/petit-planet-helper)"
XBG_HOME = "https://xbgd.sanha2333.cn/"
XBG_BASE = "https://xbgd.sanha2333.cn/api"
GAMETA_BASE = "https://gameta.gg/petit-planet/zh-hans"
PETITMAKER_BASE = "https://petitmaker.com.cn"

GAMETA_SECTIONS = {
    "recipes": "recipes/",
    "fish": "fish/",
    "bugs": "bugs/",
    "shore-creatures": "shore-creatures/",
    "crops": "crops/",
    "flowers": "flowers/",
    "furniture": "furniture/",
    "clothes": "clothes/",
    "outfits": "outfits/",
    "materials": "materials/",
    "neighbors": "neighbors/",
    "trees": "trees/",
    "codes": "codes/",
    "guides": "guides/",
    "events": "events/",
    "starsea-map": "starsea-map/",
    "luca-arbor": "luca-arbor/",
    "greenmarket": "greenmarket/",
}


def http_get(url: str, timeout: int = 20, max_bytes: int = 600000) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept-Encoding": "gzip",
            "Connection": "close",
        },
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            encoding = (resp.headers.get("Content-Encoding") or "").lower()
            try:
                raw = resp.read(max_bytes)
            except http.client.IncompleteRead as e:
                raw = e.partial
            if encoding == "gzip":
                try:
                    raw = gzip.decompress(raw)
                except OSError:
                    pass
            return raw.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} fetching {url}") from e
    except Exception as e:
        raise RuntimeError(f"Request failed for {url}: {e}") from e


def is_url_reachable(url: str, timeout: int = 8) -> bool:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Connection": "close"},
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return 200 <= getattr(resp, "status", 200) < 400
    except Exception:
        return False


def xbg_get(path: str, params: dict | None = None) -> tuple[dict, str]:
    url = f"{XBG_BASE}{path}"
    if params:
        clean = {k: v for k, v in params.items() if v is not None and v != ""}
        if clean:
            url += "?" + urllib.parse.urlencode(clean)
    raw = http_get(url)
    data = json.loads(raw)
    if not data.get("success", True):
        raise RuntimeError(f"API error: {data}")
    return data.get("data", data), url


def cmd_veg(args: argparse.Namespace) -> None:
    params = {"type": "vegetable_price", "page": 1, "limit": args.limit}
    if args.crop:
        params["search"] = args.crop
    data, api_url = xbg_get("/tickets", params)
    tickets = data.get("tickets", [])

    grouped = defaultdict(list)
    for t in tickets:
        likes = int(t.get("likes") or 0)
        if likes < args.min_likes:
            continue
        crop = (t.get("related_name") or "").strip()
        val = t.get("related_value")
        if not crop and t.get("crops_data"):
            parts = str(t["crops_data"]).split(":")
            if len(parts) == 2:
                crop = parts[0].strip()
                try:
                    val = float(parts[1].strip())
                except ValueError:
                    val = None
        if not crop:
            crop = "未分类"
        if args.crop and args.crop not in crop and args.crop not in str(t.get("title", "")):
            continue
        grouped[crop].append({
            "price": val,
            "star_code": t.get("star_code") or "",
            "author": t.get("author_name") or "",
            "likes": likes,
            "published_at": t.get("published_at") or t.get("created_at") or "",
            "title": t.get("title") or "",
        })

    summary = {}
    for crop, rows in grouped.items():
        rows.sort(key=lambda r: (r["price"] if r["price"] is not None else -1, r["likes"]), reverse=True)
        prices = [r["price"] for r in rows if isinstance(r["price"], (int, float))]
        summary[crop] = {
            "count": len(rows),
            "max_price": max(prices) if prices else None,
            "median_price": statistics.median(prices) if prices else None,
            "top_offers": rows[: args.top],
        }

    out = {
        "source": "星光小站 (xbgd.sanha2333.cn)",
        "verify_url": XBG_HOME,
        "api_url": api_url,
        "verify_hint": "星光小站为单页应用，请直接打开 verify_url 进入菜价看板按作物或星空码核对；不要拼接 /ticket/<id> 深链",
        "refresh_note": "菜价每日北京时间 12:00 与 20:00 清空刷新，用户自发提交，优先参考高点赞记录",
        "total_fetched": len(tickets),
        "crops": summary,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def cmd_market(args: argparse.Namespace) -> None:
    endpoint_map = {
        "shop": "/shop/shop/items",
        "consignment": "/shop/consignment/items",
        "wanted": "/shop/wanted/items",
    }
    path = endpoint_map[args.kind]
    params = {"page": 1, "limit": args.limit}
    if args.query:
        params["search"] = args.query
    data, api_url = xbg_get(path, params)
    items = data.get("items", [])
    cleaned = []
    for it in items:
        cleaned.append({
            "item_name": it.get("item_name"),
            "item_count": it.get("item_count"),
            "price": it.get("price"),
            "category": it.get("catalog_category"),
            "subcategory": it.get("catalog_subcategory"),
            "star_code": it.get("star_code"),
            "author": it.get("author_name"),
            "likes": it.get("likes", 0),
            "notes": it.get("notes") or it.get("description"),
            "status": it.get("status"),
            "created_at": it.get("created_at"),
        })
    print(json.dumps({
        "source": f"星光小站 {args.kind}",
        "verify_url": XBG_HOME,
        "api_url": api_url,
        "verify_hint": "请直接打开 verify_url 在对应交易/商店看板按物品名或星空码核对",
        "count": len(cleaned),
        "items": cleaned,
    }, ensure_ascii=False, indent=2))


def cmd_flowers(args: argparse.Namespace) -> None:
    data, api_url = xbg_get("/featured-flowers", {"page": 1, "limit": args.limit})
    items = data.get("items", [])
    if args.query:
        items = [it for it in items if args.query in str(it.get("flower", ""))]
    print(json.dumps({
        "source": "星光小站特色花卉",
        "verify_url": XBG_HOME,
        "api_url": api_url,
        "count": len(items),
        "items": items,
    }, ensure_ascii=False, indent=2))


def cmd_qa(args: argparse.Namespace) -> None:
    params = {"type": "qa_help", "page": 1, "limit": args.limit}
    if args.query:
        params["search"] = args.query
    data, api_url = xbg_get("/tickets", params)
    tickets = [
        {
            "id": t.get("id"),
            "title": t.get("title"),
            "content": (t.get("content") or "")[:300],
            "reply_count": t.get("reply_count", 0),
            "published_at": t.get("published_at"),
        }
        for t in data.get("tickets", [])
    ]
    print(json.dumps({
        "source": "星光小站星谷互助",
        "verify_url": XBG_HOME,
        "api_url": api_url,
        "verify_hint": "请打开 verify_url 进入星谷互助板块按标题关键词查看原帖",
        "count": len(tickets),
        "tickets": tickets,
    }, ensure_ascii=False, indent=2))


def cmd_catalog(args: argparse.Namespace) -> None:
    data, api_url = xbg_get("/shop/item-catalog/search", {"q": args.query})
    print(json.dumps({
        "source": "星光小站物品目录",
        "verify_url": XBG_HOME,
        "api_url": api_url,
        "items": data.get("items", []),
    }, ensure_ascii=False, indent=2))


def strip_html(raw_html: str) -> str:
    text = re.sub(r"<script.*?</script>", " ", raw_html, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<(br|p|div|li|tr|h[1-6])[^>]*>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def cmd_wiki(args: argparse.Namespace) -> None:
    sub = GAMETA_SECTIONS.get(args.section)
    if not sub:
        raise RuntimeError(f"Unknown section '{args.section}'. Choose from: {', '.join(sorted(GAMETA_SECTIONS))}")
    url = f"{GAMETA_BASE}/{sub}"
    raw = http_get(url, max_bytes=1200000)

    pattern = re.compile(r'<a[^>]+href="(/petit-planet/zh-hans/[^"#?]+)"[^>]*>(.*?)</a>', re.S | re.I)
    entries = []
    seen = set()
    for href, inner in pattern.findall(raw):
        if not href.startswith(f"/petit-planet/zh-hans/{sub}") or href == f"/petit-planet/zh-hans/{sub}":
            continue
        label = re.sub(r"<[^>]+>", " ", inner)
        label = re.sub(r"\s+", " ", html.unescape(label)).strip()
        if not label or href in seen:
            continue
        seen.add(href)
        if args.query and args.query.lower() not in label.lower() and args.query.lower() not in href.lower():
            continue
        entries.append({"label": label[:160], "url": f"https://gameta.gg{href}"})

    entries = entries[: args.limit]
    if args.verify_links:
        for entry in entries[:5]:
            entry["reachable"] = is_url_reachable(entry["url"])

    text_lines = strip_html(raw).splitlines()
    matched_lines = []
    if args.query:
        q_low = args.query.lower()
        for ln in text_lines:
            if q_low in ln.lower():
                matched_lines.append(ln[:200])

    print(json.dumps({
        "source": url,
        "verify_url": url,
        "link_note": "优先向用户提供 verify_url（分类列表，内容以实际页面为准）；单条详情页可能触发 Gameta 边缘 SSR 500，仅在 --verify-links 返回 reachable=true 时附带详情链接",
        "section": args.section,
        "query": args.query,
        "matched_entries": entries,
        "matched_text_lines": matched_lines[: args.limit],
    }, ensure_ascii=False, indent=2))


def cmd_wiki_page(args: argparse.Namespace) -> None:
    if not args.url.startswith("https://gameta.gg/petit-planet/"):
        raise RuntimeError("Only gameta.gg/petit-planet/ HTML pages are allowed.")
    if "/api/" in args.url:
        raise RuntimeError("Refusing to call /api/ path per robots.txt.")
    raw = http_get(args.url, max_bytes=600000)
    clean = strip_html(raw)
    print(clean[: args.max_chars])


def cmd_petitmaker(args: argparse.Namespace) -> None:
    if args.inspect_map:
        with open(args.inspect_map, "r", encoding="utf-8") as f:
            obj = json.load(f)
        summary = {
            "file": args.inspect_map,
            "verify_url": f"{PETITMAKER_BASE}/",
            "top_level_keys": list(obj.keys()) if isinstance(obj, dict) else type(obj).__name__,
        }
        if isinstance(obj, dict):
            for k in ("version", "formatVersion", "name", "width", "height"):
                if k in obj:
                    summary[k] = obj[k]
            for k, v in obj.items():
                if isinstance(v, list):
                    summary[f"{k}_count"] = len(v)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    url = f"{PETITMAKER_BASE}/zh/changelog/"
    raw = http_get(url, max_bytes=200000)
    clean = strip_html(raw)
    print(f"[verify_url] {url}\n\n" + clean[: args.max_chars])


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="云果小助手 · Yunguo Helper (Petit Planet)")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_veg = sub.add_parser("veg", help="查询星光小站今日菜价")
    p_veg.add_argument("--crop", default="", help="筛选作物名，如 胡萝卜/小麦/番茄")
    p_veg.add_argument("--limit", type=int, default=50, help="拉取条数，默认50")
    p_veg.add_argument("--min-likes", type=int, default=0, help="最低点赞过滤")
    p_veg.add_argument("--top", type=int, default=5, help="每种作物展示Top N")
    p_veg.set_defaults(func=cmd_veg)

    for kind, help_txt in [
        ("shop", "查询格连商店在售商品"),
        ("consignment", "查询寄售物品"),
        ("wanted", "查询求购物品"),
    ]:
        pm = sub.add_parser(kind, help=help_txt)
        pm.add_argument("--query", default="", help="关键词搜索")
        pm.add_argument("--limit", type=int, default=15, help="返回条数")
        pm.set_defaults(func=cmd_market, kind=kind)

    p_fl = sub.add_parser("flowers", help="查询特色花卉种子")
    p_fl.add_argument("--query", default="", help="花名过滤")
    p_fl.add_argument("--limit", type=int, default=20)
    p_fl.set_defaults(func=cmd_flowers)

    p_qa = sub.add_parser("qa", help="查询星谷互助问答")
    p_qa.add_argument("--query", default="", help="关键词")
    p_qa.add_argument("--limit", type=int, default=10)
    p_qa.set_defaults(func=cmd_qa)

    p_cat = sub.add_parser("catalog", help="搜索物品标准名称")
    p_cat.add_argument("--query", required=True, help="关键词")
    p_cat.set_defaults(func=cmd_catalog)

    p_wk = sub.add_parser("wiki", help="查询 Gameta.gg 星布谷地中文百科")
    p_wk.add_argument("--section", required=True, choices=sorted(GAMETA_SECTIONS.keys()))
    p_wk.add_argument("--query", default="", help="关键词过滤")
    p_wk.add_argument("--limit", type=int, default=15)
    p_wk.add_argument("--verify-links", action="store_true", help="探测前5条详情页是否返回HTTP 200")
    p_wk.set_defaults(func=cmd_wiki)

    p_wp = sub.add_parser("wiki-page", help="读取 Gameta.gg 单条百科详情页")
    p_wp.add_argument("--url", required=True)
    p_wp.add_argument("--max-chars", type=int, default=4000)
    p_wp.set_defaults(func=cmd_wiki_page)

    for wiki_parser in (p_wk, p_wp):
        wiki_parser.add_argument(
            "--gameta-permission", action="store_true",
            help="仅在已取得 Gameta 涵盖本次自动访问的书面许可时确认",
        )

    p_pm = sub.add_parser("petitmaker", help="查看谷地工坊最新建造规则更新或解析本地JSON地图")
    p_pm.add_argument("--inspect-map", default="", help="本地导出的谷地工坊JSON路径")
    p_pm.add_argument("--max-chars", type=int, default=3500)
    p_pm.set_defaults(func=cmd_petitmaker)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.cmd in ("wiki", "wiki-page") and not args.gameta_permission:
        parser.error(
            "Gameta 自动访问须事先取得书面许可（https://gameta.gg/terms/）。"
            "请手动查阅 https://gameta.gg/petit-planet/zh-hans/"
        )
    try:
        args.func(args)
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
