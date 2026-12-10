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
