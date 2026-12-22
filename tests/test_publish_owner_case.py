"""Publish's open-PR lookups match the GitHub owner login case-insensitively (issue #47).

`gh pr list --head <branch>` matches the bare branch name only (#58), so both lookups re-check
the owner in code: `_existing_pr` (stack mode) and `_one_open_pr` (none mode, #928). The owner
is read off the remote's URL, which may spell a login in another case than GitHub returns it in
`headRepositoryOwner.login`; GitHub logins are case-insensitive, so that row is still the PR.
Branch and base names are refs, and stay case-sensitive.

Only modules are imported, so with the production change reverted these cases still load, and
the mixed-case ones fail.
    PYTHONPATH=src python3 -m unittest tests.test_publish_owner_case
"""

from __future__ import annotations

import io
import json
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from pdca_harness import publish

URL = "https://example.test/org/repo/pull/7"


def _row(branch: str = "fix/1-fix", owner: str = "Example-User", base: str = "main") -> dict:
    return {"url": URL, "number": 7, "headRefName": branch,
            "headRepositoryOwner": {"login": owner}, "baseRefName": base}


class OwnerLoginCase(unittest.TestCase):

    def _gh(self, rows: list[dict]):
        done = subprocess.CompletedProcess([], 0, json.dumps(rows), "")
        return mock.patch.object(subprocess, "run", return_value=done)

    def _existing(self, rows: list[dict], branch: str, owner: str) -> str:
        with self._gh(rows), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return publish._existing_pr(["gh", "pr", "list"], branch, owner)

    def _one(self, rows: list[dict], branch: str, owner: str, base: str = "main") -> str:
        with self._gh(rows), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return publish._one_open_pr("org/repo", branch, owner, base)

    def test_existing_pr_matches_the_owner_in_any_case(self):
        for owner in ("Example-User", "example-user", "EXAMPLE-USER"):
            with self.subTest(owner=owner):
                self.assertEqual(self._existing([_row()], "fix/1-fix", owner), URL)

    def test_one_open_pr_matches_the_owner_in_any_case(self):
        for owner in ("Example-User", "example-user", "EXAMPLE-USER"):
            with self.subTest(owner=owner):
                self.assertEqual(self._one([_row()], "fix/1-fix", owner), URL)

    def test_another_owner_is_still_no_match(self):
        self.assertEqual(self._existing([_row(owner="someone-else")], "fix/1-fix",
                                        "example-user"), "")
        self.assertEqual(self._one([_row(owner="someone-else")], "fix/1-fix",
                                   "example-user"), "")

    def test_branch_and_base_stay_case_sensitive(self):
        self.assertEqual(self._existing([_row()], "FIX/1-fix", "example-user"), "")
        self.assertEqual(self._one([_row()], "FIX/1-fix", "example-user"), "")
        self.assertEqual(self._one([_row()], "fix/1-fix", "example-user", base="Main"), "")

    def test_a_login_that_is_not_a_string_or_is_empty_matches_nothing(self):
        for login in (None, "", 7):
            with self.subTest(login=login):
                self.assertEqual(self._one([_row(owner=login)], "fix/1-fix", "x"), "")
                self.assertEqual(self._existing([_row(owner=login)], "fix/1-fix", "x"), "")


if __name__ == "__main__":
    unittest.main()
