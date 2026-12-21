# Build notes — issue_239, reader-existing-core (iteration 2)

Base: the stack base `pdca-integration/main-rd25cefd884af` (2ec2ca9). Line numbers are in
the patched tree in `$PDCA_WORKTREE`. This attempt starts from `iteration-v1/patch.diff`
and changes only what the carry-forward names. Everything else in v1 stands as it was:
the eligibility rule, the request/answer types, the parse/serialise rules, the
`identity.number_text` rename and the docs. The v1 build notes still describe those.

## Carry-forward findings and what changed

### 1. C5: an exact sum raised `Inexact`, and a long exponent was refused

v1 summed under a fixed context: `prec=1000`, `Emin/Emax=±999999`. The reviewer gave two
clean loads that broke it:

- `1E+2000 + 0.01 − 1E+2000` in Girokonto raised `Inexact`.
- `±1E-1000001` legs in other accounts raised `ContractError`, because the decimal-text
  regex allowed at most six exponent digits.

The fix has three parts:

- **`src/autobook/book/reader.py:759-773` `_SUM_CONTEXT`.**
  - It now uses `prec=decimal.MAX_PREC`, `Emin=MIN_EMIN` and `Emax=MAX_EMAX`. libmpdec
    then computes the exact sum of any finite numbers, with as many digits as the sum
    needs.
  - `Inexact` and `Rounded` stay trapped, as a backstop that cannot fire on a finite sum.
  - Only `Overflow` (an exponent above 10^18) can still raise. That is a value no
    Decimal can hold, so it is an error, not a rounding.
  - The caller's context is never consulted.
- **`reader.py:823-831` comparison with the search.** It is now an exact Decimal equality,
  `net.get(searched) != decimal_cents(amount_cents)`, which is context-free.
  - v1 went through `_whole_cents`, which calls `int("".join(digits))`. Python refuses
    to turn text of more than 4300 digits into an int (`sys.get_int_max_str_digits()`
    = 4300), so an exact one-cent sum with a 5000-digit coefficient would have raised
    `ValueError`.
  - The test covers that case: `1E-5000 − 1E-5000` in the searched account.
  - `decimal_cents` (`src/autobook/contracts.py:635`) is v1's private `_from_cents`,
    made public. Parse (`contracts.py:432`) and the reader now use the one definition of
    "the exact value of N cents".
- **`contracts.py:117-119` `_DECIMAL_TEXT`.** The exponent is now `[0-9]+`, so a
  candidate can carry any finite number the reader writes (`identity.number_text`, i.e.
  `to_sci_string`).

**Why not "integer cents where whole cents" as a separate path.** The brief's words are
"integer cents where a value is whole cents, otherwise Decimal under a context that traps
Inexact". The property it pins is exactness whatever the caller's context. Both paths
would be exact, so a second path would add no correctness:

- The comparison with the search is done against integer cents (`decimal_cents`), which
  meets the "integer cents" half.
- The sum itself is a single exact Decimal path.

I measured the cost of an integer path on this host (Python 3.14, libmpdec):

| Step, for the 1M-digit case | Time |
|---|---|
| Exact Decimal add of `1E+2000 + 1E-1000001` | 4 ms |
| `to_sci_string` of the result | 1 ms |
| Converting the same coefficient to a Python int (an integer path needs this) | 7.1 s |

An integer path also changes the exponent of a whole-cent sum: `1.5` shares would come
back as `1.50`. If the reviewer wants the literal split anyway, it would be about 12
lines in `_net_movements`.

**Evaluation is now lazy (`reader.py:823-861`).** v1 computed every transaction's net
movements up front. Now they are computed only for a transaction inside a search's or
screen window's date range. The result is the same, and the cost stays proportional to
what is asked for. A pathological entry outside every window is never summed.

### 2. T5: the test oracle expected `Inexact`

The old `test_a_sum_that_cannot_be_exact_is_an_error` asserted the wrong behaviour. Two
plugin tests replace it.

**`tests/ledger/test_existing.py:445` `test_a_sum_far_beyond_any_context_is_exact`.**
- The plugin legs are Girokonto `1E+2000`, `0.01`, `−1E+2000`, with the opposites in
  Lebensmittel. Their order keeps the load's own balance check at zero, and `clean()`
  asserts no load errors.
- The build runs under `localcontext(prec=6)`.
- The candidate for +1 cent is found, with net movements `{"0.01", "-0.01"}`.
- The credit screen finds the entry, and the contract round-trips.

**`tests/ledger/test_existing.py:473` `test_a_number_of_any_exponent_is_exact_and_round_trips`.**
- Girokonto `−0.01 + 1E-5000 − 1E-5000` is an exact cent with a 5001-digit coefficient
  and exponent −5000. It is found by the −1 cent search.
- Depot `1E-1000001` and Gebühren `−1E-1000001` are carried as `"1E-1000001"` exactly.
- The posting's units text is carried too, and the contract round-trips through
  parse/serialise and JSON.

### 3. Adversary: parse accepted a non-empty `errors`

**`contracts.py:510-513`.** `ExistingContract.__post_init__` refuses a non-empty
`errors`.
- The reader builds the contract only from a clean load (`reader.py:226-227`), so a
  document with errors cannot have come from it.
- Of the reviewer's two options, I refused all errors rather than "errors only with empty
  sections". An errors-only document with empty sections would still read as "nothing
  found" to a consumer that skips `errors`, and that is the silent incompleteness the
  invariant forbids.
- The field stays in the wire shape because the brief lists it.
- Docs: `docs/design/architecture/05-building-block-view.md:149-154` says `errors` is
  always empty and that sums are exact at any exponent.
- Test: a new row in `test_parse_refuses` (`tests/ledger/test_existing.py:674`).
- If the human would rather drop the field, that is a contract-shape decision for them.

### Also changed (adversary's informational note)

`reader.py:245-246`: `ids` used `meta["lineno"]`, so a plugin entry without a line raised
a bare `KeyError`. It now uses `.get("lineno")`, and `ExistingId`'s own integer check
refuses a missing line with a named `ContractError`. The `cast` is for mypy only.

## Red → green

**C4 runner.** I ran `engine/scripts/run-verify.sh` by hand with
`PDCA_BUNDLE=results/issue_239` and `PDCA_WORKTREE` set. The #40 harness fix is present,
uncommitted, in the harness working tree.
- Green leg: ran 51, failed 0.
- Red leg (production hunks reverted): ran 51, failed 51, collection errors 0.
- Verdict: `PDCA-EVIDENCE: C4 PASS`, exit 0. The worktree was restored afterwards.

**Against the rejected v1 implementation.** I checked that the new tests bind the
findings. I put v1's `reader.py` and `contracts.py` back and kept the new test file:
3 failed, 48 passed. The failures were the two arithmetic tests and the `errors` parse
row. With this patch, all 51 pass.

**Target gate.** `./engine/nox.sh gate` passes: fmt, lint, mypy strict, 2443 tests (15
deselected), licences, typos and docs.

**Formatter and hooks.**
- `nox -s fmt -- --fix` left every file unchanged.
- gitleaks (the target's pre-commit secret guard) is clean on every touched file.

**Other interpreters.** `tests/ledger/test_existing.py` passes on Python 3.11 and 3.12
too.
- On this host, `tests/ledger/test_export.py::test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output[exported]`
  fails on 3.11. It fails identically with the patch reverse-applied, so it is
  pre-existing and unrelated.

## Refuting the test

- **(a) Genuine red?** Yes.
  - With the production hunks reverted, 51 of 51 fail, with no collection errors. The
    module imports only `contracts`, `identity` and `reader`, and reaches the new names
    inside test bodies.
  - Against v1's production code, the three tests tied to this iteration's findings go
    red.
- **(b) Production path?** Yes.
  - Every ledger test calls `reader.read()` on a file in `tmp_path`, loaded by real
    Beancount 3.2.3, then `Reading.existing()`.
  - The plugin tests load a real plugin module, as `tests/ledger/test_export.py:300-311`
    does.
  - The parse refusals run the real `parse_existing` on a document the reader produced.
  - Nothing re-implements the summation.
- **(c) Fixture includes the fault?** Yes.
  - The plugin transactions carry the reviewer's exact failing inputs: `±1E+2000` around
    one cent, and `±1E-1000001`. The 4300-digit case is added.
  - The load is asserted clean, so the case is the "valid plugin transaction" the
    finding names.
  - The `errors` row injects the reviewer's own document mutation.

## Housekeeping

- **`$PDCA_WORKTREE/.pdca-tmp/`.** For the v1 comparison I parked copies of the patched
  `reader.py` and `contracts.py` here.
  - The directory is untracked and not in `patch.diff`, which lists only `.oss-scanner`,
    `docs`, `src` and `tests` paths. I did not delete it (cleanup is the harness's).
  - Its contents are identical to the patched sources. ruff's paths (`src tests tools
    noxfile.py`) do not include it.
  - Anything that publishes by `git add -A` from this worktree must not pick it up.
- **Extra copies of the test.** The test file is also copied into the bundle, at
  `tests/ledger/test_existing.py` and as a flat `test_existing.py`. Both are identical to
  the one in `patch.diff`.
- **Gate log.** One gate log was written to `/tmp/issue239-gate.log` before I noticed the
  scratch-directory rule. Later runs were piped, not saved.

No external dependencies were needed.

## Decisions for the human

1. Refusing any non-empty `errors` instead of dropping the field (see 3).
2. One exact Decimal summation path instead of a literal integer-cents path, with the
   costs measured above.
3. A truly pathological plugin number is still accepted. For example, `1E+999999999`
   plus `0.01` in one account would need a coefficient of about 10^9 digits (about
   420 MB) to sum exactly.
   - "Never rounded" rules out a cheaper answer.
   - The cost is incurred only when the entry is inside a requested window, because
     evaluation is lazy.
   - Ledger text cannot spell such a number, and the threat model trusts the user's
     plugins.
