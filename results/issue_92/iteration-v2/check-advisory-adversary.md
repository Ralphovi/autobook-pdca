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
