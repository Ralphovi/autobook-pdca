# Build notes: issue 181 / record-r1-premise-result

Base: `Ralphovi/autobook` `main` at `2417b5a`. Docs only: 2 files, +50 / -1.

## Changes (`path:line` on `main`)

1. `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:235`:
   new `## R1 result` section between the end of *Alternatives considered*
   (`:234`) and `## Graduation criteria` (`:236`). In the patched file the new
   heading is at `:236`.
2. `docs/design/architecture/09-build-order-and-roadmap.md:46`: the clause
   `; no report on real history is recorded yet (#181), so the decision is open`
   is replaced by the brief's ch.9 block. The status word and the rest of the row
   are unchanged.

## Choices

- Prose in the 0004 block is re-wrapped to about 80 columns, which criterion 1
  allows. The table lines are unpadded and byte-for-byte, and
  `**Decision: proceed.**` starts its line.
- No figure was recomputed, added or changed.
- Left alone as out of scope: 0004's front matter, *Graduation criteria*,
  *Risks*, *Open questions* (including the mining-thresholds one), the proposals
  README and 0005.

## Checks run

- Script comparing the patched files with the brief and with `HEAD`:
  - the 0004 section equals the brief block after whitespace normalisation;
  - removing the section gives back `HEAD`'s 0004 exactly;
  - ch.9 equals `HEAD`'s ch.9 with only that one clause replaced;
  - row 46 has 6 `|` characters before and after.
- The 10 table lines and `**Decision: proceed.**`: 1 `git grep -nF` hit each in
  0004, 0 occurrences on `HEAD`.
- `^## R1 result$`: one hit (0004 `:236`). The old ch.9 clause: no hits.
  `Decision: proceed` in ch.9 and the `#92` clause: line 46 only.
- `./engine/nox.sh gate` on the worktree: exit 0. typos ran; `lint_docs` OK;
  `docs_links` 0 broken.
- Commit hooks: `gitleaks stdin` on both files found no leaks, and
  `git diff --check` is clean. Neither file matches the `forbid-machine-local-files`
  pattern (`.pre-commit-config.yaml:22`). I did not run `pre-commit` itself,
  since nothing is staged or committed in this beat.
- The text's reference to "chapter 9, orders 12 and 13" matches those rows
  (`09-build-order-and-roadmap.md:55-56`: shadow evidence, thresholds lowered on
  evidence).

## No test file

The brief names none. C4-verify should report UNVERIFIABLE (77) into §6. The
grep checks above stand in for red/green.

## Refuting the check

- **(a) Genuine red?** Yes for the greps: on `HEAD` (the fix reverted) the 11
  fixed strings occur 0 times, 0004 has no R1 section, and the old "decision is
  open" clause is present once. There is no automated test that goes red.
- **(b) Production path?** Yes: the checks read the two documents the patch
  changes. There is no code path.
- **(c) Fixture includes the fault?** There is no fixture; the checks run against
  the real files. What they cannot show is that the figures match the human's
  off-repo report. They only show the figures match the brief.

## For sign-off

- Please confirm the wording of the **Corpus** limit in the new section
  (exported from a Beancount ledger built outside the GnuCash conversion; B1 not
  run). The brief's plan-review response asks for this.
- Please confirm the figures against your local report. Nothing in the cycle can.
- PR body, per the brief: `Fixes #181`, `Refs #92`, and say the numbers are your
  counts-only report. Merge this before #92's PR.
