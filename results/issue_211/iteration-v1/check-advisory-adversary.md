# Adversarial review — issue #211 (`unverified` rows: pre-mark, `held_match`, fresh reapproval)

All line numbers are in `docs/design/specs/review-file/v1.md` at `$PDCA_TARGET` (the patched tree). BASE is the target's `HEAD`.

## The evidence: I tried to refute it and could not

- I re-ran every mechanical check the brief names against BASE (`HEAD`) and the patched tree, and all of them hold:
  - (T) `check-decision-table.py` gives 76 rows, 3360 cells, 0 uncovered, 0 with more than one outcome.
  - (R) `check-table-ownership.py --diff BASE PATCHED` reports 0 problems both with `--own Status=unverified` and with `--own Status=pending`. So no *Outcome* moved.
  - (K) `check-pinned-cells.py` reports 9 pins, 0 failing.
  - (8) `check-0005-anchors.py` reports 14 fragments, 0 unresolved.
  - (P) The grep goes from 4 hits on BASE to 0 on the patched tree. That is the only mechanical red→green, and it is real.
- The table diff only adds case IDs to the *Cases* column; no *Outcome* text changes. C4-verify being UNVERIFIABLE is by design (docs only) and is not a refutation. The C4-ci log shows `nox -s gate` green, `docs` included.
- So the mechanical proof says only that the deferrals are gone and no outcome moved. Everything below is about the new prose, which the brief puts under *Left to judgement*.

## Refutations of the new prose

- NEEDS-HUMAN [impl] — v1.md:1142-1144 contradicts R3 *Empty is not none* (v1.md:687-693). The new pre-mark clause needs "its settlement evidence set is empty: the settlement screen, run for this review, holds no entry for it".
  - **Failing case.** E4's `5e6f70` is a line of `Aktiva:Bank:Girokonto`, which is "not a settlement account" (v1.md:1614-1615). No settlement screen applies to it, so R3 gives it **no set**, not an **empty set** (v1.md:692-693).
  - Read literally, the clause therefore fails for every row of an account that is not a settlement account. That contradicts U2's pre-marked `m` (v1.md:1668) and the outcomes of C187, C190 and C197.
  - Open question 33 (v1.md:2358) words the same rule differently ("has no settlement evidence").
  - **Fix:** "it has no settlement evidence: no settlement screen applies to it, or the one run for this review holds no entry".

- NEEDS-HUMAN [impl] — v1.md:1160-1164 adds a MUST that cannot always be met: "Unless the row's claim is orphaned or R2 shows the recorded entry on one line with an identical one … it MUST still record the line of the match in `held_match`". It assumes some line of kind `m` stands for the recorded entry alone.
  - **Failing case.** An `unverified` `chosen` row whose `matched_entry` is an entry Autobook created (identity = its `autobook-id`). The user then edits that entry's amount.
  - The claim is not orphaned, because the `autobook-id` still resolves (G2's own case, v1.md:1006-1008, C136).
  - The entry no longer passes the match predicate. So it is not of kind `m`: it is shown as `e` in a settlement screen, or not at all.
  - Neither exception applies, and no line exists. The MUST cannot be met, and the first `u`-abort bullet (v1.md:1183) has no line to act on.
  - The base `approved` paragraph (v1.md:1075-1077) has the same gap. This paragraph is new text, though, and needs a fallback (`held_match` `null`, as for an orphan).

- NEEDS-HUMAN [impl] — v1.md:1272-1277 and v1.md:1307-1311 disagree with the base replacement rule (v1.md:1287-1297) for the shared-line case, where `held_match` is `null`.
  - **Failing case.** In C191's C192-variant (v1.md:2030), U1 is saved with `u` typed on N's line. That `u` is legal: N is in the settlement evidence and is not the held line, the shared line or the row's own entry. A judgement recorded before the batch covers Z.
  - The base rule says the judgement covers an entry on a judgement line "exactly where its line is marked `u` in this file". Its exemption is keyed on `held_match` being `chosen`/`rebound`, which `null` is not. So it gives {N}, and Z is dropped.
  - The new sentence at v1.md:1275 ("a `-` there ends no coverage: only a `u` the user marks adds") gives {Z, N}.
  - The new sentence at v1.md:1307 covers only "a file that changes no `u` mark", so it does not settle this case. No case covers it either.
  - **Fix:** extend the exemption at v1.md:1290-1291 to the `unverified` shared-line case, or add a case.

- NEEDS-HUMAN [human] — C194 (v1.md:2033), with v1.md:1176-1177, accepts `u` on the line holding `3b5d7f`'s **own kept `search` match** T and its identical copy. It records T (count 2) as "unrelated" to a row that keeps T as its match until `resolve`.
  - That contradicts the patch's own reason for the `chosen`/`rebound` abort, "stands for the match the row keeps until `resolve`" (v1.md:1183-1184). It also contradicts Open question 33, "Nor can the user judge unrelated what such a row keeps" (v1.md:2368).
  - Without the copy, the same `u` with `?` on the row line aborts at stage 1: under `full` that line is the proposed match's line (v1.md:386-387). So adding a duplicate turns a refusal into an accepted judgement.
  - That judgement also takes the duplicate copy of T — the very double-booking signal — out of the deferral of the pending `Aktiva:Zweitbroker:Verrechnung` closing balance.
  - Resolution 3 ("a `search` row is decided by R1/R5 as on any row") mandates this, so it is a question about a ratified resolution, not a slip by the builder.

- NEEDS-HUMAN [impl] — v1.md:1191-1194 adds a stage-2 refusal ("`decide` judges it under the writer lock … as L2 judges a `u` on an orphaned row"). It is not in R4 *Order of the checks*, whose list of stage-2 checks reads as exhaustive (v1.md:719-722: "the decide table, the live checks L1, L2 and L3, and the file-level rules G1, G2 and G3"). Nor is it in *Live checks* (v1.md:889-926).
  - It overrides the `keep`/`omitted` no-op cell for `unverified` rows (v1.md:845), as C195 and C196 show.
  - An implementer who follows the stage-2 list misses it. Name it in the list, or say in v1.md:1191-1194 that it is a stage-2 live check alongside L2.

- Minor, no human action needed: v1.md:1085-1088 still says "G2 accepts it only while the row is still `approved`". G2 now accepts an `unverified` row for an `m` (v1.md:1009-1010). The sentence sits in the `approved` paragraph, and no state reaches the contradiction: `resolve` changes the revision, so a file written before it exits 3. A reader taking that sentence on its own would still be misled.

## Attacks that did not land

- **Pause comments missing from U1 and U2.** `5e6f70`'s unvalidated rebind pauses `Aktiva:Bank:Girokonto`. `0b1c2d` and `2d4f6a` are rows of `Haushaltskonto`, though, and the row's own rebind is exempt (v1.md:1202-1203). So there was no defect.
- **0005 never-pre-mark rules missing from v1.md:1146-1151.** The rules the list leaves out (0005 `:1148`, `:1295`, `:2657`, `:3523`) are about creates or `a` pre-marks, never an `m`. So there was no defect.
- **C197, C198 and C199 in place of editing C45, C46 and C177.** This matches the brief's "No accepted case of #210's is edited". So there was no defect.
- **C188, C190 and C210 outcomes.** Each matches the cell it is listed under: exit 3 on a revision change, a reapproval at the new revision, and exit 5 for an orphan the review did not show. So there was no defect.

<!-- pdca:leaf-complete -->
