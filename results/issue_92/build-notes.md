# Build notes — issue 92 / accept-proposal-0004 (iteration 3)

Base: `88fb136` (`pdca-integrate: issue_181`). It is the worktree HEAD and equals
`stack-base-tip`. `PDCA_BASE` and `PDCA_VERIFY_BASE` were unset in the Do shell. Every
`path:line` below is on that base.

## Carry-forward (iterations 1 and 2): C4-ci is red because of the harness, so re-iterating will not change it

Both previous rounds failed for the same reason: `nox -s gate` → `docs` → `docs_links.py`
reported 11 "broken link" lines, all aimed at `…/accepted/0004-rules-first-mined-from-history.md`
(`iteration-v2/gate-logs/C4-ci.log`, the `docs_links` block). The links are right. The file
they point to is **untracked** in the tree the gate reads:

- `rebuild_for_gate` resets the lane to the base and then runs a plain `git apply patch.diff`,
  without `--index` (`autobook-pdca/src/pdca_harness/worktree.py:260`, `:280`). The renamed
  file lands on disk but is not added to the index. `stage` does the same at `:336`.
- `docs_links.py` counts a link as resolved only when it points at a **tracked** file
  (`git ls-files`; module docstring, `.github/docs-check/docs_links.py:29-30`).
- So under this gate, any patch that adds a `.md` file and links to it goes red, whatever
  the patch says. A plain `git apply` never touches the index, so no `patch.diff` content
  can change that. The only target-side workaround is to make the target's checker accept
  untracked files on disk. That would loosen a CI check in the target repo to suit the harness
  and would break point 5 ("nothing else changes"). I did not do it.

**Since iteration 3, `patch.diff` is byte-identical to iteration 2's (`cmp` reports no
difference).** I rebuilt from the base and re-checked every point below myself. I made no
content change because none is warranted: iteration 2's review passed C1/C2/C3/C5/T1/T2 on this
diff, and its only implementation-level item was the gate run with the file tracked. That run
is below. A fourth auto-iterate would fail in exactly the same way. **The human should stop
auto-iterating this bundle** and either clear C4-ci on the evidence below or fix the harness
and re-gate.

### Evidence: the same patch bytes, run through the project runner (`PDCA_WORKTREE=… ./engine/nox.sh …`)

| Tree | Result |
|---|---|
| base + `git apply --index patch.diff`, i.e. the rename tracked, which is what the publish commit holds. `git ls-files --error-unmatch docs/design/proposals/accepted/0004-…md` succeeds (the reviewer's suggested precondition) | **full `./engine/nox.sh gate`, exit 0**: `gate, fmt, lint, types, test-3.14, licences-3.14, typos, docs`, all `success`. `test-3.14`: 1830 passed, 1 skipped, 15 deselected. `lint_docs: OK (7 ADR(s) checked)`; `docs_links: 155 relative links in 42 Markdown files, 0 broken`. Full log: `gate-evidence-indexed.log` in this bundle |
| the same tree after `git reset` (index back at the base, what `worktree.py:280` produces) | `./engine/nox.sh docs`: `docs_links: 154 relative links in 42 Markdown files, 11 broken`, the same 11 lines as the frozen C4-ci log |

NEEDS-HUMAN external dependency: gate tree tracks files added by patch.diff — `rebuild_for_gate` (`autobook-pdca/src/pdca_harness/worktree.py:280`) applies `patch.diff` without `--index`, so the renamed `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md` is untracked and the target's `docs_links.py` (which resolves links only against `git ls-files`) reports 11 false broken links. The driver's C4-ci cannot go green for this patch, and three iterations have now produced the same red. The full `nox -s gate` is green on base + `git apply --index patch.diff` (`gate-evidence-indexed.log`). A human should clear C4-ci on that evidence, or fix `rebuild_for_gate`/`stage` to run `git apply --index` (or `git add -N` the added paths) and re-gate, and should stop auto-iterate for this bundle.

```toml
[[doctor.checks]]
id    = "gate-tree-indexes-added-files"   # the gate tree must track files a patch adds
cmd   = "grep -qE '\"apply\", \"--index\"|\"add\", \"-N\"|\"add\", \"--intent-to-add\"' src/pdca_harness/worktree.py"
hint  = "Make rebuild_for_gate/stage in src/pdca_harness/worktree.py run `git apply --index` (or `git add -N` the added paths), so link checkers that read `git ls-files` see files a patch adds or renames"
level = "WARN"
```

## Precondition 0: passed on the base, before any edit

- `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236`: `## R1 result` (exactly one hit).
- `…/draft/0004-rules-first-mined-from-history.md:281`: `**Decision: proceed.** History is dense and consistent …` (exactly one hit).
- `docs/design/architecture/09-build-order-and-roadmap.md:46`: `… **Decision: proceed**; the acceptance of proposal 0004 is tracked in #92. |` (exactly `:46`).

I edited the strings found at these lines, not strings copied from the brief.

## What changed (`path:line` on base `88fb136`)

The move follows ADR-0004 (`docs/design/adr/0004-proposal-and-spec-process.md:37-38`):
`draft/0004-…md` → `accepted/0004-…md` as a rename (`git mv`), plus `:4` `status: draft` →
`status: accepted`. The rename's numstat is `1 1` (`similarity index 99%`), so the body is
byte-identical, including `## R1 result` (`:236`) and the header's "It is accepted when R1's
report exists".

| Site | Change |
|---|---|
| `.github/ISSUE_TEMPLATE/enhancement.yml:28` | absolute URL `…/blob/main/docs/design/proposals/draft/0004-…md` → `…/accepted/0004-…md` |
| `.oss-scanner/threat_model.md:9` | → `../docs/design/proposals/accepted/0004-…md` |
| `README.md:24` | → `docs/design/proposals/accepted/0004-…md` |
| `README.md:26-27` | "All three are drafts." → "0005 and 0002 are drafts; 0004 is accepted." (re-wrapped within the same two lines) |
| `README.md:143` | link text and target → `docs/design/proposals/accepted/0004-…md` |
| `docs/design/README.md:51`, `:98` | → `proposals/accepted/0004-…md` |
| `docs/design/architecture/01-introduction-and-goals.md:17` | → `../proposals/accepted/0004-…md` |
| `docs/design/architecture/09-build-order-and-roadmap.md:17` | → `../proposals/accepted/0004-…md` |
| `…/09-build-order-and-roadmap.md:46` | `../proposals/draft/0004-…md#r1-result` → `../proposals/accepted/0004-…md#r1-result`; "; the acceptance of proposal 0004 is tracked in #92" → "; proposal 0004 is accepted". Nothing else in the row changes, and it stays one table line (see the hunk in `patch.diff`) |
| `docs/design/architecture/README.md:22` | → `../proposals/accepted/0004-…md` |
| `docs/design/proposals/README.md:23` | 0004 row removed from *Draft* |
| `docs/design/proposals/README.md:28` | "None yet." → a `\| # \| Title \| Tracking \|` table with the one 0004 row, mirroring the *Draft* row format at `:18-24` |
| `docs/design/proposals/README.md:54` | "It is accepted when R1, rule mining in the backtest, has reported." → "It was accepted when R1 had reported: the result and the decision are its *R1 result* section (#181)." Lines `:51-53` are unchanged (the new sentence wraps onto one added line) |
| `docs/design/proposals/draft/0005-beancount-ledger.md:24` | `0004-…md` → `../accepted/0004-…md` |
| `…/0005-beancount-ledger.md:3676-3680` | "Proposals 0001–0004 are drafts, so none is frozen." → "Proposals 0001–0003 are drafts, so none is frozen; proposal 0004 is accepted." The rest of the item is re-wrapped, as the brief allows, with its words unchanged |

Judgement calls:
- I did not re-wrap `0005:24`, although it now runs longer. Re-wrapping would touch `:25`, and
  point 5 limits 0005 to `:24` and `:3676`.
- 0004's only relative link (`:31`, `../../architecture/09-build-order-and-roadmap.md`) still
  resolves after the move, because `draft/` and `accepted/` sit at the same depth. This
  matters because the file is frozen once merged.

## Results against the success criterion (tree = base + `git apply --index patch.diff`)

- **Point 1:** `accepted/0004-…md` exists and `draft/0004-…md` does not. `:4` reads
  `status: accepted` with no comment. `git diff -M HEAD -- <draft> <accepted>` shows exactly
  one content pair, `-status: draft` / `+status: accepted`, and `patch.diff` carries
  `rename from`/`rename to`.
- **Point 2:** the old-path grep returns nothing (exit 1; 12 lines on the base).
  `^## R1 result$` in the accepted file: one line (`:236`). The `#r1-result` link grep returns
  exactly `09-build-order-and-roadmap.md:46`.
- **Points 3–4:** `git grep` for `tracked in #92`, `All three are drafts` and
  `0001–0004 are drafts` each return nothing. I read the index tables and paragraph.
- **Point 5:** `git diff --cached -M --numstat` lists the 0004 rename and the nine referrer
  files only. In 0005, only the `:24` and `:3676-3680` hunks change.
- **Point 6:** I ran the `run:` block of `.github/workflows/docs-immutability.yml:52-269`
  verbatim, with `BASE_SHA=origin/main` (`2417b5a`) and `HEAD_SHA` set to a dangling commit of
  the staged tree (`05661b8`). It printed "No immutable design documents were modified." and
  exited 0. On `origin/main`, 0004 and 0005 are both `status: draft`, and the `accepted/`
  path is absent.
- **Point 7:** the full gate is green with the file tracked (table above). It is red only under
  the driver's plain-apply rebuild.
- **Commit-ready:** the target's pre-commit hooks (`.pre-commit-config.yaml`:
  forbid-machine-local-files, then gitleaks on the diff and on the staged blobs) ran on the
  staged index and passed. No formatter covers `.md` or `.yml` here. `fmt`, `lint` and `typos`
  are green in the gate run.

## Refuting the evidence

The brief names no test file: this is a docs-only patch, and C4-verify reports UNVERIFIABLE
(`engine/scripts/run-verify.sh:149`, `:156`). The deterministic oracles are the link
checkers and the greps above.

- **(a) Genuine red?** Yes. With the patch reverted (the base `88fb136`), the point-2 grep
  returns 12 lines, `git grep "tracked in #92"` returns `09-…md:46`, `accepted/` holds no
  tracked file, and the index says "None yet." With the patch applied, all of these flip.
  `docs_links` also bites on a partial fix: the plain-apply tree above shows that any link
  whose target is not a tracked file is reported (11 lines).
- **(b) Production path?** Yes. The checks ran on the real target tree through the project
  runner (`./engine/nox.sh gate`, the target's `noxfile.py`) and on the workflow's own
  immutability script, not on copies.
- **(c) Fixture includes the fault?** Yes. The "fault" is every referrer of the old path.
  The grep and `docs_links.py` scan the whole tree (every tracked `.md`), not a curated
  subset. The one referrer no checker resolves, the absolute URL in `enhancement.yml:28`, is
  covered by the point-2 grep, which spans all files.

## Housekeeping: files written outside the roots

By mistake I wrote two scratch files outside the worktree and bundle:
`/tmp/issue92-gate-indexed.log` (the gate log, copied into this bundle as
`gate-evidence-indexed.log`) and `/dev/shm/issue92-immut.sh` (the workflow's `run:` block,
extracted for point 6). Neither holds anything sensitive. Per the harness rules I did not
delete them, so they are left for the harness or a human to remove. The worktree is left
with the patch applied and staged (`git apply --index`). `rebuild_for_gate` resets it before
any gate run.
