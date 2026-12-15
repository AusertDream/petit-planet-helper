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
<h3></h3><div id=groups></div><button type=button id=add>再填一个好友</button>
<button type=submit>发布</button></form><p id=feedback></p></main>
<script>
window.calls=0;
const form=document.querySelector('form'), groups=document.querySelector('#groups');
function input(label, type='text', attrs=''){
 return '<label>'+label+'<input type="'+type+'" '+attrs+'></label>';
}
function group(kind){
 const e=document.createElement('section');
 const c=input('星空码'), n=input('昵称'), u=input('UID');
 e.innerHTML=kind=='寄售物品'?n+c+u:kind=='求购物品'?c+n+u:c+u+n;
 if(kind=='今日菜价'){
   for(const name of ['小麦','番茄','胡萝卜'])e.innerHTML+=input(name,'number',
     name=='小麦'?'min=6 max=24':'min=12 max=48');
 }else if(kind=='求购物品'){
   e.innerHTML+=input('求购物品')+input('米游社帖子链接');
 }else{
   const row=input('物品名称')+(kind=='寄售物品'?input('数量','text','value=10'):'');
   e.innerHTML+='<div>'+row+'</div><button type=button>+ 添加物品</button>'+
    (kind=='格连商店'?'<textarea></textarea>':'');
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

    def test_all_four_full_gate(self):
        for kind in sp.TYPES:
            a = self.mock()
            p = sample(kind)
            if kind != "wanted":
                p["groups"].append(sample(kind, "FAKE8XYZ")["groups"][0])
                items = p["groups"][1]["items"]
                items.append(dict(items[0], name="番茄"))
            else:
                p["groups"][0].update(nickname="虚构", link="123", uid="000000001")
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
