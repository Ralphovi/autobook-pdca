# Security review (advisory)

**Attacker-reachable inputs this diff touches:** OFX line facts (amount, date, currency and memo, from a counterparty or the converter). They now decide the ledger search, the transfer pairing and the screen, and a memo can choose the rule that names the destination. The ledger's other writers (hand-booked entries, plugin output) now feed `Reading.existing` too. No model, paperless, credential or ledger-write path is touched.

## Findings

- NEEDS-HUMAN [human] — **High on the threat model's scale (a transfer booked from both statements); for now only a proposal, as no writer exists.** `src/autobook/pipeline/disposition.py:400` (`matched`, which takes the row out of the pairing at `src/autobook/pipeline/correlator.py:371`).
  - **Input and who controls it:** the posting dates in two honest statements, plus a transfer the user booked by hand. No attacker is needed.
  - **What goes wrong:** when one side matches the hand-booked transfer, it leaves the pairing. The other side is more than five days from that entry, so its own search finds nothing. It becomes a clean `create` for a transfer the ledger already holds. The screen cannot catch it, because a hand-booked entry has no `autobook-id`. The review shows no warning on that row, and `a` approves it.
  - **Reproducer (run, using the helpers of `tests/test_propose_correlate.py`):** `world.book(4, (A, -10000), (B, 10000))`, then propose `("TOSAVE ONE", -10000, 5)` on A and `("FROMCHECK ONE", 10000, 10)` on B. A's line is `match_existing`. B's line is `create` to `Assets:Checking`, and `decide` approved it.
  - **Controls:** with no hand booking, B's line is "pending transfer". With the entry dated the 5th, both sides match. So booking the transfer by hand removes a protection the pairing would have given.
  - **Not covered by the documented limit:** `.oss-scanner/threat_model.md:648` and `docs/design/architecture/05-building-block-view.md:966` accept this only where the matched entry "does not move the other account". Here it does move B. No test covers the case; `tests/test_propose_correlate.py:804` covers only an entry booked to an expense account.
  - **Decision needed:** the correlator's contract says a matched row is never paired, and `correlator.py` is out of scope beyond its docstring. Either queue a pending row that would reserve the line of a matched row whose entry also moves the pending row's account by its amount (possible in `disposition.py`), or accept the case and widen the documented limit, with #38's second check in mind.

## Checked, no finding

- **Double proposals between staged lines.** I ran 400 randomised three-step sequences over two accounts, with splits, random approvals and typed-over accounts. No pending `create` ever moved an account for a line that an approved row or another `create` already books, leaving out matched rows (the finding above). With `_behind_approved` disabled, 8 of 80 sequences failed, so the check can detect the fault.
- **Memo text and the review file.** The new comment (`src/autobook/pipeline/review_file.py:92`) is fixed text. A memo that imitates it changed no row, and the matched entry's narration did not appear in the review.
- **Stale approvals.** A change of `matched_entry` or `match_source` raises `revision` (`src/autobook/staging.py:1270`), so an older review cannot approve the row. `classify_row` is given only rows from `open_proposals`, which leaves out approved, `chosen` and `rebound` rows.
- **Error text.** `_existing` (`src/autobook/cli.py:352`) replaces the exception's words with a fixed message. The bundle's tests cover both calls to it, and that staging is left unchanged.
- **Odd values.** An amount of -2**63 cents and one of 2**63-1 do not stop the run. A statement in the malformed currency `X.` is rejected at admission, before the search.
- **Resource use.** 4,000 lines took about 1.5 s with transfers on both sides, and 6.2 s against a 5,000-entry ledger. 2,000 lines that each match an entry took 1.6 s. Nothing is out of proportion to the input.
- **Money and boundary.** Amounts stay integer cents, and the pipeline still imports no `beancount`.
- **Known limits, not raised again:** `a` typed over a matched row (#299, #38), an account typed over that is not searched (#317), and `queue` instead of `out_of_scope` (#128).

The shipped `tests/test_propose_correlate.py` passed in my own environment, as did every probe above except the one that shows the finding.

<!-- pdca:leaf-complete -->
