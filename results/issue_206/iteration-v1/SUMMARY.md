# Result — issue 206 / fx-confirmation-per-candidate

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Proposal 0005 can be read two ways on which candidate lines take an `m` when §7 offers a match. §7 speaks of the candidate ("**any** candidate with movements in more than one currency … the user confirms it with `m`", `0005:1299-1306`). §8.2 speaks of the row ("a row §7 offers a candidate as its match because the candidate moves more than one currency or the FX-leg gate holds the row back", `0005:1550-1554`), and so does §12's *Status* paragraph ("`m` on a candidate line under a row the trade screens queued, a §7 FX confirmation or any line of a multi-currency source account", `0005:3031-3036`). Read per row, a user could pick one of several ambiguous single-currency candidates, only because a multi-currency one stands beside them. 0005 forbids that choice everywhere else. The review-file specification reads it per candidate, but as its own decision (its open question 23), not as 0005's.
- Success criterion: In the patched tree, 0005 itself states the per-candidate reading:
  1. §8.2, in the paragraph that begins "This applies to a row the trade screens of §18.1 queued", says all of the following, right after the sentence that makes `m` the row's match decision:
     - where §7 offers a candidate **only because of the candidate itself**, `m` is accepted on that candidate's line alone. There are two such grounds: the candidate moves more than one currency, or the FX-leg gate would hold back the candidate's **own postings**, even where it moves a single currency (`0005:1313-1325`);
     - the row's other candidates keep the ordinary rules, so a **new** choice by `m` on one of their lines aborts the parse (exit 5), like an `m` on any other row. The same choice seen again stays what the paragraph already says it is (`0005:1564-1566`: a no-op on an applied row, or that row's approval), on whichever line it stands;
     - where the **FX-leg gate holds the row back**, `m` is accepted on any of the row's candidate lines. The text says that this means the gate's verdict on the postings **proposed for the row**, not on a candidate's.
  2. §12's *Status* paragraph says that on a §7 FX confirmation `m` is limited to the lines §8.2 names. It refers to §8.2 and does not state the rule a second time in full.
  3. `git diff --numstat` lists 0005 only, and every hunk is inside §8.2 or §12's *Status* paragraph.
  4. No other passage of 0005 contradicts the amended text. Do searches 0005 for `FX confirmation`, `chosen match`, `candidate line`, `FX-leg gate`, `held back`, `holds the row back` and `hold the row back`, and lists each hit in `build-notes.md` with "agrees" or the reason it was changed. The text is wrapped, so the search must also find a term split over two lines (`0005:1754-1755` has "a §7 FX / confirmation"). Two passages decide whether the new text is right and are quoted there: `0005:1313-1325` and `0005:1564-1566`.
  5. `nox -s gate` passes.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: the wording of §8.2 and §12 for `m` on a §7 FX confirmation, as decided in the issue on 2026-12-13. / out of scope: any change to what is allowed elsewhere (trade-screen rows and multi-currency source accounts keep `m` on every candidate line); `docs/design/specs/review-file/v1.md`, whose open question 23 is closed at #197 and which #211 edits in this batch; the held-match exception (#208); code.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/proposals/draft/0005-beancount-ledger.md)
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

Clarify which candidate lines accept `m` for §7 FX confirmations in proposal 0005 (issue #206).

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines when FX confirmation applies to one candidate or the whole row, how a repeated choice behaves, and which two passages may change. The target base already contains the required #208 exception. `brief.md:9`, `brief.md:21`, `docs/design/proposals/draft/0005-beancount-ledger.md:1579` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, §7 offered confirmation on a qualifying candidate while §8.2 and §12 described the decision at row level, leaving an ordinary sibling open to selection under that reading. The brief’s `only because` search had zero hits. `docs/design/proposals/draft/0005-beancount-ledger.md:1298`, `patch.diff:8`, `patch.diff:37` |
| C3 Change | PASS | The two hunks stay within §8.2 and §12 Status. The #208 held-match exception and its separate paragraph are intact, preserving the ability to keep an eligible held match at `decide`. `patch.diff:5`, `patch.diff:35`, `docs/design/proposals/draft/0005-beancount-ledger.md:1579` |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept the reproduced wording change as evidence for this docs-only fix — the bundle’s pytest verifier exits 77 because there is no patch test. The frozen full gate passed, and local spelling and docs checks passed. The local full rerun was limited by unavailable package installs. `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`, `.review-runtime/nox-gate.log:7`, `.review-runtime/nox-gate.log:84` |
| C5 Causal adequacy | PASS | The controlling wording now prevents an FX-qualified candidate from making an ordinary sibling selectable, including where the qualifying entry moves one currency and its own postings trigger the gate. The rule preserves repeated choices and independent row-wide grounds. `docs/design/proposals/draft/0005-beancount-ledger.md:1313`, `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `docs/design/proposals/draft/0005-beancount-ledger.md:1581` |
| T1 Structure | PASS | §8.2 is the source for candidate eligibility, and §12 points readers there from the status summary, keeping the rule in one place. `docs/design/proposals/draft/0005-beancount-ledger.md:1552`, `docs/design/proposals/draft/0005-beancount-ledger.md:3075` |
| T2 Shape | PASS | The proposal text has the same decision shape as the existing review-file specification. The only modified path is the draft proposal, consistent with the threat-model gate’s path check. `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `docs/design/specs/review-file/v1.md:125`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This is a draft-proposal clarification with no executable or test-environment changes. The collection gate reports that its trigger paths were untouched. `patch.diff:1`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `check-gates.json:105`, `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the reported search of the proposal’s path covers merged history and closed or rejected work — the brief records the path search and names `12dfb14`, but the disposable target has one synthetic commit and the bundle carries no query results to corroborate it. `brief.md:29`, `patch.diff:1` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm reviewers can identify the eligible line when an ordinary candidate sits beside an FX-qualified one, and can recognize when a gate result on the row’s proposed postings makes both lines eligible — a mistaken choice could link the bank line to the wrong ledger entry. `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `docs/design/proposals/draft/0005-beancount-ledger.md:1564` |

I restored the patch after inspecting the stashed base and verified that the diff matched the supplied patch byte-for-byte. The whitespace check passed. A whole-proposal search that permitted line wraps found the split §10.3 reference to FX confirmation. Its batch rule refers to chosen matches as defined in §8.2. I found no conflicting eligibility rule in the other hits and no runtime capability probe. The review-file specification’s explanatory open question remains assigned to #197. `docs/design/proposals/draft/0005-beancount-ledger.md:1788`, `docs/design/specs/review-file/v1.md:2519`, `brief.md:37`

I read §7, §8.2 and §12 against two ordinary exact candidates plus one FX-qualified candidate. A new `m` on an ordinary sibling exits 5 when only the candidate qualifies. This still holds if the qualifying candidate moves just one currency and its own postings would trigger the gate. When the gate instead holds back the row’s proposed postings, any eligible candidate line can take the row’s single `m`. Repeating a recorded choice keeps the existing approval or no-op outcome, subject to the existing match validation. `docs/design/proposals/draft/0005-beancount-ledger.md:1313`, `docs/design/proposals/draft/0005-beancount-ledger.md:1556`, `docs/design/proposals/draft/0005-beancount-ledger.md:1575`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 206 / fx-confirmation-per-candidate

**Result: attempted to refute the evidence, the wording and the scope; could not.** No finding needs a human or a rebuild. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` in the patched target; `v1.md` is `docs/design/specs/review-file/v1.md`.

## Attempts that failed to refute

- **Red to green.** There is no test, so C4-verify exits 77, as the brief expects. I re-ran the brief's measurement: `grep -c 'only because'` on 0005 gives `0` at the base and `1` in the patched tree. That only shows the phrase exists, so I checked criterion 1 by reading `0005:1553-1568`. All three parts are there, in the required place, after the sentence that makes `m` the match decision.
- **The original defect: an ordinary candidate chosen because a two-currency one stands beside it.** `0005:1557-1563` now aborts that `m` (exit 5). This is the result `v1.md:2278` (C104) requires.
- **A single-currency candidate whose own postings the gate would hold back, beside an ordinary sibling.** `0005:1558-1560` opens the first line only, which matches `v1.md:2287` (C113).
- **A model's guess that the gate only queues.** The ground is the row's proposed postings, so `0005:1564-1568` allows `m` on any candidate line, which matches `v1.md:2281` (C107).
- **A match already chosen on a line that is no longer offered.** The "same choice seen again" clause (`0005:1562-1564`) keeps it, which matches `v1.md:2332` (C224).
- **Contradictions elsewhere.** I searched 0005 for the brief's terms, including terms split over two lines, and read the hits. I also read `docs/design/architecture/05-building-block-view.md:1368-1371` and `docs/design/architecture/06-runtime-view.md:44`. None contradicts the new rule. `build-notes.md` is withheld from this leaf, so I could not check that it lists the hits, as criterion 4 asks.
- **Scope.** `git diff --numstat` lists 0005 only (20 added, 7 removed). The hunks are inside §8.2 and §12's *Status* paragraph, and §12 refers to §8.2 without repeating the rule (`0005:3074-3076`).
- **Gates.** `gate-logs/C4-ci.log` shows every session green. I re-ran `typos` on 0005 and `docs/tools/lint_docs.py`, and both pass. I did not re-run the full `nox -s gate`. A green gate says nothing about whether the wording is right.

## Residual wording notes (no action required)

- `0005:1562-1566`: "on whichever line it stands" and "take `m` on any of their candidate lines" do not repeat the exception at `0005:1540-1542`, where `m` on a line shared by identical entries aborts. Concrete case: an identical copy joins the entry of an `approved` chosen match, and the user types `m` on the shared line. Read alone, the new clause calls that the row's approval, but `0005:1540-1542` aborts it, and *A held match* says no line can carry that row's `m`. The specific prohibition governs and stands in the same subsection, so this is not a contradiction in outcome. The brief also asks for the phrase "on whichever line it stands".
- `0005:1567-1568` gives "holds the row back" a narrower meaning than §7 does. `0005:1315-1322` says "if **either** would hold the row back", and its example of a row the gate holds back is a transfer the user booked by hand, which §8.2 now treats as the candidate's ground. The word "Here" and the reference to §7 settle which meaning applies in §8.2. Aligning §7 is outside criterion 3, which limits the hunks to §8.2 and §12.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** none in code (docs only). It words the rule for one untrusted input, the review file as handed back (threat model, *Where untrusted input enters*, item 5): on which candidate lines an `m` is accepted.

**No finding.** No NEEDS-HUMAN item from this lens.

What I checked, with 0005 = `docs/design/proposals/draft/0005-beancount-ledger.md`:

- **Direction of the change: stricter, not looser.** On a row whose only ground is a candidate's own, `m` is accepted on that candidate's line alone (0005:1557-1560). A new `m` on a sibling line aborts with exit 5 (0005:1560-1564). The per-row reading, where an ambiguous single-currency sibling became choosable by standing beside a multi-currency one, is closed. That reading ran against "never guesses between candidates" (threat model, `match_existing`).
- **The "same choice seen again" exception opens no bypass.** It covers only a choice already recorded (0005:1561-1564). At `decide`, the identity, unclaimed and review-fingerprint conditions still apply (0005:1575-1580), with only the existing held-match exception.
- **The wide grant stays bounded.** `m` on any candidate line is kept for trade-screen rows, rows the gate holds back and multi-currency source accounts (0005:1564-1566). "Holds the row back" is tied to the row's proposed postings (0005:1567-1568). So a sibling cannot inherit the wide grant from a candidate's gate verdict. This fits §7, which runs the gate on both sets of postings (0005:1313-1325).
- **§12 does not reopen it.** The *Status* paragraph limits an FX confirmation to the lines §8.2 names (0005:3074-3077).
- **The built parser already agrees.** Under `fx_confirmation`, `_check_m` accepts `m` only where the record holds `fx_offered`, or on the held chosen line seen again (`src/autobook/pipeline/review_parser.py:776-783`). No code has to follow this text.
- **Counterparty text gains nothing.** The grounds come from posting currencies and the gate's verdict, not from a memo, payee or narration. The patch changes no write path, privacy boundary, money handling or claim rule, and adds no example data.

Abuse case for this rule: a row with a two-currency candidate and a single-currency sibling, with `m` on the sibling, must exit 5. The review-file specification already lists it as C104 (`docs/design/specs/review-file/v1.md:2278`), and C113 covers the single-currency entry the gate would hold back (`v1.md:2287`). The patch ships no test, which is right for a docs-only change, so C4-verify's "unverifiable" result is not a security concern. I reviewed by reading; I ran no reproducer.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Accept the reproduced wording change as evidence for this docs-only fix — the bundle’s pytest verifier exits 77 because there is no patch test. The frozen full gate passed, and local spelling and docs checks passed. The local full rerun was limited by unavailable package installs. `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`, `.review-runtime/nox-gate.log:7`, `.review-runtime/nox-gate.log:84`
- [ ] T5 Judgment — Confirm the reported search of the proposal’s path covers merged history and closed or rejected work — the brief records the path search and names `12dfb14`, but the disposable target has one synthetic commit and the bundle carries no query results to corroborate it. `brief.md:29`, `patch.diff:1`
- [ ] Validation — fitness-to-purpose — Confirm reviewers can identify the eligible line when an ordinary candidate sits beside an FX-qualified one, and can recognize when a gate result on the row’s proposed postings makes both lines eligible — a mistaken choice could link the bank line to the wrong ledger entry. `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `docs/design/proposals/draft/0005-beancount-ledger.md:1564`
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/proposals/draft/0005-beancount-ledger.md)
- [ ] **A third ground is missing: the FX-leg gate would hold back the candidate's own postings, though the candidate moves one currency.** `0005:1314-1318` applies the gate to the matched entry's postings as well as the proposed ones, and says "if either would hold the row back, the match becomes a chosen match". `0005:1319-1325` covers "a EUR transfer into a multi-currency account the user booked by hand". `v1:122-129` makes this a **candidate's** ground, and `v1:586-592` and test C113 (`v1:2287`) allow `m` on that line alone. The brief has only two cases: "only because that candidate moves more than one currency" (that line only) and "the FX-leg gate holds the row back" (any line). Read with `0005:1316-1318`, a candidate-postings hold is "the gate holds the row back", so single-currency siblings become choosable. That contradicts C113/C104 and recreates the defect. Read the other way, the brief's second bullet makes `m` on the gate-caught candidate abort, against `0005:1322`. The issue's wording does not settle this case. The planner should decide it (the spec's reading is: that line only) and say that "the gate holds the row back" means the verdict on the row's **proposed** postings (`v1:130-136`; OQ 23 at `v1:2533-2538`). If the maintainer instead wants any line, `v1` then contradicts the amended 0005 in behaviour, not only in the "not what 0005 states" remark the Notes call expected.
- [ ] **"An `m` on one of their lines aborts the parse (exit 5), like an `m` on any other row" is too absolute.** The same §8.2 paragraph says "The same choice seen again is a no-op on an applied row, or that row's approval on one not yet applied" (`0005:1564-1566`). `v1:141-142` and `v1:336-343` accept `m` on the line holding the row's recorded `chosen` match even when that line is not one §7 offers. Example: a match chosen on a single-currency line while the gate held the row, seen again after the gate stops holding it, while a multi-currency sibling exists. The brief's sentence would abort that `m`, contradicting §8.2 and the spec. Criterion 1, bullet 2, should except the same choice seen again, or be worded as limiting which lines can make a **new** choice.
- [ ] **Criterion 4's search can miss the passages that decide the two points above.** The terms are `FX confirmation`, `chosen match` and `candidate line`. The gate-ground text at `0005:1314-1325` is about "the gate would hold either" and "FX-leg gate holds back". A line-based search also misses wrapped phrases such as "a §7 FX / confirmation" at `0005:1754-1755` (that one is found only through "chosen match" on the line before). Add `FX-leg gate` and `held back` / `hold the row back` to the search, and name `0005:1314-1325` and `0005:1564-1566` as passages the new text must agree with.
- [ ] **Do cannot tell whether #208 is in its tree.** `dependency-state.json` shows 208 as `PLANNED`, and the brief's base `3e067b0` does not have its change. The brief says "this text goes into the paragraph as #208 leaves it" but never says what #208 leaves there, and Do reads only the brief. `v1:2578-2581` says #208 amends §8.2 and §18.1 to add a held-match exception at `decide`. Add a one-line summary of that exception and an observable precondition: if the paragraph does not yet carry it, stop and do not edit the pre-#208 text. This also matters for the second finding, which concerns the same "same choice seen again" sentences.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept the reproduced wording change as evidence for this docs-only fix — the bundle’s pytest verifier exits 77 because there is no patch test. The frozen full gate passed, and local spelling and docs checks passed. The local full rerun was limited by unavailable package installs. `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`, `.review-runtime/nox-gate.log:7`, `.review-runtime/nox-gate.log:84`. Deferred, not addressed here: 5 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
