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

Issue #196 puts Autobook’s review-file byte grammar in the draft v1 specification and makes chapter 5 point to that contract.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable documentation gap, identifies the current renderer and parser as the authorities, and reserves runtime changes for their own issues. `brief.md:7`, `brief.md:22`, `brief.md:28` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the three prescribed counts were `0, 2, 5`, reproducing the missing grammar, remaining issue handoff, and duplicate chapter 5 rules. `brief.md:22` |
| C3 Change | PASS | All three changed paths are within the documentation scope, and direct comparison found exact parity for R1–R6, E1–E6, all 196 pre-existing case rows, and existing 0005 references. The specification remains draft and unstable. `docs/design/specs/review-file/v1.md:4`, `docs/design/specs/review-file/v1.md:172`, `docs/design/specs/README.md:20` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the reproduced documentation red→green and direct parity checks satisfy criterion 7, or obtain its patched-tree validator results. The four instance scripts, pin input, and their outputs were unavailable. The pytest oracle exited 77 as expected for this documentation patch. `brief.md:15`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the contract preserve accepted one-part rule proposals and report exit 3 when a longer, unrecognized suffix also identifies an unlisted proposal. Independent parsers could otherwise reject an unchanged review or report the wrong exit code. `docs/design/specs/review-file/v1.md:1517`, `docs/design/specs/review-file/v1.md:1433` |
| T1 Structure | PASS | Chapter 5 points readers to the draft grammar and retains the renderer limits and staging record details needed to follow the implementation. `docs/design/architecture/05-building-block-view.md:1432`, `docs/design/architecture/05-building-block-view.md:1440` |
| T2 Shape | PASS | The path audit found no security-relevant change. The draft preserves the threat model’s framing and escaping limits and explicitly records its discrepancy for accounts in edited splits. `gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:569`, `docs/design/specs/review-file/v1.md:2831` |
| T3 Runtime | N/A | The patch changes documentation only. E7 was exercised through the existing renderer and parser as evidence about the contract. `docs/design/specs/review-file/v1.md:2175`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate ran and deferred its substantive audit to publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by all three affected paths across merged and closed or rejected work so an earlier decision is carried forward. The brief records searches for the spec and chapter 5, while the index path and closed or rejected coverage remain unconfirmed in this single-commit snapshot. `brief.md:33`, `docs/design/specs/README.md:20` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the corrected draft gives an independent implementer enough detail to read and write compatible files ahead of #197, with the posting-line difference tracked by #231 and the document hint reserved for D3. `docs/design/specs/review-file/v1.md:1758`, `docs/design/specs/review-file/v1.md:2827`, `docs/design/specs/review-file/v1.md:1658` |

### Reproduced contract discrepancies

- **R10 applies the user-written minimum to a rule’s proposed split.** The rules loader permits one destination in a split template, and the parser’s proposed-split branch accepts the staged posting count. With a synthetic E7 split reduced at staging to a single destination carrying the full balancing amount, the renderer wrote `.0` and `.1` and the parser returned a create when saved unchanged. Apply the two-destination minimum to user-written splits and add the unchanged one-part proposal as a conformance case. `docs/design/specs/review-file/v1.md:1517`, `src/autobook/pipeline/rules.py:479`, `src/autobook/pipeline/review_parser.py:492`, `src/autobook/pipeline/review_parser.py:558`
- **R9 gives an unconditional exit code for a longer suffix.** Replacing E7’s `KHPV4Y` with `8KHPV4Y` gave an unknown-ID error, as C309 expects. With the same file and one additional unlisted proposal ending in `8KHPV4Y`, the parser gave a stale-review error (exit 3). Qualify the exit-5 rule and add the shared-suffix case so drivers get the same stale-versus-invalid distinction. `docs/design/specs/review-file/v1.md:1433`, `docs/design/specs/review-file/v1.md:2422`, `src/autobook/pipeline/review_parser.py:333`

### Verification evidence

- The disposable target matched the patch, and stashing then restoring it changed the prescribed counts from `0, 2, 5` to `7, 0, 0`. The patch was restored and passed `git diff --check`. The new case numbers run consecutively from C300 to C337. `brief.md:8`, `docs/design/specs/review-file/v1.md:2413`
- The existing renderer reproduced E7 byte for byte from the documented synthetic rows. The parser returned four creates and one keep, and reversing the lines after the header preserved those decisions by row ID. Adding the synthetic C308 collision widened all six IDs as specified. `docs/design/specs/review-file/v1.md:2175`, `docs/design/specs/review-file/v1.md:2421`
- The local nox run passed the docs and spelling sessions, including all six docs-check tests and 185 relative links. Pinned dependencies were unavailable to the fresh offline environments, and the focused CLI pytest run was blocked at the Beancount import. The frozen CI log records 3,192 tests passed, 15 deselected, and all eight sessions successful. The test-environment gate took its no-change route and did not collect tests. `src/autobook/book/reader.py:80`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:10`
- The criterion 7 fallback compared the full R1–R6 text, pre-existing cases and examples, and existing 0005 reference definitions byte for byte against the base. This establishes preservation of those sections and definitions. The bundle contains no patched-tree output from the named validators. `brief.md:15`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 196, review-file base grammar (iteration 3)

Two refutations landed. Both are wording defects in R11 where the specification contradicts itself or the code. Everything else I attacked held.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1596-1598` (R11, *A proposed account left alone*) contradicts `:1587-1589` in the same requirement. The first says without exception that a proposed account the user did not type "is not refused at `?`, `s` or `x`, not even where it is the row's source account or the ledger no longer has it". The second says every part of a split the user writes is held to the account rule, "one left as written included", "whatever the row's status".
  - **Failing case:** a proposed split of `-3,00 EUR` with parts `1,00` and `2,00`. The first part's proposed account is one the ledger no longer has. The user leaves both accounts alone, changes the amounts to `1,50` and `1,50`, and the row is `?`.
  - **Reproduced:** the unchanged file is accepted. The edited one exits 5, "no such account in the ledger", at `?`, `s` and `x`. With the source account as the proposed part it exits 5, "the destination is the source account", again at all three.
  - **Code:** `_written_split` checks every part whatever the status (`src/autobook/pipeline/review_parser.py:562-571`). A parser that follows `:1596` accepts files the reference refuses.
  - **Fix:** limit the paragraph to a row that is not split and to a split that is still the proposed one, and add the case. C324 tests only `a`, and C335 tests a proposed source account only on a row that is not split.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1557-1561` (R11, *Reading an account back*) is false for a destination that reads `(split)`, and *Open questions* does not record the difference. The text says an account column left as written on the line of a row that is not split MUST mean the staged account.
  - **Failing case:** the second row of C322 (`:2435`) with its destination named `(split)` instead of `(none)`. `review-file` writes `(split)` and `?`, with no posting lines.
  - **Reproduced:** the unchanged file exits 5, "a split row is missing a posting line". So one such row blocks the whole review. The `(none)` and `(orphaned match)` variants are accepted.
  - **Code:** `_destinations` treats a shown `(split)` as a split before it compares it with the staged account (`src/autobook/pipeline/review_parser.py:483`, `:495`). `review-file` does not refuse the row, because `_account_column` passes the name through (`src/autobook/pipeline/review_file.py:535-541`).
  - **Severity:** low. Beancount cannot open an account with that name, so it takes a wrong `proposed_account` in staging. But R11 and C322 already cover accounts that read as placeholders, and success criterion 3 asks for each code difference to be recorded.
  - **Fix:** state the exception in R11 and record it under *Open questions*. Choose no new behaviour.

## Attempted, could not refute

- **E7** is byte-identical to what `write_review_file` returns for those five rows, in either input order.
- **Cases run against the real renderer or parser**, exit codes and line numbers included: C300 to C305, C307 to C328 and C332, C334 to C336. The outcomes match, except that I did not build the FX-gated or multi-leg variants beyond C326. C330 was run only for a file without its column comment and with an added comment. These were library-level runs with typed facts, not runs of the command.
- **Cases only read, not run:** C306, C331, C333 and C337, which need the command and a loaded ledger. `beancount` is not installed for this interpreter. The code I read agrees with them (`src/autobook/cli.py:510-541`, `:854-881`; `src/autobook/staging.py:1105-1125`). C329 describes a form that is not built yet.
- **R13's order of checks** matches `_decode`, `_blocks`, `_check_parents`, `_decision` and `_check_matches`.
- **Iteration 2's findings** are fixed: the source account and Equity at every status, a posting line under a row that is not split, the 4096-byte target, the partial standard output, the U+FFFD qualification, and the homoglyph case.

## Evidence

- The greps of criteria 1, 5 and 6 give 7, 0 and 0 on the patched tree. R1 to R6 and every case below C300 are byte-identical to the base, which I compared directly.
- `C4-verify` is unverifiable because the patch is documentation only, as the brief expects. That is not evidence against the patch. `C4-ci` passing shows that links, typos and the existing tests are fine; it says nothing about whether the new text is true.
- The criterion 7 validators are not in this bundle and have no gate log, so I did not run them. The byte comparison covers the purpose of the first three. It does not cover the 0005 anchor check, though `docs_links` reports 0 broken links (`gate-logs/C4-ci.log`).

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs touched: none by code.** The patch changes three documents under `docs/`. It does state how two untrusted inputs are handled (echoed memo, account and correspondent text, and the saved review file), so I checked its security claims against the source and the threat model.

No new security finding rated on the threat model's scale.

What I checked, by reading the code (nothing was executed):

- **R7 framing and limits** (`docs/design/specs/review-file/v1.md:1326`) against `src/autobook/pipeline/review_parser.py:228-253` and the threat model's *Review file* bullet: size, line length, BOM, barred Unicode categories and final LF agree.
- **R11 escaping** (`v1.md:1531`, *Echoed text*) against `_shown` and `_column` in `review_file.py`: a memo cannot add a line, row, ID or status. The "no `a` on what is not shown as it is" list matches `may_premark` (`review_file.py:286-340`).
- **R11 reading an account back** against `_typed`, `_written_split` and `_split_postings` in `review_parser.py`: the staged-account rule and its exception for a user-written split match the code.
- **Document hint** (R12): document content is excluded. Correspondent names and tags are barred from staging, logs, error messages and model backends, which matches `AGENTS.md`, *Documents*. The unbounded length of the hint line, which one document's author could use to block a review, is recorded as open question 43. The line is not built.
- **R13 messages** against `Refusal` in `review_parser.py:96-116` and `_review_file` / `_decide_handed` in `src/autobook/cli.py`: refusals carry a line number, row ID and fixed reason, with nothing of the file.
- **Examples and cases:** the names and account paths I saw in E7 and C300 to C337 are visibly synthetic.

One item for the human, about behaviour that predates this patch:

- NEEDS-HUMAN [human] — Unrated, documentation accuracy. `.oss-scanner/threat_model.md:577` says without exception that "a column left as written is the staged account, never the shown text read back". The new R11 and open question 38 (`docs/design/specs/review-file/v1.md:1557`, `:2831`) say correctly that this does not hold for a split the user writes (`_written_split`, `src/autobook/pipeline/review_parser.py:564-571`). Input: a proposed split whose part account changes under escaping (a ledger account holding U+200B), with the user editing only the two part amounts. The file then aborts. If the ledger also has an account spelled with U+FFFD, the part books to that one. That needs an odd account name in the user's own ledger, not counterparty text, and the file shows the account that gets booked. The brief told Do to leave the threat model alone and to check that R11 does not contradict it, and R11 does contradict it in this one corner. Decide whether to narrow the threat model's sentence or change the parser, in a follow-up.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether the reproduced documentation red→green and direct parity checks satisfy criterion 7, or obtain its patched-tree validator results. The four instance scripts, pin input, and their outputs were unavailable. The pytest oracle exited 77 as expected for this documentation patch. `brief.md:15`, `gate-logs/C4-verify.log:10`
- [ ] C5 Causal adequacy — Make the contract preserve accepted one-part rule proposals and report exit 3 when a longer, unrecognized suffix also identifies an unlisted proposal. Independent parsers could otherwise reject an unchanged review or report the wrong exit code. `docs/design/specs/review-file/v1.md:1517`, `docs/design/specs/review-file/v1.md:1433`
- [ ] T5 Judgment — Confirm prior art by all three affected paths across merged and closed or rejected work so an earlier decision is carried forward. The brief records searches for the spec and chapter 5, while the index path and closed or rejected coverage remain unconfirmed in this single-commit snapshot. `brief.md:33`, `docs/design/specs/README.md:20`
- [ ] Validation — fitness-to-purpose — Decide whether the corrected draft gives an independent implementer enough detail to read and write compatible files ahead of #197, with the posting-line difference tracked by #231 and the document hint reserved for D3. `docs/design/specs/review-file/v1.md:1758`, `docs/design/specs/review-file/v1.md:2827`, `docs/design/specs/review-file/v1.md:1658`
- [ ] `docs/design/specs/review-file/v1.md:1596-1598` (R11, *A proposed account left alone*) contradicts `:1587-1589` in the same requirement. The first says without exception that a proposed account the user did not type "is not refused at `?`, `s` or `x`, not even where it is the row's source account or the ledger no longer has it". The second says every part of a split the user writes is held to the account rule, "one left as written included", "whatever the row's status".
- [ ] `docs/design/specs/review-file/v1.md:1557-1561` (R11, *Reading an account back*) is false for a destination that reads `(split)`, and *Open questions* does not record the difference. The text says an account column left as written on the line of a row that is not split MUST mean the staged account.
- [ ] Unrated, documentation accuracy. `.oss-scanner/threat_model.md:577` says without exception that "a column left as written is the staged account, never the shown text read back". The new R11 and open question 38 (`docs/design/specs/review-file/v1.md:1557`, `:2831`) say correctly that this does not hold for a split the user writes (`_written_split`, `src/autobook/pipeline/review_parser.py:564-571`). Input: a proposed split whose part account changes under escaping (a ledger account holding U+200B), with the user editing only the two part amounts. The file then aborts. If the ledger also has an account spelled with U+FFFD, the part books to that one. That needs an odd account name in the user's own ledger, not counterparty text, and the file shows the account that gets booked. The brief told Do to leave the threat model alone and to check that R11 does not contradict it, and R11 does contradict it in this one corner. Decide whether to narrow the threat model's sentence or change the parser, in a follow-up.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/README.md docs/design
- [ ] **R12 drops rules that criterion 6 then deletes from ch.5.** The brief's "Order above a row" (brief line 80) omits two things that ch.5 `:1449-1456` states and line 136 says to replace with a pointer. (a) A candidate line's count and destination-only notes are one `#` line directly above it (`review_file.py:565-570`; only one line, joined by `; `). (b) On a no-create row there is no `FX gate:` line, and the gate results go inside the `out of scope (…): no create` comment (`review_file.py:513-515`, `:528-529`). As written, "FX gate result, each where it applies" is wrong for no-create rows. Add both to R12, and give the real tail order: pause, held match, then either no-create or evidence-only (`:520-531`), not "R4, R5, R1 and R6".
- [ ] **R11's white-space rule is narrower than the code.** Brief line 73 says white space becomes U+FFFD "in a column before the description". The renderer also does this to echoed text inside comment lines: kNN accounts (`review_file.py:494`), FX-gate account and currency (`:510`), and destination-only accounts (`:568`). All three use `_column`, not `_shown`. An implementer following R11 would keep the spaces there. ch.5 `:1461` has the same narrow wording, so this falls under line 103 (record it, do not choose silently), but the brief neither lists it nor states the true rule.
- [ ] **R10 "accepts no other spelling" is false for the amount's separator.** The parser splits on runs of U+0020 (`review_parser.py:69`, `:357`) and rebuilds the amount as `f"{tokens[3]} {tokens[4]}"` (`:330`, `:304`). So `-42,90    EUR`, with several spaces, is accepted, and so are several spaces inside `(orphaned match)` (`:328`). Brief lines 64-65 should say that "one space" is what is written and that one or more are accepted there too. Otherwise criterion 3 (each statement is what the code does) fails.
- [ ] **The hint line brings in new semantics that the brief's own scope bans and the maintainer did not ask for.** Line 28 puts "any new semantics" out of scope. Lines 100-101 then have Do write undecided behaviour into a normative spec: where `weak` stands, tag order and separator, keeping `doc candidates: <n>` (not in the decision's field list), and, when paperless is unreachable, showing `doc <id>` and still writing the review. The 2026-12-13 comment fixes the fields and says "No open question is needed". Either limit R12 to what was decided and leave these explicitly unspecified (open questions with no chosen MUST), or have the maintainer confirm the suggestions before Do. "Chosen for v1, to confirm" is a design choice made at Plan.
- [ ] **The conformance cases barely test what `review-file` writes, which is half of the goal.** The issue wants renderer and parser tested against one contract. Criterion 4 covers only "every row of *Cases*", and nearly all rows are parser refusals or acceptances; the writer side has only the long name, the oversized queue, longer IDs and the forged row. No case covers the header and column-comment lines, padding and right alignment, row and candidate order, comment-line order, U+FFFD substitution in a column, the pre-mark ban on a changed account (R11), or the hint-line form. Criterion 4 also requires an example E7, but the brief never says what E7 must show (only that its IDs have R9's form). Add writer-side rows and state E7's content.
- [ ] **The list of edits outside the new requirements misses *Motivation*.** `v1.md:18-26` presents the document only as what §18.1 leaves to it (candidate lines, approved set, replacement, "unrelated"). After the title and *Scope* change to cover the whole file, this is stale. Neither criterion 5 (title, *Scope*, *Conventions*, *Versioning*) nor lines 129-137 name it, so Do may leave it. Add it to both.
- [ ] T5 Judgment — Confirm prior art by all three changed paths, including closed or rejected work, to avoid duplicating a settled decision. The brief records searches for the spec and architecture chapter. The index and rejected-work coverage remain unverified in the one-commit target. `brief.md:33`, `docs/design/specs/README.md:20`.
- [ ] T5 Judgment — Confirm prior-art coverage for the specs index and closed or rejected work across the affected paths so a competing grammar is caught before publication. The brief records path-based merged precedents for the spec and chapter 5, and the supplied target has one base commit and no remote. `brief.md:33`, `docs/design/specs/README.md:20`

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the reproduced documentation red→green and direct parity checks satisfy criterion 7, or obtain its patched-tree validator results. The four instance scripts, pin input, and their outputs were unavailable. The pytest oracle exited 77 as expected for this documentation patch. `brief.md:15`, `gate-logs/C4-verify.log:10`; C5 Causal adequacy — Make the contract preserve accepted one-part rule proposals and report exit 3 when a longer, unrecognized suffix also identifies an unlisted proposal. Independent parsers could otherwise reject an unchanged review or report the wrong exit code. `docs/design/specs/review-file/v1.md:1517`, `docs/design/specs/review-file/v1.md:1433`; `docs/design/specs/review-file/v1.md:1596-1598` (R11, *A proposed account left alone*) contradicts `:1587-1589` in the same requirement. The first says without exception that a proposed account the user did not type "is not refused at `?`, `s` or `x`, not even where it is the row's source account or the ledger no longer has it". The second says every part of a split the user writes is held to the account rule, "one left as written included", "whatever the row's status".; `docs/design/specs/review-file/v1.md:1557-1561` (R11, *Reading an account back*) is false for a destination that reads `(split)`, and *Open questions* does not record the difference. The text says an account column left as written on the line of a row that is not split MUST mean the staged account.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
