# Security review (advisory): mined-rule staleness (#243, iteration 2)

**Attacker-reachable inputs this diff touches:** counterparty memo text, which reaches the rule candidate file as the quoted `match` column through the corpus export (threat model, *Where untrusted input enters* item 1), and the candidate file as handed back to `rules accept` (item 5's class: the user's edits are trusted, but the file's structure must come from the parser). The other changed inputs are trusted under the threat model: the review file's decisions as `decide` parses them, the staging store, and the user's rules file. No path touched here reaches the ledger, the model adapter, paperless or a log.

## Findings

None at any severity on the threat model's scale. The new paths stay advisory: `propose` does not consume the stale set yet (#232), so no row's pre-marking changes in production.

## What I checked

- **Memo text cannot forge or move the new `stale:N:C` column.** `_LINE` (`src/autobook/pipeline/rule_candidates.py:100-105`) adds an optional thirteenth column after the check value, and `_parse_line` uses `fullmatch` (`:416`). The `match` column is a JSON string with `"` and control characters escaped, so a memo can't close the quote and add a column. The flag is part of the digest only when it is present (`:886`), so adding, removing or changing it fails the check. The test `test_a_flag_that_is_taken_away_or_changed_by_hand_refuses_the_file` covers this.
- **A replayed or edited offer can't lift a suspension or bring a deleted rule back.** `_offered` (`src/autobook/pipeline/rule_accept.py`, the patch's `_offered` hunk) runs inside `_plan`. `_commit` calls `_plan` under `BEGIN IMMEDIATE` with `_Records.of(store)` (`rule_accept.py:495-496`). For each decided stale line it checks, in order:
  - the rule is still in the file;
  - `N` equals the live acceptance count;
  - `C` equals the live correction count;
  - the rule is still stale;
  - the target is the mined one;
  - the rule is equal field for field apart from `auto`, `held_out` and `mined_cutoff`.

  Each failed check aborts the whole file with exit 5. A re-acceptance appends nothing (`plan.added` is empty), but `target.check(b"")` and `target.check(plan.added)` still run whenever anything is accepted (`:498-506`). So the rules file must still hold the bytes that were read up to the last call before `COMMIT`. A rule deleted or edited after the read therefore gets no record.
- **The baseline matches `C`.** `record_acceptance` takes the baseline from `rule_corrections` inside the same transaction, through a `COALESCE` subquery in `staging.py`. That count was just compared equal to `C` under the same lock. `suspended` is set when the re-accepted numbers miss the header's bars (`rule_accept.py:552-553`), so a re-acceptance can't make a rule trusted on numbers below the bars.
- **`auto` is never raised.** Re-acceptance never writes the rules file, and `not_auto` only lowers `auto`. The one new message (`notes`, `cli.py:612-613`) names `mined-<candidate ID>`. The candidate ID is a SHA-256 digest prefix (`rule_candidates.py:201-216`), and `_check_lines` requires it to equal the line's own computed ID. So the note can't carry a token, memo, creditor ID or account.
- **Counting in `decide`.** `_corrections` runs before `_write` and inside `decide`'s existing transaction, and the count is written by the same `_write` (`src/autobook/pipeline/decide.py`, the `_corrections`/`_write` hunk). On a store older than version 4, a rule correction raises before anything is written (exit 2), so no correction is recorded without being counted. `--check` refuses the same way and writes nothing. The count only goes up: `count_corrections` does an insert, or `corrections + 1` on conflict. No new writer is added.
- **Money, ledger, boundary, privacy:** no monetary path, ledger write, `beancount` import, model-adapter or paperless code is touched. `Fraction` moved into `Bars.met_by` for the precision bar; it is not money. The new test fixtures are literal synthetic TOML and `sqlite3` seeds (I spot-checked `tests/test_rule_staleness.py` for IBAN-shaped strings and decimal amounts; none found).
- **The test covers the hostile cases, not only the friendly path:**
  - a saved offer older than the current acceptance (`:590`);
  - an offer saved before a further correction (`:610`);
  - an offer for a rule deleted from the file (`:642`);
  - a rejection on a replayed offer (`:660`);
  - a stale offer with an edited target (`:674`);
  - a rule changed in the file (`:712`);
  - a rule the file marks `auto = false` (`:742`);
  - older-store refusals (`:775`, `:840`).

  C4-verify shows these red without the production hunks and green with them (`gate-logs/C4-verify.log`: 51 of 667 failed without the fix).
- **Not raised, by the rubric:** the check value has no key, so a user could recompute it after adding a `stale:N:C` flag by hand to an old unflagged line. The threat model already documents the value as catching "an editor's slip; it is not a signature", and the user editing their own candidate file is trusted intent. The forged `N` and `C` would also have to equal the live counts under the lock.

<!-- pdca:leaf-complete -->
