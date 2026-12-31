# Adversarial review: issue 279, propose-searches-again-for-skipped-rows

**Result: I tried to refute the evidence, the fix and the verdict, and could not. No NEEDS-HUMAN finding.**

I ran everything on a scratch copy of the target, in a fresh virtual environment. The target itself is unchanged.

## The evidence: holds

- **Red to green is real.** With the fix, `tests/test_propose_again.py` passes (29 of 29). Together with eight related test modules that makes 1124 tests, all passing. With only the call at `src/autobook/cli.py:548` replaced by `pass`, 32 tests fail inside test bodies. They are the same 32 that `gate-logs/C4-verify.log` lists: all 29 new tests and the 3 edited ones.
- **It exercises the production path.** The tests go through `cli.main` and read staging with SQL. The states set by SQL (`applied`, `unverified`, a chosen or rebound match, a skipped `out_of_scope` row) are ones the brief allows to be seeded.
- **Each part of `return_skipped` (`src/autobook/staging.py:1401`) is pinned.** I changed one part at a time, and `tests/test_propose_again.py` went red each time:

  | Change | Tests that fail |
  |---|---|
  | no `revision` increase | 10 |
  | `rejected` rows returned too | 1 |
  | skipped `out_of_scope` rows left out | 1 |
  | `kept_edit` not removed | 1 |
  | old match not cleared | 2 (`chosen`, `rebound`) |

- **The three edited older tests are not weakened to hide a defect.** Each had a skipped row that the brief now requires to return: `tests/test_propose_classify.py:945`, `tests/test_propose_correlate.py:584`, `tests/test_propose_typed_over.py:731`. `Ledger.decided()` (`tests/test_propose_correlate.py:177`) now leaves out only `skipped` rows; the new case 6 test covers the other statuses.

## The fix: inputs tried, none broke it

All of these went through `return_skipped` and the disposition step that follows it (`src/autobook/cli.py:548-560`):

- **Repeated cycles.** Skip and propose four times with a typed account: the account stays, the rule is counted once, and a further run changes nothing. Typing a second account over it counts once more. Typing the rule's own account back clears the record.
- **Approved, then skipped in the same review.** The row returns with the typed account, with `approved_account` empty and the count still 1.
- **A match that comes and goes.** The typed account matches an entry, the row is skipped again and the entry is deleted: the row is a create to the typed account again. `rule_id` is lost, which the brief accepts as #317's behaviour.
- **An account typed over a proposed match, then skipped.** The row is queued, with the reason that the entry does not move the typed account. It takes no match.
- **Source account no longer configured,** with and without an earlier match: queued, with no match and no claim.
- **Both sides of a transfer skipped,** and one side approved while the other is skipped: one side is kept and the other is "pending transfer", so there is no double booking.
- **Malformed or unusual `human_correction`** (cut-off JSON, a list, `saved: null`, an unknown account, a rebind's record): no crash, and `review-file` still ran.
- **A call whose only file is rejected (exit 7).** Skipped rows still return, because the disposition step runs on every call that commits.

## The verdict: nothing unwarranted found

- **Round 1's carry-forward is addressed.** `.oss-scanner/threat_model.md:57-66` and `:615-627` now say that `propose` changes `status`, raises `revision` and makes earlier reviews stale. The stated limit (the old review is accepted only without the returned row's line) is true and is tested in `tests/test_propose_again.py`.
- **The T2 gate proves less than its row suggests.** It checks only that the threat model was touched. I compared the text with the code by hand, and it matches.

## Note, no action needed for this issue

- `src/autobook/pipeline/disposition.py:1075` still tests for `"skipped"`. `propose` can no longer reach that half, since every skipped row is `pending` by then. With it removed, `tests/test_fx_gate.py` and all `tests/test_propose_*.py` still pass (774 tests). `docs/design/architecture/05-building-block-view.md:1789` ("or skipped or rejected") describes the same case. It is harmless and does not justify another round.

<!-- pdca:leaf-complete -->
