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

Review #92’s acceptance of proposal 0004 after #181 records the R1 decision to proceed, keeping the frozen proposal, index, roadmap and links in agreement.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The stacked-base R1 precondition and same-change move make acceptance distinct from implementation, so the review can test the lifecycle transition without reopening the design (`brief.md:16–26`, `docs/design/adr/0004-proposal-and-spec-process.md:33–44`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the wave base contained R1 and its proceed decision but had no accepted path or index row and retained 12 old-link lines (`docs/design/proposals/README.md:28` pre-fix, `docs/design/architecture/09-build-order-and-roadmap.md:46` pre-fix). |
| C3 Change | PASS | The complete staged diff matched the supplied patch. After restoration, zero old-link lines remained, the #92 index entry was under Accepted, and the roadmap pointed to the single R1 heading (`docs/design/proposals/README.md:29`, `docs/design/architecture/09-build-order-and-roadmap.md:46`, `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain a full gate run with the rename tracked — the docs check went from the frozen run’s 11 errors to 0 locally, but this sandbox could not install gate dependencies and the docs-only bundle has no pytest oracle (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:256–279`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | The accepted path, status, index and referrers now agree at the source, without a fallback that would hide the mismatch or a rewrite of the recorded decision (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:4`, `docs/design/proposals/README.md:29`, `README.md:24–27`). |
| T1 Structure | PASS | The move preserves the exact text being ratified. Byte comparison found only the status-line change, and the workflow’s immutability rule passed against the supplied stacked base (`docs/design/adr/0004-proposal-and-spec-process.md:37–44`, `.github/workflows/docs-immutability.yml:250–269`). |
| T2 Shape | PASS | The threat-model edit only redirects a reference, leaving the security design and executable surfaces unchanged (`.oss-scanner/threat_model.md:9`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is documentation and issue-template text only. No runtime, dependency, test module or test environment changed (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is absent by design at Check. The contribution gate audits the drafted artifacts at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm no merged or rejected work at the affected paths changes the decision to accept — the path-scoped Git query returned only the synthetic base commit, and Plan reports selected path history plus a #92 title/body search, not a closed/rejected search by file path (`brief.md:103–107`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the recorded R1 result is sufficient to freeze 0004 as written after #181 lands — the report recommends proceeding but does not measure the verified conversion, and R2 remains unfinished (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:276–291`). |

Evidence notes

- The disposable base was current for this stack. The stashed tree had the R1 heading, the proceed decision and the roadmap’s #92 clause. Its intact links were already valid, so the pre-fix red was the acceptance invariant, not the link scanner.
- The frozen C4-ci log reports the same 11 broken links to the accepted path on both attempts. With the new path untracked, the local scanner reproduced all 11. With the exact supplied diff staged, the full docs session passed, including six docs-check tests, 155 relative links with zero broken, and the ADR index checker. The checker reads the Git index, so the result is consistent with the rename destination being omitted from the gate’s index. The frozen log does not show that index directly. Rerun the gate on the prepared worktree after `git ls-files --error-unmatch docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` succeeds there.
- The local full-gate attempt passed docs and spelling but could not install packages including pinned Ruff and mypy, pytest and hatchling. The frozen run passed formatting, lint, types, tests, licences and spelling, and was red in docs. These runs do not constitute a full green gate. The bundle pytest verifier exited 77 as expected for this docs-only change (`gate-logs/C4-verify.log:7–10`).
- The roadmap fragment and the issue-template URL got separate checks because the Markdown scanner does not validate fragments or absolute URLs. The fragment matches a single preserved heading, and the URL’s repository path matches the tracked rename destination (`docs/design/architecture/09-build-order-and-roadmap.md:46`, `.github/ISSUE_TEMPLATE/enhancement.yml:28`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 92 / accept-proposal-0004

Inputs I used: patch.diff, brief.md, check-gates.json and gate-logs/. I cloned the base at `$PDCA_TARGET` (`0db4e9a`) into a scratch copy in my cwd. There I ran `git apply --index patch.diff` so the rename is tracked, and ran every deterministic check the brief names.

## Findings

- NEEDS-HUMAN [human] — **The C4-ci red comes from the gate environment, not from the patch. The builder cannot clear it by iterating.** `.github/docs-check/docs_links.py:291` builds its set of link targets from `git ls-files`. A link must resolve to a *tracked* file (`.github/docs-check/docs_links.py:8`, `:29`). In the gate worktree the new `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` was not tracked. `$PDCA_TARGET`'s own `git status` shows the same thing: `?? docs/design/proposals/accepted/` and ` D …/draft/0004…`. Three facts in the frozen log point to this:
  - All 11 errors in `gate-logs/C4-ci.log:122-132` (and `:257-267` on the retry) point at `accepted/0004…`, and none at a wrong path.
  - The log counts **154** links. My tracked apply counts **155**, and the one missing is the moved file's own link (`accepted/0004…:31`, `../../architecture/09-build-order-and-roadmap.md`). That file was never scanned, so it was untracked.
  - fmt, lint, types, test-3.14, licences and typos all passed (`gate-logs/C4-ci.log:136-144`).
  
  With the rename staged I got `docs_links: 155 relative links in 42 Markdown files, 0 broken` (exit 0), `lint_docs: OK (7 ADR(s) checked)`, and `unittest discover -s .github/docs-check` OK. Iteration 1 failed on the same 11 lines, so another rebuild will fail the same way. A human needs to re-run C4-ci in a worktree where the patch is applied with `--index` (or the new file is `git add`ed), or clear the red at sign-off on this evidence. Until then, point 7 of the brief (gate green) is still unproven, so treat this as provisional, not as a refutation.

- C4-verify reports UNVERIFIABLE (exit 77, `gate-logs/C4-verify.log:10`). The brief says this is expected for a change that touches only docs (*Falsifiability*, `engine/scripts/run-verify.sh:149`). The harness already lifts it to §6. It is not a refutation.

## Refutation attempts that failed

On the base plus the patch with the rename tracked, I tried each of these and could not refute the fix:

- **Precondition 0 on the base.** `## R1 result` occurs once (`draft/0004…:236`). `**Decision: proceed.**` occurs once (`:281`). `tracked in #92` occurs only at ch.9 `:46`.
- **Point 1: body changed under cover of the rename.** `git diff --cached -M HEAD` on the 0004 pair has exactly one `-`/`+` pair: `status: draft` → `status: accepted`. The status line has no comment. The `## R1 result` heading is still at `accepted/0004…:236`. The moved file's only relative link (`:31`, `../../architecture/…`) sits at the same depth as before, so it still resolves.
- **Point 2: a missed referrer.** The brief's `git grep -E "draft/0004-…|\]\(0004-…"` returns nothing (rc=1). That includes the absolute URL in `.github/ISSUE_TEMPLATE/enhancement.yml:28`, which no checker covers. The `#r1-result` link is at ch.9 `docs/design/architecture/09-build-order-and-roadmap.md:46`, and its anchor heading is present in the accepted file.
- **Point 4: stale "draft" prose.** `tracked in #92` and `All three are drafts` both return nothing. I also searched more widely for wording like "are drafts", "none frozen", "None yet" or "0001–0004". The only hits are:
  - `README.md:27` and `0005…:3676`, both now correct.
  - `AGENTS.md:15`, which is about 0005.
  - 0004's own `:27`, "0001 and 0002 … still `draft`". That line is frozen body text, it is still true, and editing it is out of scope.
- **The 0005 re-wrap.** `--word-diff` on `docs/design/proposals/draft/0005-beancount-ledger.md` changes only the `:24` link target and the status words at `:3676-3677`. The rest of the re-wrapped item is word-identical.
- **Point 6: immutability.** I read the logic of `.github/workflows/docs-immutability.yml:255-262`. A rename record is checked at both the old and the new path:
  - The old path is `status: draft` on the base.
  - The new `accepted/` path is absent on the base, so `status_at_ref` fails (`:62`), `document_status` returns non-zero and the check passes (`:226`).
  - 0005 is `status: draft` on the base.
- **Point 3: the index.** `docs/design/proposals/README.md` now:
  - drops the 0004 row from *Draft*;
  - replaces "None yet." with a table that has the same columns and the exact row the brief asked for;
  - changes the note sentence (`:55-56`) to the brief's wording.

## Verdict

I could not find an input or site that breaks the fix. The only red is C4-ci, and it comes from how the gate applied the patch: the new file was left untracked. When the patch is applied with the rename tracked, the same checkers pass (finding 1).

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 92 / accept-proposal-0004

**Attacker-reachable inputs this diff touches: none.** The patch changes only docs and a template. It renames proposal 0004 from `draft/` to `accepted/` and changes its `status:` line. It retargets 12 links (11 relative, plus one absolute GitHub URL in `.github/ISSUE_TEMPLATE/enhancement.yml:28`). It also syncs status wording in `README.md`, the proposals index, ch.9 order 3 and 0005 `:3676`. No source under `src/`, no test, no fixture, no config, no rules file and no CI workflow changes. None of the threat model's untrusted inputs (`.oss-scanner/threat_model.md:450` ff.) reaches any changed line: OFX contents, producer string and checksum, FITID, ledger co-writers and load-time code, the review file, paperless, and model backends.

What I checked:

- **Threat-model edit** (`.oss-scanner/threat_model.md:9`). Only the link target changes, from `draft/` to `accepted/`. No trust boundary, component status, "What must hold" property or known gap is touched. That matches T2-threat-model's "no security-relevant path touched" (`gate-logs/T2-threat-model.log`).
- **Privacy of the text being frozen.** Acceptance freezes 0004's body (ADR-0004 `:44`, `docs-immutability.yml`), so any real data in it would become very hard to remove with a normal edit. I read the `## R1 result` section that gets frozen (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236-283`). It holds aggregate counts, percentages, a date range and gate values only, and says "Counts only." (`:242`). It contains no memo, merchant, IBAN, account name, correspondent or document text, and an IBAN-shaped grep over the file found nothing. The rename diff is 99 % similar, and its only `-`/`+` lines are `status:`, so the patch adds no new content to the frozen body. No finding.
- **Absolute URL in the issue template** (`enhancement.yml:28`). It points at the same repository (`Ralphovi/autobook/blob/main/...`) and adds no outside origin. No finding.
- **Licence / dependencies / boundary imports.** None added. No finding.
- **Gate status (not a security finding, noted for context).** C4-ci fails with 11 `docs_links.py` "broken link" errors, every one pointing at `accepted/0004-…` (`gate-logs/C4-ci.log:122-133`). `docs_links.py` resolves links only against `git ls-files` (`.github/docs-check/docs_links.py:290-291`). In the target worktree the new file exists but is untracked: `git status` shows ` D draft/0004…` and `git ls-files docs/design/proposals/accepted` prints nothing. That points to the rename not being staged in the gate's checkout, not to a wrong link target. Adequacy and gates belong to the reviewer and the gate, and this does not change the security verdict.

Findings: **none.** No attacker-reachable input is touched, and the text being frozen carries no private data.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Obtain a full gate run with the rename tracked — the docs check went from the frozen run’s 11 errors to 0 locally, but this sandbox could not install gate dependencies and the docs-only bundle has no pytest oracle (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:256–279`, `gate-logs/C4-verify.log:10`).
- [ ] T5 Judgment — Confirm no merged or rejected work at the affected paths changes the decision to accept — the path-scoped Git query returned only the synthetic base commit, and Plan reports selected path history plus a #92 title/body search, not a closed/rejected search by file path (`brief.md:103–107`).
- [ ] Validation — fitness-to-purpose — Confirm the recorded R1 result is sufficient to freeze 0004 as written after #181 lands — the report recommends proceeding but does not measure the verified conversion, and R2 remains unfinished (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:276–291`).
- [ ] **The C4-ci red comes from the gate environment, not from the patch. The builder cannot clear it by iterating.** `.github/docs-check/docs_links.py:291` builds its set of link targets from `git ls-files`. A link must resolve to a *tracked* file (`.github/docs-check/docs_links.py:8`, `:29`). In the gate worktree the new `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` was not tracked. `$PDCA_TARGET`'s own `git status` shows the same thing: `?? docs/design/proposals/accepted/` and ` D …/draft/0004…`. Three facts in the frozen log point to this:
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .github/ISSUE_TEMPLATE/enhancement.yml .oss-scanner/threat_model.md README.md docs/design/
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [ ] external dependency: gate tree tracks files added by patch.diff — `rebuild_for_gate` (`src/pdca_harness/worktree.py:280`) applies `patch.diff` without `--index`, so the new `accepted/0004-…md` is untracked and the target's `docs_links.py` (which only resolves links to `git ls-files` entries) reports 11 false "broken link" errors. The driver's C4-ci therefore cannot go green for this patch. Evidence that it is green once the file is tracked is in the table above (full `nox -s gate`, all sessions succeed). A human should clear C4-ci on that evidence, or re-run the gate after `git add -N` / `git apply --index`.
- [ ] **The premise "R1 has reported" depends on a bundle that has not run yet.** `dependency-state.json` gives `"181": {"exists": true, "state": "PLANNED"}`. On the target, ch.9 `:46` still says "no report on real history is recorded yet (#181), so the decision is open". The brief, though, says "#181 records the result and the decision (**proceed**)" (brief :10) and "The human decided at Plan (2026-12-09) to accept 0004" (:11). If #181's real-data report comes back as *rework*, or #181 is reshaped, this bundle would freeze 0004 on a decision the evidence never made. That is exactly what the proposals README `:37-39` warns against for 0001. The brief should make Do/Check depend on #181's *landed* decision, e.g. "Do aborts if 0004's `## R1 result` on the wave base does not record *proceed*." It should not assume the outcome.
- [ ] **Several success checks copy text that only exists in #181's plan, not in any source.** Point 1 requires a `## R1 result` section. Point 2's table targets `#r1-result`. Point 4 swaps the exact clause "; the acceptance of proposal 0004 is tracked in #92" and requires `git grep -n "tracked in #92"` to return nothing. None of these strings is on the target or in `sources/`: Grep for `R1 result|r1-result|#181|#92` in `sources/` finds no match. If #181's Do words the heading or clause differently, point 4's replacement has nothing to match, and the `tracked in #92` grep turns green with no edit. A different heading also changes the anchor, and lint_docs (`lint_docs.py:110-111`) skips `#` fragments, so a dead `#r1-result` would also pass C4-ci. The brief should tell Do to read the actual heading and clause on the wave base and cite them, and it should add a check that the anchor resolves.
- [ ] **`<base>` in point 1 is ambiguous, so the rename check can fail falsely or pass falsely.** Point 1 runs `git diff -M <base> -- …draft/0004… …accepted/0004…` and expects "only content change is the `status:` line". That only holds if `<base>` is the wave base with #181 folded in. Against `origin/main` (which point 6 uses), the diff also shows #181's whole `## R1 result` addition and goes red. The brief should name the ref, e.g. "the tip of #181's branch".
- [ ] **The thread names a different R1 issue, and the brief never reconciles them.** The maintainer's comment on #92 says: "Build-order issues for this proposal's milestones: R1 → #178 (milestone 05) …". The brief ties acceptance to #181 and never mentions #178. The brief should say whether #178 (R1 implementation) is closed or done, and why #181 rather than #178 is the "report" the acceptance rule needs. Otherwise the PR body's "names #181 as the report the acceptance rests on" has no link to the tracker record.
- [ ] **Point 4's 0005 `:3676` rewrite adds a new design statement, not just a status sync.** The current line is "Proposals 0001–0004 are drafts, so none is frozen." The brief replaces it with a new sentence: "…the one change this proposal makes to it stays under *Relation to the other proposals*, not edited into it." That is a new claim in the system-design proposal about how 0005 relates to a frozen 0004. It is small, but it is the one edit that goes beyond "make status statements agree". Either cut it to "Proposals 0001–0003 are drafts; 0004 is accepted." or get it acknowledged at sign-off as deliberate.
- [ ] **Some referrers are out of scope only because they don't say "draft".** That is defensible, but name them so Check doesn't flag them. `AGENTS.md:622-625`, `docs/design/README.md:47-52` and `proposals/README.md:51-54,60-61` describe 0004 as something that "applies", with no state word. Ch.9 `:46` "Decision point; proposal 0004 is accepted or reworked on this result" stays as written. Point 5 ("Nothing else changes") combined with the Invariant ("every document that names the proposal's state … agree") leaves a reviewer room to call these misses. One sentence in Scope listing them as checked and still true would close that.
- [ ] **The governing process document is itself only `Proposed`.** The brief treats ADR-0004 as binding ("ADR-0004 defines acceptance"), but `docs/design/adr/0004-proposal-and-spec-process.md:4` is `status: Proposed` (index `adr/README.md:54`: "Proposed"). The CI rule enforces it in practice, so this does not block the bundle. Still, the brief should note that this is the first proposal accepted under a process ADR that is not yet accepted.
- [ ] T5 Judgment — Confirm no merged or closed/rejected work by affected path changes the acceptance decision — the path-scoped log contains only the synthetic base and the Plan notes document a closed-PR search by issue text, not by changed path (`brief.md:103`).
- [ ] **C4-ci fails because the new file is untracked in the gate worktree, not because a link is wrong.**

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain a full gate run with the rename tracked — the docs check went from the frozen run’s 11 errors to 0 locally, but this sandbox could not install gate dependencies and the docs-only bundle has no pytest oracle (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:256–279`, `gate-logs/C4-verify.log:10`).; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
