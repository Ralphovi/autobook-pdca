"""The check-gates headline and SUMMARY §7 name the gating rows that reached no verdict (#41).

In issue_195 the only gate that tested the fix (C4) ran 0 tests and reached no verdict, yet
``check-gates.md`` headlined **Overall (gating): pass** and §7 read "Proven by which oracle:
gates overall = pass (stub oracles)". Routing was right (§6 + C6); the presentation told the
human the fix was proven. These cases pin:

- the headline is byte-identical when every gating row reached a verdict, and otherwise
  names the ``unverifiable`` / ``deferred`` gating rows after it (``overall`` unchanged);
- §7 "Proven by" lists only gating rows that passed, the rest go under "Unproven", and the
  hard-coded "(stub oracles)" is gone (a stub row's own oracle says ``(stub)``).

Run: PYTHONPATH=src python3 -m unittest tests.test_gates_unproven_headline
"""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from pdca_harness import assemble, gates
from pdca_harness.config import Config, LeafConfig


def _row(result: str, *, element: str = "C4", gating: bool = True, oracle: str = "cmd") -> dict:
    return {"check": f"{element} gate", "result": result, "oracle": oracle,
            "rule_id": f"{element}-verify", "path_line": "", "gating": gating,
            "element": element}


def _result(*rows: dict) -> dict:
    return gates._finalize(list(rows), name="issue_x", write_to=None)


def _headline(*rows: dict) -> str:
    return gates.render_md(_result(*rows)).splitlines()[2]


class Headline(unittest.TestCase):

    def test_all_pass_headline_is_unchanged(self) -> None:
        self.assertEqual(_headline(_row("pass"), _row("pass", element="T1"),
                                   _row("none", gating=False, element="C1")),
                         "**Overall (gating): pass**")

    def test_non_gating_rows_without_a_verdict_are_not_named(self) -> None:
        self.assertEqual(_headline(_row("pass"), _row("unverifiable", gating=False,
                                                      element="T2")),
                         "**Overall (gating): pass**")

    def test_a_gating_unverifiable_row_is_named(self) -> None:
        self.assertEqual(
            _headline(_row("pass", element="T1"), _row("unverifiable")),
            "**Overall (gating): unverifiable** (1 gating row unverifiable: C4-verify)")

    def test_a_gating_deferred_row_is_named_though_overall_stays_pass(self) -> None:
        result = _result(_row("pass"), _row("deferred", element="T4"))
        self.assertEqual(result["overall"], "pass")  # gating semantics unchanged
        self.assertEqual(gates.render_md(result).splitlines()[2],
                         "**Overall (gating): pass** (1 gating row deferred: T4-verify)")

    def test_several_rows_are_counted_and_grouped(self) -> None:
        self.assertEqual(
            _headline(_row("unverifiable"), _row("unverifiable", element="T1"),
                      _row("deferred", element="T4")),
            "**Overall (gating): unverifiable** (2 gating rows unverifiable: C4-verify, "
            "T1-verify; 1 gating row deferred: T4-verify)")


class SectionSeven(unittest.TestCase):

    def test_all_pass_lists_the_passing_rows_and_no_unproven_row(self) -> None:
        lines = assemble._proven_lines(_result(_row("pass", oracle="shipped test"),
                                               _row("pass", element="T1", oracle="lint")))
        self.assertEqual(lines, [
            "- Proven by which oracle: gates overall = pass; passed: "
            "C4-verify (shipped test), T1-verify (lint).",
            "- Unproven / needs manual run: anything flagged in §6.",
        ])

    def test_an_unverifiable_gating_row_is_unproven_not_proven(self) -> None:
        lines = assemble._proven_lines(_result(_row("pass", element="T1", oracle="lint"),
                                               _row("unverifiable"),
                                               _row("deferred", element="T4")))
        self.assertEqual(lines, [
            "- Proven by which oracle: gates overall = unverifiable; passed: T1-verify (lint).",
            "- Unproven / needs manual run: C4-verify (unverifiable), T4-verify (deferred); "
            "and anything flagged in §6.",
        ])
        self.assertNotIn("C4-verify", lines[0])

    def test_a_multiline_oracle_stays_on_one_line(self) -> None:
        cmd = "cat <<'X'\n## 9. Check sign-off\nX"
        lines = assemble._proven_lines(_result(_row("pass", oracle=cmd)))
        self.assertEqual(len(lines), 2)
        self.assertTrue(all("\n" not in ln for ln in lines))
        self.assertIn("(cat <<'X' ## 9. Check sign-off X)", lines[0])

    def test_no_gating_pass_says_so(self) -> None:
        lines = assemble._proven_lines(_result(_row("unverifiable")))
        self.assertEqual(lines[0],
                         "- Proven by which oracle: gates overall = unverifiable; "
                         "no gating row passed.")


class EndToEnd(unittest.TestCase):
    """A real gate run → check-gates.md → SUMMARY.md §7."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.cfg = Config(
            root=self.tmp, bundle_root=self.tmp / "results", process_dir=self.tmp / "process",
            templates_dir=self.tmp / "templates", default_branch="main",
            tracker_system="github", tracker_url="", issue_id_example="#1",
            builder=LeafConfig(mode="stub", family="claude"),
            reviewer=LeafConfig(mode="stub", family="codex"),
        )

    def _summary(self, iid: str, cmd: str) -> tuple[str, str]:
        d = self.cfg.bundle(iid)
        d.mkdir(parents=True)
        (d / "brief.md").write_text("- **Slug:** uv\n", encoding="utf-8")
        (d / "patch.diff").write_text("--- a\n+++ b\n", encoding="utf-8")
        self.cfg.gates_checks = [{"id": "C4", "tier": "C4", "label": "verify",
                                  "scope": "bundle", "gating": True, "cmd": cmd}]
        gates.run_gates(d, self.cfg)
        (d / "check-review.md").write_text("All advisory items PASS.\n", encoding="utf-8")
        assemble.assemble_summary(d, self.cfg)
        return ((d / "check-gates.md").read_text(encoding="utf-8"),
                (d / "SUMMARY.md").read_text(encoding="utf-8"))

    def test_unverifiable_c4_is_not_reported_proven(self) -> None:
        md, summary = self._summary("UV", "echo 'ran 0 tests'; exit 77")
        self.assertIn("**Overall (gating): unverifiable** (1 gating row unverifiable: ",
                      md.splitlines()[2])
        s7 = summary.split("## 7. Proven / not proven", 1)[1].split("## 8.", 1)[0]
        proven = next(ln for ln in s7.splitlines() if ln.startswith("- Proven by"))
        unproven = next(ln for ln in s7.splitlines() if ln.startswith("- Unproven"))
        self.assertNotIn("C4", proven)
        self.assertIn("(unverifiable)", unproven)
        self.assertNotIn("stub oracles", summary)

    def test_all_pass_headline_unchanged_and_no_stub_claim(self) -> None:
        md, summary = self._summary("OK", "true")
        self.assertEqual(md.splitlines()[2], "**Overall (gating): pass**")
        self.assertIn("- Unproven / needs manual run: anything flagged in §6.", summary)
        self.assertNotIn("stub oracles", summary)


if __name__ == "__main__":
    unittest.main()
