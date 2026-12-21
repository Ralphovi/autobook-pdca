# Adversarial review: issue_210 (docs: decide every `unverified` cell, G1, E4)

Lens: try to refute the red→green evidence and the fix. Only one file changed, `docs/design/specs/review-file/v1.md`. Line numbers below are from the patched target at `$PDCA_TARGET`.

## Evidence

- NEEDS-HUMAN [human] — The binding checks are not part of the gate evidence. Re-run them before sign-off. The brief makes (T) `check-decision-table.py`, (R) `check-table-ownership.py --diff`, (K) `check-pinned-cells.py` and (8) `check-0005-anchors.py` the binding checks. None of them is a row in `check-gates.json`. Their only record is the builder's paste into `build-notes.md`, which I am not given. The scripts (`results/issue_199/…`, `results/issue_203/…`, `results/issue_198/…`) are not in this sandbox, so I could not reproduce the red on BASE (448 problems, five of nine pins failing) or the green. C4-verify is `unverifiable` (`gate-logs/C4-verify.log`, exit 77, no test shipped). `nox -s gate`/`docs` is green (`gate-logs/C4-ci.log`: 179 links, 0 broken), but it only checks links and the ADR index, not table ownership or pins. This is a missing toolchain, not a refutation, so this verdict is provisional. A sign-off that relies on (R)/(K) is relying on the builder's own report.
  - What I could reproduce:
    - the (P) grep prints `0`;
    - `#211` appears only at `v1.md:1024`, `:1486`, `:1676` (C13) and the link definition `:2237`;
    - `git diff --stat` touches only `v1.md`, so the README is byte-identical;
    - the "never booked again" clause is gone (on BASE it was in the interim row at `:844`, not at the brief's `:775`, but it was found by text as the brief allows);
    - `[s182]` resolves to `0005:3402` (`#### 18.2 S2: the units side`).

## The fix

- NEEDS-HUMAN [impl] — The unverified rebind at `v1.md:857` (C181, `v1.md:1844`) moves the claim off the orphaned entry X' through a staging-only `decide`, and says nothing about X''s hard hold or the account's pause. 0005 `:1390-1398` says an entry claimed by an `unverified` row is a **hard hold**. "No approval over shown candidates … overrides it, until its conflict is resolved", and "an edit … never releases it".
  - After C181, `1c3e5a` claims Y. X' is only in `human_correction`, so G2 (`:941`ff., "a claim it releases is free") treats it as unclaimed.
  - **Concrete failing case:** after C181, a new −30,00 EUR line on `Aktiva:Bank:Waehrungskonto` whose create screen X' enters. 0005 requires it to queue on X''s hard hold, but the spec no longer names any `unverified` claim on X'.
  - The pause has the same gap. For an `approved` rebind it lasts "until a rebind passes apply or the row is rejected" (0005 `:1672-1673`). An `unverified` rebind never enters the write batch, so it never passes apply. C182's cell (`:851`) says "the pause stay[s]", but C181's cell, the one that creates the state, doesn't say how long the pause or the hold on X' lasts.
  - Fix: say in `:857` that the pause, and the hold on the former entry, last until `resolve` validates the row or it is rejected. Otherwise, justify releasing the hold.
- NEEDS-HUMAN [impl] — G1 (`v1.md:928-940`) doesn't say when "every unresolved row that `resolve` would decide together with it" is decided. G2 says it judges "under the writer lock … in the loaded ledger" (`:942-945`); G1 doesn't. No case covers a group that has changed since the review.
  - **Concrete case:** after U1 is written, the user edits the entry `2d4f6a` wrote to −64,40 EUR. Now only `0b1c2d`'s entry still enters `2d4f6a`'s screen: a one-way hold, not "rows that hold each other". U1 is then saved with `x` on `0b1c2d`.
  - The spec doesn't decide whether `2d4f6a` is rejected (exit 0 with both rows `rejected`, or only `0b1c2d`).
  - G1 also rejects "a row its review does not list" (`:933-934`), but nothing requires `decide` to report the rows G1 rejected that the file didn't mark `x`. Compare R4's "`decide` reports that the `?` … did not clear its match" (`:813`). The user can't see from the file which rows the `x` took.
  - Fix: add "under the writer lock, on the loaded ledger", a report line, and a case. Leave `resolve`'s grouping itself to 0005.
- NEEDS-HUMAN [impl] — C45's second half (`v1.md:1708`, "a reapproval … of the confirm of T") and C179 rely on a `held_match` that E4 (`:1456-1490`) never states.
  - Stage 1 decodes `a` as `confirm` only "where the row's `held_match` is `search`" (`:734-735`). Otherwise it is a `create` with Same `no`, which `:853` makes exit 5. So whether C45 accepts or refuses depends on `3b5d7f`'s `held_match` naming T's line with `search`.
  - That follows from R1's general rule (`:365-368`: MUST record `held_match` for every `search` match that a line stands for alone). But E4 doesn't cite it, while C13 states its row's `held_match` explicitly (`:1676`).
  - The brief says #210 "records no `held_match` claim for U1's rows", and what `review-file` records for an `unverified` row is #211's, so a reader can't tell whether C45 is safe from #211.
  - Fix: one clause in E4: "`3b5d7f`'s `held_match` names T's line with `search` (R1)", as C116 does for `b8d1c4`. If #211 is meant to own that too, C45's second half belongs to #211.
- Note, not a NEEDS-HUMAN item: the new Open question is numbered **33** (`v1.md:2161`, cited at `:854`). The brief calls it "v4's question 34" and lists "question 33" as #211's. Taking the next free number, as this patch does, is what the brief's scope list says. But #211's inputs use v4's numbering, and in that numbering "question 33" is a different question. #211's builder should renumber.

## Refutation attempts that failed

- **Table coverage.** I listed every `Status=unverified` cell: decision × Orphaned × Offer × Same × Edited, against the 18 new rows at `v1.md:844-861`. Every reachable cell has exactly one outcome. No reachable cell is missing, and no two rows overlap.
  - The `none`/Orphaned `yes` cells are either `unreachable` (`:856`) or absorbed by `any`, the same way the existing `pending`/`approved` rows handle them.
- **Brief's (S3) cells.** All present with the outcomes the brief rules:
  - K4: reapproval with Same `yes`; orphaned under Offer `other` → exit 5; `reject` → G1; `skip` → `no-op`; `keep`/`omitted` cites §10.3 only; create + `m` → exit 5 with question 33.
  - (e): only `x` goes with an edit (`:848`).
  - G1 F1/F2: C47 and C48.
  - The C141 analogue: C171.
- **Widened *Edited* vs the unchanged R3.** R3's "recorded as usual" (`:681`) sits in a rule that "does not apply to an `unverified` … row" (`:676-678`), so the two don't contradict each other.
- **C46 variant.** Leaving the row out is grounded in 0005 `:1195-1197` (the `open` directive of an unimported destination changed → left out and reported).
- **Invariant.** No new `unverified` cell sends anything to the write batch, and every recording cell says "nothing written to the ledger" or keeps the row `unverified`.
- **Fixtures.** The fixture is synthetic: the ULID is valid Crockford base32, the candidate IDs have consistent widths, and the merchant names are fictitious.
- **Rubric surfaces** (ledger writes, idempotency, double-booking, boundary, privacy): no new violation. `x` leaves the entry "as the user's" with nothing written, as 0005 `:2231-2233` says.

<!-- pdca:leaf-complete -->
