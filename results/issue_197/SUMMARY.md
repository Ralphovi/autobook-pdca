# Result — issue 197 / review-file-spec-stable

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: decomposed instead of built as one cycle: the slice was judged to be more
  than one shippable outcome. The seams are set out in `split-proposal.md`; the
  original defect and scope are in `iteration-v2/brief.md`.
- Success criterion: the slice is decomposed, not built here — the child bundles
  issue_341, issue_342, issue_343, issue_344 each carry their own brief, and together they cover
  the goal of `iteration-v2/brief.md`. No patch lands in this bundle; each child is verified
  by its own cycle.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: decomposition only: no patch, test or gate run belongs to this bundle. / out
  of scope: building any part of the original slice here — the child bundles
  carry that work.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: split
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.
- [x] C1 Spec — Settle questions 38–40, the document hint and `decide` check precedence before ratification — these rulings affect account identity, acceptance of unchanged files, privacy and exit status (`docs/design/specs/review-file/v1.md:3161`, `docs/design/specs/review-file/v1.md:3168`, `docs/design/specs/review-file/v1.md:3465`).
- [x] C5 Causal adequacy — Assign the L4 revision to a prerequisite issue before the freeze — current L4 refuses `u` for entries recovery R6 rules out of the footprint, and question 52 still calls for that revision (`docs/design/specs/review-file/v1.md:902`, `docs/design/specs/review-file/v1.md:3239`, `docs/design/specs/recovery/v1.md:2068`).
- [x] T5 Judgment — Decide whether the prior-art coverage is sufficient for the first freeze — local history found no earlier ratification, and closed or rejected tracker work could record rulings the frozen spec must preserve (`brief.md:47`, `docs/design/specs/README.md:18`).
- [x] **Rule L4 still waits for a revision, so the specification cannot be frozen.** `docs/design/specs/review-file/v1.md:3246` still says "and L4 is revised with it", one of the two sentences on which criterion 1 makes Do stop. The other ("Until the recovery specification does, G1 goes by this") is gone. The recovery specification has since landed and says the same from its side: `docs/design/specs/recovery/v1.md:2068-2074` says L4 "refuses `u` on entries that R6 rules out" and "Its text is to be revised". It also asks for a change of R4: an `unverified` create is shown with its booked destination, and that is R4's "stored destination" (`recovery/v1.md:593-598`). `review-file/v1.md:818` uses the term without that definition. These are rule changes, which this slice may not make. File the follow-up issue (brief, *Open questions*, 1) and add it to `Depends on`. Another Do round before that would stop again.
- [x] **The other rulings the brief wants before Do are not in the text either.** Questions 38, 39 and 40 end "is not decided" (`review-file/v1.md:3168-3188`), 44 to 49 "must be answered before D3" (`:3163`, `:3210-3225`), and the order of `decide`'s checks is open "until 0005 fixes an order" (`:3476`). In question 40 `review-file` writes a file that `decide` refuses unchanged, and so in question 39 for an account named `(split)`; a freeze would keep both. See the brief's *Open questions*, 5 and 6.
- [x] **The brief does not cover questions 56, 57 and 59 to 61, and two of them need a ruling.** They were not in its list at Plan.
- [x] There is no patch to review, and rebuilding on this base should not produce one. The brief (criterion 1) tells Do to stop if the old rule L4 text is still in the specification, and it is: `docs/design/specs/review-file/v1.md:3246` still says "L4 is revised with it". The document-hint questions 44 to 49 are also still marked "must be answered before D3" (`docs/design/specs/review-file/v1.md:3163`), and the brief wants a human ruling on them before Do starts. That probably explains the empty patch, but `build-notes.md` is withheld, so I can't confirm it. The human needs to supply the prerequisite issue and the rulings. No severity: this is a process state, not a security finding.
- [x] external dependency: the follow-up issue of #302 for review-file v1 (rule L4, cases C195 and C196) — not written into the base, so the brief's Do-first check stops the slice; no criterion was carried out
- [x] external dependency: rulings on review-file open questions 38, 39, 40, 44 to 49, 57 (gaps), 61 and the order of decide's checks — criterion 3 forbids Do to answer them, so the slice would stop again after the L4 follow-up
- [x] **Criterion 3 orders semantic changes that the Scope forbids.** It makes every undecided question "say plainly that v1 requires no answer and that an implementation may do either", while Scope says "out of scope: new review-file semantics". That sentence is itself a new permission for several of 37 to 51. Examples:
- [x] **Questions 44 to 49 cannot be closed as criterion 3 says.** The text says they "**must be answered before D3** ([#41][i41]) builds the document hint" (`v1.md:2832-2833`), and R12 states the hint with MUSTs (`v1.md:1728-1748`). After the freeze, answering them in this file is impossible. "An implementation may do either" fits a binary question, not "where `weak` stands", "how several tags are separated" or "how long the line may become". Open question 2 raises the document hint only as a risk of mistakes, not as six known gaps. The human needs an explicit choice: answer them first, take the hint out of v1, or accept a v2 for D3.
- [x] **The #231 fix is not a dependency.** `v1.md:2838` says "[#231][i231] brings the renderer to it", and the behaviour it describes is still in the target (see the first finding). The brief never mentions #231, neither in `Depends on` nor in the ordering note. Either the prerequisites cover it, which the brief should state, or v1 is frozen with a renderer known not to conform.
- [x] **The most important prerequisite is only prose, so nothing holds Do back for it.** The ordering note says "Do **not** start while the follow-ups of #302 for this file are open (rule L4, cases C195, C196 and C220)", and Open question 1 says that issue is not filed. `Depends on` cannot name it. Once #309 has a bundle and the listed ids are done, the declared dependencies are met and the old L4 can be frozen. Criterion 1 makes this worse: it closes 35, 36 and 52 "by pointing at the recovery specification", although `v1.md:2923-2924` says "L4 is revised with it, as G1 is". A pointer does not revise a rule. File the issue and add its id before the brief is accepted.
- [x] **#309 does not resolve.** `dependency-state.json` has `"309": {"exists": false, "state": null}`; the other seven are only `PLANNED`. The brief admits this ("It has no bundle yet"), but the bundle cannot run as declared.
- [x] **Criterion 4's list misses passing statements in normative text.** It names `v1.md:1718`, `:1880-1884`, `:2291`, `:2750`, `:2765`, `:2830` and questions 37 to 43 and 49. Not listed:
- [x] **Criterion 7 is a large audit presented as one line of a "medium" docs change.** *Conformance* has 216 case rows. The two test files the code names for this specification, `tests/test_decide.py` and `tests/test_review_file.py`, cite only five of them by ID (C73, C76, C116, C129, C205), so nearly every mapping must be made by reading. The brief gives no rule for "covers": many rows hold several sub-cases (C332, C335, C342), and one test for one part would satisfy "the test that covers it". Require partial coverage to be named, and consider making the audit its own slice before the freeze.
- [x] **Criterion 7 permits what the specification calls non-conforming.** `v1.md:1854` says "An implementation conforms when its tests cover **every case below**". The brief accepts uncovered cases with a reason (writer, `unverified`, hint). The target has more gaps than those three: chapter 5 says `decide` "refuses (exit 5) a file with a candidate line, so no `m` or `u`", and that G1's group rejection is not made (`05-building-block-view.md`, *What `decide` does not do yet*). If the prerequisites close these, the brief should say which one closes which, and make "R1 to R6 work end to end" a precondition. The issue's own reason for the freeze is "after the implementations have checked the contract".
- [x] **Criterion 5 is not checked by the named gate.** `nox -s gate` uses `docs_links.py`, whose docstring says "anything with a scheme (`https:` …) … [is] skipped" and "`#fragment` anchors are not checked against headings"; `lint_docs.py:110` skips `http` links too. So turning the 14 links to 0005 into permanent links removes them from every automatic check, and a wrong commit or anchor would be frozen unseen. Criterion 8's extra "check of every link" names no command. State one, for example: resolve each permanent link with `git show <sha>:<path>` and compare its anchor with the headings there.
- [x] **Criterion 5 also fixes meaning, not only links.** v1 takes many definitions from 0005 by reference. Pinning them to one commit makes a stable contract rest on one draft revision of 0005, so a later change to 0005 §8.2 or §18.1 would silently disagree with v1. Open question 4 presents this only as an "advantage". Put the cost to the human too, and have v1 say which text wins.
- [x] **Other documents that will go stale are missed.** Criterion 6 names only chapter 9. Also affected:

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; no gating row passed.
- Unproven / needs manual run: anything flagged in §6.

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
- (empty is the common case)
- Tracker: add to #38 that it must settle review-file question 61 and replace every #343 list part whose reason is #38 by a test; else #344 stops.
- Tracker: link the review-file specification from #32 and #33 (asked by #197; no child can do it).
