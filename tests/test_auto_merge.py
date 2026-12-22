import datetime as dt
import unittest
from unittest.mock import patch

from scripts import auto_merge_pr as am


class AutoMergeTests(unittest.TestCase):
    def test_pr_check_passed_accepts_bot_commit_status(self):
        def fake_gh(method, path, token, payload=None):
            if "/statuses" in path:
                return 200, [
                    {
                        "id": 20,
                        "context": "skydex/check-finding",
                        "state": "success",
                        "updated_at": "2026-12-22T05:00:00Z",
                        "creator": {"login": "github-actions[bot]"},
                    },
                    {
                        "id": 10,
                        "context": "skydex/check-finding",
                        "state": "pending",
                        "updated_at": "2026-12-22T04:59:00Z",
                        "creator": {"login": "github-actions[bot]"},
                    },
                ]
            return 200, {"check_runs": []}

        with patch.object(am, "gh_json", side_effect=fake_gh):
            self.assertTrue(am.pr_check_passed("macrogrants/skydex", "a" * 40, "tok"))

    def test_pr_check_passed_rejects_untrusted_creator(self):
        def fake_gh(method, path, token, payload=None):
            if "/statuses" in path:
                return 200, [
                    {
                        "id": 20,
                        "context": "skydex/check-finding",
                        "state": "success",
                        "updated_at": "2026-12-22T05:00:00Z",
                        "creator": {"login": "random-user"},
                    }
                ]
            return 200, {"check_runs": []}

        with patch.object(am, "gh_json", side_effect=fake_gh):
            self.assertFalse(am.pr_check_passed("macrogrants/skydex", "a" * 40, "tok"))

    def test_pr_check_passed_falls_back_to_legacy_check_run(self):
        def fake_gh(method, path, token, payload=None):
            if "/statuses" in path:
                return 200, []
            return 200, {
                "check_runs": [
                    {
                        "id": 5,
                        "status": "completed",
                        "conclusion": "success",
                        "completed_at": "2026-12-22T05:00:00Z",
                    }
                ]
            }

        with patch.object(am, "gh_json", side_effect=fake_gh):
            self.assertTrue(am.pr_check_passed("macrogrants/skydex", "a" * 40, "tok"))

    def test_brand_new_account_merges_under_cap_and_holds_at_cap(self):
        now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        pr = {
            "number": 9999,
            "state": "open",
            "draft": False,
            "user": {"login": "brandnewastro"},
            "author_association": "FIRST_TIME_CONTRIBUTOR",
        }
        files = [{"filename": "findings/new-star.md", "status": "added"}]

        def fake_gh(method, path, token, payload=None):
            if path.startswith("/users/"):
                return 200, {"created_at": now_iso}
            if method == "PUT" and path.endswith("/merge"):
                return 200, {"merged": True, "sha": "b" * 40}
            return 200, {}

        with patch.object(am, "gh_json", side_effect=fake_gh), \
             patch.object(am, "list_pr_files", return_value=files), \
             patch.object(am, "count_author_merged_prs", return_value=0), \
             patch.object(am, "count_author_recent_new_finding_merges", return_value=0), \
             patch.object(am, "post_pr_comment"), \
             patch.object(am, "revalidate_site"):
            merged, slugs, _, _ = am.process_pr("macrogrants/skydex", pr, "a" * 40, "tok", "")
            self.assertTrue(merged)
            self.assertEqual(slugs, ["new-star"])

        with patch.object(am, "gh_json", side_effect=fake_gh), \
             patch.object(am, "list_pr_files", return_value=files), \
             patch.object(am, "count_author_merged_prs", return_value=3), \
             patch.object(am, "count_author_recent_new_finding_merges", return_value=3), \
             patch.object(am, "post_pr_comment"), \
             patch.object(am, "revalidate_site"):
            merged, _, _, _ = am.process_pr("macrogrants/skydex", pr, "a" * 40, "tok", "")
            self.assertFalse(merged)


if __name__ == "__main__":
    unittest.main()
