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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (49 of 395 failed), green with it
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

Review whether the transfer screen respects the searched account’s reconciled bookmark and whether exact matching works at both ends of the calendar.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The rule gives each source or destination leg its own account-and-currency cutoff, with explicit exceptions that protect against losing a possible first side (`docs/design/specs/apply-in/v1.md:699`, `docs/design/specs/apply-in/v1.md:712`). |
| C2 Reproduction (red pre-fix) | PASS | With the fix stashed and the submitted tests retained, the reconciled transfer still queued and both calendar-edge matches raised `OverflowError` (`tests/test_transfer_screen.py:787`, `tests/test_match_existing.py:1315`, `.review-red.log:172`). |
| C3 Change | PASS | The changes stay within the transfer screen, its reader and staging inputs, the calendar fix, and the designated docs (`src/autobook/pipeline/correlator.py:230`, `src/autobook/pipeline/correlator.py:607`, `docs/design/architecture/05-building-block-view.md:169`). |
| C4 Verification (red→green) | PASS | Independently reproduced 49 of 395 failures on the base and 395 passes after restoring the patch. The frozen Nox and container collection logs show all Nox sessions passed and the container collected 3,597 tests (`.review-red.log:340`, `.review-green.log:7`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reject occurrences whose net movement is in the wrong direction — the parser accepted an older same-ID net debit with a positive split in a credit window, suppressed the later credit’s finding, and left the second side eligible to book (`src/autobook/contracts.py:795`, `src/autobook/book/reader.py:1119`, `src/autobook/pipeline/correlator.py:661`, `.review-occurrence.log:1`). |
| T1 Structure | PASS | The ledger and staging reads supply facts separately, keeping the reconciliation decision testable in the correlator with both real inputs (`src/autobook/book/reader.py:1331`, `src/autobook/staging.py:883`, `src/autobook/pipeline/correlator.py:271`). |
| T2 Shape | PASS | The versioned contract documents its new evidence and the threat model records when equal balances can conceal changes. The touched paths matched the frozen scan (`docs/design/architecture/05-building-block-view.md:120`, `.oss-scanner/threat_model.md:427`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The rerun found a match at both calendar bounds and exercised padding and missing exact balances through the real ledger reader (`tests/test_match_existing.py:1291`, `tests/test_transfer_screen.py:948`, `tests/ledger/test_existing.py:985`). |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm whether merged or closed/rejected work on the affected paths changes the disposition — the path-scoped log contains only the supplied synthetic base, and the brief records an open-PR check (`brief.md:43`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to accept the balance-based cutoff before `propose` adopts it — offsetting historical edits can preserve the reconciled totals and leave a real counterpart outside the screen (`AGENTS.md:374`, `.oss-scanner/threat_model.md:437`, `docs/design/specs/apply-in/v1.md:5474`). |

The independent rerun used Python 3.13 and the cached Beancount runtime on the disposable target. The restored target diff matched the supplied patch byte for byte. The import-boundary and core contract rerun passed all 188 tests. Local collection found 3,597 tests with the optional Fava module skipped, and the docs and spelling checks passed. The broader local suite passed 3,464 tests. Its 117 setup errors and one test failure all came from denied loopback socket creation in the unchanged Paperless tests (`.review-full.log:63`, `.review-full.log:1463`, `.review-full.log:1584`). Docker socket access was unavailable locally. The frozen container log records successful collection, and the frozen Python 3.14 Nox log records 3,585 passing tests and successful format, lint, type, licence, spelling, and docs checks. The brief declares no external dependency for the fix.

The capability-guard check found a test fixture probe that allows the same tests to run against the older API. The production reader’s exception handling reports missing facts for unrepresentable ledger data, as required by the brief (`tests/test_transfer_screen.py:252`, `src/autobook/book/reader.py:1377`, `src/autobook/book/reader.py:1409`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-screen-follows-bookmark

**Result: I tried to refute the fix and could not.** No finding needs a rebuild or a human decision from this pass.
I re-ran the proof in a scratch copy (Python 3.13, beancount 3.x), not only from the frozen logs.

## Attempts that failed to refute

- **The red→green proof reproduces.** On the base source, 49 of 395 tests fail; with the patch, all 395 pass, as C4-verify says. The tests run the real reader, a real SQLite store and `screen_creates`, not a copy of them. Case 1 is red on what the screen finds ("transfer amounts disagree" instead of nothing), and case 6 on `OverflowError`.
- **The tests are not tautological.** I made 19 one-line changes to the production code, one at a time, and at least one test failed for each. They covered every condition of `_unchanged` (`src/autobook/pipeline/correlator.py:271`), the date comparisons, the choice of B's bookmark or the source's (`:607`), the hard hold (`:641`), the padding, currency and date filters of the balance (`src/autobook/book/reader.py:1331`, `:1386`), and taking each entry once (`src/autobook/contracts.py:768`).
- **Random ledgers found no wrong skip.** I compared 1500 random ledgers with an independent oracle: copied IDs, several postings to one account, net movements that cancel, identities in transit on no, one or several entries, and wrong bank balances. The balance, the in-transit facts and the findings all agreed. The first run had mismatches, and the oracle was wrong: it ignored that the screened line is itself staged and not applied. The code counts the entry there, as the rule says.
- **The new contract check does not refuse the reader's own answers.** `_occurrences_in_ids` (`src/autobook/contracts.py:768`) could have ended the whole pass on a valid ledger. All 1500 documents, with windows of both signs over three accounts, were built and parsed back unchanged. With 8000 entries and 400 windows the check took about 0.25 s.
- **The iteration 2 finding is fixed.** The ID, fingerprint and date of an occurrence must now be those of one entry in `ids`. The older-copy case is refused for the date and for the fingerprint.

## Observations, no action asked in this round

- `src/autobook/contracts.py:764`: parsing compares an in-transit `count` with `ids` only where the identity is an `autobook-id`. **Case:** two entries in `ids` have the same content hash, the bookmark names that hash, and the document says `count: 1` where the reader gives 2. It parses, and `_unchanged` could then take the period as unchanged. The reader never writes such a document (`src/autobook/book/reader.py:1365` counts both), and ch.5 says that only the `autobook-id` count is checked. So this is a gap in the defence against a corrupt document, not a way to book twice from a ledger. If the contract is touched again, `ids` now holds the hashes for a lower bound.
- `check-gates.json`, C4-verify: "49 of 395 failed" is correct, but it overstates the evidence of the defect. Most of the 49 fail because a new field, argument or version is missing on the base. The defects themselves show in about 11: the five variants of case 1, the leg's bookmark, the three missing-fact tests (at their first assertion) and the two calendar ends. That is enough. The guards of cases 2 and 4 pass on the base, as the brief says; the changes above show that they bite.
- `.oss-scanner/threat_model.md:440`: changes to the reconciled period that cancel out, or that a `pad` makes up for, still hide an entry. This follows from the rule in the specification, which compares balances, and the patch documents it. It is not a defect of this diff.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** ledger entries and `autobook-reconciled` directives as loaded, which the ledger's other writers and plugins can change (threat model, *Where untrusted input enters*, item 4); and the dates, currencies and amounts of staged lines from the OFX file (item 1). No memo, payee, document, model or network input reaches a changed decision. Nothing in `src/` calls the screen or the search yet, and the writer is not built.

## Findings

**No finding.** Nothing here needs a NEEDS-HUMAN bullet.

## What I checked

The harm that matters is an entry wrongly left out of the screen, so that a transfer is booked from both statements (**High** on the threat model's scale).

- **An edited ledger used to hide an entry.** `src/autobook/pipeline/correlator.py:271` (`_unchanged`) drops the bookmark if a balance or an in-transit count is missing or wrong, or if a line up to its date is not `applied`. I ran these probes, and each kept the finding:
  - an in-transit entry named by its content hash, then given a new narration;
  - an entry named in transit by both its ID and its hash;
  - a copy of the entry dated after the bookmark.
- **A late line.** A new line dated on the bookmark's own day is itself not `applied` in staging, so the entry still queues it. An `out_of_scope` line in the period also stops the bookmark from counting. Both were probed. `src/autobook/staging.py:883` filters on status only, which is the safe direction.
- **A wrong date or fingerprint in the contract** (the carry-forward of rounds 1 and 2). `_occurrences_in_ids` in `src/autobook/contracts.py` ties ID, fingerprint and date to one listed entry, and uses each entry once. The tests cover an older copy with the same ID. I found no reader output it would wrongly refuse: a non-zero net movement needs a posting of that sign.
- **The hard hold.** `src/autobook/pipeline/correlator.py:641` (`_findings`) yields a held entry before the claim or the bookmark can leave it out. Tested both for a match and for the create itself.
- **The wrong account's bookmark.** The lookup uses the searched window's account and currency, so a source's bookmark does not act on a destination leg. Tested.
- **Crash or hang from input.** Lines near either end of the calendar no longer raise in `_in_window`. In `_moved_cents` (`src/autobook/book/reader.py`), `1E+999999999`, `1E-999999999` and part-cent amounts give a missing balance, which fails closed. 3,000 IDs with 300 screen windows took about 0.3 s to read and 0.2 s to parse.
- **Money.** Sums go through the exact decimal context to integer cents. No float is used, and nothing is rounded.
- **Privacy.** The new fields hold identities, counts, dates and cents. The new refusal texts are fixed, apart from an identity that is not canonical, and carry no memo or name. The fixtures are synthetic.
- **Tests cover the hostile cases**, not only the friendly path: there is a variant for each way the reconciled period can change, and for each missing fact.

**Known limits, not raised.** A bookmark whose balances agree but which leaves a counterpart posting off its list hides that entry. So do later changes to the period that cancel out. The patch states both in the threat model. The first is tracked in #274. The second follows from the balance test that the brief and the `apply-in` specification prescribe.

**What was run.** The four changed test modules pass here (395 passed, beancount 3.2.3), and so do the seven probes behind the statements above. I did not re-run the full `nox -s gate`; for that I rely on `check-gates.json`, which records it as passed.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Reject occurrences whose net movement is in the wrong direction — the parser accepted an older same-ID net debit with a positive split in a credit window, suppressed the later credit’s finding, and left the second side eligible to book (`src/autobook/contracts.py:795`, `src/autobook/book/reader.py:1119`, `src/autobook/pipeline/correlator.py:661`, `.review-occurrence.log:1`).
- [ ] T5 Judgment — Confirm whether merged or closed/rejected work on the affected paths changes the disposition — the path-scoped log contains only the supplied synthetic base, and the brief records an open-PR check (`brief.md:43`).
- [ ] Validation — fitness-to-purpose — Decide whether to accept the balance-based cutoff before `propose` adopts it — offsetting historical edits can preserve the reconciled totals and leave a real counterpart outside the screen (`AGENTS.md:374`, `.oss-scanner/threat_model.md:437`, `docs/design/specs/apply-in/v1.md:5474`).
- [ ] T5 Judgment — Confirm prior art by affected file path before sign-off. The target has one snapshot and no remote, and the brief records a source inspection and an open-PR check, leaving merged and closed or rejected work unverified. `brief.md:43`
- [ ] **A `pad` can hide a change to the reconciled period, and the screen then leaves out an unmatched first side.** `_with_loaded` sums the loader's padding into `loaded_balance_cents` (`src/autobook/book/reader.py:1344`, `:1355`), and `_unchanged` relies on that balance to notice an added entry (`src/autobook/pipeline/correlator.py:283`).
- [ ] **High once wired (a transfer booked from both statements)**, `src/autobook/book/reader.py:1344` and `src/autobook/pipeline/correlator.py:282`: **a `pad` hides a change to the reconciled period.**
- [ ] T5 Judgment — Confirm prior art by affected file path in merged history and closed or rejected work — the available history is one synthetic base commit and the brief records an open-PR check, leaving earlier decisions about these files unverified. `brief.md:43`
- [ ] `src/autobook/pipeline/correlator.py:271` (`_unchanged`), with `src/autobook/book/reader.py:1350`: a reconciled period that has changed can still pass as unchanged, and the screen then hides a transfer nobody has accounted for. I ran two cases on the patched code. Both gave `(None, [])`, so the +98.00 line of B stays create-eligible.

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Reject occurrences whose net movement is in the wrong direction — the parser accepted an older same-ID net debit with a positive split in a credit window, suppressed the later credit’s finding, and left the second side eligible to book (`src/autobook/contracts.py:795`, `src/autobook/book/reader.py:1119`, `src/autobook/pipeline/correlator.py:661`, `.review-occurrence.log:1`).. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
