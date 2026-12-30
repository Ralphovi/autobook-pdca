Attacker-reachable inputs this diff touches: OFX memo text (it picks the rule or kNN neighbour, so the destination the gate judges), OFX line amounts, dates and currencies, ledger entries and `open` directives saved by other writers, and the review file as handed back.

**No Critical, High or Medium finding. One Low note, and nothing that needs the human.**

## Findings

- **Low** (my judgment: the threat model's scale does not list resource exhaustion) — `src/autobook/pipeline/disposition.py:560`: **many equal-amount lines make `propose` slow.**
  - *Input and who controls it:* the number of lines with one amount. A counterparty can raise it by sending many tiny payments. The user must also have one free entry in the ledger that fits them, and the gate must hold either that entry or the lines' own destination.
  - *What goes wrong:* each round lets one line take the entry, drops it, and searches **every** remaining line again. With `k` such lines there are `k + 1` full searches, inside the store transaction. `out_of_scope` rows stay pending, so the cost returns on every later run while the entry still fits them.
  - *What shows it:* I ran the real `match_existing` in a copy of the loop, with synthetic stand-ins for the contract objects. I did not run it through the CLI.

    | Equal-amount lines | Other lines | One search | The loop |
    |---|---|---|---|
    | 20 | 2000 | 0.16 s | 3.4 s |
    | 200 | 2000 | 0.19 s | 35 s |

  - *Effect:* a delay only. The loop always ends, because every round drops at least one row, and no booking is wrong.
  - *Possible fix:* in later rounds, search again only the lines that share account, currency and amount with a dropped one. I have not tagged this for a rebuild, since ordinary statements stay far below these numbers.

## What I checked, with no finding

- **Approving a held posting.** `_gate` (`src/autobook/pipeline/review_parser.py:886`) runs on every create marked `a` that is not `applied`, over split parts too, summed per account. An excluded leg refuses the whole file. A typed account of unknown currency that the review did not show gets no approval. The refusal compares against the live chart and staging's currencies, not against text in the file.
- **Creating beside an entry that waits for the user.** `match_held` is read from staging, not from the review (`review_parser.py:959`), so an older review cannot get past it. This covers conversions the search itself queues. A row with several candidates can still be created beside them; the patch states that limit (#299) and did not introduce it.
- **Stale reviews.** A changed gate result raises the revision (`src/autobook/staging.py:1359`). The one exception is `match_held` on a row the gate never saw, and `decide` still refuses that row.
- **Memo text steering the gate.** A memo can only select among the user's own rules and accounts. A destination discarded for its currency is used as evidence for the gate and is not staged as `proposed_account` (`src/autobook/pipeline/rules.py:806`). An ambiguity flag still turns a memo-pattern rule into a guess.
- **Forged review rows.** The new comments are fixed text, or account, currency and result passed through the existing escaping. No memo reaches them. `may_premark` refuses any row with a held leg (`src/autobook/pipeline/review_file.py:321`).
- **Out-of-scope rows.** They reserve nothing, are left out of the review and of `status_counts`, and are reported on standard error rather than silently queued.
- **Privacy.** The new `propose` notes hold counts only (`src/autobook/cli.py:514`), and the `decide` notices hold a row ID and fixed text. Nothing new reaches a model backend.
- **Money.** The gate sums integer cents or `Decimal`; no float.
- **Tests.** `tests/test_fx_gate.py` covers the unfriendly paths: typed-over accounts, split parts, a ledger changed after the review, hand-booked conversions, removed sources and flagged memos. Its data is invented.

## Limits of this review

I read the code and ran only the timing above. The full suite was not run here, because `beancount` is not installed in this sandbox. For test results I relied on the frozen logs: `gate-logs/C4-ci.log` (3963 passed) and `gate-logs/C4-verify.log` (1148 passed with the fix, 161 failed without it).

<!-- pdca:leaf-complete -->
