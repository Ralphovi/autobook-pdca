# Adversarial review: issue 126, review-file spec (review part), iteration 2

Scope: `patch.diff` (docs only). All citations are to the target tree at `$PDCA_TARGET`.

## Refutations

- NEEDS-HUMAN [impl] — **The spec lets an orphaned row take a create, which proposal 0005 forbids.** `docs/design/specs/review-file/v1.md:110` gives an orphaned row the offer `full`. `v1.md:91-92` says the parser "judges a file against the offer the review record holds". `v1.md:236-237` (R2) then tells the user that on indistinguishable candidates "`a`, where the offer is `full`, creates over all". Proposal 0005 §8.2 says the opposite: "nothing else is accepted for an orphaned row, and the strict parser aborts on anything else (exit 5)" (`docs/design/proposals/draft/0005-beancount-ledger.md:1323-1324`). The only options there are `m` or `x`. The spec bars only `u` on an orphan (`v1.md:443`). It mentions "only `m` or `x`" just once, in non-normative *Left open* text (`v1.md:758`). **Failing case:** take E1's first file (`v1.md:552`) and mark `a` on `4b7a10` with both candidate lines `-`. A #33 parser built from R1/R2/R6 sees the offer `full` and records an approved create. That books a second entry beside the hand-written one that the orphaned claim protects, which is the rubric's *Double-booking* class. The same goes for `s`, and for an orphan whose two candidates share a fingerprint: R2 points the user straight at `a`. No Conformance case covers `a` or `s` on an orphaned row. **Fix:** give orphaned rows their own offer value, or add a normative "`a` and `s` on an orphaned row MUST abort" to R1 or R6. Fix R2's "other decisions stay available" sentence so it does not cover orphans. Add a case such as "E1 with `a` on `4b7a10` → exit 5".

- NEEDS-HUMAN [impl] — **R4's x→a replacement re-approves a match without checking the claim again.** `v1.md:362-365` (R4) and C22 (`v1.md:676`) let a still-current file turn `x` into `a`. Under AGENTS.md:297 ("a rejected or skipped row releases its claim"), the `x` releases the claim on the row's `matched_entry`. Nothing in R4 requires `decide` to re-check that the entry is still unclaimed when a later decision brings the row back. R1 does require that check for `m` (`v1.md:200-202`). **Failing case:**
  1. Row r is matched by search to entry E (offer `full`). `decide F` records `x` on r, and E is no longer claimed.
  2. A `propose` (same version tuple) stages r2 in the same account and currency, and r2 matches E.
  3. F is still current: r was not re-proposed, and a non-`unverified` `x` does not bump the revision.
  4. `decide F` again with `a` on r. Under R4 this records r `approved` with `matched_entry` E, while r2 is `pending` on E.

  Two rows now claim one entry, which AGENTS.md:297-302 says can never happen. Apply's re-search probably queues both rows, so the ledger is likely safe. Staging is still left in a state the hard rules forbid, and the same path exists for `s`→`a`. **Fix:** in R4, a replacement that moves a `rejected` or `skipped` row with a `matched_entry` back to `approved` MUST re-run the match conditions under the lock, as R1 does for `m`, and abort (exit 5) if the entry is now claimed. Add a case for it.

- NEEDS-HUMAN [impl] — **The C4-ci green comes from removing the links, not from checking them.** The carry-forward asked the builder to stage the new files and re-run the gate. Instead, the patch turned the two README links into inline code (`docs/design/README.md:23-25`, `` `specs/README.md` `` and `` `specs/review-file/v1.md` ``). The link checker skips inline code. The frozen run still reports `157 relative links in 42 Markdown files` (`gate-logs/C4-ci.log:116`), so the two new files were never scanned again, because they are untracked and the checker reads `git ls-files` (`.github/docs-check/docs_links.py:8`). The gating row's "pass" (`check-gates.json` C4) therefore says nothing about criterion (6).
  - **The links do resolve.** I ran the check myself in a scratch clone with the files added: `docs_links: 176 relative links in 44 Markdown files, 0 broken` and `lint_docs: OK`. I also checked by hand that every `#fragment` anchor matches a real heading (`#1-scope`, `#44-contracts-between-the-ledger-package-and-the-rest`, `#82-match_existing`, `#103-apply`, both AGENTS.md headings, architecture `#review-file`, and the rest). So criterion (6) holds, but only on this advisory's evidence.
  - **The design map lost its link.** `docs/design/README.md` no longer links to the specs index at all, while the three other classes in its table are links (`docs/design/README.md:19-21`).
  - **Fix:** restore the two Markdown links, `git add -N` the new files, and re-run `nox -s gate` so the gate itself covers them.

## Refutation attempts that failed

- **Candidate ID = content hash.** The spec says the two are the same value (`v1.md:142-147`). `src/autobook/book/identity.py:1-7` confirms it ("The two are the same value").
- **Last round's weak vectors.**
  - C4 now keeps the real candidate line (`v1.md:658`).
  - C28 sets the candidate line to `-` (`v1.md:682`), so the `a`-with-`u` abort no longer hides the result.
  - C20 now tests a different candidate under a rebound row, matching §8.2:1360.
  - C34 now covers the group-aware `x`: both revisions are bumped and a stale `a` is refused (`v1.md:688`).
- **Applied-row replacement.** R4 now treats the recorded decision as a no-op and aborts on any other (`v1.md:374-392`; C23–C25). This agrees with §8.2:1355-1360.
- **No-create rows.** No-create now follows `out_of_scope` rather than the FX-held flag alone (`v1.md:75-85`, `:500-508`; C38–C39 cover rule-excluded and multi-currency `out_of_scope` rows with the account typed over).
- **Candidate lines.** One entry gets one line across all screens (`v1.md:124-127`, C8). The amount column is defined for an entry that moves in two currencies (`v1.md:159-168`, C9).
- **Money.** R3's JSON uses integer `amount_cents` and a decimal-string `units`, and states "No amount is ever a float" (`v1.md:264-271`). There is no float anywhere.
- **Privacy.** All fixtures are visibly synthetic (MUSTERMARKT, ZETA MARKT, Muster ETF). No IBAN, creditor ID or real names appear.
- **C4-verify.** It reports UNVERIFIABLE (`gate-logs/C4-verify.log`). The brief chose this for a docs-only bundle, so it is not a refutation.

<!-- pdca:leaf-complete -->
