"""Offline unit tests for BriefRadar's plain helper functions.

Run:  .venv/bin/python -m unittest test_brief_radar -v
These tests never touch the network or a model.
"""

import unittest
from pathlib import Path

import brief_radar


class WatchlistTests(unittest.TestCase):
    def test_watchlist_parses_repos(self):
        repos = brief_radar._read_watchlist()
        self.assertIn("OpenMinion/openminion", repos)
        self.assertTrue(all("/" in r for r in repos))


class SaveBriefTests(unittest.TestCase):
    def test_save_and_read_back(self):
        path = brief_radar._save_brief("unit-test.md", "# hello\n")
        try:
            self.assertEqual(path.read_text(encoding="utf-8"), "# hello\n")
            self.assertEqual(path.parent.name, "briefs")
        finally:
            path.unlink(missing_ok=True)

    def test_directory_traversal_is_stripped(self):
        path = brief_radar._save_brief("../../evil.md", "x")
        try:
            self.assertEqual(path.name, "evil.md")
            self.assertEqual(
                path.resolve().parent,
                (Path(brief_radar.BRIEFS_DIR)).resolve(),
            )
        finally:
            path.unlink(missing_ok=True)

    def test_non_markdown_rejected(self):
        with self.assertRaises(ValueError):
            brief_radar._save_brief("evil.sh", "x")


class CollectResearchTests(unittest.TestCase):
    def test_collect_combines_sources_and_isolates_errors(self):
        orig_repo = brief_radar._fetch_github_repo
        orig_hn = brief_radar._fetch_hackernews_top
        try:
            brief_radar._fetch_github_repo = (
                lambda r: {"repo": r, "stars": 1}
            )
            brief_radar._fetch_hackernews_top = (
                lambda limit=5: [{"title": "t", "score": 3}]
            )
            data = brief_radar._collect_research()
            self.assertEqual(len(data["repos"]), 3)
            self.assertEqual(data["hackernews_top"][0]["title"], "t")

            def boom(repo):
                raise ValueError("nope")

            brief_radar._fetch_github_repo = boom
            data = brief_radar._collect_research()
            self.assertIn("error", data["repos"][0])
        finally:
            brief_radar._fetch_github_repo = orig_repo
            brief_radar._fetch_hackernews_top = orig_hn


class ApprovalPolicyTests(unittest.TestCase):
    def test_only_save_brief_is_approved(self):
        self.assertTrue(
            brief_radar.approval_callback("save_brief", {}, "a1")
        )
        self.assertFalse(
            brief_radar.approval_callback("exec.run", {}, "a2")
        )


if __name__ == "__main__":
    unittest.main()
