"""The review loop run by hand: ``review-file`` into a private file, ``decide`` back.

``decide`` refuses a review file that group or others have access to (proposal 0005
section 12), and a shell redirection under the usual umask ``022`` makes such a file. The
help of both commands says so, and the command it gives is taken out of the help and run
unchanged. The store is synthetic, built as ``tests/test_decide.py`` builds it.
"""

from __future__ import annotations

import os
import shlex
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from tests import test_decide

COMMAND = "(umask 077 && autobook review-file > FILE)"


class Shell:
    """``/bin/sh`` under umask ``022``, in an empty directory, ``autobook`` on ``PATH``."""

    def __init__(self, root: Path, config: Path) -> None:
        self.config = shlex.quote(str(config))
        self.work = root / "work"
        self.work.mkdir()
        # `autobook` itself need not be installed: a script runs it with this interpreter.
        bin_dir = root / "bin"
        bin_dir.mkdir()
        script = bin_dir / "autobook"
        run = "from autobook.cli import main; raise SystemExit(main())"
        script.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -c {shlex.quote(run)} "$@"\n',
            encoding="utf-8",
        )
        script.chmod(0o700)
        self.env = dict(
            os.environ,
            PATH=os.pathsep.join([str(bin_dir), os.environ.get("PATH", os.defpath)]),
            PYTHONPATH=os.pathsep.join(path for path in sys.path if path),
        )

    def run(self, command: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(  # noqa: S603 - our own script and the help's command
            ["/bin/sh", "-c", command],
            cwd=self.work,
            env=self.env,
            umask=0o022,
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )

    def help(self, command: str) -> str:
        shown = self.run(f"autobook {command} --help")
        assert shown.returncode == 0, shown.stderr
        return shown.stdout

    def decide(self, name: str) -> subprocess.CompletedProcess[str]:
        return self.run(f"autobook decide --from {name} --config {self.config}")

    def mode(self, name: str) -> int:
        return stat.S_IMODE((self.work / name).stat().st_mode)


@pytest.fixture
def shell(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Shell:
    """A shell whose store holds one pending row."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg-config"))
    world = test_decide.World(tmp_path, capsys)
    world.stage()
    return Shell(tmp_path, world.config)


def _collapsed(text: str) -> str:
    return " ".join(text.split())


def test_review_file_help_says_how_to_create_the_file_private(shell: Shell) -> None:
    shown = shell.help("review-file")
    # The command is on a line of its own, so that it can be copied.
    assert COMMAND in [line.strip() for line in shown.splitlines()]
    text = _collapsed(shown)
    assert "must be private to you (mode 0600)" in text
    assert "FILE must be a new file" in text
    assert "keeps the mode of an existing one" in text
    assert "For a file that exists already, run `chmod 600 FILE`" in text
    assert "`autobook decide --from FILE`" in text


def test_decide_help_says_the_file_must_be_private(shell: Shell) -> None:
    text = _collapsed(shell.help("decide"))
    assert "--from FILE the saved review file; it must be private to you (mode 0600)" in text


def test_the_command_the_help_gives_makes_a_file_decide_takes(shell: Shell) -> None:
    found = [ln for ln in shell.help("review-file").splitlines() if "umask 077" in ln]
    assert len(found) == 1, "the help of `review-file` gives no one command to run"

    written = shell.run(found[0])
    assert (written.returncode, written.stderr) == (0, "")
    assert shell.mode("FILE") == 0o600
    assert "MUSTERMARKT" in (shell.work / "FILE").read_text(encoding="utf-8")

    taken = shell.decide("FILE")
    assert taken.returncode == 0, taken.stderr


def test_a_plain_redirection_is_still_refused_until_chmod_600(shell: Shell) -> None:
    written = shell.run("autobook review-file > review.txt")
    assert (written.returncode, written.stderr) == (0, "")
    assert shell.mode("review.txt") == 0o644

    refused = shell.decide("review.txt")
    assert refused.returncode == 5, refused.stderr
    assert "mode 0644, not 0600" in refused.stderr

    taken = shell.run("chmod 600 review.txt")
    assert taken.returncode == 0, taken.stderr
    taken = shell.decide("review.txt")
    assert taken.returncode == 0, taken.stderr
