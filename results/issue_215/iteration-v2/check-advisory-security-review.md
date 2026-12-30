Attacker-reachable inputs touched: none in code. **No attacker-reachable input touched**: `patch.diff` changes only the draft spec `docs/design/specs/review-file/v1.md`, so no parser, ledger, model or paperless path behaves differently.

The spec does set the rules for the saved review file and for ledger entries the user edits, so I also checked whether removing the orphan, rebind and pause rules lets a decision through without approval. No finding. Line numbers are in the patched `docs/design/specs/review-file/v1.md`. These are readings of spec text, not tests of running code.

- **`a` after a matched entry is edited** (`:356-361`, `:931-942`): for a `search` match with no line left to hold it, `a` decodes as a create. G3 still refuses that on a `pending` or `approved` row where neither the account nor a split destination was typed over.
- **Older file saved after the edit or a deletion** (`:890-930`, C200, C221): G2 refuses a `confirm` or `match` whose identity no longer resolves. A held match now needs at least one resolving entry as well as at most `count`, so deleting every copy cannot pass an upper-bound-only check.
- **Re-review after the edit** (`:951-960`, C222): no `m` is pre-marked and the row line is `?`. Saving unchanged withdraws the match and books nothing. Taking the edited entry needs an explicit `m`, where the offer allows it.
- **Other decisions** (`:798-806`): on an `applied` row, `skip`, `reject` and a changed `create`, `confirm` or `match` still exit 5. The removed orphan repair was an exception to that, so none replaces it.
- **Note, not a finding:** the built code (`src/autobook/pipeline/decide.py:208-345`, `review_parser.py`) still carries the orphan and `rebound` states. This diff does not change it. `decide.py` reads no ledger, so the ledger half of G2 described above is not enforced there.

<!-- pdca:leaf-complete -->
