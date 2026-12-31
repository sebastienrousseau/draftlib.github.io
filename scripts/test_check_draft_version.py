# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Unit tests for scripts/check-draft-version.py at 100% statement coverage."""

import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

SOURCE = Path(__file__).with_name("check-draft-version.py")
spec = importlib.util.spec_from_file_location("check_draft_version", SOURCE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class CheckDraftVersionTests(unittest.TestCase):
    def test_parse_semver_and_tolerance(self):
        self.assertEqual(mod.parse_semver("v0.0.63"), (0, 0, 63))
        with self.assertRaises(ValueError):
            mod.parse_semver("0.0.x")
        self.assertTrue(mod.is_within_tolerance((0, 0, 62), (0, 0, 63)))
        self.assertTrue(mod.is_within_tolerance((0, 1, 0), (0, 0, 63)))
        self.assertFalse(mod.is_within_tolerance((0, 0, 61), (0, 0, 63)))
        self.assertFalse(mod.is_within_tolerance((0, 0, 63), (0, 1, 0)))

    def test_site_checks_and_cli_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            posts = root / "_posts"
            posts.mkdir()

            # Empty posts dir (or only IPv4 literals) fails.
            (posts / "ip.md").write_text("responding at http://127.0.0.1:11434", encoding="utf-8")
            self.assertEqual(mod.main(["--offline"], root=root), 1)

            # Legacy 0.0.35 and stale 0.0.61 both fail against 0.0.63.
            (posts / "doc.md").write_text("draft 0.0.35 and since 0.0.61", encoding="utf-8")
            self.assertEqual(mod.main(["--latest", "0.0.63"], root=root), 1)

            # Current 0.0.63 passes --latest and --offline.
            (posts / "doc.md").write_text("Verified on draft 0.0.63.", encoding="utf-8")
            self.assertEqual(mod.main(["--latest", "0.0.63"], root=root), 0)
            self.assertEqual(mod.main(["--offline"], root=root), 0)

            # Missing argument to --latest raises ValueError.
            with self.assertRaises(ValueError):
                mod.resolve_target_version(["--latest"])

            # Live GitHub release lookup with GITHUB_TOKEN set.
            fake_resp = MagicMock()
            fake_resp.__enter__.return_value = io.StringIO(json.dumps({"tag_name": "v0.0.63"}))
            fake_resp.__exit__.return_value = False
            with (
                patch.dict("os.environ", {"GITHUB_TOKEN": "tok"}, clear=False),
                patch("urllib.request.urlopen", return_value=fake_resp),
            ):
                self.assertEqual(mod.main([], root=root), 0)

    def test_script_entrypoint(self):
        import runpy

        with (
            patch("sys.argv", ["check-draft-version.py", "--offline"]),
            self.assertRaises(SystemExit) as ctx,
        ):
            runpy.run_path(str(SOURCE.resolve()), run_name="__main__")
        self.assertEqual(ctx.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
