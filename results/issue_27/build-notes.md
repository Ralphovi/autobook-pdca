# Build notes: issue 27 / paperless-read-client (iteration 4)

Base: Ralphovi/autobook `main` @ `7f84b1d` (`HEAD` of `$PDCA_WORKTREE` is the same as
`origin/main`). Nothing was pushed and no PR was opened. Line numbers refer to the patched
tree. New files have no line on `main`.

This iteration starts from iteration 3's patch (`iteration-v3/patch.diff`, applied unchanged to
a clean `main`; `git apply --check` passed). It makes **only** the two changes the sign-off
carry-forward asks for, and does not reopen anything it cleared. `diff iteration-v3/patch.diff
patch.diff` shows nothing else: the three hunks below, plus the index lines and hunk headers
that move with them. `patch.diff` is 2944 lines, 35 more than iteration 3's 2909:

- the test: +27 lines;
- ch.8: +7 lines;
- `paperless.py`: +1 line.

## Carry-forward: what changed

| # | Ask | Change | Test |
|---|---|---|---|
| 1 | A deeply nested JSON body must raise `PaperlessError`, not a bare `RecursionError` | `_SHAPE_ERRORS` (`src/autobook/pipeline/paperless.py:87`) now includes `RecursionError`. The comment above it (`:85-86`) says why. `_shaped` (`:224-235`) suppresses it like the others (`:233`) and raises `PaperlessError("paperless's answer is not in the expected v10 shape")` after the `with` (`:235`), so nothing is chained. Deep nesting can only arise in the JSON decode, `_shaped("answer", json.loads, body)` (`:627`). Every answer goes through it: list pages, name lookups, metadata, history and the count | `test_an_answer_nested_too_deeply_is_an_error_that_chains_to_nothing` (`tests/test_paperless.py:960-981`), placed directly after `test_an_answer_that_is_not_v10_is_an_error_that_quotes_none_of_it` (`:939`). The loopback serves `TOO_DEEP = b"[" * 200_000 + b"]" * 200_000` (`:957`) as the `/api/documents/` answer. The test asserts four things: `json.loads` itself raises `RecursionError` on that body (`:967-968`, the precondition); `type(error) is PaperlessError` with "v10 shape"; `_chain(error) == [error]`, so no `__cause__` and no `__context__`, even suppressed (`:980`); and `_assert_leaks_nothing`, which also asserts both are `None` and checks the exception text and logs |
| 2 | The seed's view grant is accepted. Document it as a setup step for the real instance in ch.8 §8.8, beside the `secret-tool store` line | `docs/design/architecture/08-crosscutting-concepts.md:282-287`, directly after the `secret-tool store` block (`:277-280`). It says Autobook's paperless user must own, or be granted view on, the `Rechnung`, `Gutschrift` and `Kontoauszug` document types, which are the bill, credit-note and statement types Autobook asks for by name. It gives 3.3.0's visibility rule, points at `testenv/README.md` and the seed's grant, and says that otherwise name resolution raises `PaperlessConfigurationError`. The next sentence (`:289`) now starts "Autobook reads **the token**" instead of "reads it", because it no longer follows the token's store line directly | Docs only. The gate's `docs` and `typos` sessions pass |

### Choices and rejected alternatives (cost shown)

- **Catching `RuntimeError` (`RecursionError`'s base) or `Exception` instead.** The diff is the
  same one line, so size does not decide this. What decides it is what the broader catch would
  swallow. Two readers run inside `_shaped` and raise the client's own errors on purpose:
  - `_monetary_field` raises `PaperlessConfigurationError` (`:306-309`);
  - `_listed` raises `PaperlessError("…fields that were not asked for")`.

  `Exception` would turn the first into "not in the expected v10 shape", and criterion (4)
  needs it to stay a configuration error. `RuntimeError` would also hide a reader bug as a shape
  error. `RecursionError` is the base of neither, so adding it changes no other path. This is
  also exactly what the carry-forward asked for.
- **Limiting the nesting depth before decoding** (a bracket-depth pre-scan of the body). About
  10–15 lines plus their own test, and it duplicates the guard the interpreter already has. Not
  asked for.
- **A second case for `history()`.** It decodes at the same call site (`_decode`, `:627`), so a
  parametrized path/call case would add about 6–8 lines and no coverage. I left it out under
  "do not otherwise grow the patch".
- **The precondition assertion in the test** (`:967-968`) is deliberate. If an interpreter or
  stack size could decode the body, the test fails there, loudly, and does not pass vacuously
  through the `TypeError` path that a decoded nested list would take. On the gate's 3.14.4 the
  decoder gives up with `RecursionError: Stack overflow (used 8152 kB) while decoding a JSON
  array from a unicode string`. 3.11–3.13 raise `RecursionError` from the same C scanner
  through their recursion limit. **I ran only 3.14.4 here.** Autobook's CI matrix job covers
  the others.
- **ch.8 wording.**
  - I named the three types as the carry-forward does, and said what each one is for, because
    the names are what the caller passes:
    - `bills(document_types=…)` resolves the bill and credit-note types;
    - `count_outside_types(allowed_types=…)` (`:487-494`) also needs `Kontoauszug`, through
      `_named` (`:498-509`, which raises at `:504`).
  - The rule sentence reuses ch.5's wording (`05-building-block-view.md:485-487`), so the two
    chapters agree. ch.5 itself is unchanged, because the carry-forward limits this edit to ch.8.
  - I gave no UI click-path, because I could not check 3.3.0's UI labels here. The seed
    (`testenv/seed/seed_paperless.py:200-207`) shows the API form: `PATCH
    /api/document_types/{id}/` with `set_permissions.view.users`.
  - **For you to judge:** the sentence "must own, or be granted view on" follows the
    carry-forward. The rule sentence after it also names the third case, a type nobody owns,
    which every user sees. I kept both, because each is accurate: the "must" is the setup you
    chose, and the rule explains it. Say if you would rather ch.8 leave the unowned case out.
- `deferred-findings.json` holds one item, the seed grant. Sign-off settled it (carry-forward 2:
  ACCEPTED), and this iteration documents the grant as the setup step. No other deferred item
  was touched.

## Evidence (final tree)

- **Red→green of the new test, through the project's wrapper.** Command:
  `PDCA_WORKTREE=… ./engine/nox.sh test-3.14 -- tests/test_paperless.py -k "nested_too_deeply or
  not_v10"`.
  - With the fix: 15 passed.
  - With only `_SHAPE_ERRORS` put back to iteration 3's tuple: 1 failed, 14 passed. The new test
    failed with `RecursionError: Stack overflow (used 8148 kB) while decoding a JSON array from
    a unicode string`, raised in `json/decoder.py` and escaping `bills()` through `_shaped`
    (`paperless.py:234`). The fix was then restored.
- **`./engine/nox.sh gate`** on the final tree: success, all 8 sessions.
  - fmt: 58 files already formatted.
  - lint: all checks passed.
  - types: mypy strict, no issues in 57 files.
  - test-3.14: 682 passed, 1 skipped (gnucash), 15 deselected. Iteration 3 had 681; the extra
    one is the new test.
  - licences: 14 distributions, 0 problems.
  - typos and docs: passed (`lint_docs` OK, 153 links with 0 broken, 7 ADRs).
- **`engine/scripts/run-verify.sh`** (C4-verify) on the final `patch.diff`, with the testenv
  (real paperless-ngx 3.3.0, Docker):
  - green: host 164 passed; testenv 15 passed;
  - red: host 160 failed, 4 passed (the other skeleton tests); testenv 5 failed, 10 passed;
  - 0 setup errors and 0 collection errors in all four legs;
  - printed `PDCA-EVIDENCE: C4 PASS — red without the fix (165 of 179 failed), green with it`.
    Iteration 3 was 164 of 178.

  In the red leg the new test fails at its in-body import (`tests/test_paperless.py:963`,
  `ModuleNotFoundError`). That is a real failure, not a setup error.
- **The patch applies.** It was generated with `git diff HEAD` on `7f84b1d`, and `git apply
  --check -R` passes on the patched tree. After run-verify restored the tree, it is still
  exactly base + `patch.diff`.
- **Commit hooks** (`.pre-commit-config.yaml`):
  - `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`, the staged-blob hook's
    command, found nothing in any of the 16 changed or new files, or in `patch.diff`;
  - no path matches `forbid-machine-local-files`;
  - the gate already ran `ruff format`.

## Refuting the tests

- **(a) Genuine red?** Yes, at two levels.
  1. *Only this fix reverted* (iteration 3's tuple): the new test fails with the bare
     `RecursionError`, and its 14 neighbours still pass. So it catches exactly the defect the
     carry-forward names.
  2. *The whole production change reverted* (C4-verify red leg): it fails at the in-body import,
     like every other test in the module.
- **(b) Production path?** Yes. It drives `PaperlessClient.bills()` in
  `src/autobook/pipeline/paperless.py`, over a real loopback socket and real `http.client`. The
  `RecursionError` comes from the production decode, `_shaped("answer", json.loads, body)`
  (`:627`). Nothing is mocked or copied.
- **(c) Fixture includes the fault?** Yes. The loopback itself serves the 400 KB nested body as
  the document list's answer. The test first proves (`:967-968`) that this exact body makes
  `json.loads` raise `RecursionError` on the running interpreter, so the faulty input is really
  there.

## Manual validation for the real instance

1. `secret-tool store --label='Autobook paperless token' service autobook paperless <URL>`.
2. Make Autobook's paperless user the owner of, or grant it view on, `Rechnung`, `Gutschrift` and
   `Kontoauszug`. This is the step ch.8 §8.8 now states.
3. Run
   `python -c "from autobook.pipeline.paperless import *; u='<URL>'; c=PaperlessClient(u,
   lookup_token(u)); print(c.count_outside_types(['Rechnung','Gutschrift','Kontoauszug']))"`.
   - If another user owns those types and step 2 was skipped, it raises
     `PaperlessConfigurationError` (`allowed_types[0]: 0 paperless document_types of that name
     are visible to the token, not exactly one`).
   - With step 2 it prints the count, and 0 means the user sees only bills and statements.

## Left behind

- `.gate-v4.log` and `.verify-v4.log` in the worktree. They are untracked and not in `patch.diff`.
  The harness reclaims the worktree.
- The testenv compose project `autobook-pdca-l0` was already running before this iteration.
  run-verify's `testenv/run up` reused it, and it is still up.
