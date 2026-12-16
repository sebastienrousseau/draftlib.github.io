# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Publication claims and preserved HTML contracts for site post-processing."""

import importlib.util
import json
import os
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(os.environ.get("POST_BUILD_SOURCE", Path(__file__).with_name("post-build.py")))
spec = importlib.util.spec_from_file_location("post_build", SOURCE)
post = importlib.util.module_from_spec(spec)
spec.loader.exec_module(post)


class PostBuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.old_cwd = Path.cwd()
        os.chdir(self.temp.name)
        self.addCleanup(os.chdir, self.old_cwd)
        Path("public/sub").mkdir(parents=True)
        Path("public/assets").mkdir()
        Path("public/index.html").write_text("<h2>Head</h2><footer><h2>Foot</h2></footer>")
        Path("public/sub/index.html").write_text("<h2>Sub</h2><footer></footer>")

    def test_publication_claims_and_dates_are_supported(self):
        post.post_build()
        self.assertNotIn("every sentence is grounded", Path("docs/llms.txt").read_text())
        self.assertIn("traceability, not semantic truth", Path("docs/llms.txt").read_text())
        self.assertNotIn("<lastmod>2026-09-01</lastmod>", Path("docs/sitemap.xml").read_text())
        self.assertEqual(Path("docs/CNAME").read_text(), "draftlib.com\n")
        self.assertIn("https://draftlib.com/sub/", Path("docs/sitemap.xml").read_text())

    def test_discovery_omits_private_pages_and_replaces_existing_subtrees(self):
        Path("docs/sub").mkdir(parents=True)
        Path("docs/sub/old.txt").write_text("stale")
        Path("public/thanks").mkdir()
        Path("public/thanks/index.html").write_text("thanks")
        Path("public/manifest.json").write_text("{bad json")
        post.copy_output("public", "docs")
        self.assertFalse(Path("docs/sub/old.txt").exists())
        post.fix_manifests("public", "docs")
        self.assertEqual(post.write_discovery("public", "docs", "https://draftlib.com"), 2)
        self.assertNotIn("/thanks/", Path("docs/sitemap.xml").read_text())

    def test_placeholder_news_feeds_are_not_published(self):
        for directory in [Path("public"), Path("public/sub")]:
            (directory / "news-sitemap.xml").write_text("Unnamed Publication")
        post.copy_output("public", "docs")
        for directory in [Path("public"), Path("docs")]:
            self.assertEqual(list(directory.rglob("news-sitemap.xml")), [])
            self.assertTrue((directory / "sub/index.html").is_file())
        post.copy_output("public", "docs")
        self.assertEqual(list(Path("docs").rglob("news-sitemap.xml")), [])

    def test_manifest_colours_preserve_valid_values(self):
        post.fix_manifests("public", "docs")
        Path("public/manifest.json").write_text(
            json.dumps({"theme_color": None, "background_color": "#ffffff"})
        )
        post.fix_manifests("public", "docs")
        expected = {"theme_color": "#0b0e14", "background_color": "#ffffff"}
        self.assertEqual(json.loads(Path("public/manifest.json").read_text()), expected)
        post.fix_manifests("public", "docs")
        self.assertEqual(json.loads(Path("public/manifest.json").read_text()), expected)

    def test_markup_and_plain_code_remain_distinct(self):
        text = '<pre><code><span class="text plain"><div>raw</div></span></code></pre>'
        self.assertEqual(post.rewrite_markup(text, "https://example.com"), "<div>raw</div>")
        self.assertEqual(
            post.rewrite_markup("<pre><code>literal</code></pre>", "x"),
            "<pre><code>literal</code></pre>",
        )
        self.assertEqual(
            post.rewrite_markup(
                '<pre><code class="language-html"><section>raw</section></code></pre>', "x"
            ),
            "<section>raw</section>",
        )
        self.assertEqual(
            post.rewrite_markup("&lt;div class=&quot;x&quot;&gt;", "x"), '<div class="x">'
        )
        self.assertEqual(
            post.rewrite_markup(
                "http://localhost:8000/a http://127.0.0.1:8000/b", "https://example.com"
            ),
            "https://example.com/a https://example.com/b",
        )

    def test_ids_toc_and_footer_boundary(self):
        self.assertEqual(post.add_contents("<h2>No footer</h2>"), "<h2>No footer</h2>")
        text = '<!--TOC--><h2>Same</h2><h2>Same</h2><h3 id="kept">Keep</h3><h4>!?</h4><footer><h2>Foot</h2></footer>'
        result = post.add_contents(text)
        for value in [
            'id="same"',
            'id="same-2"',
            'id="kept"',
            'id="section"',
            'href="#same"',
            "<footer><h2>Foot</h2>",
        ]:
            self.assertIn(value, result)
        self.assertNotIn("<!--TOC-->", result)
        self.assertEqual(post.slugify("<b>A &amp; B</b>"), "a-b")
        self.assertIn('id="head"', post.add_contents("<h2>Head</h2><footer></footer>"))

    def test_accessibility_focus_and_unique_table_names(self):
        text = (
            '<pre>scroll</pre><pre tabindex="2">keep</pre>'
            + 'aria-label="Table, scrollable horizontally"' * 2
        )
        result = post.accessibility(text)
        self.assertIn('<pre tabindex="0">scroll', result)
        self.assertIn('<pre tabindex="2">keep', result)
        self.assertIn("Table 1,", result)
        self.assertIn("Table 2,", result)

    def test_script_entrypoint(self):
        with patch("sys.argv", [str(SOURCE)]):
            runpy.run_path(str(SOURCE.resolve()), run_name="__main__")
        self.assertTrue(Path("docs/sub/index.html").exists())


if __name__ == "__main__":
    unittest.main()
