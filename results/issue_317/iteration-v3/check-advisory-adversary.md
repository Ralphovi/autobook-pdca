# Adversarial review: issue 317, round 3 (advisory)

**Result:** the core claim holds. I could not refute the red→green evidence. I found two implementation defects at the edges of the fix, and one small comment regression that needs no action by itself.

## Findings

- NEEDS-HUMAN [impl] — **`src/autobook/pipeline/disposition.py:803` (guard at `:804-807`): a kept edit is queued as "ambiguous match" over two entries that both move the typed account and that other lines already match. Its transfer is then not paired.**
  - The second search runs over `decided`, which leaves out every match of this run. The `continue` that lets such a row go on ("it moves the typed account, but another row has it, as for any row") needs `match.candidate`. With two such entries the search returns no candidate, so the guard does not apply.
  - **Failing case, run against the patch:**
    - A has lines of -10.00 on the 3rd and 8th, and X on the 10th with a kept edit to B.
    - The ledger holds A→B entries of 10.00 on the 6th and 9th.
    - B's statement has +10.00 on the 3rd, 8th and 10th. A rule books the last one, Y, to `Expenses:Food`.
    - The four earlier lines are all `match_existing`, so both entries are taken.

    | | X | Y | Reservation |
    |---|---|---|---|
    | Kept edit to B | `queue`, "ambiguous match" | `queue`, "counterpart not bookable" | none |
    | Same data, but a rule proposes B | `create` | `queue`, "pending transfer" | held by X |
    | Kept edit, only one earlier transfer | `create` | `queue`, "pending transfer" | held by X |

  - The reason shown to the user is false, because neither entry is free. It also contradicts the patch's own text at `docs/design/architecture/05-building-block-view.md:1656`. X and Y can both be marked `a` in that one review; `decide` accepted both (exit 0).
  - **Possible fix:** in that second search, keep the claims of this run's matches whose entry moves the typed account, and leave out only the others. I tried this in a scratch copy: the case above then gives `create`, "pending transfer" and the reservation, and `test_propose_typed_over.py` and `test_propose_correlate.py` still pass (167).
  - `tests/test_propose_typed_over.py:448` covers two taken entries only where neither moves B. Add the case where both do.

- NEEDS-HUMAN [impl] — **`src/autobook/pipeline/decide.py:434-435`: withdrawing a repair turns `kept_edit` into `saved` on a row that is `applied`, and the next rebind then loses the edit and `proposed`.**
  - `withdraw_repair` sets the status to `applied`, so the result is not a kept edit. By the brief ("whenever it decides such a row and the result is not itself a kept edit") and the module docstring, the member must stay `kept_edit`. `_edit_history` (`:420-421`) reads `saved` only on a `pending` row, so it finds no history afterwards.
  - **Failing case**, from calling `_changes` and `_carried` in sequence on an `applied` matched row with `{"proposed": Food, "kept_edit": B}`:
    1. `rebind` keeps both members.
    2. `withdraw_repair` gives `{"proposed": Food, "saved": B}` with status `applied`.
    3. A second `rebind` leaves only the three rebind members.
    4. A second `withdraw_repair` gives NULL.
  - No command reaches this today, because `applied` rows and rebinds need #38 and #299. `decide.record` accepts these decisions already, and the patch handles `withdraw_repair` explicitly.
  - **The tests do not see any of the rebind carry-over.** Each of these three mutations passes `test_propose_typed_over.py`, `test_decide.py` and `test_propose_correlate.py` (274 tests):
    - `withdraw_repair` removed from the condition at `:434`;
    - `_rebind(row)` replaced by `{}` for `reject` at `:442`;
    - the branch at `:446-447` limited to matches, so that a rebind drops the record.
  - The brief requires that a rebind keeps `proposed` and `kept_edit`. Only a confirmed match is tested (`tests/test_propose_typed_over.py:933`). A rebind and its withdrawal need a test through `decide.record`.

- **Note, low, not worth a round by itself:** `src/autobook/staging.py:612`. `holds_typed` is true as soon as an edit is kept, also before `propose` has proposed it. If `review-file` runs in between, X still shows `Expenses:Food`, which rule R did propose, but the `rule grocer` comment is gone (`src/autobook/pipeline/review_file.py:792`, `:816`). The base shows it. The reason given at `05-building-block-view.md:1842` ("neither proposed it") is not true in that state. If this is changed, such a row must still never be pre-marked.

## Attempted and not refuted

- **Red→green evidence.** I reran it in a scratch virtualenv with beancount 3.2.3. With the patch, 59 of 59 pass. On an export of the base commit, 59 of 59 fail inside the test bodies, on assertions or on a NULL `human_correction`, with no import or collection error. The tests run the real commands through `cli.main`. The exception is the match confirmation, which goes through `decide.record` as the brief allows.
- **Neighbouring tests.** `test_propose_correlate.py`, `test_decide.py` and `test_propose_classify.py` pass with the patch (354). I did not rerun the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **Strength of the new tests.** Seven of 13 mutations were caught: both ordering rules in `_given_up`, counting only typed-over rows, `Store.corrected`, `holds_typed` after an edit is taken back, the every-account rule for splits, and the multi-currency reason. Six survived. Three are the rebind ones above. The others are the `continue` at `disposition.py:805`, the `configured` check at `:813`, and the `rule_id` half of `review_file.py:816`; I found no wrong result behind these three alone.
- **Edit history.** Approving the old account before `propose` runs and then withdrawing brings the edit back, and the count stays 1. Marking `s` after typing the old account back records the account the row shows, as the brief defines `saved`.
- **Single taken entry.** One entry that moves B and is matched by an earlier line leaves X as `create` with its reservation, as for any row.

<!-- pdca:leaf-complete -->
