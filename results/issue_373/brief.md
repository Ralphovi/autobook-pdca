# Brief — issue 373 / match-needs-a-usable-source-account

> The Plan artifact. Do reads ONLY this file. Line numbers are on `main` at `7d10819`.

- **Slug:** match-needs-a-usable-source-account
- **Defect:** `propose` checks on every run that a row's source account is open on the line's date and declares its currency, but not for a row the ledger search matched. `_results` stores `match_existing` and goes on (`src/autobook/pipeline/disposition.py:511-521`) before it asks `_hold` (`:523`, `:1571-1596`). Reproduced on `main`: after the ledger closes the source account the day before the line, or its `open` no longer names the currency, the row is still `match_existing`, holds a claim on the entry, and an `a` in the review approves it. A second line that fits the same entry is queued with the right reason.
- **Success criterion:** Through `autobook propose` on a second run, after the user changed the source account in the ledger, on synthetic data. The line has exactly one fitting entry in the ledger, a rule proposes an account for it and it has no kept edit, unless a case says otherwise.
  1. The account is closed before the line's date: the row is `queue`, "the source account is not open on the line's date", with no `matched_entry`.
  2. The account's `open` names no currency: `queue`, "the source account does not declare the line's currency", with no `matched_entry`.
  3. Such a row takes the entry from nobody. With two lines that fit one entry, the earlier on a day the account is not open and the later on a day it is (the `open` directive was moved to a later date), the later line is `match_existing` with that entry.
  4. A line on the day the account closes is still matched.
  5. Once the ledger is put back, the next `propose` matches the row of case 1 again.
  6. The row of case 1 with a kept edit (the user typed the account that the entry moves): `queue`, no `matched_entry`, and the reason **begins** with "the source account is not open on the line's date". What such a row is told of the entry follows it after "; ", as ch.5, *Holds*, says.
  7. The row of case 1 with two fitting entries: `queue`, and the reason is the hold's alone, without "; ambiguous match".
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker). Cases 1 and 2 were run on `main` and give `match_existing`. In case 3 the earlier line takes the entry today, in case 6 the row is `match_existing`, and in case 7 the reason ends in "; ambiguous match". Cases 4 and 5 are guards. The changed ledger must load: Beancount refuses a posting to an account that is not open or in a currency its `open` excludes, so in case 1 the entry is dated on or before the closing day, in case 3 on or after the new opening day, and in case 2 the `open` names no currency instead of another one. An `open` that names another currency than the entry's does not load, so it cannot be tested.
- **Invariant to restore:** No row is matched, and none claims an entry, while its source account cannot book the line; the row waits in the queue. Its reason is the hold's, except where the pairing gives a row without a proposal its own (*Decided at Plan*). Sources: the issue ("such a row takes no claim and is queued with the existing reason"), which is the source for the claim; by analogy, since it is a rule for apply, proposal 0005 §10.3 step 3 (`:1845-1853`: "For **every** row: … the source account open on the line's date and the line's currency declared on it", matched rows included; only the checks of the other account are for created rows alone); AGENTS.md, *Hard rules*, *Accounts must be open* and *The currency is read* (an account not open on the row's date queues the row).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 355, 361, 364, 370, 375
- **Ordering note:** Shares `disposition.py` with 361 and 364 (364 and this one both raise `CLASSIFIER_VERSION`), and ch.5 with the others. Nothing here builds on another bundle.
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:** Rows of a source account that is not open on the line's date, or does not declare its currency, no longer match or claim an entry in `propose`. / out of scope: the wording of the reasons and of the review's comments; that the pairing's reason replaces a hold on a row without a proposal; the check at admission; a match the user chose with `m`, or an approved row, which no run changes; what `decide` does with a review written before the ledger changed; the check at apply (#38, #348).
- **Repro instruction:** In the world of `tests/test_fx_gate.py`: a rule that books GROCER to Expenses:Food; a statement with lines on 1, 2 and 3 January, the last one GROCER of -10.00; `propose`; book -10.00 by hand on 1 January and add `2026-01-02 close Assets:Checking`; `propose` the same file again. The GROCER row is `match_existing`.
- **External dependencies:** none
- **Test file:** tests/test_propose_classify.py
- **Citations expected:** Do must cite path:line on the target branch for every change. The peer is the row of a source account that is not configured: it is searched, matched with nothing and claims nothing (`disposition.py:810` and the docstring of `_search`, `:749-780`).
- **Prior-art check (triage cycles):** Searched by path (`disposition.py`, `correlator.py`): `9ab1fe0` added the check on every run, for rows without a match; #327 brought the match. No open PR and no closed unmerged PR in the repository.
- **Disposition hint:** likely-fix

## Decided at Plan

- **The row is searched as the peer is: matched with nothing, claiming nothing.** So with several fitting entries it is no longer told "ambiguous match" (case 7). Nothing is lost to the user: the review lists the fitting entries under every row, whatever `propose` searched.
- **A row without a proposal can show the pairing's reason instead of the hold's**, for example "pending transfer" where a line of another account books it from the other side. That is so today for such a row without a match (`_transfer_row` calls a row queued only if it has a proposed account or split). It stays queued and claims nothing, so nothing is booked twice; only the closed account is not named. Changing that is a change of the pairing for all held rows, and not part of this fix.

## Notes for Do

- Case 3 is why correcting the stored result alone is not enough: the claim is made during the search.
- `tests/test_propose_classify.py:1201` (`test_a_source_account_the_ledger_changed_since_admission_is_checked_again`) covers the unmatched rows. Its world books entries of -3.00 only through `write_ledger`; the test needs an entry with the line's amount.
- A held row keeps the rest of what `propose` finds for it (proposed account, gate result), as an unmatched one does.
- The change alters what is decided for a row, so raise `CLASSIFIER_VERSION` (`disposition.py:161-162`).
- Ch.5, *Disposition*, **Holds**, says today that they replace the disposition "of a row that is not matched" (from `05-building-block-view.md:1624`), so it describes this defect as built. Change it, and *Correlator* where it says which lines are searched for a match.

Plan-review response: all five findings accepted. The pairing's reason on a row without a proposal is out of scope, and the invariant says so; the human may want an issue for it. Kept edits have case 6, several entries have case 7. The catalogue IDs are replaced by the AGENTS.md rules they stand for. The issue is cited for the claim, and §10.3 by analogy only.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a draft PR
MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be marked ready before
sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide whether to update the threat model’s correlation and approval sections for the stronger ledger-integrity rule — the gate flagged the changed paths and the model omits the source date and currency requirement for automatic claims (`gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:403`, `.oss-scanner/threat_model.md:687`).; **Unrated (documentation)**, `.oss-scanner/threat_model.md:700` and `:726`: the threat model no longer describes the code. It says `propose` queues, whatever was decided, a row of a source account "that is not configured or has more than one currency", and names only the unconfigured source as never matched. After `src/autobook/pipeline/disposition.py:482`, a row whose source account is not open on the line's date, or does not declare its currency, is also matched with nothing and claims nothing. The file requires each change that lands code to update it. What shows it: the `closed` and `no-currency` cases of `test_a_source_account_that_cannot_book_the_line_takes_no_match`. Fix: name both holds in the two bullets. This also answers the unverifiable T2 gate; no trust boundary or must-hold property moves.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
