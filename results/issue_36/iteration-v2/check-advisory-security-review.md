**Attacker-reachable inputs this diff touches:** the staged line's date, amount and currency (converter/driver); the ledger entries and their `autobook-id` metadata, through the `existing` contract (the ledger's other writers). No memo, document, credential or model output reaches the new code. Nothing calls `match_existing` yet; the wider `Store.claims()` is live through `decide`.

## Findings

- NEEDS-HUMAN [human] — **High once #232/#38 call the search (latent today); `src/autobook/pipeline/correlator.py:116`: the hard hold of an `unverified` row is lost when its entry loses its `autobook-id`.**
  - **Input and who controls it:** the `autobook-id` line on an entry Autobook wrote, which the user, an editor or a load-time plugin can remove. No attacker is needed.
  - **What goes wrong:** the hold compares only the claimed key with the candidate's current key and hash. Once the ID is gone, the creator's claim resolves to nothing, and the entry looks like a free hand-written one. Both a transfer's second side and another line of the creator's own account then match it automatically. Proposal 0005 §8.2 says the opposite: "an edit, a removed `autobook-id` or a lost identity never releases it — while it cannot be located, every possible counterpart waits". In the creator's own account, a second real payment of the same amount would be absorbed by the first one's entry.
  - **Shown by** (run against the target with the real reader and store): take the module's `_transfer(world, "unverified")`, rewrite the entry without `autobook_id`, then call `world.search(first_b, second_a, unverified=(created,))`. Both lines return `match_existing` with the content hash; both should be `queue`. With the ID present, the patch's own test shows `queue` for the second side. No test covers the removed ID.
  - **Why a human:** the brief defines this hold only as `claims` joined to `unverified`, which the patch implements. §10.4 leaves the covered "footprints" to the recovery specification. Decide whether to queue here whenever an `unverified` claim by ID is absent from `existing.ids` (that list is ledger-wide, so this needs no contract change), or to track it as a precondition of #232/#38. A hash claim that no longer resolves cannot be detected from today's inputs. If deferred, `.oss-scanner/threat_model.md` (*Correlation pass*) should state the limit; it currently describes the hold without it.

## Notes for the callers (no action needed in this patch)

- **Low, `src/autobook/pipeline/correlator.py:167`:** a line dated within five days of `0001-01-01` or `9999-12-31` raises `OverflowError`, not the documented `ValueError`. A broken converter could send such a date, and the OFX date parser accepts any valid calendar date. The caller has to compute the same window to build its request, so #232 must handle it first.
- **Stale claims, `src/autobook/pipeline/correlator.py:104`:** a pending line that now matches another entry still holds its earlier staged claim for the rest of the call, so a later line can get "no match" for the entry just released. I reproduced this with stub contract objects. It follows the brief's definition of a claim, but #232 should record the new result and search again before treating "no match" as a reason to create.

## Checked, no finding

- **Copied IDs:** the duplicate-ID hold reads the ledger-wide count and also covers claimed candidates, so a copy no longer hides behind the original's claim.
- **Identical entries:** a copy left over beside a claimed entry queues as ambiguous, including where one row holds both a hash and an ID claim on one entry.
- **Scoping:** claims are per source account and currency, and a row's own claim neither excludes nor holds its candidate.
- **Window and bookmark:** both are applied inside the function, and an uncovered window raises an error instead of returning "no match".
- **`Store.claims()`** (`src/autobook/staging.py:829`): at most one tuple per row, match claims unchanged, values bound as SQL parameters. The gap for a creator row decided in the same review file is already on #229 and is not raised again.
- **Money:** cents stay integers and net movements are compared as `Decimal` made from text; no float.
- **Privacy:** queue reasons and the error message are fixed text; the new tests use synthetic data.
- **Cost:** quadratic in lines per call. 8,000 lines took 2.7 s with empty candidate lists, which is not out of proportion for a statement.
- **Boundary:** no `beancount` import and no write in the search.

<!-- pdca:leaf-complete -->
