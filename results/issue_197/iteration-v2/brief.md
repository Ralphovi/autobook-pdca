# Brief — issue 197 / review-file-spec-stable

> Plan artifact. Do reads only this file. Line numbers are on `origin/main` at `57a9443`; the
> prerequisites will have moved most of them, and the quoted text is the anchor. `v1.md`
> means `docs/design/specs/review-file/v1.md`, `0005` means
> `docs/design/proposals/draft/0005-beancount-ledger.md`. **A stable specification cannot be
> edited again** (`.github/workflows/docs-immutability.yml`), so this comes last, and what is
> wrong afterwards needs a v2.

- **Slug:** review-file-spec-stable
- **Defect:** The review-file specification is still `status: draft`, `stability: unstable`, although the renderer (#32) and the parser (#194) are built on it. It lists some 35 choices as "chosen for v1, to confirm" (`v1.md:2546`, `:2752`, `:2906`), and nobody has confirmed one. It also describes what the code did on the day it was written ("today", "as built"), which must not be frozen.
- **Success criterion:** In one change:
  1. **Every choice is confirmed or changed.** No item stands under "to confirm". At Plan these are questions 1 to 23, 27, 29, 31 to 36 and 52 to 54; the prerequisites change the list. `build-notes.md` has one line for each: confirmed or changed, the `path:line` of the code or the test that does it, and the 0005 sentence it agrees with. Where code and specification differ and the choice only has to follow the code, the text changes. Where more than that is needed, Do stops and reports the question (*Scope*).
     - 23 (`m` on a §7 FX confirmation is per candidate) and 31 (a held match at `decide`) close by pointing at 0005 §8.2, which says both since #206 and #208. They are no longer v1's own decisions.
     - 35, 36 and 52 close only because the rule itself has been revised, never by a pointer alone. **Do first checks** that `v1.md` no longer contains "Until the recovery specification does, G1 goes by this" (`:922`) nor "L4 is revised with it" (`:2924`), and that rule L4 and the cases C195, C196 and C220 are the ones that #302's follow-up issue wrote (*Open questions*, 1). If one of these is not so, Do stops and reports it.
  2. **Confirmed choices stay readable.** They keep their numbers under a heading that says they are decided, and every reference "(*Open questions*, question N)" in the text names the right heading. Withdrawn numbers stay withdrawn.
  3. **What v1 leaves open is sorted, and only a free question is left open for good.** "An implementation may do either" is a permission, so it is new semantics wherever v1 or 0005 already has a rule. Do writes it only for the last class, and stops for any question of the second class that is still in the text without an answer:

     | Class | Questions at Plan | What this slice does |
     |---|---|---|
     | The rule stands, the code does not follow it | 37 ([#231]: R7 cuts only a description), 41 (R12's comments), 43 (0005 §8.1 has `(none)` there) | The question goes, the rule stays. The gap is recorded in ch.5, where it lists what the code does differently |
     | Needs a ruling of its own first | 38 (the threat model says the opposite), 39 and 40 (`review-file` writes a file that `decide` refuses unchanged), 50 ([#230]; 0005 §12 on an "FX-gated row"), 44 to 49 (the document hint), *Left open*: the order of `decide`'s checks where 0005 fixes none | Nothing but the closing text, once the ruling is in `v1.md` or the human has given it (*Open questions*, 5 and 6) |
     | Truly free | 42 ("a parser that refuses such a line conforms as well"), 51 ("no case's outcome turns on it"), the two fingerprints with one 12-digit prefix | Says that v1 requires no answer and that an implementation may do either |

     55 goes with G1 (#303). None promises a follow-up to v1.
  4. **Nothing in the text is only true today.** "as built", "today", "a follow-up" and "until then" are gone or no longer describe a passing state. The search is `grep -niE "as built|today|follow-up|until|not yet|D3|reserved"`; `build-notes.md` lists every hit with what became of it, since many are lasting rules ("until the user …"). Passing at Plan: `v1.md:922`, `:1411-1414`, `:1702-1703`, `:1709`, `:1718-1720`, `:1728-1732`, `:1874`, `:1880-1884`, `:2291`, `:2541` (C342), `:2750`, `:2765`, `:2830-2833`, `:2885` and `:2894` (questions 47 and 49), `:2898-2904`, `:2924`, `:2968`, `:2979`, `:2985`, and questions 37 to 43.
     - **R8, "No version yet"** (`:1411-1414`) would become false with #46. It becomes a rule that holds before and after: the header carries the ID of the review and nothing else, a review record may have a `NULL` `version_tuple`, and the version gate MUST treat such a review as stale.
  5. **The links outlive the freeze.** The file has 14 link definitions into `proposals/draft/0005-…`. When 0005 is accepted, ADR-0004 moves it to `accepted/`, every one of them breaks, and a frozen file cannot be repaired. So each link to a document that may still move or change (0005, 0002, `AGENTS.md`, the architecture chapters) is a permanent link to the commit this change is based on. Links to ADRs and to other files of the specification may stay relative.
     - **Which text wins.** Pinning also fixes the meaning. So *Versioning and compatibility* says: a definition v1 takes from 0005 is the one at the pinned commit, and a later change of 0005 changes v1 only through a new version of v1.
     - **The check is its own.** `docs_links.py` and `lint_docs.py` skip every link with a scheme, so the gate sees none of these. For each permanent link `git -C <checkout> show <sha>:<path>` must succeed, and its anchor must be a heading of that version, by GitHub's rule for anchors. `build-notes.md` holds the command and its output, one line per link.
  6. **The marks of stability:** `status: stable` and `stability: stable` in the front matter; the banner (`v1.md:14`) no longer says DRAFT; *Versioning and compatibility* (`v1.md:1840`) no longer speaks of a draft; `docs/design/specs/README.md` lists it as `stable`. Other documents that call it a draft are changed too; at Plan that is chapter 9 (`docs/design/architecture/09-build-order-and-roadmap.md:48`, "The review-file specification is still a draft"), `docs/design/README.md:23-24` ("still a draft"), and ch.5 (`05-building-block-view.md:1571-1573`), which names v1's open questions "37 to 43, 50" and has to follow criterion 3.
  7. **The cases match the code.** `build-notes.md` has one line for every case ID of *Conformance* (216 rows at Plan; the tests cite six IDs of that form, so the rest is reading). It gives the test for **each part** of the case, or marks the part "not covered" with the reason. A test of one part does not cover the row. A case that a test contradicts stops the change.
     - "An implementation conforms when its tests cover every case below" (`v1.md:1854`) stays. An uncovered part therefore means that Autobook does not conform **yet**, not that the case is wrong. Allowed reasons: the writer (#38), `unverified` rows (#38), the judgement `u` and the rows of #127 and #128 (left out of #299), and the document hint (#41). Any other gap stops the change.
     - Today `decide` refuses a file with a decision on a candidate line and does not apply G1 (ch.5, *What `decide` does not do yet*). #299 closes the first for `a` and `m`; #303 withdraws G1. Do checks both in the base.
  8. `nox -s gate` passes, and a check of every link and link reference in `v1.md` finds none broken: the relative ones and the references by the gate, the permanent ones by criterion 5, and the anchors within `v1.md` by comparing them with its headings, which the gate does not do.
- **Falsifiability:** Red on the base: `grep -c "to confirm" docs/design/specs/review-file/v1.md` finds the lists, the front matter says `status: draft`, and `grep -c "proposals/draft/0005" docs/design/specs/review-file/v1.md` prints 14. Criterion 7 is falsifiable by any case ID that is missing from the list. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. That is expected.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 230, 231, 292, 293, 294, 299, 303, 309, 321, 322
- **Ordering note:** The issue names the first six as open prerequisites; the others it names are closed. #309 is added: it corrects rule R5 of this specification, and PR #306 lists it as a gap to close before the specification is made stable. #230 and #231 are added for questions 50 and 37 (criterion 3). None of the three has a bundle yet, so this one is held until they have; that is intended. #302 was split on 2026-12-26 into #321 and #322, which stand for it here. Do **not** start while the follow-ups of #302 for this file are open (rule L4, cases C195, C196 and C220): they change rules, so they need an issue of their own first. Its ID then goes into `Depends on`. Until it is there, the check in criterion 1 stops Do (*Open questions*, 1).
- **Surfaces:** data
- **Difficulty:** high
- **Scope:** Confirming the open choices, removing passing statements, and marking the specification stable. / out of scope: new review-file semantics. The issue says: "A change that is more than confirming a choice goes back to the spec as its own issue." Also out: the writer part (#129's children); any code or test; any edit to 0005; the links on the tracker (*Open questions*, 3).
- **Repro instruction:** Read `v1.md:1-17` and `v1.md:2546-2985`.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 8 and `nox -s gate`)
- **Citations expected:** for each confirmed choice, `path:line` in `src/autobook/pipeline/review_file.py`, `review_parser.py`, `decide.py` or their tests; for each changed one, the 0005 passage too. ADR-0004 (`docs/design/adr/0004-proposal-and-spec-process.md:54-65`) for the marks of stability.
- **Prior-art check (triage cycles):** Searched by path. No specification of this repository is stable yet, so there is no example to mirror. The issue's comment of 2026-12-13 settles question 23. No open pull request.
- **Disposition hint:** new-feature

## Open questions

1. **NEEDS-HUMAN before Do starts: file the issue for #302's follow-ups in this file, and add its ID to `Depends on`.** The recovery specification answers what L4 and the footprints wait for, but it may not edit `v1.md`, and this slice may not change rules. Without that issue the old rules would be frozen.
2. **NEEDS-HUMAN: is it time to freeze?** Three parts of v1 have never met code: the rows of #127 and #128 with the judgement `u` (left out of #299), the `unverified` rows (#38), and the document hint (#41). A mistake there would need a v2. The issue does not ask to wait for them. The alternative is to keep v1 a draft until #38 has landed.
3. **For the human, on the tracker:** the issue also wants #32, #33 and #194 to link the specification. #194 does. #32 and #33 do not (checked 2026-12-26). That is an edit of two closed issues, which Do cannot make.
4. **NEEDS-HUMAN: permanent links (criterion 5).** The other way is to wait until 0005 is accepted (#100) and keep relative links. Permanent links have a second advantage: v1 rests on 0005 for many definitions, and 0005 may still change as long as it is a draft. That has a cost too: once pinned, v1 rests on one draft revision, and a later change of 0005 §8.2 or §18.1 disagrees with v1 without anyone being told. Criterion 5 says which text wins, so the disagreement is at least decided.
5. **NEEDS-HUMAN before Do starts: the document hint (questions 44 to 49).** `v1.md:2832-2833` says they "must be answered before D3", and after the freeze they cannot be answered in this file. The choices:
   - **Recommended:** v1 leaves the hint's form free, as it does the wording of other comments. R12 keeps where the line stands, what it MUST NOT show and the privacy rules, and the form comes with D3 in a document of its own. The parser reads nothing from a comment, so no file depends on it.
   - Answer all six now, without code to check them against.
   - Freeze R12 as it is and accept a v2 for D3.

   The first two change R12, so by the issue's own rule they need an issue first.
6. **NEEDS-HUMAN before Do starts: questions 38, 39 and 40 and the order of `decide`'s checks** need a ruling each (criterion 3). 39 and 40 let `review-file` write a file that `decide` refuses unchanged; the natural answer is that `review-file` refuses such a row.
7. **For the human: the audit of criterion 7 as a slice of its own?** It is most of the work, it changes no document, and it can find a wrong case while v1 can still be edited. Done before the freeze, it would make this slice small. This pass may create no bundle.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts. Merging freezes the contract, so it is NEEDS-HUMAN.

Plan-review response: all eleven findings were taken up. 1 and 3: criterion 3 sorts the questions, and #230 and #231 are declared. 2: *Open questions*, 5. 4: the issue has to be filed by the human; until then criterion 1 makes Do stop on the old text of G1 and L4. 5: **stands**; #309 is declared on purpose, so that the bundle is held. 6: criterion 4 has the longer list, a wider search and the new text for R8. 7 and 8: criterion 7 and *Open questions*, 7. 9 and 10: criterion 5 and *Open questions*, 4. 11: criterion 6.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Require a candidate that satisfies the documentation criteria before sign-off — the verifier exited 77 before seeing a patch, so the baseline gate pass cannot establish the red-to-green transition (`gate-logs/C4-verify.log:7`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:177`).. Deferred, not addressed here: 20 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: - Do stopped correctly: the patch is empty because the spec still needs a rule change and rulings that Do may not make. Rebuilding on the same brief stops again. - File an issue for the revision of review-file v1 rule L4, cases C195 and C196 and question 52 to match recovery R6, and for the definition of R4's "stored destination" (an `unverified` create is shown with its booked destination). Add its ID to Depends on. - Get rulings on questions 38, 39, 40, 44 to 49, 57 (double-booking gaps), 61 and the order of `decide`'s checks, in that issue or a separate one, before Do. - Add #38 to Depends on: freeze only after the ledger writer has tested the contract and settled question 61. - Split the conformance audit (criterion 7) into its own slice, before the freeze. - Refresh the brief against the current text (line numbers, question list, counts), and sort questions 56 to 61. - Do not rebuild for C4-verify exit 77: it is expected for a docs-only change.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  - Do stopped correctly: the patch is empty because the spec still needs a rule change and rulings that Do may not make. Rebuilding on the same brief stops again.
  - File an issue for the revision of review-file v1 rule L4, cases C195 and C196 and question 52 to match recovery R6, and for the definition of R4's "stored destination" (an `unverified` create is shown with its booked destination). Add its ID to Depends on.
  - Get rulings on questions 38, 39, 40, 44 to 49, 57 (double-booking gaps), 61 and the order of `decide`'s checks, in that issue or a separate one, before Do.
  - Add #38 to Depends on: freeze only after the ledger writer has tested the contract and settled question 61.
  - Split the conformance audit (criterion 7) into its own slice, before the freeze.
  - Refresh the brief against the current text (line numbers, question list, counts), and sort questions 56 to 61.
  - Do not rebuild for C4-verify exit 77: it is expected for a docs-only change.
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
