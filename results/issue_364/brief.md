# Brief — issue 364 / hold-the-other-currency-side-of-an-fx-leg

> The Plan artifact. Do reads ONLY this file. Line numbers are on `main` at `7d10819`.

- **Slug:** hold-the-other-currency-side-of-an-fx-leg
- **Defect:** When the FX-leg gate holds a line because it moves money into another imported account in another currency, the line on that other account stays an ordinary `create`. Reproduced on `main`: a rule books a -100.00 EUR line into a GBP source, which makes it `out_of_scope`; the +85.00 GBP line there is `create` to `Income:Salary`, and an `a` approves it. The user is told to book the EUR line by hand, that booking covers both sides, and the GBP line is then booked a second time as income. The pairing looks only for lines of the same currency and the exact amount (`src/autobook/pipeline/correlator.py:514-576`).
- **Success criterion:** Through `autobook propose`, on synthetic statements of a EUR source A and a GBP source G:
  1. A line of A that a deciding rule leads into G (`out_of_scope`), and an opposite-signed GBP line of G within ±5 days that a rule books to an income account: the GBP line is `queue`, "counterpart not bookable", and keeps its proposed account. So is one that no rule proposes anything for, in place of "no-match".
  2. The same where only a guess leads the line of A into G ("possible FX leg"), and where validation discarded G as its destination because G's `open` names GBP only.
  3. **Every** opposite-signed line of G in the window is queued, not only one, but for the rows under *Which lines stay as they are*.
  4. The held line may itself belong to a source with several currencies: a GBP line of such a source that a rule leads into the EUR source B holds the opposite-signed EUR lines of B in the same way. So does a EUR line of that source led into B, at any amount: -100.00 holds a +98.00 of B.
  5. Not queued: a line of G with the same sign, one 6 days away, and one of another imported account that no held leg names. For a split of A into the EUR source B (not held) and G (held), a line of B at another amount than its part stays `create`, and one of exactly that amount is queued as today.
  6. The GBP line is staged first as `create` and the EUR statement comes later: the next `propose` queues it under a new revision. Once the rule no longer leads into G, the next `propose` makes it `create` again.
  7. No pair is made and no amount is compared across currencies: neither row gets a reservation in `transfers_pending`, and the line of A keeps the disposition and reason it has today.
  8. Both sides ruled: a line of A into G and an opposite-signed line of G into A are both `out_of_scope` today, and both stay so and stay counted.
  9. A line of G that is half of a same-currency transfer with a third source B2 (GBP): neither side's reason changes where the pairing has queued the line of G ("pending transfer"), and its other side in B2 stays `create`. Where the line of G is the side the pairing would keep, it is "counterpart not bookable" and reserves nothing, and its other side stays "pending transfer".
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker). Cases 1, 2, 3 and 4 were run on `main` and give `create` (the +98.00 of case 4 and the "no-match" line of case 1 in the plan review). Case 6 and the second half of case 9 fail for the same reason. Cases 5, 7, 8 and the first half of 9 are guards that pass on both legs; they keep the rule from spreading.
- **Invariant to restore:** No line is proposed as a create while the evidence at hand says that it may be the other side of a transfer Autobook cannot book, whatever the two currencies; and no rate is read out of the two amounts. Sources: proposal 0005 §7 (`0005-beancount-ledger.md:1256-1265`, "also holds every opposite-signed line of that account in its match window, in any currency, out of pre-marking"); AGENTS.md, *Hard rules*, *A transfer is booked once* and *No price or cost* (never apply a rate taken from one amount to another; queue the line).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 355, 361, 370, 373, 375
- **Ordering note:** Shares `disposition.py` with 361 and 373, `correlator.py` with 355, `tests/test_fx_gate.py` with 375, and ch.5 with all of them. Nothing here builds on another bundle.
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:** Queue the lines of an imported account that may be the other side of a line the FX-leg gate holds, in the same currency or another, when `propose` runs. / out of scope: pairing or booking a transfer of two currencies; queueing the lines **of** a source with several currencies, which are all queued already (as the held side they count, case 4); approved rows, which no run changes; the check that an approval saved earlier fails at apply (#38, #348); the review of `out_of_scope` rows (#375); a new queue reason or comment.
- **Repro instruction:** In the world of `tests/test_fx_gate.py`: rules `OVER` to `Assets:Pound` and `INCOMING` to `Income:Salary`; one statement of `Assets:Checking` with OVER of -100.00 EUR and one of `Assets:Pound` with INCOMING of 85.00 GBP; `propose`.
- **External dependencies:** none
- **Test file:** tests/test_fx_gate.py
- **Citations expected:** Do must cite path:line on the target branch for every change. The peer is the same-currency rule for a gate-held line: the postings it counts with, a discarded destination's among them (`disposition.py:432-436`, `:1181-1208`), and the reason given at the end of `_pair_reasons` (`correlator.py:554-562`).
- **Prior-art check (triage cycles):** Searched by path (`correlator.py`, `disposition.py`, `fx_gate.py`): #128 built the gate and left this out; #335's review found it. No open PR and no closed unmerged PR in the repository.
- **Disposition hint:** likely-fix

## Decided at Plan

- **The reason is the existing "counterpart not bookable".** 0005 §7 uses it for the other side of a held line, and the user needs nothing else to act.
- **A matched line stays matched.** A line of G that is `match_existing` has its entry already, so nothing would be booked twice. Ch.5, *Correlator*, says so for the pairing ("A `match_existing` row is never paired or queued"); 0005 §7 says "every opposite-signed line" and names no exception.
- **Which lines stay as they are.** A line the gate itself holds (`out_of_scope`, "possible FX leg", "destination currency unknown") keeps its result: it is no plain create, and a hold on it would turn `out_of_scope` into `queue` (`disposition.py:475-490`) and take it out of the count of lines to book by hand. A row the search queued, one queued with a proposal, and one the pairing itself gives a reason keep theirs. Only a row the pairing decides today (`eligible` in `_transfer_row`, `disposition.py`) and gives no reason gets the new one. That includes a row without a proposal, as a reservation already tells one today.
- **The hold comes after the pairs are found and before the kept sides are settled**, where the peer's stands at the end of `_pair_reasons`. A held line is not made ineligible before the pairing, which would change its other side's reason. The peer's exemption ("Not where the row has its other side in that account") is about a counterpart in the **held line's** account; one in a third account does not exempt, since 0005 says "every".
- **Which accounts.** Those named by a leg the gate holds as *FX leg* or *two currencies*, the row's own legs only. `gate_held` carries all postings of the row and also rows held for their one candidate (`disposition.py:432-436`), so it is too wide to use for this. A leg of *unknown* currency names no imported account (`fx_gate.py:86-93`), so it holds no line. For the other parts of a held split the rule of today stands: same currency, exact amount.
- **A held line that an approved row already accounts for holds nothing.** That is so for the same currency today (`matched=proposal_id in taken`, `disposition.py:1204`).

## Notes for Do

- A row with a kept edit is told what the pairing says of it and is not barred (`disposition.py:1264-1273`). The new hold follows that.
- 0005 §7 also says that "the other side of an FX leg is caught by the gate only through its own postings" (`:1254-1256`). That sentence is about pairing; the one after it is the rule built here. The proposal is not edited.
- The change alters what is decided for a row, so raise `CLASSIFIER_VERSION` (`disposition.py:161-162`).
- Update ch.5, *Correlator* and the FX-leg gate section (`05-building-block-view.md:1750-1830`), and `.oss-scanner/threat_model.md:669-680`, which describes the gate (ch.14 does not). In ch.14 add the case to the row "A transfer booked twice across two batches" (`14-threat-model.md:90`).

Plan-review response: all seven findings accepted. A row the gate holds keeps its result (case 8). The same currency at another amount is in (case 4), as 0005 says "in any currency". A line with its other side in a third account is decided (case 9). The guard that could not be built is replaced by the split of case 5, which also settles which accounts count. A "no-match" row is told (case 1). The catalogue IDs are replaced by the AGENTS.md rules they stand for, and the threat model has its path. Case 9 and the wider case 4 were decided in this pass and confirmed by the human on 2026-12-31.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a draft PR
MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be marked ready before
sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — `src/autobook/pipeline/correlator.py:579-580` with `:494`: **the new hold un-queues the other side of a same-currency transfer, so that line becomes a `create`.** A line of G that gets the new reason drops out of `_settle(decidable - reasons.keys(), …)`, so its reservation disappears. If its other side in a third account does not post back to G (only one side is ruled), nothing else queues that side.; **High** (a transfer booked from both statements). `src/autobook/pipeline/correlator.py:578-580`, with the loop that should cover it at `:490-492`. **Queueing a line for a held FX leg releases the same-currency line it was reserving, which becomes a plain `create`.**; **High** (test gap for the finding above). `tests/test_fx_gate.py:3303-3321`. `test_a_line_that_is_half_of_a_transfer_in_its_own_currency` covers only the friendly shape, where B's line is ruled back into G and so is a pair partner. Add the one-way shape: B's line ruled to an expense, and one with no rule. Assert that neither is `create` and that neither loses its transfer reason.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Keep attempt 2's approach: the hold as the last step of `_pair`, after the pairing has settled. One thing is wrong: `_other_sides` (`src/autobook/pipeline/disposition.py:1416`) compares a line with the sign of the whole held row, not with the direction of the leg into the other account. With a typed split of mixed signs, the real other side stays a `create` and an unrelated line is held. Use the net amount the row posts into that account instead: a line there may be the other side when its sign equals that net amount's sign. Where a kept row has a stored leg but no postings (`_kept`), fall back to the opposite of the row's sign. Add a test: G's `open` names EUR,GBP and G is not configured; a -10.00 EUR line of A gets the typed split 15.00 food / -5.00 G; G is then configured with -4.00 and +4.00 GBP lines ruled to income. The -4.00 line must be queued as "counterpart not bookable", and the +4.00 line must stay `create`.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Keep attempt 2's approach: the hold as the last step of `_pair`, after the pairing has settled. One thing is wrong: `_other_sides` (`src/autobook/pipeline/disposition.py:1416`) compares a line with the sign of the whole held row, not with the direction of the leg into the other account. With a typed split of mixed signs, the real other side stays a `create` and an unrelated line is held.
  Use the net amount the row posts into that account instead: a line there may be the other side when its sign equals that net amount's sign. Where a kept row has a stored leg but no postings (`_kept`), fall back to the opposite of the row's sign.
  Add a test: G's `open` names EUR,GBP and G is not configured; a -10.00 EUR line of A gets the typed split 15.00 food / -5.00 G; G is then configured with -4.00 and +4.00 GBP lines ruled to income. The -4.00 line must be queued as "counterpart not bookable", and the +4.00 line must stay `create`.
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
