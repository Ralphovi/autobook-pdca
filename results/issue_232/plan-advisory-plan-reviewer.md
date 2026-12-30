# Plan review: issue 232 / propose-classifies-and-correlates

The target is `d13e147`, as the brief says. The defect matches the thread, including the scope comment of 2026-12-14. Findings are in order of weight. 1 was reproduced by running the target's code; 2 to 7 come from reading it.

- NEEDS-HUMAN — **1. False premise: an own account typed over in the review does reach `approved`.**
  - Brief, step 3: "An account of the user's typed over in the review never reaches `approved` directly: `decide` keeps such a row `pending` with the edit (`decision.searches_changed`)". The plan-review response (2) uses this to dismiss an earlier finding ("The reviewer's own path cannot occur"), and Open question 7 says "such an edit can never be approved".
  - `searches_changed` also needs `bool(baseline.get("shown"))` (`src/autobook/pipeline/review_parser.py:887-893`). `shown` is filled only from `row.screens` (`review_file.py`, `_baseline`), and `_from_staging` (`review_file.py:756-789`) never sets screens. So it is always false for a file `autobook review-file` writes. This bundle keeps it so ("The findings themselves have no column yet and are not stored").
  - Reproduced with `review_pending` and `decide` on a pending `create` row, its expense account typed over to `Assets:Savings` and marked `a`. Result: `status = approved`, `approved_account = Assets:Savings`, `revision = 0`.
  - Consequences: the pairing pass and the screen will meet `approved` rows whose own-account destination no correlation ever saw. Step 3's eligibility tests only "its **proposed** own-account destinations", so an approved row typed over into a multi-currency account counts as eligible and can hold a reservation. Correct the premise and Open question 7, base eligibility for `approved` rows on the approved postings, and add a criterion that types an own account over through `review-file` and `decide`. Criterion 17 covers only a destination a rule proposed.

- NEEDS-HUMAN — **2. The multi-currency hold can fail open: it reads the configuration only.**
  - Brief, step 3: a row is ineligible where an account "is **configured** with more than one currency". Criterion 14 also defines M as "a source configured with two currencies".
  - Proposal 0005 §7 requires the **union** of the configured list "and of every currency staging holds for it from admitted statements … so a configuration that later narrows the list cannot hide a currency". It also counts an account as a source "even after its mapping is removed from the configuration", never as the canonical side.
  - If the user narrows M from two currencies to one, or removes the source, M's staged rows become ordinary `create` or `match_existing` rows. This step computes `multi_currency_sources`, so #36 cannot catch it. The brief already uses the union for `known_currencies`, but not here. Use it for the hold, say what happens to pending rows of a removed source, and add both cases to criterion 14.

- NEEDS-HUMAN — **3. The claim rule makes the result depend on the previous run, which breaks criterion 7 and "never guess".**
  - Brief, step 1: a searched row's earlier claim is dropped only if its entry "is no longer among that row's candidates".
  - Counterexample: X matched E1. The user then books an identical-amount E2, and a line Y of that amount is staged.
    - Next run: X sees {E1, E2} and is queued as ambiguous. Its old claim on E1 is still in force, so Y sees only E2 and is matched to it.
    - Run after that, with nothing changed: X has no claim and Y holds E2, so X now matches E1.
  - The unchanged run therefore changes columns and a `revision`, against criterion 7. From an empty staging, the same ledger and lines queue both rows.
  - Criterion 18 tests only an entry that stopped fitting. Define which claims of rows searched in this call count at all, and add this case, with a further unchanged run, to criterion 7 or 18.

- NEEDS-HUMAN — **4. Transfers into a multi-currency account get the wrong disposition, without saying so.**
  - Criterion 14 and step 3 record a line booked **into** M as `queue` ("account has more than one currency"). Proposal 0005 §7 says such a transfer "is `out_of_scope` in v1" and that "approving it with `a` cannot make it right". `AGENTS.md:745` lists "*Out-of-scope rows*: silently queued instead of dispositioned `out_of_scope`" as a defect class.
  - The row keeps its `proposed_account`, so a plain `a` passes `_checked_create` (`review_parser.py:823-849`), which checks only that accounts are open and allow the currency. The brief presents the hold as fail-closed and discloses only the create typed over a match.
  - `pending_queue` hides `out_of_scope` rows (`staging.py:1215-1229`), so `queue` may be the right interim. But it is a deviation from a hard rule for the human to accept: state it, and state that `a` still approves the row.

- NEEDS-HUMAN — **5. The FX-leg gap is wider than the brief admits.**
  - The interim hold covers only accounts with more than one currency. A EUR line that a rule books into the user's single-currency GBP source is not covered. Where that account's `open` names no currency, `_unusable` passes it (`src/autobook/pipeline/rules.py`, `if held.currencies and …`), so it is recorded as `create`.
  - The same holds for an unimported asset account that allows any currency, which §7 queues as "destination currency unknown".
  - Deferring the gate to #128 is in the issue. Recording these rows as an ordinary `create` until then is not disclosed. Extend the hold to a destination source that does not carry the line's currency, or list both cases under *Impact & compatibility*.

- NEEDS-HUMAN — **6. The bundle cannot be built yet, and its declared dependencies do not show it.**
  - `dependency-state.json` has #36 `AWAITING_SIGNOFF` and #298 only `PLANNED`. #297 is missing from both that file and `Depends on`, although the brief says the base "must hold the accepted patches of #238, #36, #297 and #298" and takes `correlate_transfers`, its reasons and the `transfers_pending` writes from it.
  - Criteria 2, 6, 14, 15 and 17 assert exact reason texts from code that is not built, while the brief also says "The code of the base wins where a name or a type differs". If a text changes, the criterion and the base disagree and Do has no rule for which one holds. Declare #297, and say that the criteria follow the base's reason constants.

- NEEDS-HUMAN — **7. Two criteria contradict the design on `queue_reason`.**
  - Criterion 13 expects the engine's code ("no-clearing-account"). Step 2 stores the code "followed by the rule IDs where it names any", and `_trade_line` always names them (`rules.py`, `_queued("no-clearing-account", _ids(trade), …)`). An equality test and the design cannot both hold, and no format is given.
  - Criterion 14 says **every** line of M has #36's fixed text. Step 0 takes trade lines out of the search that produces that text and queues them as `no-clearing-account`. A trade line of M has two required reasons. Give the format and the precedence.

- NEEDS-HUMAN — **8. The scope is more than one reviewable change, and part of it is not in the issue.**
  - There are 20 criteria, a new configuration table, a new store writer, a new pipeline block, a multi-currency hold, a review-file change and edits to three architecture chapters and the threat model.
  - The review-file comment for matched rows is not in the issue, which asks only that "`autobook review-file` lists them". It also departs from the specification's R12, as the brief says itself. It may be worth having, but it is a separate decision.
  - The brief names the natural cut (classify first, then search and correlate) and postpones it until the bundle "does not converge at Check". Classification needs none of the unbuilt prerequisites of finding 6, so splitting now would unblock half the work. The maintainer's comment of 2026-12-14 favours wiring `propose` once, so this is the human's call.

Checked without finding a fault: the red-leg reasoning for the shared configuration without `[knn]` (`config.py:55`, `:132`), the late import of scikit-learn, reuse of one ledger load through `Reading.existing`, the exit 3 on a changed revision (`review_parser.py:344-345`), and the quoted chapter 5 and 9 anchors.

<!-- pdca:leaf-complete -->
