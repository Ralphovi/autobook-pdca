# build-notes — issue 171 (refusal scan cost + card issuers)

All line numbers are in the worktree after the patch (`src/autobook/pipeline/statement_source.py`,
base 12f1bee). `admission.py` is **not edited**; `Scanned` (`:414-420`) is untouched.

## Change

1. **Issuer per body** (defect 2).
   - `_Parse.issuer` (one per file) becomes `_Parse.issuers: dict[int, (org, fid)]`, keyed by the
     top-level element's place (`tops - 1`) (`:657-668`). `_ended` records the first sign-on FI
     with `setdefault(self.tops - 1, …)` (`:1110`).
   - `open()` (`:912-918`) lets **every** top-level `OFX` start the sign-on path
     (`first or parent.tag == _ROOT`). Before, only the first top-level element did, because
     `_count` returns False for the second one. Below the top level, the "first only" rule is
     unchanged (the `once` / `admit` check), so the first FI on the path of a body is the one read.
     A nested `<OFX>` has `parent.path < 0` or a parent that is not the root, so it is no body.
   - `starts: array("q")` (`:662-665`, appended in `_count`, `:846`) holds the first statement
     slot of each top-level element. `scanned()` walks the slots in order and turns a slot into
     its body from it. Statements need no body field.
   - `read_statements` reads `issuers.get(0, (None, None))` (`:1489`): the one body of a file that
     is not refused for having several. A body with no FI gives `(None, None)`.
2. **Linear scan** (defect 1) — `scanned()` (`:1142-1185`). It no longer hashes `Scanned`. Its
   dedupe key is `(identity, markers, shape)`, with `shape` the number of the closings tuple in a
   `shapes` dict. That dict hashes a closings tuple once per distinct entry, not once per
   account. The result `Scanned(identity, markers, closings)` is built once per new key, so
   `==`/`hash`, order and contents are what they were. `_drain` (`:1357`) keeps the old "let go of
   the accounts as they are read" behaviour for the last pass.

## What I tried and ruled out

- **Put the body into `_Entry`** (first attempt; simplest: ~6 lines). It stops neighbouring
  statements of different bodies from sharing an entry, which broke the memory proportionality
  the junk tests exist for. Measured (peak/size, 1 MB of the repeated unit) for
  `<OFX><STMTRS/></OFX>`: **10.6×** (limit 8×; was 1.45×). No existing junk test has that shape,
  so it would have passed CI, but it is a hostile-file regression. Replaced with `starts`
  (now 1.87×, 1.61×, 1.25× for the three units I tried; `_report`'s neighbour sharing untouched).
- **Cap or truncate** the scan: out of scope per the brief (drops holds).
- **Make `Scanned` cache its hash / carry an id**: brief pins `Scanned`.
- **Edit `admission._scan`**: not needed; test (a) is green without it.

## Criterion (b) numbers (python3.13 -I, n = 1000, A = B = 1000)

- fixed: `EodBalance.__hash__` 2,000 calls (bound 4·(A+B) = 8,000); entries kept: 1,000, each with
  1,000 closings (the test asserts both, so nothing was dropped to get the count).
- reverted: 1,001,000 calls (test red: `1001000 hashes of a closing balance for 1000 + 1000`).

## Refutation questions

- **(a) Genuine red?** Yes. I reverted `src/` (`git apply -R` of the production diff) and re-ran:
  6 of the 12 new tests fail — both brief tests plus four body-boundary tests in `test_ofx.py`.
  Admission test pre-fix: holds are `cash_correction` on the ISSUER A identity only (the second
  card scanned under A, no `balance_conflict`). Hash test pre-fix: 1,001,000. The other 6 selected
  tests (nested `OFX` and similar) pass pre-fix too: they are
  guards on the boundary, not red evidence.
- **(b) Production path?** Yes. (a) goes through `autobook.cli.main(["propose", …])` → admission →
  `read_statements`. (b) imports the real `autobook.pipeline.statement_source` in a
  `python3.13 -I` subprocess, wraps the real `EodBalance.__hash__`, calls the real
  `read_statements`. No copy of production code.
- **(c) Fixture includes the fault?** Yes. (a) has two configured card sources (SOURCES `Card`
  with org EXAMPLE CARD, `Card2` with fid 9001), one admitted statement for the issuer-B card, a
  second body with `CORRECTFITID` and a conflicting closing, and the first body's issuer A
  matches only `Card2`, so a misattribution is visible. (b) has A = B = 1000 in one refused file.
  The test runs `sys.executable` when pytest is ≤ 3.13 (CI's legs), else `python3.13/12/11`;
  the C4 host has `~/.local/bin/python3.13` and the test **ran** here (not skipped): 6 failed / 6
  passed reverted vs 12 passed fixed in the target selection; full `tests/` (ignoring
  `tests/ledger`) 2598 passed, 15 skipped.

## Gates run

`nox -s fmt lint types` (ruff 0.14.2, mypy 1.18.2) all green. One mypy finding along the way:
`sys.version_info < (3, 14)` is constant-folded for `python_version = "3.11"` and made the rest
of the function "unreachable"; the test compares `(major, minor)` instead.
Not run: CI's 3.11/3.12/3.13 pytest legs (only the 3.14 venv + a 3.13 subprocess here).

## Notes for sign-off

- This touches statement admission's hold scan (INTEGRATION §4): §6 NEEDS-HUMAN by design.
- A statement outside any `OFX` (e.g. `<FOO><STMTRS>…`) is in a top-level element with no sign-on,
  so its issuer is `(None, None)`, as the brief's body boundary says.
- Conflicts with #172 on `statement_source.py`: re-resolve `scanned()`/`_Parse` by symbol.
- The second-body hold in a refused multi-body file now exists for a card that has an issuer,
  where before it was hidden. That is the intended effect.
