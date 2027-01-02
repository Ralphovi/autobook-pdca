## Summary
**User impact:** If you run `autobook propose` while `autobook rules accept` is still working, a transaction can be categorised by a rule that was never accepted, because that acceptance failed and was undone. A rule accepted in the meantime can also be missed.

`propose` now decides by the rules file as it stands once `propose` has its turn at the staging store, not as it stood before it started waiting.

Reported in [#361](https://github.com/Ralphovi/autobook/issues/361).

## Motivation
A proposal should only reflect rules you actually have. A row categorised by a withdrawn rule looks like any other rule match, so the review step gives you no hint that the rule is gone.

## What to look at
- The crux: the rules file is read a second time after the lock is taken, and only that second read decides.
- The first read stays, so a broken rules file still leaves the store untouched.
- One behaviour is new: if the file turns bad between the two reads, `propose` stops with exit 2 and records nothing, but the store may already have been created or upgraded.
- The timing window is hard to hit by hand. The new tests in `tests/test_propose_classify.py` change the rules file at exactly that moment.

Still possible, and documented as limits: a block left in the file by a killed or failed `rules accept`; the gap after a full disk releases the lock and before it is taken again to undo the block; and an editor saving the file at any time.

## Root cause
`propose` loaded the rules before opening its staging transaction and reused that copy inside it. `rules accept` appends to the rules file inside its own staging transaction and takes the block back if it fails, so the early copy could hold a half-done acceptance or predate a finished one.

## Fix
- `disposition.reload_rules` replaces the rules and `classifier_version` from one read of the file, so the two always describe the same bytes.
- `propose` calls it first in its staging transaction, before the store is bound to a ledger file and before the ledger loads. A rules error is therefore not hidden by a ledger error.
- A refusal there rolls the transaction back and exits 2 with the same message as a refusal at the first read.
- The normaliser profiles are not read again: no Autobook command writes them.
- The architecture chapters on the building blocks and the threat model, and the scanner threat model, describe the new order and its limits.

## Verification
Line numbers are with this change applied.

- **Claim:** the rules read under the lock decide, whether a rule was removed or added in between, and the stored `classifier_version` matches them.
  - **Checked:** `src/autobook/cli.py:564` (first statement of the transaction), `src/autobook/pipeline/disposition.py:302-323`.
  - **Test:** `tests/test_propose_classify.py:1471`.
- **Claim:** a file refused under the lock (malformed, not private, dangling link, out of reach) gives exit 2 and records no statement, row, hold or ledger binding, and the rules error is reported even when the ledger does not load either.
  - **Checked:** `src/autobook/cli.py:517` and `:564`.
  - **Test:** `tests/test_propose_classify.py:1496`.
- **Claim:** a file refused at the first read still leaves the store unmade and not upgraded.
  - **Test:** existing tests at `tests/test_propose_classify.py:1409` and `:1428`.
- **Claim:** the lock is the one `rules accept` holds while it appends.
  - **Checked:** `src/autobook/pipeline/rule_accept.py:576-580`.
- **Red to green:** without the source change, the 10 new test cases fail and the other 143 in the file pass; with it, all 153 pass. `nox -s gate` passes.

Fixes #361
