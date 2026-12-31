# Result — issue 197 / review-file-spec-stable

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The review-file specification is still `status: draft`, `stability: unstable`, although the renderer (#32) and the parser (#194) are built on it. It lists some 35 choices as "chosen for v1, to confirm" (`v1.md:2546`, `:2752`, `:2906`), and nobody has confirmed one. It also describes what the code did on the day it was written ("today", "as built"), which must not be frozen.
- Success criterion: In one change:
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
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Confirming the open choices, removing passing statements, and marking the specification stable. / out of scope: new review-file semantics. The issue says: "A change that is more than confirming a choice goes back to the spec as its own issue." Also out: the writer part (#129's children); any code or test; any edit to 0005; the links on the tracker (*Open questions*, 3).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — bundle has no patch.diff
- C4 test environment imports every test module (pytest --collect-only): pass — no patch.diff, nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no patch.diff, nothing to check
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: pass — ./scripts/pdca contribcheck
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #197 would resolve the review-file v1 contract’s remaining decisions, pin its references, and promote the specification from draft to stable.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Settle the recovery and open contract rulings before resuming the freeze — the target still contains the L4 stop phrase and unresolved parser and document-hint decisions (`docs/design/specs/review-file/v1.md:3246`, `docs/design/specs/review-file/v1.md:3161`, `brief.md:15`, `brief.md:56`). |
| C2 Reproduction (red pre-fix) | PASS | Reproduced the draft state directly on the target. Both stable-marker assertions failed, six decision headings still say “to confirm,” and 15 link definitions point into the movable draft proposal (`docs/design/specs/review-file/v1.md:4`, `docs/design/specs/review-file/v1.md:2930`, `docs/design/specs/review-file/v1.md:3479`). |
| C3 Change | FAIL | The zero-byte `patch.diff` leaves the requested stable contract undelivered. The specification and its index both still say draft (`docs/design/specs/review-file/v1.md:4`, `docs/design/specs/README.md:20`). |
| C4 Verification (red→green) | FAIL | The frozen full gate passed on the baseline, and the verifier exited 77 before seeing a candidate. The documentation criteria therefore have baseline evidence only (`gate-logs/C4-ci.log:177`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide how the review file must preserve the no-create rule for returned rejected rows before freezing — question 61 leaves approval able to recreate a line that the proposal says must stay uncreated (`docs/design/specs/review-file/v1.md:3430`, `docs/design/proposals/draft/0005-beancount-ledger.md:2928`). |
| T1 Structure | N/A | Assessing the organization of the decided questions and treatment of withdrawn numbers requires a candidate document (`brief.md:16`). |
| T2 Shape | N/A | The threat-model touch check skipped its inspection because the bundle was empty (`gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | The brief defines a documentation-only freeze and supplies no runtime change to exercise (`brief.md:42`, `brief.md:45`). |
| T4 Contribution | N/A | The contribution wrapper recorded exit 0 with an empty output body. The review bundle supplies no contribution artifacts for substantive review (`gate-logs/T4-contribution.log:7`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether the available prior-art record is sufficient for sign-off — merged history was checked by each of the five planned paths, and the brief’s recorded search leaves closed or rejected work unverified (`brief.md:31`, `brief.md:47`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to ratify v1 after the required conformance audit, with the permitted implementation gaps and pinned draft proposal — a later normative correction would require a new version (`brief.md:29`, `brief.md:32`, `brief.md:53`, `docs/design/adr/0004-proposal-and-spec-process.md:61`). |

- The clean target is `b78e296`. G1 is already withdrawn. The path history shows #321 and #322 changed the recovery specification, while review-file v1 still contains the exact question 52 stop phrase. C195 and C196 have case rows. C220 occurs twice in the conformance introduction and has no case row (`docs/design/specs/review-file/v1.md:926`, `docs/design/specs/review-file/v1.md:3246`, `docs/design/specs/review-file/v1.md:2828`, `docs/design/specs/review-file/v1.md:2233`).
- Independently ran the design linter, six docs-check tests, the relative-link and ADR-index scanners, `typos`, and baseline pytest collection. The link scanner found 270 relative links and zero broken links. The frozen full gate recorded 4,676 passing tests and 15 deselections. These checks exercised the baseline. An empty bundle supplied no post-fix state for a stash or a pin audit (`gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:163`, `gate-logs/C4-verify.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 197 / review-file-spec-stable (round 2)

`patch.diff` is **0 bytes**, so there is no fix to break. I attacked two things instead: whether the green gate rows prove anything, and whether an empty patch is justified. The rows prove nothing about this issue. I tried to show that Do should have delivered, and could not: at least three of the brief's own stop conditions hold on the target. Do not rebuild before the decisions below are made; I tagged nothing `[impl]`, because no iteration on this brief can fix them.

All `path:line` are at `$PDCA_TARGET`, HEAD `b78e296`. `v1.md` is `docs/design/specs/review-file/v1.md`. I read the evidence and the source; I did not re-run the gate.

## The evidence

- NEEDS-HUMAN [human] — **No success criterion is met, and the green rows must not be read as progress.** The file is still red on the brief's own falsifiers: `status: draft` and `stability: unstable` (`docs/design/specs/review-file/v1.md:4`, `:6`), the DRAFT banner (`:14`), and the "to confirm" lists (`:2930`, `:3133`, `:3229`, `:3259`, `:3307`, `:3407`). `C4-ci` passed on the unchanged base. `C4-testenv-collect` and `T2-threat-model` passed with "no patch.diff, nothing to check". `T4-contribution` exits 0 with no output, so it gives no evidence either. Accepting this bundle would close #197 with nothing done.
- NEEDS-HUMAN [human] — **The finding that triggered this round could not be fixed by a builder.** Round 1 was sent back because `C4-verify` exited 77. The brief says that exit is expected for a docs-only change, so a correct, complete patch would get it too. This time the reason is "bundle has no patch.diff" (`gate-logs/C4-verify.log`). Another automatic round would end the same way, because the blockers are in the target text (`docs/design/specs/review-file/v1.md:3246`) and in open rulings.

## Is the empty patch justified? Yes, on these grounds

- NEEDS-HUMAN [human] — **Stop condition of criterion 1 (questions 35, 36, 52) holds: rule L4 has not been revised.** The sentence that must be gone, "and L4 is revised with it", is still there (`docs/design/specs/review-file/v1.md:3246`). L4 still refuses `u` on every line once the own entry cannot be located (`:901-911`), and C195 and C196 still follow that (`:2828-2829`). The recovery specification says that this L4 predates it, refuses `u` on entries its R6 rules out, and "is to be revised" (`docs/design/specs/recovery/v1.md:2068-2070`). #309 (`891f22f`) is not that revision: it changed R5 and says the refusal of `u` stays as before. The issue asked for in *Open questions*, 1 has to be filed and added to `Depends on`. The G1 half of the check is satisfied: that sentence is gone.
- NEEDS-HUMAN [human] — **The same recovery note asks for a second rule change that the brief does not mention.** `v1.md` must also say that an `unverified` create is shown with its booked destination, and that this is R4's "stored destination" (`docs/design/specs/recovery/v1.md:2070-2074`). `v1.md` uses "stored destination" once (`docs/design/specs/review-file/v1.md:818`) and never says so. Concrete case: such a row, reviewed with another account shown, does not pass even though the user changed nothing. Freezing now would fix that gap in v1. It belongs in the L4 follow-up issue.
- NEEDS-HUMAN [human] — **Stop condition of criterion 3 holds: second-class questions have no ruling.** Still "not decided" are 38, 39 and 40 (`docs/design/specs/review-file/v1.md:3168-3188`), the document hint, 44 to 49, which "must be answered before D3" (`:3163`), and the order of `decide`'s checks (`:3461-3477`). By the text's own account, 39 and 40 let `review-file` write a file that the parser refuses unchanged.

## What the brief does not cover, so a rebuild on it would still go wrong

- NEEDS-HUMAN [human] — **Question 61 is new, undecided, and depends on an undeclared prerequisite.** It asks how the review file holds the bar on creating a line that `resolve --reject` rejected. As the rules stand, an `a` creates that line in C247's state, against 0005 §11.2 (`docs/design/specs/review-file/v1.md:3423-3446`). The text says #38 "has to settle this first" (`:3444-3446`), but #38 is not in `Depends on`, and the brief's question table has no row for 61. This is a double-booking path. It strengthens the case for keeping v1 a draft until #38 (*Open questions*, 2).
- NEEDS-HUMAN [human] — **Question 57 leaves double-booking gaps open "for a follow-up before #299", and #299 is already in the base.** Three gaps are listed, and the list is "not complete" (`docs/design/specs/review-file/v1.md:3332-3340`). In the first, C238's older review is saved after the confirm with `a` and a typed-over account, and `apply` can book the line beside the entry (`:3342-3352`). A test records that G3 does not reach a typed-over account (`tests/test_review_candidates.py:1584`). Closing the gaps is a rule change, so this slice may not do it; confirming the choice as it is would freeze them. The brief lists questions only up to 55, so 56 to 60 need the same sorting.

## Unwarranted if anyone claims it

- The target text is not ready to be confirmed "as built" either: #299 landed and `v1.md` was not updated. Question 58 says `decide` has G3 without its exception, refuses every file with a candidate line, and that the renderer does not write the offered-match comment (`docs/design/specs/review-file/v1.md:3377-3383`). The code has the exception (`src/autobook/pipeline/decide.py:311-333`, used at `:495`) and the comment (`src/autobook/pipeline/review_file.py:124`). This is work for the freeze itself under criterion 4, not a reason to rebuild now.

## Attempted and not refuted

- That Do stopped without cause: could not. The L4 check alone requires the stop, and the brief gives no permission for a partial freeze ("In one change").
- That a prerequisite named in `Depends on` is missing from the base: could not. An integration commit for each of the ten is in the history of `b78e296`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none**.

**No attacker-reachable input touched.** `patch.diff` is 0 bytes, so no line on a path from the threat model's *Where untrusted input enters* list (`.oss-scanner/threat_model.md:908`) changes.

**No security findings.** There is no change to rate on the threat model's scale (`.oss-scanner/threat_model.md:1350`).

What I checked:

- `patch.diff` is really empty, not merely missing from my inputs: `gate-logs/C4-verify.log` says "bundle has no patch.diff". The specification in the target is also unchanged: `docs/design/specs/review-file/v1.md:4` still says `status: draft`, and `:2930` still lists choices "to confirm".
- The T2 threat-model gate passed with "no patch.diff, nothing to check". That says nothing about the security of a later, non-empty patch.

For the next attempt (context, not a finding on this diff):

- Open question 38 (`docs/design/specs/review-file/v1.md:3168-3176`) is the security-relevant one to settle before the freeze. By its own text, a split part left as written can book to an account spelled with U+FFFD instead of the staged account, and the threat model says the opposite. The brief already requires a human ruling on it (*Open questions*, 6), so I do not raise it again as a finding.

I ran no reproducer, since there is no changed behaviour to exercise. This verdict covers the empty patch only, not the existing specification or code.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Settle the recovery and open contract rulings before resuming the freeze — the target still contains the L4 stop phrase and unresolved parser and document-hint decisions (`docs/design/specs/review-file/v1.md:3246`, `docs/design/specs/review-file/v1.md:3161`, `brief.md:15`, `brief.md:56`).
- [ ] C5 Causal adequacy — Decide how the review file must preserve the no-create rule for returned rejected rows before freezing — question 61 leaves approval able to recreate a line that the proposal says must stay uncreated (`docs/design/specs/review-file/v1.md:3430`, `docs/design/proposals/draft/0005-beancount-ledger.md:2928`).
- [ ] T5 Judgment — Decide whether the available prior-art record is sufficient for sign-off — merged history was checked by each of the five planned paths, and the brief’s recorded search leaves closed or rejected work unverified (`brief.md:31`, `brief.md:47`).
- [ ] Validation — fitness-to-purpose — Decide whether to ratify v1 after the required conformance audit, with the permitted implementation gaps and pinned draft proposal — a later normative correction would require a new version (`brief.md:29`, `brief.md:32`, `brief.md:53`, `docs/design/adr/0004-proposal-and-spec-process.md:61`).
- [ ] **No success criterion is met, and the green rows must not be read as progress.** The file is still red on the brief's own falsifiers: `status: draft` and `stability: unstable` (`docs/design/specs/review-file/v1.md:4`, `:6`), the DRAFT banner (`:14`), and the "to confirm" lists (`:2930`, `:3133`, `:3229`, `:3259`, `:3307`, `:3407`). `C4-ci` passed on the unchanged base. `C4-testenv-collect` and `T2-threat-model` passed with "no patch.diff, nothing to check". `T4-contribution` exits 0 with no output, so it gives no evidence either. Accepting this bundle would close #197 with nothing done.
- [ ] **The finding that triggered this round could not be fixed by a builder.** Round 1 was sent back because `C4-verify` exited 77. The brief says that exit is expected for a docs-only change, so a correct, complete patch would get it too. This time the reason is "bundle has no patch.diff" (`gate-logs/C4-verify.log`). Another automatic round would end the same way, because the blockers are in the target text (`docs/design/specs/review-file/v1.md:3246`) and in open rulings.
- [ ] **Stop condition of criterion 1 (questions 35, 36, 52) holds: rule L4 has not been revised.** The sentence that must be gone, "and L4 is revised with it", is still there (`docs/design/specs/review-file/v1.md:3246`). L4 still refuses `u` on every line once the own entry cannot be located (`:901-911`), and C195 and C196 still follow that (`:2828-2829`). The recovery specification says that this L4 predates it, refuses `u` on entries its R6 rules out, and "is to be revised" (`docs/design/specs/recovery/v1.md:2068-2070`). #309 (`891f22f`) is not that revision: it changed R5 and says the refusal of `u` stays as before. The issue asked for in *Open questions*, 1 has to be filed and added to `Depends on`. The G1 half of the check is satisfied: that sentence is gone.
- [ ] **The same recovery note asks for a second rule change that the brief does not mention.** `v1.md` must also say that an `unverified` create is shown with its booked destination, and that this is R4's "stored destination" (`docs/design/specs/recovery/v1.md:2070-2074`). `v1.md` uses "stored destination" once (`docs/design/specs/review-file/v1.md:818`) and never says so. Concrete case: such a row, reviewed with another account shown, does not pass even though the user changed nothing. Freezing now would fix that gap in v1. It belongs in the L4 follow-up issue.
- [ ] **Stop condition of criterion 3 holds: second-class questions have no ruling.** Still "not decided" are 38, 39 and 40 (`docs/design/specs/review-file/v1.md:3168-3188`), the document hint, 44 to 49, which "must be answered before D3" (`:3163`), and the order of `decide`'s checks (`:3461-3477`). By the text's own account, 39 and 40 let `review-file` write a file that the parser refuses unchanged.
- [ ] **Question 61 is new, undecided, and depends on an undeclared prerequisite.** It asks how the review file holds the bar on creating a line that `resolve --reject` rejected. As the rules stand, an `a` creates that line in C247's state, against 0005 §11.2 (`docs/design/specs/review-file/v1.md:3423-3446`). The text says #38 "has to settle this first" (`:3444-3446`), but #38 is not in `Depends on`, and the brief's question table has no row for 61. This is a double-booking path. It strengthens the case for keeping v1 a draft until #38 (*Open questions*, 2).
- [ ] **Question 57 leaves double-booking gaps open "for a follow-up before #299", and #299 is already in the base.** Three gaps are listed, and the list is "not complete" (`docs/design/specs/review-file/v1.md:3332-3340`). In the first, C238's older review is saved after the confirm with `a` and a typed-over account, and `apply` can book the line beside the entry (`:3342-3352`). A test records that G3 does not reach a typed-over account (`tests/test_review_candidates.py:1584`). Closing the gaps is a rule change, so this slice may not do it; confirming the choice as it is would freeze them. The brief lists questions only up to 55, so 56 to 60 need the same sorting.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — bundle has no patch.diff
- [ ] external dependency: the follow-up issue of #302 for review-file v1 (rule L4, cases C195 and C196) — not in the base, so the brief's do-first check in criterion 1 stops the slice; none of criteria 1 to 8 is met
- [ ] external dependency: rulings on review-file open questions 38, 39, 40, 44 to 49, 57 (its gaps), 61 and the order of `decide`'s checks — Do may not answer them (criterion 3, *Scope*), so the slice stops again after the L4 follow-up without them
- [ ] **Criterion 3 orders semantic changes that the Scope forbids.** It makes every undecided question "say plainly that v1 requires no answer and that an implementation may do either", while Scope says "out of scope: new review-file semantics". That sentence is itself a new permission for several of 37 to 51. Examples:
- [ ] **Questions 44 to 49 cannot be closed as criterion 3 says.** The text says they "**must be answered before D3** ([#41][i41]) builds the document hint" (`v1.md:2832-2833`), and R12 states the hint with MUSTs (`v1.md:1728-1748`). After the freeze, answering them in this file is impossible. "An implementation may do either" fits a binary question, not "where `weak` stands", "how several tags are separated" or "how long the line may become". Open question 2 raises the document hint only as a risk of mistakes, not as six known gaps. The human needs an explicit choice: answer them first, take the hint out of v1, or accept a v2 for D3.
- [ ] **The #231 fix is not a dependency.** `v1.md:2838` says "[#231][i231] brings the renderer to it", and the behaviour it describes is still in the target (see the first finding). The brief never mentions #231, neither in `Depends on` nor in the ordering note. Either the prerequisites cover it, which the brief should state, or v1 is frozen with a renderer known not to conform.
- [ ] **The most important prerequisite is only prose, so nothing holds Do back for it.** The ordering note says "Do **not** start while the follow-ups of #302 for this file are open (rule L4, cases C195, C196 and C220)", and Open question 1 says that issue is not filed. `Depends on` cannot name it. Once #309 has a bundle and the listed ids are done, the declared dependencies are met and the old L4 can be frozen. Criterion 1 makes this worse: it closes 35, 36 and 52 "by pointing at the recovery specification", although `v1.md:2923-2924` says "L4 is revised with it, as G1 is". A pointer does not revise a rule. File the issue and add its id before the brief is accepted.
- [ ] **#309 does not resolve.** `dependency-state.json` has `"309": {"exists": false, "state": null}`; the other seven are only `PLANNED`. The brief admits this ("It has no bundle yet"), but the bundle cannot run as declared.
- [ ] **Criterion 4's list misses passing statements in normative text.** It names `v1.md:1718`, `:1880-1884`, `:2291`, `:2750`, `:2765`, `:2830` and questions 37 to 43 and 49. Not listed:
- [ ] **Criterion 7 is a large audit presented as one line of a "medium" docs change.** *Conformance* has 216 case rows. The two test files the code names for this specification, `tests/test_decide.py` and `tests/test_review_file.py`, cite only five of them by ID (C73, C76, C116, C129, C205), so nearly every mapping must be made by reading. The brief gives no rule for "covers": many rows hold several sub-cases (C332, C335, C342), and one test for one part would satisfy "the test that covers it". Require partial coverage to be named, and consider making the audit its own slice before the freeze.
- [ ] **Criterion 7 permits what the specification calls non-conforming.** `v1.md:1854` says "An implementation conforms when its tests cover **every case below**". The brief accepts uncovered cases with a reason (writer, `unverified`, hint). The target has more gaps than those three: chapter 5 says `decide` "refuses (exit 5) a file with a candidate line, so no `m` or `u`", and that G1's group rejection is not made (`05-building-block-view.md`, *What `decide` does not do yet*). If the prerequisites close these, the brief should say which one closes which, and make "R1 to R6 work end to end" a precondition. The issue's own reason for the freeze is "after the implementations have checked the contract".
- [ ] **Criterion 5 is not checked by the named gate.** `nox -s gate` uses `docs_links.py`, whose docstring says "anything with a scheme (`https:` …) … [is] skipped" and "`#fragment` anchors are not checked against headings"; `lint_docs.py:110` skips `http` links too. So turning the 14 links to 0005 into permanent links removes them from every automatic check, and a wrong commit or anchor would be frozen unseen. Criterion 8's extra "check of every link" names no command. State one, for example: resolve each permanent link with `git show <sha>:<path>` and compare its anchor with the headings there.
- [ ] **Criterion 5 also fixes meaning, not only links.** v1 takes many definitions from 0005 by reference. Pinning them to one commit makes a stable contract rest on one draft revision of 0005, so a later change to 0005 §8.2 or §18.1 would silently disagree with v1. Open question 4 presents this only as an "advantage". Put the cost to the human too, and have v1 say which text wins.
- [ ] **Other documents that will go stale are missed.** Criterion 6 names only chapter 9. Also affected:
- [ ] C1 Spec — Settle questions 38–40, the document hint and `decide` check precedence before ratification — these rulings affect account identity, acceptance of unchanged files, privacy and exit status (`docs/design/specs/review-file/v1.md:3161`, `docs/design/specs/review-file/v1.md:3168`, `docs/design/specs/review-file/v1.md:3465`).
- [ ] C5 Causal adequacy — Assign the L4 revision to a prerequisite issue before the freeze — current L4 refuses `u` for entries recovery R6 rules out of the footprint, and question 52 still calls for that revision (`docs/design/specs/review-file/v1.md:902`, `docs/design/specs/review-file/v1.md:3239`, `docs/design/specs/recovery/v1.md:2068`).
- [ ] T5 Judgment — Decide whether the prior-art coverage is sufficient for the first freeze — local history found no earlier ratification, and closed or rejected tracker work could record rulings the frozen spec must preserve (`brief.md:47`, `docs/design/specs/README.md:18`).
- [ ] **Rule L4 still waits for a revision, so the specification cannot be frozen.** `docs/design/specs/review-file/v1.md:3246` still says "and L4 is revised with it", one of the two sentences on which criterion 1 makes Do stop. The other ("Until the recovery specification does, G1 goes by this") is gone. The recovery specification has since landed and says the same from its side: `docs/design/specs/recovery/v1.md:2068-2074` says L4 "refuses `u` on entries that R6 rules out" and "Its text is to be revised". It also asks for a change of R4: an `unverified` create is shown with its booked destination, and that is R4's "stored destination" (`recovery/v1.md:593-598`). `review-file/v1.md:818` uses the term without that definition. These are rule changes, which this slice may not make. File the follow-up issue (brief, *Open questions*, 1) and add it to `Depends on`. Another Do round before that would stop again.
- [ ] **The other rulings the brief wants before Do are not in the text either.** Questions 38, 39 and 40 end "is not decided" (`review-file/v1.md:3168-3188`), 44 to 49 "must be answered before D3" (`:3163`, `:3210-3225`), and the order of `decide`'s checks is open "until 0005 fixes an order" (`:3476`). In question 40 `review-file` writes a file that `decide` refuses unchanged, and so in question 39 for an account named `(split)`; a freeze would keep both. See the brief's *Open questions*, 5 and 6.
- [ ] **The brief does not cover questions 56, 57 and 59 to 61, and two of them need a ruling.** They were not in its list at Plan.
- [ ] There is no patch to review, and rebuilding on this base should not produce one. The brief (criterion 1) tells Do to stop if the old rule L4 text is still in the specification, and it is: `docs/design/specs/review-file/v1.md:3246` still says "L4 is revised with it". The document-hint questions 44 to 49 are also still marked "must be answered before D3" (`docs/design/specs/review-file/v1.md:3163`), and the brief wants a human ruling on them before Do starts. That probably explains the empty patch, but `build-notes.md` is withheld, so I can't confirm it. The human needs to supply the prerequisite issue and the rulings. No severity: this is a process state, not a security finding.
- [ ] external dependency: the follow-up issue of #302 for review-file v1 (rule L4, cases C195 and C196) — not written into the base, so the brief's Do-first check stops the slice; no criterion was carried out
- [ ] external dependency: rulings on review-file open questions 38, 39, 40, 44 to 49, 57 (gaps), 61 and the order of decide's checks — criterion 3 forbids Do to answer them, so the slice would stop again after the L4 follow-up

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh), T4-contribution (./scripts/pdca contribcheck).
- Unproven / needs manual run: C4-verify (unverifiable); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): - Do stopped correctly: the patch is empty because the spec still needs a rule change and rulings that Do may not make. Rebuilding on the same brief stops again. - File an issue for the revision of review-file v1 rule L4, cases C195 and C196 and question 52 to match recovery R6, and for the definition of R4's "stored destination" (an `unverified` create is shown with its booked destination). Add its ID to Depends on. - Get rulings on questions 38, 39, 40, 44 to 49, 57 (double-booking gaps), 61 and the order of `decide`'s checks, in that issue or a separate one, before Do. - Add #38 to Depends on: freeze only after the ledger writer has tested the contract and settled question 61. - Split the conformance audit (criterion 7) into its own slice, before the freeze. - Refresh the brief against the current text (line numbers, question list, counts), and sort questions 56 to 61. - Do not rebuild for C4-verify exit 77: it is expected for a docs-only change.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
