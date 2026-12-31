# Adversarial review: issue 128, FX-leg gate

**Evidence: could not refute it.** I re-ran the proof in a private copy of `$PDCA_TARGET`. With the
patch the full suite gives 4065 passed and 15 skipped (paperless). With only `src/` reverted,
`tests/test_fx_gate.py` gives 161 failed and 9 passed. The tests drive `cli.main` and read staging
with SQL, so they exercise the production path. The findings below are cases the tests do not cover.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:622` (used at `:463`, `:483`, `:659`): **one approved transfer marks every held line of the same amount as already booked, so a real FX line is reported as a "pending transfer" and the user is never told to book it.** `_taken` returns every pending line that fits an approved row's reservation. It does not check that one approval books only one line, or that another line is the real other side. All of these were reproduced through `propose`, `review-file` and `decide`:
  - **Two lines of A, both -10.00 and both ruled to G; B's +10.00 line approved into A.** Before the approval, `propose` says "2 bank line(s) Autobook cannot book". After it, both rows are `queue` / "pending transfer" and `propose` prints no note. The approval books only one of them.
  - **OVER -10.00 ruled to G, SAVE -10.00 ruled to B, and B's BACK +10.00 approved into A.** SAVE is the evident other side. OVER still moves from `out_of_scope` to "pending transfer", and the note disappears. If SAVE's row is approved instead, OVER correctly stays `out_of_scope`, so the result depends on which side the user approved.
  - **The same, with OVER as a split into G (1.00) and B (9.00), and a B line of +9.00 ruled to an expense.** After BACK is approved, the 9.00 line goes from "counterpart not bookable" to `create`, because `:659` removes OVER from the pairing. That line is OVER's other side, so criterion 6 is broken.
  - This breaks criteria 1 and 11b and the rubric's "Out-of-scope rows: silently queued". It lasts while the row is `approved`, and nothing applies rows before #38. `tests/test_fx_gate.py:867` and `:955` cover only one held line per approval. Suggested fix: do not treat a held line as taken where more lines fit than the approval books, or where another line's own postings lead back to the approved row. Add the three cases above as tests.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/rules.py:806`: **whether a split with a part into G is held depends on G's `open` directive when another part cannot be used.** `discarded` is set only if some part is `currency-not-allowed`. Take a rule that splits between G and an account that is not open (a typo):
  - G's `open` allows GBP only: the row is `out_of_scope`, the FX leg is stored, and B's matching line is "counterpart not bookable".
  - G's `open` names no currency: the row is not held and `fx_gate` is `[]`, which says that the gate ran and held nothing. B's matching line becomes `create`.
  - Criterion 1 says the result holds "whether G's `open` allows GBP only or names no currency", and criterion 5 says one part decides the whole row. In the first case the user is also never told that the rule names an account that is not open, since the row is in no review. Low severity: it needs a broken rule.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_parser.py:916`, `:925`: **behaviour the brief asks for has no test.** Each change below left the whole suite green (`tests/test_skeleton.py` was not run):
  - `found != shown` changed to `not found <= shown`. The brief says a row whose result **differs** from the one shown is left out. The code does this today when a held leg goes away (LOOSE shown as unknown, its `open` then changed to EUR), but only a leg that appears or changes is tested.
  - `not found <= shown` changed to `typed_over and found != shown`. An edit that removes one of two shown legs would then wrongly stay `pending`.
  - `src/autobook/pipeline/rules.py:806`, `"currency-not-allowed" in problems` changed to `problem == "currency-not-allowed"`. A split whose first unusable part fails for another reason would then not be gated.
  - `src/autobook/pipeline/correlator.py:175` and `:180`, returning no candidate with the duplicate-ID or unverified reason. Such a row would then lose `match_held`, and `a` could create beside the entry.
  - `src/autobook/pipeline/decide.py:92`, `left_out` removed from `_RECORDS_NOTHING`.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:286`: **entries the user already booked into an account whose `open` names no currency are no longer matched.** Example: a cash withdrawal booked by hand into such a cash account. On the base the bank line is matched automatically. Now it is queued, `a` exits 5 whatever the account, and only `s` or `?` is accepted until #299. This follows from criterion 7, but the brief's *Impact & compatibility* names only rule-booked and typed-over rows. The way out, adding the currency to the `open`, is told only to a user who types over an account, not here. Decide whether this is acceptable before #299, and whether the PR and the review comment should say it.

- Known limit, not a new finding: with **two** conversions of the user's own that both fit the line, a "possible FX leg; ambiguous match" row typed over to an expense and marked `a` is approved (exit 0) beside them (`src/autobook/pipeline/correlator.py:169`, `src/autobook/pipeline/review_parser.py:959`). The brief bars `a` only for exactly one candidate, and the tests leave this to #299.

**The verdict.** `C4-verify` ("264 of 1503 failed") proves that the new behaviour is missing on the base. It does not prove that criteria 1, 6 and 11b hold once an approved row is present; the first finding is a counterexample.

**Tried and could not refute:**
- the search repeated after a match is dropped, including which rows may take a freed entry;
- offsetting legs, and the worst leg of a mixed row;
- a removed source, also with its `open` gone from the ledger;
- a line of M after M left the configuration (it stays `queue`);
- typing over an approved row again (unknown currency returns it to `pending`, a known one approves it);
- an approval after the ledger's `open` changed, in both directions;
- a rule into a closed account.

<!-- pdca:leaf-complete -->
