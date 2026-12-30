Attacker-reachable inputs this diff touches: the review file as handed back (threat model, *Where untrusted input enters*, 5), and the ledger's other writers and the source configuration (item 4), whose changes decide when G3's exception applies. The patch changes specification text only. No code path changes, so the findings are against the design that #299 will build.

## Findings

- NEEDS-HUMAN [human] — **High by outcome (a row is booked twice); the gap is disclosed, its reach is understated.** `docs/design/specs/review-file/v1.md:3302-3313` (question 57), `:3333-3336` (question 58), `:1133-1137` (G3).
  - **Input and who controls it:** an older review file, saved by the user after an `open` directive was changed and changed back. No attacker is needed.
  - **What goes wrong:** question 57 describes the `a` with a typed-over account as one route around G3's third condition. As built it is the only route to a create on such a row. `propose` stores no account for a row it matches (`src/autobook/pipeline/disposition.py:398-407`), so the row shows `(none)`, an untouched `a` aborts (R11), and every `a` that creates has a typed account, which G3 does not reach. The third condition, added to stop C238's double booking, therefore stops nothing until `propose` stores an account for matched rows. Question 58 gives the pieces, but does not draw this conclusion.
  - **Concrete input:** C238's setup with the account as `propose` leaves it, `(none)`. Write the first review while `Aktiva:Bank:Sparbuch` names EUR and GBP. Change the directive back to EUR alone, take a new review and confirm H. Then save the first review with `a` on `Q7M2XB` and `Ausgaben:Sonstiges` typed over `(none)`. By C129 and C231 this is an approved create that replaces the confirm. H still has the fingerprint shown, so `apply` books the line beside it. The version gate does not help, since an `open` directive is not in the version tuple.
  - **Decision:** the last sign-off chose to state this gap and not to close it here, and the patch does that. What is left to decide is whether the follow-up (G3 reaching a typed-over account, or `propose` storing the account) must land before or with #299. Mitigation: the user types both the `a` and the account, under a comment that says `a` then books the line again.

- **Low (completeness of a disclosed gap; no decision needed).** `docs/design/specs/review-file/v1.md:3294-3300`.
  - **Input and who controls it:** the user's own change of the source configuration, undone between `decide` and `apply`.
  - **What goes wrong:** question 57 says a *hand-written* entry left without its line is later reported as unevidenced. It does not say what happens to an entry Autobook created from the other account's line, which is C230's G. 0005 §10.3 step 7 excludes such a counterpart posting from "unevidenced", and adds it to the expected balance where the days are covered and no line accounts for it. By my reading the closing-balance assertion can then pass with the transfer booked twice.
  - **Concrete input:** C231's configuration change, with C230's unedited G in place of H. Record the `a`, undo the change, then `apply`. The version gate (#46) should narrow this once built. One sentence in question 57 would make the statement complete.

## Checked, no finding

- **Forged or shifted rows.** The new comment (R4, *An offered match*; R12) has to carry only a line ID and fixed text. Neither the requirement nor the example wordings echo a memo, payee or account name. The parser takes nothing from it, and C230 tests the file with the comments deleted.
- **Trust in the file.** All three conditions of the exception use the review record, staging and the loaded ledger. `fx_offered` never comes from the file (C103).
- **Unapproved booking.** The row stays `?`, so a file saved unchanged creates nothing, from `pending` or from `approved` (C230). A create needs an `a` the user typed.
- **Double booking with the account unchanged.** Undoing an outside change is refused by G3 without relying on the version gate (C236, C238). Undoing an edit of the entry changes the fingerprint, so `apply` queues the create (C234). A deleted entry is refused by G4 (C234).
- **Copies that share an `autobook-id`.** C233 covers identical, differing, unoffered, kind `e`, no-longer-offered and out-of-window copies. The comment does not recommend an `m` that G2 would refuse.
- **Possible FX leg.** The comment does not say that `a` books the line where it aborts, and an account typed over there only queues the row (C231).
- **Coverage of the hostile path.** C232, C233, C235, C236 and C238 are refusal cases, so the cases are not limited to the friendly path. They are prose: C4-verify is unverifiable (exit 77), which the brief expects, and nothing here was confirmed by running it.
- **Privacy, money, ledger writes.** No new data leaves the machine, no float is introduced, and no write path changes. The case data is synthetic.

<!-- pdca:leaf-complete -->
