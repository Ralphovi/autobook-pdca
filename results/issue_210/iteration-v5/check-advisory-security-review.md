# Advisory security review — review-file-unverified-decide-and-g1 (#210)

Attacker-reachable inputs this diff touches: **none in code**. The patch changes only `docs/design/specs/review-file/v1.md`. It is design text for the review file, which the threat model lists as "designed only; `pipeline/review_file` is a stub" (`.oss-scanner/threat_model.md:401`). No parser, decoder or writer changes, so nothing an attacker controls reaches new code. The T2 gate agrees (`gate-logs/T2-threat-model.log`: "no security-relevant path touched").

The spec does set future behaviour for an untrusted input, though: the review file as handed back (threat model, *Where untrusted input enters*, item 5). So I checked the design against the threat model's *What must hold* list and severity scale.

What I checked, and why none of it is a finding:

- **No ledger write from any `unverified` decision.** Every new `unverified` cell in the decide table records only to staging, or ends in exit 5 or a no-op. Each one says "nothing is written to the ledger" (`docs/design/specs/review-file/v1.md:846-859`; R6 at `:1251-1255`: "staging-only and never part of the write batch"). The cases say "the ledger is byte-identical" (C44–C48, C170–C186). No path writes an entry the user did not approve, so the Critical "entry written that the user did not approve" does not apply.
- **G1 rejects rows the file does not mark `x`** (`:927-989`; C47 at `:1762`). This follows 0005 §10.3 ("rejects the group's unresolved rows together, never one alone"). It changes staging only, `decide` reports each extra rejection, and the entry is "left as the user's". Effect on undo: a relinquished entry is one undo must *not* remove, and the threat model's High is undo removing such an entry. G1 makes undo more conservative, not less. Every case the spec leaves undecided (a one-way hold, an edited or unlocatable entry, a hold across batches) refuses the file with exit 5 rather than guess (`:944-960`; question 36 at `:2238`). That is a fail-closed default.
- **Memo text forging or shifting a row (item 5).** The new cells decide by row ID and decoded decision. G1 finds its group "under the writer lock, in the loaded ledger" from claims and hard holds, never from row text (`:937-940`). Nothing in the diff lets text in the file choose a row or a group.
- **Editing an `unverified` row is tightened.** Every typed-over account on an `unverified` row is now Edited=`yes` (`docs/design/specs/review-file/v1.md:785-789`). Every decision other than `x` that comes with an edit exits 5 (`:846`). That closes a way for a "no search changes" edit to ride a reapproval.
- **Claims and double-booking.** A rebind on an `unverified` row keeps the old claim as a hard hold beside the new one (C181; decide table `v1.md:856`). A rejection releases claims through the same path as any other rejection, and G2 still checks every `match` and `confirm` claim. A claim cannot be dropped early enough to let one entry be matched twice.
- **Privacy and fixtures.** E4 and the new cases use only synthetic data: `MUSTERMARKT`, `Zeta Markt`, `Muster ETF`, fake account names and hex IDs. There is no IBAN, no real memo, no document or correspondent name, and no credential. Amounts are shown as decimal-comma display text only; there is no float or rules-file `value:`.
- **The patch's own test.** C4-verify is `unverifiable` because the patch ships no test (`gate-logs/C4-verify.log`). For a design-only change that is expected. The hostile cases a future implementation must cover are already written into the spec as conformance cases: forged or omitted rows (C47), an `x` contradicted by `a` (C170), an edit alongside `x` (C171, C176), and stale reviews (C48, C179). That is no gap for this diff.

**No findings.**

<!-- pdca:leaf-complete -->
