**Attacker-reachable inputs this diff touches: none (no attacker-reachable input touched).** All nine files are under `tests/`. Nothing under `src/`, `docs/`, the configuration or the dependencies changes, so no statement, memo, ledger, review-file, paperless or model input reaches new or changed production code.

## Findings

No findings.

## What I checked

The tests feed invented input to the review-file parser, which the threat model lists as untrusted input 5. I read them for what a test-only change can still break.

- **Weaker refusal checks: none found.** The hunks I read keep or tighten the assertions.
  - `World.refused` now also requires the ledger to be byte-identical, and still checks that no secret is quoted (`tests/test_decide.py:197`).
  - The abort and abuse tests compare the whole message with fixed text and a line number, instead of searching for a fragment. A refusal that quoted a memo or account would now fail there.
  - `Books.refused` and `Books.accepted` also compare the ledger bytes (`tests/test_review_candidates.py:208`).
- **Hostile input is covered beyond the friendly path.** New abuse cases cover a lower-case ID, a five-character ID, a longer ending of a row's ID and a five-digit posting number. A destination holding U+202E is shown not to be pre-marked `a` (`tests/test_review_file_examples.py:1261`).
- **Personal data in fixtures: none found.** The added names, accounts and IDs I read are invented (`ACCT-0002`, `Zeta Markt`, `SHOP ONE`). A search of the patch found no IBAN-like string, e-mail address or credential. It holds no raw bidi or control character; U+202E appears only as an escape.
- **Money: no float.** The one conversion in the new tests is `Decimal(cents) / 100`.
- **Process start.** `collected_names` starts this Python interpreter with a fixed argument list, no shell, a timeout and `--collect-only` (`tests/test_review_file_cases.py:235`). It is test code and takes no untrusted value. It deselects the live paperless tests.
- **User data.** The new fixtures point `HOME`, `XDG_DATA_HOME` and `XDG_CONFIG_HOME` at a temporary directory (`tests/test_review_file_examples.py:103`), so the tests do not open the user's own staging store.

## Limits

- The list records contradictions between `v1` and the code as `Defect`, for example a trade line shown as `(none)` that accepts a typed account (`tests/review_file_cases.py:114`). That behaviour predates this patch, and brief criterion 4 already sends each one to the human, so I do not raise or rate them here.
- 382 parts are on record as `untested` or `defect` (`tests/test_review_file_cases.py:220`). I did not judge whether each named test covers its part; that belongs to the reviewer's sample.
- I did not re-run the suite. The frozen log shows 4882 passed and 15 deselected (`gate-logs/C4-ci.log:152`).

<!-- pdca:leaf-complete -->
