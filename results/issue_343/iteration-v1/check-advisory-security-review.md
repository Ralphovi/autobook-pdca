**Attacker-reachable inputs this diff touches: none.** The patch adds three files under `tests/` and changes nothing under `src/`, no dependency and no configuration, so no untrusted input from the threat model reaches changed production code.

## Findings

No finding.

## What was checked

- **New code that runs.** `tests/test_review_file_cases.py:43` parses the repository's own test modules with `ast.parse` and does not execute them. Its other input is the specification in the repository. The regular expressions are linear, and there is no network access, subprocess or `eval`.
- **Isolation from the user's data.** The fixtures of `tests/test_review_file_examples.py:101` point `XDG_DATA_HOME`, `XDG_CONFIG_HOME` and `HOME` at `tmp_path`, so the real staging store, configuration and ledger are not opened.
- **Privacy and money.** Memos, entries and accounts in the diff are invented ("SHOP ONE", "GROCER ONE", "Zeta Markt"). I saw no IBAN, credential or document content. Amounts are integer cents or ledger text; none passes through a float.
- **Hostile text and files (threat model, item 5).** I read these tests against the claims made for them:
  - a memo with an injected row (C319) and a cut long name (C302);
  - framing faults, bidi controls and homoglyphs (C300, C320), whose refusals also check that staging is byte-identical and that the module's listed secret strings are not echoed;
  - gate failures that must never be pre-marked `a` (C322).
- **C321 is `untested`** (`tests/review_file_cases.py:1059`). Neutralising U+202E in the destination column, description, rule ID and candidate narration is already tested at `tests/test_review_file.py:1043`. That test does not cover the `knn:` comment. The gap is on record as the brief allows, and the patch does not cause it.
- **Recorded defects** (`tests/review_file_cases.py:80`-`:95`). All four are existing behaviour that the patch only documents, and `src/` is out of scope.
  - `PRE_MARK` and `REASSERT` fail closed: `decide` refuses the `m`, so nothing is approved.
  - `PENDING_SKIP` leaves a match on a skipped row, and a skipped row claims no entry.
  - `TRADE_NONE` needs the user to type the account and mark `a`, so it is not a booking without approval.
- **Test helper that hides a defect.** `tests/test_review_file_examples.py:574` rewrites the renderer's `m` to `-` for unverified rows. The docstring says so, and `PRE_MARK` records the defect, so it is not a silent pass.

## Limits

- I did not run the tests: `beancount` is not installed for the interpreter here. I relied on `gate-logs/C4-ci.log`, which shows 4853 passed.
- I read a security-relevant sample of the coverage claims, not all of them. Whether every named test covers its part is the reviewer's sample under the brief.
- 157 of the 557 listed parts are `untested`, about 50 of them refusals (exit 5). The brief already sends that list to the human, so it is not raised again here.

<!-- pdca:leaf-complete -->
