# Plan review: issue 234, mistyped-path-is-usage-error

I tried to fault the root cause, scope and target and could not. The brief matches the issue (`notes.json`, no comments). The first `lstat` handler and both callers are as described (`handback.py:107-112`, `cli.py:503-513` and `:578-589`), and `HEAD` and `origin/main` are both `eaa33ba`. No `Depends on` is declared. I did not re-run the CLI reproduction or any test. The findings below are small.

- NEEDS-HUMAN — The list of statements that stop being true misses one. `docs/design/architecture/05-building-block-view.md:1494-1495` says "A check that cannot be made refuses." After the fix, an `lstat` failing with `ENOTDIR` or `ENAMETOOLONG` exits 2 instead. The brief names only `:1476-1478` in ch.5; add this sentence. Related wording to check in the same pass: the module docstring `src/autobook/pipeline/handback.py:14` ("A file whose check cannot be made is refused"). In `.oss-scanner/threat_model.md:598`, "(an `lstat`, … that fails), exits 5" also needs the exception, not only the closing clause the brief quotes.

- NEEDS-HUMAN — Success criterion 6 asks for "a refusal with exit 5" but points Do at the `_removed` case. That case is in `CHANGES`, whose test calls `handback.read` directly and asserts only `RefusedError` (`tests/test_review_file_privacy.py:519-527`), so no exit code is observed. Say which is wanted: a `CHANGES` entry matching "cannot be checked again" (enough, since this step is out of scope), or a CLI-level test like `test_decide_refuses_a_file_replaced_while_it_loads_the_ledger` (`:540`) that really asserts exit 5.

- NEEDS-HUMAN — "Notes for Do" states the rule as "A path that cannot name any file … is a usage error", which is broader than the scope. A path through a looping directory symlink also cannot name a file, yet `ELOOP` stays exit 5. Tell Do to name the three errnos in the docstring, ch.5 and threat model, and not to copy the general sentence, which would document behaviour the code does not have.

<!-- pdca:leaf-complete -->
