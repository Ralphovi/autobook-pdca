# Result — issue 231 / no-ellipsis-on-posting-lines

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `autobook review-file` can write a file that `autobook decide` refuses unchanged. `_fitted()` (`src/autobook/pipeline/review_file.py:631-642`) ends every line over 4096 bytes with `…`, also a line that has no description to cut. A posting line never has one (`:599-603`), so it gets a sixth column where the parser takes exactly five (`src/autobook/pipeline/review_parser.py:299-301`). The review is written and recorded, and then `decide` exits 5 with "a posting line has an ID, `>`, amount and account". Nothing in that review can be decided until the user removes the `…` by hand. The specification already forbids the mark: "Only a description is cut: never a column, never a posting line and never a comment" (`v1.md:1379-1380`), and its open question 37 (`v1.md:2835-2838`) names this issue as the fix.
- Success criterion: `…` is added only to a line whose description was cut:
  1. **A proposed split, through the commands.** A staged split has one part to an account of 4200 characters that the ledger opens. In what `review-file` writes, that part's posting line has exactly five columns, ends with the whole account, and is longer than 4096 bytes. `decide` on the file as written exits 0. With `a` on the row, `decide` exits 0 and the row is `approved`, with the proposed parts as its `approved_splits`.
  2. **A candidate's posting lines, through the renderer.** A candidate line shown as `(split)` has a posting to such an account. Its posting line also has five columns and no `…`, and the parser reads the file as written (`_parse`, decision `keep`).
  3. **A row line and a candidate line without a description** (an empty name, an empty narration, or one of white space only), longer than 4096 bytes because of the account: the line ends with the account, with no `…` and no white space after it (`v1.md:1516-1518`).
  4. **What stays as it is.** A description is still cut to 4096 bytes and ends with `…`. Where the columns leave it no room, `…` still stands alone in its place (`v1.md:1376-1380`, C334). A review over the 8192-byte limit is still refused with exit 2 and nothing recorded.
  5. **The documents say what is now true.** In `v1.md`, open question 37 is closed in the form the withdrawn ones have (`v1.md:2707-2709`): it says that #231 brought the renderer to R7 and that the number is not reused. R7 no longer points at it (`:1380`), and the introduction to those questions no longer counts it (`:2830`, "Questions 37 to 43 and 50"). ch.5 no longer lists it (`:1572`, "(37 to 43, 50)"). *Cases* has a new case under R7 for criteria 1 to 3, with the next free ID, and the range at `v1.md:1871` ("C300 to C346") includes it. In that case the parts about a candidate (criterion 2, and the candidate line of criterion 3) are marked `*(renderer)*`, as C342 is (`v1.md:2541`), because the command `review-file` shows no candidate line today (`v1.md:1876-1884`). The split of criterion 1 and the row line of criterion 3 are not marked: the command writes both.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: where `review-file` marks a line as cut short, and the passages of the documents that record the gap. / out of scope: the parser (it stays strict: five columns on a posting line); the values 4096 and 8192, and what is refused over them; the length of comment lines; open questions 38 to 50; what `decide` does with a decision on a candidate line (it refuses to record one today, #299); the golden file, which does not change.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (5 of 112 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/review_file.py — decide at sign-off
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #231 restores the review-file round trip when a long account puts a posting or a line with no description beyond 4096 bytes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | R7 makes 4096 bytes a description-cut target and 8192 bytes a hard line limit. C347 distinguishes the supported command round trip from candidate cases exercised at the renderer (`docs/design/specs/review-file/v1.md:1364`, `docs/design/specs/review-file/v1.md:1384`, `docs/design/specs/review-file/v1.md:2565`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed and the added tests retained, five cases failed on the unwanted marker. A separate command run with the original renderer produced a 4243-byte posting with six tokens and `decide` exited 5 (`tests/test_decide.py:1658`, `src/autobook/pipeline/review_parser.py:321`). |
| C3 Change | PASS | The renderer change stays within the R7 gap. The spec adds C347 and closes question 37, and the architecture reference now starts at question 38 (`src/autobook/pipeline/review_file.py:654`, `docs/design/specs/review-file/v1.md:2857`, `docs/design/architecture/05-building-block-view.md:1830`). |
| C4 Verification (red→green) | PASS | All 112 bundle tests passed after restoring the patch, including approval with the exact proposed split and parser acceptance of the candidate. The frozen verification and CI logs corroborate the result (`tests/test_decide.py:1664`, `tests/test_decide.py:1690`, `gate-logs/C4-verify.log:180`, `gate-logs/C4-ci.log:168`). |
| C5 Causal adequacy | PASS | The renderer now emits a cut marker only when it has a description to shorten, removing the source of the sixth token while preserving the strict posting grammar (`src/autobook/pipeline/review_file.py:622`, `src/autobook/pipeline/review_file.py:663`, `src/autobook/pipeline/review_parser.py:321`). |
| T1 Structure | PASS | Both split sources use the same posting layout and the same description-fitting step, so the two rendering paths agree on the parser's posting shape (`src/autobook/pipeline/review_file.py:580`, `src/autobook/pipeline/review_file.py:618`, `src/autobook/pipeline/review_file.py:645`). |
| T2 Shape | NEEDS-HUMAN | Decide whether to document the restored framing behavior in the threat model — the current model already describes description truncation, dangerous-character substitution and the hard limits that govern this output (`.oss-scanner/threat_model.md:714`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The command still cuts long ASCII descriptions to 4096 UTF-8 bytes with an ellipsis. With an 8200-character account it exited 2 with empty stdout and byte-identical staging (`src/autobook/pipeline/review_file.py:665`, `src/autobook/pipeline/review_file.py:769`, `src/autobook/pipeline/review_file.py:867`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether the brief's path-based prior-art search is sufficient to clear duplicate or previously rejected work — the target's path history contains only the synthetic base commit (`brief.md:28`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the round trip is sufficient for sign-off — the commands accepted the synthetic long-account split as written and preserved its exact proposed parts on approval, while candidate cases were exercised through the renderer and parser (`tests/test_decide.py:1637`, `tests/test_decide.py:1664`, `tests/test_decide.py:1672`). |

The local re-run also passed 179 renderer, privacy and import-boundary tests, the documentation and spelling sessions, and Ruff 0.15.0 lint and format checks on the two changed Python files. The 52 licence-checker unit tests passed.

The broader local suite passed 4058 tests and reported socket permission failures in Paperless tests (`tests/test_paperless.py:116`, `tests/test_paperless.py:788`). Local collection found 4191 tests with the optional Fava module skipped. Docker socket access was denied locally. The frozen CI log records 4179 tests passed and success for all eight Nox sessions, including the pinned format, lint and type checks and the runtime licence scan. The frozen container log records 4191 tests collected from the built image (`gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).

The brief records that the planning search used affected paths across merged and closed work and identifies PR #225 as the origin of `_fitted`. Querying all four changed paths in the supplied Git history returned only synthetic base `c619820`. The copy has no PR history to corroborate that search (`brief.md:28`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 231, no ellipsis on posting lines

**Result: attempted to refute the evidence, the fix and the documents; could not. No NEEDS-HUMAN finding.**

- **Evidence, not refuted.** I re-ran `tests/test_decide.py` on copies of the target, in a fresh environment with beancount 3.2.3. With the fix: 112 passed. With only `src/autobook/pipeline/review_file.py` put back to the base: 5 failed, 107 passed. The five are the new tests, and this matches `gate-logs/C4-verify.log`. The row-line failure in that log is the defect itself: the line ends in `  …`.
- **Production path, not refuted.** The split test (`tests/test_decide.py:1637`) goes through staging and the commands `review-file` and `decide`, and checks `approved` and `approved_splits` at the end. The candidate posting and candidate line tests call the renderer directly, as the brief asks, because the command shows no candidate line today. The three blank variants would catch a fix that tested only for an empty string.
- **Fix, not refuted** (`src/autobook/pipeline/review_file.py:663`). I ran `_fitted` with columns of 4040 to 4109, 4200 and 8000 bytes against 13 descriptions: empty, every Unicode white-space character, 5000 spaces, 5000 spaces before or after an `X`, control and zero-width characters (shown as U+FFFD, so rightly still a description), long two- and three-byte text, and a literal `…`. A line without a description always ended at its columns. A real description was still cut to 4096 bytes, or `…` stood alone where it had no room. The base fails the same probe from 4097 bytes on.
- **Layout, not refuted** (`src/autobook/pipeline/review_file.py:645`). A short posting line padded to the width of a long one, with accounts of 4058, 4059, 4200 and 8100 characters, kept five columns and no trailing white space. The parser's check of exactly five (`src/autobook/pipeline/review_parser.py:322`) is unchanged.
- **Documents, not refuted.** Question 37 is withdrawn in the form of the others (`docs/design/specs/review-file/v1.md:2857`), R7 no longer points at it, and both ranges that counted it now start at 38 (`v1.md:2852`, `docs/design/architecture/05-building-block-view.md:1830`). The brief's "and 50" is already gone at this base, where question 50 is withdrawn (`v1.md:2916`). C347 (`v1.md:2565`) marks only its candidate parts `*(renderer)*`, and the range at `v1.md:1891` includes it.
- **T2 threat-model row (`unverifiable`), for information.** I see no update needed for this diff. `.oss-scanner/threat_model.md:718` speaks only of a *description* being cut short with an ellipsis, which the fix makes accurate. No input, trust boundary or limit changes.
- **Not covered here.** I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`, which reports all sessions successful.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** echoed counterparty text (a statement line's `NAME`, a candidate entry's narration), as it reaches `_fitted()` in the renderer of the review file (threat model, *Where untrusted input enters*, items 1 and 5).

**No findings.** There is nothing for a human to adjudicate from the security lens.

What was checked:

- **Forged or shifted rows, `src/autobook/pipeline/review_file.py:654-667`.** The counterparty controls `text` only; `columns` holds staged facts and accounts. The new early return applies when `text` is empty or only white space. It returns the right-stripped columns, so it adds nothing a counterparty wrote. Line feeds, control, bidi and separator characters are still replaced before this point by `_shown()`.
- **Parser agreement, `src/autobook/pipeline/review_parser.py:72` and `:299`.** The parser splits on the ASCII space only, while the renderer strips all Unicode white space. A name of only U+00A0 or U+3000 could have left a stray token through that difference. It does not, because `text.strip()` and the line's `rstrip()` remove the same characters.
- **Comparison with the old code.** I ran 20,000 random synthetic inputs through the patched `_fitted()` and a copy of the old version, varying account width, padding, and ASCII, multi-byte and blank text. With a description present, the output was byte-identical. With none, the parser's tokens were exactly the original columns. In every case the columns before the description were unchanged.
- **Size limits and resource use.** Lines without a description may now pass 4096 bytes without a mark, as they already could with one. `write_review_file` still refuses any line over `MAX_LINE_BYTES` or a file over `MAX_FILE_BYTES`, before anything is recorded (`review_file.py:770-774`).
- **What is approved against what is shown.** No amount, account or status is shortened or changed. The parser stays strict at five columns on a posting line. Before the fix the failure was closed (`decide` exited 5), so the fix unblocks a review and does not relax a check.
- **Privacy.** There is no new log, error text, model request or stored value. The test data is synthetic.
- **Test coverage, `tests/test_decide.py:1637-1715`.** The new tests cover the split and candidate posting lines, and blank names and narrations including non-ASCII white space. The existing tests for a forged memo (`:1593`) and long names (`:1611`) still cover the hostile text path. `gate-logs/C4-verify.log` shows the 5 new test cases red without the fix and green with it. I did not re-run pytest here because `beancount` is not installed; I relied on the frozen gate logs.

**On the unverifiable `T2-threat-model` row:** from this lens, `.oss-scanner/threat_model.md` needs no change. No input, trust boundary or must-hold property moves. Its text (lines 718-722) already says that only a description is cut and that `review-file` writes no file its own parser refuses; the patch brings the code closer to that.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T2 Shape — Decide whether to document the restored framing behavior in the threat model — the current model already describes description truncation, dangerous-character substitution and the hard limits that govern this output (`.oss-scanner/threat_model.md:714`, `gate-logs/T2-threat-model.log:10`).
- [ ] T5 Judgment — Decide whether the brief's path-based prior-art search is sufficient to clear duplicate or previously rejected work — the target's path history contains only the synthetic base commit (`brief.md:28`).
- [ ] Validation — fitness-to-purpose — Confirm the round trip is sufficient for sign-off — the commands accepted the synthetic long-account split as written and preserved its exact proposed parts on approval, while candidate cases were exercised through the renderer and parser (`tests/test_decide.py:1637`, `tests/test_decide.py:1664`, `tests/test_decide.py:1672`).
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/review_file.py — decide at sign-off
- [ ] **Criterion 5 leaves out the `*(renderer)*` mark that the new case needs.** The brief asks for one new case under R7 "for criteria 1 to 3", but criterion 2 can only be reached by calling the renderer directly. The specification says that "each case from C300 on, or part of one, marked *(renderer)*" is a renderer fixture, and that `review-file` "cannot stand in for the renderer there today", because it shows "no candidate line" (`v1.md:1876-1884`). The candidate-line half of criterion 3 has the same limit. Without the mark, the case claims a result that the command cannot produce. Suggested revision: criterion 5 says that the candidate parts of the new case are marked `*(renderer)*`, as C342 is (`v1.md:2541`). The split and the row line stay unmarked, since the command does write them.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide whether to document the restored framing behavior in the threat model — the current model already describes description truncation, dangerous-character substitution and the hard limits that govern this output (`.oss-scanner/threat_model.md:714`, `gate-logs/T2-threat-model.log:10`).. Deferred, not addressed here: 2 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 1 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
