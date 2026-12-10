# Result — issue 92 / accept-proposal-0004

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: #92 tracks draft proposal 0004, *Rules first — mined from history*. Its acceptance rule is "accepted when R1's report exists" (0004 header `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:32-33`; proposals README `docs/design/proposals/README.md:54`).
  - R1 has reported. #181 records the result and the decision (**proceed**) in 0004's new `## R1 result` section and in ch.9's order-3 row; this bundle builds on that. Precondition 0 below checks that this has landed on the base; it does not take it from this brief.
  - **#178 vs #181.** The maintainer's comment on #92 (2026-12-09) maps R1 → #178. #178 is R1's *implementation*, rule mining in the backtest. It closed as completed on 2026-12-09 via PR #187. The acceptance rule needs R1's *report*, and that is #181: the run on real history, with the decision recorded. Both are needed, and only #181 produces the report. The PR body names both.
  - The human decided at Plan (2026-12-09) to **accept 0004** and close #92.
  - On `main` (`2417b5a`), 0004 is still `status: draft` in `draft/`; `accepted/` does not exist yet, and the README's *Accepted* table says "None yet." (`docs/design/proposals/README.md:26-28`).

  ADR-0004 defines acceptance (`docs/design/adr/0004-proposal-and-spec-process.md:37-38`): "The file moves from `draft/` to `accepted/` and `status:` becomes `accepted` in the same change." After that the file is frozen (`:44`; `.github/workflows/docs-immutability.yml`). ADR-0004 is itself `status: Proposed` (`docs/design/adr/0004-proposal-and-spec-process.md:4`; `docs/design/adr/README.md:54`), so this is the first proposal accepted under a process ADR that is not yet accepted. CI already enforces its move-and-freeze rule, so the bundle follows it. Accepting ADR-0004 stays out of scope. Graduation criteria 2–4 (R2 #179, rules file #42) are what makes the proposal *implemented* later, not what makes it accepted: the template defines graduation as "how do we know it is done" (`docs/design/templates/proposal.md:46-49`).
- Success criterion: With the patch applied on top of #181's result, each point below holds. Check verifies by the commands named and by reading. **The base** throughout is the wave base this bundle builds on: `main` with #181 folded in, which the verify script receives as `$PDCA_VERIFY_BASE`, or as `$PDCA_BASE` if set; `engine/scripts/run-verify.sh:72` gives the precedence. It is **never bare `origin/main`**, which lacks #181's section.
  0. **Precondition: the base records R1 and the decision to proceed.** Before editing, Do runs these on the base:
     - `git grep -n "^## R1 result$" -- docs/design/proposals/draft/0004-rules-first-mined-from-history.md` returns exactly one line.
     - `git grep -nF "**Decision: proceed.**" -- docs/design/proposals/draft/0004-rules-first-mined-from-history.md` returns exactly one line.
     - `git grep -n "tracked in #92" -- docs/design/architecture/09-build-order-and-roadmap.md` returns exactly `:46`.

     If any of these fails, Do **stops and changes nothing**, and writes the mismatch to `build-notes.md`. That covers #181 not folded, its wording differing, or a decision other than *proceed*. This bundle must not freeze 0004 on a decision the base does not record. Do cites the heading line and the ch.9 clause it actually found, with `path:line` on the base, and edits those. It does not edit strings copied from this brief.
  1. **The move, in one change, body untouched.**
     - `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` exists, and `draft/0004-rules-first-mined-from-history.md` does not.
     - Its front matter has `status: accepted`, with no comment on that line.
     - In `patch.diff`, which is a diff against the base, the 0004 entry is a rename (`rename from …draft/0004…` / `rename to …accepted/0004…`). Its only `-`/`+` content lines are the one `status:` line. The whole body is therefore byte-identical to the base, including #181's `## R1 result` section and the header's "It is accepted when R1's report exists". The equivalent command is `git diff -M "$base" -- <draft path> <accepted path>`, with `$base` as defined above.
  2. **No link to the old path remains.** `git grep -n -E "draft/0004-rules-first-mined-from-history|\]\(0004-rules-first-mined-from-history" -- .` returns nothing. Each former reference now targets the accepted file:

     | Site | New target |
     |---|---|
     | `.github/ISSUE_TEMPLATE/enhancement.yml:28` | absolute GitHub URL, `…/blob/main/docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` |
     | `.oss-scanner/threat_model.md:9` | `../docs/design/proposals/accepted/0004-…md` |
     | `README.md:24` | `docs/design/proposals/accepted/0004-…md` |
     | `README.md:143` | both the link text and the target |
     | `docs/design/README.md:51`, `:98` | `proposals/accepted/0004-…md` |
     | `docs/design/architecture/01-introduction-and-goals.md:17` | `../proposals/accepted/0004-…md` |
     | `docs/design/architecture/09-build-order-and-roadmap.md:17` | `../proposals/accepted/0004-…md` |
     | ch.9 order-3 row (`:46`, the link #181 adds) | `../proposals/accepted/0004-rules-first-mined-from-history.md#r1-result` |
     | `docs/design/architecture/README.md:22` | `../proposals/accepted/0004-…md` |
     | `docs/design/proposals/draft/0005-beancount-ledger.md:24` | `../accepted/0004-…md` (it was sibling-relative) |
     | `docs/design/proposals/README.md:23` | see point 3 |

     **The `#r1-result` anchor resolves.** Neither link checker checks fragments (`docs/tools/lint_docs.py:110-111` skips links starting with `#` and drops the fragment from the rest; `.github/docs-check/docs_links.py:40`). So Check runs both of these:
     - `git grep -n "^## R1 result$" -- docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` returns exactly one line.
     - `git grep -nF "../proposals/accepted/0004-rules-first-mined-from-history.md#r1-result" -- docs/design/architecture/09-build-order-and-roadmap.md` returns exactly `:46`.
  3. **The proposals index records it.** In `docs/design/proposals/README.md`:
     - The 0004 row leaves the *Draft* table.
     - The *Accepted* section replaces "None yet." with a table that has the same columns (`| # | Title | Tracking |`) and the one row `| [0004](accepted/0004-rules-first-mined-from-history.md) | Rules first — mined from history | [#92](https://github.com/Ralphovi/autobook/issues/92) |`.
     - In the 0004 note paragraph (`:51-54`), the sentence "It is accepted when R1, rule mining in the backtest, has reported." becomes "It was accepted when R1 had reported: the result and the decision are its *R1 result* section (#181)." The rest of the paragraph is unchanged.
  4. **No prose still calls 0004 a draft or unfrozen.**
     - `README.md:26-27`: "All three are drafts." becomes "0005 and 0002 are drafts; 0004 is accepted."
     - `0005-beancount-ledger.md:3676`: "Proposals 0001–0004 are drafts, so none is frozen." becomes "Proposals 0001–0003 are drafts, so none is frozen; proposal 0004 is accepted." This is a status sync only, with no new claim about how 0005 relates to 0004. Do may re-wrap the rest of that list item (`:3676-3680`) to the file's width, without changing its words.
     - Ch.9's order-3 row: #181's clause "; the acceptance of proposal 0004 is tracked in #92" becomes "; proposal 0004 is accepted". `git grep -n "tracked in #92"` returns nothing.
     - Nothing else in that row changes, and the row stays one table line.
  5. **Nothing else changes.** The patch touches only the 0004 rename and the files named in points 2–4. Proposals 0001, 0002 and 0003 are untouched; in 0005 only `:24` and `:3676` change. No new front-matter field is added to 0004.
  6. **The immutability rule passes.** Every numbered design document in `git diff -M --name-status --diff-filter=AMDR origin/main...HEAD -- 'docs/design/adr/[0-9]*.md' 'docs/design/proposals/draft/[0-9]*.md' 'docs/design/proposals/accepted/[0-9]*.md'` is `status: draft` on `origin/main`, or is absent there (the new `accepted/` path). Those are the 0004 rename and the 0005 edit. This mirrors `.github/workflows/docs-immutability.yml`'s `check_path`, which runs only on GitHub.
  7. **`nox -s gate` is green (C4-ci).** `docs/tools/lint_docs.py` accepts `status: accepted` (`PROPOSAL_STATUSES`, `:37`) and checks the moved file's links. `.github/docs-check/docs_links.py` resolves every relative link in every tracked `.md` file.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Accept proposal 0004 under ADR-0004: move it to `accepted/` with `status: accepted` in the same change, and bring every link to it, the proposals index, and the three statements of its status (root README, 0005 `:3676`, ch.9 order 3) into agreement, exactly as in points 1–4. / out of scope:
  - **Any edit to 0004's body.** That includes its GnuCash-era wording, its *Never mined* exclusion of schedulable recurring debits, and its *Open questions*. Under the repository's own rule, 0004 is read against 0005, and 0005's *Relation to the other proposals* (`0005-beancount-ledger.md:3476-3478`) carries the one change. Accepting it as written is the human's decision.
  - **Marking 0004 `implemented`.** That waits for graduation criteria 2–4 (#179, #42).
  - **The status of 0001, 0002, 0003 or 0005,** and the "still apply" wording in `docs/design/README.md`, ch.1 and the architecture README, which stays true.
  - **ADRs and the `adr_index`,** including ADR-0004's own `Proposed` status.
  - **Referrers checked at Plan and still true, left as they are.** These describe 0004 as something that applies, or as the decision point it was, with no draft/accepted word that the move falsifies:
    - `AGENTS.md:622-625` ("proposals 0002 and 0004 applying as it lists").
    - The prose of `docs/design/README.md:47-52`; only its link targets change (point 2).
    - `docs/design/proposals/README.md:51-53` (the rest of the 0004 paragraph) and `:60-61` ("0002 and 0004 still apply").
    - Ch.9 `:46`'s third column, "Decision point; proposal 0004 is accepted or reworked on this result".

    Check should not count these as misses under point 5 or the Invariant.
  - **Closing #92 by hand.** The PR's `Fixes #92` closes it on merge.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): fail — nox > * docs: failed, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: .github/ISSUE_TEMPLATE/enhancement.yml .oss-scanner/threat_model.md README.md docs/design/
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

Issue #92 — accept proposal 0004 after #181 records R1’s proceed decision, preserving the proposal text and updating all references.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The wave base contains the required R1 heading, proceed decision, and roadmap tracking clause. The acceptance trigger is independent of later implementation milestones (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:33`, `:236`, `:281`, `:285`; `docs/design/architecture/09-build-order-and-roadmap.md:46`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch restored the empty Accepted index and 12 old-path references. A rename-only index then produced 11 broken Markdown links, showing the move cannot safely ship without its referrer changes (`docs/design/proposals/README.md:25`; `.github/docs-check/docs_links.py:291`, `:320`). |
| C3 Change | PASS | The patch stays within the acceptance decision. The rename changes only the status line, the roadmap decision row is otherwise intact, and 0005 changes only its link and lifecycle wording (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:4`; `docs/design/architecture/09-build-order-and-roadmap.md:46`; `docs/design/proposals/draft/0005-beancount-ledger.md:24`, `:3676`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain a full gate run with the accepted path tracked — the docs check went from the frozen log’s exact 11 errors to 0 locally when the complete patch was staged, but this sandbox could not install the pinned gate tools, and the bundle verifier has no pytest test for this docs-only change (`.github/docs-check/docs_links.py:291`; `gate-logs/C4-ci.log:256`; `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | The lifecycle record now agrees across the file, the index, and its referrers. Old-path and old tracking-clause searches returned no hits, and the roadmap’s R1 fragment points to the one matching heading (`docs/design/proposals/README.md:29`; `docs/design/architecture/09-build-order-and-roadmap.md:46`; `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236`). |
| T1 Structure | PASS | The index and rename follow the repository’s move-and-freeze convention. The immutability workflow passed on the wave-base comparison and rejected a control edit to the accepted file (`docs/design/adr/0004-proposal-and-spec-process.md:37`, `:44`; `.github/workflows/docs-immutability.yml:220`, `:250`). |
| T2 Shape | PASS | Only documentation and issue-template references change. The threat model’s link still resolves and its security claims are unchanged (`.oss-scanner/threat_model.md:9`; `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | No runtime, test, or dependency paths change. The collection gate explicitly had nothing to exercise (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The mandatory contribution audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm no merged or closed/rejected work by affected path changes the acceptance decision — the path-scoped log contains only the synthetic base and the Plan notes document a closed-PR search by issue text, not by changed path (`brief.md:103`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm #181 lands first and its reported results and limits are sufficient to freeze 0004 as written — this ratifies the plan, while R2 and the remaining graduation criteria still stand (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:269`, `:281`, `:285`; `brief.md:67`). |

The frozen C4-ci record remains red. Both attempts passed the other sessions, including 1,830 selected tests, and failed on the same 11 accepted-path links after design lint and the checker unit tests passed (`gate-logs/C4-ci.log:96`, `:112`, `:133`, `:231`, `:247`, `:268`). The identical local failure with the destination absent from the Git index, followed by a clean `nox -s docs` with the full rename tracked, points to gate worktree state, not bad links in the patch. Local `nox -s gate` also passed docs and spelling, but package installs failed before the remaining sessions could complete. The verification wrapper recorded exit 77 with no bundle test. These results do not replace a green full gate.

The stashed wave base had #181’s report and proceed decision. After restoring the patch I checked byte identity apart from the status line, reran the base copy of the relative-link checker (155 links, zero broken), and checked the R1 heading and issue-template URL directly because the checker ignores fragments and absolute URLs. The disposable target was restored to its original unstaged state.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 92 / accept-proposal-0004

Summary: I tried to refute this fix and could not. The one gating red (C4-ci) is caused by the gate environment, not by the patch. Every check in the brief passes when re-run on a copy of `$PDCA_TARGET` in which the patch is staged. That copy is `scratch-copy/` in this sandbox. Nothing in `target/` was written.

## The gating red (C4-ci) comes from the gate environment

- NEEDS-HUMAN [human] — **C4-ci fails because the new file is untracked in the gate worktree, not because a link is wrong.**
  - **The checker:** `.github/docs-check/docs_links.py:291` builds its list of valid targets from `git ls-files` (docstring `:8`, `:28-29`). In `$PDCA_TARGET`, `git status` shows `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` as `??` (untracked), and the draft path as ` D` (deleted, but still in the index). The patch was applied to the worktree without `--index`.
  - **The effect:** every one of the 11 rewritten links points at a file that git does not list. That gives exactly the 11 "broken link" lines in `gate-logs/C4-ci.log`, the same in both attempts.
  - **Reproduced in `scratch-copy/`:**
    - Unstaged: `154 relative links … 11 broken`, the same as the gate.
    - After `git add -A` (git shows the change as `R  draft/0004… -> accepted/0004…`): `155 relative links in 42 Markdown files, 0 broken`. The extra link is the moved file being scanned too; its own `../../architecture/…` links still resolve because `accepted/` is a sibling of `draft/`.
    - `lint_docs: OK` in both states.
  - **Not a builder defect:** `patch.diff` correctly shows a rename with `similarity index 99%`, so a committed PR will have the file tracked.
  - **What to do:** re-run C4-ci on a tree where the patch is staged or committed before treating it as a blocker. Tagged `[human]` because this is a harness/environment fault (#236). Sending it back to Do as `[impl]` would only cost a rebuild that changes nothing.

## Checks I tried to break (all hold)

- **Point 0 (precondition):** this holds on the base (`cbe9303`).
  - `## R1 result` is at `draft/0004…:236`.
  - `**Decision: proceed.**` is at `:281`.
  - "tracked in #92" is at `09-build-order-and-roadmap.md:46` only.
  - So the patch does not freeze 0004 on a decision the base lacks.
- **Point 1 (rename, body untouched):** `git diff --cached -M HEAD` on the 0004 pair shows `rename from/to`. Its only content lines are `-status: draft` and `+status: accepted`, and the status line carries no comment (`accepted/0004…:4`). The body is byte-identical, including `## R1 result` and "It is accepted when R1's report exists" (`:32-33`).
- **Point 2 (no link to the old path):**
  - The brief's grep returns nothing (rc=1).
  - A wider grep (`0004-rules|draft/0004|rules-first`) finds only the 12 rewritten sites, the absolute URL at `.github/ISSUE_TEMPLATE/enhancement.yml:28` included.
  - The `#r1-result` anchor resolves: `accepted/0004…:236` is `## R1 result`, and the link is at `09-build-order-and-roadmap.md:46` only.
  - `0005-beancount-ledger.md:24` correctly changes from sibling-relative to `../accepted/…`.
- **Point 3 (proposals index):**
  - The 0004 row has left the *Draft* table.
  - The *Accepted* table has the brief's exact row (`docs/design/proposals/README.md:29`).
  - The note sentence is replaced as specified (`:55-56`), and the rest of that paragraph is unchanged.
- **Point 4 (prose):**
  - `README.md:26-27` and `0005-beancount-ledger.md:3676-3677` are updated.
  - The re-wrap of the 0005 bullet changes no words apart from the specified first sentence; I compared the old and new text word by word.
  - None of these return anything: `git grep "tracked in #92"`, `"All three are drafts"`, `"0001–0004 are drafts"`.
  - Ch.9 row 3 is still one table line.
  - I looked for leftover status statements elsewhere and found only ones the brief declares out of scope:
    - `.oss-scanner/threat_model.md:339` ("proposal 0004, which a human decides") is a timeless description of the backtest.
    - 0004's own "Both are still `draft`" (`:27`) refers to 0001 and 0002, and the body is frozen anyway.
    - `AGENTS.md:623` was checked at Plan.
- **Point 5 (nothing else changes):** `--name-status` lists exactly the 10 expected entries. Proposals 0001–0003 are untouched, and no front-matter field was added to 0004.
- **Point 6 (immutability):**
  - I extracted the workflow's real `run:` script (`.github/workflows/docs-immutability.yml:251-254`, which checks a rename at both its old and new path) and ran it on a scratch commit: `No immutable design documents were modified.`, exit 0.
  - The draft path is `draft` on the base; the accepted path is absent on the base, so `document_status` returns 1.
- **Licence, privacy and the rubric's code-level defect classes:** none apply. The patch changes only docs and links, with no code, dependencies or fixtures.

## Gates and items that cannot be checked here

- **C4-verify UNVERIFIABLE (exit 77):** this is the expected outcome for a docs-only patch with no test (brief, *Falsifiability*). It is not a refutation; the human clears it at sign-off as the brief plans.
- **T4 deferred:** I cannot yet check the PR-body requirements: `Fixes #92`, naming #181 as the report and #178 / PR #187 as the R1 implementation, and stating that 0004's body is accepted unedited. Check them at publish.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review: accept-proposal-0004 (#92)

**Attacker-reachable inputs this diff touches: none.** The patch only changes documentation. It moves `docs/design/proposals/draft/0004-rules-first-mined-from-history.md` to `accepted/`, changes its front matter `status: draft` to `status: accepted` (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:4`), and updates the relative links and prose that point at it in README, docs, the issue template and `.oss-scanner/threat_model.md`. No code path in the threat model's *Where untrusted input enters* list (`.oss-scanner/threat_model.md:450`) changes. That covers statement/OFX files, the review file, the ledger, paperless documents and metadata, model responses, and config/credentials.

## What I checked

- **Every hunk in `patch.diff`.** Each is either a link-path rewrite (`draft/0004…` → `accepted/0004…`) or a status/prose edit. No `.py` file, rules pack, config, fixture, CI workflow logic, `noxfile.py` or dependency changes. The `.github/ISSUE_TEMPLATE/enhancement.yml:28` change is only a URL inside the template's markdown body. It adds no new field and does not change the form.
- **The threat model (the rubric itself).** Only its link to 0004 changes (`.oss-scanner/threat_model.md:9`). Its assets, entry points, *What must hold*, *Known gaps* and severity scale are untouched, so this patch moves no trust boundary. Gate T2 agrees: "no security-relevant path touched" (`gate-logs/T2-threat-model.log`).
- **Privacy (rubric class *Privacy*).** The renamed proposal is 99 % similar; the only content change is the status line. The diff adds no memo, IBAN, document, correspondent name, account name or credential. The `## R1 result` section (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236`) comes from #181 and holds only aggregate figures. This patch does not change it.
- **Licence / dependencies.** None added.
- **Missing test.** This is a docs-only status change with no security behaviour to test. C4-verify is "unverifiable" because the patch ships no test, and that is expected here. It is not a security finding.

## Findings

No security findings.

Outside this lens, for the human: gate C4-ci failed on the `docs` session with 11 "broken link" errors, all pointing at `…/proposals/accepted/0004-rules-first-mined-from-history.md` (`gate-logs/C4-ci.log:122-133`). That file does exist in the target tree (`$PDCA_TARGET/docs/design/proposals/accepted/0004-rules-first-mined-from-history.md`). This suggests the rename was not applied in the gate's worktree, for example because the patch was applied with a tool that ignores git rename headers, rather than that the links are wrong. This is a correctness/gate matter for the deterministic gate and `code-review`, not a security one, so I don't file it as a security finding here.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Obtain a full gate run with the accepted path tracked — the docs check went from the frozen log’s exact 11 errors to 0 locally when the complete patch was staged, but this sandbox could not install the pinned gate tools, and the bundle verifier has no pytest test for this docs-only change (`.github/docs-check/docs_links.py:291`; `gate-logs/C4-ci.log:256`; `gate-logs/C4-verify.log:10`).
- [ ] T5 Judgment — Confirm no merged or closed/rejected work by affected path changes the acceptance decision — the path-scoped log contains only the synthetic base and the Plan notes document a closed-PR search by issue text, not by changed path (`brief.md:103`).
- [ ] Validation — fitness-to-purpose — Confirm #181 lands first and its reported results and limits are sufficient to freeze 0004 as written — this ratifies the plan, while R2 and the remaining graduation criteria still stand (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:269`, `:281`, `:285`; `brief.md:67`).
- [ ] **C4-ci fails because the new file is untracked in the gate worktree, not because a link is wrong.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .github/ISSUE_TEMPLATE/enhancement.yml .oss-scanner/threat_model.md README.md docs/design/
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [ ] **The premise "R1 has reported" depends on a bundle that has not run yet.** `dependency-state.json` gives `"181": {"exists": true, "state": "PLANNED"}`. On the target, ch.9 `:46` still says "no report on real history is recorded yet (#181), so the decision is open". The brief, though, says "#181 records the result and the decision (**proceed**)" (brief :10) and "The human decided at Plan (2026-12-09) to accept 0004" (:11). If #181's real-data report comes back as *rework*, or #181 is reshaped, this bundle would freeze 0004 on a decision the evidence never made. That is exactly what the proposals README `:37-39` warns against for 0001. The brief should make Do/Check depend on #181's *landed* decision, e.g. "Do aborts if 0004's `## R1 result` on the wave base does not record *proceed*." It should not assume the outcome.
- [ ] **Several success checks copy text that only exists in #181's plan, not in any source.** Point 1 requires a `## R1 result` section. Point 2's table targets `#r1-result`. Point 4 swaps the exact clause "; the acceptance of proposal 0004 is tracked in #92" and requires `git grep -n "tracked in #92"` to return nothing. None of these strings is on the target or in `sources/`: Grep for `R1 result|r1-result|#181|#92` in `sources/` finds no match. If #181's Do words the heading or clause differently, point 4's replacement has nothing to match, and the `tracked in #92` grep turns green with no edit. A different heading also changes the anchor, and lint_docs (`lint_docs.py:110-111`) skips `#` fragments, so a dead `#r1-result` would also pass C4-ci. The brief should tell Do to read the actual heading and clause on the wave base and cite them, and it should add a check that the anchor resolves.
- [ ] **`<base>` in point 1 is ambiguous, so the rename check can fail falsely or pass falsely.** Point 1 runs `git diff -M <base> -- …draft/0004… …accepted/0004…` and expects "only content change is the `status:` line". That only holds if `<base>` is the wave base with #181 folded in. Against `origin/main` (which point 6 uses), the diff also shows #181's whole `## R1 result` addition and goes red. The brief should name the ref, e.g. "the tip of #181's branch".
- [ ] **The thread names a different R1 issue, and the brief never reconciles them.** The maintainer's comment on #92 says: "Build-order issues for this proposal's milestones: R1 → #178 (milestone 05) …". The brief ties acceptance to #181 and never mentions #178. The brief should say whether #178 (R1 implementation) is closed or done, and why #181 rather than #178 is the "report" the acceptance rule needs. Otherwise the PR body's "names #181 as the report the acceptance rests on" has no link to the tracker record.
- [ ] **Point 4's 0005 `:3676` rewrite adds a new design statement, not just a status sync.** The current line is "Proposals 0001–0004 are drafts, so none is frozen." The brief replaces it with a new sentence: "…the one change this proposal makes to it stays under *Relation to the other proposals*, not edited into it." That is a new claim in the system-design proposal about how 0005 relates to a frozen 0004. It is small, but it is the one edit that goes beyond "make status statements agree". Either cut it to "Proposals 0001–0003 are drafts; 0004 is accepted." or get it acknowledged at sign-off as deliberate.
- [ ] **Some referrers are out of scope only because they don't say "draft".** That is defensible, but name them so Check doesn't flag them. `AGENTS.md:622-625`, `docs/design/README.md:47-52` and `proposals/README.md:51-54,60-61` describe 0004 as something that "applies", with no state word. Ch.9 `:46` "Decision point; proposal 0004 is accepted or reworked on this result" stays as written. Point 5 ("Nothing else changes") combined with the Invariant ("every document that names the proposal's state … agree") leaves a reviewer room to call these misses. One sentence in Scope listing them as checked and still true would close that.
- [ ] **The governing process document is itself only `Proposed`.** The brief treats ADR-0004 as binding ("ADR-0004 defines acceptance"), but `docs/design/adr/0004-proposal-and-spec-process.md:4` is `status: Proposed` (index `adr/README.md:54`: "Proposed"). The CI rule enforces it in practice, so this does not block the bundle. Still, the brief should note that this is the first proposal accepted under a process ADR that is not yet accepted.

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain a full gate run with the accepted path tracked — the docs check went from the frozen log’s exact 11 errors to 0 locally when the complete patch was staged, but this sandbox could not install the pinned gate tools, and the bundle verifier has no pytest test for this docs-only change (`.github/docs-check/docs_links.py:291`; `gate-logs/C4-ci.log:256`; `gate-logs/C4-verify.log:10`).; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
