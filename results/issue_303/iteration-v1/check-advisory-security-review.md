# Security review: issue 303, drop `x` for bank lines

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, input 5): its status characters, and the counterparty memo text echoed beside them. The version 7 upgrade also rewrites rows that staging already holds; no outside text steers it.

## Findings

- NEEDS-HUMAN [impl] — **Unrated (documentation; no harm on the severity scale).** `.oss-scanner/threat_model.md:51`, `:66`, `:962`. The threat model says "each change that lands code updates this file to describe the code", and this patch leaves it unchanged (gate T2 flags the same). Three statements are now false:
  - `:51` says the store is "at schema version 6"; `src/autobook/staging.py:122` makes it 7.
  - `:66` says an older store "(version 1 to 5) is upgraded in place, additively". Version 7 is the one step that is not additive: it changes the status, and for a `chosen` match the claim, of every `rejected` row (`src/autobook/staging.py:311-316`).
  - `:962` lists the user's "reject" among the trusted decisions in the review file. `decide` now refuses it (`src/autobook/pipeline/review_parser.py:348-349`).

  Nobody controls this as an input. What goes wrong is that a later review relies on "additively" and misses that an upgrade can release a claim. To see it: open a version 6 store that has a `rejected` row with a `chosen` match, using `staging.open_store()`. The row comes back `skipped` with `matched_entry` NULL, as `test_opening_an_older_store_makes_its_rejected_rows_skipped_once` asserts. Fix: update those three passages.

No Critical, High, Medium or Low finding.

## What was checked

This was done by reading the source and the frozen gate logs. I ran no tests myself.

- **Forged or shifted rows.** `x` is judged only as the parsed status column, by `_check_status` (`review_parser.py:342-351`), so an `x` inside a memo is not read as a status. The rest of the row parsing is unchanged.
- **Leaks in the refusal.** The message is the fixed text `_NO_REJECT` plus a line number, with no memo, account or amount. The whole file is refused, and the tests assert that the store stays byte-identical for all 7 offers in all 6 statuses.
- **Booking without approval.** No offer gained a status: `_STATUSES` only loses `x`. A `rejected` row given to the renderer now raises an error (`review_file.py:494-495`), so it cannot fall through to an offer that takes `a`. `review-file` lists `pending` rows only, so normal use does not reach that error.
- **Double booking after the upgrade.** An upgraded row is `skipped`. The next `propose` returns it to `pending` with a new revision and no match (`staging.py:1433-1460`), so an older review cannot approve it from then on, and it still needs a fresh `a`. Between the upgrade and that `propose`, an older review can still approve the row. The base allowed that for a `rejected` row too, and it takes the user's own `a`.
- **Crash or re-run during the upgrade.** The row change and the version number are written in one transaction (`staging.py:775-776`, `:783-803`), and the version is read again under the lock. A crash leaves either the old state or the new one, and a second open changes nothing. The rollback inside `rules accept`'s transaction is tested.
- **Relinquished entries.** `resolve --reject` is not built, so no store can yet hold a `rejected` row that this step would wrongly revive. `_SCHEMA_7` runs without a version guard (`staging.py:802`), which is correct while 7 is the latest version. Whoever adds version 8 must guard it, or it would revive entries the user had taken over.
- **Unverified rows.** Any edit is refused, and no review file can now give up such a claim. That moves to `resolve --reject`, as the brief's decision 1 records. No code sets `unverified` yet.
- **Money, model adapter, paperless, ledger writes.** The source changes touch none of these.
- **Test coverage.** The tests cover the refusal paths as well as the friendly one. Gate C4-verify was red without the fix (63 of 1666 failed) and green with it. The fixtures I read are synthetic.

<!-- pdca:leaf-complete -->
