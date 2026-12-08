# Security review (advisory): balance-chain-full (#161)

**Untrusted inputs this diff touches:** OFX file contents (item 1 of *Where untrusted input enters*: periods, as-of dates, closing balances, line dates, amounts and currencies, OFX identity), and the set and order of files the driver hands over in one `propose` call. The diff does not touch the producer string or original checksum (item 2), FITIDs beyond moving the existing `_new_keys` check, the review file, the ledger writer, paperless, the model adapter or rule packs.

## Findings

No finding. The patch only decides what gets admitted to staging, and staging is all `propose` writes before #38. Nothing here reaches the ledger, a model backend or a document. I checked the following against the threat model's *What must hold* list and AGENTS.md's *Admission* and *Idempotency* classes:

- **Whole or not at all, with no partial admission** (`src/autobook/pipeline/admission.py:325-345`). Every new rejection path raises `_Reject` before `store.admit`. The rechecks are written only after the newcomer is admitted, in the same `BEGIN IMMEDIATE` transaction (`src/autobook/cli.py:333`, `src/autobook/staging.py:249-261`). A rejected newcomer therefore leaves no admitted statement's record changed.
- **No line staged twice through out-of-order arrival.**
  - Sources that print a period still go through D1's `_overlap` before the chain (`admission.py:915-922`, called at `:718`), so a statement arriving earlier cannot share a covered day with an admitted one.
  - A balance dated after its period end now narrows the cutoff to the period end (`admission.py:894`), so lines dated after the period end are still rejected (`_lines_inside`, `:897-904`). Test: `test_a_later_balance_date_lets_no_line_in_after_the_period_end`.
  - Periodless chains skip `_overlap`. Instead they reject a closing date on or before the previous one and any line on or before the previous closing date (`admission.py:1051-1054`), so two periodless statements cannot stage the same day's lines. Tests: the `closes-on-the-previous-date` and `line-on-the-previous-closing-date` cases.
- **Money is exact.** The chain sums integer cents in Python (`_View.__init__`, `admission.py:558-566`; `staged_lines` uses `int(amount)`, `staging.py:306-323`). I found no float and no `Decimal(float)`. The same holds in the new test module: no `float` and no `Decimal(` in `tests/test_balance_chain.py`.
- **No contradicting balances left standing.** In `_chain`, the newcomer's own check runs first, then every neighbouring pair of balances per currency with the newcomer's coverage counted in (`admission.py:986-998`). Checking neighbours is enough, because sums over adjacent covered intervals add up across them. So `assert again is not None` at `admission.py:1002` holds: an admitted part always carries its own balance currency (`_parts`, `admission.py:532`). Even if that assert were stripped under `-O`, the next step is an `AttributeError` inside the transaction, which rolls back and records nothing.
- **Holds dropped on a periodless first-call withdrawal.** `Store.withdraw` (`staging.py:465`) deletes only `balance_conflict` holds that name the withdrawn checksum and were raised by another file. It runs only for sources in `starting`, meaning sources with no admitted statement before this call (`admission.py:187-189`), so it can only withdraw admissions made in this transaction. The `instr` substring match is on 64-hex SHA-256 checksums, so it cannot hit the wrong hold. `cash_correction` holds and a file's own holds are kept.
- **`GateRefused` (exit 3) writes nothing.** `_same_modes` raises before any file is judged, inside the transaction, and `cli.py:310-313` maps it to exit 3 after the rollback. Its text names only a config position. Test: `test_a_changed_periodless_setting_is_refused_with_exit_3_and_writes_nothing` (both directions).
- **Reasons and details stay fixed text.** The new `_Reject` detail is built only from Autobook's own SHA-256 checksums (`admission.py:997-998`). No memo, name, account ID, amount or path gets into a stored reason, stderr or `--json`.
- **No crash or resource exhaustion from a statement file.**
  - `_retry` stops, because each extra pass needs at least one new admission (`admission.py:255-271`).
  - Each judged file reads the source's admitted lines once (`staged_lines`); `_scan_covered` reads each source once per rejected file.
  - The cost is linear in the source's history per file, and it is bounded per statement as the threat model's admission bullet requires.
  - Nothing in the new code depends on input that could hit the `assert`s in `_parts` (`admission.py:525-526`): admitted rows always have a coverage start.
- **Tests cover the attacker-reachable cases, not just the friendly path.** These cover the hostile or accidental inputs:
  - contradicting balances, both completing and rejected (`:246`, `:258`, `:304`, `:326`);
  - out-of-order arrival and gaps (`:131`, `:147`);
  - periodless out-of-order, early-line and non-reconciling files (`:452`, `:472`);
  - first-call all-or-none, including unattributable files (`:485`, `:522`);
  - two currencies (`:359`).

  `gate-logs/C4-verify.log` shows 46 tests red without the production hunks and green with them.
- **Threat model kept current.** The patch rewrites the admission bullet's *As built* text to match the code (T2 pass), and nothing it says goes beyond what the code does.

Known gaps not raised again: no writer lock (#38, D4); D1's fail-closed overlap (#31); the version tuple and chain restart (#46); a wrong but self-consistent OFX file (*Known gaps*).

<!-- pdca:leaf-complete -->
