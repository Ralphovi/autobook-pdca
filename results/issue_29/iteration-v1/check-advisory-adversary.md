# Adversarial review — issue 29 / linkage-backtest-report

Scope: `patch.diff` (trial.py linkage report + `linkage` subcommand, a #28 `bill_matcher.py` relaxation, docs, `tests/test_linkage.py`), grounded on `$PDCA_TARGET` with the patch applied.

## The evidence: attempted to refute it and could not

- **Red→green re-run.** On the patched target, with the instance venv: `tests/test_linkage.py`, `tests/test_backtest.py` and `tests/test_bill_matcher.py` give 74 passed. `gate-logs/C4-verify.log` shows 27 of 27 red on the reverted tree. Each red is an `AttributeError` on `trial.linkage` inside a test body, or argparse's `invalid choice: 'linkage'`. There are 0 setup or collection errors, so no fixture or module-level import hides a new name.
- **The tests exercise the production path, not a copy.** I applied six mutants to a scratch copy of `src/autobook/pipeline/trial.py`, and the suite killed every one:
  - residual split judged on an association map built from all months (the brief's planted case): 1 fail;
  - this month's pairs joining the history before its own residual (`trial.py:580` vs `:594-599`): 1 fail;
  - no `already_linked` carried between months (`trial.py:562`): 4 fail;
  - tie-break flipped to the largest token (`trial.py:462-467`): 1 fail;
  - lag sign flipped: 2 fail;
  - kNN residual also counted for the first month: 3 fail.
  Removing the empty-query skip at `bill_matcher.py:557` also turns 2 linkage tests red. `test_the_residual_is_what_the_backtest_abstains_on` checks `abstained` against the real `trial.backtest` output, not against a re-implementation.
- **The CLI tests can't pass for the wrong reason.** Every CLI test asserts the command's own stderr text or `"report": "linkage"`. `test_cli_a_missing_flag_is_argparses_refusal` requires `--paperless-url` in stderr, which the reverted tree's "invalid choice" message lacks. The verify log confirms it goes red.
- **Privacy and exit paths hold.** `_refused` (`trial.py:747-760`) only echoes a leading field path whose root is in `_SETTINGS`. #27's URL, secret and unreachable messages never start with one, so the URL path, query and token can't reach stderr. `lookup_token` validates the URL (`paperless.py:363-369`) before it runs `secret-tool`. NaN or infinite thresholds are refused by `KnnIndex.build`'s range check. The corpus contract requires `amount_cents >= 1`, as `BankRow` does, so no valid corpus row can make the matcher abort the report.
- **The backtest is untouched.** The `_by_month` / `_history` refactor keeps `backtest`'s month set and history rule. `tests/test_backtest.py` passes unmodified (C4-ci: 735 passed; the one skip is the pre-existing `gnucash` import).

## Findings

- NEEDS-HUMAN [human] — Memos that normalise to an **empty token** count as agreement, and that inflates exactly the numbers proposal 0002 is accepted on. See `src/autobook/pipeline/trial.py:479` (`_dominant(tokens)[0] == token`), `:599` (`tokens[rows[position].token] += 1`, blank included) and `:482-491`. A concrete case I ran against the production `trial.linkage` with an empty normaliser:
  - Three rows with memo `"0815 4711"` (all digits, so the token is `''`), booked to three *different* destination accounts.
  - Each row is paired to a bill of the same correspondent.
  - Result: `residual.split.agrees == 2` and `agreement_bands["[0.9,1]"]` → `{"correspondents": 1, "pairs": 3}`.

  Bank memos made only of reference numbers are typical of direct debits, which are the rows bills are most likely to pair with. Such rows say nothing about a correspondent↔merchant association, yet they land in `agrees` and the top band. ch.5 discloses the behaviour (`05-building-block-view.md:923-924`: "counts here like any other"), and the brief's definition does not exclude blank tokens. Whether a blank token should count as `agrees`, be split out, or be counted separately is therefore a decision on what D2 is meant to measure, not a builder slip.
- Informational (no action unless the human wants it): the patch changes #28's contract at `bill_matcher.py:209`. `credit_note_types=()` is now valid for **every** `MatchConfig` caller, including future staging, not only for the linkage backtest. That relaxation is tested only indirectly, through `tests/test_linkage.py`; `tests/test_bill_matcher.py` has no case that accepts an empty tuple or checks the skipped second query. The brief allows a #28 change only if a defect forces it and build-notes name it. I can't see build-notes, so the human should check that at sign-off together with the existing T2 `UNVERIFIABLE` row for `bill_matcher.py`. I think the change itself is safe: the skip at `:557` avoids the live client's "ask for all" refusal rather than bypassing it.
- Informational: `main`'s catch-all `except (OSError, UnicodeDecodeError)` (`trial.py:835`, "cannot read the corpus") now also wraps paperless I/O. An `OSError` that escapes #27's client would be misreported as a corpus read failure, for example from `paperless.py:600`, where the HTTPS connection is built outside `_get`'s `try`. It still exits 2, writes no report and leaks nothing, so the only cost is a misleading message. It is low-probability and arguably #27's surface, so I'm not filing it.

Summary: I tried to refute the red→green evidence (re-run, six invariant mutants plus a matcher mutant, CLI false-pass), the no-future residual split, the batch carry-over, the privacy and exit paths, and the backtest's integrity, and could not. The one substantive finding is a definitional question for the human: blank tokens count as agreement.

<!-- pdca:leaf-complete -->
