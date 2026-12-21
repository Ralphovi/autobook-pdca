# Adversarial review: issue_246 `rules accept`

Inputs: patch.diff, brief.md, check-gates.json, gate-logs/. Grounded on `$PDCA_TARGET` (the patch is applied there). The red→green evidence holds: `gate-logs/C4-verify.log` shows 109 failures with the fix reverted and a green run with it, and `C4-ci.log` shows 2722 passed. The tests call `cli.main` (the production path), not a copy of it. I rebuilt the dependencies in a scratch venv and ran one extra deterministic test against the target source.

## Refutations

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/rule_accept.py:286-288` (`_settle`, reached from `:126-130`). After a rollback, the take-back test `if not ids <= store.accepted_rules()` cuts the **whole** append whenever even one of this run's IDs is unrecorded. That includes the case where another run recorded **some** of them while the lock was free. **Reproduced deterministically** with the test file's own `World` helpers:
  1. Run 1 has a file marking POWER `a` and KAPPA `a`. It appends both rules, then gets a `KeyboardInterrupt` after the append and before COMMIT. `Store.transaction` rolls back and releases the lock.
  2. Before Run 1's `_settle` takes the lock again, Run 2 runs with a second candidate file that marks only POWER `a`. Its `_additions` finds POWER already in the file with equal fields, so it appends nothing. It records POWER and exits 0.
  3. Run 1's `_settle` sees `{POWER, KAPPA} ⊄ {POWER}` and truncates back to `before`.

  Result: the rules file equals the original `RULES`, but staging holds an acceptance for `mined-<POWER>`. That breaks A8's "The rule is never recorded as accepted without being in the file". A8 cannot repair this state: rerunning either file is refused with exit 5 ("the rule is already accepted", `:250-255`). The window is realistic, not theoretical. Run 2 only has to have read the rules file after Run 1's append and be waiting in `BEGIN IMMEDIATE` (5 s busy timeout), so it gets the lock as soon as Run 1 rolls back. A COMMIT that SQLite itself ends (full disk or I/O error, so `in_transaction` is False) reaches the same branch. Fix: take the append back only when **none** of the IDs whose text was actually appended has a record (`appended_ids.isdisjoint(store.accepted_rules())`). Otherwise leave the bytes, and A8 records the rest. Add this interleaving as a test. The existing tests (`tests/test_rules_accept.py:995-1104`) use a single run only.

## Attempted and not refuted

- **`auto` bar arithmetic** (`rule_accept.py:227-231`). `Bars.min_precision` is a `str` (`rule_candidates.py:120`), so `Fraction("0.9")` is exact. No float drift at bars like 9/10.
- **A6 c/d editor saves** (`rule_accept.py:323-341`). A rename or an in-place save, landing before the write, between the write and its check, or before `fsync`, leaves the user's bytes intact. `_cut_own_write` (`:349-362`) truncates only when the path still names the descriptor, the size equals the write end and the tail equals our bytes. The tests (`test_rules_accept.py:925-990`) put the save after the hash check, as the brief requires.
- **A7 interrupt right after `os.write`** (`:318-321`, `:123-125`). `has_written` uses the kernel offset (O_APPEND plus `pread`), not a flag set after the write, so the v1 `_written` race is gone.
- **A8 equality**: the `RulePattern.__eq__` added in `rule_pattern.py:177-185` compares compiled patterns, and `Rule` equality includes `priority`. A crashed rule the user changed in any field is refused (test at `:1233`).
- **A9 open paths** (`staging.py` `open_as_is`, `_upgrade`, `open_current`). A v2 store stays at v2 for `--check`, refusals and `trial mine`. The upgrade runs inside the writer's transaction. Every refusal that does not need staging comes before the store is opened.
- **A5 privacy**: every stderr text in `cli.py` `_rules_accept` and `rule_accept.py:67-84` is a fixed string, or `strerror` / an exception type name. `RulesError` text is never passed on.

## Reviewer-side note (not a finding against the patch)

- NEEDS-HUMAN [human] — Housekeeping caused by this advisory run, not by the patch. My first repro run did not import the test module's autouse `private_home` fixture (`tests/test_rules_accept.py:203-209`). It therefore created `~/.local/share/autobook/staging.sqlite3` and its directory, born 2026-12-17 11:28:19. That store holds only one synthetic acceptance (`mined-aba44247785b8693`), with no statements and no proposals. Earlier runs also left a pytest temp directory under `/tmp/pytest-of-eddie/`. This leaf may not run `rm`, so please delete `~/.local/share/autobook/` (it did not exist before this run) and those pytest temp directories. All later runs were isolated inside the sandbox.

<!-- pdca:leaf-complete -->
