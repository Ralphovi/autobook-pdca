**Attacker-reachable inputs touched:** the review file as handed back (threat model, *Where untrusted input enters*, item 5), and ledger edits made between two reviews (item 4). The patch changes only `docs/design/specs/review-file/v1.md`, so this is a review of the design. No running code changes.

No new implementation defect found. One point needs a decision at sign-off.

## Findings

- NEEDS-HUMAN [human] — **Accept or refuse a later double booking from an older review (outcome on the High scale, "a row is booked twice"; I rate it Low because the user must type the `a` on a line that shows the entry).** `docs/design/specs/review-file/v1.md:1097`, `:2715` (C238), `:3205` (question 57).
  - **Input and who controls it:** the user's own older review file, plus an `open` directive the user changed and then changed back. A counterparty cannot cause it. `review-file` must write `?` on such a row, so saving the file unchanged never triggers it (`v1.md:1307`).
  - **What goes wrong:** the older review's `a` replaces a later confirm. The entry's fingerprint and the version tuple are both unchanged, so neither the version gate nor the check of shown candidates at apply (0005 §10.3 step 3) stops the create. It can be booked beside the entry that already represents the line.
  - **Input that shows it:** C238 as written. Widen the `open` of `Aktiva:Bank:Sparbuch` to EUR and GBP, write review 1, and restore the directive. Confirm the match from review 2, then save review 1 with `a`.
  - **Why a human decides:** the text discloses this and accepts it. But the brief justified accepting older reviews by saying it "books nothing twice" (criterion 2, C234), and that does not hold here. Question 57 also says that a duplicate of an entry Autobook created from another account's line is not reported as unevidenced, so that variant could go unnoticed. The alternative is to refuse an older review once the row has been decided after it was written, which needs a rule R4 does not have.

## Checked, no finding

- **Booking without approval:** the exception applies only to a typed `a`. The `?` rule stays a MUST and now gives this as its reason (`v1.md:1305-1319`). C230 covers the file saved unchanged from both `pending` and `approved`.
- **A forged review file:** the exception is decided from the review record and staging, never from the file (`v1.md:1063`, `:617`). Memo text or an edited candidate line cannot turn on `fx_offered`.
- **Clearing a match the user was not shown:** the "at least one line holds the identity" condition is explicit (`v1.md:1054`). C235 tests it where G4 does not apply, with and without another offered entry. C233 covers a copy that is not offered, and C237 an unrelated candidate that is not offered.
- **Other guards:** G4, L1, the bar on a possible FX leg (C107) and R6 are stated as unchanged (`v1.md:1073-1080`).
- **The other two causes of an offer in an older review:** an undone edit of the entry changes the fingerprint, so apply queues the row (C234). An undone source configuration changes the version tuple, so the file exits 3 (C236). Both agree with 0005 §9.3 and §10.3.
- **Order of building, already tracked:** C236's exit 3 depends on the version gate (#46). Question 58 (`v1.md:3218`) says that without it C236 behaves like C238. #299 should take that into account. Today `decide` refuses every decision on a candidate line, so the exception cannot be reached yet.
- **Privacy and money:** the new cases use synthetic data. The patch adds no float, no model or paperless path, and no logging.
- **Tests:** the patch has no executable test, as the brief expects (C4-verify exits 77). The hostile and faulty paths are specified as cases C232 to C238. I checked them by reading only, against 0005 §7, §9.3 and §10.3.

<!-- pdca:leaf-complete -->
