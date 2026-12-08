# Adversarial review — issue_160 (round 10: ofx-parser-and-admission-core)

**Verdict: I could not refute the fix.** I re-ran the proof, reverted each of this round's two fixes on a scratch copy, and swept the parser's depth handling with generated inputs. None of it produced a failing case. No finding needs a human decision or a rebuild.

## The evidence (red→green)

- **Re-ran green.** I ran `tests/test_ofx.py` and `tests/test_admission.py` against `$PDCA_TARGET` with the instance venv (`PYTHONPATH=src`): **652 passed**. This matches `gate-logs/C4-verify.log` (657 green, of which 652 failed on the red leg). The 5 tests that passed on the red leg are `tests/test_skeleton.py`, which is expected. The toolchain was available, so this verdict is not provisional.
- **C4's red leg alone doesn't prove this round's tests.** It reverts to the stubs, so it would pass even if this round's new tests were green without this round's change. I closed that gap with mutations on a scratch copy:
  - **Carry-forward 1 (intraday `DTASOF` on any stated balance).** I put back the LEDGERBAL-only check in `src/autobook/pipeline/admission.py:562-570`. Result: **8 tests red**, among them the `intraday-available-balance*` and `intraday-balance-list-entry*` rejection cases and both `test_a_balance_dated_during_the_day_does_not_bridge_a_gap_in_its_currency` cases (`tests/test_admission.py:2040`).
  - **Carry-forward 2 (a stray closing tag ending a dropped level early).** I made `close` end the innermost let-go level at any unmatched closing tag (`src/autobook/pipeline/statement_source.py:1048-1050`). Result: **17 tests red**. They include `test_a_correction_record_holding_a_nesting_is_read_to_its_own_closing_tag` at depth 34 and 45 (`tests/test_admission.py:1449`, `DEPTHS = (34, 45)` at `:1315`) and the matching parser tests in `tests/test_ofx.py`.
  - So both regression tests go through the production path (`cli.main(["propose", …])` and `read_statements`) and fail without their fix. Neither is a tautology.

## The fix — attempted refutations

- **Depth limit / hold scan** (`statement_source.py:865-946` `open`/`_let_go`, `:770-783` `_mark`, `:1032-1052` `close`). I generated about 60k variants of a held file (one correction record, plus a closing balance that conflicts with an admitted one).
  - What I inserted: wrappers of 26 kinds (FOO, records, balances, accounts, statements, `INVSTMTRS`, `CURRENCY`, sign-on path, mixes), opened and closed, opened only, or opened then a stray `</ZZZ>`.
  - Where I put them: 16 positions, including before the marker, inside `FITID`, inside or around `LEDGERBAL`, `BANKACCTFROM`, `BANKTRANLIST` and `CURDEF`, and before `SIGNONMSGSRSV1`.
  - Depths and strays: 30–49, 64 and 100, with 14 stray tails.
  - Each deep result was compared with a shallow one at the same position in the wrapper cycle. **No deep variant lost a marker, an identity or a closing balance that the shallow one yielded.** Every difference went the safe way (more holds).
- **Cost of re-reporting.** I tried to make `_count_marker` (`:785-794`), which copies an already-reported statement's account list on every marker, cost quadratic time (2k alternating accounts × 2k markers, 30–45 nested statements). I instrumented it: the re-report path never triggered. Time stayed linear (0.08 s for 0.7 MB).
- **Intraday rule edges** (`admission.py:557-570`, `statement_source.py:191-194`, `:1236-1239`).
  - `000000.000` reads as midnight, `000000.001` is intraday, `240000` is intraday, and a time-zone bracket is ignored. All of this matches 0005 §4.6 rule 9 (`docs/design/proposals/draft/0005-beancount-ledger.md:419-430`).
  - A `DTASOF` with a 4-digit fraction doesn't match the date pattern, so it becomes "no usable date" (`undated_balance`, admitted as `not_possible`, carrying nothing). That is 0005's own definition (`:683`), so it isn't a gap in this fix.
- **Profile elements hidden in an unknown aggregate.**
  - A correction marker, `TRNAMT`, `CURRENCY`, `BALAMT`, `DTEND`, `CURDEF`, `STMTTRN`, `LEDGERBAL` or `FI` inside `<FOO>…</FOO>` is refused as not OFX. Holds are still scanned where they apply.
  - A nested `<FOO><ACCTID>…</ACCTID></FOO>` inside `BANKACCTFROM` is admitted and ignored, and the direct `ACCTID` stays the identity. The `_PLACE` comment documents that choice (`statement_source.py:268-272`: names used elsewhere are not placed, and a value that is never read can't hide anything). I'm not filing it.
- **Store, transaction and CLI** (`staging.py:159-245`, `cli.py:288-342`).
  - The ledger load and every admission run inside one `BEGIN IMMEDIATE` and are rolled back on any `BaseException`.
  - The private-mode check, schema check and `--originals-from` (bytes only) match the brief. I found no path that commits per file.
- **Config identity matching** (`config.py` `Source.matches`, `_no_duplicates`). Two card sources whose issuers overlap (one keyed on org, one on fid) both match a statement, which is then rejected as ambiguous (fails closed). Values are compared exactly, unstripped, so a stray space fails closed too.
- **Gate scope.** `gate-logs/C4-ci.log:116` shows `nox -s gate` ran on 3.14 only. I parsed the new and changed modules with the 3.11 grammar (`ast.parse(feature_version=(3,11))`): all parse, and they use no post-3.11 standard-library API that I could find (`tomllib` and `datetime.UTC` are 3.11). CI's `test-matrix` remains the authority.

## The verdict — where the reviewer might have rationalized

- `check-gates.json` row C4-verify ("red without the fix (652 of 657 failed)") is accurate, but on its own it only shows the suite fails against the stubs. My mutations above back up the claim that this round's own tests fail without their fixes, so I don't consider it unwarranted.
- The two remaining docstring caveats are already disclosed (`statement_source.py:86-90`, `:924-925`: a scanned element let go of only when 38 scanned levels are nested). The sweep, which included 38+ levels of scanned wrappers, found no lost hold. I'm not filing them.

**Nothing found for a human to decide; no NEEDS-HUMAN items.**

<!-- pdca:leaf-complete -->
