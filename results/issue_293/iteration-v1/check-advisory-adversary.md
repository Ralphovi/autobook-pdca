# Adversarial review: issue 293

The rule itself (G3's exception) follows 0005 §7, and I could not refute it. Three findings on the cases and on the rule's stated reason follow. All three can be fixed in the text.

`v1.md` is `docs/design/specs/review-file/v1.md`; `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **C231's "accepted" contradicts the version gate** (`v1.md:2686`). The case changes the configured statement currencies of `Aktiva:Bank:Tagesgeld`, writes a review and expects `a` to be accepted. Those currencies are part of the version tuple (`0005:1647-1650`: production refuses with exit 3 "when the current tuple differs from the last validated one", also at `decide`; `0005:1272`: a change of the source configuration "changes the version tuple"). The review is written after the change, but the changed tuple is still not validated, so the file as described exits 3 and records nothing. The case says that no `propose` runs, but not that the changed configuration was validated. An implementation that follows both texts cannot pass it once the gate (#46) exists. Fix: add to the setup that a trial of the changed configuration has been accepted (`autobook trial accept`) before the review is written.

- NEEDS-HUMAN [impl] — **No case tests the exception's first condition, "at least one of the row's lines of kind `m` holds the identity"** (`v1.md:1053`). An implementation with only the second condition (`v1.md:1055`), written as "all lines that hold it are offered", is true when no line holds it. It would still pass every case. C232 (`v1.md:2687`) is meant to cover this, but G4 refuses the same `a` because the match is lost, as its own outcome says ("G3, G4"). The same holds for the `a` in C225 where no line shows the recorded identity. Failing input: the user moves C230's entry G to a date outside the ±5 day window and keeps its `autobook-id`. The identity still resolves, so G4 does not apply; no line shows G; `a` must exit 5 by G3 alone. The faulty implementation accepts it and clears a match the user was never shown. At apply the search window holds no candidate either, so the transfer is booked twice. Fix: add this case (C235 to C239 are still reserved). `v1.md:392-393` has the same gap in prose: "every line of kind `m` that shows the recorded entry" is also true of no line.

- NEEDS-HUMAN [impl] — **The reason given for accepting an older review does not cover C231's ground** (`v1.md:1077-1084`). The text says nothing is booked twice because the create is bound to the older review's fingerprints, "so `apply` queues it where the ledger no longer has them". That holds where the user undid an edit of the entry (C234). In C231 the entry H never changes. Take C231's review, then undo the configuration change, confirm H from a new review, and save the older review with `a`. H still has the fingerprint shown, so the candidate set is equal at apply (0005 §10.3 step 3) and the create is booked beside H. Only the version gate stops this, because the older review's tuple is no longer the validated one (`0005:1763-1772`, exit 3). The paragraph does not mention that gate, and it is not built: reviews carry a `NULL` tuple until #46 (`v1.md:1578-1581`). Fix: limit the fingerprint argument to an undone edit of the entry, and name the version gate (exit 3) for an undone configuration change. This also bears on the brief's open question 2, whose "books nothing twice" is argued only for the undone edit.

## Evidence

- There is no red→green test to re-run: the patch changes only `v1.md`, and C4-verify is `unverifiable` (exit 77), as the brief expects. By reading, the base is red: `C230` occurs 0 times there, and the *Left open* bullet is at base `v1.md:3140`. The patched text has the cases and no longer has the bullet.
- I re-ran the docs link check (232 relative links, 0 broken), the ADR index check and `typos` on `v1.md`; all pass. I did not re-run the full `nox -s gate`; `gate-logs/C4-ci.log` shows it green. That gate checks format, links and code, not whether the rule and its cases agree, so its pass says nothing about the findings above.

## Attempted and not refuted

- **C127, C129, C168 and C225** are byte-identical to the base.
- **C233, third part** (one line offered, the copy's not): the offer and the exit 5 agree with *Conventions* item 4, C103 and G3's second condition.
- **C231 without a `transfer` entry in `shown`**: correct. That screen finds only entries Autobook created, and H is hand-written.
- **C234 as written**: consistent. The undone edit changes G's fingerprint, and neither the confirm nor the edit gives the row a new revision, so R9 does not refuse the older review.
- **Open question 57** (`v1.md:3179`): matches the code. `src/autobook/pipeline/decide.py:302-305` has G3 without the exception, and `:713-718` refuses any decision with candidate lines first. The brief's line numbers for both (`266-268`, `638-646`) are out of date on this base, so the handover to #299 should use the current ones.

<!-- pdca:leaf-complete -->
