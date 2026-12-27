import copy
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import io
import contextlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import starpost as sp
import starweb as web


def sample(kind="wanted", star="TEST7ABC"):
    item = dict(name="小麦")
    if kind == "veg":
        item["price"] = 12
    if kind == "consignment":
        item["qty"] = 8
    group = dict(code=star, items=[item])
    if kind == "wanted":
        group["confirm_only"] = False
    return dict(type=kind, groups=[group])


CROPS = (("小麦", 6, 24), ("番茄", 12, 48), ("胡萝卜", 12, 48))


def fields(post, crops=CROPS):
    values = []
    for i, k, j, label, value in web.layout(post, crops):
        kind = post["type"]
        lo, hi = (1, 99999999) if label == "寄售价" else ("", "")
        if kind == "veg" and k == "price":
            lo, hi = next((low, high) for name, low, high in crops if name == j)
        typ = {"price": "number", "paste": "textarea"}.get(k, "text")
        if k == "uid":
            label = "游戏UID" if kind in ("veg", "shop") else "种星人UID"
            if kind == "veg":
                typ = "number"
        if k == "nickname" and kind == "wanted":
            label = "游戏昵称"
        checked = False
        if k == "confirm_only":
            typ, checked, value = "checkbox", value, "on"
        values.append(dict(checked=checked, indeterminate=False, label=label, value=value, visible=True, disabled=False, valid=True,
                           min=str(lo), max=str(hi), type=typ, step="",
                           required=kind == "wanted" and k == "code",
                           maxLength={"code": 8, "uid": 9, "name": 15, "qty": 2, "notes": 40}.get(k, -1)))
    if post["type"] == "veg":
        values[0]["presets"] = "、".join(c[0] for c in crops)
    return values


class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.draft = self.home / "batch.json"
        self.post = sample()
        self.batch = dict(posts=[self.post], text="虚构求购小麦", images=[])
        self.draft.write_bytes(sp.canonical(self.batch))
        self.key = b"test only"
        (self.home / "challenge").write_bytes(self.key)
        self.shot = b"simulated form"
        path = self.home / "form.png"
        path.write_bytes(self.shot)
        self.case = dict(actual=self.post, publisher="a"*36, time=time.time(), index=1,
                         approval=sp.approval(self.batch, 1), nonce="one", images=[],
                         shot=str(path), shot_hash=sp.fingerprint(self.shot))
        self.observation = dict(original=self.post, form=self.post, index=1, images=[], clear=True)

    def token(self):
        return sp.receipt(self.home, self.case, self.observation, "b"*36)

    def verify(self, token):
        sp.verify(self.case, token, self.key, self.post, self.shot, self.batch)

    def test_four_types_and_readback(self):
        for kind in sp.TYPES:
            p = sample(kind)
            self.assertEqual(web.decode(p, fields(p)), p)
            changed = fields(p)
            changed[0]["value"] = "WRONG123"
            self.assertRaises(sp.Stop, web.decode, p, changed)
            self.assertRaises(sp.Stop, web.decode, p, fields(p)[:-1])
            self.assertRaises(sp.Stop, web.decode, p, fields(p)*2)

    def test_batch_groups_and_items(self):
        for kind in ("veg", "shop", "consignment"):
            p = sample(kind)
            other = sample(kind, "FAKE9ABC")["groups"][0]
            p["groups"].append(other)
            item = dict(other["items"][0], name="番茄")
            other["items"].append(item)
            self.assertEqual(sp.validate(p), web.decode(p, fields(p)))
            swapped = copy.deepcopy(p)
            swapped["groups"].reverse()
            self.assertRaises(sp.Stop, web.decode, p, fields(swapped))
            other["items"].append(item)
            self.assertRaises(sp.Stop, sp.validate, p)

    def test_consignment_optional_values(self):
        p = sample("consignment")
        g = p["groups"][0]
        item = g["items"][0]
        g["notes"] = "树" * 38 + "🌱"
        for price in (1, 99999999):
            item["price"] = price
            self.assertEqual(web.decode(p, fields(p)), p)
        for bad in (None, 0, -1, True, 1.5, "25", "", 100000000):
            item["price"] = bad
            self.assertRaises(sp.Stop, sp.validate, p)
        del item["price"]
        self.assertEqual(web.decode(p, fields(p)), p)
        for bad in (None, 1, "", " 备注", "a\nb", "树"*39 + "🌱", "字"*41, "https://example.org"):
            g["notes"] = bad
            self.assertRaises(sp.Stop, sp.validate, p)
        for kind in ("veg", "shop", "wanted"):
            other = sample(kind)
            other["groups"][0]["notes"] = "备注"
            self.assertRaises(sp.Stop, sp.validate, other)
        for change in ({"items": [{"name": "小麦", "price": 2}]}, {"price": 3},
                       {"items": [{"name": "小麦", "qty": 1, "notes": "错层"}]}):
            other = sample("consignment")
            other["groups"][0].update(change)
            self.assertRaises(sp.Stop, sp.validate, other)

    def test_consignment_shape_and_readback(self):
        p = sample("consignment")
        rows = fields(p)
        self.assertEqual([r["value"] for r in rows], ["", "TEST7ABC", "", "", "小麦", "8", ""])
        for idx, change in [(3, dict(value="预填")), (3, dict(maxLength=41)), (3, dict(type="number")),
                            (6, dict(label="数量")), (6, dict(type="text")), (6, dict(value="15")),
                            (6, dict(min="0")), (6, dict(max="100000000")), (6, dict(step="any")),
                            (6, dict(required=True)), (6, dict(valid=False))]:
            dirty = copy.deepcopy(rows)
            dirty[idx].update(change)
            self.assertRaises(sp.Stop, web.decode, p, dirty)
        self.assertRaises(sp.Stop, web.decode, p, rows[:3] + rows[4:6])

    def test_consignment_review_and_duplicate(self):
        p = sample("consignment")
        g = p["groups"][0]
        g["notes"] = "演示备注"
        g["items"][0]["price"] = 25
        batch = dict(self.batch, posts=[p])
        case = dict(self.case, actual=p, approval=sp.approval(batch, 1))
        obs = dict(self.observation, original=p, form=p)
        sp.receipt(self.home, case, obs, "b"*36)
        sp.reserve(self.home, p)
        for field in ("notes", "price"):
            changed = copy.deepcopy(p)
            group = changed["groups"][0]
            del (group if field == "notes" else group["items"][0])[field]
            self.assertNotEqual(case["approval"], sp.approval(dict(batch, posts=[changed]), 1))
            self.assertRaises(sp.Stop, sp.receipt, self.home, case, dict(obs, form=changed), "b"*36)
            self.assertRaises(sp.Stop, sp.reserve, self.home, changed)
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sp.preview(batch)
        self.assertIn("notes", buf.getvalue())
        self.assertIn('"price": 25', buf.getvalue())
        self.assertNotIn("演示备注", buf.getvalue())

    def test_wanted_separate_and_optional(self):
        g = self.post["groups"][0]
        g.update(uid="000000001", nickname="虚构", link="https://www.miyoushe.com/sr/article/123")
        self.assertEqual(web.decode(self.post, fields(self.post)), self.post)
        for key, bad in [("uid", "123"), ("code", "12345678"), ("link", "https://example.com/"),
                         ("nickname", "假"*16), ("items", [{"name":"a"},{"name":"b"}])]:
            self.assertRaises(sp.Stop, sp.validate, dict(type="wanted", groups=[dict(g, **{key:bad})]))
        self.assertRaises(sp.Stop, sp.validate, dict(type="wanted", groups=[g, g]))

    def test_crop_rotation_and_strict_ranges(self):
        crops = (("水稻", 7, 31), ("茄子", 10, 51), ("菠萝", 12, 47))
        post = sample("veg")
        post["groups"][0]["items"] = [dict(name="菠萝", price=47), dict(name="水稻", price=7)]
        sp.validate(post)
        rows = fields(post, crops)
        self.assertEqual(web.decode(post, rows), post)
        self.assertRaises(sp.Stop, web.decode, post, fields(sample("veg")))
        for price in (6, 32):
            bad = copy.deepcopy(post)
            next(i for i in bad["groups"][0]["items"] if i["name"] == "水稻")["price"] = price
            self.assertRaises(sp.Stop, web.decode, bad, rows)
        for change in (dict(visible=False), dict(disabled=True), dict(type="text"), dict(required=True),
                       dict(step="any"), dict(step="2"), dict(max=""), dict(min="0"), dict(min="-1"),
                       dict(max="10000"), dict(max="7"), dict(min="7.0"), dict(max="32"),
                       dict(label="水稻(6-31)"), dict(label="其他(7-31)"), dict(value="07")):
            with self.subTest(change=change):
                altered = copy.deepcopy(rows)
                altered[3].update(change)
                self.assertRaises(sp.Stop, web.decode, post, altered)
        for presets in ("", "水稻、茄子、茄子", "水稻、未知、菠萝"):
            self.assertRaises(sp.Stop, web.decode, post, [dict(rows[0], presets=presets)] + rows[1:])
        rows[4]["value"] = "15"
        self.assertRaises(sp.Stop, web.decode, post, rows)

    def test_wanted_visibility_authorization(self):
        g = self.post["groups"][0]
        del g["confirm_only"]
        sp.validate(self.post)
        self.assertIs(g["confirm_only"], False)
        missing = copy.deepcopy(self.observation)
        del missing["form"]["groups"][0]["confirm_only"]
        self.assertRaises(sp.Stop, sp.receipt, self.home, self.case, missing, "b"*36)
        initial = sp.approval(self.batch, 1)
        for flag in (False, True):
            g["confirm_only"] = flag
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                sp.preview(self.batch)
            self.assertIn("已勾选" if flag else "未勾选", buf.getvalue())
            self.assertNotIn(g["code"], buf.getvalue())
            rows = fields(self.post)
            self.assertEqual(web.decode(self.post, rows), self.post)
            for change in (dict(checked=not flag), dict(indeterminate=True), dict(value="off"),
                           dict(required=True), dict(type="text"), dict(label="公开星空码")):
                self.assertRaises(sp.Stop, web.decode, self.post,
                                  [rows[0], dict(rows[1], **change)] + rows[2:])
        self.assertNotEqual(initial, sp.approval(self.batch, 1))
        for value in ("false", 0, 1, None):
            g["confirm_only"] = value
            self.assertRaises(sp.Stop, sp.validate, self.post)
        other = sample("shop")
        other["groups"][0]["confirm_only"] = False
        self.assertRaises(sp.Stop, sp.validate, other)

    def test_invalid_fields(self):
        for kind, change in [("wanted", {"price":5}), ("wanted", {"qty":1}), ("shop", {"qty":1}),
                             ("shop", {"name":" "}), ("consignment", {"qty":True}),
                             ("consignment", {"qty":0}), ("consignment", {"qty":100}),
                             ("veg", {"price":0}), ("veg", {"price":True}), ("veg", {"price":10000}),
                             ("veg", {"name":"稻(6-24)"})]:
            p = sample(kind)
            p["groups"][0]["items"][0].update(change)
            self.assertRaises(sp.Stop, sp.validate, p)
        self.assertRaises(sp.Stop, sp.parse, '{"a":1,"a":2}')
        self.assertRaises(sp.Stop, sp.validate, dict(type="veg", groups=sample("veg")["groups"]*61))

    def test_duplicate_and_incomplete(self):
        for obj in (dict(posts=[self.post]), dict(text="test", posts=[self.post, self.post])):
            self.draft.write_bytes(sp.canonical(obj))
            self.assertRaises(sp.Stop, sp.load, self.draft, self.home)

    def test_profile_and_privacy(self):
        sp.outside(self.home)
        self.assertRaises(sp.Stop, sp.outside, sp.ROOT / "data.json")
        self.assertRaises(sp.Stop, sp.profile, self.home, "get")
        sp.profile(self.home, "set", "FAKE123A")
        sp.profile(self.home, "set", "FAKE123B")
        self.assertEqual(sp.profile(self.home, "get"), "FAKE123B")
        self.draft.write_bytes(sp.canonical(dict(text="test", posts=[sample(star="@me")])))
        batch = sp.load(self.draft, self.home)
        self.assertEqual(batch["posts"][0]["groups"][0]["code"], "FAKE123B")
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sp.preview(batch)
        self.assertNotIn("FAKE123B", buf.getvalue())
        sp.profile(self.home, "clear")
        self.assertRaises(sp.Stop, sp.load, self.draft, self.home)
        self.assertNotIn(b"FAKE123B", self.draft.read_bytes())

    def test_review(self):
        self.verify(self.token())
        self.assertRaises(sp.Stop, sp.receipt, self.home, self.case, self.observation, self.case["publisher"])
        for tag in ("", "approved", "a"*36+".bad"):
            self.assertRaises(sp.Stop, self.verify, tag)
        for key, bad in [("original", sample("veg")), ("form", sample("shop")), ("clear",False),
                         ("index",2), ("images",["missing"])]:
            self.assertRaises(sp.Stop, sp.receipt, self.home, self.case,
                              dict(self.observation, **{key:bad}), "b"*36)

    def test_expiry_and_changes(self):
        token = self.token()
        self.case["nonce"] = "replacement"
        self.assertRaises(sp.Stop, self.verify, token)
        self.case["nonce"] = "one"
        self.assertRaises(sp.Stop, sp.verify, self.case, token, self.key, self.post, b"different", self.batch)
        self.assertRaises(sp.Stop, sp.verify, self.case, token, self.key, sample("veg"), self.shot, self.batch)
        self.batch["text"] += " changed"
        self.assertRaises(sp.Stop, self.verify, token)
        self.case["time"] -= sp.TTL
        self.assertRaises(sp.Stop, self.token)

    def test_missing_or_changed_image(self):
        img = self.home / "test.png"
        img.write_bytes(b"\x89PNG\r\n\x1a\nmock")
        self.case["images"] = [sp.source(img)]
        self.observation["images"] = [sp.source(img)["sha256"]]
        self.token()
        img.write_bytes(img.read_bytes()+b"changed")
        self.assertRaises(sp.Stop, self.token)
        img.unlink()
        self.assertRaises(sp.Stop, self.token)

    def test_claim_atomic_even_after_unknown_outcome(self):
        sp.reserve(self.home, self.post)
        p = sample(star="test7abc")
        self.assertRaises(sp.Stop, sp.reserve, self.home, p)
        self.assertNotIn(b"TEST7ABC", (self.home / "attempts.sqlite").read_bytes())

    def test_no_reviewer_no_click(self):
        class Fake:
            clicks = 0
            def snapshot(inner, post):
                return post, self.shot
            def submit(inner, post):
                inner.clicks += 1
        page = Fake()
        with patch.object(sp, "actor", return_value="a"*36), patch.object(sp, "TTL", 0):
            self.assertRaises(sp.Stop, sp.gate, page, self.draft, self.home, self.batch, 1, self.case["approval"])
        self.assertEqual(page.clicks, 0)


if __name__ == "__main__":
    unittest.main()
