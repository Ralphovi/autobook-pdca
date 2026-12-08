# Adversarial review — issue 31 / staging-dedup-and-overlap (iteration 3)

**Verdict: I tried to refute the fix and could not.** I found no concrete failing case for the two round-2 fixes or for the code kept from earlier rounds. No NEEDS-HUMAN items.

## Evidence — re-run and attacked

- **Green reproduced.** I copied `$PDCA_TARGET` into a scratch directory, synced its dependencies offline and ran `tests/test_staging.py`, `tests/test_admission.py` and `tests/test_balance_chain.py`. Result: 433 passed, matching `gate-logs/C4-verify.log` (green 433/433, red 80 failed).
- **The red leg alone doesn't prove the round-2 fixes, so I mutated them.** Many red-leg failures happen only because the reason text changed ("overlaps an admitted statement" became "overlap with an admitted statement is incomplete"). That alone says nothing about the round-2 logic, so I broke each fix in turn on the patched tree:
  - **M1:** removed the synthesised-key guard in `src/autobook/pipeline/admission.py:1119`, leaving `line.key in held or identified`. This fails `test_a_line_staged_before_the_source_turned_to_bank_ids_is_not_staged_again` (`tests/test_staging.py:510`).
  - **M2:** removed the `line.key in held` clause at `admission.py:1119`. This fails `test_where_neither_carries_a_currency_a_carrier_holding_its_line_settles_it` (`tests/test_staging.py:358`) and `test_an_observed_line_a_carrier_holds_rejects_no_statement_without_one` (`tests/test_staging.py:373`). These are the two adversary probes that the round-2 sign-off required to be admitted.
  - Both fixes are therefore pinned by tests that go through the production `propose` path. Neither is a tautology or a test-only copy of the logic.
- **The flaky C4-ci attempt is not caused by this diff.** The first attempt failed at `tests/test_balance_chain.py:320` (`test_every_admitted_statement_whose_recheck_fails_is_named`). That line is unchanged by the patch. It sorts tuples that contain sets by `str()`, and the text of a set depends on the hash seed.
  - I ran the test with `PYTHONHASHSEED` 0–150. The patched tree fails at seeds 29, 52, 58, 80, 87, 96, 121, 128, 142 and 148. The base (patch stashed) fails at exactly the same seeds.
  - So the flake predates the patch, and passing on the re-run is legitimate. If anyone wants it fixed, it belongs in its own issue, not this diff.

## Attacks on the fix that did not land

- **ID-mode change on a carried currency** (`admission.py:1089-1096`). With bank IDs, the both-ways rule compares keys. An admitted line keyed `checksum:ordinal` never equals a new FITID, so any shared-day line in a carried currency rejects (fails closed) instead of staging the line twice.
- **USD carrier plus EUR observer after a switch to bank IDs.** Statement C carries USD and statement O is EUR; both hold line X under synthesised key K. An O re-export now arrives with FITID F-1.
  - The pair (re-export, O) passes, because K is held by a carrier.
  - The pair (re-export, C) then compares `{F-1} <= {K}` and fails. The statement is rejected, so X is not staged twice.
- **Count-aware dedup through `held`** (`admission.py:959-1010`, `:1061-1070`). Suppose the incoming observer has X twice and the carrier holds X once. Dedup gives the second X a new, unheld key, so `_told_apart` rejects it.
  - The pair against the carrier also compares 2 ≤ 1 and fails.
  - When a carrier holds X twice, both keys are held and the statement is correctly admitted.
- **An unheld observed line in an admitted statement.** For example, a USD line on a day no carrier covers. It still rejects every later overlapping statement, even one with no USD line.
  - That is the narrowed rule the human chose in round 2 ("fail closed only when no carrier covers it"). It is not a new defect.
- **Bank IDs where neither statement carries the currency** (`admission.py:1119`). An observed line in an admitted statement that the incoming bank-ID statement lacks is accepted. `tests/test_staging.py:487-498` asserts exactly this behaviour.
  - Round 2 kept the bank-ID shortcut and only restricted it for lines staged under synthesised keys, so this is settled. It is also no risk of double-booking.
- **Spotting synthesised keys by their shape** (`admission.py:132`). `_key` (`admission.py:1266-1271`) always writes a lower-case SHA-256 followed by `:ordinal`, so a synthesised key always matches the pattern.
  - The only possible mistake goes the other way: a bank FITID that happens to look like a synthesised key would be treated as unproven and rejected. That is the safe direction.
- **Balance check counting each line once** (`admission.py:588-594`). Lines are de-duplicated by key, and only across statements that carry the currency.
  - Bank-ID reuse requires the same date, amount and currency (`_dedup`, `CONFLICTING_LINE`).
  - Synthesised reuse requires the identical tuple.
  - So a key cannot carry two different amounts or days into the sum.
- **Schema upgrade** (`src/autobook/staging.py:315-340`). It runs under `BEGIN IMMEDIATE`, checks the version again after taking the lock, only adds tables and columns, and rolls back on any error. The new `disposition` and `match_source` CHECK constraints accept NULL, so existing rows in a version-1 store stay valid.
- **`withdraw` deleting a reused proposal** (`staging.py:604-618`). It is only called for a periodless source's first call (`admission.py:322`). There, `_dedup(..., ())` either stages every line as new or rejects: a repeated bank ID always falls on a different day and hits `CONFLICTING_LINE`. So no proposal belongs to two statements in that path.

## Where the reviewer might have rationalised

- Nowhere that changes the verdict. `check-gates.json`'s "red without the fix (80 of 433 failed)" overstates how specific the evidence is, because part of the red comes from the renamed reason string. The mutations above close that gap, and each round-2 fix has a test that goes red without it.

No NEEDS-HUMAN findings.

<!-- pdca:leaf-complete -->
