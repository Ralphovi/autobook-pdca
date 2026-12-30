# Adversarial review: issue_211, iteration 5

Paths: `v1.md` is `docs/design/specs/review-file/v1.md` and `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`, both at `$PDCA_TARGET`.

## Refutations that landed

- NEEDS-HUMAN [impl] — **A saved default can still reapprove a match that 0005 says is invalidated** (`v1.md:1073-1101`, the pre-mark conditions). 0005 names three things that invalidate an `unverified` row's approval: "a changed trade recognition, a correction hold or a changed gate result" (`0005:2340-2342`). R4 tests only the gate result.
  - Failing case: U1 is saved with `m` on M (`5e6f70`). A later Girokonto statement then carries a correction record, which raises a `cash_correction` hold on the source (`0005:874-885`). A hold applies "also on rows approved before it was raised" (`0005:600-602`).
  - 0005 gives the hold no new revision. The `shown` sets and gate results are unchanged, there is no settlement evidence, and no hold rule is worded as "never pre-marked". So every R4 condition holds and `review-file` MUST write `m`. The file saved unchanged then records a fresh approval over the hold, without the user typing anything.
  - `resolve` would still refuse the row while the hold stands, so no wrong booking follows. But the brief's invariant ("always a fresh typed act") is broken, in the same way as last round's candidate-set finding.
  - Fix: add "no hold covers the row's source, and its trade recognition is unchanged since that approval", with a case. Otherwise, say in question 33 why these two are left out.

- NEEDS-HUMAN [impl] — **L4 misses the row's own entry once its `autobook-id` is gone, and its `applied_entry` branch can never help** (`v1.md:856-872`; C196, `v1.md:2503`). L4 finds a create's own entry by `autobook-id`, "or that its `applied_entry` names". For a created row `applied_entry` *is* the proposal ID, and it is "set only after read-back and assertions pass" (`0005:2700-2701`). A create left `unverified` by an interrupted apply has not passed them, so the field is unset there, and if set it would name the same ID.
  - Failing case: C196's `7d9f1b`, but the user's edit to −5,90 EUR also drops the `autobook-id`. The entry is still in the settlement screen, so it is listed as kind `e`. Neither branch matches, so `u` is accepted and the row's own write is recorded as "unrelated".
  - That contradicts L4's stated reason (the entry "stays the row's until `resolve` or an `x`") and `0005:1482-1486`: the hold "follows the write … not just its ID: an edit, a removed `autobook-id` or a lost identity never releases it".
  - C196 keeps the ID on purpose ("its `autobook-id` kept"), so no case shows the gap. Either state the outcome for an entry that can no longer be identified, as G1 does, or refuse `u` there, and add the case.

- NEEDS-HUMAN [impl] — **The last pre-mark condition does not say which rules it means, so two conforming renderers can differ** (`v1.md:1096-1101`). It bars `m` wherever §7, §8.1, §12, §18.1 or §18.3 "say is never pre-marked", and gives one example, a multi-currency source.
  - Those rules are mostly about `a`. §12 says that everything not passed by the gates "is `?`" (`0005:3037-3038`), which read literally bars `5e6f70` too, since its two candidates queue it. C187 (`v1.md:2494`) nevertheless requires its `m`.
  - §18.3 says that an "FX row is never pre-marked `a`" (`0005:3886-3888`), while question 33 (`v1.md:2775`) says each of these rules bars the `m` as well.
  - Undecided input: an `unverified` row with C224's shape, that is a single-currency, non-settlement account, offer `fx_confirmation`, and an approved `chosen` match on the two-currency entry. Is that a §18.3 "FX row" (no `m`) or a §7 FX confirmation, for which §7 has no never-pre-mark rule (`m`)? The same question arises for an FX-held `no_create` row. No case covers either.
  - Fix: list the barred row kinds and add one FX case.

- NEEDS-HUMAN [human] — **The new `m` departs from the letter of binding resolution 1, and reaches few rows** (`v1.md:1088-1095`; question 33, `v1.md:2775`). The brief requires that "the settlement screen, run for this review, holds no entry" and that "no set recorded is not an empty set". The patch treats an account with no settlement screen as having no evidence, although R3 says such a screen leaves "**no set**".
  - The patch discloses this, and the literal reading would also bar the brief's own U2 pre-mark. But this changes a ratified resolution, so it needs explicit acceptance.
  - What is left is narrow. No row of a multi-currency account is marked, and none of a settlement account whose own hand-written match is its evidence (C187, C193). Question 33 itself says that pre-marking no `unverified` row "would lose nothing".
  - Decide whether to keep the `m`, or take the brief's "cheaper cut" (unmarked path only). The cut would also remove the first and third findings above.

## The evidence

- NEEDS-HUMAN [human] — **The green gates say nothing about whether these rules are right, and the canonical harness checks remain unconfirmed here.** `gate-logs/C4-verify.log` is UNVERIFIABLE (docs only). `gate-logs/C4-ci.log` covers links, typos and existing code, not `v1.md` semantics. The scripts for (T), (K), (R) and (8) are not among my inputs and no gate row runs them, so confirm their output on the harness (toolchain unavailable; verdict provisional). What I could reproduce agrees with the brief:
  - (P): the deferral grep goes from 4 on BASE to 0; the second and third commands print 3 and 0.
  - (D): 0 on BASE, 14 now. No withdrawn case ID has come back.
  - My own parse of the decide table finds the same 34 rows with identical *Outcome* cells. Only *Cases* gained IDs. That supports (R); it does not replace the script.
  - Apart from the 14 new cases, only C13, C45, C46 and C177 changed, as the brief allows.
  - Every `0005` section anchor resolves, and every reference link has a definition.

## Attempted, could not refute

- **C193/U3** (`v1.md:2500`): a hand-written matched entry is its own row's settlement evidence. The own-write exemption covers only **created** entries (`0005:3690-3702`), so last round's objection no longer applies.
- **C196** no longer relies on an unedited own write counting as evidence; the edited entry "counts like any entry".
- **C210 and C199** (`v1.md:2512`): adding, editing, deleting or copying a candidate after the approval removes the `m`, so last round's candidate-set hole is closed.
- **C191, C192 and C194**: each file decodes one way only under R3, R4 and R5, and the judgement moves or stays as R5 says.
- **Other E4 rows interfering with U3 and U4**: `3b5d7f` is on `Aktiva:Zweitbroker:Verrechnung`, not `Aktiva:Broker:Verrechnung`, so T is rightly absent under `9a0b1c`.

<!-- pdca:leaf-complete -->
