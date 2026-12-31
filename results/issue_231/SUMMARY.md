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
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/review_file.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #231 restores compatibility between `review-file` and `decide` when long review lines have no description to truncate.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | R7 distinguishes the 4096-byte truncation target from the hard line limit, and C347 distinguishes the CLI round trip from renderer-only candidate coverage (`docs/design/specs/review-file/v1.md:1365`, `docs/design/specs/review-file/v1.md:2565`). |
| C2 Reproduction (red pre-fix) | PASS | With the production hunk stashed, the CLI wrote a 4243-byte posting with six fields, and `decide` refused the unchanged file with exit 5 at that line (`src/autobook/pipeline/review_parser.py:321`, `tests/test_decide.py:1658`). |
| C3 Change | PASS | The renderer and its tests cover the reported format defect. The spec retires question 37 and the architecture's remaining range starts at 38 (`src/autobook/pipeline/review_file.py:654`, `docs/design/specs/review-file/v1.md:2857`, `docs/design/architecture/05-building-block-view.md:1830`). |
| C4 Verification (red→green) | PASS | Independent pytest rerun gave 5 expected failures and 107 passes before the fix, then 112 passes after restoration. The command probe observed five fields, exit 0 and successful split approval (`tests/test_decide.py:1658`, `tests/test_decide.py:1664`, `gate-logs/C4-verify.log:178`). |
| C5 Causal adequacy | PASS | The renderer no longer inserts a sixth posting field, so the strict five-field grammar accepts the output it was designed to read (`src/autobook/pipeline/review_file.py:663`, `src/autobook/pipeline/review_parser.py:317`). |
| T1 Structure | PASS | The CLI and renderer-only cases exercise the same layout for row, candidate and posting lines, so the framing rule holds across both callers (`src/autobook/pipeline/review_file.py:629`, `tests/test_decide.py:1690`). |
| T2 Shape | PASS | The threat model records the posting-field invariant alongside echoed-text escaping and hard size limits, and the changed-file check confirmed the model update (`.oss-scanner/threat_model.md:714`, `.oss-scanner/threat_model.md:722`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | An over-limit line gave exit 2 with no output or staging change on both legs. Real descriptions still truncate, including when only the ellipsis can fit (`src/autobook/pipeline/review_file.py:769`, `tests/test_decide.py:1617`, `tests/test_decide.py:1661`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | The history check covered all five affected paths. PR #225 introduced the formatter and the later merge touching that path left it alone. All 106 closed PRs were merged, and the two tracker-text matches concerned trial mining and rule auto-approval (`src/autobook/pipeline/review_file.py:654`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that keeping long-account splits decidable on the saved review and preserving refusal of lines over 8192 bytes meets the operator's need for #231 (`docs/design/specs/review-file/v1.md:2565`). |

The local Nox documentation and spelling sessions passed. The full local Nox run stopped because the sandbox package source could not supply pinned Ruff, and Docker socket access was denied. The frozen CI log records 4179 tests passed and all eight sessions successful. The frozen container log records 4191 tests collected, which the Python 3.13 host collection also reached with the documented optional Fava skip (`gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`, `AGENTS.md:85`).

Prior-art sources for the path and closed-work checks. [PR #225](https://github.com/Ralphovi/autobook/pull/225), [later merge](https://github.com/Ralphovi/autobook/commit/dc8b2e44d6e2c6e218e16b5953ba7fbb5b9cec79), [PR #248](https://github.com/Ralphovi/autobook/pull/248), [PR #251](https://github.com/Ralphovi/autobook/pull/251), [closed unmerged PR search](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed+is%3Aunmerged).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 231, no-ellipsis-on-posting-lines

**Result: attempted to refute the evidence, the fix and the verdict; could not.** No NEEDS-HUMAN finding.

## The evidence

- **Red→green reproduced independently.** In scratch copies of the target, with only `src/autobook/pipeline/review_file.py` reverted, `tests/test_decide.py` and `tests/test_review_file.py` give 5 failed, 188 passed. With the fix they give 193 passed. The 5 failures are the same ones as in `gate-logs/C4-verify.log`. I did not re-run the full suite; for that I rely on `gate-logs/C4-ci.log`.
- **The tests use the production path.** `tests/test_decide.py:1637` stages a split and goes through the `review-file` and `decide` commands. It checks the five columns, the whole account at the end, the length over 4096 bytes, exit 0 on the unchanged file, and `approved_splits` after `a`. The candidate test (`tests/test_decide.py:1672`) and the candidate half of `tests/test_decide.py:1697` call the renderer directly, as the brief requires.
- **They cannot pass by dropping `…` everywhere.** `tests/test_decide.py:1662` requires `  …` on the row line of the same file, where a description exists but has no room.

## The fix

- **Difference between old and new `_fitted`** (`src/autobook/pipeline/review_file.py:654-667`): 20,000 random inputs, with column lengths around 4096 bytes, multi-byte characters, and descriptions that were empty, blank (space, U+00A0, U+3000) or long. The output changed only where the description was empty or white space and the line was too long. The new line is then the columns without trailing white space. Every line with a real description is byte-identical to before.
- **Size boundaries, through both commands:** a split to a long account, a row without a name and a row with a 10,000-byte name in one review, with accounts of about 4040 to 8200 bytes, in one-byte and two-byte characters. Every file written (longest line 8191 bytes) was accepted by `decide` unchanged, and with `a` on all three rows each became `approved`. Every larger one was refused by `review-file` with exit 2. I found no file that is written and then refused by the five-column check at `src/autobook/pipeline/review_parser.py:322`.
- **Names made of tabs or line feeds** are not a gap: they are shown as U+FFFD before `_fitted` sees them, so they are a visible description and are still marked as cut.

## The verdict and the documents

- **Criterion 5 holds.** Question 37 is withdrawn in the form used for the others (`docs/design/specs/review-file/v1.md:2857`), R7 no longer points to it (`v1.md:1388`), and the introduction and range are updated (`v1.md:2852`, `v1.md:1891`). C347 (`v1.md:2565`) marks only the candidate parts `*(renderer)*`. No reference to question 37 as open is left in `docs`, `src`, `tests` or `.oss-scanner`. `docs/design/architecture/05-building-block-view.md:1830` says "(38 to 43)" and not "50" as the brief quotes, which is right: question 50 is already withdrawn on this base.
- **Wording only, no action needed:** the new threat-model sentence (`.oss-scanner/threat_model.md:722-724`) gives "the parser would read the ellipsis as one more column" as the reason for every line without a description. That is the reason for posting lines only; on a row or candidate line the parser ignores the `…`. The behaviour it states is correct.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the **payee/memo text** echoed as a row or candidate line's description (controlled by whoever sends the payment). It also touches the **account names** from the ledger, which only set the column widths and are the user's own. Both pass through `_fitted()` (`src/autobook/pipeline/review_file.py:654`), whose output `autobook decide` parses back.

**No finding.** The patch closes a self-inflicted refusal, where `review-file` wrote a file that `decide` rejected. It opens no new path from memo text to a booking.

What I checked:

- **Can a memo forge or shift a column through the new early return (`src/autobook/pipeline/review_file.py:663`)?** No. The return is taken for a blank description, where the line is `columns` with trailing white space removed. Any non-blank description takes the same path as before.
- **Can a memo pass as "blank" but still leave something on the line?** No. `_shown()` replaces control, format and separator characters with U+FFFD before `_fitted()` sees them (`src/autobook/pipeline/review_file.py:471`). I called `_fitted(columns, _shown(c))` for every character Python counts as white space, plus U+200B, U+FEFF, U+2800 and U+3164, with short and with over-length columns. Each either left the line ending exactly at its account or still showed a visible mark (or the character itself) in the description's place.
- **Is a cut description still marked?** Yes. ASCII, multi-byte and white-space-padded descriptions, with columns of 10 to 4200 characters, gave one description token at most. When text was cut, the line ended in `…`, so the user can still see the cut.
- **Can a longer line get past the parser's limits?** No. The 4 MiB and 8192-byte checks still run on the whole encoded file (`src/autobook/pipeline/review_file.py:771`), so an over-limit review is still refused and nothing is recorded.
- **Is the parser any looser?** No. The patch does not touch it. A posting line must still have exactly five columns (`src/autobook/pipeline/review_parser.py:322`), and row and candidate descriptions are still not read.
- **Do the tests cover the relevant cases?** Yes. They cover a split through `review-file` and `decide`, with the approved parts compared to the staged ones, a candidate's posting line through the parser, and empty, space-only and Unicode-white-space descriptions (`tests/test_decide.py:1637`, `tests/test_decide.py:1672`, `tests/test_decide.py:1697`). `gate-logs/C4-verify.log` shows these five red without the fix and green with it. The fixtures are synthetic.
- **Is the threat model edit accurate?** Yes. The new sentence (`.oss-scanner/threat_model.md:722`) matches the code and relaxes no rule or severity.

Limits of this review: I ran `_fitted()` and `_shown()` directly. I did not re-run the test suite, because `beancount` is not installed for the Python available here; for test results I rely on the frozen gate logs.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Validation — fitness-to-purpose — Confirm that keeping long-account splits decidable on the saved review and preserving refusal of lines over 8192 bytes meets the operator's need for #231 (`docs/design/specs/review-file/v1.md:2565`).
- [x] **Criterion 5 leaves out the `*(renderer)*` mark that the new case needs.** The brief asks for one new case under R7 "for criteria 1 to 3", but criterion 2 can only be reached by calling the renderer directly. The specification says that "each case from C300 on, or part of one, marked *(renderer)*" is a renderer fixture, and that `review-file` "cannot stand in for the renderer there today", because it shows "no candidate line" (`v1.md:1876-1884`). The candidate-line half of criterion 3 has the same limit. Without the mark, the case claims a result that the command cannot produce. Suggested revision: criterion 5 says that the candidate parts of the new case are marked `*(renderer)*`, as C342 is (`v1.md:2541`). The split and the row line stay unmarked, since the command does write them.
- [x] T5 Judgment — Decide whether the brief's path-based prior-art search is sufficient to clear duplicate or previously rejected work — the target's path history contains only the synthetic base commit (`brief.md:28`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 1 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
