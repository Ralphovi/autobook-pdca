# Build notes — issue 141 / sepa-split-tags-and-ampersand-names

Base: `origin/main` 1092d7f. All edits are in `$PDCA_WORKTREE`. Nothing is committed or
pushed, and no PR is open.

## What changed (path:line on `main` → after the patch)

| File | On `main` | After | Change |
|---|---|---|---|
| `src/autobook/pipeline/profiles/sepa.toml` | header `:7-10` | new `:11-15` | header says line breaks may split a tag |
| same | `:21` (rule 1) | `:27-45` | `[\r\n]*` between any two characters of every tag, in the dropped-tag match and in the boundary lookahead |
| same | `:27` (rule 2) | `:51-55` | the same for the four kept tags |
| `src/autobook/pipeline/profiles/default.toml` | `:41-42` | `:41-44` | comment |
| same | `:44` (rule 8) | `:46` | `\b\d+\b` → `(?<!\d&)\b\d+\b(?!&\d)` |
| `docs/design/architecture/05-building-block-view.md` | `:592` | `:592-596` | `default` bullet |
| same | `:598` | `:602-608` | `sepa` bullet |
| same | after `:610` | `:621-639` | "Current limits", items (a), (b) with #183, and (c) |
| `tests/test_normaliser.py` | after `:172` | `:173-192` | `default` cases, criterion (2) |
| same | after `:200` | `:221-240` | the 4 × 4 matrix, criterion (1a) |
| same | after `:243` | `:284-294` | table rows, criteria (1b) and (1c) |

No change to `normaliser.py` or `NORMALISER_VERSION`, and no existing assertion is edited.

## Why this shape

- **The allowance has to be inside the patterns.** A rule can only replace its match with
  a space (`normaliser.py:111`), so no profile rule can rejoin a split tag before the tag
  rules run.
- **Verbose mode (`(?x)`).** Writing `[\r\n]*` between every character makes rule 1 about
  700 characters on one line. Verbose mode gives 18 lines with one tag per cell. With the
  `[\r\n]*`, layout and comments removed, both new patterns equal the `main` patterns
  character for character. I checked this mechanically, so no tag was dropped or added.
- **Not `\s*`.** It is shorter but would also accept spaces and tabs between tag letters.
  The brief limits the split to line breaks, and a space split is limit (a).
- **Not whitespace anchoring**, which the brief excludes (it breaks glued exports).
- **Rule 8.** Both lookarounds require a *digit* on the far side of `&`.
  `(?<!&)\b\d+\b(?!&)` is two `\d` shorter, but would also keep `&4711`, `4711&` and the
  `1` in `A&1`.

## Things to weigh at sign-off

1. **Version changes for every account.** For an empty user directory on this interpreter
   it goes from `1-6c90150551cc` to `1-91d08a9870af`, so a backtest re-run is forced.
2. **Item 2b ships with no real-data trigger.** The brief asks for this to be confirmed.
3. **Rule 8 only looks one character past the `&`** (Python lookbehind is fixed width).
   So `X1&4711` and `4711&0815X` also keep the run that `main` removed. The ch.5 wording
   ("a run that has `&` and a digit right next to it") covers this.
4. **`1&1` still disappears right after `NR.`, `REF ` or `KARTE `.** Rules 2 and 3 take
   the first `1`, then rule 8 takes the second. `main` does the same. Rules 1–7 are out of
   scope, and limit (c) does not mention this case.
5. **Leftover punctuation.** `1&1-4711` → `1&1-`, just as `H&M-4711` → `H&M-` on `main`.
6. **Limit (a) is worded a little more precisely than the brief.** A space-split tag that
   follows a *dropped* tag is removed with that value (`EREF+X IBA N+DE00ZZZ000` → ``).
   Its value only leaks after a kept value, so the doc says that.
7. **Limit (a) is still an IBAN-in-token path** (`SVWZ+MARKT IBA N+DE00ZZZ000` →
   `MARKT IBA N+DE00ZZZ000`). The brief accepts it, and the doc states it plainly.
8. **Test shape.** The matrix test calls
   `test_no_sepa_tag_and_no_dropped_value_survives` directly. That applies exactly its
   assertions, as (1a) asks, without editing the existing test.
9. **One row beyond the brief:** `EREF+ZZZ0815 S\nV\r\nW\rZ\n+BEISPIELMARKT`, a tag split
   at every position. The matrix only splits each tag once.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` reverted the production hunks:
  24 of 115 failed (the 16 matrix cases, 7 table rows and `1&1 TELECOM`). With the fix,
  115 passed. The 83 existing tests and all guards are green on both legs.
- **(b) Production path?** Yes. The tests call `normaliser.load()` on the package profiles
  from the worktree's `src/`, then `normalise()`. There is no mock or copied pattern.
- **(c) Fixture includes the fault?** Yes. The memos hold real `\n`, `\r\n`, `\r` and
  `\n\n` characters inside the tags. The matrix also asserts that no whole tag is left in
  the input memo.

## Checks run

- `engine/nox.sh gate` (Python 3.14): all sessions passed; 1556 tests passed, 1 skipped
  (no `gnucash`), 15 deselected. After that I made one doc-only wording edit and re-ran
  `fmt`, `lint`, `typos`, `docs` and C4-verify, all green.
- `test-3.12` and `test-3.13` on `tests/test_normaliser.py`: 115 passed each. 3.11 was not
  run (I found no `python3.11` on PATH).
- Extra, not shipped: every split combination of every tag, spaced and glued, with
  `\n`, `\r\n`, `\r` and `\n\r\n` (17,750 memos), gave the same token as unsplit. Long
  runs of line breaks showed no backtracking cost.
- `gitleaks` on `patch.diff`: no leaks. The pre-commit hook itself did not run, because
  nothing was committed.
- T2-threat-model script: no security-relevant path touched.
- Not run: C4-testenv-collect, and a local Codex review (wanted before any push).

## Housekeeping

- `.pdca-scratch/` in the worktree holds my repro scripts. It ignores itself through its
  own `.gitignore` and is not in `patch.diff`. I left it for the harness to reclaim.
- `test_normaliser.py` in this bundle is a copy of the patched `tests/test_normaliser.py`.
- Beyond the brief and the target source, I read `pdca.toml`, the runner scripts and the
  rubric to run the gates. After the patch was finished I also listed earlier bundles to
  see where the test copy goes, and printed this cycle's `notes.json` (the issue body and
  the external comment). Neither changed anything in the patch.
