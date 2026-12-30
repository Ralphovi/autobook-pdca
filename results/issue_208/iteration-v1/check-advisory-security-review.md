# Security review (advisory): issue 208, held-match exception at `decide`

**Attacker-reachable inputs this diff touches:** no code path. The diff changes only text in proposal 0005 and the threat model. The rule it relaxes governs two inputs the threat model calls untrusted: the review file as handed back (item 5) and ledger saves by other writers (item 4).

**Verdict: no finding needs action.** There is no NEEDS-HUMAN item.

## What I checked

- **A match accepted over a doubled entry (High on the scale).** The relaxation is limited to `decide`. Apply, the read-back, recovery and `autobook resolve` still require exactly one entry (`docs/design/proposals/draft/0005-beancount-ledger.md:1578-1579`, `:1851-1857`, `:3650-3655`). While a copy exists, apply queues the row. The threat model's High bullet on an identity that resolves to more than one entry is unchanged and not contradicted.
- **An edited entry passing as the approved one (High).** Every entry of the held identity must keep the shown review fingerprint (`0005:1572-1576`, `.oss-scanner/threat_model.md:873-876`). Input tried by reading: copy an Autobook entry with its `autobook-id`, then change the copy's destination posting after the review. The file is refused with exit 5 and nothing is recorded.
- **A copy the review did not show.** Input: the review shows two copies, the user adds a third, and the file is saved as written. The upper bound refuses it. This matches C200 and C209 in `docs/design/specs/review-file/v1.md:2323` and `:2327`.
- **An old review overriding a later decision.** Input: the row is rejected with `x` through another review, then the older file is applied with the row left out. The row must still be `approved` with that match, so the file is refused (`0005:1570-1572`; C205, `v1.md:2325`). The existing code already enforces this in `_check_reasserted`, `src/autobook/pipeline/decide.py`.
- **A booking without the user's approval (Critical).** A held match is now in the batch even when its row is left out of the file (`0005:1770-1788`). This creates no entry, because a matched row writes nothing. It only keeps a match the user chose earlier, and only while the file's own review records it as held. The specification requires a comment above the row that says the match is kept and how to end it (`v1.md:1036-1050`).
- **Automatic matches.** The exception names chosen matches only, so `search` matches gain nothing.
- **Privacy, money, documents and model output.** The diff does not touch them.

## Note, no action required

- **Unrated (wording), `.oss-scanner/threat_model.md:873-876` and `0005:1572-1576`.** The exception restates the fingerprint condition but not the other two: the entry passes the match predicate and is unclaimed by another row. Read alone, it could be taken as the full list of checks for a held match. The rest of the text settles it: `0005:3657-3660` has `decide` run the same check, with only the shown copies excepted, and `v1.md` (G2) says the claim is checked "as for any `match`". The code's claim check, `_check_claims` in `decide.py`, has no exemption for a held match. A misreading would also be caught at apply, which repeats both conditions. If the passage is edited again, "the other conditions still hold" would close the gap.

## Limits

- This was a review by reading. No reproducer was run, since the patch changes no executable code. The entry-count, fingerprint and predicate checks at `decide` were judged as written rules, not as running code.
- The patch ships no test, as the brief expects for a docs-only change. `C4-verify` is therefore unverifiable, and I do not count that as a finding.

<!-- pdca:leaf-complete -->
