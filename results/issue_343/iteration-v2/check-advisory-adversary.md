# Adversarial review — review-file-case-audit (iteration 2)

How this was checked: I ran the suite in a scratch copy of the target (Python 3.14, dependencies from PyPI), with probe tests on the unchanged `src/` and one mutation of `src/`. `$PDCA_TARGET` was not modified. The probes are not in the patch.

## Refutations

- NEEDS-HUMAN [impl] — **Parts that the code contradicts are listed as `untested`, so the record hides defects.** Criterion 4 wants these as `defect`, each with a sentence, a drafted issue and a §6 entry. `Untested()` says only that nobody wrote a test. Each part below failed on the unchanged code:
  - `tests/review_file_cases.py:644` (C190, "`held_match` null" with a copy): the renderer records the held form, `{'line': None, 'match_source': 'chosen', …, 'count': 2}`. `_held_match` (`src/autobook/pipeline/review_file.py:517`, `:544`) does not exclude `unverified` rows. The case (`docs/design/specs/review-file/v1.md:3043`) says "`null`, not the held form of C32".
  - `tests/review_file_cases.py:645` (C190, "saved as written or without the row"): `decide` exits 5 both times with "the row no longer holds the match the review showed". The case says accepted, nothing recorded. The refusal is of the whole file, and leaving the row out does not avoid it. No listed `Defect` sentence describes this.
  - `tests/review_file_cases.py:730` (C210) and `:739` (C211), "`m` on M: reapproved": exit 5 with the same message. This is exactly the `REASSERT` defect, which the list does use for C45, C189, C197 and C198.
  - `tests/review_file_cases.py:729` (C210, "written"): the renderer marks M's line `m`, where the case wants all three lines `-` (`v1.md:3058`). This is the `PRE_MARK` defect.
  - `tests/review_file_cases.py:616` (C180, "saved as written or with `s`"): the `s` half is accepted. The file as the renderer writes it, with `m` on X, exits 5. This is `PRE_MARK` again, bundled with a half that conforms.

  Relabel these, add the new C190 defect, and probe the other `X` parts on `unverified` rows (C187, C192, C199, C211) before calling them merely untested.

- NEEDS-HUMAN [impl] — **`tests/review_file_cases.py:1185` (C341, "an account gone: exit 5, at `?` and `s` accepted") claims coverage that does not exist for `s`.** C341 is a plain row whose staged account the ledger has lost (`v1.md:3140`). The first cited test, `test_c340_a_split_left_as_written_is_refused_only_at_a`, uses a split, which takes another code path. The second, `test_c360_…`, saves the plain row only as written (`?`) and with `a`. I made the parser refuse a plain row with a missing staged account at `s` (before the return at `src/autobook/pipeline/review_parser.py:543`). Both cited tests stayed green, and so did all 882 tests of the eight review and decide modules I ran. The unchanged code does accept `s`, so only the citation is wrong. Split the part and test `s`, or list it as `untested`.

- NEEDS-HUMAN [impl] — **Several `unbuilt` (#127) parts can be tested today, which criterion 3 rules out** ("Where … the renderer called directly, reaches the outcome, the part gets a test"). The brief allows #127 for the judgement `u`; none of these parts needs a `u`:
  - `tests/review_file_cases.py:966`, `:967` and `:969` (C239, the `(none)` row: written; `a` exits 5; `m` on T is chosen). Through the renderer and `decide`, I got the offer `full` with `held_match` null, exit 5 on `a`, and `approved`/`chosen` on `m`. The neighbouring part at `:968` is listed as a `Defect`, not as unbuilt, although it concerns the same row.
  - `tests/review_file_cases.py:325` and `:327` (C70, C72). A renderer row with a GBP `e` line and a `settlement` screen writes `-5,00 GBP`, and records `currency` `GBP`, `amount_cents` -500 and the entry in `shown.settlement`. C73 and C77 already separate "as the renderer is handed it" from "the command finds it"; C70 and C72 do not. `:356` (C82) looks the same, but I did not probe it.

  "No clearing account can be configured before #127" is not a reason either: the patch's own `_trade_match` inserts one with SQL (`tests/test_review_file_examples.py:757`) to reach C132 and C168. These parts belong under `untested` or need tests, and the `untested` count is too low without them.

- NEEDS-HUMAN [impl] — **`tests/review_file_cases.py:1156` (C335) leaves out an outcome of the case.** C335 also has a split part to `Eigenkapital:Anfangsbestand`, an Equity account, refused at `a`, `?` and `s`. None of the three listed parts names it, so a reader cannot see whether it is claimed. Criterion 2 wants every part named. The `a` status is covered by "a part to equity" in `test_a_split_the_user_writes_that_breaks_a_rule_aborts`; `?` and `s` on a split the user writes are not covered by that test.

## Weakness of the comparison, not a refutation

- `tests/test_review_file_cases.py:36`: the build issues are one global set, so the issue is not tied to what the case needs. I replaced C1's cover with `Unbuilt("#41")`, the document-hint issue, and `failures` returned `[]`. Only "no issue" is tied to particular cases. This is how the wrong #127 entries above pass the gate.

## Attempted and not refuted

- **The five failures of criterion 1.** I disabled each check in `failures`/`_wrong` in turn; at least one permanent test went red every time. The unmodified module passes (18 tests).
- **The earlier finding on uncollected helpers.** `collected_names` (`tests/test_review_file_cases.py:48`) now asks pytest itself, and a helper with `__test__ = False` is rejected.
- **The count and the order.** The list holds 260 cases, the same as *Conformance* on this base and in the same order. Exactly 60 parts name a test of the new module, so the limit of criterion 6 is respected.
- **The earlier findings on C187, C188, C200, C222 and C225.** The replacement tests assert the marks, offer, `held_match`, claim or revision that were missing, against the real ledger and `decide`.
- **C4-verify `unverifiable` (exit 77).** Expected for a change to tests only, as the brief says. The frozen `C4-ci` log shows the gate green. A green gate does not bear on the findings above, since `failures` accepts any `Untested()` and any listed issue without judging it.

<!-- pdca:leaf-complete -->
