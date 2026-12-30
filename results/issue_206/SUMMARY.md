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

Issue #206 clarifies which candidate lines accept `m` for a §7 FX confirmation in Autobook proposal 0005.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines candidate-only and row-wide eligibility, the replay exception, and a falsifiable wording check. The #208 prerequisite is present in the base (`brief.md:9`, `docs/design/proposals/draft/0005-beancount-ledger.md:1579`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, §7 required confirmation of the qualifying candidate while §8.2 and §12 left ordinary siblings open to a row-wide reading (`docs/design/proposals/draft/0005-beancount-ledger.md:1298`, `patch.diff:8`, `patch.diff:34`). |
| C3 Change | PASS | Both hunks fit the agreed scope. A new choice on an ineligible sibling aborts with exit 5, while replay and the #208 held-match exception still apply (`docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `docs/design/proposals/draft/0005-beancount-ledger.md:1581`, `docs/design/proposals/draft/0005-beancount-ledger.md:3075`). |
| C4 Verification (red→green) | PASS | Stash and restore reproduced red and green for the documentation criteria, local spelling and docs sessions passed, and the frozen full gate passed. The bundle pytest verifier exited 77 because the docs-only patch ships no test (`docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | The ambiguity came from conflating the candidate's postings with the row's proposed postings. The proposal now makes eligibility follow the grounds that apply, including the single-currency candidate case, while trade and multi-currency-source rows keep their row-wide choices (`docs/design/proposals/draft/0005-beancount-ledger.md:1313`, `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `docs/design/proposals/draft/0005-beancount-ledger.md:1565`). |
| T1 Structure | PASS | The detailed rule belongs with candidate selection in §8.2, and §12 points there so the two sections share one definition (`docs/design/proposals/draft/0005-beancount-ledger.md:1537`, `docs/design/proposals/draft/0005-beancount-ledger.md:3075`). |
| T2 Shape | PASS | The wording keeps one decision per row and retains the predicate and fingerprint checks. The threat-model gate found no security-relevant path touched (`docs/design/proposals/draft/0005-beancount-ledger.md:1569`, `docs/design/proposals/draft/0005-beancount-ledger.md:3077`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Only proposal prose changed, so the patch has no runtime behavior or test-environment changes to exercise (`patch.diff:1`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the recorded affected-path prior-art search is sufficient for sign-off — the brief records a search of open and closed PRs and identifies the last merged edit, while the supplied one-commit checkout cannot independently substantiate that history (`brief.md:29`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that an FX confirmation should allow only the qualifying candidate when the offer rests solely on that candidate — this is the boundary that prevents an unrelated same-amount sibling from becoming a choice while keeping row-wide review available on its own grounds (`docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `docs/design/proposals/draft/0005-beancount-ledger.md:1565`). |

The disposable target matched both blob IDs in the patch. I stashed the patch, read the base alongside §7, and ran seven wording checks covering both candidate grounds, the exit-5 rejection, replay, the row-wide exceptions, and the Status cross-reference. All seven assertions were red on the base and green after restoring the patch. The #208 held-match precondition passed in both states. The restored diff passed `git diff --check` and contained only the two expected hunks (`patch.diff:5`, `patch.diff:32`).

The whitespace-aware proposal search found 51 matches across 46 starting lines, including the wrapped §10.2 reference at `docs/design/proposals/draft/0005-beancount-ledger.md:1790`. That passage governs applying an already valid choice under §8.2. The other references agree with the new eligibility rule. The review-file specification already gives the same eligibility to individual candidates, and #197 tracks its open question 23 (`docs/design/specs/review-file/v1.md:325`, `docs/design/specs/review-file/v1.md:2519`).

Both named tools, `nox` and `typos`, ran locally. The local gate completed spelling, docs lint, the six docs-check tests, link checks, and the ADR index check. Package installs blocked local formatting, lint, types, test, and licence sessions. The frozen full-gate log records those sessions passing, including 3,196 passing tests and zero licence problems (`.review-gate/nox.log:6`, `.review-gate/nox.log:59`, `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:129`, `gate-logs/C4-ci.log:148`). The collection wrapper reported its docs-only scope skip, and the threat-model wrapper reported its path check.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversary review: issue 206 / fx-confirmation-per-candidate

**Result: I could not refute the fix.** I raise no NEEDS-HUMAN item. The two notes at the end are residual wording risks. Neither fails a success criterion, and neither is worth a rebuild on its own.

`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` in the patched tree.

## Evidence

- **Red to green, by text.** `grep -c 'only because'` on 0005 prints `0` at the pre-fix commit and `1` in the patched tree (`0005:1558`). This is a wording check, not a behavioural test. I therefore read the base paragraph too: no sentence there limits `m` to one candidate, so the red state is real.
- **C4-verify is unverifiable, as the brief predicts.** It exits 77 because the patch ships no test (`gate-logs/C4-verify.log`). This is neither a toolchain fault nor evidence against the fix.
- **C4-ci.** The frozen log shows all 8 nox sessions passing. I re-ran `docs_links.py`, `adr_index.py`, their unit tests and `typos` on 0005, and all passed. I did not re-run the full `nox -s gate`. A pass there says nothing about whether the rule is right.
- **Scope.** `git diff --numstat` lists 0005 only (18 added, 5 removed). The two hunks are in §8.2 (`0005:1552-1569`) and in §12's *Status* paragraph (`0005:3073-3076`). #208's "held" exception was already in the base, so the brief's precondition is met.

## Refutation attempts that failed

- **Two candidates that each have their own ground.** "That candidate's line alone" (`0005:1558-1559`) could seem to allow only one of them. The next rule limits only "candidates without such a ground" (`0005:1561-1563`), so both lines take `m`.
- **An ordinary candidate beside a two-currency one** (the defect itself; C104 in `docs/design/specs/review-file/v1.md:2278`). A new `m` on the ordinary line now aborts with exit 5 (`0005:1561-1563`), which matches the specification.
- **A single-currency candidate whose own postings the gate would hold back.** It is named as a ground at `0005:1553-1554` and `0005:1560-1561`, in line with §7 (`0005:1313-1322`). §7 also says "holds back" of such a case, which would open every line. The "means here" sentence (`0005:1568-1569`) prevents that reading in §8.2.
- **Two grounds on one row.** "Also where a candidate has a ground of its own" (`0005:1567-1568`) keeps every line open on a row the gate holds back, a trade-screen row and a multi-currency source line.
- **The same choice on a line that has since lost its ground** (C224, `v1.md:2332`). It is not treated as a new choice (`0005:1563-1565`), and the existing no-op or approval rule still applies (`0005:1580-1582`).
- **Contradiction elsewhere in 0005.** I searched for the brief's terms across line breaks and read the main hits, including `0005:1286-1292`, `0005:1788-1793`, `0005:3331-3335` and `0005:3686-3690`. None grants `m` on a sibling line of a candidate-ground row. "Whatever the candidate's currencies" (`0005:1792`) concerns approval of an `m` already accepted, not which lines accept one.
- **§12 restating the rule.** It only refers to §8.2 (`0005:3075`), as criterion 2 asks.

## Residual wording risks (notes only)

- `0005:1563-1565`: "The same choice seen again is not a new one, **on whichever line it stands**" could be read against `0005:1540-1541`, where `m` on a line shared by entries with the same fingerprint aborts. Concrete case: a chosen match is approved, an identical copy is added, and the user types `m` on the shared line. The held-match text ("no line can then carry the row's `m`", `0005:1589-1590`) settles it as an abort. The base text had the same tension, and the brief asks for this phrase.
- `0005:1565-1569`: "holds the row back" is defined as the gate's verdict on the row's proposed postings. It does not say whether that includes a row the gate **only queues** as a "possible FX leg", because its postings are a model's guess (§7, `0005:1293-1297`). Concrete case: C107 and C115 (`v1.md:2281`, `v1.md:2289`), where the specification accepts `m` on an ordinary candidate. The "verdict" wording supports that result but does not state it. The gap predates this patch and is outside the brief's criteria. #197, which closes the specification's open question 23, is a natural place to settle it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** none in code. The patch changes design prose only (proposal 0005 §8.2 and §12 *Status*). The rule it words governs one untrusted input, the review file as handed back (threat model, *Where untrusted input enters*, item 5), and which ledger entry an `m` can bind to. I reviewed the wording for that.

## Findings

No finding.

## What was checked

I checked by reading; nothing was executed. "0005" is `docs/design/proposals/draft/0005-beancount-ledger.md`.

- **The change narrows what is accepted.** `0005:1557-1564` limits `m` to the line of a candidate that has its own ground, and aborts (exit 5) on a new `m` on a sibling line. Read per row, the old text let a user bind a line to one of several ambiguous single-currency entries only because a multi-currency one stood beside them. Whoever causes such a coincidence (a counterparty's amount and date, or a plain accident), the new text closes that path.
- **The added ground opens no new path.** "The FX-leg gate would hold back the candidate's own postings" comes from §7, which already makes such a match a chosen match needing `m`. It is never matched automatically, and `m` opens that one line only.
- **"The same choice seen again" is not a bypass** (`0005:1564-1566`). It points to the paragraph's existing rules. The recorded identity must still resolve to exactly one unclaimed entry with the review fingerprint shown, at `decide`, at apply, in the read-back and in recovery. The one exception is the held match at `decide`, which this patch does not change. An entry edited or swapped after the review is still refused.
- **The rows that take `m` on every line are not widened.** These are trade-screen rows, multi-currency sources and rows the gate holds back, as before. `0005:1568-1570` ties "holds the row back" to the postings proposed for the row, so a candidate's own verdict cannot open its siblings. If an implementer read "proposed" too narrowly and left out a destination that currency validation discarded (§7 counts it), `m` would be refused, which is the safe direction.
- **§12 does not reopen the per-row reading.** `0005:3074-3076` defers to §8.2 for the FX confirmation.
- **The existing code already behaves this way.** `_check_m` in `src/autobook/pipeline/review_parser.py:778` accepts `m` under `fx_confirmation` only where the line's `fx_offered` is true, or for the same choice seen again. `_offer` in `src/autobook/pipeline/review_file.py:347` tests the row's own grounds before a candidate's. The patch leaves no built check looser or stricter than the design.
- **Test coverage.** A docs-only patch has no test to judge. The hostile case is already specified as C104 in `docs/design/specs/review-file/v1.md:2278`: `m` on a single-currency sibling gives exit 5.
- **Privacy, money and crash safety.** The patch adds no memo, IBAN, credential, fixture, amount handling or write path.

The gate evidence agrees: `C4-ci` passed, and `C4-verify` is unverifiable because the patch ships no test, which the brief expects. The specification's open question 23 still says 0005 can be read two ways. The brief tracks that at #197, so it is not raised here.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm the recorded affected-path prior-art search is sufficient for sign-off — the brief records a search of open and closed PRs and identifies the last merged edit, while the supplied one-commit checkout cannot independently substantiate that history (`brief.md:29`).
- [x] Validation — fitness-to-purpose — Confirm that an FX confirmation should allow only the qualifying candidate when the offer rests solely on that candidate — this is the boundary that prevents an unrelated same-amount sibling from becoming a choice while keeping row-wide review available on its own grounds (`docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `docs/design/proposals/draft/0005-beancount-ledger.md:1565`).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/proposals/draft/0005-beancount-ledger.md)
- [x] **A third ground is missing: the FX-leg gate would hold back the candidate's own postings, though the candidate moves one currency.** `0005:1314-1318` applies the gate to the matched entry's postings as well as the proposed ones, and says "if either would hold the row back, the match becomes a chosen match". `0005:1319-1325` covers "a EUR transfer into a multi-currency account the user booked by hand". `v1:122-129` makes this a **candidate's** ground, and `v1:586-592` and test C113 (`v1:2287`) allow `m` on that line alone. The brief has only two cases: "only because that candidate moves more than one currency" (that line only) and "the FX-leg gate holds the row back" (any line). Read with `0005:1316-1318`, a candidate-postings hold is "the gate holds the row back", so single-currency siblings become choosable. That contradicts C113/C104 and recreates the defect. Read the other way, the brief's second bullet makes `m` on the gate-caught candidate abort, against `0005:1322`. The issue's wording does not settle this case. The planner should decide it (the spec's reading is: that line only) and say that "the gate holds the row back" means the verdict on the row's **proposed** postings (`v1:130-136`; OQ 23 at `v1:2533-2538`). If the maintainer instead wants any line, `v1` then contradicts the amended 0005 in behaviour, not only in the "not what 0005 states" remark the Notes call expected.
- [x] **"An `m` on one of their lines aborts the parse (exit 5), like an `m` on any other row" is too absolute.** The same §8.2 paragraph says "The same choice seen again is a no-op on an applied row, or that row's approval on one not yet applied" (`0005:1564-1566`). `v1:141-142` and `v1:336-343` accept `m` on the line holding the row's recorded `chosen` match even when that line is not one §7 offers. Example: a match chosen on a single-currency line while the gate held the row, seen again after the gate stops holding it, while a multi-currency sibling exists. The brief's sentence would abort that `m`, contradicting §8.2 and the spec. Criterion 1, bullet 2, should except the same choice seen again, or be worded as limiting which lines can make a **new** choice.
- [x] **Criterion 4's search can miss the passages that decide the two points above.** The terms are `FX confirmation`, `chosen match` and `candidate line`. The gate-ground text at `0005:1314-1325` is about "the gate would hold either" and "FX-leg gate holds back". A line-based search also misses wrapped phrases such as "a §7 FX / confirmation" at `0005:1754-1755` (that one is found only through "chosen match" on the line before). Add `FX-leg gate` and `held back` / `hold the row back` to the search, and name `0005:1314-1325` and `0005:1564-1566` as passages the new text must agree with.
- [x] **Do cannot tell whether #208 is in its tree.** `dependency-state.json` shows 208 as `PLANNED`, and the brief's base `3e067b0` does not have its change. The brief says "this text goes into the paragraph as #208 leaves it" but never says what #208 leaves there, and Do reads only the brief. `v1:2578-2581` says #208 amends §8.2 and §18.1 to add a held-match exception at `decide`. Add a one-line summary of that exception and an observable precondition: if the paragraph does not yet carry it, stop and do not edit the pre-#208 text. This also matters for the second finding, which concerns the same "same choice seen again" sentences.
- [x] T5 Judgment — Confirm the reported search of the proposal’s path covers merged history and closed or rejected work — the brief records the path search and names `12dfb14`, but the disposable target has one synthetic commit and the bundle carries no query results to corroborate it. `brief.md:29`, `patch.diff:1`

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up for #197: 0005 §8.2 should say that a row the FX-leg gate only queues ("possible FX leg") counts as the row's own ground for `m` (spec C107, C115).
- Process: an expected C4-verify exit 77 on a docs-only patch triggered an auto-iterate that could not fix it, and plan-advisory findings already resolved in the brief came back as open §6 items.
