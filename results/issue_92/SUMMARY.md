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

Review issue #92's acceptance of proposal 0004 after #181's R1 report, preserving the proposal body and bringing the design record into agreement.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The acceptance criterion distinguishes ratifying the plan from completing it and requires the recorded R1 decision before the text is frozen. The supplied wave base contains the report and decision required by the proposal (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:33`, `:236`, `:281`; `docs/design/adr/0004-proposal-and-spec-process.md:37`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the inconsistency on the wave base. R1 and its proceed decision were already present, but there was no accepted proposal, the Accepted index read “None yet,” and 12 lines still referred to the draft path (base `docs/design/proposals/README.md:28` and `docs/design/architecture/09-build-order-and-roadmap.md:46`). |
| C3 Change | PASS | The proposal is recorded as accepted without changing the text being ratified or expanding scope. Byte comparison found only the status edit, the roadmap row retains its R1 evidence, and 0005 changes only its link and status wording (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:4`, `docs/design/architecture/09-build-order-and-roadmap.md:46`, `docs/design/proposals/draft/0005-beancount-ledger.md:24` and `:3676`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain a full gate run with the rename tracked in the gate worktree. The unindexed replay matched all 11 frozen errors and the identical indexed patch passed docs with zero broken links, but unavailable package installs prevented a local full green and the docs-only bundle has no pytest oracle (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:256`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | The accepted path, lifecycle status and referrers now agree at the source. The old-reference search went from 12 to zero, and the roadmap destination points to the preserved R1 heading. No runtime guard or capability probe was introduced (`docs/design/proposals/README.md:29`, `docs/design/architecture/09-build-order-and-roadmap.md:46`, `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236`). |
| T1 Structure | PASS | The rename retains the proposal number and keeps the frozen record separate from the living index. The immutability workflow passed against the supplied wave base (`docs/design/adr/0004-proposal-and-spec-process.md:32`, `docs/design/proposals/README.md:25`, `.github/workflows/docs-immutability.yml:250`). |
| T2 Shape | PASS | The Accepted row follows the existing index columns and retains #92. The threat-model edit only retargets a link, consistent with the gate's finding that no security-relevant path changed (`docs/design/proposals/README.md:18` and `:27`, `.oss-scanner/threat_model.md:9`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Only design records and documentation links change. The collection gate reported no dependency, test module or test environment changes and did not run pytest collection (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are intentionally absent at Check. The substantive PR-body and tracker audit is due at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage by affected file path for both merged history and closed or rejected work. The supplied Git history contains only a synthetic base, and the brief's closed-PR search was by #92 rather than affected path, so it cannot rule out earlier work under another issue (`docs/design/proposals/README.md:29`, `brief.md:103`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Ratify that #181's recorded proceed decision is sufficient to freeze 0004 as written under the still-Proposed process ADR, and confirm #181 lands first so acceptance cannot freeze a proposal that lacks its R1 result (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:276` and `:281`, `docs/design/adr/0004-proposal-and-spec-process.md:4` and `:44`). |

Both frozen C4-ci attempts failed only in the tracked-file link scanner. An independent replay applied the supplied patch without indexing it and reproduced the same 11 diagnostics line for line. Staging the identical tree made the accepted path visible to `git ls-files`. After stashing and restoring with the index, `nox -s docs` passed, including all six docs-check unit tests, 155 links with zero broken and the ADR index. This isolates an index-state failure mode that explains the frozen red, not a confirmed patch defect. The frozen log does not show how its worktree was indexed and remains red (`gate-logs/C4-ci.log:121` and `:256`, `.github/docs-check/docs_links.py:291` and `:320`).

To clear C4, replay the patch with `git apply --index` in a clean gate worktree or run against the committed tree. Confirm the new path with `git ls-files --error-unmatch -- docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` before rerunning `nox -s gate`. The current reviewer host could not resolve Ruff, mypy, pytest or hatchling for the full rerun. The documented bundle-verifier result is exit 77 for a docs-only patch with no test, not a failing pytest assertion (`gate-logs/C4-verify.log:7`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 92 / accept-proposal-0004

I tried to refute the patch on its evidence, its coverage and its verdict. I re-ran the brief's checks myself on a scratch copy of `$PDCA_TARGET` with the patch staged (`git add -A`), so that the new `accepted/` file is tracked.

- NEEDS-HUMAN [human] — **The failing C4-ci gate comes from the harness, not from the patch. Building again cannot fix it.** `.github/docs-check/docs_links.py:291` builds its set of valid targets from `git ls-files`. In the gate worktree the patch is applied but not staged. `git status` on `$PDCA_TARGET` shows `docs/design/proposals/accepted/` as **untracked**, and the draft file shows as deleted. So every correct link to the new path counts as "broken". The 11 errors in `gate-logs/C4-ci.log:122-133` (and `:257-268`) are exactly the 11 retargeted sites. All of them point at `accepted/0004-…`, and nothing else fails: fmt, lint, types, test-3.14, licences and typos all pass (`:136-144`). Once the patch is staged, `python3 -I .github/docs-check/docs_links.py` reports **"155 relative links in 42 Markdown files, 0 broken"** (exit 0), and `docs/tools/lint_docs.py` reports OK. The count goes up by one, from 154 to 155, because the moved file's own link (`accepted/0004…:31`, `../../architecture/09-build-order-and-roadmap.md`) is only scanned once the file is tracked, and it resolves. This is the third round to fail on the same artifact (see the carry-forwards for Iterations 1 and 2). Routing it back to Do as `[impl]` again would cost another identical rebuild. A human needs to adjudicate: either the harness stages new files (`git add -N`/`-A`) before `nox -s gate`, or C4-ci runs on the pushed draft branch's CI. Until then, treat the C4-ci red as an environment fault (#236/#403), not evidence against the fix.

- I tried to break **point 1 (rename, body untouched)** and could not. The staged `git diff -M HEAD` shows `similarity index 99%`, `rename from …draft/0004…`, `rename to …accepted/0004…`, and the only content lines are `-status: draft` / `+status: accepted`. The front matter `accepted/0004-rules-first-mined-from-history.md:4` reads `status: accepted` with no comment.

- I tried to break **the move's own links**, since sibling-relative links inside 0004 would break and the body cannot be edited. I could not. The body's only relative link is `accepted/0004-rules-first-mined-from-history.md:31` → `../../architecture/09-…md`. `draft/` and `accepted/` sit at the same depth, so the link still resolves.

- I tried to break **point 2 (no stale link)** and could not. `git grep -n -E "draft/0004-rules-first-mined-from-history|\]\(0004-rules-first-mined-from-history" -- .` finds nothing, and `git grep "0004-rules-first"` finds no reference outside `accepted/`. The absolute URL at `.github/ISSUE_TEMPLATE/enhancement.yml:28` (which no checker resolves) is retargeted. The anchor checks also hold: `## R1 result` appears exactly once, at `accepted/0004…:236`, and `docs/design/architecture/09-build-order-and-roadmap.md:46` carries `../proposals/accepted/0004-…md#r1-result`.

- I tried to break **precondition 0** on the base (HEAD `56ad71a`) and could not. `## R1 result` is at `draft/0004…:236`, `**Decision: proceed.**` at `:281`, and "tracked in #92" at ch.9 `:46`. Each appears once.

- I tried to break **points 3–4 (prose and index)** and could not. `docs/design/proposals/README.md:16-29`: 0004 has left the Draft table, and the Accepted table has the brief's exact columns and row. The `:55-56` sentence matches the brief word for word. `README.md:26-27` reads "0005 and 0002 are drafts; 0004 is accepted." `git grep "tracked in #92"` and `git grep "All three are drafts"` both find nothing. Ch.9 `:46` is still one table line. The rewrap at `docs/design/proposals/draft/0005-beancount-ledger.md:3676-3681` changes no words, as a word-by-word diff shows; the only changes are the brief's `0001–0003`/"proposal 0004 is accepted" edit. I also searched for any other blanket "drafts / none frozen / none yet" statement and found nothing stale. The remaining "0004 still applies" referrers (`proposals/README.md:62`, `0005…:3476`) are the ones the brief lists as still true.

- I tried to break **point 6 (immutability)** and could not. `.github/workflows/docs-immutability.yml` reads `status:` from the base. 0004 and 0005 are both `status: draft` there, and the `accepted/` path does not exist there, so the rename and the 0005 edit are both allowed.

- **C4-verify is UNVERIFIABLE (`gate-logs/C4-verify.log:10`, exit 77).** The brief planned this for a docs-only change (`engine/scripts/run-verify.sh:149`), so it is not a refutation. The deterministic greps above take its place, and they all pass.

None of the rubric's recurring defect classes (money, ledger writes, admission, idempotency, boundary, privacy, licence) is touched by this docs-only diff.

**Verdict:** I tried to refute the rename, the link coverage (including the absolute URL and the fragment), the moved file's own links, the prose and index edits, the 0005 rewrap and the immutability rule, and could not refute any of them. The only red is C4-ci, and it is a harness staging artifact. With the patch staged, the same check is green.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review: accept-proposal-0004 (#92)

**Attacker-reachable inputs this diff touches: none.** The patch changes only documentation and one link in an issue template. It moves proposal 0004 from `draft/` to `accepted/`, changes `status: draft` to `status: accepted`, updates relative links in ten files, and rewords the *Documents* bullet in 0005. It touches no code and no config, and none of the untrusted-input surfaces listed in the threat model: statement/OFX files, memos, the review file, paperless documents or metadata, model responses, rules files, or the ledger.

What I checked:

- **The threat model's own text** (`.oss-scanner/threat_model.md:9`): the only change is the link target `draft/0004…` → `accepted/0004…`. The entry points, the "What must hold" properties, the known gaps and the severity scale are all unchanged, so the rubric I review against is the same as before. The target tree has `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md`, so the new link resolves.
- **Proposal 0004 content** (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:4`): this is a 99%-similarity rename. Only the front-matter `status` line changes. No rule-mining, abstention, threshold or priority text changes, so nothing here weakens abstention (no widened threshold, no reordering of tiers).
- **Proposal 0005** (`docs/design/proposals/draft/0005-beancount-ledger.md:24` and the *Documents* bullet at about line 3676): link fix plus a wording change saying 0004 is accepted. It changes no ledger-write, admission, idempotency, privacy or boundary rule.
- **`.github/ISSUE_TEMPLATE/enhancement.yml:28`**: one URL change to a `github.com/Ralphovi/autobook` blob path in the same repository. It adds no new external origin.
- **Privacy**: the diff adds no memo, IBAN, document, correspondent name, credential or real ledger data.
- **The T2 threat-model gate** (`gate-logs/T2-threat-model.log`) says "no security-relevant path touched", which agrees with what I found.

Not a security finding, but recorded so nobody reads it as one: the failed C4 `docs` session (`gate-logs/C4-ci.log:257-268`) reports 11 broken links, all to `accepted/0004…`. In `$PDCA_TARGET` that file exists, so the gate probably ran against a tree where the rename had not been applied (for example, the diff applied without rename support). That is a gate/integration matter for the correctness reviewers. It has no security impact.

No security findings.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Obtain a full gate run with the rename tracked in the gate worktree. The unindexed replay matched all 11 frozen errors and the identical indexed patch passed docs with zero broken links, but unavailable package installs prevented a local full green and the docs-only bundle has no pytest oracle (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:256`, `gate-logs/C4-verify.log:10`).
- [x] T5 Judgment — Confirm prior-art coverage by affected file path for both merged history and closed or rejected work. The supplied Git history contains only a synthetic base, and the brief's closed-PR search was by #92 rather than affected path, so it cannot rule out earlier work under another issue (`docs/design/proposals/README.md:29`, `brief.md:103`).
- [x] Validation — fitness-to-purpose — Ratify that #181's recorded proceed decision is sufficient to freeze 0004 as written under the still-Proposed process ADR, and confirm #181 lands first so acceptance cannot freeze a proposal that lacks its R1 result (`docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:276` and `:281`, `docs/design/adr/0004-proposal-and-spec-process.md:4` and `:44`).
- [x] **The failing C4-ci gate comes from the harness, not from the patch. Building again cannot fix it.** `.github/docs-check/docs_links.py:291` builds its set of valid targets from `git ls-files`. In the gate worktree the patch is applied but not staged. `git status` on `$PDCA_TARGET` shows `docs/design/proposals/accepted/` as **untracked**, and the draft file shows as deleted. So every correct link to the new path counts as "broken". The 11 errors in `gate-logs/C4-ci.log:122-133` (and `:257-268`) are exactly the 11 retargeted sites. All of them point at `accepted/0004-…`, and nothing else fails: fmt, lint, types, test-3.14, licences and typos all pass (`:136-144`). Once the patch is staged, `python3 -I .github/docs-check/docs_links.py` reports **"155 relative links in 42 Markdown files, 0 broken"** (exit 0), and `docs/tools/lint_docs.py` reports OK. The count goes up by one, from 154 to 155, because the moved file's own link (`accepted/0004…:31`, `../../architecture/09-build-order-and-roadmap.md`) is only scanned once the file is tracked, and it resolves. This is the third round to fail on the same artifact (see the carry-forwards for Iterations 1 and 2). Routing it back to Do as `[impl]` again would cost another identical rebuild. A human needs to adjudicate: either the harness stages new files (`git add -N`/`-A`) before `nox -s gate`, or C4-ci runs on the pushed draft branch's CI. Until then, treat the C4-ci red as an environment fault (#236/#403), not evidence against the fix.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: .github/ISSUE_TEMPLATE/enhancement.yml .oss-scanner/threat_model.md README.md docs/design/
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [x] external dependency: gate tree tracks files added by patch.diff — `rebuild_for_gate` (`autobook-pdca/src/pdca_harness/worktree.py:280`) applies `patch.diff` without `--index`, so the renamed `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` is untracked and the target's `docs_links.py` (which resolves links only against `git ls-files`) reports 11 false broken links. The driver's C4-ci cannot go green for this patch, and three iterations have now produced the same red. The full `nox -s gate` is green on base + `git apply --index patch.diff` (`gate-evidence-indexed.log`). A human should clear C4-ci on that evidence, or fix `rebuild_for_gate`/`stage` to run `git apply --index` (or `git add -N` the added paths) and re-gate, and should stop auto-iterate for this bundle.
- [x] **The premise "R1 has reported" depends on a bundle that has not run yet.** `dependency-state.json` gives `"181": {"exists": true, "state": "PLANNED"}`. On the target, ch.9 `:46` still says "no report on real history is recorded yet (#181), so the decision is open". The brief, though, says "#181 records the result and the decision (**proceed**)" (brief :10) and "The human decided at Plan (2026-12-09) to accept 0004" (:11). If #181's real-data report comes back as *rework*, or #181 is reshaped, this bundle would freeze 0004 on a decision the evidence never made. That is exactly what the proposals README `:37-39` warns against for 0001. The brief should make Do/Check depend on #181's *landed* decision, e.g. "Do aborts if 0004's `## R1 result` on the wave base does not record *proceed*." It should not assume the outcome.
- [x] **Several success checks copy text that only exists in #181's plan, not in any source.** Point 1 requires a `## R1 result` section. Point 2's table targets `#r1-result`. Point 4 swaps the exact clause "; the acceptance of proposal 0004 is tracked in #92" and requires `git grep -n "tracked in #92"` to return nothing. None of these strings is on the target or in `sources/`: Grep for `R1 result|r1-result|#181|#92` in `sources/` finds no match. If #181's Do words the heading or clause differently, point 4's replacement has nothing to match, and the `tracked in #92` grep turns green with no edit. A different heading also changes the anchor, and lint_docs (`lint_docs.py:110-111`) skips `#` fragments, so a dead `#r1-result` would also pass C4-ci. The brief should tell Do to read the actual heading and clause on the wave base and cite them, and it should add a check that the anchor resolves.
- [x] **`<base>` in point 1 is ambiguous, so the rename check can fail falsely or pass falsely.** Point 1 runs `git diff -M <base> -- …draft/0004… …accepted/0004…` and expects "only content change is the `status:` line". That only holds if `<base>` is the wave base with #181 folded in. Against `origin/main` (which point 6 uses), the diff also shows #181's whole `## R1 result` addition and goes red. The brief should name the ref, e.g. "the tip of #181's branch".
- [x] **The thread names a different R1 issue, and the brief never reconciles them.** The maintainer's comment on #92 says: "Build-order issues for this proposal's milestones: R1 → #178 (milestone 05) …". The brief ties acceptance to #181 and never mentions #178. The brief should say whether #178 (R1 implementation) is closed or done, and why #181 rather than #178 is the "report" the acceptance rule needs. Otherwise the PR body's "names #181 as the report the acceptance rests on" has no link to the tracker record.
- [x] **Point 4's 0005 `:3676` rewrite adds a new design statement, not just a status sync.** The current line is "Proposals 0001–0004 are drafts, so none is frozen." The brief replaces it with a new sentence: "…the one change this proposal makes to it stays under *Relation to the other proposals*, not edited into it." That is a new claim in the system-design proposal about how 0005 relates to a frozen 0004. It is small, but it is the one edit that goes beyond "make status statements agree". Either cut it to "Proposals 0001–0003 are drafts; 0004 is accepted." or get it acknowledged at sign-off as deliberate.
- [x] **Some referrers are out of scope only because they don't say "draft".** That is defensible, but name them so Check doesn't flag them. `AGENTS.md:622-625`, `docs/design/README.md:47-52` and `proposals/README.md:51-54,60-61` describe 0004 as something that "applies", with no state word. Ch.9 `:46` "Decision point; proposal 0004 is accepted or reworked on this result" stays as written. Point 5 ("Nothing else changes") combined with the Invariant ("every document that names the proposal's state … agree") leaves a reviewer room to call these misses. One sentence in Scope listing them as checked and still true would close that.
- [x] **The governing process document is itself only `Proposed`.** The brief treats ADR-0004 as binding ("ADR-0004 defines acceptance"), but `docs/design/adr/0004-proposal-and-spec-process.md:4` is `status: Proposed` (index `adr/README.md:54`: "Proposed"). The CI rule enforces it in practice, so this does not block the bundle. Still, the brief should note that this is the first proposal accepted under a process ADR that is not yet accepted.
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] T5 Judgment — Confirm no merged or closed/rejected work by affected path changes the acceptance decision — the path-scoped log contains only the synthetic base and the Plan notes document a closed-PR search by issue text, not by changed path (`brief.md:103`).
- [x] **C4-ci fails because the new file is untracked in the gate worktree, not because a link is wrong.**
- [x] T5 Judgment — Confirm no merged or rejected work at the affected paths changes the decision to accept — the path-scoped Git query returned only the synthetic base commit, and Plan reports selected path history plus a #92 title/body search, not a closed/rejected search by file path (`brief.md:103–107`).
- [x] **The C4-ci red comes from the gate environment, not from the patch. The builder cannot clear it by iterating.** `.github/docs-check/docs_links.py:291` builds its set of link targets from `git ls-files`. A link must resolve to a *tracked* file (`.github/docs-check/docs_links.py:8`, `:29`). In the gate worktree the new `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` was not tracked. `$PDCA_TARGET`'s own `git status` shows the same thing: `?? docs/design/proposals/accepted/` and ` D …/draft/0004…`. Three facts in the frozen log point to this:
- [x] external dependency: gate tree tracks files added by patch.diff — `rebuild_for_gate` (`src/pdca_harness/worktree.py:280`) applies `patch.diff` without `--index`, so the new `accepted/0004-…md` is untracked and the target's `docs_links.py` (which only resolves links to `git ls-files` entries) reports 11 false "broken link" errors. The driver's C4-ci therefore cannot go green for this patch. Evidence that it is green once the file is tracked is in the table above (full `nox -s gate`, all sessions succeed). A human should clear C4-ci on that evidence, or re-run the gate after `git add -N` / `git apply --index`.

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_92 follow-up: harness bug — `rebuild_for_gate` (`src/pdca_harness/worktree.py:280`) runs `git apply` without `--index`, so files added/renamed by patch.diff are untracked and `git ls-files`-based checks (docs_links.py) report false reds; cost 3 auto-iterate rounds here. Fix: `git apply --index` (or `git add -N` added paths) before the gate.
