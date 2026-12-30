# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in code, since the patch changes only design text and the threat model. It does change the rule for two untrusted inputs: the review file as handed back (threat model, *Where untrusted input enters*, item 5) and ledger entries that another writer adds, edits or deletes between review and `decide` (item 4).

**Result: no finding.** I read the new rule as an attacker, or an unlucky ledger edit, would meet it. Paths are relative to the target; `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`. Nothing was executed, because the design is the only thing that changed.

What I checked:

- **Can the exception apply a match on an ambiguous identity (High on the threat model's scale)?** No. The relaxation covers the count only, and only at `decide` (`0005:1566-1567`). Apply, the read-back, recovery and `autobook resolve` still need exactly one entry (`0005:1589-1590`). §10.3 queues the row at apply while an identical copy exists (`0005:1781-1782`). Example: entry Q plus a verbatim copy, file saved unchanged. `decide` keeps the match, `apply` queues it, nothing is reported applied.
- **Can another entry take the match's place, or an edited one pass?** No. Each entry of the identity must have the fingerprint shown, with at least one and no more than shown. Three edits are refused with exit 5: a further copy, a narration edit that keeps the `autobook-id`, and an edit or deletion that leaves no entry of the identity (`0005:1581-1588`). An entry of another identity on the shared line does not count (`0005:1585`), so it can neither replace the match nor hide an extra copy.
- **Can an old review file bring back a match the user has since dropped?** No. While the row is not yet applied, a file that keeps the match is refused unless the row is still `approved` with that match (`0005:1580-1589`). Marking `x`, `s`, `a` or another `m` is still decided as usual, so the user is not locked out (`0005:1579-1580`).
- **Does leaving the row out bypass an approval?** It keeps an approval already recorded and never creates one. A row with a new revision is not decided by the old file (`0005:1577-1579`). That includes an `unverified` row (`0005:1791-1794`), whose revision §10.4 does increment (`0005:2375-2377`).
- **Are the settlement screens skipped once the copy is gone?** No. The match is then checked like any other chosen match, §18.1's screens included (`0005:1782-1783`).
- **Can lookalike entries make a line ambiguous?** Entries with the same review fingerprint share one line, and `m` on it aborts with exit 5 (`0005:1540-1542`). The user cannot approve one of several entries that look the same.
- **Is the threat model weakened?** No. The new clause (`.oss-scanner/threat_model.md:870-873`) is limited to `decide`, keeps the count and fingerprint limits, and points to §8.2. The High severity line for a matched row applied on a non-unique identity is unchanged.
- **Privacy, money and model output:** no changed line affects what reaches a model backend, a log, staging or a fixture, or how an amount is handled.

**Test coverage:** the patch ships no test, as the brief expects for a docs-only change (`gate-logs/C4-verify.log`, UNVERIFIABLE). The specification already lists the hostile cases for the code: C32, C136, C200, C205, C209 and C226 in `docs/design/specs/review-file/v1.md`. I did not check whether tests implement them, since this diff changes no code.

<!-- pdca:leaf-complete -->
