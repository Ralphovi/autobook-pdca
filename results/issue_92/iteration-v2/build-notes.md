# Build notes — issue 92 / accept-proposal-0004 (iteration 2)

Base: `88fb136` (`pdca-integrate: issue_181`), the worktree HEAD and the same sha as
`stack-base-tip`. `PDCA_BASE` and `PDCA_VERIFY_BASE` were unset in the Do shell. Every
`path:line` below is on that base.

## Carry-forward: why C4-ci was red, and why the patch content is unchanged

The failing gate was `nox -s gate` → `docs` → `docs_links.py`, with 11 "broken link" lines,
all pointing at `…/accepted/0004-rules-first-mined-from-history.md`
(`iteration-v1/gate-logs/C4-ci.log:122-133`). The links are correct. The target file was
**untracked** in the gate's tree:

- The driver rebuilds the gate tree as base + `patch.diff` with a plain `git apply`
  (`autobook-pdca/src/pdca_harness/worktree.py:280`, in `rebuild_for_gate`). A plain apply
  writes the renamed file to disk but does not add it to the index.
- `docs_links.py` treats a link as resolved only if it points at a **tracked** file
  (`git ls-files`; module docstring, `.github/docs-check/docs_links.py:29-30`).
- Any patch that adds a new `.md` file and links to it is therefore red under this gate,
  whatever its content. Deferred finding #2 in `deferred-findings.json` says the same.

I reproduced both cases in the worktree, using the same patch bytes and the project runner
(`PDCA_WORKTREE=… ./engine/nox.sh docs`):

| Tree | `docs_links` result |
|---|---|
| base + `git apply patch.diff` (what `worktree.py:280` does) | `154 relative links in 42 Markdown files, 11 broken` — the C4-ci log, byte for byte |
| the same tree + `git add -N docs/design/proposals/accepted/` | `155 relative links in 43 Markdown files, 0 broken` |
| base + `git apply --index patch.diff` (= `git mv` + staged edits, what the publish commit holds) | full `./engine/nox.sh gate`: all 8 sessions succeed. `test-3.14`: 1830 passed, 1 skipped, 15 deselected. `lint_docs: OK`; `docs_links: 155 … 0 broken` |

This run also answers the carry-forward request for "a full gate run with the accepted path
tracked": it is the third row.

I did **not** change the patch to make plain `git apply` go green. That is impossible without
weakening the target's checker. For example, making `docs_links.py` also accept untracked
files on disk would break point 5 ("nothing else changes") and loosen a CI check in the
target repo just to suit the harness. The fix belongs in the harness:
`rebuild_for_gate` (and `stage`, `worktree.py:336`) should run `git apply --index`, or
`git add -N` the added paths after applying. On GitHub the file is committed, so the
target's own CI never shows this red. The regenerated `patch.diff` is byte-identical to
iteration 1's (`cmp` returned no difference). The rejected item was the gate environment,
not the patch content.

NEEDS-HUMAN external dependency: gate tree tracks files added by patch.diff — `rebuild_for_gate` (`src/pdca_harness/worktree.py:280`) applies `patch.diff` without `--index`, so the new `accepted/0004-…md` is untracked and the target's `docs_links.py` (which only resolves links to `git ls-files` entries) reports 11 false "broken link" errors. The driver's C4-ci therefore cannot go green for this patch. Evidence that it is green once the file is tracked is in the table above (full `nox -s gate`, all sessions succeed). A human should clear C4-ci on that evidence, or re-run the gate after `git add -N` / `git apply --index`.

```toml
[[doctor.checks]]
id    = "gate-tree-indexes-added-files"   # the harness must stage files a patch adds before gating
cmd   = "grep -qE '\"apply\", \"--index\"|\"add\", \"-N\"|\"add\", \"--intent-to-add\"' src/pdca_harness/worktree.py"
hint  = "Make rebuild_for_gate/stage in src/pdca_harness/worktree.py run `git apply --index` (or `git add -N` the added paths) so link checkers that read `git ls-files` see new files"
level = "WARN"
```

## Precondition 0 — passed (on the base, before any edit)

- `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236`: `## R1 result` (one hit)
- `…/draft/0004-rules-first-mined-from-history.md:281`: `**Decision: proceed.** History is dense and consistent enough …` (one hit)
- `docs/design/architecture/09-build-order-and-roadmap.md:46`: `… **Decision: proceed**; the acceptance of proposal 0004 is tracked in #92. |` (one hit, `:46`)

I edited the strings found at these lines, not strings copied from the brief.

## What changed (all `path:line` on base `88fb136`)

The move follows ADR-0004 (`docs/design/adr/0004-proposal-and-spec-process.md:37-38`):
`draft/0004-…md` → `accepted/0004-…md` as a rename, plus `:4` `status: draft` →
`status: accepted`. The rename's numstat is `1 1`, so the body is byte-identical, including
`## R1 result` (`:236`) and "It is accepted when R1's report exists" in the header.

| Site | Change |
|---|---|
| `.github/ISSUE_TEMPLATE/enhancement.yml:28` | absolute URL `…/blob/main/docs/design/proposals/draft/…` → `…/accepted/…` |
| `.oss-scanner/threat_model.md:9` | link → `../docs/design/proposals/accepted/0004-…md` |
| `README.md:24` | link → `docs/design/proposals/accepted/0004-…md` |
| `README.md:26-27` | "All three are drafts." → "0005 and 0002 are drafts; 0004 is accepted." (re-wrapped over the same two lines) |
| `README.md:143` | link text and target → `accepted/` |
| `docs/design/README.md:51`, `:98` | link → `proposals/accepted/0004-…md` |
| `docs/design/architecture/01-introduction-and-goals.md:17` | link → `../proposals/accepted/0004-…md` |
| `docs/design/architecture/09-build-order-and-roadmap.md:17` | link → `../proposals/accepted/0004-…md` |
| `…/09-build-order-and-roadmap.md:46` | `../proposals/draft/0004-…md#r1-result` → `../proposals/accepted/0004-…md#r1-result`; "; the acceptance of proposal 0004 is tracked in #92" → "; proposal 0004 is accepted". A script confirmed that the new line equals the base line with exactly these two replacements, and that it still has 6 pipes on one line |
| `docs/design/architecture/README.md:22` | link → `../proposals/accepted/0004-…md` |
| `docs/design/proposals/README.md:23` | 0004 row removed from *Draft* |
| `docs/design/proposals/README.md:28` | "None yet." → `\| # \| Title \| Tracking \|` table with the 0004 row, in the row format of `:18-24` |
| `docs/design/proposals/README.md:54` | "It is accepted when R1, rule mining in the backtest, has reported." → "It was accepted when R1 had reported: the result and the decision are its *R1 result* section (#181)." The rest of `:51-54` is unchanged |
| `docs/design/proposals/draft/0005-beancount-ledger.md:24` | `0004-…md` → `../accepted/0004-…md` |
| `…/0005-beancount-ledger.md:3676-3680` | "Proposals 0001–0004 are drafts, so none is frozen." → "Proposals 0001–0003 are drafts, so none is frozen; proposal 0004 is accepted." The item is re-wrapped, which the brief allows; its base `:3678` already ran past the file's width. A word-by-word diff of the item shows only `0001–0004`→`0001–0003` and `frozen.`→`frozen; proposal 0004 is accepted.` |

Judgement calls:
- I did not re-wrap `0005:24`, although it is now longer. Re-wrapping would touch `:25`,
  and point 5 limits 0005 to `:24` and `:3676`.
- 0004's only relative link, `:31` `../../architecture/09-build-order-and-roadmap.md`,
  still resolves after the move because `draft/` and `accepted/` are at the same depth.
  `docs_links` shows 0 broken. This matters because the file is frozen once merged.

## Results against the success criterion (tree = base + `git apply --index patch.diff`)

- **Point 1:** `accepted/0004-…md` exists and `draft/0004-…md` is gone. `:4` is
  `status: accepted` with no comment. `patch.diff` has `rename from`/`rename to` with
  exactly one `-`/`+` pair, the `status:` line (`similarity index 99%`).
- **Point 2:** the old-path grep returns nothing (12 lines on the base). `^## R1 result$` in
  the accepted file gives one line (`:236`). The `#r1-result` link grep gives
  `09-build-order-and-roadmap.md:46` only.
- **Points 3–4:** `tracked in #92`, `All three are drafts` and `0001–0004 are drafts` each
  return nothing. I read the index table and paragraph.
- **Point 5:** `git diff --cached -M --numstat` lists the rename and the nine referrer
  files only.
- **Point 6:** I ran the workflow's own `run:` block, extracted verbatim from
  `.github/workflows/docs-immutability.yml`, with `BASE_SHA=origin/main` and `HEAD_SHA` a
  dangling commit of the staged tree (`0a4f209`). It printed "No immutable design documents
  were modified." and exited 0. Its name-status shows `R084` for 0004 (the 16% is #181's
  section, which is not on `origin/main`) and `M` for 0005; both are `draft` on
  `origin/main`.
- **Point 7:** the full `./engine/nox.sh gate` is green with the file tracked (see the table
  above). With the driver's plain-apply rebuild it is red, as explained above.
- **Commit-ready:** the target's pre-commit hook (secret guard: forbid machine-local files,
  then gitleaks twice) ran on the staged index and exited 0. No formatter covers `.md`/`.yml`
  in this repo; `fmt`/`lint`/`typos` are green in the gate run.

## Refuting the evidence

There is no test file, as the brief says (docs-only; C4-verify reports UNVERIFIABLE,
`engine/scripts/run-verify.sh:149`). The binding checks are the repo's link checkers and the
greps.

- **(a) Genuine red? Yes.** I applied only the 0004 rename and `status:` hunk
  (`git apply --index --include='docs/design/proposals/*/0004-*'`) and left all nine
  referrers at the base. `./engine/nox.sh docs` failed: `lint_docs: 10 finding(s)`,
  `Session docs failed`. The old-path grep returned 12 lines. With the full patch it passes
  and the grep returns 0. This red covers the relative links. The absolute URL in
  `enhancement.yml` and the prose status statements are covered only by the greps (red on
  the base, green after) and by reading.
- **(b) Production path? Yes.** The repo's own checkers (`lint_docs.py`, `docs_links.py`)
  ran on the real files through the project runner, and the immutability check was the
  workflow's own script.
- **(c) Fixture includes the fault? Yes.** The red run had the real moved file and the real
  stale referrers; nothing was curated. The harness-red reproduction ran on the exact
  `patch.diff` bytes the driver applies.

## Left behind (harmless)

The worktree is left with the patch applied and staged. The driver resets it before gating.
`git commit-tree` created one unreferenced commit object (`0a4f209`) for point 6. No ref
moved and nothing was pushed.

## For sign-off

- C4-ci: see the NEEDS-HUMAN item above. The red is caused by the harness, and this
  evidence shows the gate green on the tree the publish commit will hold.
- Merging freezes 0004 as written, including its GnuCash-era wording, the *Never mined*
  exclusion that 0005 overrides, and the R1 caveat that the numbers are not from the
  verified B1 conversion. The brief records this as the human's decision.
- CI does not check the `#r1-result` anchor (`docs/tools/lint_docs.py:110-111`). I checked
  the heading with grep (`accepted/0004…md:236`).
- ADR-0004, the process document, is still `Proposed`. That is out of scope here.
- The URL in `enhancement.yml` returns 404 until the PR merges, which is expected.
  Merge #181 first, then this one.
- For the PR text: `Fixes #92`. The acceptance rests on #181's report; #178 (PR #187) is
  the R1 implementation that produced it; 0004's body is accepted unedited.
