# Adversarial review: issue 208 / held-match-exception-at-decide

Lines are in the patched tree at `$PDCA_TARGET`. `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`, `v1.md` is
`docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — `0005:1570-1572` refuses a retry that the specification accepts. The new text says without qualification that "the row must still be `approved` with that match when `decide` reads the file", and otherwise the file "is refused (exit 5)".
  **Failing case:** a review holds a match. The user removes the copy, and `apply --from` that file accepts the match (the outcome `0005:1775-1777` promises), so the row is now `applied`. The same file is handed to `decide` or `apply` again. By the new sentence it exits 5, because the row is not `approved`. By `v1.md:832` (`applied`, `match`, Same `yes`: no-op, a retry) and `v1.md:948-952` (G2 "judges only an outcome that records") it is accepted and nothing changes. `v1.md` C14 and C206 show the same retry for a marked match.
  The patch also disagrees with the sentence after it, `0005:1581-1582`: "The same choice seen again is a no-op on an applied row". A held match kept is defined there as "the same choice seen again" (`0005:1569-1570`). The brief's criterion 1 has the same gap, since it copies `v1.md:934-943` without the qualification at `:948-952`.
  **Fix:** a short clause, for example "on a row not yet applied, the row must still be `approved` with that match".

- NEEDS-HUMAN [human] — `0005:1576-1578` does not meet criterion 1 as written, and the brief looks like the one that is wrong. The brief says "an edit of any of them (also one that keeps its `autobook-id`)" refuses the file. The patch refuses only an edit that keeps the `autobook-id`, or one that leaves no entry of the identity.
  **Case that differs:** two identical hand-written entries are shown (`count` 2), and the user edits one. Its content hash changes (`0005:1463-1467`), so the held identity resolves to the other entry alone, unedited. The brief's wording refuses this file; the patch's list does not. `v1.md:952-960` requires one to `count` entries of that identity, each with the held fingerprint, so it accepts the file, as the patch does.
  I would keep the patch's wording. Sign-off should accept the departure knowingly instead of recording criterion 1 as met to the letter.

## Attempted and not refuted

- **Red to green.** There is no test to re-run, so C4-verify's UNVERIFIABLE is the expected result. `identical copies` occurs 0 times in 0005 on the base and is present after the patch. The target's diff is identical to `patch.diff`. I did not re-run `nox -s gate`; `gate-logs/C4-ci.log` shows every session successful. That gate checks links, spelling and code, so it says nothing about whether the wording is right.
- **§10.3 (`0005:1770-1788`).** The batch sentence and both withdrawal clauses cover a held match, and "A stored approval is never a substitute" is unchanged. The text bases the decision on the review the file names, so it does not read as an exception to that rule.
- **§18.1 (`0005:3652-3667`).** All three sentences agree with §8.2, and the row stays `approved` when `apply` queues it (`v1.md` C32).
- **An identical entry with another identity (`v1.md` C209).** "Same identity and review fingerprint" (`0005:1574`) keeps such an entry out of the count.
- **Leftover contradictions.** I searched 0005 for the brief's terms, including terms split over two lines, and for withdrawal and retry wording. Step 3 (`0005:1851-1854`) and `.oss-scanner/threat_model.md:877-882` require exactly one entry but do not name `decide`, so they still hold. The threat model's finding at `:1210-1214` concerns applied rows and accepted fingerprints, and agrees too.
- **Scope.** Only the two named files change, and the hunks stay inside the named passages.

<!-- pdca:leaf-complete -->
