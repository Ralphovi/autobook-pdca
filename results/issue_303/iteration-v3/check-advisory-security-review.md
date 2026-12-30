# Security review (advisory): issue 303, drop `x` for bank lines

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters*, item 5): its status column and, through it, the decide table. The one-time staging upgrade also acts on rows an earlier review file left `rejected`. No change to OFX parsing, the model adapter, paperless, the ledger reader or any monetary path.

**No finding.** No NEEDS-HUMAN item from this lens.

## What was checked

- **`x` on a row line, controlled by whoever saved the file.** `src/autobook/pipeline/review_parser.py:348-349` refuses it before the offer or staged status is consulted, with one fixed text (`:93`) and a line number. No memo, name, account or amount can reach the message. A lookalike character falls to "unknown status" (`:350-351`), and `x` on a candidate line to "unknown mark" (`:343-345`). One such line refuses the whole file.
- **Removing the `reject` decision opens no other path.** `_decoded` now returns `skip` as its last case (`review_parser.py`, end of the function). Only `a`, `?`, `s` pass `_check_status`, so no other mark can become a skip. `_STATUSES` (`review_parser.py:82`) only lost `x`; no offer gained a status. The withdrawn `evidence_only` offer keeps its entry, so a review recorded before the change is still parsed, with `?` alone.
- **`applied` and `unverified` rows.** `src/autobook/pipeline/decide.py:537` now returns `rebind` unconditionally. `create`, `confirm` and `skip` are refused above it by `only_orphan_decisions`, and `keep`/`omitted` return earlier, so only `match` arrives there. An edit on an `unverified` row is still refused (`decide.py:502-503`).
- **A `rejected` row cannot be offered `a`.** With the evidence-only offer gone it would otherwise fall through to a creating offer; `src/autobook/pipeline/review_file.py:494-495` raises instead.
- **Version 7 upgrade** (`src/autobook/staging.py:313`). It touches only `rejected` rows, sets no approval, and clears a `chosen` match. I ran the statement alone on an in-memory table: a `rejected` row with a `chosen` match lost it, one with a `search` match kept it, and an `approved` row was unchanged. It runs inside the caller's transaction, since `_run` avoids `executescript` (`staging.py:807-812`), so a crash or error leaves the old version. The version check under the lock (`_upgrade`) stops a second run from changing rows that `resolve --reject` leaves `rejected` later.
- **Double booking through an upgraded row.** `skipped` and `rejected` both claim no entry, so the upgrade releases no claim. The next `propose` raises the revision, clears the match and searches the ledger again (`return_skipped`, `staging.py:1438`), so a line the user booked by hand meets that search.
- **Approval from an older review.** The upgrade keeps `revision`, so before the next `propose` an older review can still approve the row with the user's own `a`. The base also let `a` decide a `rejected` row, so this patch does not widen it, and the threat model now states it (`.oss-scanner/threat_model.md:71-74`). Not a finding.
- **The unfriendly path is tested.** `tests/test_review_no_reject.py` covers `x` under every offer and status with the store byte-identical, `x` beside an approved row, an abandoned upgrade, a second opening, `decide` on a store not upgraded, and the renderer's refusal. Fixtures are synthetic.

## Basis

By reading the source, plus the one SQL check above. I could not run the tests here: this sandbox's Python lacks the project's dependencies. Test results are taken from the frozen gates: C4-ci passes, and C4-verify is red without the fix (63 of 1680 failed) and green with it.

<!-- pdca:leaf-complete -->
