"""The `python3.13` doctor row agrees with the Autobook test it serves (issue #54).

Ralphovi/autobook tests/test_ofx.py runs its <=3.13-only scan in the FIRST of python3.13,
python3.12, python3.11 found on PATH (C4-verify's own interpreter is 3.14, so
sys.executable never counts). The row must pass exactly when that interpreter exists and
reports <= 3.13. Each case runs the row's real command from this repo's pdca.toml under
/bin/sh with PATH set to a directory of fake interpreters.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _row() -> dict:
    with (ROOT / "pdca.toml").open("rb") as fh:
        checks = tomllib.load(fh)["doctor"]["checks"]
    return next(c for c in checks if c["id"] == "python3.13")


def _fake(bindir: Path, name: str, version: tuple[int, int]) -> None:
    """A stand-in `name` that runs its `-c` code with sys.version_info pinned to `version`."""
    script = bindir / name
    script.write_text(
        f"#!{sys.executable}\n"
        "import sys\n"
        "code = sys.argv[sys.argv.index('-c') + 1]\n"
        f"sys.version_info = {version!r}\n"
        "exec(code)\n"
    )
    script.chmod(0o755)


class PythonProbeRow(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.bindir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _passes(self) -> bool:
        r = subprocess.run(["/bin/sh", "-c", _row()["cmd"]],
                           env={"PATH": str(self.bindir)}, capture_output=True)
        return r.returncode == 0

    def test_level_is_warn(self) -> None:
        self.assertEqual(_row()["level"], "WARN")

    def test_no_older_interpreter_fails(self) -> None:
        self.assertFalse(self._passes())

    def test_each_listed_interpreter_alone_passes(self) -> None:
        for name, version in (("python3.13", (3, 13)), ("python3.12", (3, 12)),
                              ("python3.11", (3, 11))):
            with self.subTest(name=name):
                for f in self.bindir.glob("python3.1*"):
                    f.unlink()
                _fake(self.bindir, name, version)
                self.assertTrue(self._passes())

    def test_python3_10_is_not_probed(self) -> None:
        _fake(self.bindir, "python3.10", (3, 10))
        self.assertFalse(self._passes())

    def test_first_found_decides_like_the_test(self) -> None:
        # The test takes python3.13 when present, whatever it reports; so does the row.
        _fake(self.bindir, "python3.13", (3, 14))
        _fake(self.bindir, "python3.12", (3, 12))
        self.assertFalse(self._passes())


if __name__ == "__main__":
    unittest.main()
