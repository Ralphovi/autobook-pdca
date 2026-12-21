# Result — issue 199 / review-file-spec-decisions-over-time

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In the patched tree:
  - **(3)** R4 and R6's `unverified` part are normative subsections. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
  - **(4)** Conformance adds E4 inline and extends child-1's case table. Every case named under *Design* below maps to R4 or R6. A case named there and missing from the table fails this criterion.
  - **(P)** `grep -n "specified in the next revision" docs/design/specs/review-file/v1.md` finds nothing. #198's criterion (3) pins that exact placeholder string ("specified in the next revision (#199)"), so the grep is red on the folded base. The grep is backed by a reviewer check that does not depend on wording: R4 and R6-`unverified` hold no placeholder or deferral to a later revision, whatever its phrasing. If #198 lands with other wording, the grep alone does not establish red, and the reviewer check is binding.
  - **(5)** No R4/R6 text restates the row format, split lines, statuses in general, the header or the stale-review refusal. Apply-side consequences, such as queueing in a paused account, get one sentence and a pointer to the writer part.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** 0005 is cited by section anchor only.
  - child-1's R1, R2, R3, R5, R6-FX, Conventions and cases are unchanged, except where a point below explicitly amends them. Any such amendment is listed in `build-notes.md`.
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

Review #199’s draft specification for replacing, withdrawing, and replaying saved review-file decisions, including orphan repair and unverified trade groups.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | #199 defines the observable R4 and R6 outcomes and keeps the writer and stabilization in separate work, so #32 and #194 have a bounded contract to implement (`brief.md:14`, `brief.md:30`, `brief.md:78`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the folded base had both unresolved requirements. A case-insensitive search found the capitalized placeholders at base lines 639 and 747, and direct reading confirmed both were deferrals (`docs/design/specs/review-file/v1.md:666`, `docs/design/specs/review-file/v1.md:1011`). |
| C3 Change | PASS | The patch stays in the draft spec and gives the requested transitions observable outcomes. The S2 vector includes an omitted sibling, revised rows, a stale-file refusal, and an unchanged ledger (`docs/design/specs/review-file/v1.md:4`, `docs/design/specs/review-file/v1.md:889`, `docs/design/specs/review-file/v1.md:1539`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether documentation evidence suffices for this draft. Restoring the patch cleared both placeholders and local docs, spelling, and anchors passed. Frozen CI passed, and the behavior verifier exited 77 because the patch supplies no test (`gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the applied-row rule compare the decision expressed by the current file with the decision actually applied. A C156 file's create can be accepted as a replay of a C139 automatic match, leaving the operator with a successful exit for a different decision (`docs/design/specs/review-file/v1.md:731`, `docs/design/specs/review-file/v1.md:1538`, `docs/design/specs/review-file/v1.md:1555`). |
| T1 Structure | PASS | R4 and R6 separate decision rules from examples, and E4 points to uniquely numbered conformance cases that can be used by both renderer and parser implementers (`docs/design/specs/review-file/v1.md:1290`, `docs/design/specs/review-file/v1.md:1394`, `docs/design/specs/review-file/v1.md:1443`). |
| T2 Shape | PASS | The fixtures are visibly synthetic and all 13 links to proposal 0005 resolve to section anchors. The changed file falls outside the threat-model gate's trigger (`docs/design/specs/review-file/v1.md:1292`, `docs/design/specs/review-file/v1.md:1790`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This draft introduces no executable path. Calling the target's review-file entry point reached its stub and raised `NotImplementedError` (`src/autobook/pipeline/review_file.py:16`). |
| T4 Contribution | N/A | The contribution gate deferred because the PR description had yet to be drafted. It audits the contribution artifacts at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Specify and cover replay of the original orphan file after it rebinds an `unverified` row. Losing the rebound state or overwriting its correction on replay puts the account pause and recovery history at risk (`docs/design/specs/review-file/v1.md:362`, `docs/design/specs/review-file/v1.md:847`, `docs/design/specs/review-file/v1.md:1018`, `docs/design/specs/review-file/v1.md:1556`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the settled Plan decisions 5–8 against the rejected #126 iterations and decide whether the draft gives #32 and #194 a consistent contract for replay, repair, and recovery (`brief.md:12`, `brief.md:61`, `docs/design/specs/review-file/v1.md:1682`). |

### Decision traces

- **C5 — Automatic match versus create on an applied row.** Start with C7 in file F1, which records a create over the proposed automatic match. Generate F2 as in C156 and save it with `a` and every candidate at `-`. Return to F1, remove its `u` as in C139, and apply F1's automatic match. Then decide F2. Both files can still be current because no row revision changed. R1 decodes F2's `a` as a create because F2 has no held match. R4 lists `a` alone as sufficient for a replay of an applied automatic match, but its final rule requires exit 5 for a different decision. The conformance case should distinguish the exact retry from F2's create request. (`docs/design/specs/review-file/v1.md:371`, `docs/design/specs/review-file/v1.md:724`, `docs/design/specs/review-file/v1.md:747`, `docs/design/specs/review-file/v1.md:1406`, `docs/design/specs/review-file/v1.md:1538`, `docs/design/specs/review-file/v1.md:1555`.)
- **T5 — Replay of the original unverified rebind.** Take an `unverified` matched row whose entry was edited. Generate the orphan review, mark its candidate `m`, decide it, and decide the same file again. The first decision keeps the row `unverified` and records `rebound`. The original file carries the orphan offer and the user's mark, while C157 exercises a regenerated file with a pre-mark. R6 preserves the rebound only for the pre-marked form, R1 normally records `chosen` when the claim is no longer orphaned, and reading R4's orphan rule by the original offer can replace the correction again. State what the exact retry preserves, including the pause, and pin the case. (`docs/design/specs/review-file/v1.md:362`, `docs/design/specs/review-file/v1.md:837`, `docs/design/specs/review-file/v1.md:847`, `docs/design/specs/review-file/v1.md:1018`, `docs/design/specs/review-file/v1.md:1556`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`.)
- **T5 — Pre-marked exception in a paused account.** R4's pause paragraph says an `m` under `no_chosen_match` aborts. C119–C120 explicitly keeps the account paused and accepts a pre-marked `m` under that offer. Carry the R1 exception into the pause paragraph so implementations following either section accept the same file. (`docs/design/specs/review-file/v1.md:320`, `docs/design/specs/review-file/v1.md:880`, `docs/design/specs/review-file/v1.md:1518`.)

### Review evidence

- The literal lowercase grep returned 1 on both trees. The case-insensitive check found the two capitalized placeholders and the introductory deferral with the patch stashed, then returned 1 with no matches after the patch was restored. The restored diff matched the supplied patch byte for byte.
- Local `nox -s docs typos` passed. The independent anchor check resolved all 13 proposal links against their headings. The full local gate reached dependency installation but could not resolve PyPI. The frozen CI run shows 2,141 tests passed, with one optional GnuCash test skipped and 15 deselected, and all eight sessions succeeded. The collection gate skipped collection because no test, dependency, or testenv file changed. (`gate-logs/C4-ci.log:95`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:10`.)
- The folded copy has one synthetic base commit. I checked the exact path `docs/design/specs/review-file/v1.md` against the changed-file lists of all 62 closed GitHub PRs returned for the repo, which covers merged and closed-unmerged PRs. None touched it. The #126 thread contained only the triage bot comment and #199 had no comments. The rejected #126 iterations are reported in the brief, so their coverage and the later Plan decisions still need human confirmation. (`brief.md:12`, `brief.md:61`.) [Closed PRs](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed) · [#126](https://github.com/Ralphovi/autobook/issues/126) · [#199](https://github.com/Ralphovi/autobook/issues/199)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue #199 (R4 and R6 `unverified` in `review-file/v1.md`)

Paths and lines are from the patched target, `docs/design/specs/review-file/v1.md` (shortened to `v1.md`), unless named otherwise.

## Evidence

- **The (P) grep does not go red on the base. Only a case-insensitive grep goes from red to green.** `git show HEAD:docs/design/specs/review-file/v1.md | grep -c "specified in the next revision"` gives `0`. Both base placeholders begin with a capital S: "**S**pecified in the next revision (#199)" (base `:639` and `:747`). `grep -ic` gives 2 on the base and 0 after the patch. So the brief is wrong to say that "the grep is red on the folded base". The brief's fallback applies, and the wording-independent reviewer check is the binding one. I ran that check. After the patch, nothing in `v1.md` matches `next revision`, `#199` or `i199`. R4 (`v1.md:666-893`) and R6 `unverified` (`v1.md:1010-1043`) contain no deferral. The one remaining "not defined yet" is at `v1.md:1307`. It is in E4's prose, is about how S2 shows its rows, and is outside the scope of #199. This is not a refutation; it only corrects the evidence claim.
- **C4-verify exited 77 because the patch is docs-only** (`gate-logs/C4-verify.log`). That was expected and is not evidence against the fix. C4-ci passed on the patched tree (`gate-logs/C4-ci.log`, `exit: 0`, `docs: success`). I also ran `docs_links.py` (0 broken out of 178) and `lint_docs.py` (OK) on `$PDCA_TARGET`. The new anchors `[s104]` and `[s182]` resolve to `0005:2076` (§10.4) and `0005:3402` (§18.2). No `0005:<line>` citation appears.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **A chosen match whose entry is edited after the review but before `decide`, with the `m` moved to another candidate, has three conflicting outcomes, and no case pins one.** The failing case:
  1. A trade-screen row (offer `full`) is `approved` with a chosen match P.
  2. Its next review pre-marks P and also shows candidate Q.
  3. The user edits P in the ledger, so the claim is orphaned when `decide` runs. The record's offer is still `full`.
  4. The user saves the file with `m` moved from P to Q.

  The spec gives three answers:
  - `v1.md:685-686` (*Replacement*): Q replaces the match, with `match_source` `chosen`, and P is cleared.
  - `v1.md:362-364` (R1): "`rebound` for an orphaned row, with the rest of [§8.2]'s rebind". So the outcome is `rebound`, P goes to `human_correction`, and the pause stays until apply (`0005:1674-1675`).
  - `v1.md:784-788` (*A withdrawn `m`*): a withdrawal "MUST NOT drop" the orphaned claim, and the row "keeps `matched_entry`". That rule covers "given another decision" too.

  It also matters whether `v1.md:687-688` ("an orphaned row only those of *Orphaned rows*") means the row's state or the record's offer. *Orphaned rows* (`v1.md:836`) is keyed on the record's offer `orphan`.

  The difference is not cosmetic. Under the `chosen` reading, the pause ends at `decide`, and a later file that withdraws Q clears it and restores nothing (`v1.md:792-793`). The edited P′ is then unclaimed and unpaused, and a later line can match it. That is the "two payments would become one entry" that §8.2 pauses the account to prevent (`0005:1423-1427`).

  The same gap exists for a `rebound` row whose entry is edited again before `decide`, with `m` on another line. `v1.md:680` covers only "not orphaned". §8.2 says "A different candidate under a rebound row aborts" (`0005:1479`), while the orphan rule says `m` rebinds (`0005:1445`). C143 (`v1.md:1542`) covers only omission and `?`.

  Fix: state which rule wins when the claim is orphaned at `decide` time but the record's offer is not `orphan`, and add a case for `m` and one for `x`.
- NEEDS-HUMAN [impl] — **Two R6 abort rules are given to the parser but need staging state. That contradicts the rule this round added to *Conventions*.** `v1.md:143-148` now says "Whether a mark is legal under a row is decided by the file and its review record alone (R1: the offer, `fx_offered` and `held_match`)". Two R6 rules contradict it:
  - `v1.md:1019`: "The parser MUST abort if the same file marks `a` or `m` on one of them". Group membership is whatever `resolve` would decide together (`0005:2234`). It is not in the review record.
  - `v1.md:1029`: "The parser MUST abort where the file types over the account of an `unverified` row". The record has no status. The offers at `v1.md:100-138` include no `unverified` offer, and R3's record fields (`v1.md:561-566`) hold no status. Under the parse rule as written, C150 (`v1.md:1550`) has record offer `full`, so R3's *A destination typed over* would apply.

  The exit code is 5 either way, so the observable outcome is the same. What differs is which component owns the rule (#194's parser or #32/`decide`), and *Conventions* is now false as stated. Iteration 2 raised this same class of defect for applied rows, and it was fixed there but not here. Fix: write "`decide` MUST abort" at `:1019` and `:1029`, or add the status and group to the record.
- NEEDS-HUMAN [impl] — **An account typed over beside `x` on an `unverified` row aborts, though the stated reason says `x` makes the edit moot (low severity).** `v1.md:1029-1035` aborts "whatever the row line says", which includes `x`. Its own reason then lists "`x` rejects the row" with the outcomes the edit cannot be carried by, yet a rejected row needs no destination. The failing case: E4 with `33bb44`'s account typed over and `x` on its row line. By the rule this exits 5. By the reason, the `x` should be recorded. C150 (`v1.md:1550`) tests `a`, `a` and `?`, not `x`. Fix: either exempt `x` or justify the abort, and add the `x` variant to C150.

## Attempted and could not refute

- **S2 group rejection (point 8, C140 at `v1.md:1534`).** F1's `x` gives each group row a new revision, which matches `0005:1653-1656`. So F2 is refused with exit 3 under §10.3's revision check (`0005:1641-1646`), and nothing is written. This holds.
- **Replay of an applied row with the file it was applied from (C144, C145, C152).** *Applied rows*, item 1 (`v1.md:731-742`), puts the no-op before the repair and before the chosen-match check. The legality of the `m` comes from the file's own record, because its `held_match` names the pre-marked line. That matches §8.2's retry no-op (`0005:1475-1478`). I found no file that is current, lists an `applied` and non-orphaned row, and was written after the apply: apply does not change a row's revision, and `review-file` does not list such a row (`v1.md:719-722`).
- **Withdrawal of an applied-orphan repair, including after a second rebind (C147, C153, C154).** `human_correction` is kept whole across the second rebind (`v1.md:850-857`), so the row's `applied_entry` survives. The row that is restored is orphaned, so the pause holds and no double claim is possible. The case where the C133 file is re-read after C147 goes through *Applied rows*, item 2, as a new repair, which is consistent.
- **Withdrawal of a create over an automatic trade match (C155, C156).** The released claim is not taken back. A later `a` from the old file, whose `held_match` is `search`, re-runs *A claim taken again* (`v1.md:691-706`), so an intervening `r2` keeps its claim.
- **Removing a pre-marked `m` on an `unverified` row (C125).** Nothing is recorded. The R5 change (`v1.md:957-964`) keeps any review record's `unrelated` unchanged. This is consistent with `0005:1668-1670`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): review-file spec R4 / R6-`unverified` (#199)

**Attacker-reachable inputs this diff touches:** none directly. The patch changes only `docs/design/specs/review-file/v1.md` and has no code. It specifies how `decide` and `review-file` treat **the review file as handed back** (threat model, *Where untrusted input enters*, item 5), so I reviewed it as a design-level finding surface (*Known gaps*: "a finding against a designed-only one is a finding against the design"). I rated against `.oss-scanner/threat_model.md` *What must hold* and *How we rate severity*.

## Findings

No security finding. I checked the following against the patched target:

- **No booking without approval / approved = written.**
  - A reapproval `a` on an `unverified` row is staging-only and never joins a write batch (`docs/design/specs/review-file/v1.md:1011`; C44 `:1443`, C126, C157).
  - An account typed over on an `unverified` row aborts with exit 5. It is never recorded as a destination that differs from the written entry (`v1.md:1029`; C150 `:1549`).
  - A pre-marked `m` is approval of a *match*, so nothing is written. The row line stays `?`, never `a` (`v1.md:815`).
- **Pre-mark exception and file/memo forgery.**
  - `m` on a line that `no_chosen_match` / `fx_confirmation` would otherwise bar is accepted only on the line named by the review record's `held_match` (`v1.md:323`, `:564`). `held_match` is fixed at `review-file` time and never changes afterwards.
  - The exception comes from staging, never from file text, comments or the account column. So memo text echoed in the file cannot widen it.
  - `decide` still applies 0005 §8.2's chosen-match conditions under the lock (predicate passes, unclaimed by another row, fingerprint unchanged; 0005 `:1468-1471`). So an old file replayed after the state changed cannot take a claimed entry.
- **Double-booking / claims.**
  - A released claim is taken again only after a check under the lock (`v1.md:691`; C31 `:1430`).
  - Withdrawing a create over an automatic trade match deliberately does not take the claim back (`v1.md:752`; C155 `:1554`), so no entry can end up claimed by two rows.
  - `m` on an `unverified` create whose entry is still written aborts (C141 `:1540`).
- **Idempotency on a retried `apply --from`.**
  - A listed `applied` row is a no-op on its recorded decision. Any other decision aborts (`v1.md:719`), so a retry cannot create the row again (C32, C34, C145 `:1544`).
  - Withdrawing an applied-orphan repair puts back the exact pre-repair staging state and writes nothing to the ledger (C147 `:1546`, C153/C154).
- **Stale reviews after a group rejection.** A group-aware `x` gives every member a new revision, so an older review that approves a sibling is refused with exit 3 (C47 `:1446`, C140 `:1539`).
- **Pause comment.** The `#` line is written by `review-file`, names only the account, and the parser never reads it (`v1.md:874`). No memo, IBAN or document content is involved.
- **Fixtures.** E4 and E6 (`v1.md:1290`, `:1374`) use only synthetic payees (MUSTERMARKT, ZETA MARKT, KAUF MUSTER ETF) and synthetic ULIDs. No IBANs and no real data.
- **Privacy / boundary / money.** No surface touched. The diff introduces no float, no model or remote path, and no new write target.

## Test coverage of the adversarial cases

This is a docs-only patch. As the brief expects, C4-verify is UNVERIFIABLE (`gate-logs/C4-verify.log`) and C4-ci passed (`gate-logs/C4-ci.log`). The conformance table already includes the hostile and unhappy paths, not just the friendly ones:

- claim taken by another row: C31, C155
- replayed and stale files: C144, C145, C140
- typed-over destination: C150
- write not verifiably gone: C141

Turning these into tests is #32's and #194's job. That is not a finding against this patch.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether documentation evidence suffices for this draft. Restoring the patch cleared both placeholders and local docs, spelling, and anchors passed. Frozen CI passed, and the behavior verifier exited 77 because the patch supplies no test (`gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Make the applied-row rule compare the decision expressed by the current file with the decision actually applied. A C156 file's create can be accepted as a replay of a C139 automatic match, leaving the operator with a successful exit for a different decision (`docs/design/specs/review-file/v1.md:731`, `docs/design/specs/review-file/v1.md:1538`, `docs/design/specs/review-file/v1.md:1555`).
- [ ] T5 Judgment — Specify and cover replay of the original orphan file after it rebinds an `unverified` row. Losing the rebound state or overwriting its correction on replay puts the account pause and recovery history at risk (`docs/design/specs/review-file/v1.md:362`, `docs/design/specs/review-file/v1.md:847`, `docs/design/specs/review-file/v1.md:1018`, `docs/design/specs/review-file/v1.md:1556`).
- [ ] Validation — fitness-to-purpose — Confirm the settled Plan decisions 5–8 against the rejected #126 iterations and decide whether the draft gives #32 and #194 a consistent contract for replay, repair, and recovery (`brief.md:12`, `brief.md:61`, `docs/design/specs/review-file/v1.md:1682`).
- [ ] **A chosen match whose entry is edited after the review but before `decide`, with the `m` moved to another candidate, has three conflicting outcomes, and no case pins one.** The failing case:
- [ ] **Two R6 abort rules are given to the parser but need staging state. That contradicts the rule this round added to *Conventions*.** `v1.md:143-148` now says "Whether a mark is legal under a row is decided by the file and its review record alone (R1: the offer, `fx_offered` and `held_match`)". Two R6 rules contradict it:
- [ ] **An account typed over beside `x` on an `unverified` row aborts, though the stated reason says `x` makes the edit moot (low severity).** `v1.md:1029-1035` aborts "whatever the row line says", which includes `x`. Its own reason then lists "`x` rejects the row" with the outcomes the edit cannot be carried by, yet a rejected row needs no destination. The failing case: E4 with `33bb44`'s account typed over and `x` on its row line. By the rule this exits 5. By the reason, the `x` should be recorded. C150 (`v1.md:1550`) tests `a`, `a` and `?`, not `x`. Fix: either exempt `x` or justify the abort, and add the `x` variant to C150.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **Settled point 5 adds a withdrawal for `unverified` rows that the tracker and v3 rule out, and gives it no outcome.** The brief says to pre-mark `m` on rows that are "`approved` or `unverified`" and that "Changing it to `-` with the row at `?` is an explicit withdrawal" (brief:80-82). #33 says: "An implicit withdrawal (a row the file omits) applies only to `approved` rows" (sources/issue-33.md:32-33). v3's R6 table gives `?` on an `unverified` row as "No decision is recorded" (v1-draft-iteration-v3.md:565). v3's R4 also defines this same pattern ("the row line is `?` and no candidate line is marked `m`") as an *implicit* withdrawal (v3:455-460). So the brief renames an existing term and extends it to a status where #33 forbids it. It also never says what withdrawing a chosen or rebound match does to an `unverified` row (its claim, its revision, `resolve`). The brief's own rule is that "the source wins" (brief:10), so this has to be resolved one way or the other before Do. The planner should either limit the withdrawal to `approved` rows or add an R6 outcome and a conformance case for the `unverified` version. A related gap: point 5 never says what `review-file` writes on the **row line** of a pre-marked row. v3 R4 has `a` on a chosen or rebound applied row abort (v3:450-451), so `?` versus `a` matters there.
- [ ] **Criterion (P) depends on wording in a bundle that has not been built yet.** dependency-state.json gives #198 as `"state": "PLANNED"`. The target `main` has no `docs/design/specs/` at all (Glob over `$PDCA_TARGET/docs/design/specs/**` finds nothing). The "red on the folded base" half of (P) (brief:22, :27) therefore assumes child-1's builder will use the exact phrase "specified in the next revision". If child-1 words its placeholders differently, (P) is green before this patch even starts, and the brief's only deterministic red→green check becomes vacuous. The fix is to pin the placeholder string in #198's brief, or to restate (P) as "R4 and R6-`unverified` contain no placeholder, whatever its wording".
- [ ] **Point 6's first case may contradict 0005 §8.2 and §18.1 as written.** The case is "an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded" (brief:95). 0005 says "An `m` under a row that is not orphaned aborts the parse — except" trade-screen, §7 FX and multi-currency rows (0005-beancount-ledger.md:1339-1346). It also says that while the account is paused, "no other row of that account can be matched there" (0005:3237-3238). The case never says which of those exceptions the second row falls under. Without that, a conformant parser could correctly exit 5. The case should name the row kind, for example a multi-currency-source line or a trade-screen-queued row. Separately, point 6 requires a `#` comment naming the pause (brief:92), but no conformance case covers it, although the brief says each settled point "needs its conformance case" (brief:76). Criterion (4) as worded will not catch a missing case for it.
- [ ] **The verify citation does not resolve in the target repo.** The Falsifiability and Test-file lines cite `engine/scripts/run-verify.sh:149`, `:156` and `:159` (brief:20, :48). No `run-verify*` exists anywhere under `$PDCA_TARGET` (Ralphovi/autobook). It is presumably in the PDCA harness repo. The brief should name that repo and its commit, or drop the line pins. As written, a reviewer cannot check them against the stated `Repo + branch target`.
- [ ] **The basis for points 5–8 is not in the bundle.** The brief says points 5–8 were settled when "the human rejected v3 to Plan on 2026-12-10" (brief:59), and it closes #199 and refs #126 (brief:61). However, `sources/` contains only #32, #33, 0005, AGENTS.md and the v3 draft. There is no #199 or #126 thread, and no `notes.json` in the inputs. That leaves the binding "Settled points" without a tracker record to check them against. Point 7 does check out against 0005 §8.2 (:1326-1337) and §18.1 (:3235-3236), and point 5's quotes check out against 0005:1338-1339 and :1344-1345. Points 6's "provisional rebind keeps the pause" and 8's F1/F2 vector cannot be traced to a human comment. The human should confirm at sign-off that these are the decisions they made.
- [ ] **The pre-marking is narrower than the §8.2 quote it relies on.** The brief limits pre-marking `m` to `approved`/`unverified` rows (brief:80). The quoted 0005 text says "The candidate line stays in the review file regenerated from it" without naming a status (0005:1338-1339), and §8.2 has the `m` on an already-applied rebound row act as a no-op (0005:1356-1359). If an applied chosen or rebound row is re-reviewed without its `m`, v3 R4 treats it as "change nothing" (v3:449), which is safe. The brief should either say that applied rows are deliberately excluded, or record this as the source-vs-brief open question its own rule calls for (brief:10).
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Confirm the affected-path prior-art search before treating #199 as the only remaining work. The brief records rejected #126 rounds and predecessor #198, but the path history returns only the synthetic base and there is no remote or frozen merged/closed PR search to corroborate it (`brief.md:61`, `brief.md:63`).
- [ ] C3 Change — Confirm that #199 may extend the immutable review baseline and change when R5 keeps an unrelated judgement, since these affect both #32 and #194 and the brief otherwise preserves child-1’s contracts (`brief.md:21`, `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:866`).
- [ ] C3 Change — Confirm the affected path was checked against merged history and closed or rejected work so prior decisions carry forward. The path history in the supplied target contains only synthetic base `0d14f3f`, and the brief names rejected #126 revisions without a file-path query result (`brief.md:61`, `docs/design/specs/review-file/v1.md:7`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): Rejected after 3 rounds without converging (18 → 18 → 14 open items; patch 45 → 56 → 65 KB). Nearly every finding is a precedence conflict: two or three prose rules (R1, R4 sub-sections, R6, Conventions) all apply to one case and nothing says which wins. Each rebuild added rules/exceptions, which created new overlaps. Re-plan to solve the rules, not to add more prose: make the core of R4/R6-unverified a normative decision table over (row status × claim state orphaned/rebound × recorded offer × mark m/a/x/?/-/u × file current/replay × account paused), each cell with exactly one outcome (recorded X / exit 5 / exit 3), plus an explicit precedence order for any prose that remains. Done = the table covers every cell; a reviewer finding must name a cell that is missing or has two outcomes. The table must settle this round's open cases: old-file create vs replay of an automatic match (C156/C139); replay of the original orphan file after an unverified rebind; a chosen match orphaned at decide with m moved to another candidate (and x); parser-vs-decide ownership of the R6 aborts (must not contradict Conventions); x beside a typed-over account on an unverified row; the pre-mark exception in a paused account. Consider splitting along the table (e.g. replacement/withdrawal/pre-mark · applied+orphaned+pause · unverified+S2) only if the cells partition cleanly; the rows are shared, so the table comes first. Fix criterion (P): the exact-case grep misses the capitalised base placeholder — make it case-insensitive or drop it.
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Prose specs of state machines don't converge under adversarial review (issue_199: 3 rounds, findings were rule-precedence conflicts); have Plan author such briefs as decision tables with a "table covers every cell" done-criterion.
