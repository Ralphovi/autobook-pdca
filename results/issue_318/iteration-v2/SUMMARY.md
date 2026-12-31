# Result — issue 318 / correlator-screen-follows-bookmark

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: Tests call the functions on contracts the reader builds from a synthetic ledger, with a real staging store, both under `tmp_path`. The setting for 1 to 4: the ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of account A, moving B by +105.00, and a create-eligible line of B of +98.00 lies within five days of it.
  1. The entry is dated on or before B's bookmark, the line after it, and the reconciled period is unchanged (*Design*). `screen_creates` gives no finding.
  2. The entry is a finding, with "transfer amounts disagree", in each of these variants of 1:
     - there is no valid bookmark, or the entry is dated after it;
     - the bookmark names the entry as in transit (its balances are valid for that);
     - the ledger's balance at the end of the bookmark's date is not the one the bookmark records, because a hand-written entry was added before it;
     - an identity the bookmark names as in transit is on no entry, or on two;
     - the balance less the entries in transit is not the bank balance the bookmark records;
     - staging holds a line of B, in that currency, dated on or before the bookmark, whose status is not `applied`;
     - the bookmark is of another account or another currency.
  3. The same holds for a destination leg. A create from A that posts into B is judged by **B's** bookmark there, and a bookmark of A changes nothing in B.
  4. An entry an `unverified` row claims stays a finding with the hard hold, whatever its date.
  5. The reader's new facts are right: the date of each occurrence, and per bookmark the ledger's balance at the end of `through_date` and, per identity in transit, how many entries carry it and what they move in the account and currency. An entry the loader makes for a `pad` counts in the balance.
  6. `match_existing` gives a result for a nonzero line dated `0001-01-03` and for one dated `9999-12-29`, where `existing` holds a search over the window cut to the calendar. It finds a matching entry in that window.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (42 of 389 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/book/reader.py src/autobook/pipeline/correlat
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of the correlator change to honor reconciled bookmarks in transfer screening and keep exact-match windows within the calendar.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The apply specification makes the searched account’s reconciled period the boundary for both source and destination transfer screens. The brief defines observable cases for that rule and both calendar limits. `docs/design/specs/apply-in/v1.md:699`, `tests/test_match_existing.py:1291` |
| C2 Reproduction (red pre-fix) | PASS | The independent base run reproduced the false transfer finding, the missing reader facts and `OverflowError` at both calendar limits. `tests/test_transfer_screen.py:771`, `tests/test_transfer_screen.py:948`, `tests/test_match_existing.py:1291` |
| C3 Change | PASS | The change is confined to the screen, its reader and staging evidence, the contract and its documentation, and the calendar fix. Production caller wiring remains a separate change. `src/autobook/pipeline/correlator.py:230`, `src/autobook/pipeline/correlator.py:607`, `src/autobook/staging.py:883` |
| C4 Verification (red→green) | PASS | The same 389 tests produced 42 failures on the base and 389 passes after restoring the patch. The frozen full-gate and container collection logs show 3,579 passes and 3,591 collected respectively. `gate-logs/C4-verify.log:17`, `gate-logs/C4-verify.log:1809`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Bind the occurrence’s fingerprint and date to the same listed entry — an older copy with the same ID can supply its date to a later credit, suppressing the finding and leaving the second side eligible to book. `src/autobook/contracts.py:769`, `src/autobook/contracts.py:785`, `src/autobook/pipeline/correlator.py:657` |
| T1 Structure | PASS | Reader facts and staging status stay on their respective sides of the contract, with the pipeline deciding when the evidence is sufficient to suppress a finding. `src/autobook/book/reader.py:1328`, `src/autobook/staging.py:883`, `src/autobook/pipeline/correlator.py:271` |
| T2 Shape | PASS | The versioned wire fields and the threat model document the evidence available to the screen, including that its result carries no memo, name or amount. The affected-path comparison confirms the threat-model update. `docs/design/architecture/05-building-block-view.md:119`, `.oss-scanner/threat_model.md:418`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | Both date bounds return a match without aborting the pass, and the synthetic ledger and real staging tests exercise the hold and missing-evidence cases with the patch. `tests/test_match_existing.py:1291`, `tests/test_transfer_screen.py:844`, `tests/test_transfer_screen.py:906` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution check records the deliberate deferral and runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected file path in merged history and closed or rejected work — the available history is one synthetic base commit and the brief records an open-PR check, leaving earlier decisions about these files unverified. `brief.md:43` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the specified bookmark evidence is sufficient to release a transfer finding in ordinary reconciliation — mistaken suppression can book the same transfer twice. `docs/design/specs/apply-in/v1.md:712`, `AGENTS.md:374` |

**C5 reproduction.** A synthetic ledger had two entries with the same proposal ID. The March 9 entry posted +1.00 and −2.00 to the searched account, for a net debit. The March 10 entry credited it by 105.00. With a valid March 9 bookmark, the genuine March 10 occurrence returned `transfer amounts disagree`. Changing only its wire date to March 9 passed `parse_existing` and changed the queue reason to `None`. In a separate case, an entry named in transit by its content hash produced `transfer amounts disagree` until I changed only its wire fingerprint. The parser accepted that document too and the queue reason again became `None`. `src/autobook/book/reader.py:1116`, `src/autobook/contracts.py:769`, `src/autobook/pipeline/correlator.py:657`

**Host evidence.** The independent run passed 3,461 tests. All 118 unsuccessful outcomes were in the Paperless loopback tests and raised `PermissionError` from the sandbox’s socket restriction. The format and lint reruns passed, as did types, licences, spelling and docs. A separate collection run with the project runtime dependencies and pytest collected all 3,591 tests. Docker access was denied locally, so the frozen logs supply the full-host and container results. `tests/test_paperless.py:116`, `gate-logs/C4-ci.log:90`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-screen-follows-bookmark

**Verdict: I could not refute the fix against its brief.** One remaining hole comes from the
rule as specified, not from how it was built. It needs a human decision.

## Finding

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:271` (`_unchanged`), with `src/autobook/book/reader.py:1350`: a reconciled period that has changed can still pass as unchanged, and the screen then hides a transfer nobody has accounted for. I ran two cases on the patched code. Both gave `(None, [])`, so the +98.00 line of B stays create-eligible.
  - **Re-dated entry in transit.** The bookmark of B records ledger 105.00, bank 0.00, and `t` (+105.00) in transit. The user moves `t` to 8 days after the bookmark. Autobook then books another +105.00 from a line of A, dated on the bookmark's date. The ledger balance is 105.00 again, `t` is still on exactly one entry, and 105.00 less 105.00 is the bank's 0.00. The new entry is hidden, although no line of B has accounted for it. The arithmetic subtracts `t` from a balance that no longer contains it, because `loaded_in_transit` does not say whether the entry is dated on or before `through_date`.
  - **Offsetting entries.** The bookmark records 0.00 and 0.00. An entry of +105.00 from A and a hand-written -105.00 are then both added before it. The balances agree, so the entry from A is hidden.

  The code follows the brief's *Design* and `docs/design/specs/apply-in/v1.md`, *Searches and screens*, literally. Both cases need amounts that cancel exactly, so they are unlikely. The first can be detected, by treating an in-transit entry dated after `through_date` as a changed period. That rule would have to go into the specification too, or `propose` and apply (#38) would disagree. The second cannot be seen from balances at all. Decide whether to accept both or tighten the first. If accepted, `.oss-scanner/threat_model.md:435` should name the limit: it now discloses only a directive that omits a counterpart posting, not later edits that cancel out.

## Attempted to refute; could not

- **Red→green evidence.** I re-ran the four changed test files in a fresh virtualenv, on copies of the target. Base source with the new tests: 42 failed, 347 passed. Patched: 389 passed. This matches `gate-logs/C4-verify.log`. The case 1 tests fail on the base because the screen returns "transfer amounts disagree", and the case 6 tests fail on `OverflowError`, so they are red for the claimed reasons. The `getattr` in the test helper (`tests/test_transfer_screen.py:254`) does not mask this. Some of the 42 are red only because a field, method or version is new, so the count overstates the behavioural evidence.
- **Weak tests.** I broke the patched source in 13 ways, one at a time, and the changed tests failed each time. The mutations covered each balance comparison, the in-transit count, both date boundaries, the hard hold, the copy count, the source's bookmark used for a leg, padding left out of the balance, an entry named twice, `min` changed to `max` in staging, and an occurrence taking another copy's date.
- **The previous round's defect.** `src/autobook/contracts.py:763` now refuses an occurrence whose date is not that of an entry with its ID that the window can hold, including a date taken from another copy.
- **Other inputs.** These behaved as the rule requires: a caller's decimal context of precision 2, an in-transit entry with a negative movement, a copy dated after the bookmark (still a finding), and two copies both inside an unchanged period (left out).

## Not checked

- I did not re-run the full `nox -s gate`. For lint, types, licences and the rest of the suite I rely on `gate-logs/C4-ci.log`, which reports success.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** the date and currency of OFX lines (through staging and `match_existing`), and ledger content from other writers or a load-time plugin (entries, amounts, `autobook-id`s, `autobook-reconciled` directives). No memo, paperless, model or review-file input reaches a changed line.

**No findings.** Nothing in `src/` calls `screen_creates`, `first_unapplied` or `match_existing` yet, so nothing here can reach a ledger today. I judged the code as `propose` and apply will use it.

The harm to look for is a wrongly hidden entry, which books a transfer twice (High on the threat model's scale).

## What I checked

- **Hiding an entry through the bookmark** (`src/autobook/pipeline/correlator.py:641-663` and `_unchanged`). The bookmark is dropped if any of these holds: a balance is missing or different, an in-transit identity is not on exactly one entry, the bank balance does not add up, or staging holds an unapplied line up to its date. The bookmark is looked up by the searched account and currency, so a source's bookmark cannot hide an entry in a destination. The hard hold is evaluated separately and wins over the bookmark.
- **Leaving out the staging fact** (`src/autobook/staging.py:883`). `unapplied` is a required argument. Every status other than `applied` counts, `rejected` and `skipped` included, which errs towards queueing.
- **A forged or wrong occurrence date** (`src/autobook/contracts.py:763`, the item carried forward from round 1). An occurrence must match an entry in `ids` by ID and date, inside the window, with a posting that moves the account that way. Each entry is used once, so one copy cannot borrow another's date. The reader's own output meets the rule, because a non-zero net movement needs a posting of the same sign.
- **Hostile amounts from a plugin** (`src/autobook/book/reader.py:1385-1413`). Sums use `Decimal` with trapped rounding, no float. Huge exponents, parts of a cent and non-finite numbers give `None`, so the entry counts. The size check comes before `int()`, so `1E+999999999` does not exhaust memory.
- **Crash from a statement date** (`src/autobook/pipeline/correlator.py:230`). The search window is now cut to the calendar, so a line dated `9999-12-29` no longer ends the pass. A search that does not cover the cut window still raises, rather than answering "no match".
- **Resource use.** The added work is one pass over the entries per bookmark and one over `ids` per screen window, in line with what the reader already does.
- **Privacy.** The new fields are dates, counts, identities and cents in the local `existing` contract. The diff adds no log and no model or network path. The added fixtures I read are synthetic.
- **Tests.** They cover the hostile direction as well as the friendly one: each way the period can change, missing facts, another account's or currency's bookmark, the hard hold, a wrong date, a borrowed date and extreme exponents.

## Known limit, not raised as a finding

Two changes in the reconciled period whose amounts cancel out leave the balance as it was, so the bookmark still hides the entries. For example, a late statement of A books +105.00 and -105.00 into B before B's bookmark. The merged specification already records this as open (`docs/design/specs/apply-in/v1.md:5474`), and the patch implements that rule as written. The screen's limits in `.oss-scanner/threat_model.md` do not mention it. A sentence there would help whoever wires in the first caller.

## Basis

This is from reading the source, plus the frozen gate logs. `gate-logs/C4-verify.log` shows 389 passed with the fix and 42 failed without it. I ran no reproducer of my own: `beancount` is not installed in this sandbox. No conclusion above depends on an unconfirmed reproducer.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Bind the occurrence’s fingerprint and date to the same listed entry — an older copy with the same ID can supply its date to a later credit, suppressing the finding and leaving the second side eligible to book. `src/autobook/contracts.py:769`, `src/autobook/contracts.py:785`, `src/autobook/pipeline/correlator.py:657`
- [ ] T5 Judgment — Confirm prior art by affected file path in merged history and closed or rejected work — the available history is one synthetic base commit and the brief records an open-PR check, leaving earlier decisions about these files unverified. `brief.md:43`
- [ ] Validation — fitness-to-purpose — Decide whether the specified bookmark evidence is sufficient to release a transfer finding in ordinary reconciliation — mistaken suppression can book the same transfer twice. `docs/design/specs/apply-in/v1.md:712`, `AGENTS.md:374`
- [ ] `src/autobook/pipeline/correlator.py:271` (`_unchanged`), with `src/autobook/book/reader.py:1350`: a reconciled period that has changed can still pass as unchanged, and the screen then hides a transfer nobody has accounted for. I ran two cases on the patched code. Both gave `(None, [])`, so the +98.00 line of B stays create-eligible.
- [ ] T5 Judgment — Confirm prior art by affected file path before sign-off. The target has one snapshot and no remote, and the brief records a source inspection and an open-PR check, leaving merged and closed or rejected work unverified. `brief.md:43`
- [ ] **A `pad` can hide a change to the reconciled period, and the screen then leaves out an unmatched first side.** `_with_loaded` sums the loader's padding into `loaded_balance_cents` (`src/autobook/book/reader.py:1344`, `:1355`), and `_unchanged` relies on that balance to notice an added entry (`src/autobook/pipeline/correlator.py:283`).
- [ ] **High once wired (a transfer booked from both statements)**, `src/autobook/book/reader.py:1344` and `src/autobook/pipeline/correlator.py:282`: **a `pad` hides a change to the reconciled period.**

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Bind the occurrence’s fingerprint and date to the same listed entry — an older copy with the same ID can supply its date to a later credit, suppressing the finding and leaving the second side eligible to book. `src/autobook/contracts.py:769`, `src/autobook/contracts.py:785`, `src/autobook/pipeline/correlator.py:657`. Deferred, not addressed here: 2 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
