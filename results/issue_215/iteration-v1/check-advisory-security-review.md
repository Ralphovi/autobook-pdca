Attacker-reachable inputs touched: none. No attacker-reachable input touched: the patch changes only `docs/design/specs/review-file/v1.md`, so no parser, ledger writer, model adapter or other runtime path changes.

No findings.

What I checked, because the spec governs how a user-edited review file is decided:

- With the orphan exit-5 cells gone, a saved review can record a create over a `chosen` match whose entry was edited afterwards. This needs the user's own `a`, and nothing is written at `decide`. It is consistent with 0005 §8.2, *A matched entry that changes* (`docs/design/proposals/draft/0005-beancount-ledger.md:1516`). I found no new route to a booking without approval. This was a reading of the spec, not a run, and I did not read the whole diff, including most of the case table.
- `src/autobook/pipeline/decide.py:160` and `:201` still implement the rebind and orphan states that the spec now calls unreachable. The brief puts that code out of scope as a follow-up for the human to file, so it is not a finding against this diff.

<!-- pdca:leaf-complete -->
