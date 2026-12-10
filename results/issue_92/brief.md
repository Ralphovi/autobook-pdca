# Brief — issue 92 / accept-proposal-0004

> The Plan artifact (docs 02 §PLAN). Human-authored. Do reads ONLY this file.
> The field labels below are parsed by the driver — keep the `- **Label:** value`
> shape. The success criterion is the load-bearing field: it is the sentence
> Check tests "did this work" against.

- **Slug:** accept-proposal-0004
- **Defect:** #92 tracks draft proposal 0004, *Rules first — mined from history*. Its acceptance rule is "accepted when R1's report exists" (0004 header `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:32-33`; proposals README `docs/design/proposals/README.md:54`).
  - R1 has reported. #181 records the result and the decision (**proceed**) in 0004's new `## R1 result` section and in ch.9's order-3 row; this bundle builds on that. Precondition 0 below checks that this has landed on the base; it does not take it from this brief.
  - **#178 vs #181.** The maintainer's comment on #92 (2026-12-09) maps R1 → #178. #178 is R1's *implementation*, rule mining in the backtest. It closed as completed on 2026-12-09 via PR #187. The acceptance rule needs R1's *report*, and that is #181: the run on real history, with the decision recorded. Both are needed, and only #181 produces the report. The PR body names both.
  - The human decided at Plan (2026-12-09) to **accept 0004** and close #92.
  - On `main` (`2417b5a`), 0004 is still `status: draft` in `draft/`; `accepted/` does not exist yet, and the README's *Accepted* table says "None yet." (`docs/design/proposals/README.md:26-28`).

  ADR-0004 defines acceptance (`docs/design/adr/0004-proposal-and-spec-process.md:37-38`): "The file moves from `draft/` to `accepted/` and `status:` becomes `accepted` in the same change." After that the file is frozen (`:44`; `.github/workflows/docs-immutability.yml`). ADR-0004 is itself `status: Proposed` (`docs/design/adr/0004-proposal-and-spec-process.md:4`; `docs/design/adr/README.md:54`), so this is the first proposal accepted under a process ADR that is not yet accepted. CI already enforces its move-and-freeze rule, so the bundle follows it. Accepting ADR-0004 stays out of scope. Graduation criteria 2–4 (R2 #179, rules file #42) are what makes the proposal *implemented* later, not what makes it accepted: the template defines graduation as "how do we know it is done" (`docs/design/templates/proposal.md:46-49`).
- **Success criterion:** With the patch applied on top of #181's result, each point below holds. Check verifies by the commands named and by reading. **The base** throughout is the wave base this bundle builds on: `main` with #181 folded in, which the verify script receives as `$PDCA_VERIFY_BASE`, or as `$PDCA_BASE` if set; `engine/scripts/run-verify.sh:72` gives the precedence. It is **never bare `origin/main`**, which lacks #181's section.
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
- **Falsifiability:** C4-verify **cannot** produce red→green here. Every touched path is classified non-behavioural (`docs/*`, `.github/*`, `.oss-scanner/*`, `*.md`; `engine/scripts/run-verify.sh:149`), so with no test it exits UNVERIFIABLE (77) into SUMMARY §6, cleared by the human at sign-off. That is the same posture as #145 and #181. The real reds are:
  - **C4-ci is a genuine red for the main risk.** Once the file moves, any relative `.md` link still aimed at `draft/0004…` fails `docs_links.py` and `lint_docs.py`. Every relative-link site in point 2 (11 once #181 is folded) is in a `.md` file these checkers scan (`docs_links.py` scans every tracked `.md`).
  - **The grep of point 2 covers the one site no checker resolves,** the absolute URL in `enhancement.yml`. It is RED today: 11 lines on `main` (checked at Plan), 12 once #181's link is folded.
  - **Precondition 0** is red, and stops Do, on any base that lacks #181's section, its *proceed* decision or its ch.9 clause. Bare `main` at `2417b5a` gives 0 / 0 / 0 hits (checked at Plan). #181's brief pins both strings byte-for-byte.
  - **The rename diff of point 1** is red if Do touches 0004's body.
  - **Point 6** is the immutability simulation.
  - The prose points (3, 4) are a reading check, with `git grep -n "tracked in #92"` and `git grep -n "All three are drafts"` as their deterministic halves.
- **Invariant to restore:** The repository's design record states each proposal's lifecycle status consistently. The file's location (`draft/` or `accepted/`), its `status:`, the proposals index and every document that names the proposal's state or links to it all agree (ADR-0004 `:33-38`; proposals README `:10-12`). An accepted proposal's body is the text the decision was taken on, unedited at acceptance and frozen after it (ADR-0004 `:44`). Self-test: changing only the front matter, or only the index, cannot satisfy this. It binds the file location, its status and every referrer together.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 181
- **Ordering note:** Depends on #181 for two reasons:
  - Both edit 0004 and ch.9's order-3 row.
  - 0004 must carry #181's `## R1 result` section **before** it is frozen. The acceptance rule is "accepted when R1's report exists", and an accepted file cannot be edited afterwards.

  Under `wave_mode = "stack"`, this PR targets `main` and carries #181's commits. Merge the stack bottom-up: #181 first, then this one. 0004 is still `draft` on the PR's base either way, so the immutability check passes. No other open PR touches these files (checked at Plan).
- **Surfaces:** data
- **Difficulty:** medium. Every edit is mechanical, but the reach is wide: one rename plus about 15 link or prose sites in 9 other files, and a missed one is a broken link or a false statement in a frozen-adjacent record. Rated up for the reach.
- **Scope:** Accept proposal 0004 under ADR-0004: move it to `accepted/` with `status: accepted` in the same change, and bring every link to it, the proposals index, and the three statements of its status (root README, 0005 `:3676`, ch.9 order 3) into agreement, exactly as in points 1–4. / out of scope:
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
- **Repro instruction:** On `main` at `2417b5a`:
  - `git ls-tree -r origin/main -- docs/design/proposals/accepted/` prints nothing.
  - `git grep -n -E "draft/0004-rules-first-mined-from-history|\]\(0004-rules-first-mined-from-history" origin/main` prints 11 lines (the sites of point 2).
  - `docs/design/proposals/README.md:28` reads "None yet."
  - `README.md:27` reads "are drafts."
  - `0005-beancount-ledger.md:3676` reads "Proposals 0001–0004 are drafts, so none is frozen."

  On the wave base (#181 folded), ch.9 `:46` additionally holds `../proposals/draft/0004-…#r1-result` and "tracked in #92".
- **External dependencies:** none
- **Test file:** none: a docs-only patch. C4-verify reports it UNVERIFIABLE to §6 (`engine/scripts/run-verify.sh:149`, `:156`). C4-ci's link checks and the greps of points 1, 2, 4 and 6 are the deterministic checks.
- **Citations expected:** Do cites `path:line` on the wave base for every site it changes (the table in point 2, and points 3–4), and ADR-0004 `:37-38` for the move.
  - Make the move with `git mv` plus the one-line `status:` edit, so the diff is a rename.
  - Peer to mirror for the *Accepted* table: the *Draft* table's row format at `docs/design/proposals/README.md:18-24`.

  The PR body says `Fixes #92`. It names #181 as the report the acceptance rests on and #178 (PR #187) as the R1 implementation that produced it. It states that 0004's body is accepted unedited.
- **Prior-art check (triage cycles):** By path.
  - No proposal has ever been accepted: `docs/design/proposals/accepted/` has no tracked file on `main`, and the index says "None yet."
  - 0004's only commit at its current path is `7027b22` (renumbered from 0003). Ch.9 was last changed by `7acaca0` (#187).
  - No open PR touches any of the files in point 2, and no PR, open or closed, has #92 in its title or says `Fixes #92` (searched at Plan).
  - Related: #181 (Depends on, this batch); #179 and #42, the R2 work that later makes 0004 *implemented*.
- **Disposition hint:** likely-fix

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: all seven findings addressed in place. (1)–(2) Precondition 0 makes Do stop unless the base actually carries `## R1 result`, `**Decision: proceed.**` and the "tracked in #92" clause. Do cites and edits the strings it finds, and a separate grep checks that the `#r1-result` anchor resolves, because neither link checker checks fragments. #181's brief now pins the ch.9 clause byte-for-byte. (3) "The base" is defined as the wave base (`$PDCA_VERIFY_BASE` / `$PDCA_BASE`, never bare `origin/main`), and point 1 checks the rename in `patch.diff`. (4) #178 (R1 implementation, closed via PR #187) is reconciled with #181 (the report), and the PR body names both. (5) The 0005 `:3676` edit is cut to a status sync. (6) The referrers that stay true are listed as checked. (7) ADR-0004's `Proposed` status is noted. Accepting that ADR stays out of scope.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain a full gate run with the accepted path tracked — the docs check went from the frozen log’s exact 11 errors to 0 locally when the complete patch was staged, but this sandbox could not install the pinned gate tools, and the bundle verifier has no pytest test for this docs-only change (`.github/docs-check/docs_links.py:291`; `gate-logs/C4-ci.log:256`; `gate-logs/C4-verify.log:10`).; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain a full gate run with the rename tracked — the docs check went from the frozen run’s 11 errors to 0 locally, but this sandbox could not install gate dependencies and the docs-only bundle has no pytest oracle (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:256–279`, `gate-logs/C4-verify.log:10`).; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
