# Adversarial review — issue 179 / rule-candidates-trial-mine

Scope: the patch as applied at `$PDCA_TARGET`. I did not re-run pytest because the sandbox has no project venv (no `sklearn`). I judged the red→green from the frozen `gate-logs/C4-verify.log` (54 of 431 red with the production hunks reverted, all failing on assertions, no collection or setup errors) and `gate-logs/C4-ci.log` (2442 passed). I accept that evidence. The new names are imported inside test bodies, and the tests drive `cli.main` and the real staging and rules loader.

## Findings

- NEEDS-HUMAN [human] — **Staleness misses a correction made after acceptance when an earlier correction is withdrawn.** `src/autobook/pipeline/rule_candidates.py:200` decides staleness as `current count > count at acceptance`. The count comes from `src/autobook/staging.py:742-751`, and it can go down: `decide` clears `human_correction` to NULL when a row is withdrawn (`src/autobook/pipeline/decide.py:225`, `:378-379`, an approved row saved back as `?`), on confirm or chosen (`:404-410`), and on withdraw_repair (`:387-388`). Concrete failing case:
  1. Row R1 (`method='rule'`, rule `mined-X`) is corrected before acceptance.
  2. `rules accept` records `corrections = 1`.
  3. The user re-saves the review with R1 as `?`. R1 is withdrawn and the count becomes 0.
  4. A new row R2 of `mined-X` is corrected after acceptance. The count becomes 1.
  5. `1 > 1` is false, so the rule still pre-marks.

  This is the case criterion (5) exists to catch ("a correction recorded after acceptance … makes the rule stale"), and it fails in the unsafe direction. The fix is design-level: record the set of corrected proposal IDs at acceptance and treat any corrected row outside it as stale, or keep a counter that only ever goes up. That departs from the brief's "a count", and staleness is a human-only threshold-adjacent rule, hence `[human]`. The in-code `# deferred: #214` marker at `staging.py:747` covers rows removed at completion, not this withdraw path, which exists today.

- NEEDS-HUMAN [impl] — **`rules accept` trusts score and bar columns it never checks, so an accidental edit silently grants `auto = true`.** The candidate ID (`rule_candidates.py:161-167`, checked at `:602`) covers tier, match, source, sign and mined destination. It does not cover the coverage and precision columns (`:574-580`), the header's `min-precision`, `min-held-out` and `cutoff` (`:542-549`), or the `seen` count in the offer column. `plan_acceptance` sets `auto` from those file values (`:700`), writes them into the rule's `held_out` and `mined_cutoff` (`:713-714`), and records them in staging (`:738-743`). Concrete failing cases, all of which exit 0 with no exit 5:
  - editing a line from `3  2/3` to `30  30/30`;
  - editing the header to `min-precision=0 min-held-out=0`. Every proven candidate marked `a` is then appended with `auto = true` and a fabricated `held_out`.

  The file's own instructions say "Edit the status, and the target …; nothing else" (`:469-471`), but nothing enforces that. This is the strict-parser and abstention-erosion class: a bar effectively lowered without evidence. A per-line or per-file integrity column (for example a hash over the ID, the score, the bars and the cutoff) would make such an edit exit 5. If the project treats the hand-back file as fully user-trusted, decline this finding with that reason.

- NEEDS-HUMAN [human] — **The staleness set has no production consumer, and #42's cascade fails open without it.** `rules_not_auto` (`rule_candidates.py:215-219`) is called only from `tests/test_rule_candidates.py:265`. `rules.classify` defaults `not_auto` to `frozenset()` (`src/autobook/pipeline/rules.py:616`). When the cascade is wired into `propose`, a caller that leaves out `not_auto` lets every stale or held-back mined rule pre-mark, and no test or gate would catch it. That is within the brief ("#42 does not wire the cascade"), but criterion (5)'s claim that "a stale rule is passed to #42's cascade as not-`auto`" is shown only through a test harness. It needs a tracked follow-up, such as a required argument or a wiring test in the issue that wires `propose`. The fix belongs to #42's module, which this bundle may not change, hence `[human]`.

- NEEDS-HUMAN [impl] — **A failed `fsync` after a full append is reported as "nothing was recorded".** In `append_rules`, if `os.fsync` raises (EIO) at `rule_candidates.py:819`, or `_names` raises an `OSError` other than ENOENT at `:850-855`, after `os.write` has put the whole block in the file, `_accept` never reaches `appended.append(plan)` (`src/autobook/cli.py:670`). The user is then told "the rules file or the staging store could not be written; nothing was recorded" (`cli.py:632-634`), although the rules file now holds the block. The rule fails safe because it has no acceptance and is therefore stale. The message is still wrong about a user-owned file. Mark the plan appended as soon as the write returns in full, or say "may have been appended".

- **Concurrency test (not a refutation).** `test_a_second_accept_is_refused_while_the_store_is_held` (`tests/test_rule_candidates.py:873-893`) holds `BEGIN IMMEDIATE` from a raw `sqlite3` connection rather than from a second `rules accept` run, as criterion (7) describes. The mechanism is the same (`open_store` with a busy timeout, then `Store.transaction`), so I count this as adequate. The changed-rules-file test does exercise the production `append_rules` compare (`pread` of `len+1` plus `_names`), for both an in-place and a replaced file.

## Attempted, could not refute

- **TOML escaping.** `_quoted` escapes `"`, `\` and the Cc/Cf/Zl/Zp categories, and refuses lone surrogates (`rule_candidates.py:246-257`, `:329-330`). I found no key that breaks the append.
- **Line tokenising.** `_TOKEN` (`:101`) handles a quoted match containing spaces or `\"`.
- **Privacy on standard error.** The `RulesError` texts in `rules.py:284-510` quote no value, and the notes name only `mined-<hash>` IDs.
- **Writes `trial mine` must never replace.** `--out` refuses the rules file, the ledger, the owned file and the store (`trial.py:1216`).
- **The rules-file compare.** Detecting growth with `pread(len+1)` plus an inode re-check covers both in-place saves and replace-saves.
- **All-or-nothing.** A duplicated or unknown ID, a bad status, and a closed or source-account target all exit 5 before any write.
- **The threat model.** T2 is advisory "unverifiable". `.oss-scanner/threat_model.md:385-389` already covers the rules file in `$XDG_CONFIG_HOME`. The new append-to-user-file surface is covered by the AGENTS.md exception the human granted at Plan, so I file no separate finding.

<!-- pdca:leaf-complete -->
