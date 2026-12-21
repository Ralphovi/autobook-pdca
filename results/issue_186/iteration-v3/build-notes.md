# Build notes — issue 186 / rule-pattern-language (iteration 3)

Target: Ralphovi/autobook @ main (worktree at `67232fc`). PR wording: `Refs #186`, **not**
`Closes #186` (brief, *Ordering note*). This iteration starts from the v2 patch
(`iteration-v2/patch.diff`, applied unchanged) and changes only what the iteration-2
carry-forward names. Everything v2's notes say about the design (the step bound, the
`LiteralPattern` repr, the miner switch, the items left for sign-off) still holds. The
sections below cover only the deltas. Line numbers are in the worktree with the patch
applied.

## What the carry-forward asked, and what changed

### 1. A refusal kept the caller's handled error in `__context__` (C5)

Reproduced on v2: in a caller that is inside an `except` block, `compile_pattern` raised a
`RulePatternError` whose `__context__` was the caller's error (`KeyError('caller')`), for
scanner refusals (`^(?<=A)`), compile refusals (`^(`) and empty-match refusals (`^`).
`raise … from None` only sets `__suppress_context__`. Python still records the currently
handled exception in `__context__` when the error is raised, and that exception can hold the
pattern or a token.

Fix: one helper, `_refuse` (`src/autobook/pipeline/rule_pattern.py:65-79`), and every
refusal now goes through it (`:125`, `:132`, `:134`, and `compile_flags` at `:162`). It
builds the error, raises it `from None` inside a `try`, clears `__context__` in the
`except`, and re-raises with a bare `raise`. A bare re-raise does not chain: CPython's
`do_raise` with no argument restores the exception without the context step. Checked on
CPython 3.11.15, 3.12.15, 3.13.17 and 3.14.4 with an active `KeyError` in the caller:
`__context__` and `__cause__` are `None` for each of the four kinds of refusal, and
`traceback.format_exception` shows no text from the caller's error. (3.11 came from
`uv python install 3.11` into uv's own cache, outside the worktree. It was used for this
one probe only.)

Rejected: overriding `__context__` with a property on `RulePatternError` that always
returns `None`. It would hide the field from Python code, but the C struct would still hold
the caller's exception (`PyException_GetContext`), so the error would only look clean.
The re-raise really clears the field, at the cost of 6 lines.

Tests (`tests/test_rule_pattern.py`):
- `_refused_while_handling` and `_call_while_handling` (`:55-70`) call the refusing
  function inside `except LookupError(_PRIVATE_NAME)`. `_assert_no_chain` (`:73-76`)
  asserts that `__cause__` and `__context__` are `None` and that the **full**
  `traceback.format_exception` holds no private name. v2 used
  `format_exception_only`, which never prints the chain.
- `test_a_refusal_names_the_rule_and_never_the_pattern` is now parametrised over
  `alone` and `while-handling` (`:275-296`): all 50 refused patterns, in both modes.
- `test_a_word_that_is_not_a_flag_word_is_refused_by_position` checks `compile_flags`'s
  refusal in both modes (`:189-190`).

### 2. The "at the step bound" timing tests never ran the slow path (adversary)

The adversary was right. Every v2 at-the-bound pattern *matched* `A…A!` quickly, so the
timing leg never measured a failing match, and a failing match is the worst case. Changes:

- Probes now **fail**. `_failing_probe(length)` (`:404-412`) is `"A" * (length - 1) + "#"`.
  No pattern in the list contains `#`, and the test asserts `not matched` (`:426`), so it
  cannot silently go back to the fast success path.
- Each pattern ends in an item the probe cannot satisfy. `^.*A{4094}` became
  `^.*A{4093}Z`, which is exactly 4,096 steps per character, the same bound as before.
  `^(?:){65000}A` became `^(?:){65000}Z`.
- Two shapes go through `re`'s **general group repeat**, as the adversary asked:
  `^[AB]*(){4093}!` (exactly 4,096 steps per character) and `^.*(A){2046}Z` (4,095).
  I checked that the non-capturing `(?:A){n}` is folded into the single-character fast path
  by `re`: it measured 0.006 s on 16,000 characters against 0.14 s for `(A){2046}`. So the
  slow shapes use an empty group and a capturing group.
- Each slow shape has a refused twin one count over in `_OVER_THE_STEP_BOUND`
  (`^[AB]*(){4094}!`, `^.*(A){2047}Z`, `^.*A{4094}Z`, `:366`, `:375-376`). That pins the
  at-bound list to the actual limit.
- Time budget: `_SECONDS` (1 s) per 4,000 characters. The probes are 4,000 characters (the
  brief's length) and 16,000 characters (budget 4 s). This states "linear" as a budget
  proportional to length, not as one constant.

Measured here (Python 3.14, failing probes): `^[AB]*(){4093}!` takes 0.086 s on 4,000
characters and 0.26 s on 16,000. `^.*(A){2046}Z` takes 0.027 s and 0.14 s. Every other
shape stays under 0.013 s. The whole test file runs in 0.64 s. The margin is about 11× at
4,000 characters and 15× at 16,000, and I chose it that way so that a slower CI runner
does not make the test flaky.

Docs: the 0005 §6.1 sentence about the test lists now names `^[AB]*(){4094}!` (refused)
and `^[AB]*(){4093}!` (accepted). It says that each shape at the bound must fail quickly
on a token it cannot match, of 4,000 and 16,000 characters
(`docs/design/proposals/draft/0005-beancount-ledger.md:944-948`). The refusal paragraph
now says that no chained exception is kept, "not even an error the caller was handling
when it asked" (`:950-953`).

## Not changed (deferred to the human, per the carry-forward)

- The size of the per-character constant (adversary [human]: about 17 µs per character
  for the slowest accepted shape). The constants are still 65,536 and 4,096. The new
  timing test makes their cost visible, but choosing them is the human's call.
- A mined key longer than 4,096 characters is refused by `compile_pattern` (C1). This is
  unchanged from v2.
- The security reviewer's Low observation that `compile_mined` runs no checks. It is left
  for #42 and #179, which add the loader.

## Self-refutation

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` (production hunks reverted,
  tests kept) printed `C4 PASS — red without the fix (174 of 178 failed), green with it`.
  Every `test_rule_pattern.py` case failed in its body with `ModuleNotFoundError`, with no
  collection error, plus the skeleton test. I also checked red against **v2's module**
  specifically. I wrote v2's `rule_pattern.py` from `iteration-v2/patch.diff` into the
  worktree, ran the new test file, and then restored the file with `git checkout`. Result:
  55 failed and 118 passed. The 55 failures are all 50 `while-handling` refusal cases plus
  the 5 `compile_flags` refusal cases, each failing on `__context__`. The at-bound timing
  tests pass on v2's module too, which is expected: item 2 fixes the test, and v2's model
  already accepted and refused the same shapes.
- **(b) Production path?** Yes. The tests import `autobook.pipeline.rule_pattern` and call
  `compile_pattern` and `compile_flags` directly. The caller error is a real handled
  exception, not a mock. The timing tests run the module's `RulePattern.matches`, which is
  `re.search` on the compiled pattern.
- **(c) Fixture includes the fault?** Yes. The fault in item 1 is an active handled
  exception that holds the private name, and the fixture raises exactly that. The fault in
  item 2 is a *failing* match on the slow (general-repeat) path, and the fixture uses
  probes the test asserts do not match, with the reviewer's own `(){n}` shape at the bound.

## Verification run

- `./engine/scripts/run-verify.sh` (PDCA_BUNDLE and PDCA_WORKTREE set), run on the final
  `patch.diff`: C4 PASS, 174 of 178 red, all green with the fix.
- `./engine/nox.sh fmt -- --fix`: ruff's PT012 flagged a `try` inside `pytest.raises`, so
  I moved it into `_call_while_handling`. After that it was clean.
- `./engine/nox.sh gate`: fmt, lint, types, test-3.14 (2003 passed, 1 skipped,
  15 deselected; `tests/test_mining.py` unmodified and green), licences, typos and docs
  all passed. The log is in `build-gate.log` in this bundle. Only Python 3.14 ran the
  suite locally. The `_refuse` behaviour was probed on 3.11, 3.12 and 3.13 (above), and
  the full suite on those versions is left to CI.
- `gitleaks stdin` over the staged diff: no leaks.
- Nothing pushed, no PR opened. No external dependency was missing.
