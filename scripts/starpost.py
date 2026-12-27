"""Private drafts and two-person review for XingGuang community notices."""
import argparse
import ctypes
import getpass
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import sys
import tempfile
import time
import unicodedata
from datetime import datetime, timedelta, timezone

TYPES = {"veg": "今日菜价", "shop": "格连商店", "consignment": "寄售物品", "wanted": "求购物品"}
CROP_NAME = re.compile(r"[\u4e00-\u9fff]{1,15}")
CROP_LIMIT = 9999
SALE_PRICE = (1, 99_999_999)
NOTES_LIMIT = 40
BEIJING = timezone(timedelta(hours=8))
TTL = 300
ROOT = Path(__file__).resolve().parents[1]


class Stop(Exception):
    pass


def need(condition, reason):
    if not condition:
        raise Stop(reason)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def fingerprint(data):
    return hashlib.sha256(data if isinstance(data, bytes) else canonical(data)).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    need(len(obj) == len(pairs), "JSON 有重复键")
    return obj


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def private_dir():
    # Both the repo and its bot-local installation use the owning workspace.
    scope = next((p for p in ROOT.parents if p.name == "workspace"), ROOT)
    home = Path(os.environ["LOCALAPPDATA"]) if os.name == "nt" else Path.home() / ".local/share"
    path = home / "YunguoHelper" / fingerprint(str(scope))[:20]
    outside(path)
    if not path.is_dir():
        path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name != "nt":
        need(path.stat().st_uid == os.getuid() and not path.stat().st_mode & 0o077, "私有目录权限需为 700")
    return path


def outside(path):
    p = path.resolve()
    need(not p.is_relative_to(ROOT) and not any((a / ".git").exists() for a in (p, *p.parents)),
         "请使用 Git 仓库和技能目录以外的个人路径")


def protect(raw, decrypt=False):
    if os.name != "nt":
        return raw

    class Blob(ctypes.Structure):
        _fields_ = [("size", ctypes.c_uint32), ("data", ctypes.c_void_p)]

    buf = ctypes.create_string_buffer(raw)
    src, dst = Blob(len(raw), ctypes.addressof(buf)), Blob()
    api = ctypes.windll.crypt32
    fn = api.CryptUnprotectData if decrypt else api.CryptProtectData
    need(fn(ctypes.byref(src), None, None, None, None, 1, ctypes.byref(dst)), "Windows 个人加密失败")
    try:
        return ctypes.string_at(dst.data, dst.size)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(dst.data))


def write_private(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def code(value):
    need(isinstance(value, str) and re.fullmatch(r"(?=.*[A-Za-z])[A-Za-z0-9]{8}", value),
         "星空码须为 8 位字母数字且含字母")
    return value


def mask(value):
    return value[:1] + "******" + value[-1:]


def profile(home, action, value=None):
    p = home / "star.bin"
    if action == "clear":
        p.unlink(missing_ok=True)
        return "已清除本地星空码"
    if action == "set":
        write_private(p, protect(code(value).encode()))
    need(p.is_file() and not p.is_symlink(), "未保存个人星空码")
    return code(protect(p.read_bytes(), True).decode())


def word(value, title, limit=15):
    need(isinstance(value, str) and value and value.strip() == value
         and all(unicodedata.category(c)[0] != "C" for c in value)
         and len(value.encode("utf-16-le")) <= 2 * limit
         and not re.search(r"[<>]|https?://", value, re.I), title + f"须为 1–{limit} 个 UTF-16 单元，不含控制符或网址")
    return value


def validate(post, home=None):
    need(type(post) is dict and set(post) == {"type", "groups"}, "每张表需要 type 和 groups")
    kind, groups = post["type"], post["groups"]
    need(kind in TYPES and isinstance(groups, list) and 1 <= len(groups) <= (1 if kind == "wanted" else 60),
         "类型或组数不符，求购每表一组，其余最多 60 组")
    seen = set()
    for g in groups:
        allowed = {"code", "nickname", "uid", "items"} | ({"link", "confirm_only"} if kind == "wanted" else set())
        if kind == "consignment":
            allowed.add("notes")
        need(type(g) is dict and {"code", "items"} <= set(g) <= allowed, "组字段不符")
        if g["code"] == "@me" and home is not None:
            g["code"] = profile(home, "get")
        key = code(g["code"]).upper()
        need(key not in seen, "同一表星空码重复，请合并后复核")
        seen.add(key)
        if "nickname" in g:
            word(g["nickname"], "昵称")
        if "notes" in g:
            word(g["notes"], "寄售备注", NOTES_LIMIT)
        if "uid" in g:
            need(isinstance(g["uid"], str) and re.fullmatch("[0-9]{9}", g["uid"]), "UID 须为九位数字字符串")
        if kind == "wanted":
            need(type(g.setdefault("confirm_only", False)) is bool, "确认后显示星空码须为布尔值")
        if "link" in g:
            need(isinstance(g["link"], str) and re.fullmatch(
                r"(?:https://www\.miyoushe\.com/sr/article/)?[0-9]+", g["link"]), "米游社帖子链接或数字 ID 无效")
        items = g["items"]
        need(isinstance(items, list) and items and (kind != "wanted" or len(items) == 1),
             "须有物品，求购每表仅一个物品")
        need(kind != "veg" or len(items) <= 3, "每组最多三种作物")
        names = set()
        for item in items:
            required = {"name"} | {"veg": {"price"}, "consignment": {"qty"}}.get(kind, set())
            optional = {"price"} if kind == "consignment" else set()
            need(type(item) is dict and required <= set(item) <= required | optional, "物品必填或选填字段不符")
            name = word(item["name"], "物品名")
            norm = unicodedata.normalize("NFKC", name).casefold()
            need(norm not in names, "组内物品重复")
            names.add(norm)
            if kind == "veg":
                need(CROP_NAME.fullmatch(name) and type(item["price"]) is int
                     and 1 <= item["price"] <= CROP_LIMIT, "作物名或单价格式不符，实际范围以当期表单为准")
            if kind == "consignment":
                need(type(item["qty"]) is int and 1 <= item["qty"] <= 99, "寄售数量须明确填写为 1–99 的整数")
                if "price" in item:
                    lo, hi = SALE_PRICE
                    need(type(item["price"]) is int and lo <= item["price"] <= hi,
                         f"寄售价须为 {lo}–{hi} 的整数，不填请省略 price")
    if kind == "veg":
        for g in groups:
            g["items"].sort(key=lambda item: item["name"])
    return post


def entries(post):
    for g in post["groups"]:
        for item in g["items"]:
            yield (post["type"], g["code"].upper(), unicodedata.normalize("NFKC", item["name"]).casefold())


def source(path):
    need(path.is_file() and path.stat().st_size > 0, "原图缺失")
    raw = path.read_bytes()
    need(raw.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"RIFF")), "原图须为 PNG、JPEG 或 WebP")
    return {"path": str(path.resolve()), "sha256": fingerprint(raw)}


def load(path, home):
    outside(path)
    obj = parse(path.read_text(encoding="utf-8-sig"))
    need(type(obj) is dict and set(obj) <= {"text", "images", "posts"}, "草稿字段错误")
    text, images, posts = obj.get("text", ""), obj.get("images", []), obj.get("posts")
    need(isinstance(text, str) and type(images) is list and (text.strip() or images), "缺原始文字或图片")
    evidence = [source(path.parent / p) for p in images]
    need(type(posts) is list and posts, "缺 posts")
    seen = set()
    for post in posts:
        validate(post, home)
        for key in entries(post):
            need(key not in seen, "跨表重复，需人工检查")
            seen.add(key)
    return {"text": text, "images": evidence, "posts": posts}


def approval(batch, index):
    need(1 <= index <= len(batch["posts"]), "表序号无效")
    return fingerprint([batch, index])[:24]


def preview(batch):
    for i, p in enumerate(batch["posts"], 1):
        print(i, TYPES[p["type"]], "授权摘要", approval(batch, i))
        for j, g in enumerate(p["groups"], 1):
            if p["type"] == "wanted":
                print("  确认后显示星空码", "已勾选，仅确认收到的报名者可见" if g["confirm_only"]
                      else "未勾选，星空码可能公开")
            if p["type"] == "veg":
                print("  仅离线预检，填表时须匹配当期作物与价格区间")
            print("  组", j, mask(g["code"]), "选填", sorted(set(g) - {"items", "code", "confirm_only"}),
                  json.dumps(g["items"], ensure_ascii=False))
    print("仅社区信息。选填值与完整星空码须在个人环境对照确认，发布后可公开。")


def actor():
    ident = os.environ.get("CODEX_THREAD_ID", "")
    need(re.fullmatch("[0-9a-fA-F-]{32,36}", ident), "无法识别独立 Agent 线程，停止自动发布")
    return ident


def evidence_ok(case):
    for img in case["images"]:
        need(source(Path(img["path"])) == img, "原图变化")
    need(fingerprint(Path(case["shot"]).read_bytes()) == case["shot_hash"], "表单截图变化")
    need(0 <= time.time() - case["time"] < TTL, "复核已过期")


def receipt(folder, case, observed, reviewer):
    evidence_ok(case)
    need(reviewer and reviewer != case["publisher"], "发布者不可自审")
    need(set(observed) == {"original", "form", "images", "clear", "index"} and observed["clear"] is True,
         "复核不完整或存在疑点")
    need(type(observed["index"]) is int and observed["index"] == case["index"]
         and observed["images"] == [x["sha256"] for x in case["images"]], "原图清单或组次不符")
    if case["actual"]["type"] == "wanted":
        form = observed["form"]
        need(isinstance(form, dict) and isinstance(form.get("groups"), list)
             and len(form["groups"]) == 1 and isinstance(form["groups"][0], dict)
             and "confirm_only" in form["groups"][0], "须明确复核星空码勾选状态")
    for side in ("original", "form"):
        need(canonical(validate(observed[side])) == canonical(case["actual"]), "原始证据、表单或授权内容不一致")
    key = (folder / "challenge").read_bytes()
    return reviewer + "." + hmac.digest(key, canonical([case, reviewer]), "sha256").hex()


def verify(case, token, key, current, current_shot, batch):
    evidence_ok(case)
    peer, _, tag = token.partition(".")
    need(re.fullmatch("[0-9a-fA-F-]{32,36}", peer) and peer != case["publisher"]
         and hmac.compare_digest(tag, hmac.digest(key, canonical([case, peer]), "sha256").hex()),
         "缺少有效的独立复核回执")
    need(approval(batch, case["index"]) == case["approval"] and current == case["actual"]
         and current == batch["posts"][case["index"] - 1]
         and fingerprint(current_shot) == case["shot_hash"], "授权、证据或表单变化，需重新复核")


def attempt_expiry(kind, now):
    """Exclusive end of this claim, as a Unix timestamp."""
    local = datetime.fromtimestamp(now, BEIJING)
    midnight = local.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = (midnight + timedelta(days=1)).timestamp()
    if kind == "veg":
        for hour in (12, 20):
            if local.hour < hour:
                return midnight.replace(hour=hour).timestamp()
    elif kind in ("consignment", "wanted"):
        return min(now + 2 * 3600, tomorrow)
    return tomorrow


def reserve(home, post):
    db = sqlite3.connect(home / "attempts.sqlite")
    try:
        with db:
            # Serialize first-use migration and the entire form, including expiry checks.
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS attempts (id TEXT PRIMARY KEY, expires_at REAL NOT NULL)")
            if "expires_at" not in {row[1] for row in db.execute("PRAGMA table_info(attempts)")}:
                # Legacy digests have no timestamp. Expire them without rotating the salt.
                db.execute("ALTER TABLE attempts ADD COLUMN expires_at REAL NOT NULL DEFAULT 0")
            db.execute("CREATE TABLE IF NOT EXISTS salt (id INTEGER PRIMARY KEY, value BLOB)")
            db.execute("INSERT OR IGNORE INTO salt VALUES(1,?)", (secrets.token_bytes(32),))
            salt = db.execute("SELECT value FROM salt WHERE id=1").fetchone()[0]
            now = time.time()
            expires_at = attempt_expiry(post["type"], now)
            db.execute("DELETE FROM attempts WHERE expires_at <= ?", (now,))
            for entry in entries(post):
                digest = hmac.digest(salt, canonical(entry), "sha256").hex()
                db.execute("INSERT INTO attempts (id, expires_at) VALUES (?, ?)", (digest, expires_at))
    except sqlite3.IntegrityError:
        raise Stop("当前防重时段内已尝试发布同类同码物品，请先检查我的发布，禁止自动重试") from None
    finally:
        db.close()


def gate(page, path, home, batch, index, approved):
    need(approved == approval(batch, index), "未获该表授权")
    post = batch["posts"][index-1]
    actual, screenshot = page.snapshot(post)
    need(actual == post, "网页与授权内容不符")
    with tempfile.TemporaryDirectory(dir=home, prefix="review-") as name:
        folder = Path(name)
        shot = folder / "form.png"
        shot.write_bytes(screenshot)
        key = secrets.token_bytes(32)
        (folder / "challenge").write_bytes(key)
        case = dict(time=time.time(), publisher=actor(), index=index, approval=approved,
                    text=batch["text"], images=batch["images"], actual=actual,
                    shot=str(shot), shot_hash=fingerprint(screenshot), nonce=secrets.token_hex(20))
        (folder / "case.json").write_bytes(canonical(case))
        print("等待独立复核，5 分钟有效", folder, flush=True)
        deadline = time.monotonic() + TTL
        while not (folder / "answer").is_file():
            need(time.monotonic() < deadline, "无独立复核回执，超时停止")
            time.sleep(0.4)
        token = (folder / "answer").read_text(encoding="ascii")
        new_batch = load(path, home)
        current, current_shot = page.snapshot(post)
        verify(case, token, key, current, current_shot, new_batch)
        reserve(home, post)
        evidence_ok(case)
        return page.submit(post)


def main():
    parser = argparse.ArgumentParser(description="云果小助手 · 星光小站社区发布")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("history")
    config = commands.add_parser("code")
    config.add_argument("mode", choices=["get", "set", "clear"])
    for name in ("preview", "post", "review", "deliver"):
        sub = commands.add_parser(name)
        sub.add_argument("path", type=Path)
        if name == "post":
            sub.add_argument("--index", type=int, required=True)
            sub.add_argument("--approved", required=True)
    a = parser.parse_args()
    home = private_dir()
    if a.action == "history":
        from starweb import history
        history(home)
        return
    if a.action == "code":
        if a.mode == "set":
            value = getpass.getpass("仅本人明确同意保存或替换时输入星空码：") if sys.stdin.isatty() else sys.stdin.readline().strip()
        else:
            value = None
        result = profile(home, a.mode, value)
        print(mask(result) if a.mode != "clear" else result)
        return
    path = a.path.resolve()
    if a.action in ("review", "deliver"):
        need(path.parent == home and path.name.startswith("review-"), "非本机复核目录")
        case = parse((path / "case.json").read_bytes())
        if a.action == "review":
            print(receipt(path, case, parse(sys.stdin.buffer.read()), actor()))
        else:
            need(actor() == case["publisher"], "仅原发布线程可转交回执")
            token = sys.stdin.readline().strip()
            need(not (path / "answer").exists(), "已交付")
            write_private(path / "answer", token.encode("ascii"))
        return
    batch = load(path, home)
    if a.action == "preview":
        preview(batch)
        return
    actor()
    need(hmac.compare_digest(a.approved, approval(batch, a.index)), "须先预览并取得该表具体授权")
    from starweb import Browser
    with Browser(home) as page:
        page.fill(batch["posts"][a.index-1])
        print(gate(page, path, home, batch, a.index, a.approved))


if __name__ == "__main__":
    sys.modules["starpost"] = sys.modules[__name__]
    try:
        main()
    except Stop as exc:
        sys.exit(str(exc))
    except Exception as exc:
        sys.exit("停止操作，勿重试。请检查文件、浏览器及我的发布。错误类型 " + type(exc).__name__)
