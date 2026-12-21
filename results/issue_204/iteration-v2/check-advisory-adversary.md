# Adversarial review — issue #204 (review-file: applied rows, the applied-orphan repair, pre-marking)

## The evidence: I re-ran it, and it holds

I ran the brief's binding checkers myself against `target/docs/design/specs/review-file/v1.md`. BASE is that file at `HEAD` (the folded #203 tree).

- **(T)** `check-decision-table.py`: 60 rows, 3360 cells, 0 uncovered, 0 with more than one outcome.
- **(R)** `--diff BASE PATCHED --own Status=applied --own Match=repaired`: 1120 owned cells, all changed, 0 problems.
  - Red side: `--diff BASE BASE` lists more than 1000 "owned cell still interim" problems.
  - Precondition (I) on BASE: 0 problems.
- **(K)** `check-pinned-cells.py`: 12/12 pins pass on the patched tree, and 7/12 fail on BASE. So the red→green is real.
  - The pins run against the production table, not a copy of it.
- **(8)** anchors: 13 fragments, 0 unresolved.
- **(P)** `grep -c "#199\|i199\|#204\|i204"` prints 0. `[i204]` is gone.
- **(6)** `gate-logs/C4-ci.log` shows `nox -s gate` green, including `docs` (0 broken links).
- **C4-verify** is UNVERIFIABLE (exit 77). That is legitimate: the patch is docs only. It is not a refutation.

I could not refute the deterministic evidence.

## Table cells: refutation attempts that failed

I walked every case below through the patched table and each landed on the row the brief requires:

- C14, C150–C163, C169
- the K3 retry and withdrawal cells
- (a)
- point 7's rebind and reject
- v5 decision 7 with the claim orphaned and not orphaned
- the `repaired` unreachable rows

I also tried these scenarios, and found no input that gives a wrong outcome against 0005 §8.2/§10.3/§18.1:

- a stale pre-marked review saved after the row was withdrawn, rejected or re-confirmed in another review (`v1.md:766`, `:767`, `:770`, G3 at `:852-858`);
- `a` after clearing a pre-marked `m` (stage 1 at `v1.md:690`, row `:757`/`:769`);
- C163's retry against an edited Q′ (`v1.md:791`).

## Findings

- NEEDS-HUMAN [impl] — The new rule contradicts the unamended text of E6 and of 0005 §7. `v1.md:1323-1324` (E6) still says "No line of such an account is matched automatically or pre-marked ([§7])". 0005 §7 (`0005-beancount-ledger.md:1252-1253`) says the same: "no line is pre-marked" on a multi-currency source. Yet F7 (`v1.md:1372-1376`, C24) pre-marks `m` on `c9e2d5`, a line of `Aktiva:Bank:Waehrungskonto`, a few lines further down that same example. The Scope row (`v1.md:52`) narrows 0005 §12's "pre-marking" to `a`. Question 12 (`v1.md:1599-1618`) justifies re-writing `m` from §8.2 only, and never addresses §7's multi-currency prohibition. An implementer of #32 who reads §7 can refuse to write C24's `m`. Fix: qualify E6's sentence ("…pre-marked `a`…"), and in question 12 state that §7's "no line is pre-marked" is read as `a` only, so re-writing a recorded `m` is not pre-marking in §7's sense.
- NEEDS-HUMAN [impl] — The pause comment's granularity is ambiguous on a multi-currency source. The new rule (`v1.md:884-890`) puts the comment above "each listed row of that account". E6 says the orphan on Q pauses matching "in `Aktiva:Bank:Waehrungskonto` in EUR" (`v1.md:1354`), i.e. per account and currency. 0005 §8.2 (`:1423`) says "that whole source account". Concrete case: F3 also listing a GBP line of `Waehrungskonto`. Under R4's rule it gets the comment; under E6 its matching is not paused. No case pins this (C164–C167 use EUR rows only). Either state the granularity in the rule and make E6 agree, or add a GBP-row case to C167.
- NEEDS-HUMAN [human] — An R5 amendment falls outside the brief's permitted list. The brief's (C) says R5 is unchanged except by (A). A3 permits only "no `u` under a pre-marked row, and `-` on every other line" (`v1.md:950-952` here). The patch also changes R5's replacement semantics (`v1.md:964-970`): under a review whose `held_match` is `chosen`/`rebound`, a `-` no longer ends coverage, even after the user clears the `m`. The user must then wait for a review that does not pre-mark the row (C34). The change is defensible, because without it pre-marking would silently erase judgements, and it answers iteration 1's finding. But it is a behavioural change to R5 that (A) does not list, and (R)/(K) cannot see it. The human should accept it as an amendment or move it to #205/a follow-up.
- NEEDS-HUMAN [human] — Iteration 1's finding on `v1.md:785` cannot be fixed under the brief's own gate. The carry-forward asked Do to drop "…and an `applied` row is never booked again" from the now `unverified`-only row (still present at `v1.md:785`). I applied exactly that edit to a scratch copy and re-ran (R): **128 problems** ("cell outside this child changed", `unverified` cells). The binding checker compares outcome text, so Do correctly left the clause. This is not a builder defect. Route it to #205, which owns those cells, or let the human waive (R) for a wording-only change.
- Over-covered cells, not a refutation: `v1.md:790-791` give `no-op` to `applied`/`none` with `confirm`/`match` and Same `yes`. By the Same definition (`v1.md:719-722`) those cells are unreachable: a `none` row has no `matched_entry` or `search` match to be "the same". They should read `unreachable — …`. The (T) and (K) checkers accept them as written, and no input reaches them, so this is a conformance nit only.

## Where the reviewer could have rationalized

- "Docs only, so C4-verify UNVERIFIABLE" is warranted. The deterministic proof is (R)/(K), and both reproduce.
- The claim that all carry-forward items were addressed is only partly true. Items 1–3 are addressed: question 12 is qualified (`v1.md:1607-1611`), C160 now has "F9 saved as written → exit 5" (`v1.md:1549`), and C34 was added. Item 4 (`v1.md:785`) is not, and cannot be under (R); see above.

<!-- pdca:leaf-complete -->
