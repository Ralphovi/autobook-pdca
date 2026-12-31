# Plan review — issue 197 / review-file-spec-stable

`v1.md` = `docs/design/specs/review-file/v1.md`; all `path:line` are on the target at `57a9443`.

- NEEDS-HUMAN — **Criterion 3 orders semantic changes that the Scope forbids.** It makes every undecided question "say plainly that v1 requires no answer and that an implementation may do either", while Scope says "out of scope: new review-file semantics". That sentence is itself a new permission for several of 37 to 51. Examples:
  - Question 37 (`v1.md:2835-2838`) is not an open choice. R7 already rules ("Only a description is cut: never a column, never a posting line", `v1.md:1379-1380`) and the renderer violates it (`review_file.py`, `_fitted`, which appends `…` even when `text` is empty). "May do either" would legalise a file that the parser refuses unchanged.
  - Questions 39 and 40 (`v1.md:2848-2859`) also describe `review-file` writing a file that `decide` refuses unchanged.
  - Question 50 (`v1.md:2896-2904`) already says "v1 requires neither answer", but it rests on a possible conflict with 0005 §12, which freezing would leave standing.

  The brief should sort these into "code bug, fix first", "needs its own issue" and "truly free", and say which ones stop Do.

- NEEDS-HUMAN — **Questions 44 to 49 cannot be closed as criterion 3 says.** The text says they "**must be answered before D3** ([#41][i41]) builds the document hint" (`v1.md:2832-2833`), and R12 states the hint with MUSTs (`v1.md:1728-1748`). After the freeze, answering them in this file is impossible. "An implementation may do either" fits a binary question, not "where `weak` stands", "how several tags are separated" or "how long the line may become". Open question 2 raises the document hint only as a risk of mistakes, not as six known gaps. The human needs an explicit choice: answer them first, take the hint out of v1, or accept a v2 for D3.

- NEEDS-HUMAN — **The #231 fix is not a dependency.** `v1.md:2838` says "[#231][i231] brings the renderer to it", and the behaviour it describes is still in the target (see the first finding). The brief never mentions #231, neither in `Depends on` nor in the ordering note. Either the prerequisites cover it, which the brief should state, or v1 is frozen with a renderer known not to conform.

- NEEDS-HUMAN — **The most important prerequisite is only prose, so nothing holds Do back for it.** The ordering note says "Do **not** start while the follow-ups of #302 for this file are open (rule L4, cases C195, C196 and C220)", and Open question 1 says that issue is not filed. `Depends on` cannot name it. Once #309 has a bundle and the listed ids are done, the declared dependencies are met and the old L4 can be frozen. Criterion 1 makes this worse: it closes 35, 36 and 52 "by pointing at the recovery specification", although `v1.md:2923-2924` says "L4 is revised with it, as G1 is". A pointer does not revise a rule. File the issue and add its id before the brief is accepted.

- NEEDS-HUMAN — **#309 does not resolve.** `dependency-state.json` has `"309": {"exists": false, "state": null}`; the other seven are only `PLANNED`. The brief admits this ("It has no bundle yet"), but the bundle cannot run as declared.

- NEEDS-HUMAN — **Criterion 4's list misses passing statements in normative text.** It names `v1.md:1718`, `:1880-1884`, `:2291`, `:2750`, `:2765`, `:2830` and questions 37 to 43 and 49. Not listed:
  - `v1.md:1411-1414`, R8, "**No version yet.** Until the version gate ([#46][i46]) exists … leaves the review's `version_tuple` … `NULL`". This is the most serious one: #46 will make it false in a frozen file.
  - `v1.md:922`, G1, "Until the recovery specification does, G1 goes by this".
  - `v1.md:1702-1703`, "As built, the command writes the method and the queue reason only".
  - `v1.md:1709`, "Today staging keeps the best candidate only".
  - `v1.md:1728-1732`, the hint "**reserved** until D3".
  - `v1.md:2541`, case C342, "as built, accepted too … not normative: it waits for *Open questions*, question 50".
  - `v1.md:2885` (question 47), `:2898-2904` (question 50), and *Left open* at `:2968`, `:2979` and `:2985`.

  The criterion's four search phrases do not match "until the version gate exists" or "Until the recovery specification does", so a check by those phrases passes while both remain. Extend the list, and say what the R8 paragraph becomes.

- NEEDS-HUMAN — **Criterion 7 is a large audit presented as one line of a "medium" docs change.** *Conformance* has 216 case rows. The two test files the code names for this specification, `tests/test_decide.py` and `tests/test_review_file.py`, cite only five of them by ID (C73, C76, C116, C129, C205), so nearly every mapping must be made by reading. The brief gives no rule for "covers": many rows hold several sub-cases (C332, C335, C342), and one test for one part would satisfy "the test that covers it". Require partial coverage to be named, and consider making the audit its own slice before the freeze.

- NEEDS-HUMAN — **Criterion 7 permits what the specification calls non-conforming.** `v1.md:1854` says "An implementation conforms when its tests cover **every case below**". The brief accepts uncovered cases with a reason (writer, `unverified`, hint). The target has more gaps than those three: chapter 5 says `decide` "refuses (exit 5) a file with a candidate line, so no `m` or `u`", and that G1's group rejection is not made (`05-building-block-view.md`, *What `decide` does not do yet*). If the prerequisites close these, the brief should say which one closes which, and make "R1 to R6 work end to end" a precondition. The issue's own reason for the freeze is "after the implementations have checked the contract".

- NEEDS-HUMAN — **Criterion 5 is not checked by the named gate.** `nox -s gate` uses `docs_links.py`, whose docstring says "anything with a scheme (`https:` …) … [is] skipped" and "`#fragment` anchors are not checked against headings"; `lint_docs.py:110` skips `http` links too. So turning the 14 links to 0005 into permanent links removes them from every automatic check, and a wrong commit or anchor would be frozen unseen. Criterion 8's extra "check of every link" names no command. State one, for example: resolve each permanent link with `git show <sha>:<path>` and compare its anchor with the headings there.

- NEEDS-HUMAN — **Criterion 5 also fixes meaning, not only links.** v1 takes many definitions from 0005 by reference. Pinning them to one commit makes a stable contract rest on one draft revision of 0005, so a later change to 0005 §8.2 or §18.1 would silently disagree with v1. Open question 4 presents this only as an "advantage". Put the cost to the human too, and have v1 say which text wins.

- NEEDS-HUMAN — **Other documents that will go stale are missed.** Criterion 6 names only chapter 9. Also affected:
  - `docs/design/README.md:23-24` says the review-file specification is "still a draft".
  - `05-building-block-view.md:1571-1573` says "its *Open questions* say so (37 to 43, 50)". Criteria 2 and 3 move or close those questions, but criterion 2 only repairs references "in the text" of v1.

**Attempted and not faulted:** the core defect matches the issue (draft status, "chosen for v1, to confirm" lists at `v1.md:2548`, `:2752`, `:2907`). The count of 14 links to 0005 is right. The handling of question 23 follows the comment of 2026-12-13, and 0005 §8.2 does contain the held-match rule used for question 31. The issue's wish to link #32 and #33 is raised rather than ignored.

<!-- pdca:leaf-complete -->
