# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: MIT OR Apache-2.0
"""The security regression gate must parse HTML rather than its whitespace."""

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).with_name("regression-test.py")
spec = importlib.util.spec_from_file_location("regression", SOURCE)
regression = importlib.util.module_from_spec(spec)
spec.loader.exec_module(regression)


class RegressionTests(unittest.TestCase):
    def test_valid_multiline_csp_passes_the_full_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            for name in [
                "robots.txt",
                "sitemap.xml",
                "manifest.json",
                "rss.xml",
                "search-index.json",
                "CNAME",
                "llms.txt",
            ]:
                (docs / name).write_text("present")
            (docs / "main.js").write_text("themeToggle ssg-search-btn navToggle")
            (docs / "index.html").write_text(
                '<meta\n http-equiv="Content-Security-Policy"\n content="default-src \'self\'">\n<a class="skip-link">Skip</a>'
            )
            with patch.object(regression, "__file__", str(root / "scripts/regression-test.py")):
                regression.run_regression()

    def test_missing_and_empty_policies_still_fail(self):
        for text in [
            '<meta http-equiv="Content-Security-Policy">',
            '<meta http-equiv="Content-Security-Policy" content="  ">',
            '<meta http-equiv="other" content="default-src self">',
        ]:
            parser = regression.SecurityMeta()
            parser.feed(text)
            self.assertFalse(parser.has_csp)

    def test_missing_assets_and_features_are_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            (docs / "robots.txt").write_text("")
            self.assertEqual(len(regression.essential_errors(docs)), 7)
            self.assertEqual(len(regression.client_errors(docs)), 1)
            (docs / "main.hash.js").write_text("")
            self.assertEqual(len(regression.client_errors(docs)), 3)
            (docs / "broken.html").write_text("<p>No security or skip link</p>")
            self.assertEqual(len(regression.html_errors(docs)), 2)
            with (
                patch.object(regression, "__file__", str(root / "scripts/regression-test.py")),
                self.assertRaises(SystemExit),
            ):
                regression.run_regression()

    def test_script_entrypoint(self):
        import runpy

        runpy.run_path(str(SOURCE.resolve()), run_name="__main__")


if __name__ == "__main__":
    unittest.main()
