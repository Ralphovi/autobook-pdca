# Security review (advisory): issue 243 / mined-rule-staleness

**Untrusted inputs this diff touches:** counterparty memo text (threat model, *Where untrusted input enters* item 1). It reaches the rule candidate file as staging's `raw_memo`, normalised into the new `# disagrees` rows. The review file as handed back (item 5) reaches it through `decide` counting corrections. The candidate file as handed back to `rules accept` (the new `stale:N:C` column) is also touched. The user's rules file and their review decisions are trusted. Both findings below come from accidents, not from an attacker. That matches the threat model's "most harm needs no attacker".

## Findings

- NEEDS-HUMAN [impl] — **Medium** (on the scale, the closest match is *abstention erosion*: pre-marking that measurement does not support. No booking is written without the user's approval). `src/autobook/pipeline/rule_accept.py:359` (append branch) and `:532` (baseline).
  - **The gap:** an unflagged `a` line can lift a rule's `auto` on numbers that never saw a counted correction. The CORRECTED_SINCE refusal (`:366`) guards only the record-only branch, where the rule is still in the file.
  - **How it is reached:** a killed run (W3) leaves a rule in the file without a record. Review corrects it (after #232). The user then removes the rule's block from the rules file. This is the recovery the threat model itself tells the user to make for W3: "fixes or removes its end and runs the same command again".
  - **What goes wrong:** re-running the same saved candidate file takes the `found is None` branch and appends the rule with `auto = true` from corpus-only numbers. `_record` stores `baseline = corrections` (`:532`), so `stale_from` (`rule_staleness.py:61`ff.) never marks it stale. A fresh `trial mine` behaves the same way: the rule is no longer in the file, so it is not in the stale set (`trial.py:1273`). It is offered unflagged, its numbers carry no staging misses, and the same lift follows.
  - **Why it matters:** this breaks the brief's invariant ("a suspension is lifted only on held-out evidence that includes each counted correction"). It is the unflagged twin of the v3 T5 replay that DELETED closes for flagged lines.
  - **Reproducer** (extend `test_a_rule_a_kill_left_is_not_recorded_once_review_corrected_it`, `tests/test_rule_staleness.py:706`): after `world.correct(proposal)`, remove the rule's `[[rule]]` block from the rules file, then `world.accepted(offer)`. Today this succeeds, and `world.stale()` no longer contains the rule. Expected: refused with exit 5, both files byte-identical.
  - **Fix:** move the `recorded.corrections.get(rule.id, 0)` refusal so it covers every unflagged `a` line, not only the `found == rule` branch. That fails closed. Whether `trial mine` should then offer such a rule flagged as `stale:0:C` is a scope question; refusing is the safe default.
- NEEDS-HUMAN [impl] — **Low** (rises to **High** on the scale, "personal data reaches … a log", wherever the driver logs standard error). `src/autobook/pipeline/trial.py:1302` and `:1429`.
  - **The gap:** the "stale rule … is not offered" note prints every stale rule ID that mining did not find. It never checks that the ID is a `mined-<hash>` ID.
  - **Why other IDs get there:** `stale_from` (`rule_staleness.py:61`) marks every rule with `created-by = "mined"` and no acceptance record as stale, and `rules.load` accepts any `[a-z0-9][a-z0-9-]*` ID for such a rule (`rules.py:160`, `:372-383`). A user who renames an accepted mined rule (its record stays under the old ID), or writes `created-by = "mined"` on a rule they labelled themselves, has that label printed. The threat model treats a rule ID as "the user's own label" and keeps it out of every message.
  - **The docs claim otherwise:** the patch's chapter-14 row states the printed ID is "`mined-` and a hash", which these cases make false.
  - **Reproducer:** a rules file with one rule `id = "synthetic-label-x"`, `created-by = "mined"`, a valid `source` and `sign`, and no store. `trial mine` writes `note: the stale rule synthetic-label-x is not offered…` to stderr.
  - **Fix:** print only IDs that fullmatch `mined-` followed by the candidate-ID pattern; report any others as a count.
- NEEDS-HUMAN [impl] — **Low** (documentation; this is what the T2 gate flagged as `unverifiable`, `gate-logs/T2-threat-model.log`). `.oss-scanner/threat_model.md` was not updated, and the patch makes these statements false:
  - `:51` still says "schema version 3";
  - `:368` says `trial mine` "prints nothing", but it now writes the stderr note above;
  - `:376` says "a candidate whose rule has an acceptance record is not offered again", but stale rules are now offered again, flagged;
  - `:383` says `rules accept` messages never name a rule ID, but the `auto = false` note now does.

  Chapter 14 was updated. The reviewer-facing summary should get the same changes in this PR, per AGENTS.md's docs-currency rule.

## Checked, no finding

- **Memo text in the candidate file.** The new `# disagrees` rows (`rule_candidates.py`, `_disagrees`) put the normalised token through `_quoted`, cut to `_SHOWN_TOKEN`. The saved account comes from a correction already checked against the chart of accounts. `render` parses its own output back, so a memo cannot add a line, column or candidate. The raw memo itself is never written.
- **Candidate-file round trip.** The `stale:N:C` flag is inside the check value (`_check(header, (*measured, flag))`), and a malformed flag is refused (`_STALE.fullmatch`). The optional column cannot be faked by text in an editable column, because the check value then fails. N and C are re-checked under the lock against the current acceptance count and the monotonic correction count (`_check_offer`). A deleted rule, a rule changed in the file, and an edited target are all refused. A stale `a` never appends to the rules file and never raises a written `auto = false`. The note in `rules accept` names `rule_id(line.candidate)`, which is always `mined-<hash>`.
- **Counting corrections in `decide`.** The count happens in the same transaction as the decision (`_write`, `count_corrections`). It is filtered to `method = 'rule'` (`staging.py`, the `CASE WHEN` in `proposals`), compared against the value `load_facts` read, and only ever grows. On v2/v3 stores a counting decision is refused before anything is written, `--check` included. So a correction is never recorded uncounted.
- **Money and privacy.** No float appears on any path: `_meets` uses `Fraction` of the precision string over integer counts, and the amount from `rule_corrected` is read but unused. Nothing new reaches a model, a pack or the ledger. `trial mine` stays read-only (`open_current`).
- **Tests.** They cover the attacker-reachable candidate-file edits: flag removed or edited, older offer, deleted rule, rule changed in the file, edited target. The gap is the friendly-path-only coverage of the deleted-then-replayed unflagged line, noted in the first finding.

<!-- pdca:leaf-complete -->
