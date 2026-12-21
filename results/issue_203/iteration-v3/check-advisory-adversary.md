# Adversarial review: issue 203, R4 decide table (docs-only)

**Evidence re-run (the brief's red→green, harness scripts run read-only against `main`'s and the patched `v1.md`):**

| Check | `main` (`git show HEAD:…/v1.md`) | patched |
|---|---|---|
| (T) `check-decision-table.py` | exit 1, "found 0" | exit 0: 46 rows, 3360 cells, 0 uncovered, 0 with more than one outcome |
| (I) `check-table-ownership.py --interim …` | exit 1 | exit 0: 1568 interim cells, 0 problems |
| (K) `check-pinned-cells.py` | exit 1 | exit 0: 7 pins, 0 failing |
| (P) `grep -c "#199\|i199"` | 8 | 0; `#204` 3, `#205` 5 |
| (8) `check-0005-anchors.py` | – | 12 fragments, 0 unresolved |

- `gate-logs/C4-ci.log` shows `nox -s gate` green, `docs` included. C4-verify exits 77 (UNVERIFIABLE) because the patch is docs-only, which the brief expects.
- The deterministic proof holds. It is still only structural: the partition, the interim ownership and the 7 pinned cells. About two thirds of the cells are judged by nobody but the reviewer and the human.
- I tried to break the following and could not:
  - the 7 pins;
  - K1 (stage 1 aborts `a`/`s`/`u` under offer `orphan`);
  - G2 counting a restored rebind claim (C139);
  - G2 leaving the one-candidate check to `apply` (C124);
  - the iteration-1 version-gate fix (`v1.md:669-674` now leaves it open);
  - the `held_match` fix for ordinary matched rows (C116/C117).
- The findings below are what is left.

## Findings

- NEEDS-HUMAN [impl] — The patch leaves R5's "`u` … MUST abort: always on an orphaned row" (`docs/design/specs/review-file/v1.md:854-855`, unamended and citing R4) without enforcement for `applied` and `unverified` rows.
  - G4's second bullet covers only "a `pending` or `approved` row whose claim is orphaned at `decide`" (`v1.md:831-835`).
  - `v1.md:837-838` and the interim Open question (`v1.md:1606-1607`: "G4 does not reach these rows, so R5's refusal of `u` … is decided with them too") hand these rows to the interim rows. The interim `applied`/`unverified` `keep` rows (`v1.md:778`, `v1.md:780`) say `no-op`.
  - **Failing case:** a row with settlement evidence (offer `full`) is reviewed while `pending`. Another file confirms and applies it. The user then edits its matched entry P, which makes an applied orphan (§8.2). The first review is still current, and is saved with `?` on the row and `u` on a settlement-evidence line.
  - By R5 that is exit 5. By R4 it is an interim no-op, with R5's judgement recorded under `unrelated`. Two normative sentences give two outcomes.
  - This breaks the brief's (I): "Where an unamended #198 rule states an outcome for such a cell, the interim row carries that outcome and cites it".
  - Fix: extend G4's `u`-on-orphan bullet to every status, or have the interim rows carry R5's exit 5 for a listed row with `u` whose claim is orphaned.
- NEEDS-HUMAN [human] — The patch fixes an order that 0005 leaves open. Precedence step 1, the stale-review refusal (exit 3), comes before step 2, the parse (exit 5) (`v1.md:658-660`), and "no later step runs" makes that order normative.
  - 0005 does not order these two for `decide`. For `apply` it describes the "current review" refusal after "only then parses the review file" (`docs/design/proposals/draft/0005-beancount-ledger.md:1631-1645`).
  - This is the same textual ground on which the patch itself calls the version gate's place open (`v1.md:669-674`). One of the stale-review conditions, "a row that is not in that review at all" (`0005:1645`), cannot even be judged without reading the file's row IDs.
  - The new Open question (`v1.md:1610-1619`) lists the stale-review refusal only as something the version gate falls "among". It does not say that step 1 against step 2 is itself unfixed.
  - **Failing case:** a file listing a row whose revision changed (exit 3), plus an unknown status character on another line (exit 5). A conformance test from R4 pins exit 3; 0005 does not decide it.
  - The brief binds steps 1–5 to the parent brief but also says "Where 0005 leaves an order open, add an Open question". The human must pick which clause wins.
- NEEDS-HUMAN [human] — G4 is a third file-level rule that the brief does not list.
  - The brief's scope and (O) allow only "the file-level rules G2 and G3" as step-4 overrides. The patch adds G4 (`v1.md:663-664`, `v1.md:822-835`).
  - G4's first bullet, the evidence-only review of a row decided since, turns into exit 5 a file whose `?`/`x` 0005 does not refuse. That is a spec-level choice, and Open question 27 (`v1.md:1582-1585`) admits it.
  - G4 was added to answer earlier C5 findings, and it is defensible. But it widens the brief's enumerated rule set and the set of files `decide` refuses, so the human should accept it knowingly.
- NEEDS-HUMAN [human] — R4 changes what a 0005 staging column holds.
  - `v1.md:733-734` makes it normative that "`human_correction` keeps the former `matched_entry` and `match_source`". C139's expected outcome depends on it ("`match_source` `chosen` back from `human_correction`", `v1.md:1422`).
  - 0005 defines `human_correction` as one column holding "the old value" of `matched_entry` (`0005:1454`, schema `0005:2525`). Its `match_source` comment says that withdrawing a `chosen` match "restores no orphan" (`0005:2514`).
  - Open question 25 (`v1.md:1569-1576`) flags the choice "to confirm". Its first sentence also restates the outcome of table row `v1.md:755` (the typed-over `a` on a `skipped`/`rejected` row). That is a small breach of (O)'s "no added sentence states an outcome the table covers".
  - Widening a staging column's meaning belongs in 0005 and the architecture doc (AGENTS.md *Docs currency*), not only in a review-file spec. The human should decide whether to accept it here or route it to a 0005 amendment.
- No refutation of the deterministic evidence. Every claimed red→green reproduces, as shown above, and no gate failure is due to the environment.
<!-- pdca:leaf-complete -->
