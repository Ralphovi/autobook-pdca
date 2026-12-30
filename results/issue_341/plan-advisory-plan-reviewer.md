# Plan review: review-file-spec-open-rules

Code and document lines are read at `b78e296`, the tip the brief names. It is an object in `$PDCA_TARGET`; the checkout itself is at `57a9443` (`main`). `v1`, `rec` and `0005` are the brief's abbreviations.

## Findings, most serious first

- NEEDS-HUMAN — **Criterion 1 contradicts itself: it freezes L4 text that the revision makes false.** The brief says "What L4 says of … lines the judgement in force covers, does not change." `v1:917-921` says that where another file has ended the judgement, "the `u` would be a new judgement: the file exits 5 … (C195)". That exit 5 exists only because L4 now refuses *every* uncovered line.
  - C195 shows it with the create `7d9f1b` and `u` on Z's line ("U6 again: exit 5 (L4)", `v1:2828`). If Z stands in a file unchanged since step 1, the new file rule rules Z out, and U6 is accepted as a new judgement.
  - R5 cites the same behaviour, "unless another file has decided or judged an `unverified` row since (L4; C195, C212)" (`v1:1449-1451`).
  - Revise the brief to allow L4's covered-lines paragraph and that R5 sentence to change. Also require C195 to keep a branch where the ended judgement still gives exit 5, for example with Z in a changed file.

- NEEDS-HUMAN — **Criterion 5's list of stale "not built" text is incomplete.** It names `v1:1084-1085`, `v1:2080` and question 58. These say the same outdated thing and are not named:
  - `v1`, R12: "As built, the command writes the method and the queue reason only (question 41)" (`v1:2064-2065`), and question 41 itself (`v1:3189`). At the tip, `review_pending` calls `_with_entries` (`review_file.py:1417`) and `_comments` writes the offered match, the FX gate and other comments about entries. The architecture agrees (`05:1939`, "What the comments say of an entry").
  - Question 49: "Today `review-file` reads staging only". `05` now says "**The ledger is loaded**". Withdrawing 49 removes the sentence there, but question 58 repeats it and cites "(question 49)" (`v1:3387`), which would then point to a withdrawn number.
  - Question 41 is in neither the criterion nor the out-of-scope list, so Do cannot tell whether it may touch it. Name it, or make the criterion a search for every "as built" claim that #299 changed.

- NEEDS-HUMAN — **Criteria 1, 2 and 4 add rules the code does not follow, and the brief asks for no "as built" note.** `05:2016` promises that where the code differs from `v1`, "its *Open questions* say so (38 to 43, 58)". After this change that is false for:
  - **Stored destination:** `_from_staging` shows `pending.proposed_account` (`review_file.py:1128`) for every row, with staging's gate results. It has no branch for a booked destination.
  - **L4:** `decide` refuses every `u` ("`u` cannot be recorded yet", `decide.py:1013`).
  - **Order:** the writer lock and the journal refusal (#38) and the version gate (#46) are not built. The `deferred: #46` marker stands *before* the parse (`decide.py:1005`), while criterion 4 puts the gate after it.
  - Require a note in *Open questions* for each, with the issue that builds it. Criterion 7 covers only what `05` already describes.

- NEEDS-HUMAN — **Criterion 4 does not settle the order it claims to fix.**
  - It puts "current-review refusals" inside the parse and "the version gate" after it. `0005` §10.3 counts a review "whose review's tuple is no longer the validated one" among the current-review refusals, and `v1:1660-1662` has the version gate treat a review without a tuple as stale. The brief must say which step owns the tuple comparison. The exit code of a file with a stale tuple and a parse error (3 or 5) depends on it.
  - Loading the ledger and opening the store (exit 2) have no place in the list, although R13 step 5 needs the ledger's accounts. As built, the ledger loads before the second check of the file (`cli.py`, `_decide_handed`).
  - One case with "two of these checks" pins one pair of seven steps. Ask at least for the pairs that this ruling newly decides: journal against second check, and parse against version gate. Mark them pending on #38 and #46.

- NEEDS-HUMAN — **Withdrawing questions 44 to 49 can lose a known hazard, and leaves R12 against 0002.**
  - Question 48 is not about form only: a hint line over 8192 bytes "makes `review-file` refuse the whole review, so one such document would block the review of every pending row". The brief hands it to "a document that comes with D3", which does not exist, and names no place that keeps the point until then. Keep it as a constraint in R12, or record it on #41.
  - `0002` §7 still gives an example line and says a weak match is "marked `weak`", and R12 says "The hint has the form 0002 §7 gives it". The brief frees the form and bars edits to 0002. It should say that R12 departs from 0002 §7 here, or two documents will disagree, which is the very invariant the brief wants to restore.

- NEEDS-HUMAN — **The success check is weak for half of the criteria.** The red state is three phrases in `v1`. Deleting the phrases turns the search green, and they touch criteria 1, 3 and 5 only. Criteria 2, 4, 6 and 7 have no red state, C4-verify is expected to be UNVERIFIABLE, and `nox -s gate` does not judge what the rules mean. Give the reviewer a check per criterion, for example the expected outcome of each part of C195 and C196, and the text or case ID that must exist afterwards.
  - For criterion 2, the third part of the new case (another account typed over exits 5) is already C175. The new content is the first two parts: the booked account is shown, and `a` on it is the reapproval (compare RA3 in `rec`).

- NEEDS-HUMAN — **This is several decisions in one change, not "one logical fix".** Criterion 1 with 2 and 6 aligns `v1` with `rec` R5 and R6. Criterion 3 withdraws six questions about paperless. Criterion 4 makes a new normative choice on `decide`. Criterion 5 updates build status. Only the first group follows from the stated invariant ("Two specifications that describe one row say the same of it"). The brief says the split was accepted, so the human may keep it, but the Scope line should call it four topics, so that sign-off judges each.

- NEEDS-HUMAN — **The stated urgency does not hold today.** The goal says "a stable specification cannot be edited again", and the invariant cites ADR-0004 for it. `v1` is `status: draft`, `stability: unstable`, and its own text says "While v1 is a draft it may change in place". The brief also puts `status` and `stability` out of scope. The inconsistencies are real, but the reason should read "before `v1` is made stable", with the step that does so named.

- NEEDS-HUMAN — **The tracker record is missing from this review's inputs.** There is no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. So these could not be checked against the thread: that the maintainer decided the free hint form and `apply`'s order ("Rulings this brief carries"), that "Two attempts at #197 stopped on this" and why, and whether a comment sets another constraint. Criteria 3 and 4 rest on those rulings alone. Link or quote them in the brief.

## Attacked and not faulted

- **L4 against R6, and the missing "stored destination" rule:** both defects are real (`v1:894-921`, `rec:2068-2074`, `rec:590-602`).
- **C195 and C196 coming out differently:** correct. The file rule is "a create only" in `rec` R6, `7d9f1b` is a create and `9a0b1c` a match.
- **The sequence in criterion 4:** apart from the gaps above, it matches `0005` §10.3 and §12 (the second check comes after journal recovery).
- **Base and dependencies:** all ten ids exist and are `COMPLETE` in `dependency-state.json`. `main` does not have `rec` yet, but the tip does, and the brief's ordering note tells Do to stop if it is missing.

<!-- pdca:leaf-complete -->
