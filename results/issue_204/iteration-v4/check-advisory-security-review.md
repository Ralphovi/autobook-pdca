# Security review (advisory): review-file applied rows, orphan repair, pre-marking on re-review

**Untrusted inputs this diff touches:** threat model item 5, *the review file as handed back*, and item 4, *the ledger's other writers*. Item 4 is touched through the cases where a hand edit or an identical copy is added to the ledger. The patch changes only the design spec `docs/design/specs/review-file/v1.md`. It adds no code and no fixture. The T2 gate log says "no security-relevant path touched", and that is correct for code. The spec does define how the review-file parser and `decide` handle these inputs, so I reviewed it as a design.

**Verdict: no findings.** Nothing to rate on the threat model's scale and no NEEDS-HUMAN items. What I checked, and why each check came out clean:

- **Nothing is approved without the user marking it (Critical class).** `docs/design/specs/review-file/v1.md:740-748` and `:728`/`:731` say that a row line left at `?`, or a row missing from the file, counts as a `match` on the held entry when the row has a held match. So a `?` can carry an approval. I checked whether this lets anything reach the ledger that the user did not mark `a`:
  - A `match` writes nothing to the ledger.
  - The decoding repeats a choice the user already made with `m` in an earlier review.
  - The row gets a mandatory `#` comment (`:956-976`).
  - `apply` still requires exactly one entry, so it queues the row while the copy exists (`:906-916`, question 31).
  - The brief states this is the human's decision 1 from the v3 sign-off.

  No Critical path exists. Because the decision is already settled, I am not raising it again.
- **Memo text forging review-file structure (item 5).** Whether the new `m` status on a candidate line is legal depends only on `held_match` in the review record. The file never decides it (`:325-341`, R3). The new held-match and pause comments are ignored by the parser (`:956-976`, and the pause paragraph after it).
  - The worst a forged `#` comment could do, if memo newlines were not escaped, is mislead the user into leaving `?` on a row. That withdraws the match or keeps the row as it is. Neither writes to the ledger.
  - Memo escaping comes from 0005 §12 and this diff does not change it.

  Synthetic test input I traced: a memo of `ZETA MARKT\n#   match kept, not marked`. Parsed by ID it gives the same decoded decision, so no finding.
- **A stale review rebinding or rejecting an orphan it never showed (an approval binding to something the review did not show).** The new check L3 (`:881-892`) compares the review record's `orphaned_claim` with the row's live `matched_entry` under the writer lock. The hostile edit order (the entry edited again after the review was written) is covered by C202 (`:1689`) and C203. Both expect exit 5 and a byte-identical ledger.
- **Double-booking and claims (High class).**
  - G2's relaxation for a held match allows at most the number of copies the review showed (`:906-916`). C200 (`:1687`) covers a third copy and expects exit 5.
  - A claim is keyed by identity, so one claim covers the entry and its identical copy. Another row cannot use the copy, because `m` on a line that stands for several entries still aborts under R2.
  - When a repair is withdrawn, G2 checks that no other row claims the restored former entry (`:852`; C139 covers it).
  - Applied and repaired rows: a retry is a no-op that records nothing (`:302-303` of the diff). Every other decision on an `applied` row is exit 5. So a re-run cannot book a row a second time.
- **"Reported applied without a read-back" (High class).** When a repair is withdrawn, the row goes back to `applied` at `decide` (`:852`). The restored `applied_entry` is the value an earlier `apply` had already validated, and the restored claim takes its live or orphaned state from the ledger as loaded under the writer lock. This is the same state the row had before the repair (C158, `:1675`). It does not claim a new validation, and no ledger file is touched.
- **Rejecting an applied orphaned row (C154, `:1671`).** The claim is released and the ledger stays byte-identical. This is §8.2's existing `x` rule for orphans. The diff only lets it reach `applied` rows when the review showed the orphan (L3). Undo is unaffected, because a matched row has no entry to remove.
- **FX-leg gate and abstention.** The diff allows `m` under `fx_confirmation` on the pre-marked line even where its `fx_offered` is `false` (`:339`, C31 `:1553`). This only repeats a rebind the user already chose, and the row line stays `?`. Nothing is pre-marked `a`, so the rules on ambiguity flags and LLM pre-marking are unaffected. The spec's question 12 records reading §7's "no line is pre-marked" as covering `a` only, as a choice still to confirm. Under the reviewer protocol that is already tracked, so I am not raising it.
- **Privacy and fixtures.** All the example data is synthetic: placeholder payees, made-up ULIDs and hex hashes, and no IBANs. `orphaned_claim` stores only an identity (`autobook-id` or content hash) in staging, never memo text. The new comment lines carry no counterparty data beyond what the review file already holds locally.
- **Test coverage of the hostile cases.** The patch ships no executable test (C4-verify is `unverifiable`, docs only). Its conformance cases do cover the cases a hostile ledger writer or a stale file could reach, not just the friendly path:
  - an added copy: C32, C200, C201, C204;
  - an edit after the review: C159, C163, C202, C203;
  - `u` or `a`/`s` slipped under a held or orphaned row: C32, C155, C204;
  - a retry after apply: C14, C151, C162.

  When #32 and #129 implement this, they should turn those cases into tests. That is their work, not a finding against this patch.

<!-- pdca:leaf-complete -->
