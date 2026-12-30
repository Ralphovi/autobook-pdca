Attacker-reachable inputs this diff touches: **none** (no attacker-reachable input touched).

The patch adds or changes six files, all under `tests/`. Nothing under `src/`, `docs/`, the configuration or the dependencies changes, so no path from a statement file, memo, saved review file, paperless metadata, model answer or rule pack behaves differently.

## Findings

No finding.

## What was checked

- **Personal data in a fixture (High in the threat model).** I read the new tests and searched the whole patch for IBAN-shaped strings, URLs and tokens. The names (`SHOP ONE`, `GROCER ONE`, `Zeta Markt`), accounts and bank IDs (`ACCT-0002`, `111000`) are invented. I found no real-looking memo, IBAN, credential or correspondent.
- **Hidden characters in the patch.** There is no raw bidirectional or zero-width character. The U+202E in `tests/test_review_file_examples.py:943` is written as an escape.
- **Money through a float.** `tests/test_review_file_examples.py:720` formats cents with `Decimal`. All other new amounts are integer cents or literal text.
- **Program start.** `tests/test_review_file_cases.py:68` runs pytest's collection with `sys.executable`, an argument list, no shell and a timeout. No external data reaches the command. It is test code, so the rule that Autobook starts only `secret-tool` does not apply. The `live_paperless` tests stay deselected.
- **Isolation from the user's data.** The new tests' fixtures point `HOME`, `XDG_DATA_HOME` and `XDG_CONFIG_HOME` at a temporary directory (`tests/test_review_file_examples.py:99`), so they do not open the user's staging store or ledger.
- **Changed test helpers.** All three got stricter. `tests/test_decide.py:197` and `tests/test_review_candidates.py:216` now also require a refusal to leave the ledger byte-identical. `tests/test_review_refusals.py:327` compares the whole message, so a refusal that quotes the staged account fails.
- **Unfriendly paths in the new tests.** They cover choices and confirms repeated after the entry was edited or deleted, a stale review undoing a later decision, creates over a lost match, exchanged split accounts, and an account name that escaping changes.

## Notes, not findings

- **Untested double-booking guards.** The list marks 226 parts `untested` and 32 `defect`; `tests/test_review_file_cases.py:53` pins the total at 258. This is disclosed and is the brief's own limit. If the human picks which to write first, C67 and C68 (`tests/review_file_cases.py:330`, `:333`) are good candidates. They guard an `a` saved with a wrong or extra `u` over an automatic trade match: C67 wrong would create a second booking, C68 wrong would confirm a match against the user's mark. By reading, the present code refuses both (`src/autobook/pipeline/review_parser.py:843`).
- **Recorded defects.** `tests/review_file_cases.py:89` and `:101` describe behaviour that exists without this patch. The patch does not make it worse, so I do not rate it here.

## Limits

I did not run the tests: the system Python here has no `beancount`. The conclusions come from reading the patch and the target source, plus the frozen gate logs. `gate-logs/C4-ci.log` shows the gate passing, and `gate-logs/T2-threat-model.log` reports no security-relevant path touched. No finding depends on a run.

<!-- pdca:leaf-complete -->
