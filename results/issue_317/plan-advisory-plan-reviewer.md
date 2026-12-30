# Plan review — issue 317 / propose-again-with-typed-account

Checked on the target at `d9491b5`. Nothing was run: findings come from reading the brief, the thread and the source. `iteration-v4/patch.diff` is not among this review's inputs, so claims marked *round 4* are unchecked.

**Could not fault:** the problem statement. It matches the issue ("`propose` never reads that column, so every review shows the old proposal again"), and `disposition_rows` never reads `human_correction`. The base commit and `main` (`57a9443`) resolve, and both `Depends on` ids are COMPLETE in `dependency-state.json`.

## Success criterion

- NEEDS-HUMAN — **The case 12 matrix takes its expected value from the code under test.** The transfer part each cell must show is defined as "the reason that the same books give under the cover 'nothing'". If the code gives a wrong or empty reason there, every cell of that row passes with it. This is the matrix that is meant to end four rounds of missed combinations. *Revise:* pin the literal text for each of the six transfer facts (for example "pending transfer", "ambiguous transfer", "transfer amounts disagree", and no part for "none"), and assert it in the "nothing" column too.

- NEEDS-HUMAN — **"`a` on the unedited row exits 0" does not show that the row was approved.** `decide` also exits 0 when it leaves the row `pending`: the outcomes `queued`, `typed_over` and `left_out` refuse no file (`src/autobook/pipeline/decide.py:299`, `:442`, `:444`, `:610`). A row that can never be approved, which is the defect of this issue, would pass every cell. *Revise:* require `status = approved` with the typed destination in each cell of case 12.

- NEEDS-HUMAN — **Case 5, third point, cannot be set up as written.** It types M, "a source with EUR and GBP", over an EUR row. The gate gives that leg `TWO_CURRENCIES`, so `fx_gate.excludes` is true and the parser refuses the whole file (`src/autobook/pipeline/review_parser.py:918-919`). Proposal 0005 §7 says the same (`:1269`, such an account "aborts the parse"). No edit is kept, and neither recipe under *Falsifiability* gets round this, since both go through `decide`. *Revise:* state the real sequence, for example M is configured with EUR only when the edit is typed and gains GBP before the next `propose`. Otherwise Do may write the state with SQL and test something no user can reach.

- NEEDS-HUMAN — **The cover "two entries that fit" does not say whether either entry moves the typed account.** If one does, it can also match B's own line Y, which changes the transfer fact. The brief excludes exactly that effect, but only for "the entry that moves the typed account". Do has to guess, and a wrong guess looks like a product failure. *Revise:* say that neither entry moves B, or extend the exclusion to this cover.

## Invariant against design

- NEEDS-HUMAN — **The design breaks its own invariant (1) for a matched edit.** The invariant says that "the rule that did" propose stays on record. A match writes `method` and `rule_id` as NULL (`_results` in `disposition.py`, then `Store.classify_row`). Step 3 of the design then does not write those columns when the entry goes away and B is proposed again, so the rule is lost for good. `Store.rule_corrected` selects on `method = 'rule' AND rule_id = ?` (`src/autobook/staging.py:1155`), so the rule is re-accepted on numbers that miss this correction. `src/autobook/pipeline/rule_staleness.py:30` promises the opposite: "A correction is never taken in without being measured". The brief lists this only as a known limit, and case 6 (first point) does not test `rule_id` after the entry is deleted. *Decide:* keep the rule beside the edit (for example inside `human_correction`), or narrow the invariant and correct that docstring.

- NEEDS-HUMAN — **A trade rule erases the user's edit permanently, and the limits do not say so.** Invariant (1) says a typed account is "never replaced by the classifier's without the user". Case 7's last point sets `human_correction` to NULL as soon as a `kind: trade` rule matches. If the rule was too broad and is removed, the typed account and the record of what was proposed are both gone. Open question 2 settles that a trade rule ends the edit, not that its record is destroyed. *Revise:* add the exception to the invariant and the loss to *Known limits*, or keep the record while the row is a trade line, and test the rule's removal.

## Scope and dependencies

- NEEDS-HUMAN — **This is more than one logical fix.** The issue asks for the row to be proposed with the typed account, through "the same searches as any proposal". The brief adds two separable changes:
  - An exception to when `match_existing` is taken (case 6, second point). The brief itself calls this "a hard rule" that needs sign-off.
  - A disclosure rule with new texts, evaluated by asking what the pairing and the screen "**would** say if only this row were let in" (cases 12 and 13). The base has no such step, and `_pair` replaces the stored reservations each time it runs.

  Both choices are recorded as settled by the human, so the question is packaging only: can the disclosure rule be its own bundle, landing before #299? Four rounds have already failed on this combination.

- NEEDS-HUMAN — **#323 is a prerequisite in substance but is not declared.** Proposal 0005 §8.2 (`:1455`) says "**Unambiguous** → nothing is created", with no exception. The brief contradicts that, puts any edit to 0005 out of scope, and says "#323 adds it". #323 is in neither `Depends on` nor the *Ordering note*. If this lands first, `main` holds code that breaks its merged design on a double-booking rule. *Revise:* declare the order, or state in the brief that the gap is accepted.

<!-- pdca:leaf-complete -->
