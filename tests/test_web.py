"""Offline mock website: request interception never lets a request reach the Internet."""
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from test_starpost import sample, sp, web

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


HTML = """<!doctype html><meta charset="UTF-8">
<style>input{width:90px}section{padding:8px}button{appearance:none;background:white;border:0}</style>
<main><div id=kinds></div><form id=ticket-form>
<h3></h3><p id=preset></p><div id=groups></div><button type=button id=add>再填一个好友</button>
<button type=submit>发布</button></form><p id=feedback></p></main>
<script>
window.calls=0;
const form=document.querySelector('form'), groups=document.querySelector('#groups');
function input(label, type='text', attrs=''){
 return '<label>'+label+'<input type="'+type+'" '+attrs+'></label>';
}
function group(kind){
 const e=document.createElement('section');
 const c=input('星空码 *','text','maxlength=8'+(kind=='求购物品'?' required':''));
 const n=input(kind=='求购物品'?'游戏昵称':kind=='寄售物品'?'昵称（选填）':'好友昵称（选填）');
 const box=input('确认后显示星空码勾选后只有被你点「确认收到」的那位报名者能看到你的星空码。',
                 'checkbox',window.prechecked?'checked':'');
 const u=input(['今日菜价','格连商店'].includes(kind)?'游戏 UID':'种星人 UID',
               kind=='今日菜价'?'number':'text','maxlength=9');
 e.innerHTML=kind=='寄售物品'?n+c+u:kind=='求购物品'?c+box+n+u:c+u+n;
 if(kind=='今日菜价'){
   const crops=window.crops || [['水稻',6,24],['茄子',12,48],['菠萝',12,48]];
   document.querySelector('#preset').innerText='今日只收预设农作物（'+crops.map(c=>c[0]).join('、')+'）。';
   for(const [name,lo,hi] of crops)e.innerHTML+=input(name+' ('+lo+'-'+hi+')','number',
     'min='+lo+' max='+hi);
 }else if(kind=='求购物品'){
   e.innerHTML+=input('资源需求 *（限15字）','text','maxlength=15')+input('米游社帖子链接');
 }else{
   if(kind=='寄售物品')e.innerHTML+=input('备注（选填，40字内）','text','maxlength=40');
   const row=input('物品名称','text','maxlength=15')+(kind=='寄售物品'?
     input('数量','text','value=10 maxlength=2')+input('寄售价','number','min=1 max=99999999'):'');
   e.innerHTML+='<div>'+row+'</div><button type=button>+ 添加物品</button>'+
    (kind=='格连商店'?'<textarea></textarea>':'');
   if(kind=='格连商店' && window.autoShopRow){
     const items=e.querySelector('div');
     items.oninput=event=>{
       if(event.target.value && event.target===items.lastElementChild.querySelector('input'))
         items.insertAdjacentHTML('beforeend',row);
     };
   }
   e.querySelector('button').onclick=()=>e.querySelector('div').insertAdjacentHTML('beforeend',row);
 }
 groups.append(e);
}
for(const k of ['今日菜价','格连商店','寄售物品','求购物品']){
 const b=document.createElement('button');b.innerText=k;
 b.onclick=()=>{
  for(const other of document.querySelectorAll('#kinds button'))other.ariaPressed='false';
  b.ariaPressed='true';groups.innerHTML='';
  document.querySelector('h3').innerText=k=='今日菜价'?'菜价信息':k;
  document.querySelector('#add').innerText=k=='今日菜价'?'添加星空码':'再填一个好友';
  group(k);document.querySelector('#add').onclick=()=>group(k);
 };
 document.querySelector('#kinds').append(b);
}
form.onsubmit=e=>{
 e.preventDefault();window.calls++;
 document.querySelector('#feedback').innerText=window.msg||'发布成功';
};
</script>"""


@unittest.skipUnless(sync_playwright, "Install Playwright and Chrome for offline browser tests")
class Offline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(channel="chrome")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def mock(self):
        a = web.Browser(None)
        a.page = self.browser.new_page(service_workers="block")
        self.addCleanup(a.page.close)
        a.page.route("**/*", lambda route: route.fulfill(body=HTML, content_type="text/html; charset=utf-8")
                     if route.request.url == web.URL else route.abort())
        a.page.goto(web.URL)
        return a

    def sale_panel(self, expanded=True):
        a = self.mock()
        a.page.evaluate("""expanded => {
          const panel=document.createElement('section');
          panel.className='tm-panel';
          panel.innerHTML='<button type="button" aria-expanded="'+expanded+'">'+
            '<span class="tm-title">站内求购列表</span></button>';
          if(expanded){
            panel.innerHTML+='<div class="tm-toolbar">'+
              '<input class="tm-search" type="search" aria-label="搜索站内求购物品">'+
              ['综合需求','求购最多','订阅最多','供不应求'].map((s,i)=>
                '<button type="button" aria-pressed="'+(i===0)+'">'+s+'</button>').join('')+'</div>';
          }
          document.querySelector('#groups').before(panel);
        }""", expanded)
        return a

    def test_sale_panel_groups_and_collapsed(self):
        for expanded in (True, False):
            with self.subTest(expanded=expanded):
                a = self.sale_panel(expanded)
                post = sample("consignment")
                post["groups"].append(sample("consignment", "FAKE8XYZ")["groups"][0])
                for i, group in enumerate(post["groups"]):
                    group.update(notes=f"备注{i}", nickname=f"好友{i}")
                    group["items"].append(dict(name=f"商品{i}", qty=i+1, price=20+i))
                a.fill(post)
                a.ready(post)
                actual, rows = a.read(post)
                self.assertEqual(len(rows), 20 + int(expanded))
                self.assertEqual(actual, post)
                self.assertEqual(web.decode(post, rows), post)
                if expanded:
                    self.assertEqual(rows[0]["value"], "")
                    self.assertEqual(a.page.locator('main button[aria-pressed=true]').count(), 2)
                a.submit(post)
                self.assertEqual(a.page.evaluate("window.calls"), 1)

    def test_sale_panel_rejects_unexpected_controls(self):
        post = sample("consignment")
        a = self.sale_panel()
        a.fill(post)
        panel = a.form.locator(".tm-panel")
        original = panel.inner_html()
        for change in ("e.value='预填'", "e.type='text'", "e.maxLength=20", "e.required=true",
                       "e.disabled=true", "e.hidden=true", "e.name='unexpected'",
                       "e.ariaLabel='其他搜索'", "e.after(e.cloneNode())",
                       "e.after(document.createElement('select'))", "e.closest('section').append(e)"):
            with self.subTest(change=change):
                panel.evaluate("(e,html)=>e.innerHTML=html", original)
                panel.locator("input").evaluate("e=>{" + change + "}")
                self.assertRaises(sp.Stop, web.decode, post, a.form.evaluate(web.READ))
                self.assertRaises(sp.Stop, a.submit, post)
                self.assertEqual(a.page.evaluate("window.calls"), 0)
        panel.evaluate("(e,html)=>e.innerHTML=html", original)
        a.form.evaluate("f=>f.append(f.querySelector('.tm-panel'))")
        self.assertRaises(sp.Stop, a.read, post)
        self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_panel_rejected_before_fill(self):
        for kind in ("consignment", "shop", "veg", "wanted"):
            with self.subTest(kind=kind):
                a = self.sale_panel()
                if kind == "consignment":
                    a.page.locator(".tm-search").fill("原有搜索")
                post = sample(kind)
                if kind == "veg":
                    post["groups"][0]["items"][0]["name"] = "水稻"
                self.assertRaises(sp.Stop, a.fill, post)
                self.assertEqual(a.form.locator("#groups input").first.input_value(), "")
                self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_sale_panel_tab_and_click_guard(self):
        post = sample("consignment")
        a = self.sale_panel()
        a.fill(post)
        tabs = a.page.locator("#kinds button")
        for active in ([], ["寄售物品", "格连商店"], ["格连商店"]):
            tabs.evaluate_all("(bs,names)=>bs.forEach(b=>b.ariaPressed=String(names.includes(b.innerText)))", active)
            self.assertRaises(sp.Stop, a.ready, post)
        for selector, prop, value in (("#kinds button", "ariaPressed", "true"),
                                      (".tm-search", "value", "点击瞬间改变")):
            with self.subTest(selector=selector):
                tabs.evaluate_all("bs=>bs.forEach(b=>b.ariaPressed=String(b.innerText==='寄售物品'))")
                a.read(post)
                a.page.evaluate("""([s,k,v])=>document.addEventListener('click',()=>{
                    document.querySelector(s)[k]=v
                },{capture:true,once:true})""", [selector, prop, value])
                self.assertRaises(sp.Stop, a.submit, post)
                self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_all_four_full_gate(self):
        for kind in sp.TYPES:
            a = self.sale_panel() if kind == "consignment" else self.mock()
            p = sample(kind)
            if kind == "veg":
                p["groups"][0]["items"][0]["name"] = "水稻"
            if kind != "wanted":
                p["groups"].append(sample(kind, "FAKE8XYZ")["groups"][0])
                items = p["groups"][1]["items"]
                if kind == "veg":
                    items[0]["name"] = "茄子"
                items.append(dict(items[0], name="菠萝" if kind == "veg" else "番茄"))
                if kind == "consignment":
                    p["groups"][1]["notes"] = "物品在见面礼"
                    items[1]["price"] = 99999999
            else:
                p["groups"][0].update(confirm_only=True, nickname="虚构", link="123", uid="000000001")
            a.fill(p)
            a.page.evaluate("document.querySelector('form').requestSubmit()")
            self.assertEqual(a.page.evaluate("window.calls"), 0)
            with tempfile.TemporaryDirectory() as tmp:
                home = Path(tmp)
                draft = home / "input.json"
                draft.write_bytes(sp.canonical(dict(text="模拟", posts=[p])))
                batch = sp.load(draft, home)

                def mock_peer(_):
                    folder, = home.glob("review-*")
                    case = sp.parse((folder / "case.json").read_bytes())
                    token = sp.receipt(folder, case, dict(original=p, form=p, index=1,
                                                         images=[], clear=True), "b"*36)
                    (folder / "answer").write_text(token)

                with patch.object(sp, "actor", return_value="a"*36), patch.object(sp.time, "sleep", mock_peer):
                    sp.gate(a, draft, home, batch, 1, sp.approval(batch, 1))
                self.assertEqual(a.page.evaluate("window.calls"), 1)
                self.assertFalse(list(home.glob("review-*")))

    def test_rotated_prices_and_mid_review_change(self):
        a = self.mock()
        a.page.evaluate("window.crops=[['南瓜',3,28],['小麦',8,26],['葡萄',9,33]]")
        post = sample("veg")
        post["groups"][0].update(nickname="好友甲")
        a.fill(post)
        self.assertEqual(a.read(post)[0], post)
        a.form.get_by_label("小麦").evaluate("""e=>{
            e.max=27; e.labels[0].firstChild.textContent='小麦 (8-27)'
        }""")
        self.assertRaises(sp.Stop, a.submit, post)
        self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_wanted_checkbox_readback_and_guard(self):
        for flag in (False, True):
            with self.subTest(flag=flag):
                a = self.mock()
                post = sample()
                post["groups"][0]["confirm_only"] = flag
                a.fill(post)
                box = a.form.get_by_role("checkbox")
                self.assertIs(box.is_checked(), flag)
                self.assertEqual(a.read(post)[0], post)
                box.evaluate("e=>e.checked=!e.checked")
                self.assertRaises(sp.Stop, a.submit, post)
                box.evaluate("e=>e.checked=!e.checked")
                a.page.evaluate("""document.addEventListener('click',()=>{
                  const e=document.querySelector('input[type=checkbox]'); e.checked=!e.checked
                },{capture:true,once:true})""")
                self.assertRaises(sp.Stop, a.submit, post)
                self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_wanted_default_is_unchecked(self):
        a = self.mock()
        post = sample()
        del post["groups"][0]["confirm_only"]
        sp.validate(post)
        a.fill(post)
        self.assertIs(a.read(post)[0]["groups"][0]["confirm_only"], False)
        a.submit(post)
        self.assertEqual(a.page.evaluate("window.calls"), 1)

    def test_wanted_rejects_prechecked(self):
        a = self.mock()
        a.page.evaluate("window.prechecked=true")
        self.assertRaises(sp.Stop, a.fill, sample())
        self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_shop_auto_tail_single_and_multiple_groups(self):
        for sizes in [(14,), (2, 1, 3)]:
            with self.subTest(sizes=sizes):
                a = self.mock()
                a.page.evaluate("window.autoShopRow=true")
                post = dict(type="shop", groups=[
                    dict(code=f"FAKE{i}XYZ", nickname=f"好友{i}", items=[dict(name=f"商品{i}-{j}") for j in range(size)])
                    for i, size in enumerate(sizes)
                ])
                a.fill(post)
                actual, rows = a.read(post)
                self.assertEqual(actual, post)
                self.assertEqual(web.decode(post, rows), post)
                self.assertEqual(len(rows), len(list(web.layout(post))) + len(sizes))
                tails = [rows[i-1] for i, r in enumerate(rows) if r["type"] == "textarea"]
                self.assertEqual([(r["label"], r["value"]) for r in tails], [("物品名称", "")] * len(sizes))
                self.assertEqual(a.page.evaluate("window.calls"), 0)
                a.submit(post)
                self.assertEqual(a.page.evaluate("window.calls"), 1)

    def test_shop_rejects_unexpected_tail(self):
        a = self.mock()
        a.page.evaluate("window.autoShopRow=true")
        post = sample("shop")
        a.fill(post)
        self.assertEqual(a.read(post)[0], post)
        tail = a.form.locator("section div input").last
        for change in ("e.value='未授权商品'", "e.setCustomValidity('无效')",
                       "e.maxLength=16", "e.parentNode.after(e.parentNode.cloneNode(true))"):
            with self.subTest(change=change):
                # Change the DOM without input events so readback itself must catch it.
                tail.evaluate("e => { " + change + " }")
                self.assertRaises(sp.Stop, web.decode, post, a.form.evaluate(web.READ))
                self.assertRaises(sp.Stop, a.read, post)
                self.assertRaises(sp.Stop, a.submit, post)
                self.assertEqual(a.page.evaluate("window.calls"), 0)
                tail.evaluate("e => { e.value=''; e.setCustomValidity(''); e.maxLength=15 }")

    def test_sale_dismisses_async_item_dialog(self):
        a = self.mock()
        post = sample("consignment")
        post["groups"][0]["items"][0]["name"] = "菠萝"
        a.page.evaluate("""() => {
          window.events = [];
          const form = document.querySelector('#ticket-form');
          form.addEventListener('input', e => {
            if (e.target.value !== '菠萝') return;
            setTimeout(() => {
              const panel = document.createElement('div');
              panel.setAttribute('role', 'dialog');
              panel.setAttribute('aria-label', '选择物品名称');
              panel.textContent = '菠萝种子';
              document.body.append(panel);
              window.events.push('opened');
              form.querySelector('h3').addEventListener('click', () => {
                panel.remove();
                window.events.push('dismissed');
              }, {once:true});
            }, 250);
          });
        }""")
        a.fill(post)
        self.assertEqual(a.page.evaluate("window.events"), ["opened", "dismissed"])
        self.assertEqual(a.page.locator('[role=dialog]').count(), 0)
        a.ready(post)
        self.assertEqual(a.read(post)[0], post)
        self.assertEqual(a.page.evaluate("window.calls"), 0)
        a.submit(post)
        self.assertEqual(a.page.evaluate("window.calls"), 1)

    def test_unresolved_dialog_or_challenge_blocks_submission(self):
        a = self.mock()
        post = sample("consignment")
        a.fill(post)
        for markup in ('<div role="dialog" aria-label="选择物品名称">菠萝种子</div>',
                       '<div role="dialog">请完成验证</div>', '<iframe src="about:blank"></iframe>'):
            with self.subTest(markup=markup):
                a.page.evaluate("html => document.body.insertAdjacentHTML('beforeend', html)", markup)
                self.assertRaises(sp.Stop, a.read, post)
                self.assertRaises(sp.Stop, a.submit, post)
                self.assertEqual(a.page.evaluate("window.calls"), 0)
                a.page.locator('[role=dialog],iframe').evaluate("e => e.remove()")

    def test_dialog_opened_at_click_blocks_submission(self):
        a = self.mock()
        post = sample("consignment")
        a.fill(post)
        a.page.evaluate("""document.addEventListener('click', () => {
          document.body.insertAdjacentHTML('beforeend', '<div role="dialog">请完成验证</div>')
        }, {capture:true, once:true})""")
        self.assertRaises(sp.Stop, a.submit, post)
        self.assertEqual(a.page.locator('[role=dialog]').count(), 1)
        self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_sale_readback_and_tampering(self):
        a = self.mock()
        post = sample("consignment")
        group = post["groups"][0]
        group["notes"] = "物品在见面礼"
        group["items"].append(dict(name="番茄", qty=1, price=1))
        a.fill(post)
        actual, rows = a.read(post)
        self.assertEqual(actual, post)
        self.assertEqual([r["value"] for r in rows][3:], ["物品在见面礼", "小麦", "8", "", "番茄", "1", "1"])
        for idx, value in [(3, "其他备注"), (6, "25"), (9, "")]:
            el = a.form.locator("input").nth(idx)
            el.evaluate("(e,v)=>e.value=v", value)
            self.assertRaises(sp.Stop, a.read, post)
            el.evaluate("(e,v)=>e.value=v", rows[idx]["value"])
        self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_sale_refuses_autofill(self):
        a = self.mock()
        a.page.evaluate("""document.addEventListener('input', () => {
          document.querySelector('input[maxlength="40"]').value='已有备注'
        }, {once:true})""")
        post = sample("consignment")
        post["groups"][0]["notes"] = "新备注"
        self.assertRaises(sp.Stop, a.fill, post)
        self.assertEqual(a.form.get_by_label("备注").input_value(), "已有备注")
        self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_edited_even_if_restored(self):
        a = self.mock()
        post = sample()
        a.fill(post)
        a.snapshot(post)
        first = a.form.locator("input").first
        first.fill("FAKE111A")
        first.fill("TEST7ABC")
        self.assertRaises(sp.Stop, a.snapshot, post)
        self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_last_instant_change(self):
        a = self.mock()
        post = sample()
        a.fill(post)
        a.page.evaluate("""document.addEventListener('click',()=>{
          document.querySelector('input').value='CHANGED1'
        },{capture:true,once:true})""")
        self.assertRaises(sp.Stop, a.submit, post)
        self.assertEqual(a.page.evaluate("window.calls"), 0)

    def test_uncertain_feedback(self):
        a = self.mock()
        post = sample()
        a.fill(post)
        a.page.evaluate("window.msg='部分失败'")
        self.assertRaises(sp.Stop, a.submit, post)
        self.assertEqual(a.page.evaluate("window.calls"), 1)
