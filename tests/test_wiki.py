"""Offline regression tests for direct Gameta HTML lookups."""
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import petit_helper as helper


class WikiTests(unittest.TestCase):
    def run_cli(self, *args):
        with patch.object(sys, "argv", ["petit_helper.py", *args]), redirect_stdout(io.StringIO()) as out:
            helper.main()
        return out.getvalue()

    @patch.object(helper, "is_url_reachable")
    @patch.object(helper, "http_get")
    def test_recipe_lookup(self, fetch, verify):
        fetch.return_value = (
            '<a href="/petit-planet/zh-hans/recipes/sample/">握鱼大手卷</a>'
            '<a href="/petit-planet/zh-hans/recipes/other/">其他菜谱</a>'
        )
        result = json.loads(self.run_cli("wiki", "--section", "recipes", "--query", "握鱼大手卷"))
        category = "https://gameta.gg/petit-planet/zh-hans/recipes/"
        fetch.assert_called_once_with(category, max_bytes=1200000)
        verify.assert_not_called()
        self.assertEqual(result["verify_url"], category)
        self.assertEqual(result["matched_entries"], [{"label": "握鱼大手卷", "url": category + "sample/"}])

    @patch.object(helper, "http_get")
    def test_detail_lookup(self, fetch):
        fetch.return_value = "<p>握鱼大手卷</p><script>ignored()</script>"
        url = helper.GAMETA_BASE + "/recipes/sample/"
        self.assertEqual(self.run_cli("wiki-page", "--url", url).strip(), "握鱼大手卷")
        fetch.assert_called_once_with(url, max_bytes=600000)

    @patch.object(helper, "http_get")
    def test_reject_api_and_foreign_pages_before_network(self, fetch):
        for url in ("https://gameta.gg/api/test", helper.GAMETA_BASE + "/api/test",
                    "https://example.org/petit-planet/zh-hans/recipes/"):
            with self.subTest(url=url), self.assertRaises(RuntimeError):
                helper.cmd_wiki_page(helper.build_parser().parse_args(["wiki-page", "--url", url]))
        fetch.assert_not_called()
