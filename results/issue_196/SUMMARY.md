# Result — issue 196 / review-file-spec-base-grammar

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The review-file specification covers only its "review part" (R1–R6). It hands framing and encoding, the row-ID form, layout and the escaping of echoed text to #32, #194 and this issue (`v1.md:58`). The renderer and the parser have since settled all of it, but it is written down only in ch.5, as a description of what was built (`:1432-1463`, `:1543-1555`). So the two are tested against each other and not against one contract, and #197 cannot make the specification stable.
- Success criterion: In the patched tree:
  1. `v1.md` has seven new requirements after R6, with exactly these headings: `### R7. Framing and encoding`, `### R8. Header`, `### R9. Line identity`, `### R10. Columns and layout`, `### R11. Echoed text`, `### R12. Annotation lines`, `### R13. Errors`. So `grep -cE '^### R(7|8|9|10|11|12|13)\. ' v1.md` prints 7.
  2. Every item of *What each requirement states* below is there in RFC 2119 words. Each says what `review-file` writes, what the parser accepts, or both, wherever the two differ. Each requirement ends with an *Observable* paragraph (input, then outcome), as R1–R6 do.
  3. Each statement is either what the code does, or is recorded under *Open questions* as a difference. The differences known at Plan are in *Known differences*; each is recorded where that list says.
  4. *Conformance* has a case for every row of *Cases* below, numbered from **C300**, and the example E7 that *Example E7* describes.
  5. Nothing in `v1.md` hands anything to #196 any more: `grep -cE '#196|i196' v1.md` prints 0. The title, *Motivation*, *Scope*, *Conventions* and *Versioning* fit a specification of the whole file (see *Edits outside the new requirements*).
  6. Ch.5's *Review file* section points to R7–R13 and no longer restates them: `grep -cE '^- \*\*(Row ID|Layout|Comment lines|Echoed text)\b|^\*\*Framing and encoding\*\*' ch.5` prints 0. What ch.5 says there about how the code is built stays.
  7. R1–R6 and their cases keep their meaning. From the PDCA project root, each of these exits 0, with BASE the file before the patch:
     - `python3 -I results/issue_199/check-decision-table.py PATCHED`
     - `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md PATCHED`
     - `python3 -I results/issue_199/check-table-ownership.py --diff BASE PATCHED --own Status=pending`, and the same with `--own Status=unverified`
     - `python3 -I results/issue_198/check-0005-anchors.py PATCHED 0005`
  8. The front matter still says `status: draft` and `stability: unstable`.
  9. `nox -s gate` passes, and every example is visibly synthetic.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Write the review file's base grammar, as built, into `v1.md`; reduce ch.5's copy of it to a pointer; name the specification for the whole file in `docs/design/specs/README.md`. / out of scope: any code or test; any new semantics; what R1–R6 decide; the writer part (#129); the hand-back privacy check (0005 §12, #195); making the specification stable (#197); editing 0005, 0002 or AGENTS.md; the tracker.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/README.md docs/design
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

Document the built review-file grammar in draft v1 for issue #196 and replace the duplicate grammar in architecture chapter 5 with a reference to the specification.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable baseline and separates the grammar from booking semantics and publication of a stable version. `brief.md:8`, `brief.md:22`, `brief.md:28` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the three brief checks returned 0 grammar headings, 2 references handing work to issue #196 and 5 duplicate architecture sections. `brief.md:22` |
| C3 Change | PASS | The scope is confined to the draft contract, its index and the architecture reference. Direct comparison preserved R1–R6, E1–E6 and all 196 existing conformance rows byte for byte. `docs/design/specs/review-file/v1.md:4`, `docs/design/specs/README.md:20`, `docs/design/architecture/05-building-block-view.md:1432` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the independent documentation red→green and direct preservation checks suffice for criterion 7 — the instance validators, pin input and current outputs are absent from this bundle. The frozen full gate passed on retry and the docs-only pytest oracle exited 77 as expected. `brief.md:15`, `gate-logs/C4-ci.log:225`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the duplicate-match rule cover decoded held matches and mark C344 as a direct-renderer fixture — independent implementations or test runners can otherwise disagree on the outcome. Both discrepancies were reproduced against the target. `docs/design/specs/review-file/v1.md:1792`, `docs/design/specs/review-file/v1.md:2539` |
| T1 Structure | PASS | The specification is the grammar reference for chapter 5, with a separate observable for each of R7–R13 and unique cases C300–C346. `docs/design/architecture/05-building-block-view.md:1432`, `docs/design/specs/review-file/v1.md:1849` |
| T2 Shape | PASS | The draft preserves escaping and private hint boundaries and leaves the description-as-account case outside conformance, so a parser can refuse that input. The threat-model gate found no security-relevant path touched. `docs/design/specs/review-file/v1.md:1582`, `docs/design/specs/review-file/v1.md:1730`, `docs/design/specs/review-file/v1.md:2540`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | Three Markdown files changed. The collection gate reports that its dependency, test module and test-environment inputs were untouched. `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the specification index and closed or rejected work — the brief records a path-based search for the specification and chapter 5, while the disposable target has a single snapshot commit and no tracker evidence for the remaining coverage. `brief.md:33`, `docs/design/specs/README.md:20` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the documented differences and reserved decisions give implementers enough certainty to use this draft ahead of #197 — they bound which behaviors an independent implementation can rely on. `docs/design/specs/review-file/v1.md:2913` |

### Findings

- **R13 under-specifies duplicate decoded matches.** Step 6 describes two literal `m` marks. R4 also decodes a held match at `?` or on an omitted row into a `match`, and the parser checks decoded matches by source account, currency and canonical entry identity. With synthetic parser facts for two approved rows holding the same entry, the parser raised a file refusal at line 10 even though every row/candidate mark was `?` or `-`. Specify that step 6 compares decoded `match` decisions, including held matches. This check exercised the parser contract with supplied facts. `docs/design/specs/review-file/v1.md:763`, `docs/design/specs/review-file/v1.md:1792`, `src/autobook/pipeline/review_parser.py:930`, `src/autobook/pipeline/review_parser.py:969`
- **C344 needs the direct-renderer fixture label.** The current staging adapter cannot supply a fixed clearing destination. The direct renderer and typed trade facts refused all eight account edits in C344, while the ordinary row built through the staging adapter accepted the replacement account at `?`. Mark C344 as a renderer fixture and state that the parser receives the corresponding fixed clearing account. `docs/design/specs/review-file/v1.md:1853`, `docs/design/specs/review-file/v1.md:2539`, `src/autobook/pipeline/review_file.py:756`, `src/autobook/pipeline/review_parser.py:497`

### Verification evidence

- The target matched the brief's base and the supplied patch. After stash and restore, the counts were 7, 0 and 0, and the restored diff matched the supplied patch byte for byte. Direct checks preserved the 14 existing proposal-anchor targets and confirmed the draft and unstable metadata. The previous sign-off records that criterion 7 passed on the preceding iteration. The exact validators were unavailable for this round's independent check. `brief.md:15`, `brief.md:202`, `docs/design/specs/review-file/v1.md:4`
- E7 reproduced byte for byte from the direct renderer. The parser returned four creates and one keep. Reversing the body or deleting its annotations preserved those decisions, and the C317 decimal-point variant was refused at line 4. The local run of selected renderer tests passed 60 cases. `docs/design/specs/review-file/v1.md:2255`, `docs/design/specs/review-file/v1.md:2513`, `tests/test_review_file.py:190`
- The local offline `nox -s gate` completed spelling and docs checks, including six docs-check tests, link validation and the ADR index. Dependency installation blocked local formatting, lint, types, the full test suite and the runtime licence scan. The frozen gate shows a socket-server traceback captured on stderr during the first test attempt, then a successful retry with 3,192 tests passed and all eight sessions green. The initial result is a flaky test observation with a truncated traceback. `noxfile.py:122`, `gate-logs/C4-ci.log:172`, `gate-logs/C4-ci.log:336`, `gate-logs/C4-ci.log:366`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 196, review-file-spec-base-grammar

One low-severity refutation held, in text added this round. The four sign-off items are otherwise done, and I could not break the rest of R7 to R13. Paths are in the target tree; `v1.md` is `docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — **Low.** `docs/design/specs/review-file/v1.md:2537` (C342) gives an outcome that `decide` as built does not produce, and *Open questions* does not record the difference.
  - **What the spec says:** the last two variants (offer `full`, a candidate line, `a` and `-`, a split the user wrote) are "accepted: a create of the split" and, for the possible FX leg, "as built, accepted too". `v1.md:1857-1858` says `decide` is what reads such a saved file.
  - **Failing case:** I rendered such a row, once with `trade_queued` and once with `fx_ground`, recorded the review, typed the split and ran the real `autobook decide`. Both exit 5 with "decisions on candidate lines cannot be recorded yet" (`src/autobook/pipeline/decide.py:638-646`). Only `parse_review_file` accepts them.
  - **Why it matters:** success criterion 3 wants each statement to be what the code does or an open question. Question 41 covers only what `review-file` cannot write. Question 50 (`v1.md:2981`) says "the parser as built", which is right. Only ch.5 records the `decide` refusal (`docs/design/architecture/05-building-block-view.md:1522`).
  - **Fix (wording only):** in C342 say that the *parser* accepts both, and add one sentence, there or in an open question, that `decide` as built still refuses every file with a candidate line.
- NEEDS-HUMAN [human] — **Criterion 7 is not evidenced for this iteration; verdict provisional.** `check-gates.json` has no row for the four `results/issue_*` validators, and neither the scripts nor the pin input are in my inputs. The sign-off note that they exit 0 is about iteration 5. As a partial substitute, I compared base and patch: the text of R1 to R6, examples E1 to E6 and every case row below C300 are identical (`docs/design/specs/review-file/v1.md:176`, `:1863`, `:2293`). Rerun the four commands on this tree, or accept that comparison.

## Notes, no action required

- `docs/design/specs/review-file/v1.md:1591-1593` (R11) still says without exception that the parser "never reads" the description. R10 (`:1524-1533`) and question 42 now name the exception, where the user deletes the account. R11's sentence is about a file as written, so I do not count it as a contradiction. A pointer to R10 would close the gap if the file is edited anyway.
- The `C4-ci` pass is flaky: attempt 1 failed on `tests/test_review_file.py:1057`. The captured standard error held a traceback from an HTTP server thread on 127.0.0.1. `tests/test_paperless.py:107-119` starts such servers, so a leak from there is the likely cause. The patch changes documentation only and cannot cause it.

## Attempted to refute, could not

- **Red to green.** The greps of criteria 1, 5 and 6 print 7, 0 and 0 on the patched tree. The front matter is still `draft` and `unstable`. `lint_docs` and `docs_links` pass. `C4-verify` exits 77 because the patch ships no test, as the brief expects.
- **E7** (`v1.md:2255`). `write_review_file` reproduces the example character by character from the described rows.
- **The cases, run through the production renderer and parser.** These gave the stated outcome, with the stated line where the case names one:
  - all of C300, C307 to C309, C316 to C318, C332, C334, C336, C338 to C340 and C343 to C346;
  - the main variants of C301, C302, C304 (not the unrecorded review), C305, C312, C313, C315, C321, C323, C326, C335 and C341, and the four refusals of C342.
- **Sign-off item 1** (C345, `v1.md:2540`). The clause that required booking to the description's first word is gone, and R10 points to question 42. The parser still does it, as question 42 says.
- **Sign-off item 2** (applied rows, `v1.md:1644`). With the real `decide` and the booked account removed from the ledger, the retry on an `applied` row exits 0. The same file on a `pending` row exits 5.
- **Sign-off item 3** (renderer fixtures, `v1.md:1853`). E7 and the cases that need gate results, candidates, a pause or a no-create row carry the label. I found no unlabelled case that the command cannot stand in for.
- **Sign-off item 4** (question 50, `v1.md:2981`). The renderer gives a possible FX leg `full` with a candidate and `no_chosen_match` without one, and the parser accepts the split under both, as the question says.

Not run: C303, C306, C310, C311, C314, C319, C320, C322, C324, C325, C327, C328, C330, C331, C333 and C337 as written. C329 applies only from D3 on. Of `tests/test_review_file.py`, `tests/test_decide.py`, `tests/test_review_file_privacy.py` and `tests/test_review_loop.py`, 271 tests pass here and one fails, only because `numpy` is missing from my scratch environment.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none**. No attacker-reachable input is touched: the patch changes three Markdown files under `docs/design/` and no code, test or configuration.

Because the new text becomes the review-file contract, I also read its escaping, pre-marking and account-reading claims (R10, R11) against `review_file.py` and `review_parser.py`. `may_premark`, `_shown`/`_column`, `_typed` and `_written_split` match them on those points. Nothing was executed, and this was not a full conformance review of R7–R13. Question 38 (a part of a user-written split is read as text, against the threat model's "a column left as written is the staged account") is a difference the patch records openly, so I do not file it.

- NEEDS-HUMAN [human] — **Low; existing parser behaviour that this diff now writes into the spec, not a new defect.** `docs/design/specs/review-file/v1.md:1424` (R10) and open question 42: the name in a row's description comes from the counterparty. If the user deletes the account on a row line but leaves the description, the first word of that name is read as the account (`src/autobook/pipeline/review_parser.py`, `_typed`). Example, by code reading: a payee name starting `Ausgaben:Freizeit`, an account that exists in the ledger; the account column of that row is deleted and the row is saved with `a`. `decide` then records a create to `Ausgaben:Freizeit` as the user's correction. It needs a user edit, and the saved line does show that word where the account stands, so I rate it Low. v1 allows a parser either to accept or to refuse such a line, and question 42 names no tracking issue (question 37 has #231). Decide before #197 freezes v1 whether to file one, or to require refusal.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Decide whether the independent documentation red→green and direct preservation checks suffice for criterion 7 — the instance validators, pin input and current outputs are absent from this bundle. The frozen full gate passed on retry and the docs-only pytest oracle exited 77 as expected. `brief.md:15`, `gate-logs/C4-ci.log:225`, `gate-logs/C4-verify.log:10`
- [x] C5 Causal adequacy — Make the duplicate-match rule cover decoded held matches and mark C344 as a direct-renderer fixture — independent implementations or test runners can otherwise disagree on the outcome. Both discrepancies were reproduced against the target. `docs/design/specs/review-file/v1.md:1792`, `docs/design/specs/review-file/v1.md:2539`
- [x] T5 Judgment — Confirm prior-art coverage for the specification index and closed or rejected work — the brief records a path-based search for the specification and chapter 5, while the disposable target has a single snapshot commit and no tracker evidence for the remaining coverage. `brief.md:33`, `docs/design/specs/README.md:20`
- [x] Validation — fitness-to-purpose — Decide whether the documented differences and reserved decisions give implementers enough certainty to use this draft ahead of #197 — they bound which behaviors an independent implementation can rely on. `docs/design/specs/review-file/v1.md:2913`
- [x] **Low.** `docs/design/specs/review-file/v1.md:2537` (C342) gives an outcome that `decide` as built does not produce, and *Open questions* does not record the difference.
- [x] **Criterion 7 is not evidenced for this iteration; verdict provisional.** `check-gates.json` has no row for the four `results/issue_*` validators, and neither the scripts nor the pin input are in my inputs. The sign-off note that they exit 0 is about iteration 5. As a partial substitute, I compared base and patch: the text of R1 to R6, examples E1 to E6 and every case row below C300 are identical (`docs/design/specs/review-file/v1.md:176`, `:1863`, `:2293`). Rerun the four commands on this tree, or accept that comparison.
- [x] **Low; existing parser behaviour that this diff now writes into the spec, not a new defect.** `docs/design/specs/review-file/v1.md:1424` (R10) and open question 42: the name in a row's description comes from the counterparty. If the user deletes the account on a row line but leaves the description, the first word of that name is read as the account (`src/autobook/pipeline/review_parser.py`, `_typed`). Example, by code reading: a payee name starting `Ausgaben:Freizeit`, an account that exists in the ledger; the account column of that row is deleted and the row is saved with `a`. `decide` then records a create to `Ausgaben:Freizeit` as the user's correction. It needs a user edit, and the saved line does show that word where the account stands, so I rate it Low. v1 allows a parser either to accept or to refuse such a line, and question 42 names no tracking issue (question 37 has #231). Decide before #197 freezes v1 whether to file one, or to require refusal.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/README.md docs/design
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took a second
- [x] **R12 drops rules that criterion 6 then deletes from ch.5.** The brief's "Order above a row" (brief line 80) omits two things that ch.5 `:1449-1456` states and line 136 says to replace with a pointer. (a) A candidate line's count and destination-only notes are one `#` line directly above it (`review_file.py:565-570`; only one line, joined by `; `). (b) On a no-create row there is no `FX gate:` line, and the gate results go inside the `out of scope (…): no create` comment (`review_file.py:513-515`, `:528-529`). As written, "FX gate result, each where it applies" is wrong for no-create rows. Add both to R12, and give the real tail order: pause, held match, then either no-create or evidence-only (`:520-531`), not "R4, R5, R1 and R6".
- [x] **R11's white-space rule is narrower than the code.** Brief line 73 says white space becomes U+FFFD "in a column before the description". The renderer also does this to echoed text inside comment lines: kNN accounts (`review_file.py:494`), FX-gate account and currency (`:510`), and destination-only accounts (`:568`). All three use `_column`, not `_shown`. An implementer following R11 would keep the spaces there. ch.5 `:1461` has the same narrow wording, so this falls under line 103 (record it, do not choose silently), but the brief neither lists it nor states the true rule.
- [x] **R10 "accepts no other spelling" is false for the amount's separator.** The parser splits on runs of U+0020 (`review_parser.py:69`, `:357`) and rebuilds the amount as `f"{tokens[3]} {tokens[4]}"` (`:330`, `:304`). So `-42,90    EUR`, with several spaces, is accepted, and so are several spaces inside `(orphaned match)` (`:328`). Brief lines 64-65 should say that "one space" is what is written and that one or more are accepted there too. Otherwise criterion 3 (each statement is what the code does) fails.
- [x] **The hint line brings in new semantics that the brief's own scope bans and the maintainer did not ask for.** Line 28 puts "any new semantics" out of scope. Lines 100-101 then have Do write undecided behaviour into a normative spec: where `weak` stands, tag order and separator, keeping `doc candidates: <n>` (not in the decision's field list), and, when paperless is unreachable, showing `doc <id>` and still writing the review. The 2026-12-13 comment fixes the fields and says "No open question is needed". Either limit R12 to what was decided and leave these explicitly unspecified (open questions with no chosen MUST), or have the maintainer confirm the suggestions before Do. "Chosen for v1, to confirm" is a design choice made at Plan.
- [x] **The conformance cases barely test what `review-file` writes, which is half of the goal.** The issue wants renderer and parser tested against one contract. Criterion 4 covers only "every row of *Cases*", and nearly all rows are parser refusals or acceptances; the writer side has only the long name, the oversized queue, longer IDs and the forged row. No case covers the header and column-comment lines, padding and right alignment, row and candidate order, comment-line order, U+FFFD substitution in a column, the pre-mark ban on a changed account (R11), or the hint-line form. Criterion 4 also requires an example E7, but the brief never says what E7 must show (only that its IDs have R9's form). Add writer-side rows and state E7's content.
- [x] **The list of edits outside the new requirements misses *Motivation*.** `v1.md:18-26` presents the document only as what §18.1 leaves to it (candidate lines, approved set, replacement, "unrelated"). After the title and *Scope* change to cover the whole file, this is stale. Neither criterion 5 (title, *Scope*, *Conventions*, *Versioning*) nor lines 129-137 name it, so Do may leave it. Add it to both.
- [x] T5 Judgment — Confirm prior art by all three changed paths, including closed or rejected work, to avoid duplicating a settled decision. The brief records searches for the spec and architecture chapter. The index and rejected-work coverage remain unverified in the one-commit target. `brief.md:33`, `docs/design/specs/README.md:20`.
- [x] T5 Judgment — Confirm prior-art coverage for the specs index and closed or rejected work across the affected paths so a competing grammar is caught before publication. The brief records path-based merged precedents for the spec and chapter 5, and the supplied target has one base commit and no remote. `brief.md:33`, `docs/design/specs/README.md:20`
- [x] T5 Judgment — Confirm prior art by all three affected paths across merged and closed or rejected work so an earlier decision is carried forward. The brief records searches for the spec and chapter 5, while the index path and closed or rejected coverage remain unconfirmed in this single-commit snapshot. `brief.md:33`, `docs/design/specs/README.md:20`
- [x] Unrated, documentation accuracy. `.oss-scanner/threat_model.md:577` says without exception that "a column left as written is the staged account, never the shown text read back". The new R11 and open question 38 (`docs/design/specs/review-file/v1.md:1557`, `:2831`) say correctly that this does not hold for a split the user writes (`_written_split`, `src/autobook/pipeline/review_parser.py:564-571`). Input: a proposed split whose part account changes under escaping (a ledger account holding U+200B), with the user editing only the two part amounts. The file then aborts. If the ledger also has an account spelled with U+FFFD, the part books to that one. That needs an odd account name in the user's own ledger, not counterparty text, and the file shows the account that gets booked. The brief told Do to leave the threat model alone and to check that R11 does not contradict it, and R11 does contradict it in this one corner. Decide whether to narrow the threat model's sentence or change the parser, in a follow-up.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_196 follow-up: R13 step 6 should cover decoded held matches (rows at `?`/omitted), not only literal `m` marks (review_parser.py:930,969)
- issue_196 follow-up: label C344 *(renderer)* — through the staging adapter the clearing-account edit is accepted at `?`
- issue_196 follow-up: C342 — say the *parser* accepts the user-written split; `decide` as built still refuses any file with a candidate line (decide.py:638-646)
- issue_196 follow-up: open question 42 (description's first word read as account when account deleted) — file a tracking issue or require refusal before #197 freezes v1
