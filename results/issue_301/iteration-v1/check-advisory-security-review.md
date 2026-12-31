# Security review (advisory): apply-in / apply-out specification

**Attacker-reachable inputs this diff touches:** none at run time, because the patch changes only `docs/`. The contract it fixes does carry untrusted values to the ledger writer: OFX payee and narration text, amounts, dates and bank line keys (threat model items 1 and 3), the paperless document ID (item 6), and state changed by the ledger's other writers (item 4). The findings below are defects a conforming writer (#37) would inherit. Severities use the threat model's scale. Where no listed outcome fits exactly, the bullet says so.

"Spec" is `docs/design/specs/apply-in/v1.md`; "0005" is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **Medium** (my rating; nearest class is an assertion that should not have passed). `docs/design/specs/apply-in/v1.md:413`: **an entry released to the user is counted as another account's transfer, so a wrong balance can be recorded `asserted`.**
  - **Rule:** R5 counts an `autobook-id` as created from the account's own line only where a *claim* names it, "else it counts as created from another account's line". A `rejected` row has no claim.
  - **Input, and who controls it:** the user's own edit to the owned file, followed by `x` or `autobook resolve --reject`. Rejecting an `unverified` row releases its claim and leaves the entry (`docs/design/specs/review-file/v1.md:827`).
  - **Concrete case:** Checking has a −50.00 EUR line, and its create is interrupted. The user edits the entry to −64.50, keeping its `autobook-id`, and rejects the row. A later batch reaches Checking's closing balance B, with the days covered.
    - W61 finds no candidate, since the amounts differ.
    - W63 treats −64.50 as a counterpart posting and adds it. W64 therefore does not list it as unevidenced.
    - W66 expects B + 50.00 − 64.50, which is exactly what the ledger holds. The result is `asserted`.
  - **What should happen:** 0005 §10.3 step 7 adds only postings "created from another account's line". This one was not, so the assertion must not pass. The rejected line still stops the statement completing, which is why this is not rated High.
  - **Fix:** the data is already in `apply-in`. Decide origin from `lines.proposal_id` with `lines.source_account` as well as `claims`, and state what an ID found in neither means. Add this case to *Conformance*.

- NEEDS-HUMAN [impl] — **Medium** (my rating; the effect is that of a hold not being raised, but it needs a configuration change). `docs/design/specs/apply-in/v1.md:364`: **a hold whose account cannot be resolved has no defined result, so it can be dropped silently.**
  - **Rule:** `hold.account` is "the ledger account of `correction_holds.ofx_identity`". That table stores no ledger account (0005 §11), so the command needs the `[[sources]]` mapping. The `source_account` object (`:346`) covers "a source the configuration no longer maps"; `hold` does not.
  - **Input, and who controls it:** an OFX file with a correction record raises the hold (bank or converter). The user then removes that source from the configuration, which 0005 allows. 0005 §9.3 says "a source removed from it is still held".
  - **Concrete case:** the first statement for Savings has a `CORRECTFITID` line. It is rejected and holds Savings. The user removes the Savings source, then approves a Checking → Savings create. No account resolves, `holds` is `[]`, W13 and W58 pass, and the create is written into a held account.
  - **Fix:** name the fallback source for the account (for example the `source_account` staging keeps for that identity's statements), and require the command to refuse when a hold in force resolves to no account. It must never leave the hold out.

- NEEDS-HUMAN [impl] — **Low** (fails closed: rows queue wrongly, nothing wrong is written). `docs/design/specs/apply-in/v1.md:471`: **the Reads column of several duplicate checks omits inputs they need, although R6 says it names "every source of a check, and only these".**
  - W28 (`:471`) reads no account at all, so the search for a copied entry has no account to search. W30 (`:473`) gets one only through `rows.shown`. Both need `rows.source_account`.
  - W28 to W32 (`:471`-`:475`) do not read `bookmarks`, while W19, W20 and W27 do. 0005 §8.2 makes "after the bookmark" part of the match predicate.
  - **Concrete case:** the bookmark is 2026-06-30. The ledger has a reconciled −20.00 transfer dated 2026-06-29, and a new identical −20.00 transfer is dated 2026-07-02. The review leaves the old entry out as evidenced. A writer that follows W31 finds it and queues `needs a match decision`. The next review again shows nothing to decide, so the row can never be booked.
  - **Fix:** add the missing fields to those rows, or state which screens deliberately ignore the bookmark and make the review side agree.

- NEEDS-HUMAN [impl] — **Low**. `docs/design/specs/apply-in/v1.md:58`: **"A document that breaks a table is refused whole" has no outcome.**
  - R11 has no row for it, and `failed_check` (`:543`) must be an R6 ID, which a malformed document does not have. The implementer has to invent the exit code and whether there is an `apply-out`.
  - **Concrete case:** an `apply-in` whose row has `"amount_cents": -42.9`, or that lacks `rows.shown`.
  - The refusal text matters too. `apply-in` carries raw payee and narration text, and personal data in a log is High on the scale. Nothing here says the error must not repeat values.
  - **Fix:** give the exit code, say that nothing is written and that there is no `apply-out`, and require the message to name the field path only, never its value.

## Checked, no finding

- **Approval:** only rows marked `a` are written (R5). W50 compares the date and each posting's account, amount and currency, with one source posting carrying the amount.
- **Money:** integer cents beside a currency, floats and booleans refused. I parsed all 16 JSON examples: none holds a float, and every create's postings sum to zero.
- **Booking twice after a refusal or re-run:** `was_applied` (W11) with `entry_missing` returns the row to `pending` under a new revision. A refused batch leaves an `applied` row `applied`, because `decide` treats the same decision seen again as a no-op, so the next run excludes it again.
- **Whole-batch failure:** a step 6 failure of a matched row rolls the whole batch back. `created` and `matched` appear only under `applied`, and staging is updated in one transaction.
- **Compare and exchange:** the re-hashes, symbolic-link check, ACL and metadata checks, checked exchange back and conflict cases are in W01 to W07, W43 to W49, W54 to W56 and W69 to W71.
- **Absent, empty and unknown:** `shown` keeps `null` (screen does not apply) distinct from `[]` (nothing found).
- **Privacy:** the example data is synthetic. `apply-out` carries no memo, payee or narration. No model backend is involved.
- **Document link:** `null` for a match and for a `weak` bill, so nothing is linked to a matched entry.
- **Not raised, already deferred:** what the claim of an `unverified` row holds once its entry is edited or lost. The specification assigns that to #302.

No reproducer was run: the writer is not built, so each case above is derived from the text of the specification and of 0005. The absence of a test is expected for a docs-only patch and is not a finding.

<!-- pdca:leaf-complete -->
