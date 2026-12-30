# Security review (advisory) — issue #211, review-file `unverified` rendering and pre-mark

**Attacker-reachable inputs this diff touches:** two, both on paper only. The patch changes the design spec `docs/design/specs/review-file/v1.md` and no code. The inputs are (a) the review file as handed back (threat model, *Where untrusted input enters*, item 5): the spec adds a `#` comment line, a new pre-marked `m` and new legal or aborting `m`/`u` positions; (b) counterparty memo text echoed into rows, which affects the new E4 example rows. No OFX parsing, ledger write, model adapter, paperless or staging-store code is touched (gate `T2-threat-model`: "no security-relevant path touched"). The threat model says the review-file reader is "designed only". So every finding below concerns a spec rule a future implementation would follow, not code an attacker can reach today.

## What I checked (no finding)

- **Can a saved default book something or reapprove it?** No. At `v1.md:1139` the spec says `?` and never `a` on an `unverified` row line. The `m` pre-mark (`v1.md:1139-1172`) applies only if all of the following hold:
  - the row is at the same revision as the review record that holds its approval (`v1.md:1145`);
  - its claim is not orphaned;
  - its settlement evidence is empty (`v1.md:1153`);
  - and it is added to every existing exclusion, replacing none.

  Counterparty text cannot turn a re-proposal into a saved default: a changed memo or a changed gate result gives the row a new revision, so the row is left unmarked (C188). An edited entry orphans the claim, so the pre-marked `m` is refused with exit 5 (C210). None of the new rows reaches the write batch, and every new case asserts the ledger is byte-identical. This holds the threat model's Critical line ("an entry is written that the user did not approve") and the brief's invariant.
- **Can memo text forge or shift a row?** No. The new `#` comment (`v1.md:1172`, example at `v1.md:1701`) has free wording and the parser takes nothing from it. It is fixed text written by Autobook and echoes no memo. Row structure still comes from IDs (input 5). The E4 memos (`ZETA MARKT`, `Zeta Markt Imbiss`) are visibly synthetic, as are the IDs and amounts. No IBAN, document or correspondent name appears.
- **`u` and judgement moves:** the new aborts (`v1.md:1202`, L4 at `v1.md:927-936`) and the new "no judgement move" rule (`v1.md:1335`) only refuse an input or record nothing. Neither can create a booking, release a claim or remove an entry, so they cannot weaken undo or double-booking.
- **G2 widening** (`v1.md:1020`): it accepts a re-asserted `match` on an `unverified` row only when the row still holds the match the review held. The match is identified by `matched_entry` and `match_source`, not by file and line. The decide table cells it reaches all record a reapproval with the row staying `unverified`, and no ledger write. Gate (R) froze the outcomes of all 3,360 cells.
- **Money, privacy, boundary, licence:** none of these surfaces is touched. Amounts appear only as example text in the spec.

## Findings

- Low (spec-level, conservative direction) — `v1.md:934`: L4 counts a line as holding "the entry the row wrote" when one of its `entries` has an `identity` equal to the row's proposal ID. That ID is the entry's `autobook-id`. Under the rubric, *Idempotency* forbids treating "a value that does not match the proposal-ID pattern … as Autobook's". The opposite mistake is also possible: a hand-written entry where the user copied a proposal ID into `autobook-id`. L4 treats it as the row's own write. The only effect is that a `u` on that line is refused (exit 5). Nothing is written or released, so this fails safe and I raise it for awareness only. It is not a NEEDS-HUMAN item. Concrete input: a synthetic hand entry `2026-09-15 * "Gebuehr"` with `autobook-id: "<9a0b1c's proposal ID>"`, shown under `9a0b1c` and marked `u`. Expected result: exit 5 at stage 2. The implementing issue (#194) should check the proposal-ID pattern before L4 compares.

No Critical, High or Medium finding. The patch's own cases test the attacker-reachable paths, not only the friendly path:
- re-proposal after a memo change (C188–C190);
- an orphaned claim under a pre-marked `m` (C210);
- `m` moved to a non-held line (C198);
- `a` on the row line (C211);
- cleared or removed pre-marks (C199, C212);
- every `u`-abort position (C191, C195, C196).

The ledger is byte-identical in each.

There are no tests to run: the patch is documentation only, and C4-verify is UNVERIFIABLE by design, as the brief states. This is not a finding.

<!-- pdca:leaf-complete -->
