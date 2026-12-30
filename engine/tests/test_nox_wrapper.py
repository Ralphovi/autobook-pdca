"""Engine tests: nox.sh marks a patch's new files as tracked (pdca-harness#1119).

Run: python3 -m unittest discover -s engine/tests
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

INSTANCE = Path(__file__).resolve().parents[2]
SCRIPT = INSTANCE / "engine" / "nox.sh"


class NoxWrapper(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        # A stand-in for nox: it prints its arguments, then the files git tracks.
        fake = self.tmp / "bin" / "nox"
        fake.parent.mkdir()
        fake.write_text('#!/bin/sh\necho "args: $*"\ngit ls-files\n', encoding="utf-8")
        fake.chmod(0o755)
        self.primary = self.tmp / "autobook"
        self.primary.mkdir()
        self._git(self.primary, "init", "-q")
        (self.primary / "noxfile.py").write_text("", encoding="utf-8")
        (self.primary / ".gitignore").write_text("ignored\n", encoding="utf-8")
        self._git(self.primary, "add", ".")
        self._git(self.primary, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                  "-c", "commit.gpgsign=false", "commit", "-q", "-m", "base")
        self.lane = self.tmp / "lane"
        self._git(self.primary, "worktree", "add", "-q", "--detach", str(self.lane))

    def _git(self, repo: Path, *args: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], check=True,
                              capture_output=True, text=True).stdout

    def _gate(self, **env: str) -> list[str]:
        r = self._run(**env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, "")
        return r.stdout.splitlines()

    def _run(self, **env: str) -> subprocess.CompletedProcess[str]:
        base = {k: v for k, v in os.environ.items()
                if k not in ("PDCA_WORKTREE", "AUTOBOOK_REPO")}
        base["PATH"] = f"{self.tmp / 'bin'}{os.pathsep}{base['PATH']}"
        return subprocess.run(["bash", str(SCRIPT), "gate"], cwd=INSTANCE, env={**base, **env},
                              capture_output=True, text=True)

    def test_a_new_file_in_the_lane_is_tracked_when_nox_runs(self) -> None:
        for name in ("docs/new spec.md", "docs/:(top)odd.md", "ignored"):
            path = self.lane / name
            path.parent.mkdir(exist_ok=True)
            path.write_text("x\n", encoding="utf-8")
        out = self._gate(PDCA_WORKTREE=str(self.lane))
        self.assertEqual(out[0], "args: -s gate")
        self.assertIn("docs/new spec.md", out)
        self.assertIn("docs/:(top)odd.md", out)
        self.assertNotIn("ignored", out)
        # Nothing is staged: the index holds the names only.
        self.assertEqual(self._git(self.lane, "diff", "--cached", "--name-only"), "")

    def test_a_lane_without_new_files_runs_nox(self) -> None:
        self.assertEqual(self._gate(PDCA_WORKTREE=str(self.lane))[0], "args: -s gate")

    def test_an_inherited_index_of_another_checkout_is_not_written(self) -> None:
        (self.lane / "new.md").write_text("x\n", encoding="utf-8")
        self._run(PDCA_WORKTREE=str(self.lane),
                  GIT_INDEX_FILE=str(self.primary / ".git" / "index"))
        self.assertNotIn("new.md", self._git(self.primary, "ls-files"))
        self.assertIn("new.md", self._git(self.lane, "ls-files"))

    def test_a_failed_listing_is_reported_and_nox_still_runs(self) -> None:
        index = self._git(self.lane, "rev-parse", "--git-path", "index").strip()
        Path(index).write_bytes(b"broken")
        r = self._run(PDCA_WORKTREE=str(self.lane))
        self.assertIn("could not mark the patch's new files as tracked", r.stderr)
        self.assertIn("args: -s gate", r.stdout)

    def test_a_human_checkout_is_left_alone(self) -> None:
        (self.primary / "new.md").write_text("x\n", encoding="utf-8")
        for var in ("AUTOBOOK_REPO", "PDCA_WORKTREE"):  # the second: a primary, not a lane
            with self.subTest(var=var):
                self.assertNotIn("new.md", self._gate(**{var: str(self.primary)}))
        self.assertIn("?? new.md", self._git(self.primary, "status", "--porcelain"))


if __name__ == "__main__":
    unittest.main()
