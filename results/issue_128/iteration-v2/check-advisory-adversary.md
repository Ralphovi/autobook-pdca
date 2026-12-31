# Adversarial review: issue 128, FX-leg gate (iteration 2)

**Verdict: the core fix was not refuted.** I found one implementation gap in the review file, one set of untested behaviour, and three points for a human.

**Evidence re-run.** I used a scratch copy with a fresh venv (Python 3.13).
- `tests/test_fx_gate.py` gives 87 passed with the patch. On the pre-fix base most of its cases fail, inside the test bodies.
- The tests drive `cli.main`, so they exercise the production path. The C4-verify log (141 of 1127 red, then all green) is consistent with this.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:808`: **the review no longer says that a held row may already be in the ledger.** `in_ledger` is set only from `matched_entry`, which the gate now leaves empty on a dropped match.
  - Failing case: `Assets:Loose` is opened without a currency, the user has booked A → Loose 10.00 EUR by hand, and a rule books the line to Loose.
  - The base shows "already in the ledger: typing an account and marking it a would book it twice". The patch shows only `queued: destination currency unknown` and the gate comment.
  - That is what the review shows for a row where `a` is accepted. Here `match_held` is 1, so `a` exits 5 and refuses the whole file.
  - The cause is `src/autobook/pipeline/disposition.py:449`, where the gate's reason wins over "needs your confirmation". `PendingProposal` does not carry `match_held`, so the renderer cannot add the hint. No test covers this combination.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:264`: **behaviour the brief asks for still has no test.** I broke each line below in turn. `tests/test_fx_gate.py` stayed at 87 passed every time, while a small probe that passes on the real code failed. The code is right today; the tests would not catch a regression.
  - `disposition.py:264`, using `excludes(...)` instead of any held leg: a rule into Loose beside a hand-booked entry into an expense account is matched automatically again (case 7, "or may be").
  - `disposition.py:561`, counting only a claimable match: a dropped row that fits two entries loses `match_held`, so `a` can create beside them.
  - `disposition.py:479`, not turning a single posting back into an account: a row of a removed source stays stored as a split after the gate releases it. The brief says to check that no such row shows as `(split)`.
  - `disposition.py:435`, dropping the `_NOT_CONFIGURED` exemption: a row of a removed source becomes `out_of_scope` and leaves the review.
  - `src/autobook/pipeline/review_parser.py:919`, `key not in shown`: both halves are untested. Replacing it with `not shown` approves an edit to `Assets:Several` because the review had shown a warning for `Assets:Loose`. Removing it leaves a split pending although its unknown leg was shown and only the expense part was edited.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:168`: **two hand-booked conversions still let `a` create a third booking.** The previous round's fix covers exactly one candidate.
  - Failing case: two entries `A -10.00 EUR / G 8.50 GBP @@ 10.00 EUR` on one day, and two bank lines of -10.00 EUR that a rule books to Food. Both rows are "ambiguous match" with `match_held` NULL. `a` on both exits 0 and approves two creates beside the two entries.
  - The base does the same, and ch.5 (`docs/design/architecture/05-building-block-view.md:1679`) and the threat model state the limit. Brief case 7 also says "exactly one candidate".
  - Proposal 0005 §7 asks for confirmation of **any** candidate that moves more than one currency. Decide whether this waits for #299 or is barred now.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/review_parser.py:959`: **a held row the user skips can never be approved again, even after the entry is gone.** `match_held` is refreshed only by `propose`, which reads `pending` rows only.
  - Failing case: mark the held row `s` (the way out until #299), delete the mistaken hand entry, run `propose`. The row stays `skipped` with `match_held` 1.
  - `a` then exits 5 with "the entry in the ledger has to be confirmed first", typed over or not, though no entry exists. `?` changes nothing, and no new review lists the row.
  - On the base, `a` with a typed account is accepted in the same sequence. A fix probably means returning skipped rows to `pending`, which ch.5 (`:2434`) describes but nothing does yet.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:547`: **the brief's impact statement is too narrow.** It says "Other rows in such books are not affected", meaning books of one currency with an account opened without one.
  - Rows the user has **already booked by hand** into such an account are affected too. The base resolves them as `match_existing`. The patch queues them with no match, and until #299 the user can only leave them at `?`, or mark them `s` or `x`.
  - This follows case 7, so it is not a code defect. A cash account opened without a currency is common, so sign-off should accept it knowingly and the PR should say it.

- Minor, no action required: `src/autobook/pipeline/fx_gate.py:129`. A 0.00 EUR line that a rule books to G (opened without a currency) is now `create`; the base queued it as "account has another currency". It moves no money, so the net-movement rule allows it.

## Attempted and not refuted

- A single conversion beside a create, with the account unchanged and typed over: refused.
- A split with one leg of unknown currency that the review showed: accepted when the other part is edited to an expense account, and left pending when it is edited to another account of unknown currency.
- A dropped match whose entry another line then takes, and one that still fits two entries: both behave as the brief asks.
- A removed source whose `out_of_scope` row the gate later releases: queued with its account, not as a split.

<!-- pdca:leaf-complete -->
