**Attacker-reachable inputs this diff touches:** none at runtime, because the patch is documentation only. It does fix the contract #37 will build. That contract decides how the writer treats three untrusted inputs of the threat model: saves by the ledger's other writers (editor, Fava), OFX file contents (amounts, dates, correction markers), and text a counterparty wrote (`payee`, `narration`). I reviewed the rules as they would be implemented.

No finding is Critical or High. The threat model's scale has no entry for a closing balance that is asserted wrongly, or for booking being blocked. Those ratings are mine and name the nearest class. Nothing was executed, since there is no writer to run; the cases below are worked through from the text.

## Findings

- NEEDS-HUMAN [impl] — **Medium** (my rating: a reconciliation check passes when it should not; no wrong entry is written). `docs/design/specs/apply-in/v1.md:453`, `:608-614`, checks W66, W67 and W69 (`:561-564`): **a copied or edited entry counts as evidenced, because evidence is decided by identity alone.**
  - **Input and who controls it:** the ledger text, saved by an editor or Fava. No attacker is needed; a block pasted twice is enough.
  - **What goes wrong:** an entry is "another account's" if a claim with `status` `applied` names its ID. A posting is evidenced if "an applied line of A created or matched" its entry. Neither rule requires the identity to be on exactly one entry, or the entry to still have `claims.hash`. The spec does require this elsewhere: "validated" (`:408`), "as written" (`:585`), and the transfer screen (`:576-578`). W64 catches copies only where an unapplied line has the copy as a candidate.
  - **Case 1, a copied transfer:** Autobook booked A→B 100.00 on 30 June. B's bank books it on 1 July, and that line has not arrived. The entry is in the ledger twice, with the same `autobook-id`. For B's 30 June closing balance both +100.00 postings are counterpart postings. The expected balance rises by 200.00, as the ledger's did, so the result is `asserted`. With its lines applied, B's statement completes and is bookmarked over a duplicate.
  - **Case 2, copies that cancel:** A has applied lines of -50.00 and +50.00, and both created entries were pasted a second time. Neither copy is unevidenced, the difference is zero, and the statement completes. Proposal 0005 §11.2 rules this out: "two invented entries that cancel leave it unchanged, and each is reported as unevidenced".
  - **Case 3, an edited transfer:** the user changes the B posting of the booked transfer to +150.00 and balances the entry elsewhere. The ID and the `applied` claim are unchanged, so B's balance absorbs the edited amount.
  - **Fix:** count an entry as another account's, or as evidenced by a line, only where its identity is on one entry and it still has the recorded fingerprint. Say what each extra copy counts as (`unevidenced` fits). Add a conformance example with a copied entry; C1 to C8 have none.

- NEEDS-HUMAN [impl] — **Medium** (my rating, same class). `docs/design/specs/apply-in/v1.md:603-607`, with `lines.entry_date` (`:294`) and W70 and W71 (`:565-566`): **an `applied` line whose entry is gone from the ledger still counts as applied.**
  - **Input and who controls it:** the ledger text again; the user or an editor deletes an entry, or edits a matched one, while its statement is open.
  - **What goes wrong:** `entry_date` is `null` when "no entry in the ledger is the line's", but *The expected balance* does not say how to treat an `applied` line with a `null` date. It is not "not applied", and its entry is not "dated after D", so it is not outstanding. W70 and W71 read only `lines.status`. W11 excludes such a row only when it is in the batch.
  - **Concrete case:** applied lines of -50.00 and +50.00 in an open statement, and both entries are deleted. An unrelated row is then applied. The balance agrees, no posting is unevidenced, every `status` is `applied`, and the statement completes. Its rows are then removed, although two bank movements have no booking. Proposal 0005 §8.2 says "A statement never completes over a doubled or a missing booking".
  - **Fix:** treat an `applied` line with no valid entry as not applied in *The expected balance*, W64, W65, W70 and W71, and add `lines.entry_date` (or the claim's hash with ledger 6) to **Reads** of W70 and W71. State how the row returns to `pending` when it is not in the batch.

- NEEDS-HUMAN [human] — **Low** (it fails closed and loudly, but it blocks all booking). `docs/design/specs/apply-in/v1.md:392-395`: **one OFX file for an account the user never configured can stop every `apply`.**
  - **Input and who controls it:** OFX file contents, from the bank or the converter, handed over by the driver.
  - **What goes wrong:** the scan records a `cash_correction` hold for any readable identity with a correction marker, configured or not (`src/autobook/pipeline/admission.py:505-508`, `:522-523`). The file is rejected with no source recorded (`:478`, `:790-791`). None of the three rules at `:384-390` then gives an account, so the command refuses with exit 2, for every account. Proposal 0005 has no way to clear a hold in v1. The stated way out, "configuring the source again", means mapping an account the user never meant to import.
  - **Test that shows it:** hand over a synthetic statement with an unmapped `ACCTID` and one record carrying `CORRECTFITID`, then run `apply` on an approved row of a configured source. Under this text it exits 2 on every run.
  - **Why a human:** ignoring such a hold is safe if the identity was never a source, but unsafe if it belonged to a removed source whose statements have completed, since their staging rows are gone. Telling these apart needs a policy or a new record. The spec lists the refusal as a choice to confirm (*Open questions*, item 13); this consequence is not stated there.

## Checked, no finding

- **Approval:** only rows marked `a` are written, and `unverified` rows are never in the batch (`:421-425`). The read-back compares date, accounts, amounts and currencies (W53), and the file hash covers the rest (W58).
- **Partial batch and conflicts:** a failure in step 6 rolls back the whole batch. A changed owned file is a conflict and is never exchanged away. Nothing is marked applied unless the outcome is `applied` (`:805`).
- **Pre-images:** the recorded hash is the one a check saw, never one taken later (`:704-708`), so a displaced save cannot become the baseline.
- **Double-booking:** the exact, own-account, split-leg, counterpart, out-of-batch and projection checks of 0005 §10.3 step 3 each have a row (W28 to W43).
- **Intraday balances:** `closing_balance` carries no time of day. Admission rejects such statements (`src/autobook/pipeline/admission.py:976-989`), so none reaches `apply-in`.
- **Released entries:** the rejected-row case of the previous round is closed by R5 and example C8.
- **Money:** integer cents throughout. All 18 JSON examples parse and none contains a float.
- **Privacy:** contract error messages must not repeat a value (`:780-783`). Payees and narrations in the examples are synthetic, and I found no IBAN.

<!-- pdca:leaf-complete -->
