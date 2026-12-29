"""Playwright adapter. Only operate the ordinary visible form, never a write API."""
import re
import sys
from starpost import TYPES, CROP_NAME, CROP_LIMIT, NOTES_LIMIT, SALE_PRICE, Stop, need, validate

URL = "https://xbgd.sanha2333.cn/submit"


def history(home):
    """Open the dedicated profile for manual checks. No automated interaction."""
    need((home / "site-profile").is_dir(), "还没有本机发布浏览器记录")
    if (home / "browserlib").is_dir():
        sys.path.insert(0, str(home / "browserlib"))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        context = pw.chromium.launch_persistent_context(home / "site-profile", channel="chrome", headless=False)
        context.pages[0].goto("https://xbgd.sanha2333.cn/profile", wait_until="domcontentloaded")
        context.wait_for_event("close", timeout=0)


ORDER = {
    "veg": ("code", "uid", "nickname"),
    "shop": ("code", "uid", "nickname"),
    "consignment": ("nickname", "code", "uid", "notes"),
    "wanted": ("code", "confirm_only", "nickname", "uid"),
}
CONFIRM_LABEL = "确认后显示星空码勾选后只有被你点「确认收到」的那位报名者能看到你的星空码。"
LABELS = {"confirm_only": CONFIRM_LABEL,
          "code": "星空码", "uid": "UID", "nickname": "昵称", "name": "物品名称",
          "notes": "备注", "link": "米游社帖子链接"}
MAX_LENGTH = {"code": 8, "uid": 9, "name": 15, "qty": 2, "notes": NOTES_LIMIT}
# The in-form demand filters also use aria-pressed. Only the outer tabs select a post type.
ACTIVE_TAB = "main button[aria-pressed=true]:not(form#ticket-form *)"

# A second read in the capture phase closes the race between inspection and click.
READ_FIELD = """e=>({
 label: (e.labels?.[0]?.textContent||'').trim().replace(
   e.type==='number' && e.maxLength===-1 ? /\\s+(?=\\()/g : /\\s/g,''),
 checked:e.checked===true, indeterminate:e.indeterminate===true,
 type:e.type, value:e.value, min:e.min||'', max:e.max||'',
 visible: !!e.getClientRects().length && getComputedStyle(e).visibility==='visible',
 maxLength:e.maxLength, step:e.step||'', required:e.required,
 disabled:e.matches(':disabled') || e.readOnly, valid:e.validity.valid
})"""
READ = """form => {
 const controls=form.querySelectorAll('input,textarea,select');
 const fields=Array.from(controls, READ_FIELD);
 const panels=form.querySelectorAll('section.tm-panel');
 if(fields.length && panels.length){
   const panel=panels[0], first=controls[0];
   const toggles=panel.querySelectorAll(':scope > button[type=button][aria-expanded]');
   const inputs=panel.querySelectorAll('input,textarea,select');
   fields[0].panel='unknown';
   if(panels.length===1 && toggles.length===1 &&
      toggles[0].querySelector('.tm-title')?.textContent.trim()==='站内求购列表'){
     if(toggles[0].ariaExpanded==='false' && !inputs.length) fields[0].panel='collapsed';
     if(toggles[0].ariaExpanded==='true' && inputs.length===1 && inputs[0]===first &&
        first.matches('section.tm-panel > .tm-toolbar > input.tm-search[type=search]') &&
        first.getAttribute('aria-label')==='搜索站内求购物品' && !first.name && !first.labels.length)
       fields[0].panel='expanded';
   }
 }
 if(fields.length) fields[0].presets=form.innerText.match(/今日只收预设农作物（([^）]+)）/)?.[1] || '';
 return fields;
}""".replace("READ_FIELD", READ_FIELD)


def crop_schema(post, fields):
    """Only accept the three announced slots, with the same layout for every friend."""
    if post["type"] != "veg":
        return ()
    need(len(fields) == 6 * len(post["groups"]), "菜价栏数量变化")
    names = fields[0].get("presets", "").split("、")
    need(len(names) == len(set(names)) == 3 and all(CROP_NAME.fullmatch(n) for n in names),
         "当期作物清单缺失或不明确")
    crops = []
    for name, field in zip(names, fields[3:6]):
        lo, hi = field["min"], field["max"]
        need(all(re.fullmatch("[1-9][0-9]{0,3}", v) for v in (lo, hi))
             and int(lo) < int(hi) <= CROP_LIMIT, "作物单价范围异常")
        crops.append((name, int(lo), int(hi)))
    return tuple(crops)


def layout(post, crops=()):
    kind = post["type"]
    for i, g in enumerate(post["groups"]):
        for key in ORDER[kind]:
            label = LABELS[key]
            if key == "nickname" and kind in ("veg", "shop"):
                label = "好友昵称"
            yield i, key, None, label, g.get(key, False if key == "confirm_only" else "")
        if kind == "veg":
            prices = {a["name"]: a["price"] for a in g["items"]}
            need(len(crops) == 3 and prices.keys() <= {c[0] for c in crops}, "报价作物不在当期清单")
            for name, lo, hi in crops:
                if name in prices:
                    need(lo <= prices[name] <= hi, f"{name}报价不在页面范围内")
                yield i, "price", name, f"{name}({lo}-{hi})", str(prices.get(name, ""))
        else:
            for j, item in enumerate(g["items"]):
                yield i, "name", j, "资源需求" if kind == "wanted" else "物品名称", item["name"]
                if kind == "consignment":
                    yield i, "qty", j, "数量", str(item["qty"])
                    yield i, "price", j, "寄售价", str(item.get("price", ""))
            if kind == "wanted":
                yield i, "link", None, LABELS["link"], g.get("link", "")
            if kind == "shop":
                yield i, "paste", None, "", ""


def check_shape(spec, field, kind):
    _, key, _, label, _ = spec
    typ = "textarea" if key == "paste" else "text"
    if key == "price" or (key == "uid" and kind == "veg"):
        typ = "number"
    if key == "confirm_only":
        typ = "checkbox"
        need(field["value"] == "on" and type(field["checked"]) is bool
             and field["indeterminate"] is False and field["valid"], "星空码可见性控件异常")
    if key == "uid":
        label = "游戏UID" if kind in ("shop", "veg") else "种星人UID"
    if key == "nickname" and kind == "wanted":
        label = "游戏昵称"
    # Ignore explanatory suffixes, not similarly named fields or changed constraints.
    actual = re.split(r"[（(*]", field["label"], maxsplit=1)[0]
    if (kind == "veg" and key == "price") or key == "confirm_only":
        actual = field["label"]
    need(field["type"] == typ and actual == label and field["visible"] and not field["disabled"]
         and field["maxLength"] == MAX_LENGTH.get(key, -1)
         and field["required"] == (kind == "wanted" and key == "code"),
         "表单字段、顺序、长度或可见性已变，请手动核对")
    if key == "price":
        if kind == "veg":
            need(label == f"{spec[2]}({field['min']}-{field['max']})", "作物标签和价格范围不一致")
        else:
            need((field["min"], field["max"]) == tuple(map(str, SALE_PRICE)), "寄售价范围变化")
        need(field["step"] in ("", "1"), f"{label}价格步长变化")


def check_empty(spec, field, kind):
    check_shape(spec, field, kind)
    if spec[1] == "confirm_only":
        need(not field["checked"], "页面已勾选星空码选项，拒绝覆盖")
        return
    need(not field["value"] or (spec[1] == "qty" and field["value"] == "10"),
         "页面已有预填内容，拒绝覆盖")


def panel_offset(post, fields):
    """Only the expanded consignment reference panel contributes a leading input."""
    panel = fields[0].get("panel") if fields else None
    if panel is None:
        return 0
    need(post["type"] == "consignment" and panel in ("expanded", "collapsed"),
         "站内求购列表结构或位置异常")
    if panel == "collapsed":
        return 0
    field = fields[0]
    need(field["type"] == "search" and field["label"] == field["value"] == ""
         and field["maxLength"] == -1 and not field["required"] and not field["disabled"]
         and field["visible"] and field["valid"] and field["min"] == field["max"] == field["step"] == "",
         "站内求购列表搜索框异常或非空，未提交")
    return 1


def decode(post, fields):
    specs = list(layout(post, crop_schema(post, fields)))
    groups = [{"items": []} for _ in post["groups"]]
    pos = panel_offset(post, fields)
    for spec in specs:
        # Shop groups auto-append one blank trailing item input once the last item is filled.
        if post["type"] == "shop" and spec[1] == "paste" and pos < len(fields):
            cand = fields[pos]
            if cand["type"] == "text" and re.split(r"[（(*]", cand["label"], maxsplit=1)[0] == "物品名称":
                check_empty((spec[0], "name", None, "物品名称", ""), cand, "shop")
                need(cand["valid"], "格连商店自动空行无效")
                pos += 1
        need(pos < len(fields), "表单多项或漏项")
        field = fields[pos]
        pos += 1
        i, key, index, _, expected = spec
        check_shape(spec, field, post["type"])
        v = field["checked"] if key == "confirm_only" else field["value"]
        need(field["valid"] and v == expected, f"第 {i+1} 组 {key} 与授权不一致或无效")
        g = groups[i]
        if key == "price" and post["type"] == "veg":
            if v:
                g["items"].append({"name": index, "price": int(v)})
        elif key == "name":
            g["items"].append({"name": v})
        elif key in ("qty", "price"):
            if v:
                g["items"][index][key] = int(v)
        elif v or key == "confirm_only":
            g[key] = v
    need(pos == len(fields), "表单多项或漏项")
    return validate({"type": post["type"], "groups": groups})


class Browser:
    def __init__(self, home):
        self.home = home

    def __enter__(self):
        if (self.home / "browserlib").is_dir():
            sys.path.insert(0, str(self.home / "browserlib"))
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        try:
            self.context = self.pw.chromium.launch_persistent_context(
                self.home / "site-profile", channel="chrome", headless=True,
                viewport={"width": 1280, "height": 1000}, accept_downloads=False)
            self.page = self.context.new_page()
            self.page.set_default_timeout(8000)
            self.page.goto(URL, wait_until="domcontentloaded")
            return self
        except Exception:
            self.pw.stop()
            raise

    def __exit__(self, *_):
        try:
            self.context.close()
        finally:
            self.pw.stop()

    def ready(self, post):
        need(self.page.url == URL and self.page.locator(ACTIVE_TAB).all_inner_texts()
             == [TYPES[post["type"]]], "页面、选中类型或登录状态异常")
        need(not self.page.locator('[role=dialog]:visible,iframe:visible,[aria-invalid=true]:visible').count(),
             "存在验证、弹窗或字段错误，需本人处理")
        need(self.form.get_by_role("heading", name="菜价信息" if post["type"] == "veg"
                                      else TYPES[post["type"]], exact=True).count() == 1, "表单标题不符")
        need(self.button.count() == 1 and self.button.inner_text().strip() in ("发布", "发布内容")
             and self.button.is_visible() and self.button.is_enabled(), "发布按钮不可用")

    def fill(self, post):
        kind = post["type"]
        main = self.page.locator("main")
        main.get_by_role("button", name=TYPES[kind], exact=True).click()
        self.form = main.locator("form#ticket-form")
        self.button = self.form.locator("button[type=submit]")
        self.form.get_by_label(re.compile("星空码")).first.wait_for()
        self.page.wait_for_timeout(700)
        self.ready(post)
        # Never submit via Enter, an unrelated click or an unverified form event.
        self.form.evaluate("""form => {
          form.__permit=false;
          form.addEventListener('submit', e=>{
            if (!form.__permit) { e.preventDefault(); e.stopImmediatePropagation(); }
            form.__permit=false;
          },true)
        }""")
        for i, g in enumerate(post["groups"]):
            if i:
                self.form.locator("button[type=button]").filter(
                    has_text="添加星空码" if kind == "veg" else "再填一个").click()
            if kind in ("shop", "consignment"):
                for _ in g["items"][1:]:
                    self.form.locator("button[type=button]").filter(has_text="添加物品").nth(i).click()
        inputs = self.form.locator("input,textarea,select")
        fields = self.form.evaluate(READ)
        self.crops = crop_schema(post, fields)
        specs = list(layout(post, self.crops))
        offset = panel_offset(post, fields)
        need(len(specs) + offset == len(fields), "表单行数变化，未提交")
        self.panel = fields[0].get("panel")
        for spec, field in zip(specs, fields[offset:]):
            check_empty(spec, field, kind)
        for i, spec in enumerate(specs):
            if kind == "shop" and spec[1] == "paste":
                cand = inputs.nth(i + offset).evaluate(READ_FIELD)
                if cand["type"] == "text" and re.split(r"[（(*]", cand["label"], maxsplit=1)[0] == "物品名称":
                    check_empty((spec[0], "name", None, "物品名称", ""), cand, "shop")
                    offset += 1
            if spec[-1]:
                el = inputs.nth(i + offset)
                # A previous edit (e.g. nickname) may have triggered autofill.
                check_empty(spec, el.evaluate(READ_FIELD), kind)
                if spec[1] == "confirm_only":
                    el.check()
                else:
                    el.fill(spec[-1])
                el.blur()
        # Wait briefly for any async item-name autocomplete popover, then click the form heading to dismiss it.
        self.page.wait_for_timeout(800)
        self.form.get_by_role("heading", name="菜价信息" if kind == "veg" else TYPES[kind], exact=True).click()
        # A hovered native textarea scrollbar can animate on an otherwise unchanged form.
        self.page.mouse.move(0, 0)
        self.page.wait_for_timeout(600)
        self.form.evaluate("""form=>{
          form.__dirty=false;
          for(const ev of ['input','change'])form.addEventListener(ev,()=>form.__dirty=true,true);
        }""")

    def read(self, post):
        self.ready(post)
        need(self.form.evaluate("f=>f.__dirty===false"), "表单已编辑，需重审")
        fields = self.form.evaluate(READ)
        need(fields and fields[0].get("panel") == self.panel, "站内求购列表状态变化，需重审")
        need(crop_schema(post, fields) == self.crops, "菜价预设或区间发生变化，停止发布")
        return decode(post, fields), fields

    def snapshot(self, post):
        data, fields = self.read(post)
        need(self.form.bounding_box()["height"] <= 14000, "表单过长，请拆成可看清的小批")
        png = self.form.screenshot(animations="disabled", caret="hide")
        need(self.read(post)[1] == fields, "截图期间表单变化")
        return data, png

    def submit(self, post):
        data, fields = self.read(post)
        need(data == post, "最终表单变化")
        result = self.page.get_by_text(re.compile(r"^(?:发布成功|提交成功)[！!。]?$"))
        need(not result.count(), "存在旧成功提示，无法可靠确认结果")
        guard = """(btn,args) => {
          const form=btn.form, read=READ_FIELDS;
          btn.addEventListener('click', event=>{
            const tabs=document.querySelectorAll(args.activeTab);
            if(location.href!==args.url || form.__dirty!==false || btn.form!==form ||
               tabs.length!==1 || tabs[0].innerText.trim()!==args.kind ||
               JSON.stringify(read(form))!==JSON.stringify(args.fields) ||
               document.querySelector('[role=dialog],iframe,[aria-invalid=true]')){
              event.preventDefault(); event.stopImmediatePropagation(); return
            }
            form.__permit=true;
          },{capture:true,once:true})
        }""".replace("READ_FIELDS", READ)
        self.button.evaluate(guard, {"fields": fields, "kind": TYPES[post["type"]],
                                     "url": URL, "activeTab": ACTIVE_TAB})
        self.button.click(timeout=3000)
        try:
            result.first.wait_for(state="visible", timeout=8000)
            need(not self.page.get_by_text(re.compile("部分失败|发布失败|提交失败|未成功|重复发布")).count(),
                 "结果包含失败信息，请检查我的发布")
            return "页面提示成功。请到同一浏览器的我的发布核对各组，勿重复提交。"
        except Exception:
            raise Stop("未能确认全部成功。请核对我的发布，不要重试。") from None
