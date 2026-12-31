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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (71 of 417 failed), green with it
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

Review the transfer screen’s use of reconciliation bookmarks and the exact-match search’s date overflow near both ends of the calendar (#316).

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The apply specification makes the searched account’s bookmark authoritative only while the reconciled period still agrees with the ledger and staging, giving proposal and apply the same rule for suppressing a transfer finding. `docs/design/specs/apply-in/v1.md:699`, `docs/design/specs/apply-in/v1.md:712` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, a reconciled transfer still queued and both calendar-edge searches raised `OverflowError`. `tests/test_transfer_screen.py:787`, `tests/test_match_existing.py:1315`, `.review-red.log:302`, `.review-red.log:316`, `.review-red.log:320` |
| C3 Change | PASS | The patch stays within the pre-integration slice. Source and destination windows use their own account and currency, and the calendar fix reuses the established five-day rule. `src/autobook/pipeline/correlator.py:230`, `src/autobook/pipeline/correlator.py:607` |
| C4 Verification (red→green) | PASS | Independent run reproduced 71 failures on the base and 417 passes after restoration. Frozen CI records 3,607 passes, and the frozen container run collected 3,619 tests. `gate-logs/C4-verify.log:3089`, `.review-green.log:7`, `gate-logs/C4-ci.log:127`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether the specified balance test is sufficient to suppress a transfer finding — offsetting historical changes kept the reconciled balance at zero in a real reader and staging run, and the second side remained eligible. `.oss-scanner/threat_model.md:440`, `.review-bookmark-risk.log:1` |
| T1 Structure | PASS | The reader supplies ledger facts, staging supplies status by account and currency, and the correlator owns the decision. The required staging input makes accidental omission visible at the call site. `src/autobook/book/reader.py:315`, `src/autobook/staging.py:883`, `src/autobook/pipeline/correlator.py:556` |
| T2 Shape | PASS | The versioned contract refuses occurrences that disagree with listed entries, binding the date and fingerprint to the same entry and its net direction. The threat model records which facts come from the reader. `src/autobook/contracts.py:585`, `src/autobook/contracts.py:822`, `.oss-scanner/threat_model.md:434`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | Real ledger and staging tests exercised both date limits, padding in the opening balance, and unavailable exact amounts. An unavailable bookmark fact preserves the transfer finding. `tests/test_match_existing.py:1273`, `tests/test_transfer_screen.py:948`, `tests/ledger/test_existing.py:989`, `tests/test_transfer_screen.py:844` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate reruns the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | PASS | The regressions distinguish a valid reconciliation from in-transit entries, changed periods, and unapplied lines. They also show that a bookmark cannot release an unverified claim’s hard hold. `tests/test_transfer_screen.py:806`, `tests/test_transfer_screen.py:877`, `tests/test_transfer_screen.py:906` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on using this rule in the upcoming proposal and apply flows — the correlator tests establish the filtering behavior, and the project requires human acceptance of its effect on booking each transfer once. `AGENTS.md:374`, `docs/design/specs/apply-in/v1.md:740` |

### Evidence and caveats

- The target matched the bundled patch. I stashed the production changes while keeping the regression tests, then restored the patch and checked it against the bundle. Local collection found 3,622 tests. Formatting, lint, types, licences, spelling, and docs checks passed locally. The local full suite had 3,489 passes and 118 Paperless failures or setup errors, all caused by denied loopback sockets. The sandbox also denied Docker access. The frozen CI and container logs supply the full-suite and container evidence. This slice’s red→green ran against the real Beancount loader and SQLite staging with synthetic data. `.review-ci.log:4489`, `.review-paperless.log:14`, `.review-collect.log`, `.review-static.log:31`, `gate-logs/C4-ci.log:127`, `gate-logs/C4-testenv-collect.log:41`
- The balance-neutral probe started with a zero-balance bookmark, then added a booked transfer credit and a same-period debit of equal size in the searched account. With no unapplied line through the bookmark date, screening the later line returned no queue reason or finding. This is the documented limit of the specified rule. In a separate probe, naming one in-transit transaction by both identities subtracted its movement once and preserved the finding. `.review-bookmark-risk.log:1`, `.review-bookmark-risk.log:2`, `.oss-scanner/threat_model.md:438`
- Prior art was checked against merged PR changed-file lists for all ten touched paths. The original screen and pairing covered the correlator, staging, and associated tests. The bookmark and settlement work covered the reader, contract, and ledger tests. Those changes also covered the two living docs. A closed-unmerged PR search returned no records, and the calendar issue attributes the overflow to the merged match-search change. [Screen #314](https://github.com/Ralphovi/autobook/pull/314), [Pairing #312](https://github.com/Ralphovi/autobook/pull/312), [Match search #311](https://github.com/Ralphovi/autobook/pull/311), [Bookmarks #307](https://github.com/Ralphovi/autobook/pull/307), [Settlement #247](https://github.com/Ralphovi/autobook/pull/247), [Calendar issue #316](https://github.com/Ralphovi/autobook/issues/316)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-screen-follows-bookmark

**Verdict:** I could not refute the red→green evidence or the implementation of the rule as
the brief states it. One concrete ledger defeats the brief's *invariant* while meeting every
condition of its *rule*. That is a design decision, so it is tagged for the human.

- NEEDS-HUMAN [human] — **A `pad` in the reconciled period hides a new, unreconciled first side, so the transfer can be booked twice** (`src/autobook/pipeline/correlator.py:282`, `src/autobook/book/reader.py:1283`). I ran this case with the test module's own `World`:
  - B has `pad` on day −4 and `balance B 300.00 EUR` on day +1. Its bookmark on day 0 records 300.00 for both the bank and the ledger.
  - *After* that bookmark, a line of A creates the +105.00 entry in B on day 0. No line of B has accounted for it.
  - The loader shrinks the padding by 105.00, so `loaded_balance_cents` stays 30000, `_unchanged` is true, and `screen_creates` returns no finding for B's +98.00 line.
  - With an ordinary opening entry in place of the pad, the balance becomes 40500 and the line is queued ("transfer amounts disagree").

  The builder followed the brief: criterion 5 says the pad counts in the balance. The threat model discloses the limit (`.oss-scanner/threat_model.md:442`), but names no tracking issue for it. It still breaks the brief's invariant, "only where the bookmark proves that a line of the searched account has already accounted for it". It needs a `pad` before the entry and its `balance` after it, so a pad used only for an opening balance is not affected. Decide whether to accept the limit under "a transfer is booked once", or to fail closed where padding posts to the account in the period, which would also change the `apply-in` rule.

## Attempted to refute; could not

- **Red→green evidence.** Re-run here in a fresh environment (Python 3.13, beancount 3.2.3): 417 passed with the fix; 71 failed and 346 passed with the base sources and the new tests, the same counts as `gate-logs/C4-verify.log`. The brief's core cases fail for the stated reasons: case 1 on the finding itself (`tests/test_transfer_screen.py:787`), case 5 on the missing `Occurrence.date`, case 6 on `OverflowError` in `_in_window`. Many of the 71 are only missing-field `KeyError`s, so the count overstates the behavioural evidence, but the core cases do not depend on them. The tests use the real reader, store and correlator.
- **The rule** (`src/autobook/pipeline/correlator.py:271`, `:661`). I compared reader → serialise → parse → `screen_creates` with an independently written oracle over about 42,000 random ledgers: copied IDs, alike entries with and without an ID, several postings to the account, two currencies, identities named by ID and by hash, wrong balances, and unapplied lines around the date. The period was unchanged in about 10,000 of them. There was no mismatch. This run had no pads, no claims and one source-account window per ledger.
- **False refusals by the new cross-checks** (`src/autobook/contracts.py:815`). No contract the reader built was refused in those ledgers.
- **Weak tests.** I applied 24 single-point mutations to the rule, the reader's facts, the contract checks and the staging read; 21 were killed. The three survivors are not defects:
  - Two are in the guards of `_moved_cents` for a posting without a finite number (`src/autobook/book/reader.py:1322`). The four plugin-made postings I tried all stopped the load or the request before that guard mattered.
  - One hard-codes `EUR` in the `unapplied` lookup (`src/autobook/pipeline/correlator.py:279`). The code is correct; no test has an unapplied line under a non-EUR bookmark.
  - A further mutation, removing the size guard before `int()`, did not finish, so it is not counted.
- **Cost of the added checks.** With 10,000 entries with an ID, 30 in transit and 300 windows, `existing` takes 0.35 s against 0.28 s on the base.

Not re-run: the full `nox -s gate`. I relied on `gate-logs/C4-ci.log` for it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the loaded ledger (every included file, what plugins add, and the `autobook-reconciled` directives), and the date, amount, account and currency of statement lines as staging holds them. No memo, document, paperless or model input is on a changed path.

**Result: no finding that needs action.** Nothing in `src/` calls the screen or the search yet, so none of this can write a ledger entry today. I judged the code as `propose` and apply will use it. The outcome that matters is **High** on the threat model's scale: a transfer booked from both statements because the bookmark wrongly hides its first side.

## What I checked

- **An entry hidden by a bookmark that no longer holds** (ledger text; the user, a plugin or a bad edit). `src/autobook/pipeline/correlator.py:271` requires the recorded ledger balance, exactly one entry per identity in transit, the bank balance, and no unapplied line up to the bookmark. A missing fact makes the entry count. No finding.
- **A late or backdated line of the searched account** (statement content). A line dated on or before the bookmark is itself unapplied once staged, so it turns the bookmark rule off (`src/autobook/staging.py:883`, `src/autobook/pipeline/correlator.py:280`). My probe queued such a line with "transfer amounts disagree". Tests cover five statuses, before and on the date (`tests/test_transfer_screen.py:877`). No finding.
- **An `unverified` entry released by its date.** The hold is tested before the bookmark result is used (`src/autobook/pipeline/correlator.py:662`). My probe and `tests/test_transfer_screen.py:906` both keep the hard hold. No finding.
- **An occurrence with a wrong date, hash, count or direction**, the subject of the three earlier rounds. The contract now recomputes each window's whole list from `ids` and refuses any other (`src/autobook/contracts.py:585`, `:825`). The tests include an older copy with the same ID and the opposite net movement (`tests/test_transfer_screen.py:994`). No finding.
- **Hostile numbers and entries from a plugin** (`1E+999999999`, a part of a cent, an unbooked cost). `src/autobook/book/reader.py:1322` sums `Decimal`s under the trapping context and reports a missing balance instead of rounding, and `:1301` skips an entry it cannot hash. No float is involved. No finding.
- **Resource use.** The check of identities in transit is a nested scan (`src/autobook/contracts.py:848`). Building a contract with 10,000 entries and 1,000 identities in transit took 0.34 s. No finding.
- **Privacy.** The new fields are dates, hashes, IDs, counts and cents. The new refusals name a position or an identity, never a payee or narration. The fixtures I read are synthetic. No finding.

## Notes, not findings

- **For the change that wires in `propose`:** `screen_creates` trusts `unapplied` to include the rows it is screening (`src/autobook/pipeline/correlator.py:551`). In my probe, a line of the searched account dated on the bookmark's date but absent from `unapplied` got no finding, where the same line queues once it is present. So `first_unapplied` must be read after admission has staged the lines. The docstring names the method but not this order. The tests stage each row first, so they meet it.
- **Accepted limits, already in the threat model** (`.oss-scanner/threat_model.md:436`): the reader's balance cannot be checked from the document, and a directive that omits a counterpart posting is believed (#274). Changes in the period that cancel out are not seen. The patch does make the directive able to hide a screen finding, but that is the rule the brief records as decided by the human.

## Basis

I read the patch and the target source, and ran a synthetic probe against `contracts.py` and `correlator.py`. `beancount` is not installed for the Python I used, so I did not run the reader or the test suite. For those I rely on the source and on the gate row for `C4-verify`: red without the fix (71 of 417 failed), green with it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Decide whether the specified balance test is sufficient to suppress a transfer finding — offsetting historical changes kept the reconciled balance at zero in a real reader and staging run, and the second side remained eligible. `.oss-scanner/threat_model.md:440`, `.review-bookmark-risk.log:1`
- [x] Validation — fitness-to-purpose — Sign off on using this rule in the upcoming proposal and apply flows — the correlator tests establish the filtering behavior, and the project requires human acceptance of its effect on booking each transfer once. `AGENTS.md:374`, `docs/design/specs/apply-in/v1.md:740`
- [x] **A `pad` in the reconciled period hides a new, unreconciled first side, so the transfer can be booked twice** (`src/autobook/pipeline/correlator.py:282`, `src/autobook/book/reader.py:1283`). I ran this case with the test module's own `World`:
- [x] T5 Judgment — Confirm prior art by affected file path before sign-off. The target has one snapshot and no remote, and the brief records a source inspection and an open-PR check, leaving merged and closed or rejected work unverified. `brief.md:43`
- [x] **A `pad` can hide a change to the reconciled period, and the screen then leaves out an unmatched first side.** `_with_loaded` sums the loader's padding into `loaded_balance_cents` (`src/autobook/book/reader.py:1344`, `:1355`), and `_unchanged` relies on that balance to notice an added entry (`src/autobook/pipeline/correlator.py:283`).
- [x] **High once wired (a transfer booked from both statements)**, `src/autobook/book/reader.py:1344` and `src/autobook/pipeline/correlator.py:282`: **a `pad` hides a change to the reconciled period.**
- [x] T5 Judgment — Confirm prior art by affected file path in merged history and closed or rejected work — the available history is one synthetic base commit and the brief records an open-PR check, leaving earlier decisions about these files unverified. `brief.md:43`
- [x] `src/autobook/pipeline/correlator.py:271` (`_unchanged`), with `src/autobook/book/reader.py:1350`: a reconciled period that has changed can still pass as unchanged, and the screen then hides a transfer nobody has accounted for. I ran two cases on the patched code. Both gave `(None, [])`, so the +98.00 line of B stays create-eligible.
- [x] T5 Judgment — Confirm whether merged or closed/rejected work on the affected paths changes the disposition — the path-scoped log contains only the supplied synthetic base, and the brief records an open-PR check (`brief.md:43`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
- #318: before #274 or #38, tighten the "reconciled period has changed" rule in `apply-in` and the screen together: a `pad` that can absorb an entry, and an in-transit entry dated after `through_date`, both count as changed. No issue tracks this yet.
