# Adversarial review — issue #204 (review-file: applied rows, the applied-orphan repair, pre-marking on re-review)

Scope: `patch.diff` against `$PDCA_TARGET/docs/design/specs/review-file/v1.md`. BASE is `v1.md` at the target's HEAD (`73656a9`, the pre-fix base that folds in #203). I re-ran the brief's checkers read-only from the harness `results/` tree.

## The evidence (red → green): reproduced, and it is not a tautology

- `check-gates.json` does not carry the brief's binding proof. Its only gating rows are `nox -s gate` (pass) and C4-verify (`unverifiable`, docs-only). (T), (R) and (K) do not appear there, so I re-ran them myself:
  - **Precondition:** `--interim BASE --own Status=unverified,applied --own Match=repaired` exits 0, so #203 is folded in.
  - **(R) red:** `--diff BASE BASE` exits 1, with 1,099 "owned cell still interim" lines. On the old table these point at `v1.md:789-791`.
  - **(R) green:** `--diff BASE PATCHED` exits 0, reporting "1120 owned (1120 changed), 0 problems".
  - **(K) red:** on BASE it exits 1 with 7 of 12 pins failing.
  - **(K) green:** on the patched tree all 12 pins pass, exit 0.
  - **(T):** exits 0 on the patched tree: 60 rows, 3360 cells, none uncovered or with two outcomes.
  - **(8):** exits 0 (13 fragments, 0 unresolved).
  - **(P):** `grep -c "#199\|i199\|#204\|i204"` prints 0 (17 on BASE). Every reference-style link in `v1.md` has a definition.
- The checkers parse the real table at `v1.md:750-811`, not a copy of it, and the (K) pins name specific outcome kinds. A blanket `exit 5` or `no-op` could not pass all twelve. I found no way for the proof to pass for the wrong reason.
- (R) has teeth outside the owned cells. As a probe, I deleted the carried-over clause "and an `applied` row is never booked again" from the `unverified` row at `v1.md:785`. (R) then exits 1 ("was … / now …"). So the two earlier sign-offs asked to drop that clause, and (R) forbids it. The builder kept it word for word and explains why at `v1.md:1832-1838`. That is the right call under (R), and I do not count it as a refutation.

## The fix: refutation attempts

- **Attempted and failed:**
  - **K3 retry and withdrawal** (`v1.md:789-794`). The rows are mutually exclusive. They match §8.2's "a no-op and the rest of the file is processed" and §18.1's "changes only through `autobook undo` (except §8.2's orphan repair)" (`0005-beancount-ledger.md:3354-3355`).
  - **(a)** (`v1.md:793`, C150). Correct.
  - **Point 7's rebind and reject** (`v1.md:795-796`). Correct.
  - **Re-rebind keeping `human_correction` whole** (`v1.md:810`). Correct.
  - **v5 decision 7** (`v1.md:802-803`). Correct.
  - **`applied`/Offer `orphan`/`match`/Same `yes` → no-op** (`v1.md:791`) against `approved`'s exit 5 at `v1.md:773`. This asymmetry is safe: the no-op records nothing, and the orphan stays (C163).

- NEEDS-HUMAN [human] — The patch does not fully restore the brief's invariant: "A re-review of a decided row, saved unchanged, never withdraws or changes what was decided". It restores it only for a `chosen` or `rebound` match that stands alone on its line. Two cases break it:
  - **Rows decided with `a`.** `v1.md:1613-1616` (question 12) states that an `approved` create or confirm not pre-marked by §12 is written `?`. Saved unchanged, the row is withdrawn to `pending` by `v1.md:754`.
  - **Identical copies (R2).** Where an identical copy has joined the entry, `review-file` writes no `m` (`v1.md:870-873`). Saved unchanged, the row decodes as `keep`. C32 (`v1.md:1430`) shows this for a `chosen` match: `pending`, with Q released.
  - **Concrete case with no conformance case:** a `repaired` row with a copy of Q′.
    1. After C153, the user adds an identical copy of Q′.
    2. The next review shows Q′×2 on one line, `-`, `held_match` `null`.
    3. Saved unchanged, the row decodes as `keep` with Orphaned `no`. Row `v1.md:802` silently withdraws the repair: the row is `applied` again, Q's orphaned claim is restored, and the account is paused again.
    4. `m` on a line with a count aborts (question 9), so the user cannot keep the repair from any review while the copy exists.
  - All of this follows 0005 §10.3's implicit withdrawal, and the brief itself asks for "nothing pre-marked where no line stands for that entry alone". The overclaim is in the brief's invariant, not in the table.
  - **For the human:** either accept that an unchanged save withdraws in the R2 case, and add the `repaired`+R2 case so it is visible in *Conformance*, or ask for a refusal or keep-and-report outcome like question 28's. Changing the outcome is a design decision, not a builder fix.

- The patch changes the BASE case C138 (`v1.md:1448`; the setup becomes "its `m` on R pre-marked … with that `m` cleared"). Read literally, brief (C) forbids this: "every case on BASE except C14 … unchanged except by (A)". The edit is a consequence of A3/point 5: under the new pre-marking rule, the old setup ("`held_match` `null`" for an `approved` `rebound` row) can no longer occur. C138's outcome (exit 5) is unchanged. I raise it for completeness. It is not a defect.

## The verdict: where a confirming reviewer might rationalize

- `check-gates.json` reports `"overall": "pass"`, but none of its gating rows checks the brief's success criterion. `nox -s gate` only proves the Markdown lints and the links resolve. If someone reads that as "(R)/(K)/(T) green", the reasoning is unsupported by `check-gates.json` itself. My independent re-run above confirms they are green, so the verdict holds, but on that re-run, not on the gate file.
- (O), "no added sentence states an outcome the table covers", is only partly respected. Question 12 (`v1.md:1616-1627`), question 30 (`v1.md:1783-1786`) and the pre-marking paragraph (`v1.md:878-881`, "they drop no claim") restate outcomes the table owns, for example "the file is refused". I checked each against rows 754-756 and 802-803, and they agree today. That makes them a drift risk, not a present contradiction, so I raise no finding.

Bottom line: I tried to refute the evidence (red→green, tautology, parallel copy), the K3 / point 7 / v5-decision-7 cells, the `applied`-row asymmetries and the link and grep criteria, and could not. The one substantive gap is the R2 identical-copy withdrawal on unchanged save, including the untested `repaired` case. That is a decision for the human. Everything else holds.

<!-- pdca:leaf-complete -->
