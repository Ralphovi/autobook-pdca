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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): fail — nox > * docs: success, took a second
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

# Advisory review — NOT COMPLETED

The reviewer did not produce a verdict table (reviewer produced no check-review.md).

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip.

- NEEDS-HUMAN — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.

### Advisory — adversary

# Advisory review — adversary — NOT COMPLETED

<!-- pdca:leaf-status startup-empty -->

Failure class: **startup infra — the leaf never ran.** Its configured command could not be launched at all (the binary is absent, or not executable), or the harness did not launch it: the harness could not write the sandbox policy the leaf must run under, or the leaf's command is not one the harness can confine (the error log names which). Either way nothing reviewed the diff — this is NOT an empty verdict. A plain re-run will fail the same way: fix the leaf's `argv` / PATH, or what the error log names, first (`pdca doctor` checks each command leaf's CLI), then re-run. See `check-advisory-adversary.error.log` in this bundle for the captured error.

- NEEDS-HUMAN — advisory leaf 'adversary' did not produce findings (the harness could not write the sandbox policy the leaf must run under to /tmp/pdca-advisory-b8s3qyx3/.claude/settings.json (OSError: [Errno 28] No space left on device: '/tmp/pdca-advisory-b8s3qyx3/.claude/settings.json'); so the harness did NOT spawn the leaf: it would have re-run the bundle's code outside the sandbox policy that keeps your credentials from it); re-run it or adjudicate by hand.

### Advisory — security-review

# Advisory review — security-review — NOT COMPLETED

<!-- pdca:leaf-status startup-empty -->

Failure class: **startup infra — the leaf never ran.** Its configured command could not be launched at all (the binary is absent, or not executable), or the harness did not launch it: the harness could not write the sandbox policy the leaf must run under, or the leaf's command is not one the harness can confine (the error log names which). Either way nothing reviewed the diff — this is NOT an empty verdict. A plain re-run will fail the same way: fix the leaf's `argv` / PATH, or what the error log names, first (`pdca doctor` checks each command leaf's CLI), then re-run. See `check-advisory-security-review.error.log` in this bundle for the captured error.

- NEEDS-HUMAN — advisory leaf 'security-review' did not produce findings (the harness could not write the sandbox policy the leaf must run under to /tmp/pdca-advisory-c9zx7xyh/.claude/settings.json (OSError: [Errno 28] No space left on device: '/tmp/pdca-advisory-c9zx7xyh/.claude/settings.json'); so the harness did NOT spawn the leaf: it would have re-run the bundle's code outside the sandbox policy that keeps your credentials from it); re-run it or adjudicate by hand.

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] leaf produced no usable verdict (needs a human) — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.
- [ ] leaf did not run (its command could not be launched — fix the leaf's config, then re-run) — advisory leaf 'adversary' did not produce findings (the harness could not write the sandbox policy the leaf must run under to /tmp/pdca-advisory-b8s3qyx3/.claude/settings.json (OSError: [Errno 28] No space left on device: '/tmp/pdca-advisory-b8s3qyx3/.claude/settings.json'); so the harness did NOT spawn the leaf: it would have re-run the bundle's code outside the sandbox policy that keeps your credentials from it); re-run it or adjudicate by hand.
- [ ] leaf did not run (its command could not be launched — fix the leaf's config, then re-run) — advisory leaf 'security-review' did not produce findings (the harness could not write the sandbox policy the leaf must run under to /tmp/pdca-advisory-c9zx7xyh/.claude/settings.json (OSError: [Errno 28] No space left on device: '/tmp/pdca-advisory-c9zx7xyh/.claude/settings.json'); so the harness did NOT spawn the leaf: it would have re-run the bundle's code outside the sandbox policy that keeps your credentials from it); re-run it or adjudicate by hand.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/README.md docs/design
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: success, took a second
- [ ] **R12 drops rules that criterion 6 then deletes from ch.5.** The brief's "Order above a row" (brief line 80) omits two things that ch.5 `:1449-1456` states and line 136 says to replace with a pointer. (a) A candidate line's count and destination-only notes are one `#` line directly above it (`review_file.py:565-570`; only one line, joined by `; `). (b) On a no-create row there is no `FX gate:` line, and the gate results go inside the `out of scope (…): no create` comment (`review_file.py:513-515`, `:528-529`). As written, "FX gate result, each where it applies" is wrong for no-create rows. Add both to R12, and give the real tail order: pause, held match, then either no-create or evidence-only (`:520-531`), not "R4, R5, R1 and R6".
- [ ] **R11's white-space rule is narrower than the code.** Brief line 73 says white space becomes U+FFFD "in a column before the description". The renderer also does this to echoed text inside comment lines: kNN accounts (`review_file.py:494`), FX-gate account and currency (`:510`), and destination-only accounts (`:568`). All three use `_column`, not `_shown`. An implementer following R11 would keep the spaces there. ch.5 `:1461` has the same narrow wording, so this falls under line 103 (record it, do not choose silently), but the brief neither lists it nor states the true rule.
- [ ] **R10 "accepts no other spelling" is false for the amount's separator.** The parser splits on runs of U+0020 (`review_parser.py:69`, `:357`) and rebuilds the amount as `f"{tokens[3]} {tokens[4]}"` (`:330`, `:304`). So `-42,90    EUR`, with several spaces, is accepted, and so are several spaces inside `(orphaned match)` (`:328`). Brief lines 64-65 should say that "one space" is what is written and that one or more are accepted there too. Otherwise criterion 3 (each statement is what the code does) fails.
- [ ] **The hint line brings in new semantics that the brief's own scope bans and the maintainer did not ask for.** Line 28 puts "any new semantics" out of scope. Lines 100-101 then have Do write undecided behaviour into a normative spec: where `weak` stands, tag order and separator, keeping `doc candidates: <n>` (not in the decision's field list), and, when paperless is unreachable, showing `doc <id>` and still writing the review. The 2026-12-13 comment fixes the fields and says "No open question is needed". Either limit R12 to what was decided and leave these explicitly unspecified (open questions with no chosen MUST), or have the maintainer confirm the suggestions before Do. "Chosen for v1, to confirm" is a design choice made at Plan.
- [ ] **The conformance cases barely test what `review-file` writes, which is half of the goal.** The issue wants renderer and parser tested against one contract. Criterion 4 covers only "every row of *Cases*", and nearly all rows are parser refusals or acceptances; the writer side has only the long name, the oversized queue, longer IDs and the forged row. No case covers the header and column-comment lines, padding and right alignment, row and candidate order, comment-line order, U+FFFD substitution in a column, the pre-mark ban on a changed account (R11), or the hint-line form. Criterion 4 also requires an example E7, but the brief never says what E7 must show (only that its IDs have R9's form). Add writer-side rows and state E7's content.
- [ ] **The list of edits outside the new requirements misses *Motivation*.** `v1.md:18-26` presents the document only as what §18.1 leaves to it (candidate lines, approved set, replacement, "unrelated"). After the title and *Scope* change to cover the whole file, this is stale. Neither criterion 5 (title, *Scope*, *Conventions*, *Versioning*) nor lines 129-137 name it, so Do may leave it. Add it to both.
- [ ] T5 Judgment — Confirm prior art by all three changed paths, including closed or rejected work, to avoid duplicating a settled decision. The brief records searches for the spec and architecture chapter. The index and rejected-work coverage remain unverified in the one-commit target. `brief.md:33`, `docs/design/specs/README.md:20`.
- [ ] T5 Judgment — Confirm prior-art coverage for the specs index and closed or rejected work across the affected paths so a competing grammar is caught before publication. The brief records path-based merged precedents for the spec and chapter 5, and the supplied target has one base commit and no remote. `brief.md:33`, `docs/design/specs/README.md:20`
- [ ] T5 Judgment — Confirm prior art by all three affected paths across merged and closed or rejected work so an earlier decision is carried forward. The brief records searches for the spec and chapter 5, while the index path and closed or rejected coverage remain unconfirmed in this single-commit snapshot. `brief.md:33`, `docs/design/specs/README.md:20`
- [ ] Unrated, documentation accuracy. `.oss-scanner/threat_model.md:577` says without exception that "a column left as written is the staged account, never the shown text read back". The new R11 and open question 38 (`docs/design/specs/review-file/v1.md:1557`, `:2831`) say correctly that this does not hold for a split the user writes (`_written_split`, `src/autobook/pipeline/review_parser.py:564-571`). Input: a proposed split whose part account changes under escaping (a ledger account holding U+200B), with the user editing only the two part amounts. The file then aborts. If the ledger also has an account spelled with U+FFFD, the part books to that one. That needs an odd account name in the user's own ledger, not counterparty text, and the file shows the account that gets booked. The brief told Do to leave the threat model alone and to check that R11 does not contradict it, and R11 does contradict it in this one corner. Decide whether to narrow the threat model's sentence or change the parser, in a follow-up.

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail; passed: C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-ci (fail), C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating):
- By / date: unknown / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Flow should use a work directory on disk instead of /tmp (RAM-backed tmpfs filled up: Check gates + advisory leaves failed with ENOSPC).
