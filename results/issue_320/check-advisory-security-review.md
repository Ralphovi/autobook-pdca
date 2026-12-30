# Security review (advisory)

**Attacker-reachable inputs this diff touches:** OFX line dates, amounts, currencies and memos (counterparty, converter); ledger entries, `autobook-id` values and bookmarks (the ledger's other writers); the approved account or split of an earlier review file, now read by the pairing.

**No finding.** No NEEDS-HUMAN item from this lens.

## What I checked

Paths are under `$PDCA_TARGET`. "Probe" means I ran it through `cli.main` on synthetic data, with the shipped code.

- **A stale review approving a changed row.** `src/autobook/staging.py:1270` now raises the revision on a change of `matched_entry` or `match_source`. Probes: a review saved before the line was found in the ledger, and one saved before its other side made it "pending transfer", are both refused by `decide` with exit 3. Nothing was recorded.
- **Booking one movement twice.** I read the search, the pairing and the hold behind approved rows (`src/autobook/pipeline/disposition.py:326`, `:427`, `:479`) and the screen (`:499`).
  - The search leaves out only the claims of the open rows it decides again. Claims of approved, applied, chosen and rebound rows stay (`:357-361`).
  - A search or window the ledger does not answer raises an error; it does not count as "no match".
  - The cases I found where a second side is still a `create` are the ones the threat model hunk already lists as limits.
- **Marking `a` on a matched or paired row.** Probe: `a` on a matched row with no account typed is refused (exit 5). `a` on both sides of a pair is accepted by `decide`, but the review shows the second as queued, "pending transfer". Holding it back at apply is the writer's job (#38), as is a create typed over a match (settled in the brief, #299).
- **Memo text forging a review row or comment.** The new comment is a constant (`src/autobook/pipeline/review_file.py:92`), and the queue reasons this diff adds are fixed text. Probe: a memo with a line break and a fake row ID added no row.
- **Personal data in messages.** The new refusal is a fixed text raised `from None` (`src/autobook/cli.py:352`), so the exception's amount, file and line are not passed on. No log or model call is added.
- **Odd ledger content.** Probes: a non-Autobook or integer `autobook-id`, a duplicated ID, an elided amount, an empty transaction, a sub-cent amount, a `pad`, a cost posting, control characters in a payee or narration, and malformed bookmarks. None raised a traceback or produced a wrong match. The duplicated ID and the cost posting were queued. One file with a value-less `custom` directive next to a malformed bookmark was refused at load (exit 2), before the new code runs.
- **Resource use.** Probes: 4,000 distinct lines took 0.8 s (0.3 s before the patch); 2,000 lines against 20,000 entries took 2.2 s; 3,000 lines that all match took 3.7 s. Growth with the number of matched rows is worse than linear, but not out of proportion at these sizes.
- **Money, boundary, dependencies.** Amounts stay integer cents. The diff adds no `beancount` import outside the ledger package, no new program or connection, and no dependency.
- **Test coverage of the hostile cases.** `tests/test_propose_correlate.py` covers ambiguous and duplicated entries, approved first sides (split and typed over), removed and multi-currency sources, bookmarks and the refusal text. Its `propose` helper also asserts after each call that decided rows are unchanged and that no reserved line is itself to be booked. Its tests passed when I ran them. I did not run `tests/test_propose_classify.py`; the frozen `C4-verify` log shows both modules green (247 passed).

## Limits of this review

The writer is not built, so nothing here could be exercised as far as a ledger write. I judged proposals and staged approvals only.

<!-- pdca:leaf-complete -->
