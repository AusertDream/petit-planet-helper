"""Local attempt windows. Every SQLite file lives in a fresh temporary directory."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime
import hmac
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest
from unittest.mock import patch

from test_starpost import sample, sp


def timestamp(local):
    return datetime.fromisoformat(local + "+08:00").timestamp()


class AttemptWindows(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.db = self.home / "attempts.sqlite"
        clock = patch.object(sp, "time")
        self.clock = clock.start()
        self.addCleanup(clock.stop)

    def reserve(self, post, local):
        self.clock.time.return_value = timestamp(local)
        sp.reserve(self.home, post)

    def test_vegetable_periods(self):
        post = sample("veg")
        for hour, end in [(0, 12), (12, 20), (20, 24)]:
            self.reserve(post, f"2026-12-18T{hour:02}:00:00")
            self.assertRaises(sp.Stop, self.reserve, post, f"2026-12-18T{end-1:02}:59:59.999")
        self.reserve(post, "2026-12-19T00:00:00")

    def test_shop_midnight(self):
        post = sample("shop")
        self.reserve(post, "2026-12-31T00:00:00")
        self.assertRaises(sp.Stop, self.reserve, post, "2026-12-31T23:59:59")
        self.reserve(post, "2027-01-01T00:00:00")

    def test_two_hours_or_midnight(self):
        for kind in ("wanted", "consignment"):
            with self.subTest(kind=kind):
                post = sample(kind)
                self.reserve(post, "2026-12-18T11:30:00.500")
                if kind == "consignment":
                    post["groups"][0]["items"][0].update(qty=10, price=20)
                self.assertRaises(sp.Stop, self.reserve, post, "2026-12-18T13:30:00.499")
                self.reserve(post, "2026-12-18T13:30:00.500")
                self.reserve(post, "2026-12-18T23:59:40")
                self.assertRaises(sp.Stop, self.reserve, post, "2026-12-18T23:59:59")
                self.reserve(post, "2026-12-19T00:00:00")

    def legacy(self, post):
        salt = bytes(range(32))
        digest = hmac.digest(salt, sp.canonical(next(sp.entries(post))), "sha256").hex()
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("CREATE TABLE attempts (id TEXT PRIMARY KEY)")
            db.execute("INSERT INTO attempts VALUES (?)", (digest,))
            db.execute("CREATE TABLE salt (id INTEGER PRIMARY KEY, value BLOB)")
            db.execute("INSERT INTO salt VALUES (1, ?)", (salt,))
        return salt, digest

    def test_migration_retains_salt_and_expires_only_legacy_claims(self):
        post = sample("consignment")
        post["groups"][0]["items"][0]["name"] = "杂草"
        salt, digest = self.legacy(post)
        post["groups"][0]["items"][0]["qty"] = 10
        self.reserve(post, "2026-12-18T09:00:00")
        self.assertRaises(sp.Stop, self.reserve, post, "2026-12-18T09:30:00")
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT * FROM salt").fetchall(), [(1, salt)])
            self.assertEqual(db.execute("SELECT * FROM attempts").fetchall(),
                             [(digest, timestamp("2026-12-18T11:00:00"))])
        raw = self.db.read_bytes()
        self.assertNotIn(b"TEST7ABC", raw)
        self.assertNotIn("杂草".encode(), raw)
        self.reserve(post, "2026-12-18T11:00:00")

    def test_concurrent_first_use_after_upgrade(self):
        post = sample("shop")
        self.legacy(post)
        self.clock.time.return_value = timestamp("2026-12-18T10:00:00")
        barrier = threading.Barrier(2)

        def claim():
            barrier.wait(timeout=5)
            try:
                sp.reserve(self.home, post)
                return True
            except sp.Stop:
                return False

        with ThreadPoolExecutor(max_workers=2) as pool:
            tasks = [pool.submit(claim) for _ in range(2)]
            self.assertCountEqual([t.result() for t in tasks], [True, False])

    def test_batch_conflict_rolls_back_new_claims(self):
        old = sample("shop")
        fresh = sample("shop", "FAKE9ABC")
        combined = dict(type="shop", groups=fresh["groups"] + old["groups"])
        self.reserve(old, "2026-12-18T11:00:00")
        self.assertRaises(sp.Stop, self.reserve, combined, "2026-12-18T12:00:00")
        self.reserve(fresh, "2026-12-18T12:00:01")
        self.assertRaises(sp.Stop, self.reserve, old, "2026-12-18T12:00:02")

    def test_same_batch_still_blocked_without_database(self):
        draft = self.home / "draft.json"
        posts = [sample("consignment"), sample("consignment", "test7abc")]
        posts[1]["groups"][0]["items"][0]["qty"] = 10
        draft.write_bytes(sp.canonical(dict(text="离线测试", posts=posts)))
        with self.assertRaisesRegex(sp.Stop, "跨表重复"):
            sp.load(draft, self.home)
        self.assertFalse(self.db.exists())
