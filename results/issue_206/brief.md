# Brief — issue 206 / fx-confirmation-per-candidate

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file.
> `0005` means `docs/design/proposals/draft/0005-beancount-ledger.md` on `origin/main` at
> `3e067b0`. The quoted text is the anchor where a line number has moved.

- **Slug:** fx-confirmation-per-candidate
- **Defect:** Proposal 0005 can be read two ways on which candidate lines take an `m` when §7 offers a match. §7 speaks of the candidate ("**any** candidate with movements in more than one currency … the user confirms it with `m`", `0005:1299-1306`). §8.2 speaks of the row ("a row §7 offers a candidate as its match because the candidate moves more than one currency or the FX-leg gate holds the row back", `0005:1550-1554`), and so does §12's *Status* paragraph ("`m` on a candidate line under a row the trade screens queued, a §7 FX confirmation or any line of a multi-currency source account", `0005:3031-3036`). Read per row, a user could pick one of several ambiguous single-currency candidates, only because a multi-currency one stands beside them. 0005 forbids that choice everywhere else. The review-file specification reads it per candidate, but as its own decision (its open question 23), not as 0005's.
- **Success criterion:** In the patched tree, 0005 itself states the per-candidate reading:
  1. §8.2, in the paragraph that begins "This applies to a row the trade screens of §18.1 queued", says all of the following, right after the sentence that makes `m` the row's match decision:
     - where §7 offers a candidate **only because of the candidate itself**, `m` is accepted on that candidate's line alone. There are two such grounds: the candidate moves more than one currency, or the FX-leg gate would hold back the candidate's **own postings**, even where it moves a single currency (`0005:1313-1325`);
     - the row's other candidates keep the ordinary rules, so a **new** choice by `m` on one of their lines aborts the parse (exit 5), like an `m` on any other row. The same choice seen again stays what the paragraph already says it is (`0005:1564-1566`: a no-op on an applied row, or that row's approval), on whichever line it stands;
     - where the **FX-leg gate holds the row back**, `m` is accepted on any of the row's candidate lines. The text says that this means the gate's verdict on the postings **proposed for the row**, not on a candidate's.
  2. §12's *Status* paragraph says that on a §7 FX confirmation `m` is limited to the lines §8.2 names. It refers to §8.2 and does not state the rule a second time in full.
  3. `git diff --numstat` lists 0005 only, and every hunk is inside §8.2 or §12's *Status* paragraph.
  4. No other passage of 0005 contradicts the amended text. Do searches 0005 for `FX confirmation`, `chosen match`, `candidate line`, `FX-leg gate`, `held back`, `holds the row back` and `hold the row back`, and lists each hit in `build-notes.md` with "agrees" or the reason it was changed. The text is wrapped, so the search must also find a term split over two lines (`0005:1754-1755` has "a §7 FX / confirmation"). Two passages decide whether the new text is right and are quoted there: `0005:1313-1325` and `0005:1564-1566`.
  5. `nox -s gate` passes.
- **Falsifiability:** Red on the base: within §8.2 and §12 no sentence limits `m` to one candidate of a §7 FX confirmation. Measured at Plan, `grep -c 'only because' docs/design/proposals/draft/0005-beancount-ledger.md` prints `0`. If Do uses other words, the reviewer checks criterion 1 by reading. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. That is expected.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 208
- **Ordering note:** #208 amends the same §8.2 paragraph, so the two must not share a wave. This text goes into the paragraph as #208 leaves it. #208 adds one exception there, at `decide` only: a chosen match that an `approved` row still holds, and that the review recorded as **held** because an identical copy shares its line, is kept when the file is saved unchanged or without the row, although its identity then resolves to more than one entry. **Precondition:** Do first checks that §8.2 of its tree has that exception (the word "held" in the paragraph). If it does not, Do stops and reports it, and does not edit the older text. #208 goes first because it also edits the threat model, which #36 may touch in the next wave, and this bundle edits 0005 only. #205 is closed, which the issue asked to wait for. #197 comes later and closes open question 23.
- **Surfaces:** data
- **Difficulty:** low
- **Scope:** the wording of §8.2 and §12 for `m` on a §7 FX confirmation, as decided in the issue on 2026-12-13. / out of scope: any change to what is allowed elsewhere (trade-screen rows and multi-currency source accounts keep `m` on every candidate line); `docs/design/specs/review-file/v1.md`, whose open question 23 is closed at #197 and which #211 edits in this batch; the held-match exception (#208); code.
- **Repro instruction:** read `0005:1550-1568` and `0005:3031-3036` on `main` beside `0005:1298-1312`.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 4 by reading and `nox -s gate`)
- **Citations expected:** `path:line` on the target branch for each changed sentence.
- **Prior-art check (triage cycles):** Searched by path and by issue number. No open or closed pull request amends §8.2 for this. The last change to 0005 is `12dfb14`, which leaves §8.2 and §12 alone. The specification already follows the per-candidate reading (`docs/design/specs/review-file/v1.md:335-338`, `:352-356` and its open question 23 at `:2519`).
- **Disposition hint:** likely-fix

## Notes for Do

- **Why the gate on a candidate's postings is a candidate's ground.** The issue names only "moves more than one currency". §7 also turns a match into a chosen match where the gate would hold back the matched entry's own postings (`0005:1313-1325`, "a EUR transfer into a multi-currency account the user booked by hand"). The specification reads that per candidate too (`v1.md:122-136`, C113; `v1.md` is `docs/design/specs/review-file/v1.md`). The issue's reason applies in the same way: a sibling that no rule offers must not become a choice by standing beside it. Settled by the human (2026-12-24): that candidate's line only, as the specification reads it.
- Two grounds can hold for one row. "Only because" matters: a row that the trade screens queued, a row the FX-leg gate holds back and any line of a multi-currency source account take `m` on every candidate line, also when one of their candidates moves two currencies.
- Chapter 6 §6.1 step 5 (`docs/design/architecture/06-runtime-view.md:44`) already words it per candidate ("a §7 FX confirmation (a multi-currency candidate, any row the FX-leg gate holds back, …)"). It agrees and does not change.
- The specification's open question 23 will say "not what 0005 states" until #197. `build-notes.md` names that as known and expected.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts.

Plan-review response: all four findings accepted. (1) The third ground is decided: the gate on a candidate's own postings opens that line only, as the specification reads it, and "holds the row back" means the row's proposed postings. The issue does not name this case; the human has since confirmed it (2026-12-24). (2) The abort is limited to a new choice. (3) The search terms are widened and the two deciding passages named. (4) #208's exception is summarised, with a precondition that Do can check.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept the reproduced wording change as evidence for this docs-only fix — the bundle’s pytest verifier exits 77 because there is no patch test. The frozen full gate passed, and local spelling and docs checks passed. The local full rerun was limited by unavailable package installs. `docs/design/proposals/draft/0005-beancount-ledger.md:1557`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:148`, `.review-runtime/nox-gate.log:7`, `.review-runtime/nox-gate.log:84`. Deferred, not addressed here: 5 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
