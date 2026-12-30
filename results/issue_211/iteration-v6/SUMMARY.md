# Result — issue 211 / review-file-unverified-rendering-and-premark

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In the patched tree (BASE plus this patch):
  - **Precondition.**
    - BASE is `origin/main` (`3e067b0` or later). It carries #210, #216, #215 (PR #291) and #196 (PR #290).
    - On BASE, all of these hold (checked on `3e067b0`, 2026-12-24):
      - (T) exits 0;
      - (K) exits 0 with `11 pins, 0 failing`;
      - `check-table-ownership.py --diff BASE BASE --own Status=unverified` exits 0;
      - #215's (P) command prints at most 3 (it prints 3), and its (P2) command prints 0;
      - the (P) deferral grep below prints 4.
    - If any of these fails, Do stops, reports and produces no patch.
  - **(T)** `python3 -I results/issue_199/check-decision-table.py <v1.md>` exits 0.
  - **(K)** `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_211/brief.md <v1.md>` exits 0 with `11 pins, 0 failing`. The pins:
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=reject => record`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=reject => record`
    - `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`
    - `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`
    - `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`
    - `pin: Match=rebound,repaired => unreachable`
    - `pin: Orphaned=yes => unreachable`
    - `pin: Offer=orphan => unreachable`
  - **(R) No outcome changes (mechanical freeze).** Both of these exit 0:
    - `python3 -I results/issue_199/check-table-ownership.py --diff BASE <v1.md> --own Status=unverified`
    - the same command with `--own Status=pending`

    In `--diff` mode the script requires every cell that is **not** owned to keep its *Outcome* (`results/issue_199/check-table-ownership.py:15`, `:121`). So the `unverified` run freezes every cell of every other status, and the `pending` run freezes every `unverified` cell. Together they freeze every cell's *Outcome*. Only the *Cases* column may gain case IDs. `build-notes.md` lists each row touched.
  - **(S) Settled rules**, each with a case:
    - **The pre-mark condition.** These clauses are **added to** every exclusion that already stops a pre-mark, and replace none of them:
      - R4's own exclusions: a `search` match, and an `applied` row (`v1.md:1030-1031`);
      - 0005's never-pre-mark rules: `0005:1226-1228`, `:1259-1260`, `:1295`, `:1332-1333`, `:1374-1375`, `:1436-1437`, `:3057-3058`, `:3434-3439`, `:3516-3517`, `:3537-3538`, `:3541`, `:3886-3887`.

      R4 says so in one sentence. An `m` is pre-marked on an `unverified` row only where all of these hold:
      - R4's *Pre-marked* branch holds for the row (*What #291 changed*, item 1);
      - the row has not been re-proposed since its last approval, meaning it has the same revision as the review record holding the approval (`0005:1732-1741`, `0005:3465-3470`);
      - its settlement evidence set is empty (resolution 1).
    - The `#` comment above a pre-marked row says that clearing the `m` records nothing. It has a place in R12's list and a row in R12's wording table.
    - **Without a pre-mark:**
      - `held_match` names the match line with `chosen`;
      - `-` is written on every line, with no `u`;
      - a hand-typed `m` there decodes as a `match` with `Same = yes`: the fresh reapproval, shown on the E4 row `5e6f70` (offer `no_chosen_match`), which this patch adds;
      - R5 states what the renderer writes on that line.

      The render rule (R4), the record contract (R3, `held_match`) and the decode rule (R1, where `m` is legal) must agree. An unchanged save and a typed `m` on U1's held line must each decode one way only.
    - **G2** accepts a re-asserted `match` on a row still `approved` **or `unverified`**.
    - **`u` aborts:**
      - on the held line (stage 2);
      - on the R2 shared line for `chosen` (resolution 3);
      - on the create's own entry (resolution 4).
    - **E4's U2:**
      - U2 is written after U1 is saved with `m` typed on M's and X's lines;
      - a re-proposed variant leaves its row unmarked;
      - a variant with settlement evidence leaves its row unmarked.
    - The cases #210 left: C45's and C177's `5e6f70` halves, and C46's U2 half. Add a case that tells an illegal `a` on `5e6f70` from its legal typed `m`.
    - Finding 6 is settled per resolution 6.
  - **(P)** All of these hold:
    - `grep -ciE '#199|i199|#204|i204|#205|i205|#211|i211|next revision|later revision|interim' docs/design/specs/review-file/v1.md` prints `0` (it prints 4 on BASE). No deferral to this issue survives, and its link definition goes.
    - #215's (P) command still prints at most 3, so this patch reintroduces no orphan, rebind, repair or pause text:

      ```
      grep -iE 'orphan|rebound|rebind|repair|paus' <v1.md> | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
      ```
    - #215's (P2) command still prints `0`:

      ```
      awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' <v1.md> | wc -l
      ```
    - No withdrawn case ID comes back: none of C145 to C148, C178, C181 to C186 (or any other ID the *Conformance* withdrawn lists name) has a table row.
  - **(D) The new cases exist (mechanical).** This command prints at least `6`:

    ```
    grep -cE '^\| C(18[7-9]|19[0-9]|21[0-9]) \|' <v1.md>
    ```

    It prints `0` on BASE. `build-notes.md` maps each new case ID to the (S) bullet or resolution it covers. These must each have their own case:
    - the not-re-proposed row with settlement evidence left unmarked (resolution 1);
    - the `search` shared-line row (resolution 3);
    - `u` on the create's own entry (resolution 4);
    - the fresh reapproval: a typed `m` on `5e6f70`'s held line, decoded `match` with `Same = yes`;
    - the `5e6f70` illegal `a` against the legal typed `m`;
    - C191/C192 as an unchanged save (resolution 2);
    - C195's `x`-alone input (resolution 5).
  - **(O)** No sentence this patch adds states an outcome the table covers. Rules are cited by rule ID. No file-level override is added.
  - **(C) Unchanged:**
    - These stay as they are on BASE:
      - R1, R3, R6 and *Conventions*, except the R3 `held_match` sentence that (S) requires;
      - R7 to R11 and R13; R12 except the new comment's list entry and wording row;
      - G1 and G3, and L1;
      - every table *Outcome*;
      - every BASE case, C13 and C220 to C226 included, except where (S) re-sets a v4-derived case or adds to C45, C46 and C177.
    - The prose that changes is limited to:
      - R4 *Pre-marking an `unverified` row* (new, beside *Pre-marking on a re-review*), the new live check under *Live check*, and its entry in *Order of the checks* (resolution 4);
      - G2's re-assertion sentence;
      - the R5 sentences on `-`/`u` under an `unverified` row, and resolution 2's sentence;
      - the R2 shared-line rule for `unverified` rows, as an extension of *A match held, not marked*;
      - R12's list entry and wording row for the new comment;
      - the removal of the #211 deferral sentences and of the `[i211]` link;
      - E4's U2 block;
      - *Conformance*'s case-range sentence;
      - the Open questions: v4's question 33, the "own entry outside the settlement screen" item, and resolution 6's question.
    - `build-notes.md` lists each changed sentence with its BASE line.
  - **(6)** `nox -s gate` passes, including `nox -s docs`.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** `python3 -I results/issue_198/check-0005-anchors.py <v1.md> <0005>` exits 0.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #211 specifies how Autobook renders and records `unverified` rows, when it may prefill a chosen match, and when reapproval requires a typed `m`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide whether an inapplicable settlement screen satisfies the empty-set requirement. The brief requires a screen that ran and found nothing, while the patch relies on an absent screen to make U2 eligible for a saved default (`brief.md:55`, `docs/design/specs/review-file/v1.md:693`, `docs/design/specs/review-file/v1.md:2802`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all four #211 deferrals and zero reserved cases. The base also had no `5e6f70` example exercising a typed reapproval under `no_chosen_match` (`brief.md:172`, `docs/design/specs/review-file/v1.md:2504`). |
| C3 Change | PASS | The patch stays in the review-file spec. The decision outcomes, G1, L1, C220, and the base grammar outside the requested R12 annotation are intact (`docs/design/specs/review-file/v1.md:807`, `docs/design/specs/review-file/v1.md:875`, `docs/design/specs/review-file/v1.md:2513`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the named acceptance checkers on the harness. The independent rerun got 4→0 deferrals and 0→14 reserved cases, but the canonical table, pin, ownership and anchor checkers and their output are absent from this bundle (`brief.md:226`, `gate-logs/C4-ci.log:134`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make an unchanged prefilled `m` safe to replay. It can replace a newer typed approval of the same match at the same revision and hide a candidate change from `resolve` (`docs/design/specs/review-file/v1.md:650`, `docs/design/specs/review-file/v1.md:954`, `docs/design/specs/review-file/v1.md:2512`). |
| T1 Structure | PASS | The renderer, decoder and writer-lock rules have identifiable anchors and corresponding conformance cases, including L4 beside L1 and the new comment in R12's ordering (`docs/design/specs/review-file/v1.md:731`, `docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:1702`). |
| T2 Shape | PASS | The diff touches one specification file. The threat-model scanner reported no security-relevant path touched, and the conformance data is synthetic (`gate-logs/T2-threat-model.log:10`, `docs/design/specs/review-file/v1.md:1878`). |
| T3 Runtime | N/A | This round changes specification text and examples. Runtime conformance belongs to the renderer and decoder follow-up (`docs/design/specs/review-file/v1.md:1875`, `brief.md:197`). |
| T4 Contribution | N/A | The gate ran before the PR description was drafted. The contribution artifact audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the prior-art search for `docs/design/specs/review-file/v1.md` before closing #211. The disposable checkout's path history contains one synthetic base commit and the bundle holds no merged-history or closed/rejected-work search result (`brief.md:190`, `brief.md:196`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether eligible `unverified` matches should carry a saved default at all. The default makes the approved match visible, but an unmarked save already preserves the match and claim, and a prefilled `m` can conflict with group rejection (`docs/design/specs/review-file/v1.md:2775`). |

**C5 replay trace.** Start with C210's U2, which prefills M over {M, N}. Add N2 and type `m` on M in the new review, approving {M, N, N2}. Remove N2 and save the old U2 as written. C210 leaves the revision unchanged, and G2 still sees the same chosen M with its original fingerprint. R3 makes U2's {M, N} the sole recorded approval. That set now matches the ledger, so the baseline comparison in `resolve` can miss the removal that the latest typed approval would have exposed. The conformance case should carry the older file through a save after a newer typed approval (`docs/design/specs/review-file/v1.md:646`, `docs/design/specs/review-file/v1.md:942`, `docs/design/specs/review-file/v1.md:2512`, `docs/design/proposals/draft/0005-beancount-ledger.md:3648`).

**Verification evidence.** The restored diff matched the supplied patch. Independent checks found 3 removed-concept references outside unreachable rows and 0 inside their outcomes on both trees, 49 withdrawn IDs absent, 3,360 table cells each covered once with identical outcomes, all 11 pins passing on both trees, and all 15 patched proposal anchors resolving. `nox -s docs` and the typo scan passed locally. The offline full gate could not install its dependencies. The frozen full-gate log records all eight sessions succeeding and 3,196 passing tests. The frozen collection check skipped collection because no test, dependency or test environment file changed. The frozen pytest reproduction wrapper reports exit 77 because the patch ships no test (`gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-verify.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Security review (advisory): issue_211

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters*, item 5), and the state of the hand-edited ledger between two reviews. The patch changes one design document, `docs/design/specs/review-file/v1.md`, and no code. It is judged as a finding against the design would be (*Known gaps*, "Little is built yet").

**Result: no finding.** All `path:line` references are to `docs/design/specs/review-file/v1.md` in the patched target, unless marked `0005:` (`docs/design/proposals/draft/0005-beancount-ledger.md`).

## What was checked

- **A saved default standing in for the user's approval** (would be Critical if it reached the ledger). It does not.
  - The `m` is pre-marked only at the approved revision, over the same candidates, fingerprints and counts, with the same FX-gate results, without settlement evidence, and where no existing never-pre-mark rule applies (`v1.md:1057`, `v1.md:1073`, `v1.md:1088`).
  - The revision condition is sound. 0005 §10.4 increments the revision of a row that `resolve` leaves `unverified`. §18.1 (`0005:3466`) does so on a changed memo, and §7 (`0005:1233`) on a changed gate result.
  - Tried on paper: an entry added, edited, deleted or copied after the approval leaves the line `-` (C210, `v1.md:2512`; C199, `v1.md:2506`). A review from before a re-proposal exits 3 (C188). This closes the previous round's finding that a default could approve a changed candidate set.
- **A stale review replayed.** A pre-marked review saved after a new candidate was booked approves only the set that review showed, so `resolve` still sees the difference (C210). This fails safe.
- **An `unverified` row reaching the write batch** (would be a double booking, High). `apply --from` a pre-marked review records a reapproval in staging only, and the write batch holds none of these rows (C189), as 0005 §10.3 requires. Widening G2 to `unverified` still requires the row to hold the same match with the same `match_source`, and keeps the checks for one entry, an unchanged fingerprint and no other claim.
- **Giving up the row's own entry through `u`.** L4 (`v1.md:856`) refuses the whole file, under the writer lock and whatever the row line says. The cases cover the user's own match (C195), a match sharing its line with a copy (C191) and an entry the row itself wrote (C196).
- **Settlement evidence.** A row whose only evidence is its own match is not marked (C193), and a typed `m` is needed.
- **An unrelated judgement lost or widened by a `-` that `review-file` wrote.** An unchanged save moves nothing, and a `-` ends no coverage (`v1.md:1284`, C192).
- **Text injection and privacy.** The new `#` comment (`v1.md:1715`) echoes no memo, name, account or amount in its example wording, and the parser takes nothing from it. The new example rows are visibly synthetic: placeholder merchants, and no IBAN or document content.
- **Test coverage of the hostile path.** The new cases include the unfriendly ones: stale review, edited entry, identical copy, `a` instead of `m`, and `m` moved to another candidate (C177, C188, C191, C198, C199, C210).

## Limits of this review

- There is no executable reproducer to run, since the patch ships no code or test. `C4-verify` is unverifiable for the same reason. The points above come from reading the rules and cases against 0005, not from execution.
- The harness checkers named in the brief ((T), (K), (R), (8)) are not among this review's inputs and were not run.
- 0005 grants no `m` pre-mark on an `unverified` row. The patch says so itself and gives the alternative (*Open questions*, question 33, `v1.md:2775`). The brief already leaves that choice to sign-off, so it is not raised again here. From the security side, both options keep the approval intact.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Decide whether an inapplicable settlement screen satisfies the empty-set requirement. The brief requires a screen that ran and found nothing, while the patch relies on an absent screen to make U2 eligible for a saved default (`brief.md:55`, `docs/design/specs/review-file/v1.md:693`, `docs/design/specs/review-file/v1.md:2802`).
- [ ] C4 Verification (red→green) — Confirm the named acceptance checkers on the harness. The independent rerun got 4→0 deferrals and 0→14 reserved cases, but the canonical table, pin, ownership and anchor checkers and their output are absent from this bundle (`brief.md:226`, `gate-logs/C4-ci.log:134`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Make an unchanged prefilled `m` safe to replay. It can replace a newer typed approval of the same match at the same revision and hide a candidate change from `resolve` (`docs/design/specs/review-file/v1.md:650`, `docs/design/specs/review-file/v1.md:954`, `docs/design/specs/review-file/v1.md:2512`).
- [ ] T5 Judgment — Confirm the prior-art search for `docs/design/specs/review-file/v1.md` before closing #211. The disposable checkout's path history contains one synthetic base commit and the bundle holds no merged-history or closed/rejected-work search result (`brief.md:190`, `brief.md:196`).
- [ ] Validation — fitness-to-purpose — Decide whether eligible `unverified` matches should carry a saved default at all. The default makes the approved match visible, but an unmarked save already preserves the match and claim, and a prefilled `m` can conflict with group rejection (`docs/design/specs/review-file/v1.md:2775`).
- [ ] **A saved default can still reapprove a match that 0005 says is invalidated** (`v1.md:1073-1101`, the pre-mark conditions). 0005 names three things that invalidate an `unverified` row's approval: "a changed trade recognition, a correction hold or a changed gate result" (`0005:2340-2342`). R4 tests only the gate result.
- [ ] **L4 misses the row's own entry once its `autobook-id` is gone, and its `applied_entry` branch can never help** (`v1.md:856-872`; C196, `v1.md:2503`). L4 finds a create's own entry by `autobook-id`, "or that its `applied_entry` names". For a created row `applied_entry` *is* the proposal ID, and it is "set only after read-back and assertions pass" (`0005:2700-2701`). A create left `unverified` by an interrupted apply has not passed them, so the field is unset there, and if set it would name the same ID.
- [ ] **The last pre-mark condition does not say which rules it means, so two conforming renderers can differ** (`v1.md:1096-1101`). It bars `m` wherever §7, §8.1, §12, §18.1 or §18.3 "say is never pre-marked", and gives one example, a multi-currency source.
- [ ] **The new `m` departs from the letter of binding resolution 1, and reaches few rows** (`v1.md:1088-1095`; question 33, `v1.md:2775`). The brief requires that "the settlement screen, run for this review, holds no entry" and that "no set recorded is not an empty set". The patch treats an account with no settlement screen as having no evidence, although R3 says such a screen leaves "**no set**".
- [ ] **The green gates say nothing about whether these rules are right, and the canonical harness checks remain unconfirmed here.** `gate-logs/C4-verify.log` is UNVERIFIABLE (docs only). `gate-logs/C4-ci.log` covers links, typos and existing code, not `v1.md` semantics. The scripts for (T), (K), (R) and (8) are not among my inputs and no gate row runs them, so confirm their output on the harness (toolchain unavailable; verdict provisional). What I could reproduce agrees with the brief:
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] T5 Judgment — Confirm merged and closed or rejected work by the affected path — local Git returned only the disposable base snapshot, so the bundle cannot establish whether a prior decision on this file was superseded (`docs/design/specs/review-file/v1.md:1071`, `brief.md:187`).
- [ ] C194 (v1.md:2033), with v1.md:1176-1177, accepts `u` on the line holding `3b5d7f`'s **own kept `search` match** T and its identical copy. It records T (count 2) as "unrelated" to a row that keeps T as its match until `resolve`.
- [ ] **The prerequisite is not met, and the target cannot ground the brief.** `dependency-state.json` lists `"210": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. #210 has been planned but not accepted. The brief, however, is written against "#210's accepted tree" (brief:56, :124-125, :126), and every rule it names is assumed to exist there. `$PDCA_TARGET` does not contain that structure:
- [ ] **The tracker record is missing.** There is no `notes.json` or `sources/` in the bundle, so the problem statement cannot be checked against the #211/#205 thread. The brief's main authority is "proposed by the splitter, *to ratify* by the human before `--accept`" (brief:26-27). Even so, the resolutions are labelled "binding for Do", and resolution 2 leaves its outcome open: "If the human prefers that the move is mandatory, the cases must expect it instead, and the human edits this bullet" (brief:39-41). Until the human ratifies them, the expected results for C191/C192 are undefined, so this part of (S) cannot be falsified. Ratify all six resolutions, especially 2, before Do starts.
- [ ] **The only red→green check depends on a definition outside the bundle.** The success criterion relies on "The (P) grep of #210, extended with `#211` and `i211`" (brief:94), but #210's grep is not stated anywhere in this brief. On the actual target, `#211`/`i211` already has 0 hits in `v1.md`, so the red half (brief:112-113) only exists on a tree that is not present. The other red claim, that "`5e6f70`'s reapproval has no specified rendering … has no decoding" (brief:114-116), is not mechanical. Also, the brief's own "Left to judgement" line (brief:118-119) covers the core deliverable (the pre-mark condition, all six resolutions and the `u`-aborts). So apart from the freeze checks (T)/(K)/(R), the goal is checked by judgement only. Write the literal (P) command into this brief.
- [ ] **The (R) freeze rests on an unproven claim.** The brief asserts that "The owned sets are disjoint, so together they freeze every cell's *Outcome*" (brief:65-66). For that to hold, `--own Status=unverified` and `--own Status=pending` together must cover every row. Rows whose status is something else (`approved`, `applied`, `rejected`, …) would sit outside both sets. Whether those rows are frozen depends on `results/issue_199/check-table-ownership.py` semantics, which are neither in the target nor in this bundle. The dry-run evidence ("448 changed cells" in the `pending` run) only shows that the `pending` freeze fires. It does not show coverage of the other statuses. State the script's `--own` semantics, or add a run that proves full coverage.
- [ ] **The pre-mark condition is presented as complete, but 0005 has more never-pre-mark rules.** (S) lists three clauses (brief:71-75) and cites only §10.3/§18.1/§7/§10.4. 0005 has several other "never pre-marked" rules that can apply to the same row:
- [ ] **One cited support does not support the change.** The brief cites §12 `:2637` (brief:25, :158) for its invariant. That line says "Rows that passed the gates are pre-marked `a`; everything else is `?`". It says nothing about pre-marking an `m` on a candidate line. Pre-marking `m` on an `unverified` row is therefore new behaviour, not supported by that citation; within 0005, only §18.1's negative rule at `:3229-3230` touches it. Either cite where 0005 permits an `m` pre-mark, or list the pre-mark itself (not just its conditions) as a judgement item that needs the human's sign-off.
- [ ] **"One logical fix" holds about seven changes, and two of them reach into #210's text.** The in-scope list (brief:129-137) covers R4, G2, R5, R2, E4 with its variants, two case ranges, and three Open-question items. Two items go beyond rendering:
- [ ] C1 Spec — Confirm prior art by affected path in merged and closed or rejected work. The supplied Git history contains only the synthetic base, so overlap with earlier work on the review-file spec remains unverified (`docs/design/specs/review-file/v1.md:1132`).
- [ ] **The multi-currency exclusion contradicts the spec's own reading of §7 (question 12).**
- [ ] **The `u`-abort protects a `chosen`/`rebound` match but not a `search` match, though the stated reason covers both.**
- [ ] **Prose changed outside the brief's (C) list.**
- [ ] C3 Change — Decide whether an inapplicable settlement screen may satisfy the pre-mark condition — R4 permits it for U2's `5e6f70`, while the ratified wording requires a screen that ran and recorded an empty set (`docs/design/specs/review-file/v1.md:1080`, `docs/design/specs/review-file/v1.md:2136`, `brief.md:55`).
- [ ] C5 Causal adequacy — Decide whether saving a pre-marked `m` may refresh the candidate set after an edit to a different ordinary candidate — N can change while M's fingerprint and the row's revision stay fixed, and saving U2 then makes the newly shown set the basis for validation (`docs/design/specs/review-file/v1.md:650`, `docs/design/specs/review-file/v1.md:1072`, `docs/design/specs/review-file/v1.md:2471`).
- [ ] T5 Judgment — Confirm prior art by affected path — `git log --all -- docs/design/specs/review-file/v1.md` returned only the synthetic base commit, and the brief and frozen logs do not establish a path-based search of merged and closed or rejected work (`docs/design/specs/review-file/v1.md:2074`, `brief.md:190`).
- [ ] **Is the `m` pre-mark worth its cost, given how few rows it can reach?** (`v1.md:1055-1091`; question 33, `v1.md:2749`).
- [ ] **Medium (closest fit; the scale lists no staging-only reapproval), `docs/design/specs/review-file/v1.md:1069-1091` (*Pre-marked* conditions), `:2749-2752` (question 33).** An unchanged save can renew an approval over candidates the user has not approved.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): Re-brief as the "unmarked path only" (the brief's "cheaper cut"): `review-file` never pre-marks an `m` on an `unverified` row. Why rejected: the pre-mark keeps producing gaps. It ignores a correction hold and a changed trade recognition (0005:2340-2342), so an unchanged save reapproves an invalidated match. Its "never pre-marked" exclusions are not listed, so FX rows are ambiguous. A stale pre-marked file can replace a newer typed approval. It also needs "no settlement screen" to count as an empty evidence set, against resolution 1. It reaches few rows, and question 33 says dropping it loses nothing. Change next: - Drop the pre-mark, its conditions, its `#` comment (R12 list entry and wording row) and the cases and case parts that exist only for it (see build-notes.md, "Decisions to confirm", item 1). Restate resolution 1, (S), (C), (D) and E4's U2 to match; (D)'s required cases must still make sense without a pre-mark. - Keep the typed path: row line `?`, `-` on every candidate line, `held_match` naming the `chosen` line, a typed `m` there as the fresh reapproval, G2 accepting `unverified`, the R5 sentences, the shared-line rule and L4. - Fix L4 for a create's own entry whose `autobook-id` the user removed: the `applied_entry` branch cannot help (0005:2700-2701), and the hold must survive a removed ID (0005:1482-1486). State the outcome where the entry can no longer be identified, or refuse `u` there, and add a case. Already verified at sign-off on 3e067b0 plus this patch: (T), (K), (R) both runs, (P), (P2), (D) and (8) pass. No unmerged PR among the last 300 closed touches v1.md.
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
