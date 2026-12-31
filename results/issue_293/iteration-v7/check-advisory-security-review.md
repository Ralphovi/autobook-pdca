**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model input 5), here an `a` saved in an older review, and saves by the ledger's other writers between review and `decide` (input 4). The cause is accident, not an attacker: no OFX, memo, model or paperless text decides anything new. The patch is docs only; findings are against the design.

## Findings

- NEEDS-HUMAN [impl] — **Low** (the outcome, a line booked twice, is on the High scale; rated down because it needs a reverted `open` directive, an older review and a typed `a`, and nothing is built yet). `docs/design/specs/review-file/v1.md:1134` and `:3326`: G3 says it "does not reach **two** kinds of `a`" in an older review, and question 57 hands "two known gaps" to the follow-up. There is a third: an `a` after the user marked the row `s` or `x` in between.
  - **Input and who controls it:** the user's own older review file, saved again after a later decision.
  - **What goes wrong:** G3 does not reach a `skipped` or `rejected` row (`v1.md:1048`), so its third condition never runs. The table records the create (`v1.md:847`; C128 at `:2749` accepts exactly `s` then `a`, and `x` then `a`). The entry still has the fingerprint shown, so the candidate check at `apply` (0005 §10.3 step 3) passes and the line is booked beside it. The version gate does not help, since an `open` directive is not in the tuple. `v1.md:1126-1127` says G3 refuses "also where the user has confirmed nothing in between", which is not true here.
  - **Concrete input:** C238 (`:2812`). Write the first review while `Aktiva:Bank:Sparbuch` names EUR and GBP. Change the directive back to EUR alone, take a new review and record it with `s` on `Q7M2XB`. Before any `propose`, save the first review with `a` on `Q7M2XB`, account unchanged. By the rules as written this is an approved create, not exit 5. The same holds with `x` in place of `s`.
  - **Fix (text only, no rule change):** name this route beside the other two at `:1134` and in question 57, and limit `:1126-1127` to a row still `pending` or `approved`. Otherwise a follow-up that closes the two listed gaps leaves this one open.

## Checked, no finding

- **The exception itself (`v1.md:1056-1108`).** It takes nothing from the file. Deleting or forging the comment changes nothing (C230). An absent identity (C235), an unoffered copy of kind `m` (C233), an entry no longer only offered (C236, C238) and a lost match (C232, C234) are all refused. For C234's undone edit, the changed fingerprint makes `apply` queue the row.
- **Unapproved booking.** The row is always written `?`, never a pre-marked `a`, so a file saved unchanged books nothing.
- **The offered-match comment (`v1.md:1377-1432`).** The specified content is row and line IDs plus fixed statements, and its example wording holds no memo, payee or narration. It adds no route for echoed text to forge a row, and the parser ignores it. The refusals it must account for (a standing `u`, a fixed trade line, a possible FX leg, a copy anywhere in the ledger) match R1, R2, R5, R11 and G2.
- **The two gaps already recorded in question 57** (account typed over; match confirmed with `m`). Both can end in a double booking, which the text says plainly. The sign-off left them open for a follow-up, so they are not raised again.
- **Privacy, money, model and paperless surfaces.** Not touched. The case data looks synthetic.
- **Test coverage.** The patch ships no executable test. C4-verify's exit 77 is expected, and the sign-off settled that; #299 builds the cases. I checked the finding by reading the rules and did not run it: `decide` refuses files with candidate-line decisions today.

<!-- pdca:leaf-complete -->
