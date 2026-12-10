# Build notes — issue 92 / accept-proposal-0004

Base: `88fb136` (`pdca-integrate: issue_181`, tip of `pdca-integration/main-rb9e75bc2b552`;
the same sha as `stack-base-tip`). `PDCA_BASE` and `PDCA_VERIFY_BASE` were unset in the Do
shell, so I used the worktree HEAD. All `path:line` below are on that base.

## Precondition 0 — passed

One hit each, found before any edit:

- `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236` — `## R1 result`
- `…/0004-rules-first-mined-from-history.md:281` — `**Decision: proceed.** History is dense and consistent enough …`
- `docs/design/architecture/09-build-order-and-roadmap.md:46` — `**Decision: proceed**; the acceptance of proposal 0004 is tracked in #92.`

## What changed

The move (ADR-0004 `docs/design/adr/0004-proposal-and-spec-process.md:37-38`): `git mv`
`draft/0004-…md` → `accepted/0004-…md`, plus `status: draft` → `status: accepted` at `:4`.
numstat for the rename is `1 1`, so the body is byte-identical.

| Site (base) | Change |
|---|---|
| `.github/ISSUE_TEMPLATE/enhancement.yml:28` | URL `draft/` → `accepted/` |
| `.oss-scanner/threat_model.md:9` | link target |
| `README.md:24` | link target |
| `README.md:26-27` | "All three are drafts." → "0005 and 0002 are drafts; 0004 is accepted." |
| `README.md:143` | link text and target |
| `docs/design/README.md:51`, `:98` | link targets |
| `docs/design/architecture/01-introduction-and-goals.md:17` | link target |
| `docs/design/architecture/09-build-order-and-roadmap.md:17` | link target |
| `…/09-build-order-and-roadmap.md:46` | `#r1-result` link target; "; the acceptance of proposal 0004 is tracked in #92" → "; proposal 0004 is accepted" |
| `docs/design/architecture/README.md:22` | link target |
| `docs/design/proposals/README.md:23` | row removed from *Draft* |
| `…/proposals/README.md:28` | "None yet." → table with the 0004 row, same format as `:18-24` |
| `…/proposals/README.md:54` | "It is accepted when R1 … has reported." → "It was accepted when R1 had reported: … (#181)." |
| `docs/design/proposals/draft/0005-beancount-ledger.md:24` | `0004-…md` → `../accepted/0004-…md` |
| `…/0005-beancount-ledger.md:3676-3680` | status sentence; list item re-wrapped |

Judgement calls:

- I re-wrapped the 0005 list item, which the brief allows. A script compared the whole file
  word by word: only the link target and the status sentence differ.
- I did not re-wrap `0005:24`, although the longer link takes it slightly over the usual
  width. Re-wrapping would touch `:25`, and point 5 limits 0005 to `:24` and `:3676`.

## Checked before moving: links inside the frozen file

0004 can't be edited after this, so a relative link in its body that broke on the move
would stay broken. It has exactly one, `:31` `../../architecture/09-build-order-and-roadmap.md`.
`draft/` and `accepted/` are at the same depth, so it still resolves (`docs_links.py`
confirms: 0 broken).

## Results

- Point 1: `accepted/` file exists, `draft/` file gone, `:4` is `status: accepted` with no
  comment; the patch has a `rename from`/`rename to` pair with one `-`/`+` line.
- Point 2: old-path grep is empty (12 lines on the base). `^## R1 result$` is one line
  (`:236`); the `#r1-result` link grep returns ch.9 `:46`.
- Points 3–4: `tracked in #92`, `All three are drafts` and `0001–0004` all return nothing.
  Ch.9 `:46` equals the base line with exactly the two intended replacements.
- Point 5: `--name-status` lists the rename and the nine files in the table, nothing else.
- Point 6: I ran the workflow's own `run:` script from `docs-immutability.yml` with
  `BASE_SHA=origin/main` and a dangling commit of the staged tree:
  "No immutable design documents were modified.", exit 0. Against `origin/main` it sees
  the rename as `R084` (because #181's section is included) and `M` on 0005; both are
  `draft` there.
- Point 7: `./engine/nox.sh gate` is green, all sessions (1830 passed, 1 skipped for the
  missing `gnucash` module, 15 deselected; typos ran; `docs_links` 155 links, 0 broken).
- Target commit hook (secret guard, `.git/hooks/pre-commit`) run on the staged index: exit 0.
- `patch.diff` passes `git apply --cached --check` against the base.

Scratch left behind, all harmless: a `patchcheck.index` file in the worktree's git admin
directory (used for the apply check) and one unreferenced commit object `ee509db` (used for
point 6). No ref moved, nothing pushed.

## Refuting the evidence

There is no test file (the brief: docs-only, C4-verify reports UNVERIFIABLE). The
deterministic stand-ins are the link checkers and the greps.

- **(a) Genuine red?** Yes. I kept the move, reverted the nine referrer files to the base,
  and ran `./engine/nox.sh docs`: it failed (`lint_docs: 10 finding(s)`), and
  `docs_links.py` run directly reported 11 broken links. I then restored the files; the
  tree hash matches the patched tree. This red covers the relative links only. The
  absolute URL in `enhancement.yml` and the prose statements are covered only by the greps
  (red on the base) and by reading.
- **(b) Production path?** Yes. The repo's own checkers ran on the real files, through the
  project's runner, and the immutability check was the workflow's own script.
- **(c) Fixture includes the fault?** Yes. The red run had the real moved file and the real
  stale referrers; nothing was curated.

## For sign-off

- Merging freezes 0004 as written, including its GnuCash-era wording, the *Never mined*
  exclusion that 0005 overrides, and the R1 caveat that the numbers are not from the
  verified B1 conversion (`0004:276-279`). The brief records that as your decision.
- The `#r1-result` anchor is not checked by CI (neither checker looks at fragments). I
  checked the heading by grep; one click on the PR's rendered ch.9 would confirm it on
  GitHub.
- ADR-0004, which defines this process, is still `Proposed` (out of scope here).
- The `enhancement.yml` URL points at `blob/main/…/accepted/…`, so it 404s until the PR is
  merged. That is expected.
- Merge order: #181 first, then this one.
- For the PR text: `Fixes #92`; the acceptance rests on #181's report; #178 (PR #187) is
  the R1 implementation that produced it; 0004's body is accepted unedited.
