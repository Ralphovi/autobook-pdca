# Result — issue 203 / review-file-decide-table-decided-rows

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: On `main`, `docs/design/specs/review-file/v1.md` (#198, PR #201) leaves R4
  *Replacement and withdrawal* as a placeholder ("Specified in the next revision (#199)",
  `v1.md:639`). It also defers to #199 the reading of `a` (with or without `u` on the
  proposed match) when the same saved file is read again (`v1.md:357-360`; Open questions
  `:1300-1311`). Without these, #32 (renderer) and #194 (parser) cannot tell what a later
  `decide` does to an earlier decision.
  - **Goal:** specify R4 as the two-stage decision model with one decide table, as in the
    parent brief's *Design*, kept verbatim. Fully decide every cell whose Status is
    `pending`, `approved`, `skipped` or `rejected` and whose Match is not `repaired`.
    Cover every other cell with interim rows.
- Success criterion: In the patched tree:
  - **(T)** From the autobook-pdca harness root,
    `python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md`
    exits 0: one table, 3 360 cells, a full partition, every named case present.
  - **(I) Interim rows.**
    `python3 -I results/issue_199/check-table-ownership.py --interim <target>/docs/design/specs/review-file/v1.md --own Status=unverified,applied --own Match=repaired`
    exits 0.
    - Every cell with Status `unverified` or `applied`, or with Match `repaired`, has an
      `interim` outcome.
    - No other cell does.
    - Interim outcomes: `keep`/`omitted` → `no-op — interim …`; any other Decision →
      `exit 5 — interim …`; Match `repaired` → `unreachable — interim …`.
    - Interim rows for `unverified` name case **C13**; those for `applied` name **C14**.
    - Where an unamended #198 rule states an outcome for such a cell (for example R5
      `v1.md:718-719`), the interim row carries that outcome and cites it.
    - One new Open question lists the interim cells and the issue that will decide them,
      including the §8.2 applied-orphan repair gap.
  - **(S1) Settled cells owned here.** Each is a table row, a stage 1 entry or a file-level
    rule, and each has a case. They follow the parent brief's *Settled decisions* as amended
    by the v5/v6 sign-offs.
    - **Stage 1 / `held_match`.**
      - `held_match` `search` is recorded for **every** `match_existing`/`search` match,
        trade or not. Otherwise every saved review listing an ordinary matched row decodes
        its pre-marked `a` as a create and aborts.
      - R1's automatic-match paragraph says so (v6 sign-off (b)).
    - **K1:** on a record whose offer is `orphan`, stage 1 aborts `a`, `s` and `u` (exit 5).
      A row orphaned only at `decide` is (c)'s.
    - **K2:** a `match` or `confirm` on a row whose claim was released (`rejected`,
      `skipped`, or a recorded create over the automatic match) re-checks the claim under
      the lock, together with the file's other choices (G2). It is recorded if the claim is
      free and the entry still passes, else exit 5.
    - **(c)**, `approved` rows only: an `approved` row with Match `chosen` or `rebound`
      whose claim is orphaned at `decide`, under a record whose offer is not `orphan` (the
      entry was edited after the review was written):
      - `match` with `Same = yes` → exit 5 (§8.2 requires the fingerprint the review
        showed; R1 `v1.md:338-340` already aborts it);
      - `reject` → record `rejected`, claim released (§8.2's `x`);
      - `keep`/`omitted` → `no-op` (§8.2: "The claim is **not** dropped");
      - `match` on another candidate, `create`, `confirm` or `skip` → exit 5 (a rebind
        needs a review that showed the orphan).
    - **(d):** every abort that needs the row's live state is stage 2's (`decide`), with
      exit 5 in both stages. **A4** is the one *Conventions* sentence that says so: stage 1
      judges by the file and its record only; rules that need live row state are
      `decide`'s, under the writer lock (R4).
    - **(b) for `approved` rows:** the same rebind seen again is that row's approval, and
      `human_correction` and the pause are untouched.
    - **(b) for `approved` rows** is the parent brief's settled decision (b): a replay of
      the original orphan file after an `approved` rebind, where the row is now `rebound`,
      not orphaned, and the file's `match` is on the rebound entry (`Same = yes`).
    - **G2:** K2's claim re-check runs over the file's choices together, and needs
      exactly one live resolution at `decide`, per §8.2 and §18.1. An identical entry
      added after the review was written makes the file exit 5, with nothing recorded. Add
      a case (v6 C5).
    - **G3 (v5 decision 6):**
      - `a` with `held_match` `null` on a row holding a live `search` match → exit 5, never
        a create that clears the match;
      - limited to `pending`/`approved` with `Edited = no`;
      - a `skipped`/`rejected` row and a typed-over create are not exit 5 (R3 "refuses no
        file");
      - one case each (v6 sign-off (b)).
    - **A `chosen` match whose orphan has gone** (the edit was reverted, so `Orphaned = no`
      under `Offer = orphan`) → exit 5 ("the review's orphan no longer exists; take a new
      review"), per §8.2's "an `m` under a row that is not orphaned aborts". If 0005 does
      not decide a sub-case, it becomes an Open question (v6 sign-off (a)). Add a case.
    - **v5 decision 3:** `approved`/`search` + `match` with `Same = yes` → the `chosen`
      outcome.
    - **v5 decision 9 (first part):** a replay after the claim became orphaned is refused.
  - **(K) Pinned cells.** The settled cells above that are table cells are pinned. From the
    harness root,
    `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_203/brief.md <target>/docs/design/specs/review-file/v1.md`
    exits 0. Every cell a pin names must be covered by a row whose Outcome starts with the
    pinned kind. An axis a pin leaves out means every value. The pins are:
    - v5 decision 3: `pin: Status=approved; Match=search; Orphaned=no; Offer=other; Decision=match; Same=yes; Edited=no => record`
    - v5 decision 9: `pin: Status=approved; Match=search; Orphaned=yes; Offer=other; Decision=confirm,match; Same=yes; Edited=no => exit 5`
    - (c) `match`: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match; Edited=no => exit 5`
    - (c) other decisions: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=create,confirm,skip; Edited=no => exit 5`
    - (c) `reject`: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=reject; Edited=no => record`
    - (c) withdrawal: `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => no-op`
    - the orphan has gone: `pin: Status=approved; Match=chosen; Orphaned=no; Offer=orphan; Decision=match; Edited=no => exit 5`
    - K1, K2, G2 and G3 are stage 1 or file-level rules, not cells, so no pin covers them.
      Each needs a case in the *Cases* table whose expected result is the exit code stated
      above. `build-notes.md` lists, for each S1 item, the table line or rule and the case
      that carries it.
  - **(Pr) Precedence**, stated once in R4, normatively.
    - **Step 0** points to 0005's own order: 0005 §12's checks of the handed-back file
      **before** the writer lock (`lstat`, `fstat`, `fstatfs` → exit 5), then the lock,
      then what §12 and §10.3 do under it. That is the re-check of the file (exit 5), the
      live batch journal (exit 4) and the version gate (exit 3), in the order 0005 states.
    - 0005 fixes that order under the lock **for `apply` only**: §12 runs the re-check
      "under the lock, and for `apply` after any journal recovery" (`0005:2693`). For
      `decide`, §10.3 says only that it "takes the same lock, and refuses while a batch
      journal exists" (`0005:1679`). It does not place that refusal against the §12
      re-check or the version gate. So R4 states `decide`'s order only where 0005 does,
      and an **Open question** on `decide`'s order of the re-check (exit 5), the journal
      refusal (exit 4) and the version gate (exit 3) is expected. It is not a choice to
      present as settled.
    - Restate nothing. Where 0005 leaves an order open, add an Open question.
    - Steps 1–5 follow the parent brief's *Precedence*.
  - **(O)** No sentence this patch adds or amends states an outcome the table covers. The
    table agrees with every unamended #198 rule and cites it. The only overrides allowed
    are the file-level rules of precedence step 4.
  - **(A) Amendments.** Only these, each listed in `build-notes.md` with its `v1.md` line
    on `main`:
    - **A1:** `held_match` = `null` | `{"line", "match_source": "search"}` only.
    - **A2:** only the automatic-match paragraph, and the row-state abort bullets
      (`:338-342`) turned into one pointer to stage 2. The pre-mark `m` legality is
      #204's.
    - **A4.**
    - **A5:** every line on `main` that names #199. These are the eight lines
      `grep -n "#199\|i199"` prints, and A5 owns each one:
      - `:41-42` (*Scope*): the R4 half is settled here. The R6-`unverified` half points
        at #205.
      - `:357-360` (R1's automatic trade match): replaced by A2.
      - `:639` (R4 body): replaced by R4.
      - `:747` (R6-`unverified`): the deferral now points at #205.
      - `:809-811` (*Conformance*): R4's cases are now here. The R6-`unverified` cases and
        E4 point at #205.
      - `:1196` (Open question 12, re-review pre-marking): the deferral now points at
        #204.
      - `:1300-1311` (Open question "the proposed automatic trade match is not in the
        review record"): closed by A1 and the R1 paragraph.
      - `:1333`: the `[i199]` link definition is removed (see (P)).
      - No other line names #199, so (A), (C) and (P) agree.
    - **A6, wide (v5 decision 5):** R3's typed-over-destination rule (`:614-617`) is
      exempt for `unverified` and `applied` rows, and for `pending`/`approved` rows with a
      rebind or an orphaned claim. For those rows R4 decides. For the rest, the table agrees
      with R3 and cites it.
  - **(P)**
    - `grep -c "#199\|i199" docs/design/specs/review-file/v1.md` prints `0`. On `main` it
      prints 8.
    - The deferrals that remain point at #204 (Open question 12, pre-marking) or #205
      (`:41-42`'s R6 half; `:747`, R6-`unverified`; the `:810` *Conformance* sentence,
      E4), per A5's map.
    - #204 and #205 are real tracker issues, open on Ralphovi/autobook (checked
      2026-12-13). The `[i199]` link definition goes, and is replaced by
      `[i204]: https://github.com/Ralphovi/autobook/issues/204` and
      `[i205]: https://github.com/Ralphovi/autobook/issues/205`, in the file's
      existing link-definition style.
    - `grep -c "#204\|i204"` and `grep -c "#205\|i205"` are each positive, and no other
      issue number is introduced for a deferral.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)**
    `python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md`
    exits 0. 0005 is cited by section anchor only.
  - **(C)**
    - R1, R2, R3, R5, R6-FX/no-create, *Conventions* and C1–C115 are unchanged except by
      (A).
    - No R4 text restates the row format, split lines, the header or the stale-review
      refusal.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 
  - **In scope:** `docs/design/specs/review-file/v1.md` only:
    - R4: the stage 1 mapping, the precedence order with step 0, the decide table (decided
      rows and interim rows) and the file-level rules G2 and G3;
    - amendments A1, A2 (part), A4, A5 and A6 (wide);
    - cases C116–C149, plus C13 and C14;
    - Open questions: close the "proposed automatic trade match" one, and add the
      interim-cells question and any precedence-order question;
    - a row edit in `docs/design/specs/README.md`, only if the status text changes.
  - **Out of scope:**
    - deciding any `unverified`, `applied` or `repaired` cell;
    - pre-marking, `held_match` `chosen`/`rebound`, the pause comment (#204);
    - G1, E4, R6-`unverified` (#205);
    - the writer part (#129);
    - framing and encoding (#32, #194, #196);
    - any edit to 0005, 0004 or either checker script;
    - code or tests in the target;
    - editing tracker issues.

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

Review #203’s specification for how a saved review file replaces or withdraws decisions on pending, approved, skipped and rejected rows.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Accept the planned breadth or split it again — ordinary-match decoding, replay semantics and claim reassignment together define what #32 and #194 must implement. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:642`, `brief.md:264` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the specification had zero decide tables and eight #199 references, leaving a repeated review without a replacement or withdrawal rule. `brief.md:165`, `docs/design/specs/review-file/v1.md:642` |
| C3 Change | NEEDS-HUMAN | Confirm G4’s file-wide refusal is in scope — replaying a current evidence-only file after an intervening decision can prevent unrelated rows in that file from being recorded. `docs/design/specs/review-file/v1.md:815`, `docs/design/specs/review-file/v1.md:1416`, `brief.md:195` |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the binding harness checks before sign-off — independent red→green, docs lint and anchor checks passed, while the named table, ownership, pin and anchor scripts and their outputs were absent from the review bundle. `brief.md:15`, `brief.md:157`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the live-orphan check cover evidence judgements — a saved `?` with `u` on settlement evidence can reach R5 after its claim becomes orphaned, where R5 and §8.2 require exit 5. `docs/design/specs/review-file/v1.md:687`, `docs/design/specs/review-file/v1.md:744`, `docs/design/specs/review-file/v1.md:836`, `docs/design/proposals/draft/0005-beancount-ledger.md:1442` |
| T1 Structure | PASS | The renderer and parser have a shared decision contract with one stage boundary and one lookup table. The order of the unresolved lock-held checks is explicitly open. `docs/design/specs/review-file/v1.md:642`, `docs/design/specs/review-file/v1.md:741`, `docs/design/specs/review-file/v1.md:1599` |
| T2 Shape | PASS | The recorded line reference is frozen across replays and independent expansion found exactly one outcome per cell. The threat-model scan reports no security-relevant path touched. `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:582`, `docs/design/specs/review-file/v1.md:741`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This revision specifies future command behavior in one Markdown file. The target review-file entry point is still a stub. `docs/design/specs/review-file/v1.md:642`, `src/autobook/pipeline/review_file.py:16` |
| T4 Contribution | N/A | The contribution audit was deferred because the publish artifacts are drafted after Check. The audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm closed and rejected prior art for the affected file — the brief records the merged path history and identifies rejected revisions, while the supplied single-commit copy and bundle leave the closed-work path check unverified. `docs/design/specs/review-file/v1.md:642`, `brief.md:247` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the replay and withdrawal rules give the renderer and parser an acceptable user contract, including replacement after skip or rejection and the interim applied-orphan repair gap. `docs/design/specs/review-file/v1.md:1386`, `docs/design/specs/review-file/v1.md:1546`, `docs/design/specs/review-file/v1.md:1585` |

### Evidence

- Stashed the supplied patch, checked the pre-fix specification, and restored the patch byte-for-byte. The post-fix enumeration found 3,360 cells, no gaps or overlaps, 1,568 correctly owned interim cells, and all seven pins satisfied. All required case IDs were present. The old #199 reference count fell from eight to zero, and 12 proposal links resolved to section anchors. The independent enumeration used the axes, interim rules and pins from the brief. `docs/design/specs/review-file/v1.md:698`, `docs/design/specs/review-file/v1.md:741`, `docs/design/specs/review-file/v1.md:1609`, `brief.md:82`
- The local docs and spelling sessions passed. The full local nox rerun could not install dependencies offline. The frozen CI log records 2,141 tests passed, one GnuCash import skipped, and all eight sessions successful. The test-environment gate took its unchanged-path shortcut, and the pytest verification wrapper returned 77 because the patch ships no test. Those logs contain no result for the binding table checkers. `gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-verify.log:10`
- The four earlier specification findings in the brief were rechecked. The patched text leaves version-gate precedence open, requires a sole live candidate for a search confirm, rejects a different choice under a rebound row, and handles evidence-only replay explicitly in G4. `docs/design/specs/review-file/v1.md:669`, `docs/design/specs/review-file/v1.md:764`, `docs/design/specs/review-file/v1.md:799`, `docs/design/specs/review-file/v1.md:815`

### Live-orphan counterexample

Use C108’s automatic trade match P and second settlement-evidence entry F. Save its `full` review with `?` on the row, `-` on P and `u` on F. Edit P in the ledger before returning that file, without re-proposing the row. The saved marks decode to `keep` using the recorded offer. For a pending search match that is now orphaned, the independent lookup selected line 744. That outcome leaves the claim alone and the text delegates the `u` to R5, which can record the judgement against F. R5 also expressly bars `u` on an orphaned row. State where the live check aborts the whole file, and cover this replay in a case so a saved judgement cannot change closing-balance deferral through an orphaned row. `docs/design/specs/review-file/v1.md:1375`, `docs/design/specs/review-file/v1.md:739`, `docs/design/specs/review-file/v1.md:744`, `docs/design/specs/review-file/v1.md:889`, `docs/design/proposals/draft/0005-beancount-ledger.md:3373`

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Advisory security review — issue_203 (R4 decide table, `docs/design/specs/review-file/v1.md`)

**Attacker-reachable inputs this diff touches:** *Where untrusted input enters* item 5 (the review file as handed back), only in its design. The patch is docs-only. It specifies how `decide` decodes the saved file's marks (stage 1) and what each decoded decision does to staging (stage 2, the decide table, G2–G4). That is where a mis-designed rule would let a booking through without approval, or claim one posting twice. No code, no OFX or model or paperless path, and no fixture data is touched.

## Finding

- NEEDS-HUMAN [impl] — **High-class design gap, contained by apply's own check (no ledger harm as specified)**: the withdrawal of a rebind restores a claim without G2. `docs/design/specs/review-file/v1.md:746` (approved / `rebound` / not orphaned / `keep`,`omitted` → "record the withdrawal") together with `:728` ("A `rebound` match gives way to the `matched_entry` … that `human_correction` keeps, which restores the orphaned claim"). G2 (`:793-806`) checks only rows "on which the table records a `confirm` or a `match`". Its file-level accounting covers only "a claim the file releases is free, and one it takes is taken". A claim *restored* by a withdrawal is neither checked nor counted as taken. **Input:** the user's saved file. No attacker is needed, only a natural sequence of edits.
  - **Reproducer** (E6, synthetic):
    1. C135 leaves `c9e2d5` `approved`, `rebound` on R, with `human_correction` Q/`chosen`.
    2. The user reverts the edit of Q, so Q's identity resolves again.
    3. A review that lists `d3f1a8` but not `c9e2d5` is saved with `m` on Q under `d3f1a8`. G2 passes because no row's `matched_entry` is Q.
    4. F3 is then saved with `?` on `c9e2d5`. Line `:746` applies and `matched_entry` Q comes back.
    5. Staging now has two rows claiming Q for `Aktiva:Bank:Waehrungskonto`/EUR.
  - **Same result in one file:** a file that omits `c9e2d5` (a withdrawal) while it marks `m` on Q under `d3f1a8`. G2 does not count the restore as a take.
  - **Same result from C147's path:** F2 `m` → `x`, which releases P's claim. Then F2 `m` again re-approves the rebind and keeps `human_correction` P. Another row then takes P, and F2 with `?` restores P.
  - **Impact:** this is the rubric's *Double-booking* class ("one posting matched twice"). It does not reach the ledger, because 0005 requires a chosen match to be "unclaimed by another row" at apply and in the read-back (`0005-beancount-ledger.md:1488`, `:1745`), and the pause (`:1674`) queues the rows meanwhile. It is still a staging state 0005's claim model forbids, and every later command has to resolve it.
  - **Test gap:** C139 (`:1406`) covers only the friendly withdrawal, where nobody has taken the restored entry.
  - **Fix:** make G2 count a claim restored by a withdrawal as taken. A file whose restore collides with another row's claim, live or taken in the same file, exits 5. Add a case for both the two-file and the one-file sequence.
  - **For the human:** 0005 `:1671` says only that clearing "restores the orphaned claim". It does not say what happens if that entry is claimed since. The builder should record that the exit-5 choice goes beyond 0005, as an Open question if needed.

## Checked, no finding

- **Partition:** I enumerated it with a stdlib script in this sandbox (`enum.py`) over the seven axes. 46 table rows cover all 3,360 cells exactly once, with no gap and no overlap. So no decoded decision reaches `decide` without a defined outcome.
- **Stage 1 decode:** `create` versus `confirm` is fixed by the recorded `held_match` (`:689-690`), never by live state. A saved file cannot turn into a create over a live match on a re-read. G3 (`:808-814`) refuses the pending/approved create over a `search` match the review did not show as proposed. Its exemption for skipped and rejected rows is the brief's settled v5 decision 6, so I do not raise it.
- **The confirm double-match:** G2 now requires the confirm's search, re-run under the lock, to find its entry as the only candidate (`:799-802`, C124). This closes iteration 1's "picks between several candidates" finding.
- **Orphaned rows:** stage 1 aborts `a`, `s` and `u` under the offer `orphan`. An orphaned row takes only `x`, or `m` under a review that showed the orphan (`:681`, `:766`). The orphan-gone case exits 5. No path drops an orphaned claim through a create or a skip.
- **Version gate:** iteration 1's over-settled order is gone. `:669-674` leaves the gate's place open, as the new Open question does. The gate still runs before anything is recorded, so "a review generated before a version change is booked" is not reachable.
- **Interim rows:** `unverified`, `applied` and `repaired` accept only `?` or omission, and exit 5 otherwise. This is conservative, records nothing and writes nothing. Whether `apply --from` runs the table is deferred to #204 in an Open question, so per the protocol it is settled.
- **Privacy:** all E6 data is visibly synthetic: payees such as MUSTERMARKT and Zeta Markt, made-up hex IDs and ULIDs, and no IBAN. The new `held_match` record field holds a line ID only, with no memo or document text.
- **Gates:** C4-ci passes (`gate-logs/C4-ci.log`, docs session included). C4-verify is UNVERIFIABLE because the patch is docs-only, as the brief expects. T2 reports that no security-relevant path was touched, which is correct for a spec-only change.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Accept the planned breadth or split it again — ordinary-match decoding, replay semantics and claim reassignment together define what #32 and #194 must implement. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:642`, `brief.md:264`
- [ ] C3 Change — Confirm G4’s file-wide refusal is in scope — replaying a current evidence-only file after an intervening decision can prevent unrelated rows in that file from being recorded. `docs/design/specs/review-file/v1.md:815`, `docs/design/specs/review-file/v1.md:1416`, `brief.md:195`
- [ ] C4 Verification (red→green) — Confirm the binding harness checks before sign-off — independent red→green, docs lint and anchor checks passed, while the named table, ownership, pin and anchor scripts and their outputs were absent from the review bundle. `brief.md:15`, `brief.md:157`, `gate-logs/C4-verify.log:10`
- [ ] C5 Causal adequacy — Make the live-orphan check cover evidence judgements — a saved `?` with `u` on settlement evidence can reach R5 after its claim becomes orphaned, where R5 and §8.2 require exit 5. `docs/design/specs/review-file/v1.md:687`, `docs/design/specs/review-file/v1.md:744`, `docs/design/specs/review-file/v1.md:836`, `docs/design/proposals/draft/0005-beancount-ledger.md:1442`
- [ ] T5 Judgment — Confirm closed and rejected prior art for the affected file — the brief records the merged path history and identifies rejected revisions, while the supplied single-commit copy and bundle leave the closed-work path check unverified. `docs/design/specs/review-file/v1.md:642`, `brief.md:247`
- [ ] Validation — fitness-to-purpose — Confirm the replay and withdrawal rules give the renderer and parser an acceptable user contract, including replacement after skip or rejection and the interim applied-orphan repair gap. `docs/design/specs/review-file/v1.md:1386`, `docs/design/specs/review-file/v1.md:1546`, `docs/design/specs/review-file/v1.md:1585`
- [ ] `v1.md:799-803` (G2, the new "only candidate" clause for a `confirm`) and `v1.md:1391` (C124, second variant) contradict the brief's K2. They also hit the rubric's *Failure granularity* class: "a per-row problem that halts the batch".
- [ ] `v1.md:815-820` (G4) is a third file-level rule. The brief's scope names only "the file-level rules G2 and G3", and (O) allows overrides only by step-4 file-level rules.
- [ ] G4 (`v1.md:815-818`) contradicts the interim statement at `v1.md:1585-1587`: "of these, only `?` and leaving the row out are accepted". It also overrides the interim `applied` `keep` row (`v1.md:779`, `no-op — interim`).
- [ ] **High-class design gap, contained by apply's own check (no ledger harm as specified)**: the withdrawal of a rebind restores a claim without G2. `docs/design/specs/review-file/v1.md:746` (approved / `rebound` / not orphaned / `keep`,`omitted` → "record the withdrawal") together with `:728` ("A `rebound` match gives way to the `matched_entry` … that `human_correction` keeps, which restores the orphaned claim"). G2 (`:793-806`) checks only rows "on which the table records a `confirm` or a `match`". Its file-level accounting covers only "a claim the file releases is free, and one it takes is taken". A claim *restored* by a withdrawal is neither checked nor counted as taken. **Input:** the user's saved file. No attacker is needed, only a natural sequence of edits.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **No tracker record to check the brief against.** This sandbox has only `brief.md`. There is no `notes.json`, no `sources/` and no `dependency-state.json`. So these brief claims cannot be checked against the thread: the problem statement, "#199 and #126 have no tracker comments" (Prior-art), and the ordering "#204 depends on this". The whole design comes from a "Binding input" that lives outside both the bundle and the target (`results/issue_199/brief.md` and its v5/v6 sign-off carry-forwards in autobook-pdca). Every **(S1)** item (K1, K2, (c), (d), A4, G2, G3, "v5 decision 3/6/9", "v6 sign-off (a)/(b)") is named by a label that is never defined in this brief. Do and the reviewers have to read that file to know what K1/K2/(c)/(d)/A4 mean. The brief should either restate those settled rules inline or attach the parent brief to the bundle.
- [ ] **The success criterion cannot catch the failure that sank the last three attempts.** The brief says "v4–v6 used this table shape, and their cell semantics were rejected at sign-off". The only deterministic red→green gates are (T) shape/partition/named cases, (I) interim ownership, and (P) a grep count. All three test **form**, not whether a cell is right. The brief admits this: "Left to judgement: whether each decided cell is *right* against 0005 … Only about a third of the cells are judged here." So a v7 that repeats the v6 semantics turns every gate green. **(O)** ("No sentence … states an outcome the table covers"; "agrees with every unamended #198 rule") is also a reviewer judgement over a 3 360-cell table, with no command behind it. The plan should name a falsifiable check for the settled cells it owns. For example, (T) could assert specific (state, decision) → outcome rows for every S1 item: G2 exit 5, G3 exit 5 on `pending`/`approved` with `Edited = no` and not exit 5 on `skipped`/`rejected`, the orphan-gone `chosen` → exit 5, and v5-d3 `approved`/`search` + `match` with `Same = yes` → `chosen`. Without that, Check cannot be falsified on the very point where earlier attempts failed.
- [ ] **(A) "Only these" amendments conflicts with (P) and (C).** (P) needs zero `#199|i199` hits and has the remaining deferrals point to #204's or #205's issue. That rewrites `v1.md:747` (R6, "**`unverified` rows.** Specified in the next revision (#199).") and `v1.md:1196` (Open question 12, "the next revision ([#199][i199]) takes it"). Neither line is in A5's list (`:41-42`, `:357-360`, `:639`, `:809-811`, `:1300-1311`). (C) also says "R6 … unchanged except by (A)". As written, Do has to break either (A)/(C) or (P). A5 should list `:747`, `:1196` and the `:1333` link definition.
- [ ] **The repointing targets are not resolvable.** (P) and the closing note say "point at #204's issue", "#205's issue", "replaced by link definitions for those issues", "closes its own issue", but no GitHub issue number is given for any of the three children. "#203/#204/#205" look like split/bundle ids, yet the brief also uses `#NNN` for real tracker issues (#198, #199, #201, #32, #194). For a Markdown link to point anywhere, it needs a real `https://github.com/Ralphovi/autobook/issues/N`. If those issues don't exist yet, Do will have to invent numbers or leave dangling links ((6) "Links stay links"). The brief should state the real issue numbers, or say how to resolve them.
- [ ] **The scope is several changes under one title.** Besides "specify R4", the plan also: changes the record shape (A1 `held_match`, a schema change to `reviews.baselines`, which `v1.md:1310-1311` explicitly said v1 would not change); rewrites R1's automatic-match paragraph and the `:338-342` abort bullets (A2); narrows R3's typed-over rule for four row classes (A6 "wide"); adds two file-level refusal rules (G2, G3); adds a normative precedence order; and writes 34+ cases plus interim C13/C14 and Open-question edits. "Difficulty: high" admits it reaches R1, R3, R4, *Conventions*, *Conformance* and *Open questions*. A1 + the R1 paragraph (the `held_match` record fix that closes Open question `:1300-1311`) is a separate fix that can be checked on its own, and could be split out to shrink the review surface. At minimum, the human should accept this breadth knowingly, given six rejected iterations.
- [ ] **The order in precedence step 0 is applied to `decide`, but 0005 states part of it only for `apply`.** The brief's step 0 is lstat/fstat/fstatfs, then the lock, then "the re-check of the file (exit 5), the live batch journal (exit 4) and the version gate (exit 3), in the order 0005 states". 0005 §12 `:2693` orders "Under the lock, **and for `apply` after any journal recovery** (§10.3)". §10.3 `:1679` says only that "`decide` takes the same lock, and refuses while a batch journal exists", and gives no order against the §12 re-check. So for `decide`, the relative order of the exit-5 re-check and the exit-4 journal refusal is not something 0005 states. Under the brief's own rule ("Where 0005 leaves an order open, add an Open question"), that should be an expected Open question, not presented as settled.
- [ ] C1 Spec — Accept the combined R1/R3 decoding and R4 decision scope or reopen planning for the forced split — parser and renderer agreement depends on the proposal recorded with the file, and the rejected iterations are available here only through the brief's prior-art record. `docs/design/specs/review-file/v1.md:351`, `docs/design/specs/review-file/v1.md:644`
- [ ] `v1.md:773` (interim `applied` + `create`/`confirm`/…: exit 5), case C14 at `v1.md:1280`, and the Open question at `v1.md:1566-1574`. The Open question lists what the interim rows "refuse what 0005 allows" as the applied-orphan repair, the no-op retry of an applied **rebind or choice**, and the `unverified` staging-only decisions. It leaves out the ordinary case. 0005 §10.3 step 2 (`0005:1706-1715`) treats `a` on an already-`applied` create or `search` row as normal: such rows are dropped or excluded and reported, "never booked again", and the rest of the file is processed. Under the patched table, line 773 turns the whole file into exit 5 (`v1.md:662-663`). Failing case: E6's F1 is decided and applied, so `b8d1c4` is `applied`. The user then re-saves F1 to decide the still-`pending` `c9e2d5` (`m` on Q), leaving `b8d1c4`'s pre-marked `a` as written. The file is current (`v1.md:1250`), and it aborts with exit 5. The same thing happens to a driver's blind retry of `apply --from F1` after a success it did not see, if `apply --from` runs this table. R4 only ever says "`decide`" (`v1.md:644-648`). The patch deleted R1's only sentence naming "`decide`, then `apply --from`" as the second read (patch hunk at `v1.md:352-361`), and R4 does not say whether `apply`'s recording runs stages 1–2. This touches the rubric's *Idempotency* and *Failure granularity* classes. The brief mandates exit 5 for these interim cells, so the human has to accept this knowingly. The minimum fix is to add this omission to the Open question and to state whether `apply --from` runs the table.
- [ ] `v1.md:797-803` (G3) with C128 (`v1.md:1378`). G3 refuses C127's `a` on a `pending`/`search` row whose `held_match` is `null`, because the create "would clear a match the review did not show as the row's proposal". The same file saved first with `s` (or `x`) and then with `a` gets exactly that create (`v1.md:744`), with P and its identical copy both still in the ledger. So G3's guarantee can be bypassed in two saves of one file. The brief scopes G3 to `pending`/`approved` as v5 decision 6 ("R3 refuses no file"). The patch conforms to the brief, but the rubric's *Double-booking* class applies, so the human should confirm the bypass is intended rather than an accident of the scope.
- [ ] `v1.md:755` / C130 (`v1.md:1380`) / Open question 26 (`v1.md:1537-1541`). The pinned "orphan has gone → exit 5" cell is illustrated on `c9e2d5`, a line of the multi-currency source `Aktiva:Bank:Waehrungskonto` (`v1.md:1221`). §8.2 explicitly exempts "a line of a multi-currency source account (§7)" from "an `m` under a row that is not orphaned aborts" (`0005:1458-1468`). Taken literally, 0005 would record C130's `m` on R as that row's chosen match. Open question 26 frames the exemptions as covering "some rows". In fact every row whose Match is `chosen` got there through one of those exempt paths (a trade screen, an FX confirmation, a multi-currency line, or a rebind), so the pin contradicts the literal text of 0005 for every non-rebind `chosen` row, not for an edge. The pin is the v6 sign-off's own decision (a), so this is not a builder defect. The human should read Open question 26 knowing how wide it is.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the binding harness checks before sign-off — independent red→green, docs lint and anchor checks passed, while the named table, ownership, pin and anchor scripts and their outputs were absent from the review bundle. `brief.md:15`, `brief.md:157`, `gate-logs/C4-verify.log:10`; C5 Causal adequacy — Make the live-orphan check cover evidence judgements — a saved `?` with `u` on settlement evidence can reach R5 after its claim becomes orphaned, where R5 and §8.2 require exit 5. `docs/design/specs/review-file/v1.md:687`, `docs/design/specs/review-file/v1.md:744`, `docs/design/specs/review-file/v1.md:836`, `docs/design/proposals/draft/0005-beancount-ledger.md:1442`; `v1.md:799-803` (G2, the new "only candidate" clause for a `confirm`) and `v1.md:1391` (C124, second variant) contradict the brief's K2. They also hit the rubric's *Failure granularity* class: "a per-row problem that halts the batch".; G4 (`v1.md:815-818`) contradicts the interim statement at `v1.md:1585-1587`: "of these, only `?` and leaving the row out are accepted". It also overrides the interim `applied` `keep` row (`v1.md:779`, `no-op — interim`).; **High-class design gap, contained by apply's own check (no ledger harm as specified)**: the withdrawal of a rebind restores a claim without G2. `docs/design/specs/review-file/v1.md:746` (approved / `rebound` / not orphaned / `keep`,`omitted` → "record the withdrawal") together with `:728` ("A `rebound` match gives way to the `matched_entry` … that `human_correction` keeps, which restores the orphaned claim"). G2 (`:793-806`) checks only rows "on which the table records a `confirm` or a `match`". Its file-level accounting covers only "a claim the file releases is free, and one it takes is taken". A claim *restored* by a withdrawal is neither checked nor counted as taken. **Input:** the user's saved file. No attacker is needed, only a natural sequence of edits.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
