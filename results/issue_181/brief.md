# Brief — issue 181 / record-r1-premise-result

> The Plan artifact (docs 02 §PLAN). Human-authored. Do reads ONLY this file.
> The field labels below are parsed by the driver — keep the `- **Label:** value`
> shape. The success criterion is the load-bearing field: it is the sentence
> Check tests "did this work" against.

- **Slug:** record-r1-premise-result
- **Defect:** #181 is the build-order step-2 decision point: run the R1 backtest on real history, then record the result and the decision in proposal 0004 (*Graduation criteria* 1) and in ch.9's status column. The human-run half is done. On 2026-12-09 the human ran `autobook trial backtest` on their own ledger, outside PDCA, on `main` at `2417b5a` (after #187 merged). They chose the kNN gates **max_distance 0.4, min_margin 0.9** from the novel-stratum sweep and decided to **proceed**. Neither document records this yet:
  - **Proposal 0004** (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md`) has no result section. *Graduation criteria* 1 (`:238-239`) requires "the decision taken on them is recorded in this proposal".
  - **Ch.9's order-3 row** (`docs/design/architecture/09-build-order-and-roadmap.md:46`) ends its status cell with "The tests use synthetic corpora and ledgers; no report on real history is recorded yet (#181), so the decision is open".

  This slice writes the recorded numbers and the decision into those two places. The numbers below are the human's report, **counts only** (#181's privacy rule: nothing but counts goes into the repository). Do copies them verbatim and never recomputes, rounds differently or adds to them.
- **Success criterion:** With the patch applied on `main`, each point below holds. Check verifies by the greps named and by reading the two files.
  1. **0004 gains the result section.** `docs/design/proposals/draft/0004-rules-first-mined-from-history.md` has exactly one heading line `## R1 result`, placed immediately before `## Graduation criteria` (after *Alternatives considered*). Its content is the **Text to insert (0004)** block under *Scope*, carried over **verbatim in every number, percentage, threshold, date and the decision word**. Do may re-wrap prose lines to the file's existing width. The table's header, separator and eight data rows are copied **byte-for-byte**, with no re-alignment or padding. The paragraph opening `**Decision: proceed.**` stays at the start of its line. Check runs `git grep -nF -e '<line>'` on 0004 for each of those ten table lines and for `**Decision: proceed.**`, and expects exactly one hit each (11 checks, 0 hits on `main` today). Only the re-wrappable prose is left to reading.
  2. **Ch.9 records the result and the decision.** On the order-3 row (`:46`), the clause `; no report on real history is recorded yet (#181), so the decision is open` is replaced by the **Text to insert (ch.9)** block. Everything before it in that cell is unchanged, including `partly built.` and the *Not yet built … (R2, #179)* sentence. The row stays one table line, and no `|` is added inside the cell. `git grep -n "no report on real history is recorded yet" -- docs/design/architecture/09-build-order-and-roadmap.md` returns nothing. `git grep -n "Decision: proceed" -- docs/design/architecture/09-build-order-and-roadmap.md` returns exactly line 46, and so does `git grep -nF "the acceptance of proposal 0004 is tracked in #92"`. #92's precondition and point 4 key on that clause, so it is copied byte-for-byte.
  3. **The link resolves to the heading.** Ch.9's new clause links to `../proposals/draft/0004-rules-first-mined-from-history.md#r1-result`. The fragment `r1-result` is the GitHub slug of the heading `## R1 result`. The link checker does not check fragments (`.github/docs-check/docs_links.py:40`), so Check confirms it with `git grep -n "^## R1 result$"` (exactly one hit in 0004) plus a read of the link.
  4. **Nothing else changes.** The patch touches only those two files. 0004's front matter stays `status: draft`, and the file stays in `draft/`. 0004's header (`:27-33`), *Graduation criteria* list, *Risks* and *Open questions* are unchanged. `docs/design/proposals/README.md` is untouched.
  5. **Counts only.** The added text names no account, payee, merchant, creditor ID, bank or institution, and no path or file name from the author's machine or data. The one path allowed is the required repository-relative link in the ch.9 block. It carries no per-row or per-month value. The only figures are those in the two blocks below.
  6. **`nox -s gate` is green (C4-ci).** That covers `docs/tools/lint_docs.py` front matter and links, the docs-check checkers, and typos.
- **Falsifiability:** C4-verify **cannot** produce red→green for this bundle, by design. `engine/scripts/run-verify.sh:149` classifies `docs/*` and `*.md` as non-behavioural, and a patch with no test exits UNVERIFIABLE (77, `:156`/`:159`) into SUMMARY §6, where the human clears it at sign-off. This follows the #145 precedent for docs-only slices. The deterministic red→green is the grep pair of criteria 1–3:
  - RED on `main` at `2417b5a` today (checked at Plan): `^## R1 result$` has 0 hits in 0004, and "no report on real history is recorded yet" hits ch.9 `:46`.
  - GREEN only when both edits land.
  - C4-ci goes red on a broken relative link path, a front-matter break or a typo the patch introduces.
  - Transcription by Do is checked mechanically for the fixed strings: the ten table lines and `**Decision: proceed.**` go 0 → 1 hit each (criterion 1). Only the re-wrappable prose figures are a reading check against this brief. The human's report stays on their machine and is not an input to Do or Check. The block's figures were re-derived at Plan from the three local reports (0.4/0.9, 0.5/0.8, 0.5/0.5), which settled the month range and the sweep points.

  This is the honest posture for a docs-only record, not a Plan-blocking gap: no test can assert that prose matches a report kept off-repo.
- **Invariant to restore:** The design record states each decision point's status as it is. Once the step-2 premise report exists and the human has decided on it, ch.9 (the "single governing execution order", `09-build-order-and-roadmap.md:12`) and the proposal whose graduation it gates (0004 *Graduation criteria* 1, `:238-239`) both carry the result and the decision. Neither may still say "open", and they must not disagree. Sources: #181 *Done when*; ch.9 `:46` and `:96-99`; 0004 §5 R1 *Stopping point* (`:205-207`). Self-test: editing one file cannot satisfy this, because it binds both documents to the same numbers and decision.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** No scheduling fields: #178 (rule mining, PR #187) is merged, so nothing gates this. #92 (accepting proposal 0004) is briefed in this batch and **depends on this bundle**: 0004 must carry the `## R1 result` section before #92 freezes it. Merge the stack bottom-up, this PR first. No other open PR touches either file (checked at Plan).
- **Surfaces:** data
- **Difficulty:** low. Two documentation files, two localized insertions, no code or contract touched, and nothing downstream reads these lines mechanically.
- **Scope:** Record the R1 premise result and the human's decision (proceed, gates 0.4/0.9) in proposal 0004 and in ch.9's order-3 status cell, using the two blocks below exactly.

  **Text to insert (0004)**, a new section immediately before `## Graduation criteria`:

  ```markdown
  ## R1 result

  Recorded 2026-12-09 for #181, from `autobook trial backtest` on the author's ledger:
  190 held-out months (2011-02 to 2026-11; the history starts 2011-01), 21,310 test rows. Mining thresholds as in
  §2 (6 rows, 98 % agreement); kNN gates `max_distance` 0.4 and `min_margin` 0.9, chosen
  by the human on the novel-stratum sweep. Counts only.

  | Method | Rows | Accepted | Correct | Precision | Coverage |
  |---|---:|---:|---:|---:|---:|
  | `rule`, all | 21,310 | 5,968 | 5,932 | 99.4 % | 28.0 % |
  | `rule`, seen | 10,943 | 5,117 | 5,088 | 99.4 % | 46.8 % |
  | `rule`, novel | 10,367 | 851 | 844 | 99.2 % | 8.2 % |
  | kNN on the residual, all | 15,342 | 2,991 | 2,914 | 97.4 % | 19.5 % |
  | kNN on the residual, novel | 9,516 | 1,901 | 1,849 | 97.3 % | 20.0 % |
  | token-Bayes on the residual, all | 15,342 | 15,296 | 8,932 | 58.4 % | 99.7 % |
  | `rule`, then kNN | 21,310 | 8,959 | 8,846 | 98.7 % | 42.0 % |
  | kNN alone, for comparison | 21,310 | 7,872 | 7,765 | 98.6 % | 36.9 % |

  - **Rules decide the head** at near-perfect held-out precision: 28.0 % of volume at
    99.4 %. That is not most volume, so kNN's priority does not drop (§5, R1).
  - **kNN abstains reliably on the residual.** At gates 0.5/0.5 its precision rises with
    the confidence band (66.1 %, 74.9 %, 95.5 %), and the novel sweep trades precision for
    coverage smoothly, without a cliff: at least 95 % precision at 26.9 % coverage (gates
    0.5/0.8), 97 % at 20.0 % (0.5/1.0), 98 % at 15.9 % (0.3/0.9), and never 99 %.
    Token-Bayes cannot abstain (99.7 % coverage at 58.4 %).
  - **Looser gates buy coverage at a marginal precision of about 91 %.** At 0.5/0.8, rules
    and kNN together decide 47.7 % at 97.8 %; the 1,214 extra rows are 90.7 % correct.
    The gates start strict and are lowered on evidence (architecture chapter 9, orders 12
    and 13).
  - **Rule coverage depends on the kNN gates**, because merchant-pattern seeds must pass
    them: 28.0 % at 0.4/0.9, 29.1 % at 0.5/0.8, 30.5 % at 0.5/0.5.
  - **Limits.** A transfer between two imported accounts is not a corpus row, so the
    report's transfer counts are 0 by construction. The report does not count the rows
    that carry a creditor ID, so the split between tier 1 and tier 4 is unknown (0
    creditor IDs refused). No ambiguity flags were set. The sweep runs kNN alone on the
    whole novel stratum; at the chosen gates 0.4/0.9 it gives 97.3 % at 19.7 % there,
    and the residual's novel rows agree (97.3 % at 20.0 %).
  - **Corpus.** The corpus was exported with `autobook export` from the author's
    Beancount ledger, which was built outside the GnuCash conversion: B1 (architecture
    chapter 9, order 2) has not run, so these numbers are not on the verified conversion.

  **Decision: proceed.** History is dense and consistent enough for kNN to abstain
  reliably on the residual the rules leave. The cost is that 58 % of rows go on to the
  later tiers and the human at these gates.
  ```

  **Text to insert (ch.9)**, replacing `; no report on real history is recorded yet (#181), so the decision is open` at the end of the order-3 status cell (`:46`). The cell's preceding sentence ends "The tests use synthetic corpora and ledgers", so this block continues straight after it:

  ```markdown
  . The report on real history is recorded in [proposal 0004, *R1 result*](../proposals/draft/0004-rules-first-mined-from-history.md#r1-result) (#181): mined rules decide 28.0 % of 21,310 held-out rows at 99.4 % precision, and kNN abstains reliably on the residual (97.3 % precision on 20.0 % of its novel rows, gates 0.4/0.9). **Decision: proceed**; the acceptance of proposal 0004 is tracked in #92.
  ```

  / out of scope:
  - **Accepting proposal 0004.** No move from `draft/` to `accepted/`, no `status:` change, no README table change. The human decided to accept it. That is #92's bundle, which depends on this one and builds on its result, so 0004 carries the `## R1 result` section before it is frozen.
  - **Settling 0004's *Open questions*.** That includes "Mining thresholds … to be set from R1's report" (`:279-281`): the run used the starting values, and changing or confirming them is a separate decision.
  - **Changing the status word** `partly built` or anything else in ch.9 beyond the one clause; any other document, any code, the report format, or the `trial` tooling.
  - **Any figure not in the two blocks**, and any per-row, per-month or per-account output.
  - **Proposal 0005 *Graduation criteria* 3** ("Step 2. The backtest reports per method and per band …", 0005 `:3511-3513` on `main`). #181's *Done when* names only 0004 and ch.9. This result is evidence for 0005's criterion 3, but 0005 is not edited here: ticking its criteria is part of 0005's own acceptance, after B1 (ch.9 order 2). Check and sign-off should not raise it against this bundle.
- **Repro instruction:** On `main` at `2417b5a`:
  - `git grep -n "^## R1 result$" -- docs/design/proposals/draft/0004-rules-first-mined-from-history.md` returns nothing.
  - `git grep -n "no report on real history is recorded yet" -- docs/design/architecture/09-build-order-and-roadmap.md` returns `:46`.
  - 0004 `:236` is `## Graduation criteria`, preceded by *Alternatives considered* (`:220-234`).
- **External dependencies:** none
- **Test file:** none: a docs-only patch. C4-verify reports it UNVERIFIABLE to §6 (`engine/scripts/run-verify.sh:149`, `:156`), and the grep pair of criteria 1–3 is the deterministic check.
- **Citations expected:** Do cites `path:line` on `main` for both insertion points: 0004 `:234-236` (end of *Alternatives considered*, the *Graduation criteria* heading) and ch.9 `:46`. Peers to mirror:
  - The percent style with a space (`98 %`) is 0004's own (`:109`).
  - The relative link form `../proposals/draft/0004-rules-first-mined-from-history.md` is already used in ch.9.

  The PR body says `Fixes #181` and `Refs #92`, and states that the numbers are the human's counts-only report.
- **Prior-art check (triage cycles):** By path.
  - ch.9 and 0004 were last changed by `7acaca0` (#187, which moved R1 and `trial backtest` to built and left the decision open for #181). Before that: `31791ba`, `6b337cd` (#149), `df91385` (#139), `3c76fbe` (#138), `76353cc` (#133), and `7027b22` for 0004.
  - No open PR touches either file. No PR, open or closed, references #181.
  - #178's brief (`results/issue_178/brief.md:214`, `:222`) deliberately left 0004 unedited and the decision open for this issue.
- **Disposition hint:** likely-fix

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: all six findings addressed in place. (1) 190 is correct: the report's tested months are 2011-02..2026-11, and 2011-01 is training only. The block now says so. (2) Both figures are correct but describe different points: the sweep's ≥97 % frontier is gates 0.5/1.0 (97.3 % at 20.0 %), while 0.4/0.9 is 97.3 % at 19.7 % on the sweep. The block now names the gates of each point. (3) A *Corpus* limit is added: `autobook export` from a Beancount ledger built outside the GnuCash conversion (B1 not run). The human should confirm this wording at sign-off. (4) Criterion 5 now allows only the required repository-relative link. (5) Criterion 1 now checks the ten table lines and `**Decision: proceed.**` byte-for-byte. (6) 0005 GC3 is stated out of scope. All figures were re-derived at Plan from the local reports.
