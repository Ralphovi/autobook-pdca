# Build notes — issue 174 (balance-chain hash-seed flake)

## Change
`tests/test_balance_chain.py:320-328` (on `1092d7f`, was `:320-322`): replaced
`sorted(holds(world), key=str) == sorted([...], key=str)` with a local `canonical()` that maps
each hold to `(kind, raiser, sorted(named))` and sorts the list; both sides go through it.
The `str()` of a `set` follows its iteration order, which depends on `PYTHONHASHSEED`, so the
old sort key paired the two lists differently on some seeds. `canonical` removes the set from
the compared value, so no order or repr is involved. The sorted outer list keeps the count and
duplicates.

The shared helpers `holds()`/`conflict()` (`:97-106`) are untouched, so the other `holds(world)`
sites (`:226` membership, `:583` projection, exact-list `==`) are unchanged. Nothing under `src/`.

Rejected: compare as `frozenset`s of holds. It would hide a duplicated hold (a set collapses it),
which is weaker than the current assertion and than the success criterion.
Rejected: change `holds()`/`conflict()` to return frozensets. Touches every `holds(world)` caller
(22 `holds(world)` call sites on `1092d7f`, including `:226` and `:583`) to fix one assertion.

## Evidence (host venv: `autobook-pdca/.venv`, `PYTHONPATH=<wt>/src`)
- (a) Failing seeds, unpatched (`1092d7f`), per the brief: 29 52 58 80 87 96 121 128 142 148 159
  184 198. I re-confirmed unpatched seed 29 -> `1 failed`, seed 0 -> `1 passed`.
- Patched: full `tests/test_balance_chain.py` over `PYTHONHASHSEED` 0..199 -> 0 failures
  (the sweep listed no failing seeds). Patched seed 29 -> `56 passed`.
- Throwaway mutation checks (not shipped, file restored afterwards), each `1 failed`:
  dropping `conflict(filler, JAN, april)` from the expected list; swapping `april` for
  `rest_of_march`; duplicating the `april` hold in the expected list.

## Gate shape
Test-only patch: C4-verify (`run-verify.sh`) puts the test in TESTS and nothing in PROD, so it
exits 77 PDCA-UNVERIFIABLE by design (#165). The red->green is the record above. The human
re-runs `PYTHONHASHSEED=29 ... pytest -k test_every_admitted_statement_whose_recheck_fails_is_named
tests/test_balance_chain.py` on both trees (unpatched `1 failed`, patched `1 passed`).
C4-ci uses a random seed, so it is no evidence either way.

## Refutation answers
- (a) Genuine red? Yes. The fix reverted (`git show HEAD:` copy) fails at seed 29; the three
  mutations of the new assertion also go red.
- (b) Production path? Yes. The test is the existing one; it still drives the real `world.propose`
  and the DB-backed `holds()`. Only the comparison changed.
- (c) Fixture includes the fault? Yes. Fixture unchanged; the failing seeds are the real ones
  from the unpatched sweep, and seed 29 was run directly.

## Commit-ready
`uvx ruff format` (applied) and `uvx ruff check` pass on the file (ruff 0.17.6, line-length 96
from `pyproject.toml:50`). The repo has no `.pre-commit-config.yaml`. Not committed or pushed.
I did not run `nox -s gate` or the mypy gate; the new nested function is fully annotated.
