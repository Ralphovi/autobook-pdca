# Adversarial review: correlator-booked-transfer-screen (#298)

Verdict: I could not refute the fix against its brief. I found two inputs where the screen
follows the brief but not the wider design. Both queue too much; neither lets a transfer be
booked twice.

## Findings

- NEEDS-HUMAN [human] — **The screen ignores the bookmark, which the `apply-in` draft says it must apply.** `src/autobook/pipeline/correlator.py:602-619` never reads `existing.bookmarks`. `docs/design/specs/apply-in/v1.md:703` leaves out an entry on or before the searched account's bookmark "as matched already", unless it is in transit or the reconciled period has changed. The same section adds: "The review MUST build what it shows by the same rules; otherwise apply would queue a row over a set that the next review shows unchanged."
  - Case I ran: an A→B +105 entry of 10 March whose creating row has left staging, a valid B bookmark through 11 March with nothing in transit, and a B create of +98 on 12 March. The row is queued "transfer amounts disagree". By the spec the entry is no finding.
  - The brief does not mention the bookmark, and the spec is still a draft (#301). The patch states the behaviour as a limit in `.oss-scanner/threat_model.md`, but not that it departs from the spec, and names no issue for it.
  - Decide whether this slice applies the bookmark, or a named follow-up does before #232 and #38 call the function.
- NEEDS-HUMAN [human] — **A create is queued over its own written entry.** `src/autobook/pipeline/correlator.py:614` leaves an entry out only by comparing its origin with the searched account. It never compares `found.autobook_id` with the ID of the row being screened, and `_findings` is not given that ID.
  - Case I ran: an `approved` A→B row whose own entry (−105 / +105) is in the ledger. In the leg into B the row finds itself and is queued "transfer amounts disagree".
  - Proposal 0005 §18.1 (`docs/design/proposals/draft/0005-beancount-ledger.md:3720-3726`) leaves a row's own verified entry out of "every screen" for that row and names this one. `docs/design/specs/apply-in/v1.md` (*What the batch wrote*) says the same.
  - It cannot happen at proposal while `propose` refuses to run over a journal. It matters if #38 reuses this function for the read-back (check W35 also runs in step 6): every A→B create would then fail its own check.
  - The brief's list of exceptions omits this rule, so the builder did follow it. Decide whether to add the rule here or record it as a requirement on #38. The exception must not cover a copied or edited entry.

## Evidence

- **Red→green reproduced** in a scratch copy (Python 3.13): 49 passed with the patch, 49 failed on the base sources. The tests call the production functions, the real reader and a real staging store; nothing is mocked.
- **The red leg proves only that the names are missing.** 48 cases stop at `screen_windows` and one at `validated_claims`, all with `AttributeError`, as the brief planned. So "49 of 49 failed" in `check-gates.json` says nothing about the behaviour of each case.
- **I therefore mutated the code**: 13 single changes, 11 caught. The caught ones cover the hold, the copy count, a claim by hash, an unknown origin, legs that net to zero, the sign per leg, the source account, a hold on a later finding, the create-only filter, an unanswered window, and the `applied` filter in SQL. The two survivors are not worth a rebuild: one hard-codes `"EUR"` in the claim comparison, the other changes the existing `_movements` guard, which this patch does not touch.

## Attempted and not refuted

- A line dated on the first calendar day: the window is cut to the calendar, with no error.
- A second A→B transfer whose first entry B has validly claimed: not queued, as the brief requires.
- A claim by content hash: the reader gives the content hash and the review fingerprint the same value, so the hold check at `src/autobook/pipeline/correlator.py:616` compares like with like.
- An entry of B's own line that an `unverified` A row claims: it does not hold a B create. The brief defines it as no finding, and the threat model says so.
- The stale threat model from iteration 1: `.oss-scanner/threat_model.md` now lists the screen as built, with its limits, and keeps only the apply-time check as designed only.

<!-- pdca:leaf-complete -->
