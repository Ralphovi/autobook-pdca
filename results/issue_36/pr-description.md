## Summary

**User impact:** without this step, importing statements could book the same payment twice, for example when a transfer between your own accounts shows up on both statements. No command behaves differently yet, because nothing calls the new search.

This PR adds the search that tells, for each imported statement line, whether the ledger already holds it: match the one entry, queue the line for you with a reason, or find nothing and leave the line to classification.

Reported in [#36](https://github.com/Ralphovi/autobook/issues/36).

## Motivation

Later steps (running the search from `autobook propose`, and applying its results) need one rule for "this is already booked". It has to hold across imports: the second side of a transfer booked last month must find the entry the first side created, exactly once.

## What to look at

- `match_existing` in `src/autobook/pipeline/correlator.py`, and `Store.claims()` in `src/autobook/staging.py`.
- To exercise it, run `tests/test_match_existing.py`. It stages synthetic statements through `autobook propose` against a synthetic ledger.

Choices worth a look, since each could reasonably have gone the other way:

- **No candidate means "no match", not "queue".** Queuing these would queue every new payment. `AGENTS.md`, proposal 0005 §8.2 and chapter 8 still say an absent match is queued; #308 is to align that wording.
- **Every line of an account with more than one currency is queued, also one with no candidate.** This goes further than the issue's text. Proposal 0005 §7 has the user decide every such line, because one leg of a conversion looks like an ordinary payment.
- **An entry on or before the bookmark stays a candidate if the bookmark lists it as in transit** (proposal 0005 §11.3). `AGENTS.md` (including its review rubric), proposal 0005 §8.2, chapter 6 and chapter 14 still state the bookmark rule without this exception.

## Root cause

This is new behaviour: the correlator was a stub. The one existing piece that falls short is `Store.claims()`, which listed only rows that had matched an entry, so an entry a row had created was claimed by nobody.

## Fix

- **Search.** Candidates are the entries of the line's account, currency and amount within ±5 days, less those the bookmark rules out and those another row claims. Exactly one gives `match_existing`; several give `queue`. A copied `autobook-id`, a claim by an `unverified` row, an entry moving two currencies and trade evidence also queue. Queue reasons are fixed text. The search writes nothing.
- **Claims.** `Store.claims()` also returns the entry of a row that is `applied` or `unverified`, has no match, and is a create: a create disposition, or a saved account or split. The saved destination counts because `decide` saves it and leaves the disposition as it was. Each row yields at most one claim.
- **Documents.** Chapter 5, chapter 9 and the threat model describe what is built and its limits.

What is not covered yet:

- Nothing writes the bookmark's in-transit list. A transfer is safe across a bookmark only if the writer also lists a counterpart posting that no line has matched yet (#274). A listed entry that is edited so that its identity is no longer found is not recognised.
- The hold of an `unverified` row is found by the entry's ID or content hash within the searched window, so some edits release it. No row can be `unverified` yet (#302, #38). Chapter 5 and the threat model word this more broadly than the code behaves: for an entry with an `autobook-id`, a date change that stays inside the window releases nothing.
- A line dated within five days of the earliest or latest date Python can hold (years 1 and 9999) raises `OverflowError` for the whole call. This is for #232, which will be the first caller.
- A review that includes the creating row can still drop that row's claim in `decide`. Refs #229.

## Verification

- **Claim:** one unclaimed candidate matches, none gives no match, several are ambiguous.
  **Checked:** `src/autobook/pipeline/correlator.py:117-149`
  **Test:** `tests/test_match_existing.py:319-345`
- **Claim:** a transfer's second side matches the created entry exactly once, also when it is listed as in transit.
  **Checked:** `src/autobook/pipeline/correlator.py:226-238`, `src/autobook/staging.py:829`
  **Test:** `tests/test_match_existing.py:407`, `:1118`
- **Claim:** every line of a multi-currency account is queued, needs no search and claims nothing.
  **Checked:** `src/autobook/pipeline/correlator.py:92-98`
  **Test:** `tests/test_match_existing.py:889-927`
- **Claim:** identical entries are never told apart by guesswork.
  **Checked:** `src/autobook/pipeline/correlator.py:152-193`
  **Test:** `tests/test_match_existing.py:522`, `:1202-1226`
- **Claim:** created entries are claimed, `decide` refuses a second claim, and matched rows' claims are unchanged.
  **Checked:** `src/autobook/staging.py:829`
  **Test:** `tests/test_match_existing.py:978-1028`
- **Red to green:** `tests/test_match_existing.py` with `tests/test_skeleton.py`: 98 of 107 tests fail without the source changes, and all 107 pass with them.
- **Full gate:** `nox -s gate` passed (3392 tests passed, 15 deselected).

Fixes #36
