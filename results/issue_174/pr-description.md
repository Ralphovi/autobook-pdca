## Summary
**User impact:** Contributors and CI occasionally see a red build on a test that has
nothing wrong with it. The same code passes on one run and fails on the next, roughly
1 run in 15, so people waste time re-running or chasing a bug that does not exist. It
already broke the first CI attempt of #31.

This PR makes the failing test's final check give the same answer on every run, without
making it any less strict.

Reported in [#174](https://github.com/Ralphovi/autobook/issues/174).

## What to look at
The change is one assertion in one test, `test_every_admitted_statement_whose_recheck_fails_is_named`
in `tests/test_balance_chain.py`. Nothing in the application changes.

To see the problem before the fix, run that test with `PYTHONHASHSEED=29`: it fails.
With seed 0 it passes. After the fix it passes with both.

## Motivation
A test verdict should not depend on a random per-process seed. The flake costs
re-runs and erodes trust in CI, and the fix is small and test-only.

## Root cause
Each hold is a `(kind, raiser checksum, set of statement checksums)` tuple. The
assertion sorted both the recorded and the expected holds with `key=str`. Both expected
holds share `kind` and raiser, so the order came down to `str()` of the sets, which
follows set iteration order and therefore `PYTHONHASHSEED`. On some seeds the two
sorted lists were paired differently and `==` failed although the holds were equal.

## Fix
`tests/test_balance_chain.py:320-328`: a local `canonical()` maps each hold to
`(kind, raiser, sorted(named))` and sorts the list; both sides go through it. No set
order or repr is involved, and the outer list keeps the count, so duplicates still show.
The shared `holds()`/`conflict()` helpers (`:97-106`) are untouched, so the other
`holds(world)` sites (the `:226` membership check, the `:583` projection, the
exact-list comparisons) behave as before. Nothing under `src/` changes.

Rejected: comparing frozensets of holds, because a set would collapse a duplicated
hold and be weaker than the current assertion.

## Verification
- **Claim:** `tests/test_balance_chain.py` passes at every `PYTHONHASHSEED` from 0 to
  199, including the 13 seeds that fail before the fix (29 52 58 80 87 96 121 128 142
  148 159 184 198).
- **Checked:** `tests/test_balance_chain.py:320-328` on `main` (`1092d7f`) — the
  assertion is the only `key=str` call in `tests/`. Before the fix, the sweep over
  seeds 0-199 fails at exactly those 13 seeds. After the fix, it fails at none.
- **Claim:** the new assertion is no weaker than the old one.
- **Checked:** throwaway mutations of the expected list, not included in this PR,
  each turn the test red: dropping the `april` hold, swapping `april` for
  `rest_of_march`, and duplicating the `april` hold.
- **Test:** `tests/test_balance_chain.py::test_every_admitted_statement_whose_recheck_fails_is_named`
  — fails pre-fix at `PYTHONHASHSEED=29`, passes post-fix (full file: 56 passed at
  seed 29).

Fixes #174
