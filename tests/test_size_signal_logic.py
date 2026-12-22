"""The production-code ("logic") size rule of the Check-time backstop (Ralphovi/autobook-pdca#43).

Local to autobook-pdca until eduralph/pdca-harness#719 lands the same split upstream. The
backstop measured the whole ``patch.diff``, so tests, docs and Markdown counted toward
"oversized" exactly as production code did. ``[driver.size_signal] logic_globs`` names the
production paths and ``logic_kb`` thresholds the bytes the patch ADDS there.
"""

from __future__ import annotations

import shutil
import tempfile
import tomllib
import unittest
from pathlib import Path
from types import SimpleNamespace

from pdca_harness import size_signal

ROOT = Path(__file__).resolve().parents[1]


def _section(path: str, added: list[str], removed: tuple[str, ...] = ()) -> str:
    body = "".join(f"-{r}\n" for r in removed) + "".join(f"+{a}\n" for a in added)
    return (f"diff --git a/{path} b/{path}\nindex 1111111..2222222 100644\n"
            f"--- a/{path}\n+++ b/{path}\n@@ -1,{len(removed)} +1,{len(added)} @@\n{body}")


def _cfg(**signal) -> SimpleNamespace:
    return SimpleNamespace(size_signal=signal)


class LogicBytes(unittest.TestCase):
    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, True)

    def _patch(self, text: str) -> Path:
        p = self.d / "patch.diff"
        p.write_text(text, encoding="utf-8")
        return p

    def test_counts_only_lines_added_under_the_production_globs(self) -> None:
        patch = self._patch(
            _section("src/autobook/ledger.py", ["abc", "de"], removed=("old line",))
            + _section("tests/test_ledger.py", ["x" * 500])
            + _section("docs/design/spec.md", ["y" * 500])
            + _section("README.md", ["z" * 500]))
        # "abc\n" + "de\n": the removed line, the headers and the other files do not count.
        self.assertEqual(size_signal.logic_bytes(patch, ("src/*",)), 7)

    def test_a_new_file_counts_and_its_plus_plus_plus_header_does_not(self) -> None:
        patch = self._patch(
            "diff --git a/src/pkg/new.py b/src/pkg/new.py\nnew file mode 100644\n"
            "index 0000000..1111111\n--- /dev/null\n+++ b/src/pkg/new.py\n"
            "@@ -0,0 +1,2 @@\n+a\n+bb\n")
        self.assertEqual(size_signal.logic_bytes(patch, ("src/*",)), 5)

    def test_no_globs_measures_nothing_rather_than_everything(self) -> None:
        patch = self._patch(_section("src/a.py", ["x" * 100]))
        self.assertEqual(size_signal.logic_bytes(patch, ()), 0)

    def test_measure_records_it_from_the_config(self) -> None:
        self._patch(_section("src/a.py", ["x" * 99]) + _section("tests/t.py", ["y" * 99]))
        signal = size_signal.measure(self.d, _cfg(logic_globs=["src/*"]))
        self.assertEqual(signal["logic_bytes"], 100)
        self.assertGreater(signal["patch_bytes"], 200)
        self.assertEqual(size_signal.measure(self.d)["logic_bytes"], 0)   # no config

    def test_a_rename_counts_by_where_the_file_lands(self) -> None:
        def renamed(src: str, dst: str) -> str:
            return (f"diff --git a/{src} b/{dst}\nsimilarity index 90%\nrename from {src}\n"
                    f"rename to {dst}\n--- a/{src}\n+++ b/{dst}\n@@ -1 +1,2 @@\n ctx\n+abc\n")
        self.assertEqual(size_signal.logic_bytes(
            self._patch(renamed("src/a.py", "tools/a.py")), ("src/*",)), 0)
        self.assertEqual(size_signal.logic_bytes(
            self._patch(renamed("tools/a.py", "src/a.py")), ("src/*",)), 4)

    def test_raw_bytes_are_counted_and_a_missing_final_newline_is_not(self) -> None:
        p = self.d / "patch.diff"
        p.write_bytes(b"diff --git a/src/a.py b/src/a.py\n--- a/src/a.py\n+++ b/src/a.py\n"
                      b"@@ -0,0 +1,2 @@\n+ab\r\n+\xff\n\\ No newline at end of file\n")
        # "ab\r\n" is 4 bytes; "\xff" is one byte with no newline after it.
        self.assertEqual(size_signal.logic_bytes(p, ("src/*",)), 5)

    def test_a_plain_unified_diff_is_measured_too(self) -> None:
        patch = self._patch(
            "--- a/src/a.py\t2026-12-21\n+++ b/src/a.py\t2026-12-21\n@@ -1 +1,2 @@\n ctx\n+abc\n"
            "--- tests/t.py\n+++ tests/t.py\n@@ -0,0 +1 @@\n+zzzzzz\n")
        self.assertEqual(size_signal.logic_bytes(patch, ("src/*",)), 4)

    def test_git_mnemonic_prefixes_fall_back_to_the_plus_header(self) -> None:
        patch = self._patch(
            "diff --git i/src/a.py w/src/a.py\nindex 1..2 100644\n--- i/src/a.py\n"
            "+++ w/src/a.py\n@@ -0,0 +1 @@\n+abc\n")
        self.assertEqual(size_signal.logic_bytes(patch, ("src/*",)), 4)

    def test_a_plain_diff_keeps_a_real_one_letter_directory(self) -> None:
        patch = self._patch("--- c/src/a.py\n+++ c/src/a.py\n@@ -0,0 +1 @@\n+abc\n")
        self.assertEqual(size_signal.logic_bytes(patch, ("src/*",)), 0)
        self.assertEqual(size_signal.logic_bytes(patch, ("c/src/*",)), 4)

    def test_a_quoted_mnemonic_plus_path_is_unquoted_then_unprefixed(self) -> None:
        # Ralphovi/autobook-pdca#49: the quote and escapes stayed, so `src/*` never matched.
        p = self.d / "patch.diff"
        p.write_bytes(
            b'diff --git "i/src/caf\\303\\251.py" "w/src/caf\\303\\251.py"\n'
            b'index 1..2 100644\n--- "i/src/caf\\303\\251.py"\n'
            b'+++ "w/src/caf\\303\\251.py"\n@@ -0,0 +1 @@\n+abc\n')
        self.assertEqual(size_signal.logic_bytes(p, ("src/*",)), 4)
        self.assertEqual(size_signal.logic_bytes(p, ("src/caf\u00e9.py",)), 4)

    def test_a_quoted_b_plus_path_in_a_plain_diff_is_unquoted(self) -> None:
        p = self.d / "patch.diff"
        p.write_bytes(b'--- "a/src/x\\ty.py"\t2026-12-21\n+++ "b/src/x\\ty.py"\t2026-12-21\n'
                      b'@@ -0,0 +1 @@\n+abc\n')
        self.assertEqual(size_signal.logic_bytes(p, ("src/x\ty.py",)), 4)

    def test_octal_escaped_utf8_in_a_plus_path_decodes_to_the_name(self) -> None:
        self.assertEqual(size_signal._plus_path(b'+++ "b/src/\\346\\227\\245.py"', git=False),
                         "src/\u65e5.py")
        self.assertEqual(size_signal._plus_path(b'+++ "w/src/caf\\303\\251.py"', git=True),
                         "src/caf\u00e9.py")
        # A plain diff never drops a mnemonic prefix, quoted or not.
        self.assertEqual(size_signal._plus_path(b'+++ "c/src/a.py"', git=False), "c/src/a.py")

    def test_unquoted_and_malformed_plus_paths_are_unchanged(self) -> None:
        pp = size_signal._plus_path
        self.assertEqual(pp(b"+++ b/src/a.py\t2026-12-21", git=False), "src/a.py")
        self.assertEqual(pp(b"+++ w/src/a.py", git=True), "src/a.py")
        self.assertEqual(pp(b"+++ src/a.py", git=False), "src/a.py")
        self.assertIsNone(pp(b"+++ /dev/null", git=False))
        self.assertEqual(pp(b'+++ "b/src/a\\q.py"', git=False), '"b/src/a\\q.py"')
        self.assertEqual(pp(b'+++ "b/src/a.py" x', git=False), '"b/src/a.py" x')

    def test_a_hunk_line_that_looks_like_a_header_stays_a_line(self) -> None:
        # Inside the hunk: a removed "-- x" and an added "++ y" read as `--- x` / `+++ y`.
        patch = self._patch(
            "diff --git a/src/a.py b/src/a.py\n--- a/src/a.py\n+++ b/src/a.py\n"
            "@@ -1 +1,2 @@\n--- x\n+++ y\n+ok\n"
            + _section("tests/t.py", ["zzzz"]))
        self.assertEqual(size_signal.logic_bytes(patch, ("src/*",)), len("++ y\nok\n"))

    def test_a_record_from_before_the_rule_is_remeasured(self) -> None:
        self._patch(_section("src/a.py", ["x" * 99]))
        (self.d / size_signal.SIGNAL_FILE).write_text(
            '{"patch_bytes": 1, "patch_files": 1, "rounds": 0}', encoding="utf-8")
        cfg = _cfg(logic_globs=["src/*"])
        self.assertEqual(size_signal.current(self.d, cfg)["logic_bytes"], 100)
        # Without the rule configured, the recorded signal still wins, as before.
        self.assertNotIn("logic_bytes", size_signal.current(self.d, _cfg()))

    def test_malformed_globs_are_dropped_not_raised(self) -> None:
        self.assertEqual(size_signal._logic_globs(_cfg(logic_globs=5)), ())
        self.assertEqual(size_signal._logic_globs(_cfg(logic_globs=["src/*", 3, " "])),
                         ("src/*",))
        self.assertEqual(size_signal._logic_globs(_cfg(logic_globs="src/*")), ("src/*",))


class TheLogicRule(unittest.TestCase):
    def test_fires_at_its_threshold_and_names_production_code(self) -> None:
        cfg = _cfg(logic_kb=150, patch_kb=0, patch_files=0, rounds=0)
        self.assertEqual(size_signal.oversize_reasons({"logic_bytes": 149 * 1024}, cfg), [])
        reasons = size_signal.oversize_reasons({"logic_bytes": 150 * 1024}, cfg)
        self.assertEqual(reasons, ["production code is 150 KB (threshold 150 KB)"])

    def test_an_absurd_recorded_value_does_not_raise(self) -> None:
        cfg = _cfg(logic_kb=150)
        reasons = size_signal.oversize_reasons({"logic_bytes": 10**400}, cfg)
        self.assertEqual(len(reasons), 1)

    def test_is_off_by_default(self) -> None:
        self.assertEqual(size_signal.DEFAULT_THRESHOLDS["logic_kb"], 0)
        self.assertEqual(size_signal.oversize_reasons({"logic_bytes": 10**9}, _cfg()), [])

    def test_with_the_other_rules_off_a_big_test_heavy_patch_does_not_fire(self) -> None:
        cfg = _cfg(logic_kb=150, patch_kb=0, patch_files=0, rounds=0)
        signal = {"patch_bytes": 400 * 1024, "patch_files": 40, "rounds": 5,
                  "logic_bytes": 20 * 1024}
        self.assertEqual(size_signal.oversize_reasons(signal, cfg), [])


class TheInstanceConfig(unittest.TestCase):
    """autobook-pdca's own pdca.toml: production code is src/, at 150 KB, nothing else."""

    def test_pdca_toml_sizes_on_production_code_only(self) -> None:
        driver = tomllib.loads((ROOT / "pdca.toml").read_text(encoding="utf-8"))["driver"]
        self.assertEqual(driver["size_signal"], {
            "patch_kb": 0, "patch_files": 0, "rounds": 0,
            "logic_kb": 150, "logic_globs": ["src/*"]})


if __name__ == "__main__":
    unittest.main()
