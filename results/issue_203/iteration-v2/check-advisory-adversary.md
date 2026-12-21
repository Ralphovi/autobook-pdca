# Adversarial review: issue_203 (R4 decide table), round 2

Scope: `patch.diff` against `$PDCA_TARGET/docs/design/specs/review-file/v1.md` and 0005. The harness checkers (T)/(I)/(K) are not in this sandbox, so I re-derived them myself with my own stdlib enumerator (`enum.py` in cwd). It parses the one decide table and expands the 6×5×2×2×7×2×2 axes.

## Evidence: attempted to refute, could not

- `v1.md:741-788`: the patched tree has exactly one table with **3 360 cells**. Every cell matches exactly one row: no gap, no overlap, no out-of-axis value. On `main` (`git show HEAD:…`) there is no table, and `grep -c "#199\|i199"` prints 8. On the patched tree it prints 0, and `#204`/`#205` print 3 and 5. The red→green for (T), (P) and the "found 0" side of (I)/(K) holds.
- `v1.md:741-788`: I checked all **seven pins** of (K) against the expanded cells, and every pinned cell's outcome starts with the pinned kind. The v6 failure (finding (a): a `chosen` match recorded after its orphan had gone) is now `exit 5` at `v1.md:761`. Interim ownership also holds. Only rows with Status `unverified`/`applied` or Match `repaired` (`v1.md:777-781`) say `interim`. `keep`/`omitted` → `no-op — interim`, other decisions → `exit 5 — interim`, `repaired` → `unreachable — interim`.
- `v1.md:653-674`: the round-1 carry-forward about the version gate is fixed. The gate is out of step 0, and its position is now stated as open, which matches the Open question at `v1.md:1599-1607`. The C140 last branch (a different candidate under a rebound row) is now exit 5 at `v1.md:764`.

## Refutations

- NEEDS-HUMAN [impl] — `v1.md:799-803` (G2, the new "only candidate" clause for a `confirm`) and `v1.md:1391` (C124, second variant) contradict the brief's K2. They also hit the rubric's *Failure granularity* class: "a per-row problem that halts the batch".
  - **What the brief says.** K2: a `confirm` on a row whose claim was released "is recorded if the claim is free and the entry still passes, else exit 5".
  - **The failing case.** In C124's second variant, P's claim is free, P resolves once, and P still passes the predicate. K2 therefore says "record". The patch's G2 instead turns the whole file into exit 5, because the search now also finds P2.
  - **What 0005 does.** 0005 puts the one-candidate condition at apply step 3 (`0005-beancount-ledger.md:1735-1737`), and there "a row that fails is queued" (`0005-beancount-ledger.md:1828`). That is a per-row result.
  - **Wider reach.** G2 runs on *every* `confirm`, not only K2's released-claim rows. A1 now makes every ordinary matched row's pre-marked `a` a confirm. So a review saved as written exits 5 with nothing recorded for any row once the user books one new unclaimed entry of the same amount in any matched row's window. Example: F1 as written while `b8d1c4` is still `pending`, after P2 is booked. `c9e2d5`/`d3f1a8` are lost too, where 0005 would queue `b8d1c4` alone.
  - **Fix.** Keep G2's exit 5 for the claim, predicate and live-resolution checks that K2/G2 require. State that the one-candidate condition for a `confirm` is left to apply step 3's per-row queue. Correct C124's second variant to "accepted, and `apply` queues `b8d1c4`".
- NEEDS-HUMAN [human] — `v1.md:815-820` (G4) is a third file-level rule. The brief's scope names only "the file-level rules G2 and G3", and (O) allows overrides only by step-4 file-level rules.
  - G4 was added to answer the round-1 C5 finding (R5's evidence-only `?` against a row since approved). It is a defensible answer, but it is a new refusal that the brief did not authorise.
  - The human should accept G4 or pick another reconciliation. One alternative: leave that case to Open question 27 alone and treat an evidence-only row that is no longer `rejected` as `keep`.
- NEEDS-HUMAN [impl] — G4 (`v1.md:815-818`) contradicts the interim statement at `v1.md:1585-1587`: "of these, only `?` and leaving the row out are accepted". It also overrides the interim `applied` `keep` row (`v1.md:779`, `no-op — interim`).
  - **The failing case.** Follow C149's path, so `c9e2d5` is `approved` with a chosen match on Q. Then `apply` marks it `applied`. F4 (still current, offer `evidence_only`) is then saved as written (`?`).
  - The table says no-op, and the Open question says accepted. G4 ("the row is not `rejected` at `decide`") makes it exit 5.
  - Either restrict G4 to `pending`/`approved`/`skipped` rows, or name G4 as the exception in the interim Open question. Otherwise #204/#205 inherit an unstated override of their cells.

Attempted and not refuted:
- `pending`-`rebound` unreachability: a rejected or skipped rebound row typed over is cleared, at `v1.md:754`.
- The `skipped`/`rejected`-`rebound` `match` `Same=yes` path at `v1.md:759`, against §8.2's "same rebind seen again".
- (c)'s `reject`/`keep`/`match`/other cells.
- G3's reach: C127, C128 and C129 are consistent with `v1.md:808-814`.
- Stage 1's `orphan` abort of `a`/`s` against the unreachable rows at `v1.md:785-788`.

Each of these held.

<!-- pdca:leaf-complete -->
