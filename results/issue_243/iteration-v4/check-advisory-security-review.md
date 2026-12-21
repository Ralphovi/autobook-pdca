# Security review (advisory) — issue 243 / mined-rule-staleness

**Attacker-reachable inputs this diff touches:** counterparty memo text (threat-model entry 1), which now also reaches the rule candidate file from **staging's `raw_memo`** (`Store.rule_corrected`, `src/autobook/staging.py:765-776` → `rule_staleness.corrected`, `src/autobook/pipeline/rule_staleness.py:287-305` → `rule_candidates._disagrees`, `src/autobook/pipeline/rule_candidates.py:1043-1045` in the diff), and not only from the corpus export. Also the review file handed back (entry 5), whose typed-over accounts `decide` now counts against a rule. The candidate file handed back to `rules accept` and the rules file are the user's own trusted input. Their *structure* still matters, because a rule must not be lifted on numbers that never saw a correction.

## Findings

- NEEDS-HUMAN [impl] — **Low** (test gap on a newly attacker-reachable path) — `src/autobook/pipeline/rule_staleness.py:303-304` together with `src/autobook/pipeline/rule_candidates.py` `_disagrees`. A counterparty's memo stored in staging is normalised and written into the candidate file as a `#     disagrees` comment under a stale rule's line. The writer escapes it through the same `_quoted` helper as the corpus rows. That helper is tested with hostile memos in `tests/test_rule_candidates.py:636-709`, but only for **corpus** rows (`held_out_disagreeing`). Every staging-sourced row in `tests/test_rule_staleness.py` uses the friendly `MEMO = f"CRED+{CREDITOR} SVWZ+ABSCHLAG"` (patch.diff:1901). I found no defect: escaping is centralised and `render` round-trips through `parse`. What is missing is a test that holds this property on the new path, in case `_disagrees` or the staging path later stops sharing the helper. Suggested test: seed a pending `method = 'rule'` row whose `raw_memo` is `'EVIL" }\n[[rule]]\nid = "x\u2028\u202e\x7f'` (synthetic), correct it through `review-file` / `decide --from`, run `trial mine`, then reuse `_one_line_each` and `_round_trip` from `test_rule_candidates.py`. The file must keep one line per candidate and contain none of `\x7f\x85\u2028\u202e\r\t`.
- NEEDS-HUMAN [impl] — **Low** (rubric drift, docs) — `.oss-scanner/threat_model.md:599-600`. "Where untrusted input enters", item 1, still says memo text reaches "the rule candidate file (through a corpus export)". After this patch it also gets there from staging's raw memo, through a stale rule's `disagrees` comments (`threat_model.md:388-391` describes the numbers but not that the memo-derived token is shown). The fix is to add "and, for a stale rule's line, from staging's corrected rows" to item 1, so later reviewers see that staging memos now leave staging for this one `0600` file. That is still not a log, pack or model, so *What must hold* is not broken.

## Checked, no finding

- **Lifting a suspension on numbers that never saw a correction.**
  - A flagged line is bound to N and C. `_check_offer` (`src/autobook/pipeline/rule_accept.py:765-790` in the diff) compares both with the counts read again under the `BEGIN IMMEDIATE` lock in `_commit`. A correction after the offer refuses with CORRECTED_AGAIN, an acceptance after it with ACCEPTED_SINCE, a deleted accepted rule with DELETED, and a field edit with RULE_CHANGED.
  - The iteration-3 bypass (delete the `[[rule]]` block, then replay the unflagged `a`) is closed: `_plan` refuses any unflagged line with `corrections > 0` before it looks up `existing`.
  - `stale:0:C` appends only where the file lacks the rule and no acceptance exists. The appended text's `auto` and the record's `suspended` both come from `_meets` on the line's combined numbers.
  - Because the check value covers the flag, removing, adding or editing a flag fails as EDITED. `_aligned` stops a column split from turning into a flag column.
  - The new optional regex group in `_LINE` is bounded by space separators: no catastrophic backtracking on a line of at most 8192 bytes.
- **A correction recorded uncounted.**
  - `_counted` runs in `decide` and in `record`, on the facts read in the same transaction, before `_write`, and also under `--check`. A store below v4 raises `StoreError` before anything is written.
  - `ProposalRecord.rule_id` is set only where `method = 'rule'` (staging.py `CASE WHEN`), and `rule_corrected` filters on the same condition.
  - `human_correction.saved` (`decide._plain`: a list of account components, or a list of split dicts) is compared like for like on both sides. A split is never equal to the target, so it counts as a miss and renders as `-`.
  - `count_corrections` only ever adds.
- **Standard-error notes (personal data).**
  - `trial mine` names a stale rule only when `is_rule_id` fullmatches `mined-` plus a 16-hex hash. Any other ID is reported as a count only (`trial.py` `_not_offered`).
  - The `auto = false` note from `rules accept` names `rule.id` built from the checked candidate ID (`_own_id(line) == line.candidate`). It never shows a token, creditor ID or account.
  - No refusal reason quotes a value.
- **Schema step.** `_upgrade` returns early at v4 and adds `_SCHEMA_3` only below v3. `open_current` accepts v2 to v4 without writing. `rules accept` refusals and `--check` happen before `store.upgrade()` inside the transaction, so the store stays byte-identical.
- **Untouched invariants.**
  - No ledger file is written, so the boundary holds: no `beancount` import outside the ledger package.
  - Money is unaffected: the counts are integers, and the precision comparison uses `Fraction`.
  - No model, network or new writer is involved. `trial mine` stays read-only on staging.
- **Not a security finding, noted for the human's awareness only.** A stale line the user rejected (`x`) is dropped on a later `trial mine` at the same shown numbers, without the stderr note (`trial.py` rejection filter after `offers`). The failure direction is safe: the rule stays suspended.

The gates (`check-gates.json`: C4-ci, C4-verify, C4-testenv-collect and T2 all pass) do not contradict any of the above.

<!-- pdca:leaf-complete -->
