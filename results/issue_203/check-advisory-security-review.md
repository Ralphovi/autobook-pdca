# Security review (advisory): review-file R4 decide table (#199 / issue_203)

**Attacker-reachable inputs touched:** no code. The patch only changes `docs/design/specs/review-file/v1.md`. It does, however, specify how `decide` and `apply --from` read **the review file as handed back** (threat model, *Where untrusted input enters* item 5: the user's edits plus echoed counterparty memo text). So I reviewed the spec's rules against *What must hold*, not code paths.

## Findings

No finding. Below is what I checked and why each item holds:

- **Row structure comes from the review record, not from memo text** (item 5). The new `held_match` (`v1.md:540-546` in the patched tree, diff hunk at `:353-360`) records the proposed match's line `id` when `review-file` writes the review. Stage 1 decodes `a` as either a confirm or a create from that record, "never one found from the row's live `matched_entry`" (R4 stage 1 table). Text the counterparty controls cannot change how a row decodes. This also closes the old open question where re-reading a saved file could turn a confirm into a create.
- **No booking without `a` in the applied file** (*What must hold* 1). Every `record` outcome that sets `approved` comes from a decoded `create` (`a`), `confirm` (`a`) or `match` (`m`). `keep` and `omitted` never add an approval. The one cell that *keeps* an approval after a `?` or an omission (`approved | chosen, rebound | Orphaned yes | keep/omitted → no-op`, diff line 203) is a matched row, so it writes nothing to the ledger. 0005 §10.3 (`0005:1660-1661`, "a stored approval is never a substitute for the file being applied") limits `apply --from` to the rows the file marks. The spec also reports this conflict with 0005 itself (Open question 28). This is a spec/0005 conflict, not a path that books something unapproved.
- **No re-booking of an `applied` row** (*Every row is written at most once*). The interim retry cells (diff lines 236-238) are `no-op`, and every other decision on an `applied` row is `exit 5`. This agrees with 0005 §10.3 step 2 (`0005:1706-1715`), which reads the staged status before recording decisions, so a deleted entry is not re-created.
- **A relinquished entry cannot be re-adopted** (*Undo is narrow*; High if broken). I checked whether the cell `skipped, rejected | … | create → record the create` (diff line 205) could turn a row that `resolve --reject` or an `x` on an `unverified` row left as the user's back into an approved create. If it could, a later `apply` might mark that row applied (its `AB-` ID is in the ledger), and undo could then remove the entry. This is not reachable:
  - both of those rejections give the row a new revision (`0005:1652-1654`, `:2232`), so every review written earlier is refused with exit 3 (C13 shows this);
  - a review written later shows a rejected row with the offer `evidence_only` (`v1.md:389`), and there `a` aborts (R5);
  - the `unverified`-row `x` is an interim `exit 5` in this patch anyway.
- **Double-booking through a create over an unseen match.** G3 refuses `a` decoded as a create over a live `search` match the review did not show as proposed (C127). The exemption for `skipped`/`rejected` rows (C128) is human decision 6 in the brief, and it relies on `apply`'s step-3 re-search (`0005:1746-1750`). That is settled, so I am not re-raising it.
- **Claims and match identity** (High class *a matched row … its identity resolves to more than one entry*). G2 re-checks, under the lock, unique identity, the predicate, the review fingerprint and that the claim is free, also for "the same choice seen again" (C124, C130, C136). This is consistent with the threat model's `match_existing` bullet.
- **Refusals record nothing.** Every `exit 3`, `exit 4` and `exit 5` path in R4 says "nothing recorded". The check order R4 leaves open only changes *which* refusal code `decide` returns, never whether something is written (Open question, `decide`'s check order).
- **Privacy and money in examples.** The E6 and C116–C149 data is synthetic: placeholder merchants (`MUSTERMARKT`, `Zeta Markt`), with no IBAN, real memo or correspondent name. Amounts are shown at two decimals with an explicit currency, and no float appears.

## Gate note (not a security finding)

`C4-verify` is `unverifiable` because the patch ships no test (documentation only). The brief's (T), (I) and (K) checkers are harness scripts, not gates the target runs. That evidence is for the adequacy reviewer to weigh, not this lens.
<!-- pdca:leaf-complete -->
