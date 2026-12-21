# Security review (advisory): issue 243 / mined-rule-staleness

**Attacker-reachable inputs this diff touches:** one. Counterparty memo text (threat model *Where untrusted input enters*, item 1) now travels a second way into the rule candidate file. It goes from staging's `raw_memo` through the normaliser into the `# disagrees` comments under a stale rule's line (`src/autobook/pipeline/rule_staleness.py:139-149`, `src/autobook/pipeline/rule_candidates.py:350-352`, `:391-394`). The other inputs the diff reads are trusted under the threat model:
- the user's review decisions (`decide` correction counting);
- the user's candidate file and rules file (`rules accept`);
- the private staging store.

They matter only for the accident class: a bad acceptance or a crash lifting a suspension on numbers that never saw a correction.

## Findings

No findings on this diff. Each item below names what I checked and where.

- **The memo reaching the candidate file (input 1, controlled by the counterparty).** The token is cut to `_SHOWN_TOKEN` (500), then written by the existing `_quoted` (`rule_candidates.py:295-300`). That is a JSON string with every unshowable character escaped, the same path the corpus's `disagrees` rows already use. A line of 500 characters at about 6 bytes per escape stays under the parser's 8192-byte line limit.
  - `render` reads its own output back (`rule_candidates.py:399`). A memo therefore cannot add a line, a column, a candidate or a `[[rule]]`.
  - The test is adversarial, not friendly-path: `tests/test_rule_staleness.py::test_a_hostile_memo_from_staging_stays_one_comment_line` (patch.diff:2869). It feeds `"`, a newline, a fake `[[rule]]`, U+2028, CR, U+0085, tab, U+202E and DEL. It asserts there is one line and one comment, that no raw control character is present, and that the file round-trips. No finding.
- **The privacy of messages naming a rule.** `trial mine` stderr notes name only IDs that fullmatch `mined-<16 hex>` (`is_rule_id`, `rule_candidates.py:237-241`; `_not_offered`, `trial.py`). All other stale IDs are reported as a count. `_rejected` names only IDs derived from `candidate_id`, which are always hashes. The `rules accept` notes (`rule_accept.py` `_notes`) use `rule_id(line.candidate)`, which is also a hash. Every refusal text is a fixed constant with a line number. No memo, account, token or creditor ID reaches stderr. No finding.
- **Lifting a suspension without measuring the correction (accident class; the invariant of this brief).** I walked each path back to auto-in-force. Each is closed:
  - An unflagged `a` with any counted correction is refused before the rules file is consulted (`rule_accept.py` `_plan`, CORRECTED_SINCE), so deleting the rule and replaying is closed.
  - A flagged line is refused when N or C is no longer current, the rule was deleted after acceptance, a rule field changed, the target was edited, or the bars are below the latest acceptance's (`_check_offer`, compared as `Fraction`).
  - `stale:0:C` with C > 0 never lifts, and appends `auto = false` (`_lifts`, and `corrected_first` from `first_baseline`).
  - All of these are decided again under the `BEGIN IMMEDIATE` lock (`_commit` → `_plan(..., _Records.read(store))`), so a `decide` that lands between `trial mine` and `rules accept` is caught as CORRECTED_AGAIN.
  - `candidate_id` hashes the mined destination (`rule_candidates.py:218-229`), so "disagrees with target" in `rule_staleness.corrected` is measured against the rule's own target.
- **Recording a correction without counting it.** `decide._counted` runs before `_write` and also under `--check`. On a store below v4 it raises a fixed-text `StoreError`, which `cli.py:537-538` maps to exit 2 before any write. The count is incremented in the same transaction as `decide_row` (`staging.py:1091-1100`, an upsert that only grows). The `before == saved` comparison uses the same list form on both sides (`decide._plain`, `decide.py:349-353`, and `json.loads`), so an unchanged re-save is not double-counted and a changed correction is never missed. No finding.
- **Read-only claims.** `trial mine` and `stale_rules` open the store with `open_current` and only `SELECT` (`rule_records`, `rule_corrections`, `rule_corrected`). The `rules accept` upgrade to v4 happens inside its record transaction. No ledger file is touched by any changed path, and no money path, `beancount` import or new process start is introduced. No finding.
- **Out of scope / known:**
  - A same-key candidate with a new destination gets a new ID and is offered unflagged with fresh numbers. The brief places this (`rules-disagree`) out of scope.
  - Renaming a rule, or removing `created-by = "mined"`, escapes staleness only by the user's own trusted edit of the rules file.
  - The check value is unkeyed. The threat model says it "catches an editor's slip; it is not a signature", and the candidate file is the user's.
  
  None of these is raised.

Gate evidence: `check-gates.json` shows C4-ci, C4-verify (68 of 679 failed without the fix, green with it), C4-testenv-collect and T2-threat-model all passing. `.oss-scanner/threat_model.md` and chapter 14 are updated for schema v4, the stderr notes, the flagged re-offer and staging memos reaching the candidate file (item 1). I read the patched `threat_model.md`, and its text matches the code paths above.

<!-- pdca:leaf-complete -->
