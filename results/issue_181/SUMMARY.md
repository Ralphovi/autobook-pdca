# Result — issue 181 / record-r1-premise-result

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: #181 is the build-order step-2 decision point: run the R1 backtest on real history, then record the result and the decision in proposal 0004 (*Graduation criteria* 1) and in ch.9's status column. The human-run half is done. On 2026-12-09 the human ran `autobook trial backtest` on their own ledger, outside PDCA, on `main` at `2417b5a` (after #187 merged). They chose the kNN gates **max_distance 0.4, min_margin 0.9** from the novel-stratum sweep and decided to **proceed**. Neither document records this yet:
  - **Proposal 0004** (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md`) has no result section. *Graduation criteria* 1 (`:238-239`) requires "the decision taken on them is recorded in this proposal".
  - **Ch.9's order-3 row** (`docs/design/architecture/09-build-order-and-roadmap.md:46`) ends its status cell with "The tests use synthetic corpora and ledgers; no report on real history is recorded yet (#181), so the decision is open".

  This slice writes the recorded numbers and the decision into those two places. The numbers below are the human's report, **counts only** (#181's privacy rule: nothing but counts goes into the repository). Do copies them verbatim and never recomputes, rounds differently or adds to them.
- Success criterion: With the patch applied on `main`, each point below holds. Check verifies by the greps named and by reading the two files.
  1. **0004 gains the result section.** `docs/design/proposals/draft/0004-rules-first-mined-from-history.md` has exactly one heading line `## R1 result`, placed immediately before `## Graduation criteria` (after *Alternatives considered*). Its content is the **Text to insert (0004)** block under *Scope*, carried over **verbatim in every number, percentage, threshold, date and the decision word**. Do may re-wrap prose lines to the file's existing width. The table's header, separator and eight data rows are copied **byte-for-byte**, with no re-alignment or padding. The paragraph opening `**Decision: proceed.**` stays at the start of its line. Check runs `git grep -nF -e '<line>'` on 0004 for each of those ten table lines and for `**Decision: proceed.**`, and expects exactly one hit each (11 checks, 0 hits on `main` today). Only the re-wrappable prose is left to reading.
  2. **Ch.9 records the result and the decision.** On the order-3 row (`:46`), the clause `; no report on real history is recorded yet (#181), so the decision is open` is replaced by the **Text to insert (ch.9)** block. Everything before it in that cell is unchanged, including `partly built.` and the *Not yet built … (R2, #179)* sentence. The row stays one table line, and no `|` is added inside the cell. `git grep -n "no report on real history is recorded yet" -- docs/design/architecture/09-build-order-and-roadmap.md` returns nothing. `git grep -n "Decision: proceed" -- docs/design/architecture/09-build-order-and-roadmap.md` returns exactly line 46, and so does `git grep -nF "the acceptance of proposal 0004 is tracked in #92"`. #92's precondition and point 4 key on that clause, so it is copied byte-for-byte.
  3. **The link resolves to the heading.** Ch.9's new clause links to `../proposals/draft/0004-rules-first-mined-from-history.md#r1-result`. The fragment `r1-result` is the GitHub slug of the heading `## R1 result`. The link checker does not check fragments (`.github/docs-check/docs_links.py:40`), so Check confirms it with `git grep -n "^## R1 result$"` (exactly one hit in 0004) plus a read of the link.
  4. **Nothing else changes.** The patch touches only those two files. 0004's front matter stays `status: draft`, and the file stays in `draft/`. 0004's header (`:27-33`), *Graduation criteria* list, *Risks* and *Open questions* are unchanged. `docs/design/proposals/README.md` is untouched.
  5. **Counts only.** The added text names no account, payee, merchant, creditor ID, bank or institution, and no path or file name from the author's machine or data. The one path allowed is the required repository-relative link in the ch.9 block. It carries no per-row or per-month value. The only figures are those in the two blocks below.
  6. **`nox -s gate` is green (C4-ci).** That covers `docs/tools/lint_docs.py` front matter and links, the docs-check checkers, and typos.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Record the R1 premise result and the human's decision (proceed, gates 0.4/0.9) in proposal 0004 and in ch.9's order-3 status cell, using the two blocks below exactly.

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

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/09-build-order-and-roadmap.md docs/design/proposals/draft/0004-ru
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #181: Record the counts-only R1 backtest and the decision to proceed in draft proposal 0004 and the order-3 roadmap, without accepting the proposal.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The success criteria distinguish recording the R1 decision from accepting the proposal, so #92 remains a separate decision even after both records agree (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md:4`, `docs/design/architecture/09-build-order-and-roadmap.md:46`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the roadmap still said the decision was open and the proposal had neither the result heading nor any of the 11 fixed strings (`docs/design/architecture/09-build-order-and-roadmap.md:46`, proposal insertion point `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236`). |
| C3 Change | PASS | The two-file diff matches the brief exactly apart from allowed prose wrapping, preserves the proposal's draft status and existing criteria, and discloses no transaction-level data or private identifiers (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md:4`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:285`). |
| C4 Verification (red→green) | PASS | The documentary oracle went red→green on stash and restore. Docs and spelling passed locally, and frozen CI passed the full gate. The pytest-specific oracle did not run a test and is explicitly unverifiable for this docs-only slice (`docs/design/architecture/09-build-order-and-roadmap.md:46`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236`, `gate-logs/C4-ci.log:120`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | The defect was a missing decision record, not classifier behavior. The roadmap now points to the same decision the proposal records, so editing only one document could not have closed the gap. No capability probe or runtime guard was added (`docs/design/architecture/09-build-order-and-roadmap.md:46`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:281`). |
| T1 Structure | PASS | The result follows the alternatives and immediately precedes the graduation criterion it supplies evidence for. The unchanged order-3 table shape keeps the decision discoverable in the roadmap (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md:234`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:285`, `docs/design/architecture/09-build-order-and-roadmap.md:46`). |
| T2 Shape | PASS | The status cell stays on one row and its relative link reaches the unique result heading. The added text stays at the aggregate level and changes no security-relevant path (`docs/design/architecture/09-build-order-and-roadmap.md:46`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | No executable, dependency, configuration, or test changed. The collection gate reported no applicable changes and did not collect tests (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | Contribution artifacts are absent by design at Check. The gate defers the substantive audit to its mandatory publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Approve or revise the brief's exact wording on Bayes abstention and the 90.7% gain before #92 freezes those claims, and close the prior-art gap for closed or rejected work on both paths (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md:261`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:264`, `brief.md:107`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm against the private reports that the recorded numbers and corpus provenance are accurate, and that 97.3% precision on 20.0% of novel residual rows with 58% of all rows falling through is enough to proceed without treating R1 as validation of B1 (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md:250`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:276`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:281`). |

Evidence and sign-off details

- The target was readable and matched the bundle byte-for-byte before and after the stash cycle. Restoring the patch produced exactly one hit for each of the 11 fixed strings, removed the stale claim, and put the decision and #92 clause on roadmap line 46. I resolved the link and checked the heading explicitly because the docs link checker strips fragments (`.github/docs-check/docs_links.py:28`, `.github/docs-check/docs_links.py:40`). All eight reported precision and coverage pairs agree with their table counts after rounding.
- The local `nox -s gate` completed spelling and docs, including six docs-check tests, 155 relative links with zero broken, and a clean ADR index. Package resolution blocked the other full-gate sessions locally. The frozen CI log records 1,830 passing tests, one GnuCash import skip, 15 deselections, and success for all eight sessions (`gate-logs/C4-ci.log:89`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-ci.log:120`). The exit-77 behavioral oracle saw no new tests as the brief anticipated. The documentary rerun does not independently reproduce the private backtest.
- The brief records merged prior art for both affected paths, including #187, and reports no open PR touching the paths and no PR mentioning #181. That is not a closed/rejected search by path. Running the local history check on both files returned only the synthetic base commit, and the target has no remote or other refs carrying PR history (`brief.md:107`). Sign-off should confirm the closed/rejected path search before treating prior art as cleared.
- A small synthetic probe of the extracted Bayes functions classified an unfamiliar token in a trained source/sign group, abstained in an untrained group, and counted a clearing prediction as unaccepted (`src/autobook/pipeline/trial.py:166`, `src/autobook/pipeline/trial.py:344`). “No confidence-based abstention” describes the comparison more precisely than “cannot abstain.”
- The backtest re-mines rules at each gate setting (`src/autobook/pipeline/trial.py:519`), and overlapping patterns can disagree and abstain (`src/autobook/pipeline/mining.py:404`). The aggregate gain therefore does not establish that the 1,214 net additional decisions are a fixed set of new rows that were 90.7% correct. Confirm the row-level comparison privately, or describe the percentage as a ratio of net counts. Neither wording change should be made by the builder against the brief's exact-text instruction (`brief.md:33`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Security review — issue 181 / record-r1-premise-result

Attacker-reachable inputs this diff touches: **none.** The patch changes only two design documents (`docs/design/architecture/09-build-order-and-roadmap.md:46` and `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:236-283`). No code, config, rule pack, fixture or contract changes. None of the eight entry points in `.oss-scanner/threat_model.md` *Where untrusted input enters* applies: OFX contents, producer/checksum, FITID, other ledger writers, the review file, paperless metadata, model output and rule packs. Nothing reads these lines mechanically. The T2 gate agrees (`gate-logs/T2-threat-model.log`: "no security-relevant path touched").

What I checked:

- **Privacy (threat model *How we rate severity*: data stays on the user's machine; AGENTS.md *Privacy rules*; rubric *Privacy*: no transaction drawn from a real statement or ledger).** I read every added line in both hunks. Real-ledger data appears only as aggregate counts, percentages, gate values, the month range (2011-02 to 2026-11) and the record date. No memo, payee, merchant, account name, creditor ID, IBAN, bank or institution appears. No per-row, per-month or per-account value appears. No path from the author's machine appears. The only path is the repository-relative link `../proposals/draft/0004-rules-first-mined-from-history.md#r1-result` (`09-build-order-and-roadmap.md:46`), which the brief requires. This matches #181's counts-only rule and brief criterion 5. No finding.
- **Residual disclosure in the aggregates.** The history start (2011-01) and the volume (21,310 rows over 190 months) say a little about the author's banking life: its length and roughly how many transactions a month. They do not identify anyone, and the human chose to publish them (brief *Defect*, *Scope*). This is not a finding. I note it only so sign-off confirms it knowingly.
- **Abstention erosion (rubric: a threshold widened without backtest evidence).** The patch only *records* the gates 0.4/0.9. It changes no code default and no threshold, and the recorded choice is the backtest evidence the rubric asks for. The proposal's own text says the gates "start strict and are lowered on evidence" (0004 added prose, *Looser gates* bullet). No finding.
- **Test coverage of an attacker-reachable case.** Not applicable: no attacker-reachable path is touched. C4-verify is UNVERIFIABLE by design for docs-only slices (brief *Falsifiability*). The brief's grep pair is the deterministic check, and it is not a security control.

No findings.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Approve or revise the brief's exact wording on Bayes abstention and the 90.7% gain before #92 freezes those claims, and close the prior-art gap for closed or rejected work on both paths (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md:261`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:264`, `brief.md:107`).
- [x] Validation — fitness-to-purpose — Confirm against the private reports that the recorded numbers and corpus provenance are accurate, and that 97.3% precision on 20.0% of novel residual rows with 58% of all rows falling through is enough to proceed without treating R1 as validation of B1 (`docs/design/proposals/draft/0004-rules-first-mined-from-history.md:250`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:276`, `docs/design/proposals/draft/0004-rules-first-mined-from-history.md:281`).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/09-build-order-and-roadmap.md docs/design/proposals/draft/0004-ru
- [x] **The month count does not match the date range.** The 0004 block says "190 held-out months (2011-01 to 2026-11)". 2011-01 through 2026-11 inclusive is 15×12 + 11 = **191** months. Either one month had no rows, the range is off by one, or the 190 is a typo. Do copies the figure verbatim (brief: "never recomputes"), and #92 then freezes 0004, so a transcription slip becomes permanent. Before Do, the human should check the figure against their off-repo report, or the block should say why it is 190 (for example, "190 months with test rows").
- [x] **The sweep figures in the block disagree with each other.** The second bullet says the novel sweep reaches "97 % at 20.0 %". The *Limits* bullet then says the sweep at the chosen gates 0.4/0.9 gives "97.3 % at 19.7 %", compared with the residual's 97.3 % at 20.0 %. If 0.4/0.9 is the 97 % point the human picked from the sweep (brief `:9`: "chosen … from the novel-stratum sweep"), the sweep's coverage there should be 20.0 %, not 19.7 %. If it is a different point, the bullet does not say so. A reader of the permanent record cannot tell which. The human should confirm both figures against the report.
- [x] **The block does not say which corpus was used, and the premise depends on it.** #181's *Scope* allows two sources: "from B1's export half (#102) or from the converted ledger (`autobook export`)". The block only says "on the author's ledger". On the target, B1 (the verified conversion) is still "planned — human-run, attended" (ch.9 `:45`), and ch.9 `:93-95` says the history that rule mining and kNN learn from "comes from the converted book". If the run used a ledger converted outside the still-unverified B1, that caveat belongs in *Limits*. Otherwise #92 accepts 0004 on numbers whose corpus provenance is unstated. The human should add one clause naming the source; it is not a count, so the privacy rule does not stop it.
- [x] **Criterion 5 contradicts the scope's own text.** Criterion 5 says "The added text names no … file path". The required ch.9 block carries the link `../proposals/draft/0004-rules-first-mined-from-history.md#r1-result`, which is a file path, so a literal Check fails a correct patch. Rewording to "no path, account or file name from the user's machine or data" keeps the privacy intent and stays checkable.
- [x] **Fidelity to the numbers could be checked mechanically.** The brief makes "numbers match the blocks" a pure reading check (`:25`). But the brief itself is an input to Check, and the eight table rows must stay a Markdown table, so they are fixed strings. Criterion 1 could require each table line, plus the `**Decision: proceed.**` line, to be present byte-for-byte (`git grep -nF` per line, 8 + 1 hits). Only the re-wrappable prose would then be left to reading. That turns most of the unfalsifiable part of the criterion into a red→green check. It still cannot check against the off-repo report, but it does catch a slip by Do.
- [x] **(Minor) The brief does not mention proposal 0005 *Graduation criteria* 3.** #181's *Design* line links "proposal 0005 (*Graduation criteria* 3)". That criterion (0005 `:3511-3513`) is "Step 2. The backtest reports per method and per band … (the premise test, and proposal 0004's R1)". *Done when* does not require editing 0005, and "any other document" is out of scope (brief `:90`). Still, the brief never says whether this result closes 0005 GC3 or leaves it for 0005's own acceptance. A one-line out-of-scope note would stop Check or sign-off from raising it.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_181 follow-up: 0004 R1 result says "Token-Bayes cannot abstain" — it abstains on untrained groups; consider "no confidence-based abstention" (before/with #92).
- issue_181 follow-up: 0004 R1 result "1,214 extra rows are 90.7 % correct" is a ratio of net counts (rules re-mined per gate setting), not a fixed row set; reword or confirm row-level.
