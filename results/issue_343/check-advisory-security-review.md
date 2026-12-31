**Attacker-reachable inputs this diff touches: none.** Every changed file is under `tests/`. Nothing under `src/`, `docs/`, the noxfile or the dependencies changes, so no path from an OFX file, a handed-back review file, the ledger, paperless or a model behaves differently.

## Findings

No finding on the threat model's scale, and nothing for a human to adjudicate from this lens.

## What was checked

- **Weakened guards.** I read every removed or replaced assertion in the six edited test files. None loosens a check on hostile input.
  - The parser's abuse cases now compare the whole message (line number and fixed reason) instead of searching for a fragment, so a refusal that also quoted memo or account text would fail (`tests/test_decide.py:1536`, `tests/test_decide.py:703`).
  - `refused` and `accepted` now also assert that the ledger is byte-identical (`tests/test_decide.py:199`, `tests/test_review_candidates.py:208`).
  - The malformed IDs `khpv4y`, `HPV4Y` and `.10000`, and the unknown `8KHPV4Y`, are new cases.
- **Fixture privacy.** The added memos, names, accounts and IDs are invented. I found no IBAN, credential, URL or home path in the added lines. The one shop name in the new golden rows, `REWE SAGT DANKE`, is the file's existing default (`tests/test_review_file.py:68`).
- **Money.** No float is added to a monetary fixture. One new assertion checks that the review record holds none (`tests/test_review_file.py:1107`).
- **New process start.** `collected_names` runs pytest with `sys.executable`, a fixed argument list, no shell and a timeout (`tests/test_review_file_cases.py`). It is test code and takes no outside input, so the rule on programs Autobook starts does not apply.
- **Attacker-facing parts listed as `untested`.** The list openly leaves some hostile-input parts uncovered, as criterion 6 of the brief allows. I probed some of them against the unchanged parser with synthetic rows, calling the parser directly. All were refused with a line number and a fixed reason:
  - amounts `-42.90`, `+42,90`, `42,90`, `-42,9`, `-42,900` (C317, `tests/review_file_cases.py:1332`) at `a`, `?` and `s`;
  - split parts `030,00`, `+30,00`, `30.00` (C318, `tests/review_file_cases.py:1342`);
  - a Cyrillic letter in the account at `a`, `?` and `s`, and a Greek one at `?` and `s` (C320, `tests/review_file_cases.py:1354`);
  - NUL and U+202E in a description (C300, `tests/review_file_cases.py:1244`).

  So these are missing regression tests, not hidden defects. The other `untested` parts were not probed.
- **Recorded defects.** The 42 `defect` parts describe behaviour that exists before this patch. The patch neither causes nor worsens it, so none is raised here. The comparison now fails if one is relabelled `untested`.

## Limits

`beancount` is not installed on this review host, so tests that load a ledger could not run here. For those I rely on the frozen gate log, which shows 4886 tests passed (`gate-logs/C4-ci.log`). No finding depends on this.

<!-- pdca:leaf-complete -->
