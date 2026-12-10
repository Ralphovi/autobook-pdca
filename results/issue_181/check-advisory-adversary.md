# Adversarial review — issue #181 / record-r1-premise-result

I tried to refute the patch and could not. I ran every check below against `$PDCA_TARGET` with the patch applied, which is base `2417b5a` plus the two changed files in the working tree.

- **Check 1: does the 0004 text match the brief?** Could not refute. I took the *Text to insert (0004)* block out of `brief.md` and compared it with `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236-284`, ignoring whitespace differences. They are identical: every number, percentage, threshold, date and the decision word matches.
  - The ten table lines and `**Decision: proceed.**` are byte-identical to the brief, and each occurs exactly once in the file.
  - `**Decision: proceed.**` starts its own line (`:282`).
  - `^## R1 result$` occurs once (`:236`), immediately before `## Graduation criteria` (`:285`).
  - The re-wrapped prose stays within the file's 80-column width. No line break separates a number from its `%`.
- **Check 2: the ch.9 cell at `docs/design/architecture/09-build-order-and-roadmap.md:46`.** Could not refute. I removed the old clause from the original line and the new clause from the patched line, and the two remaining prefixes are identical. So `partly built.`, the *Not yet built … (R2, #179)* sentence and "The tests use synthetic corpora and ledgers" are all unchanged.
  - The row has 6 `|` both before and after the patch, so no pipe was added inside the cell.
  - The line ends with the brief's ch.9 block followed by ` |`, byte for byte.
  - "no report on real history is recorded yet" now has 0 hits in ch.9. `Decision: proceed` and `the acceptance of proposal 0004 is tracked in #92` each hit only `:46`.
- **Check 3: the link and the gate.** Could not refute. `#r1-result` is GitHub's slug for `## R1 result`. The relative path resolves: `gate-logs/C4-ci.log` reports `docs_links: 155 relative links in 42 Markdown files, 0 broken`, and `lint_docs`, typos and the other `nox -s gate` sessions all pass.
- **Check 4: are the numbers internally consistent?** This is the main way a transcription slip would show, so I recomputed each figure from the table's own counts, without the off-repo report. Every one agrees:
  - The residual rows: 21,310 − 5,968 = 15,342, and 10,367 − 851 = 9,516.
  - The combined row: 5,968 + 2,991 = 8,959 and 5,932 + 2,914 = 8,846, which gives 98.7 % precision at 42.0 % coverage.
  - Every Precision and Coverage cell rounds correctly from its counts.
  - "58 % of rows go on" is 100 % − 42.0 %.
  - The 0.5/0.8 claim (`:260-261`) checks out: (8,959 + 1,214) / 21,310 = 47.7 %, and (8,846 + 0.907 × 1,214) / 10,173 = 97.8 %.
  - The ch.9 summary (28.0 % at 99.4 %; 97.3 % on 20.0 % of novel rows) matches the table rows.
- **Check 5: does the decision contradict 0004's own stopping rule?** Could not refute. The R1 *Stopping point* (`:205-207`) says kNN's priority drops if rules cover most volume, and the design changes if kNN cannot carry the residual. At 28.0 % rule coverage and 97.3 % precision on 20.0 % of the residual's novel rows, neither condition fires, so "proceed" is consistent with it. The front matter is still `status: draft`. The header (`:27-33`), *Graduation criteria*, *Risks* and *Open questions* are untouched, and so is `docs/design/proposals/README.md`. The diff touches only the two files.
- **Check 6: does the added text break the counts-only rule?** Could not refute. It names no account, payee, merchant, bank or local path. The only path is the required repository-relative link in ch.9. The words "the author's ledger" (`:238`) and "the author's Beancount ledger" (`:274`) identify no data. The brief asks the human to confirm the *Corpus* bullet's wording (`:273-276`) at sign-off. That is a confirmation of wording, not a defect, so I don't raise it as a finding.
- **Check 7: is anything wrong with the evidence?** No. C4-verify returned UNVERIFIABLE (exit 77) because the patch is docs-only, as the brief says it would (`gate-logs/C4-verify.log`). The harness already passes that to §6. The grep pair in criteria 1–3 is the real red→green, and I confirmed it here: 0 → 1 hits for `^## R1 result$`, and 1 → 0 for the "recorded yet" clause. The one thing I cannot check is whether the figures match the human's off-repo report. No reviewer could check that, and the internal consistency in check 4 lowers the risk of a slip.

No NEEDS-HUMAN findings: I found no implementation defect and no question of scope or fitness for purpose.

<!-- pdca:leaf-complete -->
