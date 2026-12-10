# Build notes — issue 182 / record-d0-d2-and-the-d3-d4-decision

Docs-only record. Two files, `patch.diff` against `main` at `c63d642`. No test file
(the brief says none). Nothing pushed, no PR.

## Edits

Base line numbers are on `c63d642`; "now" is the patched tree.

`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`

| Base | Now | Change |
|---|---|---|
| `:600` | `:601-603` | D4 *Status* bullet added after *Stopping point* |
| `:648-650` | `:653-735` | `## D2 result` inserted between *Alternatives considered* and *Graduation criteria* (now `:736`) |
| `:717-725` | `:803-813` | three *Open questions* bullets replaced; *Stamping default* follows unchanged (`:814`) |

`docs/design/architecture/09-build-order-and-roadmap.md`

| Line | Change |
|---|---|
| `:47` | `partly done.` → `done.`; the "Open, both the human's …" sentence replaced by the order-4 block |
| `:55` | status cell `planned` → the order-12 block |

## How it was built

The five blocks were spliced out of `brief.md` by script (fenced block, dedented by two
spaces), with each anchor asserted to match exactly once. Nothing was retyped, and I did
not re-wrap: the blocks are slightly wider than the file's usual wrap in places, which
the brief permits either way and no gate objects to.

No alternative design was weighed: the brief fixes both the wording and the sites.

## Verification

- `engine/nox.sh gate` with `$PDCA_WORKTREE`: exit 0. fmt, lint, types, test-3.14
  (1830 passed, 1 skipped for missing `gnucash`, 15 deselected), licences, typos, docs
  (`docs_links`: 157 relative links, 0 broken).
- Criteria 1–4 greps, base → patched:
  - eight table lines: 0 → 1 each (`:701-708`);
  - `**Decision: keep D3; defer D4.**`: 0 → 1 (`:725`);
  - `^## D2 result$`: 0 → 1 (`:653`);
  - `**Status:** deferred until there is meaningful demand`: 0 → 1;
  - `Tag provenance — answered`: `:717` → none;
  - `D0 checks this; open until it does`: `:725` → none;
  - `**[OPEN] Tag provenance.**` and `**Paperless permissions — answered.**`: 0 → 1 each;
  - ch.9 old sentence: `:47` → none;
  - ch.9 `Decision: keep D3; defer D4`: none → `:47` only;
  - ch.9 `D4 is deferred until there is meaningful demand`: none → `:55` only.
- All five blocks appear verbatim exactly once in their target file.
- Ch.9: only lines 47 and 55 differ; each still has 6 pipes.
- Byte-identical to base: *Graduation criteria*, *Changes to proposal 0001*, the §8
  intro with the order line, §5.2, §9, *Risks*. Front matter still `status: draft`.
- `git diff --check` clean. The installed pre-commit hook, run on both files staged
  (then unstaged): gitleaks passed twice, the machine-local-file rule had nothing to check.
- Link fragment `#d2-result` is the GitHub slug of `## D2 result`; read by eye in both
  ch.9 links, since the link checker skips fragments.

## Refuting the check

There is no test file, so these are answered for the greps that stand in for it.

- **(a) Genuine red?** Yes, for the presence and removal of the text. Each grep above was
  run against `c63d642` (the fix reverted) and against the patched tree, and flipped.
  `^status: draft$` is a no-change guard and hits on both, as it should.
- **(b) Production path?** Yes: the greps and the docs gate read the real files in the
  worktree. The documents are the deliverable.
- **(c) Fixture includes the fault?** Yes: the red side is the real base tree with the
  stale "decision is open" and "D0 checks this" sentences in it.

What none of this proves: that the figures and the decision match the human's data.
C4-verify will report UNVERIFIABLE, as the brief expects.

## For sign-off

The four confirmations the brief asks of the human, with where each lands:

1. The decision "keep D3; defer D4" is yours (0002 `:725`, ch.9 `:47`).
2. Every figure matches your local reports and checks, including the two that come from
   neither linkage report: the exact-amount sample (133 / 122 / 85 / 37 / 36) and the
   2,319 ownership count.
3. You want that sample and the setup details ("in euros", "runs outside paperless") on
   a public record. If not, say which to drop and Do rebuilds.
4. You agree with the D3 rationale and the "revised under §8 D2's rule" framing. Note
   that §8 D2 (`:575-577`, line numbers unchanged by the patch) says the proposal "stops at D1" on a small
   share, while the decision keeps D3. The *Decision* paragraph explains this (D1 left
   the build order, so the revision is the one recorded), and §8 D2 itself is left
   unedited.

A hand check of the figures against each other found no inconsistency (period rows add
up to the totals, the 2024–2026 row to its three years, matching counts to 21,328, and
716 + 46 = 762). That is internal consistency only, not a match against your reports.

PR body, per the brief: `Fixes #182`, say the figures are the human's counts-only
report, and note that #41 (D3) stays planned and #10 (D4) is deferred.
