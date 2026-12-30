# Brief — issue 224 / build-order-status-orders-5-6

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file.
> All line numbers are on `origin/main` at `3e75efa`. Issue states were read from the tracker on 2026-12-23.

- **Slug:** build-order-status-orders-5-6
- **Defect:** Architecture chapter 9 is the living record of build status, but the Status cells of orders 5 and 6 in its execution-order table still say only `planned` (`docs/design/architecture/09-build-order-and-roadmap.md:47` and `:48`). Order 5 (OFX input, admission, staging, dedup) is built apart from the check of an account's first statement against the ledger and from what waits for the ledger writer. Order 6 (review file, rules file, rule candidates) is built apart from what *Facts* lists.
- **Success criterion:** In the patched tree:
  1. The command `awk -F'|' '$2==" 5 "||$2==" 6 "{print $2 ":" $(NF-1)}' docs/design/architecture/09-build-order-and-roadmap.md` prints two cells, neither of which is `planned`.
  2. Order 5's cell says the step is built, not "done" without qualification. It names what is built with #30 (#160, #161) and #31, says that the check of an account's first statement against the ledger's balance is not yet built, says that completing a statement and admission against the bookmark are not yet built and come with the writer (#274), and names #173 as the open follow-up.
  3. Order 6's cell says the step is partly built, names what is built with #32, #33 (#194, #195), #42 and #179, and names what is not yet built with #232, #126 and #197. It does not say that a corrected mined rule already loses its `auto`: it says that this does not take effect yet (#232).
  4. No cell states anything that *Facts* below, chapter 5's as-built text or the source at `3e75efa` contradicts. Where *Facts* and the source differ, the source wins, and `build-notes.md` says so. In particular, neither calls a closed issue open.
  5. `git diff --numstat` shows one file with 2 lines added and 2 deleted: only those two rows, and in them only the Status cell.
  6. `nox -s gate` passes (it includes `docs` and `typos`).
- **Falsifiability:** Criterion 1 is red on the base: run at Plan, the command prints ` 5 : planned` and ` 6 : planned`. Criteria 2, 3 and 5 can be checked with `grep` and `git diff` on the same file. C4-verify cannot give a red-to-green here: the patch is `docs/*` only, so `engine/scripts/run-verify.sh` reports it UNVERIFIABLE (exit 77) into §6. That is expected. Criterion 4 is for the reviewer and the sign-off.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** No file in common with #196 or #237, which are in the same batch, so no scheduling field is set. Both may merge together with this one, so the cells must not call either of them open (see *Notes for Do*).
- **Surfaces:** data
- **Difficulty:** low
- **Scope:** The Status cells of orders 5 and 6. / out of scope: every other row and cell, the prose around the table, chapter 5, and any tracker edit. Order 3's cell (`:45`) still says that `autobook trial mine` and the candidate file (#179) are not yet built, which is no longer true. The issue says "no other row changes", and the maintainer confirmed that on 2026-12-23, so leave that cell alone. Until it is corrected, the table contradicts itself on #179, so `build-notes.md` must name this as a follow-up issue to file, for the sign-off to decide.
- **Repro instruction:** Run the command of criterion 1 on `main`.
- **External dependencies:** none
- **Test file:** none (docs only; the checks are the command of criterion 1, the diff of criterion 5 and `nox -s gate`)
- **Citations expected:** `path:line` on the target branch for both rows. For the style, follow the Status cells of orders 1, 3 and 4 (`09-build-order-and-roadmap.md:44-46`): a leading verdict ("done", "partly built"), then what is built, then what is not, with bare `#nnn` references.
- **Prior-art check (triage cycles):** Searched by path: the last change to the file is `2d0c81d` (#223), which dropped B1 and left both cells as they were. The repository has no open PR.
- **Disposition hint:** likely-fix

## Facts (tracker and `3e75efa`)

The issue's own table is out of date, because issues it lists as open have closed since. Use these states.

**Order 5.** Closed: #30 with #160 (OFX parser and admission core) and #161 (the full balance chain); #31 (staging store, dedup and overlap rule); the follow-ups #171, #172 and #177. Open: #173 (a change of memo format in a carried currency is refused with the wrong reason; admission itself is not loosened by it). The step runs as `autobook propose` (`src/autobook/cli.py:180`). Milestone 05 is closed.

Not yet built, and not waiting for the writer: **the opening check**. Proposal 0005 §5, *Opening against the ledger* (`0005-beancount-ledger.md:854-872`), rejects an account's first statement whole where its derived opening balance is not the ledger's. `admit_statements` takes no ledger balance (`src/autobook/pipeline/admission.py:189-191`), and chapter 5 says that there is no ledger seeding and that a first statement records `no_predecessor` (`05-building-block-view.md:567-569`). So a first statement that disagrees with the ledger is admitted today. The check needs the `match_existing` candidates (§8.2; #36, order 7) for its one adjustment. No open issue covers it: all 82 were searched on 2026-12-23, #274 included, which covers only admission against a bookmark. The cell therefore names the proposal's section and no issue.

Not yet built, though proposal 0005 §5 and §11 describe it as part of admission and staging: completing a statement, writing its bookmark, removing its rows, and admitting a statement against the bookmark. Chapter 5 lists the model as not built (`05-building-block-view.md:2196-2199`, under #214, which settled the design). The work is #274, in milestone 09 with the writer (order 8). The reader's half is #238 (order 7).

**Order 6, built.**
- #32: the renderer and `autobook review-file`.
- #33, through #194 (the strict parser and `autobook decide`, which records decisions to staging) and #195 (the check that the file handed back is private).
- #42: the rules file, the rule engine and the precedence order.
- #179 (R2), closed through its children #242 and #243: `autobook trial mine` with the candidate file and `autobook rules accept` (#242); and the count of the corrections `decide` records against each rule, from which `trial mine` offers a corrected mined rule again (#243).

**Order 6, not yet built.**
- `propose` only admits. It writes no classification and no gate result to staging, so every row `review-file` shows is `?`, with `(none)` as its account (`docs/design/architecture/05-building-block-view.md:1401-1403`). `rules.classify` has no caller outside its own module. This is #232, which sits in milestone 08 (order 7).
- For the same reason a corrected mined rule does not lose its `auto` in practice. `stale_rules` returns the set of such rules for `rules.classify(..., not_auto=…)`, but "No production caller passes it yet (#232)" (`src/autobook/pipeline/rule_staleness.py:18-20`; `05-building-block-view.md:1605`, `:1710-1711`).
- The review-file specification is still a draft: #126, made stable by #197.

## Notes for Do

- Proposed cells. Check them against *Facts* and adjust the wording if needed:
  - Order 5: `built, with tests on synthetic statements: the OFX parser and admission with the full balance chain (#30: #160, #161), and the staging store with dedup and the overlap rule (#31), run as `autobook propose`. Not yet built: the check of an account's first statement against the ledger's balance (proposal 0005 §5), so such a statement is admitted unchecked against it; completing a statement, and admission against the bookmark that leaves in the ledger; the last two come with the writer (#274). Open follow-up: #173 (one refusal gives the wrong reason)`
  - Order 6: `partly built. Built, with tests on synthetic data: the renderer and `autobook review-file` (#32); the strict parser and `autobook decide`, which refuses a file that is not private and records its decisions to staging (#33: #194, #195); the rules file, its engine and the precedence order (#42); and R2: `autobook trial mine` with the candidate file, `autobook rules accept`, and the count of corrections against each rule, from which `trial mine` offers a corrected mined rule again (#179). Not yet built: `propose` writes no classification to staging, so every row is shown as `?` without an account, and a corrected mined rule does not lose its `auto` yet (#232). The review-file specification is still a draft (#126, made stable by #197)`
- The specification's other open issues (#196, #199, #205, #206, #208, #211) are parts of what #126 and #197 track. Name only those two. #196 is in this same batch, and a list would be out of date as soon as it merges. For the same reason, do not name #237.
- A cell must not contain `|`.

## Plan review (2026-12-23)

Plan-review response: findings 1 to 3 were checked against `3e75efa` and the tracker, hold, and are worked in above (*Defect*, criteria 2 to 4, *Facts*, both proposed cells). On the attribution in finding 1: the cell keeps #179, because that issue is closed as "done through its split children: #242 … and #243".

Plan-review response: on finding 4, the brief stands. The issue says "no other row changes", so order 3's cell stays out of scope. *Scope* now asks for a follow-up issue. The maintainer's confirmation was given in the Plan session and is not in the issue thread.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Qualify order 6’s “no correction is counted yet” — `decide` already counts corrections on rule-tagged proposals under #179, while #232 still owes production rule proposals and the use of staleness during classification `docs/design/architecture/09-build-order-and-roadmap.md:48`, `src/autobook/pipeline/decide.py:567`, `src/autobook/pipeline/rule_staleness.py:18`.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
