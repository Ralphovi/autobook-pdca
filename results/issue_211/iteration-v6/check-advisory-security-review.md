# Security review (advisory): issue_211

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters*, item 5), and the state of the hand-edited ledger between two reviews. The patch changes one design document, `docs/design/specs/review-file/v1.md`, and no code. It is judged as a finding against the design would be (*Known gaps*, "Little is built yet").

**Result: no finding.** All `path:line` references are to `docs/design/specs/review-file/v1.md` in the patched target, unless marked `0005:` (`docs/design/proposals/draft/0005-beancount-ledger.md`).

## What was checked

- **A saved default standing in for the user's approval** (would be Critical if it reached the ledger). It does not.
  - The `m` is pre-marked only at the approved revision, over the same candidates, fingerprints and counts, with the same FX-gate results, without settlement evidence, and where no existing never-pre-mark rule applies (`v1.md:1057`, `v1.md:1073`, `v1.md:1088`).
  - The revision condition is sound. 0005 §10.4 increments the revision of a row that `resolve` leaves `unverified`. §18.1 (`0005:3466`) does so on a changed memo, and §7 (`0005:1233`) on a changed gate result.
  - Tried on paper: an entry added, edited, deleted or copied after the approval leaves the line `-` (C210, `v1.md:2512`; C199, `v1.md:2506`). A review from before a re-proposal exits 3 (C188). This closes the previous round's finding that a default could approve a changed candidate set.
- **A stale review replayed.** A pre-marked review saved after a new candidate was booked approves only the set that review showed, so `resolve` still sees the difference (C210). This fails safe.
- **An `unverified` row reaching the write batch** (would be a double booking, High). `apply --from` a pre-marked review records a reapproval in staging only, and the write batch holds none of these rows (C189), as 0005 §10.3 requires. Widening G2 to `unverified` still requires the row to hold the same match with the same `match_source`, and keeps the checks for one entry, an unchanged fingerprint and no other claim.
- **Giving up the row's own entry through `u`.** L4 (`v1.md:856`) refuses the whole file, under the writer lock and whatever the row line says. The cases cover the user's own match (C195), a match sharing its line with a copy (C191) and an entry the row itself wrote (C196).
- **Settlement evidence.** A row whose only evidence is its own match is not marked (C193), and a typed `m` is needed.
- **An unrelated judgement lost or widened by a `-` that `review-file` wrote.** An unchanged save moves nothing, and a `-` ends no coverage (`v1.md:1284`, C192).
- **Text injection and privacy.** The new `#` comment (`v1.md:1715`) echoes no memo, name, account or amount in its example wording, and the parser takes nothing from it. The new example rows are visibly synthetic: placeholder merchants, and no IBAN or document content.
- **Test coverage of the hostile path.** The new cases include the unfriendly ones: stale review, edited entry, identical copy, `a` instead of `m`, and `m` moved to another candidate (C177, C188, C191, C198, C199, C210).

## Limits of this review

- There is no executable reproducer to run, since the patch ships no code or test. `C4-verify` is unverifiable for the same reason. The points above come from reading the rules and cases against 0005, not from execution.
- The harness checkers named in the brief ((T), (K), (R), (8)) are not among this review's inputs and were not run.
- 0005 grants no `m` pre-mark on an `unverified` row. The patch says so itself and gives the alternative (*Open questions*, question 33, `v1.md:2775`). The brief already leaves that choice to sign-off, so it is not raised again here. From the security side, both options keep the approval intact.

<!-- pdca:leaf-complete -->
