# Advisory security review: issue_243 (mined-rule staleness)

**Attacker-reachable inputs this diff touches:** counterparty text only *indirectly*, as the quoted `match` key of a candidate-file line (threat model "Where untrusted input enters" item 1: it reaches the candidate file through a corpus export). Also the saved candidate file and the rules file, which are the user's trusted intent (but must be parsed structurally), and staging `human_correction` values, which Autobook writes. The diff touches no OFX parsing, ledger write, model adapter or paperless code.

The rubric is `.oss-scanner/threat_model.md`. It rates no "mined-rule suspension" outcome by name, so I rated the findings by analogy with its *Abstention erosion* class (Medium) and the Known-gaps line "a gate that lets a low-confidence proposal through as confident". Neither finding has a production effect today: nothing passes `not_auto` until #232 (`src/autobook/pipeline/rule_staleness.py:78`). Both become live the moment #232 wires the stale set into `propose`.

## Findings

- NEEDS-HUMAN [impl] — **Medium (latent until #232): a correction made after the offer was mined is silently forgiven by re-acceptance.** At `src/autobook/pipeline/rule_accept.py:514` (`_offered`), a `stale:N` offer is bound to the rule's *acceptance count* only. `Store.record_acceptance` (`src/autobook/staging.py:1183-1185`) then takes the baseline from the *current* `rule_corrections` count, inside the commit. A correction that `decide` counts between `trial mine` and `rules accept` is therefore absorbed into the new baseline, and the user's held-out numbers never accounted for it. This is the generalisation of the brief's v3 T5 finding ("must not … mark both corrections as seen"). The patch closes T5 only when the rule was deleted or re-accepted in between (`tests/test_rule_staleness.py:544-579`), not when it is still in the file at the same acceptance count. No test covers this path. Who causes it: accident, or ordinary use (the user keeps reviewing while a saved offer sits in the editor). Reproducer, with synthetic data and the test file's helpers:
  1. `rule = env.accepted()`.
  2. `env.corrected(env.row(rule))` (count 1).
  3. `text = env.offer()`, which carries `stale:1`.
  4. `env.mining.save(_marked(text, POWER="a"))`.
  5. Record a second correction on another `method='rule'` row of `rule`, to a different account (count 2).
  6. `env.accept()` currently returns `(0, "")`, `env.baselines()[-1]` is `(rule, 1, 0)` with baseline 2, and `env.stale() == frozenset()`. The rule is pre-markable again although correction #2 was never offered.

  Fix: also bind the offer to the correction count it was mined at. Either carry it in the checked flag (e.g. `stale:N:C`) and refuse the file (exit 5, line number, `OLD_OFFER`) when the count has moved, or record that `C` as the baseline so later corrections keep the rule stale. Add the test above.
- NEEDS-HUMAN [impl] — **Low: a stale offer re-accepts a rule whose match was edited in the rules file.** `_offered` (`src/autobook/pipeline/rule_accept.py:520`) and `trial mine`'s offer filter (`src/autobook/pipeline/trial.py:925`) compare only `rule.target` with the mined destination. The non-stale path refuses a file-held rule that "differs in any field as `rules.load` reads it" (`rule_accept.py:446`), but the stale path does not apply that check. If the user hand-edits a stale mined rule's `pattern`, `creditor_id`, `source`, `sign` or `priority` but keeps its ID and target, re-accepting the offer lifts the suspension on held-out numbers measured for the *original* match. Those numbers do not describe the rule the file now holds. This is reachable only through the user's own edit of their trusted rules file, hence Low. It still lets an unmeasured rule out of suspension. Reproducer:
  1. Accept the `POWER` creditor rule.
  2. Record one correction.
  3. Replace the rule's `creditor_id` (or widen its `pattern`) in `rules.toml`, keeping `id` and `target`.
  4. Run `trial mine`: it still offers `stale:1`.
  5. Mark it `a` and run `rules accept`: exit 0, and `stale_rules_as_is` no longer contains the rule.

  Fix: on a stale line, compare the file's rule with `_rule_text(line, …)` loaded, ignoring only `auto`, `held_out` and `mined_cutoff`. Refuse a mismatch the way an edited target is refused (exit 5, without naming the account), and do not offer such a rule in `trial mine`.

## What I checked and found clean

- **Candidate-file structure against counterparty text.** The match key is written with `_quoted` (JSON-escaped, unshowable characters escaped) and parsed with `"(?:[^"\\]|\\.)*"`. A token therefore cannot close the quote or inject a `stale:N` column (`rule_candidates.py:612-617`). The flag is part of the check value (`:738`). Even a hand-forged flag with a recomputed check cannot re-accept anything that is not a genuinely stale rule held in the file at the current acceptance count (`rule_accept.py:509-517`).
- **Counting is fail-closed.**
  - `decide` computes the count in the same `BEGIN IMMEDIATE` transaction as the write (`decide.py:603`, `:641-644`).
  - On a store older than v4 it refuses before writing, also under `--check` (`decide.py:594-599`).
  - Withdrawing never decrements: only an UPSERT `+1` exists (`staging.py:1012-1021`).
  - The list/JSON comparison of `saved` is like-for-like, because `_plain` returns lists (`decide.py:343-347`).
- **The `rules accept` re-plan under the lock.** `_plan` and `_offered` run again inside the transaction against `store.rule_standings()` (`rule_accept.py:557`). Re-acceptance appends nothing, and `auto = false` is never raised: only a note naming the rule ID goes to stderr (`:522-523`). That rule ID is a hash with no token, memo or account.
- **Privacy.** None of the new messages (`NO_RULE`, `OLD_OFFER`, `NOT_STALE`, `TARGET_CHANGED`, the decide `StoreError`, the stderr note) carries a token, memo, creditor ID or account. Staging gains only rule IDs and integer counts, so it holds no new personal data.
- **No ledger surface.** No beancount import, no ledger write, no float on a money path. `Bars.met_by` uses `Fraction` on held-out counts, which is not money.
- **T2 gate (unverifiable).** `staging.py` changed without a threat-model update. The new columns hold rule IDs and counts only, and no trust boundary moves. In my judgement no threat-model change is needed beyond a "built" note for staleness, which is for the human at sign-off and is not a finding.

<!-- pdca:leaf-complete -->
