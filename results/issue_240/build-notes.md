# Build notes: issue 240, reader-existing-trade-evidence

Base: the folded integration branch in `$PDCA_WORKTREE` (HEAD `0760b63`, which carries
#239's commit `4975366`). Line numbers below are in that tree with `patch.diff` applied.

## What changed

`src/autobook/contracts.py`
- `:17` the wire-shape example says version 2.
- `:109-110` `EXISTING_VERSION = 2`.
- `:289-301` new `SettlementWindow(account, date_from, date_to)`.
- `:305-326` `ExistingRequest` gains `clearing_accounts`, `settlement_accounts`,
  `known_currencies` and `settlement_windows`. None has a default.
- `:468-498` `Candidate.trade_evidence`, checked with the existing `_flag` helper, which
  refuses anything that is not a `bool`.
- `:547-560` new `SettlementResult(window, entries)`. Entries are `Candidate`s, and one
  dated outside the window or not moving the account is refused. It reuses
  `ExistingEntry.moves`.
- `:621` onwards: the claim-key-must-be-in-`ids` rule now covers settlement entries too.
- `:724-737` `_accounts` and `_currencies` validators for the request.
- `:964`, `:991`, `:1008`, `:1083`, `:1131`, `:1201`, `:1229` parse and serialise,
  following child-1's `_parse_screen_result` and `_candidate_document`.

`src/autobook/book/reader.py`
- `:240` rules are built once per request. The securities come from
  `_securities(self._entries)` (`:673`), so from the same load, with no detection of its own.
- `:270` the `settlement` section.
- `:874-913` `_TradeRules`: the five branches, evaluated on the `ExistingEntry`, so "moves"
  is child-1's `ExistingPosting.moves`.
- `:932-943` `_settlement`: filters on the raw units first, so an entry that does not move
  the account is never built (and an unbooked cost on it refuses nothing).
- `:946` onwards: `_candidate`, factored out of `_candidates` so both sections build the
  same object.

Other files
- `tests/ledger/test_existing.py:105` onwards: child-1's `ask` passes the four new inputs,
  empty. No assertion changed.
- `docs/design/architecture/05-building-block-view.md` (from `:122`, and the table row at
  `:208`): the contract's version 2 shape. The "not built yet (#240)" note is gone.
- `.oss-scanner/threat_model.md:461-469`: the reader paragraph names the `settlement`
  section as carrying payee and narration.

## Judgement calls to check at sign-off

1. **Zero postings are ignored by all five branches, not only clearing and three-postings.**
   The brief's invariant says "a `0.00` posting records no movement, so it neither makes an
   entry trade evidence nor makes it settlement evidence". The numbered list says "moves"
   only for branches 1 and 2, and proposal 0005 §18.1 says "a posting, of any kind" for
   securities. I followed the invariant. No criterion tests a zero security, cost or priced
   leg. If you read it the other way, the change is one line: in `_TradeRules.flags`, the
   final `for posting in moving` becomes `for posting in entry.postings`. The test
   `test_a_zero_posting_adds_no_evidence` does not cover that case, so it stays green.
2. **A security is removed from the known currencies** (`currencies = known - securities`).
   This is how "a security declaration wins over currency inference" reaches branch 5: a
   price in a declared security that the request also lists as known still flags.
3. **A settlement window's account is not required to be in `settlement_accounts`.** The
   brief does not ask for it, and adding the rule could refuse a request #36 is entitled to
   make. The catch: a caller that asks for a window on an account it left out of the list
   gets no three-postings flag for it.
4. **One `clearing_accounts` list** holds both active and retired accounts. The reader
   treats them alike.

## Evidence

- `engine/scripts/run-verify.sh` (the C4 gate), run with this bundle and worktree:
  `PDCA-EVIDENCE: C4 PASS — red without the fix (148 of 148 failed), green with it`,
  with 0 setup errors and 0 import or collection errors. The harness marker fix the brief
  mentions (autobook-pdca#40) is in the script, so no plain-pytest fallback was needed.
- `nox -s gate` in the worktree: all sessions succeeded (2540 passed, 15 deselected).
- `pre-commit run` over the touched files (staged temporarily, then unstaged): passed.

### Refuting the test

- **(a) Genuine red?** Yes. The verify script reverted `reader.py` and `contracts.py` and
  every test failed in its body.
- **(b) Production path?** Yes. Every ledger test goes `reader.read` →
  `Reading.existing` → the real contracts, with no mock or copy.
- **(c) Fixture includes the fault?** Yes. The ledgers hold the entries that must be
  flagged or listed (active and retired clearing, cost, each security marker, unknown
  price currency) and the ones that must not (zero legs, the pad-generated entry, asserted
  to exist in the load and to move the account inside the window, and out-of-window dates).

I also broke 17 rules one at a time (each branch, zero-leg counting, security precedence,
each half of the price check, the settlement filter's three conditions, the claim-key check
over settlement entries, the bool check). Each made at least one new test fail.

## Filesystem note

I wrote two throwaway edit scripts, `/tmp/edit240.py` and `/tmp/docs240.py`, which is
outside the roots the harness gives the builder. They are not part of the patch. I left them
in place (no cleanup is mine to do).

## Carried from the brief

- #238 shares these files and the version bump. It should declare `Conflicts with: 240` or
  `Depends on: 240` when it is briefed.
