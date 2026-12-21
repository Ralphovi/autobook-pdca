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

Review #199’s draft specification for replacing, withdrawing, and replaying saved review-file decisions, repairing orphaned claims, and handling `unverified` rows.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The renderer and parser have observable R4 and R6 outcomes to implement, including a stale sibling review after group rejection. The document remains a draft (`docs/design/specs/review-file/v1.md:4`, `docs/design/specs/review-file/v1.md:842`, `docs/design/specs/review-file/v1.md:993`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch exposed both missing rules at base lines 639 and 747. The brief’s literal grep missed the capitalized placeholders, while `grep -ni` found both (`brief.md:16`, `docs/design/specs/review-file/v1.md:656`, `docs/design/specs/review-file/v1.md:964`). |
| C3 Change | NEEDS-HUMAN | Confirm the affected path was checked against merged history and closed or rejected work so prior decisions carry forward. The path history in the supplied target contains only synthetic base `0d14f3f`, and the brief names rejected #126 revisions without a file-path query result (`brief.md:61`, `docs/design/specs/review-file/v1.md:7`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether documentation-level verification suffices for this draft. Restoring the patch cleared both placeholders and local docs, spelling, and anchor checks passed. The frozen full gate passed, while the behavioral verifier exited 77 because the patch supplies no test (`gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Specify what withdrawal restores after two provisional repairs of the same applied orphan. The second rebind runs on an `approved` row and keeps the immediately prior match, leaving the original applied snapshot used by C147 without a preservation rule (`docs/design/specs/review-file/v1.md:767`, `docs/design/specs/review-file/v1.md:806`, `docs/design/specs/review-file/v1.md:1499`). |
| T1 Structure | PASS | The single draft spec gives renderer and parser implementers normative sections, synthetic examples, and 150 unique conformance case IDs, including the S2 rejection and retry vector (`docs/design/specs/review-file/v1.md:1052`, `docs/design/specs/review-file/v1.md:1243`, `docs/design/specs/review-file/v1.md:1492`). |
| T2 Shape | PASS | The saved review record fixes which candidate the user saw, with amounts kept as integer cents or exact decimal strings. The frozen threat-model selector found no security-relevant path touched (`docs/design/specs/review-file/v1.md:493`, `docs/design/specs/review-file/v1.md:549`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This draft changes a specification only, and the collection selector found no dependency, test module, or test-environment changes (`docs/design/specs/review-file/v1.md:14`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is absent by design at Check. The contribution gate audits the publish artifacts at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Give an applied match replay one result when a regenerated review has `fx_confirmation` and the recorded entry has `fx_offered: false`. Conventions requires exit 5 without a pre-mark, while R1 and R4 accept the recorded `m` as a no-op (`docs/design/specs/review-file/v1.md:128`, `docs/design/specs/review-file/v1.md:319`, `docs/design/specs/review-file/v1.md:721`, `docs/design/specs/review-file/v1.md:1496`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm Plan decisions 5–8 as narrowed and approve the draft’s choices on which statuses receive pre-marks and which recovery edits are refused. Those choices govern what #32 and #194 will display and accept (`brief.md:12`, `docs/design/specs/review-file/v1.md:1628`, `docs/design/specs/review-file/v1.md:1681`, `docs/design/specs/review-file/v1.md:1703`). |

**Verification evidence.** The case-sensitive grep exited 1 on both trees. The case-insensitive grep exited 0 with two matches on the stashed base and exited 1 with no matches after `git stash pop`. Reading both patched sections confirmed that the required rules replace the placeholders. `git diff --check` passed. The local `nox -s docs typos` run passed, including 178 relative links. An independent heading check resolved all 13 proposal 0005 links. The full local `nox -s gate` run reached docs and spelling, but package-backed sessions stopped because this host could not resolve PyPI. The frozen run completed all eight sessions and reported 2,141 passing tests (`gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`). The review renderer is still a stub in the target (`src/autobook/pipeline/review_file.py:16`).

**Case to add for C5.** Start from C133, edit the rebound entry’s narration again before applying, generate a fresh orphan review, and rebind a second time. Remove the second `m` in the next review. Pin the resulting status, original applied identity, and account pause. C147 covers withdrawal after a single repair (`docs/design/specs/review-file/v1.md:1485`, `docs/design/specs/review-file/v1.md:1499`).

**Case to add for T5.** Adapt C144 by adding an FX candidate so the applied row’s regenerated offer becomes `fx_confirmation`. Keep the recorded match on an ordinary single-currency candidate line. Hand-mark that line and verify the outcome with the entire row left unchanged. This exercises the offer exception absent from the current `no_chosen_match` case (`docs/design/specs/review-file/v1.md:110`, `docs/design/specs/review-file/v1.md:1465`, `docs/design/specs/review-file/v1.md:1496`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_199 (review-file v1, R4 and R6 `unverified`)

Scope: `patch.diff`, a docs-only change to `docs/design/specs/review-file/v1.md`. All line references are to the patched tree at `$PDCA_TARGET`.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **An implicit withdrawal of a "create over an automatic trade match" has no defined effect on the claim, and the literal rule can double-claim an entry.**
  - The create clears `matched_entry` and releases the claim (`v1.md:366-367`).
  - *Implicit withdrawal* then says "an automatic match stays proposed" (`v1.md:744`). It does not say whether the withdrawn row gets `matched_entry` back.
  - The rule that re-checks a claim covers only an `a` confirming an automatic match, or an `m` on a `rejected` or `skipped` row (`v1.md:681-696`). It does not cover a withdrawal back to `pending`.
  - **Failing case.** Run C7 (`v1.md:1359`), which records a create over E. A later `propose` stages `r2`, which claims E while `pending`, as in C31 (`v1.md:1383`). Then a `decide` of any current file omits the row, or lists it `?`. The literal reading restores E as the proposed match, so two pending rows claim E. AGENTS.md forbids exactly this ("two pending rows can never select the same entry"). The other reading leaves a `pending` row proposed as an automatic match with no `matched_entry`, and no rule says what `apply` or the next review does with it.
  - **The regenerated review has the same gap.** `review-file` must write `-` on the proposed match's line (`v1.md:391-392`), and it never pre-marks a `search` match (`v1.md:785`). So the next review cannot show the user's create:
    - saved with the row `?`, it withdraws the create;
    - saved `a`, it silently turns the create into a match on E.
  - **Coverage.** C138 and C139 (`v1.md:1490-1491`) cover only the *same* file read again.
  - **Fix.** State what withdrawal does to the cleared claim, add a case for it, and say what the next review writes for an approved create-over.

- NEEDS-HUMAN [impl] — **The new `m` exception for an `applied` row reads the row's state at parse time, which *Conventions* forbids, and no clause names the exception.**
  - *Conventions* says "The parser judges a file against the offer the review record holds, not against the row's state when the file is parsed" (`v1.md:140-143`).
  - R1 now lets `m` stand "under an `applied` row …, the line that stands for its recorded `matched_entry` alone", whatever `no_chosen_match` or `fx_confirmation` says (`v1.md:324-326`, `332-339`). That exception depends on the row's status at parse time.
  - **Case.** C144 (`v1.md:1496`): exit 0 under `no_chosen_match` because the row is now `applied`. The same file before apply would exit 5.
  - **Fix.** Either amend *Conventions* to name this exception, or move the exception out of the parser into the *Applied rows* step of `decide` (`v1.md:716-727`).

- NEEDS-HUMAN [impl] — **On an `unverified` rebound row, saving the pre-marked `m` unchanged has two conflicting outcomes, and no case covers it.**
  - R6 says replacement does not apply to `unverified` rows (`v1.md:965-966`), and gives `m` as "The chosen match is recorded (R1)" (`v1.md:971`).
  - R1 records `match_source` `rebound` only "for an orphaned row; otherwise `chosen`" (`v1.md:356-357`).
  - R4's pre-marking bullet says `match_source` and `human_correction` "stay as they are" (`v1.md:788-792`).
  - **Failing case.** An `unverified` row with `match_source` `rebound` that is no longer orphaned, pre-marked and saved unchanged:
    - read through R6 and R1, it becomes `chosen`;
    - read through R4, it stays `rebound`.
  - C126 (`v1.md:1478`) covers only an `unverified` row with a chosen match.
  - **Fix.** Pin the precedence in R6's `m` cell and add a rebound variant of C126.

- NEEDS-HUMAN [impl] — **C144's premise is never established: no rule says a review written after apply lists a non-orphaned `applied` row.**
  - *Applied rows* justifies listing an applied row only through an *older* current file, such as an `apply --from` retry (`v1.md:709-711`).
  - *Repairing an applied row* lists one only when it is orphaned (`v1.md:816-818`).
  - C144 (`v1.md:1496`) and question 24 (`v1.md:1628-1632`) both assume that "a later review … lists `4b7a10`, now `applied`, with the offer `no_chosen_match`".
  - **Consequence.** If `review-file` does not list such rows, C144 cannot be built for #32. In that case the parser exception above serves no reachable file, because a retried old file is covered by the pre-marked-line exception or the `orphan` offer.
  - **Fix.** State which `applied` rows `review-file` lists, or drop the exception and C144.

## Evidence

- **Criterion (P): the brief's stated red is false, but the binding check passes.** The brief's grep, `grep -n "specified in the next revision"`, is case-sensitive. On the base (`git show HEAD:…/v1.md`) it **exits 1**, because both placeholders start with a capital S: "**S**pecified in the next revision (#199)" at base `:639` and `:747`. So the literal grep is not red before the fix, and the brief's red→green claim for it is unwarranted. The wording-independent check is binding, and it holds:
  - `grep -in "next revision|later revision|not yet specif|TBD"` finds nothing in the patched file;
  - base `:42`, `:810` and `:1196` were removed (`v1.md:38-40`, `:1053`, `:1543-1545`).

  This needs no rebuild.
- **C4-verify is UNVERIFIABLE (exit 77).** The patch ships no test, and the brief expects this for a docs-only change. `gate-logs/C4-ci.log` shows `docs_links: … 0 broken` and every `nox` session passing. The new anchors are valid slugs of headings in 0005:
  - `s104` → `#104-idempotency` (0005:2076);
  - `s182` → `#182-s2-the-units-side` (0005:3402).

  No `0005…:NNN` line reference appears in `v1.md` (criterion 8). I could not run `check-0005-anchors.py` here because it lives in autobook-pdca. It is a deterministic check, so I am not counting it as a refutation.

## Attempted to refute, could not

- **Point 6 (paused account).** E6 (`v1.md:1327-1345`) is on a multi-currency source, so `m` on `c3d5e7` is legal. C128–C132 cover the brief's four cases, plus the single-currency abort (C132). The pause-comment exclusions are consistent with C119.
- **Point 7 (applied-orphan repair).** C133 and C134 match the brief's fields. C147 now returns the row to `applied`, not `pending`, which closes the previous round's finding. *Applied rows* item 1 comes before item 2. Since an orphaned hand-written entry has no line for its old hash in an `orphan` review, I found no file where the two items conflict.
- **Point 8 (S2 group).** C140 matches the brief. F2 exits 3 because `x` gives each group member a new revision, which agrees with 0005 §10.3 (0005:1652-1656).
- **Earlier-round findings.** Each is now addressed by a rule and a case:
  - `held_match` limited to `search` (`v1.md:371-376`, C146);
  - an account typed over on an `unverified` row (C150);
  - the edited entry retried through `apply --from` (C145);
  - a pre-marked row's `u` and judgement coverage (C127, C149).
- **Rubric classes** (money, ledger writes, privacy, licence). The fixtures are synthetic (Mustermarkt, Zeta Markt), there is no float, and no ledger write is introduced. Nothing was raised.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue #199 (review-file spec, decisions over time)

**Attacker-reachable inputs this diff touches:** none in code. The patch changes only `docs/design/specs/review-file/v1.md`, with no source, test or fixture. It is a design change to how surface 5 of the threat model, *the review file as handed back*, is handled (`.oss-scanner/threat_model.md:503-505`). The review file is a designed-only component (`threat_model.md:401`), so under *Known gaps* (`threat_model.md:799-801`) I reviewed the new normative text as design.

**Result: no findings.** I found nothing that would break a property rated on the threat model's scale.

## What I checked

- **Booking without approval (Critical).** On re-review, `review-file` now pre-marks `m` with a `?` row line, never `a`, and only on rows that are already `approved` or `unverified` and whose match is `chosen` or `rebound` (`v1.md:777-800`). It never pre-marks a `search` match or an `applied` row. A matched row writes nothing to the ledger. So pre-marking cannot put a create into the book that the user did not mark `a`, and it does not widen tier pre-marking (no abstention erosion). A pre-marked `m` whose entry was edited since the review still fails the chosen-match check under the writer lock and aborts with exit 5 (`v1.md:346-350`). Only the recorded `m` of an `applied` row is exempt, and that records nothing (`v1.md:348-350`, `v1.md:709-735`).
- **Double booking or a dropped claim (High).** An implicit or explicit withdrawal never drops a claim that is orphaned when `decide` runs (`v1.md`, *A withdrawn `m`*). Withdrawing a rebind restores the old `matched_entry` and keeps the pause. Withdrawing an applied-row repair returns the row to `applied` with its old `applied_entry`, never to `pending`, so it cannot be re-proposed and created a second time. Taking a released claim again (`x`/`s` then `a`/`m`, or dropping a create's `u`) is checked under the writer lock against other rows' claims and against the predicate, and the parse aborts if either check fails (`v1.md:681-707`; cases C30, C31). An `m` on an `unverified` create aborts unless its write is verifiably gone (R6 table, `v1.md:964+`).
- **Same file read twice (`decide`, then `apply --from`).** The proposed automatic match now comes from the review record's immutable `held_match`, not from the mutable `matched_entry`. A saved file therefore means the same on every read, which closes the earlier open question about the create-over-match `u`.
- **Applied rows.** Only the decision the row was applied with is accepted, and it records nothing. Any other decision aborts. A change still needs `autobook undo` or the orphan repair, and the repair writes nothing to the ledger (C133, C134, C147).
- **`unverified` rows.** Every decision is staging-only and never joins a write batch. A group-aware `x` relinquishes the entries to the user, which matches undo's narrow rule in the threat model (`threat_model.md:437-441`). Typing over an account aborts (C150), so the review file cannot show a destination that differs from what is written.
- **Forging review-file structure.** The only new text `review-file` writes is the `#` pause comment line (`v1.md:827-846`; E6). It is generated text naming the source account, and the parser handles it like any other comment. No memo text is newly echoed, and structure still comes from the parser by ID.
- **Privacy and fixtures.** The examples E4 and E6 use only synthetic merchants (`MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`), synthetic IDs and round amounts. There is no real memo, IBAN or correspondent name. The account names appear only in the local review file.
- **Money, boundary and licence.** Not touched.
- **Test coverage.** The patch ships no executable test. The `C4-verify` gate reports *unverifiable* for that reason, which is expected for a docs-only design change. The spec adds normative cases for the adversarial paths: C13, C14, C28, C31, C33, C47, C48 and C150 are abort or reject cases, not only friendly paths. Executable coverage belongs to the implementing issues (#32, #194, #129).
- **Gates.** `C4-ci` (`nox -s gate`, docs lint included) passed.

No NEEDS-HUMAN items from the security lens.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm the affected path was checked against merged history and closed or rejected work so prior decisions carry forward. The path history in the supplied target contains only synthetic base `0d14f3f`, and the brief names rejected #126 revisions without a file-path query result (`brief.md:61`, `docs/design/specs/review-file/v1.md:7`).
- [ ] C4 Verification (red→green) — Decide whether documentation-level verification suffices for this draft. Restoring the patch cleared both placeholders and local docs, spelling, and anchor checks passed. The frozen full gate passed, while the behavioral verifier exited 77 because the patch supplies no test (`gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Specify what withdrawal restores after two provisional repairs of the same applied orphan. The second rebind runs on an `approved` row and keeps the immediately prior match, leaving the original applied snapshot used by C147 without a preservation rule (`docs/design/specs/review-file/v1.md:767`, `docs/design/specs/review-file/v1.md:806`, `docs/design/specs/review-file/v1.md:1499`).
- [ ] T5 Judgment — Give an applied match replay one result when a regenerated review has `fx_confirmation` and the recorded entry has `fx_offered: false`. Conventions requires exit 5 without a pre-mark, while R1 and R4 accept the recorded `m` as a no-op (`docs/design/specs/review-file/v1.md:128`, `docs/design/specs/review-file/v1.md:319`, `docs/design/specs/review-file/v1.md:721`, `docs/design/specs/review-file/v1.md:1496`).
- [ ] Validation — fitness-to-purpose — Confirm Plan decisions 5–8 as narrowed and approve the draft’s choices on which statuses receive pre-marks and which recovery edits are refused. Those choices govern what #32 and #194 will display and accept (`brief.md:12`, `docs/design/specs/review-file/v1.md:1628`, `docs/design/specs/review-file/v1.md:1681`, `docs/design/specs/review-file/v1.md:1703`).
- [ ] **An implicit withdrawal of a "create over an automatic trade match" has no defined effect on the claim, and the literal rule can double-claim an entry.**
- [ ] **The new `m` exception for an `applied` row reads the row's state at parse time, which *Conventions* forbids, and no clause names the exception.**
- [ ] **On an `unverified` rebound row, saving the pre-marked `m` unchanged has two conflicting outcomes, and no case covers it.**
- [ ] **C144's premise is never established: no rule says a review written after apply lists a non-orphaned `applied` row.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **Settled point 5 adds a withdrawal for `unverified` rows that the tracker and v3 rule out, and gives it no outcome.** The brief says to pre-mark `m` on rows that are "`approved` or `unverified`" and that "Changing it to `-` with the row at `?` is an explicit withdrawal" (brief:80-82). #33 says: "An implicit withdrawal (a row the file omits) applies only to `approved` rows" (sources/issue-33.md:32-33). v3's R6 table gives `?` on an `unverified` row as "No decision is recorded" (v1-draft-iteration-v3.md:565). v3's R4 also defines this same pattern ("the row line is `?` and no candidate line is marked `m`") as an *implicit* withdrawal (v3:455-460). So the brief renames an existing term and extends it to a status where #33 forbids it. It also never says what withdrawing a chosen or rebound match does to an `unverified` row (its claim, its revision, `resolve`). The brief's own rule is that "the source wins" (brief:10), so this has to be resolved one way or the other before Do. The planner should either limit the withdrawal to `approved` rows or add an R6 outcome and a conformance case for the `unverified` version. A related gap: point 5 never says what `review-file` writes on the **row line** of a pre-marked row. v3 R4 has `a` on a chosen or rebound applied row abort (v3:450-451), so `?` versus `a` matters there.
- [ ] **Criterion (P) depends on wording in a bundle that has not been built yet.** dependency-state.json gives #198 as `"state": "PLANNED"`. The target `main` has no `docs/design/specs/` at all (Glob over `$PDCA_TARGET/docs/design/specs/**` finds nothing). The "red on the folded base" half of (P) (brief:22, :27) therefore assumes child-1's builder will use the exact phrase "specified in the next revision". If child-1 words its placeholders differently, (P) is green before this patch even starts, and the brief's only deterministic red→green check becomes vacuous. The fix is to pin the placeholder string in #198's brief, or to restate (P) as "R4 and R6-`unverified` contain no placeholder, whatever its wording".
- [ ] **Point 6's first case may contradict 0005 §8.2 and §18.1 as written.** The case is "an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded" (brief:95). 0005 says "An `m` under a row that is not orphaned aborts the parse — except" trade-screen, §7 FX and multi-currency rows (0005-beancount-ledger.md:1339-1346). It also says that while the account is paused, "no other row of that account can be matched there" (0005:3237-3238). The case never says which of those exceptions the second row falls under. Without that, a conformant parser could correctly exit 5. The case should name the row kind, for example a multi-currency-source line or a trade-screen-queued row. Separately, point 6 requires a `#` comment naming the pause (brief:92), but no conformance case covers it, although the brief says each settled point "needs its conformance case" (brief:76). Criterion (4) as worded will not catch a missing case for it.
- [ ] **The verify citation does not resolve in the target repo.** The Falsifiability and Test-file lines cite `engine/scripts/run-verify.sh:149`, `:156` and `:159` (brief:20, :48). No `run-verify*` exists anywhere under `$PDCA_TARGET` (Ralphovi/autobook). It is presumably in the PDCA harness repo. The brief should name that repo and its commit, or drop the line pins. As written, a reviewer cannot check them against the stated `Repo + branch target`.
- [ ] **The basis for points 5–8 is not in the bundle.** The brief says points 5–8 were settled when "the human rejected v3 to Plan on 2026-12-10" (brief:59), and it closes #199 and refs #126 (brief:61). However, `sources/` contains only #32, #33, 0005, AGENTS.md and the v3 draft. There is no #199 or #126 thread, and no `notes.json` in the inputs. That leaves the binding "Settled points" without a tracker record to check them against. Point 7 does check out against 0005 §8.2 (:1326-1337) and §18.1 (:3235-3236), and point 5's quotes check out against 0005:1338-1339 and :1344-1345. Points 6's "provisional rebind keeps the pause" and 8's F1/F2 vector cannot be traced to a human comment. The human should confirm at sign-off that these are the decisions they made.
- [ ] **The pre-marking is narrower than the §8.2 quote it relies on.** The brief limits pre-marking `m` to `approved`/`unverified` rows (brief:80). The quoted 0005 text says "The candidate line stays in the review file regenerated from it" without naming a status (0005:1338-1339), and §8.2 has the `m` on an already-applied rebound row act as a no-op (0005:1356-1359). If an applied chosen or rebound row is re-reviewed without its `m`, v3 R4 treats it as "change nothing" (v3:449), which is safe. The brief should either say that applied rows are deliberately excluded, or record this as the source-vs-brief open question its own rule calls for (brief:10).
- [ ] C1 Spec — Confirm the affected-path prior-art search before treating #199 as the only remaining work. The brief records rejected #126 rounds and predecessor #198, but the path history returns only the synthetic base and there is no remote or frozen merged/closed PR search to corroborate it (`brief.md:61`, `brief.md:63`).
- [ ] C3 Change — Confirm that #199 may extend the immutable review baseline and change when R5 keeps an unrelated judgement, since these affect both #32 and #194 and the brief otherwise preserves child-1’s contracts (`brief.md:21`, `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:866`).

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether documentation-level verification suffices for this draft. Restoring the patch cleared both placeholders and local docs, spelling, and anchor checks passed. The frozen full gate passed, while the behavioral verifier exited 77 because the patch supplies no test (`gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Specify what withdrawal restores after two provisional repairs of the same applied orphan. The second rebind runs on an `approved` row and keeps the immediately prior match, leaving the original applied snapshot used by C147 without a preservation rule (`docs/design/specs/review-file/v1.md:767`, `docs/design/specs/review-file/v1.md:806`, `docs/design/specs/review-file/v1.md:1499`).; T5 Judgment — Give an applied match replay one result when a regenerated review has `fx_confirmation` and the recorded entry has `fx_offered: false`. Conventions requires exit 5 without a pre-mark, while R1 and R4 accept the recorded `m` as a no-op (`docs/design/specs/review-file/v1.md:128`, `docs/design/specs/review-file/v1.md:319`, `docs/design/specs/review-file/v1.md:721`, `docs/design/specs/review-file/v1.md:1496`).; **An implicit withdrawal of a "create over an automatic trade match" has no defined effect on the claim, and the literal rule can double-claim an entry.**; **The new `m` exception for an `applied` row reads the row's state at parse time, which *Conventions* forbids, and no clause names the exception.**; **On an `unverified` rebound row, saving the pre-marked `m` unchanged has two conflicting outcomes, and no case covers it.**; **C144's premise is never established: no rule says a review written after apply lists a non-orphaned `applied` row.**. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
