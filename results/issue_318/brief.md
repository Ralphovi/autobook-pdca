# Brief — correlator-screen-follows-bookmark

> Child 1 of the issue-232 split. The rule is that of `docs/design/specs/apply-in/v1.md`,
> *Searches and screens*, already merged. Do reads only this file. Line numbers are
> `origin/main` at `57a9443`; the quoted text is the anchor.

- **Slug:** correlator-screen-follows-bookmark
- **Defect / goal:** Two defects in the correlator, to be fixed before `propose` becomes its first caller. (a) `screen_creates` ignores the bookmark, so an entry the user has long reconciled still queues a new line as "transfer amounts disagree". The `apply-in` specification leaves such an entry out, so `propose` and apply (#38) would disagree. (b) `match_existing` raises `OverflowError` for a line within five days of either end of the calendar (#316), and one such line ends the whole pass.
- **Success criterion:** Tests call the functions on contracts the reader builds from a synthetic ledger, with a real staging store, both under `tmp_path`. The setting for 1 to 4: the ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of account A, moving B by +105.00, and a create-eligible line of B of +98.00 lies within five days of it.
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
- **Falsifiability:** Red on the host under C4-verify (plain pytest, no Docker). On the base, case 1 is red because the screen reads no bookmark, case 5 because the contract has no such fields, and case 6 on `OverflowError` in `_in_window` (`src/autobook/pipeline/correlator.py:229`). The variants of 2, the second half of 3, and 4 are guards against skipping too much. Reach new names and new arguments inside test bodies, so that the module still imports on the base.
- **Invariant to restore:** The screen leaves an entry out for its date only where the bookmark proves that a line of the searched account has already accounted for it. Sources: `apply-in/v1.md`, *Searches and screens*; AGENTS.md, *A transfer is booked once*.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** Builds on #36, #238, #297 and #298, all merged. A sibling child wires classification into `propose` in the same wave. It edits other parts of `staging.py`, ch.5 and the threat model, so keep to the passages named under *Scope*. A later child calls the changed functions from `propose`.
- **Surfaces:** data
- **Reproduction:** (a) Build case 1 with `World` of `tests/test_transfer_screen.py` and a bookmark directive: `screen_creates` returns a finding. (b) Call `match_existing` with a nonzero line dated `9999-12-29`: `OverflowError: date value out of range`.
- **Scope (one logical fix) / out of scope:** The bookmark rule of the transfer screen in `src/autobook/pipeline/correlator.py`; the facts it needs, from `src/autobook/contracts.py`, `src/autobook/book/reader.py` and one read in `src/autobook/staging.py`, placed beside `validated_claims`; and the calendar fix of #316. Documents in the same PR:
  - ch.5 (`docs/design/architecture/05-building-block-view.md`): the `existing` contract, `screen` and `bookmarks` (`:167-195`), and "The amount-independent screen" (`:929`), which says that "Only a validated claim … hides an entry";
  - `.oss-scanner/threat_model.md:425`: "It does not read the account's bookmark".

  Out of scope: calling anything from `propose` (the sibling children); the bookmark rule of `match_existing`, which exists; the pairing; the exact search in a destination account, which apply runs (#38); writing bookmarks (#274); any other change to the screen; the specification.
- **External dependencies:** none
- **Test file:** tests/test_transfer_screen.py
- **Tests also changed:** tests/test_match_existing.py (case 6); the reader's and the contracts' own tests, as far as the new fields need it
- **Also closes:** #316. The commit message and the PR body carry `Fixes #316`.
- **Difficulty:** medium
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - `_window` (`correlator.py`), which already cuts to the calendar for the pairing and the screen; `_in_window` does not use it.
  - `_evidenced` and `_bookmark` (`correlator.py`): how the search applies the bookmark, an identity listed by content hash included.
  - `_exact_sum` (`src/autobook/book/reader.py:977`): sums that do not depend on the caller's decimal context.
- **Prior-art check (triage cycles):** `Occurrence` (`src/autobook/contracts.py:525`) has no date. `Bookmark` (`:591`) has what the directive says, not what the ledger holds. Nothing in `src/` calls the screen or the search yet. No open PR (2026-12-26).
- **Disposition hint:** likely-fix

## Design

**The rule** (decided by the human on 2026-12-26). An entry dated on or before the bookmark of the **searched** account and currency is no finding: a line of that account has accounted for it already, so it does not wait for this one. There are two exceptions, where the entry counts as it does today:

- the bookmark's `in_transit` names the entry, by its `autobook-id` or its content hash;
- the **reconciled period has changed**. It is unchanged only if all of these hold:
  - the ledger's balance of the account and currency at the end of `through_date` is `ledger_balance_cents`;
  - each identity in `in_transit` is on exactly one entry, and that balance less what those entries move in the account and currency is `bank_balance_cents`;
  - each line staging holds of the account and currency dated on or before `through_date` is `applied`.

**It fails closed.** Without a valid bookmark, or where any of these facts is missing or cannot be computed exactly, the entry counts. An entry skipped wrongly books a transfer twice; one counted wrongly only queues a line. So a caller must not be able to leave the staging fact out without noticing: make it a required argument.

**The hard hold.** An entry an `unverified` row claims stays a finding (0005 §8.2). The specification's table does not name this case, so say it in `build-notes.md`.

**Who does what.** The reader reports facts only. The pipeline applies the rule, with the lines from staging. A balance the reader cannot give exactly is reported as missing, so that the rule fails closed; it does not end the whole request. The names and shape of the new fields are Do's choice, documented in ch.5 with the `existing` contract, under that contract's own rule for changes.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts.
"A transfer is booked once" is a hard rule, so this is NEEDS-HUMAN at sign-off.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Reject a screen occurrence whose date conflicts with the entry it identifies. The parser accepts that conflict, and an earlier date can suppress a transfer finding and allow a duplicate booking. `src/autobook/contracts.py:754`, `src/autobook/pipeline/correlator.py:661`. Deferred, not addressed here: 3 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Bind the occurrence’s fingerprint and date to the same listed entry — an older copy with the same ID can supply its date to a later credit, suppressing the finding and leaving the second side eligible to book. `src/autobook/contracts.py:769`, `src/autobook/contracts.py:785`, `src/autobook/pipeline/correlator.py:657`. Deferred, not addressed here: 2 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Reject occurrences whose net movement is in the wrong direction — the parser accepted an older same-ID net debit with a positive split in a credit window, suppressed the later credit’s finding, and left the second side eligible to book (`src/autobook/contracts.py:795`, `src/autobook/book/reader.py:1119`, `src/autobook/pipeline/correlator.py:661`, `.review-occurrence.log:1`).. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
