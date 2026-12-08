# Adversarial review — issue 31 / staging-dedup-and-overlap

Bottom line: **I tried to refute the fix and could not.** The red→green evidence holds, the tests run through the production path, and every rule-level mutation I made to the overlap, dedup, balance-view and `_missing` logic was caught. One item needs a human decision, a spec-reading call on a corner case. The other bullets are notes and need no action.

## What I tried

- **Red→green reproduced, on the production path.**
  - *Green:* `tests/test_staging.py`, `tests/test_admission.py` and `tests/test_balance_chain.py` all pass on the patched tree: 428 passed. I ran them in a scratch venv because the host has no `beancount`.
  - *Red:* the frozen `gate-logs/C4-verify.log` shows 75 of 428 failing with the production hunks reverted, 64 of them in `tests/test_staging.py`, as ordinary assertions. There were no collection errors.
  - *Production path:* the tests call `autobook.cli.main(["propose", …])` through `test_admission.World` and read the store with `sqlite3`. They are not a re-implementation of the logic.
  - *Hand-copied v1 schema:* the test's `VERSION_1` (`tests/test_staging.py:590`) is a copy of the old schema. I built both it and production's `_SCHEMA_1` and their `sqlite_master` entries match, so the upgrade test starts from the real version 1.
- **Mutation testing** (on copies in the sandbox; `$PDCA_TARGET` was not touched). 12 of 14 mutants were killed. Each of these broke at least one test:
  - the per-key balance view → list (`src/autobook/pipeline/admission.py:584`);
  - `==` → one-way `<=` for a currency both statements carry (`:1056-1080`);
  - each carrier/observer containment branch forced to `True`;
  - the rule for a currency neither statement carries forced to `True` (`:1077`);
  - the `_on` date-window filter removed;
  - the conflicting-bank-ID rejection removed;
  - the `all(... _facts ...)` guard of the memo-format reason removed;
  - the version-inequality test removed;
  - the "first day already covered" skip in `_missing` removed (`:1119`);
  - the `LINE_KEY_STAGED` check on new keys removed.
- **Edge-case probes**, run through `propose`. All behaved correctly:
  - A and its re-export A′ in one call: both admitted, 3 proposals.
  - A statement bridging two admitted months (25 Mar–5 Apr over Mar and Apr): admitted with no new rows.
  - Newer statement first, then the older overlapping one: both admitted, 4 proposals.
  - A sub-range statement inside an admitted month: admitted, and with a wrong balance rejected "does not reconcile".
  - Twin identical lines across three overlapping statements: still 2 proposals.
  - The re-export case leaves `balance_check = not_possible/no_predecessor`. That is correct per 0005 `:503-510`: the anchor must be dated before the period starts. It is not a defect.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/admission.py:1077` — **the rule for a currency neither statement carries draws its line between two readings of the spec.**
  - *What the code does:* it rejects when both statements have a line in the currency *anywhere* and at least one line falls on a shared day. The test case `a-line-of-one-on-the-shared-days` (`tests/test_staging.py:330`) pins this: one statement's USD line on 28 Mar, the other's on 5 Apr, outside the shared days, and the incoming one is rejected.
  - *Why that is questionable:* the tuple includes the date, so those two lines can never be the same line. The rejection follows neither reading:
    - the "on the shared days" rationale, which the `nothing-on-the-shared-days` admit case (`:353`) follows;
    - the literal 0005 §5 wording (`docs/design/proposals/draft/0005-beancount-ledger.md:780`ff., "any observed line in it rejects"), under which `nothing-on-the-shared-days` should also be rejected.
  - *Where it is written down:* the refinement is recorded in ch.5 (`docs/design/architecture/05-building-block-view.md:461`) but not in 0005, which this patch does amend in §4.1.
  - *Risk:* it fails closed, so there is no double-booking risk. It is a spec-ownership call: amend 0005 §5 to match ch.5, or narrow the rule to lines on shared days.
- Note (not NEEDS-HUMAN) — `src/autobook/pipeline/admission.py:989` — the `taken` skip in `_dedup` **survived mutation**: deleting it leaves all 428 tests green.
  - It only matters when one proposal is held under two tuples. That needs `statement_lines.name/raw_memo` overrides, which only bank-ID reuse writes, followed by the source's `ids` turning to `synthesised`.
  - I could not build a reachable case, because the both-ways rule against the statement holding the other memo rejects first. So the branch is defensive and untested, not wrong.
- Note (not NEEDS-HUMAN) — `src/autobook/pipeline/admission.py:1108` — removing `lstrip("0")` also survived. Without it, producer versions `07` vs `7` would read as "memo format changed from 07 to 7" instead of an unresolved overlap. Leading-zero equality is untested. This is trivial and fails closed either way.
- Note (out of scope, not a regression) — `src/autobook/pipeline/admission.py:1035`, `:1056`: if a source's `ids` changes from `synthesised` to `bank` after admissions, every later overlapping statement is rejected "incomplete", because bank IDs never equal `(checksum, ordinal)` keys.
  - #30 already rejected every overlap, so this is no worse than before.
  - 0005 does not design an `ids` change in that direction. A follow-up issue fits better than a fix in this PR.
- **The gate verdict.** `check-gates.json` reports overall `pass`, and I found no claim in it that the evidence fails to support. C4-verify's "red without the fix, green with it" holds. T4 is honestly `deferred` until publish.

<!-- pdca:leaf-complete -->
