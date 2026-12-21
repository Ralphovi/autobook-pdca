# Security review (advisory): issue 243 / mined-rule-staleness

**Attacker-reachable inputs this diff touches:** counterparty memo text (threat model *Where untrusted input enters* item 1). It now reaches the candidate file from a second place: staging's `raw_memo`, through `Store.rule_corrected` → `rule_staleness.corrected` → `rule_candidates._disagrees`. Inputs that are trusted or local also pass through the diff: the review file handed back (item 5, the user's own intent), the candidate file handed back (the user's own edits, bound by a check value) and the user's rules file. **No ledger write path is touched.** No `book/` code changes, the writer is not built, and nothing here reaches a model backend, paperless or the network.

## Findings

No security finding.

## What I checked

- **Memo → candidate file (item 1).** `src/autobook/pipeline/rule_candidates.py:350` writes the staging token through the same `_quoted` (`:293-298`) as the corpus rows. That is JSON with every `_UNSHOWABLE` character escaped, and the token is cut to `_SHOWN_TOKEN` = 500 (`:94`).
  - Worst case is 500 unshowable non-BMP characters, written as about 12 bytes each, so about 6 KB. That is under the 8192-byte line limit, so a memo cannot make `render`'s self-parse (`:397`) refuse the run.
  - Comment lines are skipped by `parse` (`:433`), so a memo cannot add a line, a column or a candidate.
  - The patch's own test covers the hostile case: `tests/test_rule_staleness.py:724` puts a quote, `\n[[rule]]`, U+2028, CR, NEL, tab, RLO and DEL in the memo, and asserts one comment line and exactly one candidate.
  - The `saved` account shown there comes from a typed correction the parser already checked against the chart of accounts (trusted).
- **Privacy of the stderr notes.**
  - `trial.py` `_not_offered` names only IDs that pass `is_rule_id` (`rule_candidates.py:235-240`, a `mined-` prefix followed by a full hex match) and counts the rest. Test: `:975`.
  - `_rejected` names only IDs built by `_rule_of(candidate)`, which are always hashes.
  - The `auto = false` note in `rule_accept.py` `_plan` names `rule.id` built from the candidate ID, so it is a hash too.
  - No note includes a memo, token, account or creditor ID. The staging rows `trial mine` reads stay in memory, and only the normalised token reaches the 0600 candidate file.
- **A suspension lifted on evidence that never saw the correction (the invariant).** I checked whether an edit to the review file or the candidate file, or a crash, could get around it:
  - **Unflagged line.** It is refused on any counted correction, whether or not the file holds the rule (`rule_accept.py` `_plan`, `CORRECTED_SINCE`). The plan is decided again under `BEGIN IMMEDIATE` from `_Records.read(store)` (`_commit`). The kill-left and deleted-rule replays are tested (`:868`, `:895`, `:805`).
  - **Flagged line.** `_check_offer` binds N and C to the current counts. C is the monotonic counter, so a correction made after the offer refuses it. It also refuses a deleted rule, a rule changed in the file, an edited target (`_check_lines`) and bars lower than the latest acceptance's (`_as_strict`, compared as `Fraction`).
  - **Editing the flag.** Removing or editing the flag fails the check value, and `_aligned` keeps a split column from parsing as a flag (tests `:763`, `:775`).
- **Counting in `decide`.**
  - `_counted` (`decide.py:567-590`) compares the new `saved` value with the one `load_facts` read, inside the same transaction. Both sides are JSON lists (`_plain` `:349-353`, `_current` `:464-466`), so an unchanged re-save is not counted twice. The changed-columns filter drops it anyway.
  - `rule_id` comes only from staging (`CASE WHEN method = 'rule'`, `staging.py` `proposals`), never from the review file, so a memo or an edit to the review file cannot steer a count onto another rule.
  - On a store older than v4 it is refused before any write, under `--check` too (test `:1079`).
  - `count_corrections` uses an upsert that only adds.
- **Money, ledger writes, admission, double-booking, the import boundary, the model adapter.** The diff touches none of them. `Fraction` is used only for the precision bar, never on a monetary path, and amounts read from staging stay integer cents and are not used.
- **Trust assumption, not a finding.** `rules accept` takes the coverage and correct columns from the candidate file as written. The check value catches an editor's slip but is not a signature; that is 245/246's design and the threat model says so. The user who edits the file is trusted, and no untrusted party writes it.
- **Gates.** C4-ci, C4-verify (62 of 673 red before the fix, all green after) and C4-testenv-collect pass. T2 confirms both threat-model files were updated, and the `.oss-scanner/threat_model.md` text matches the code I read (schema v4, the stderr notes, staging memos reaching the candidate file).

<!-- pdca:leaf-complete -->
