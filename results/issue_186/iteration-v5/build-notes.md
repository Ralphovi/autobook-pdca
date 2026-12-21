# Build notes — issue 186 / rule-pattern-language (Do, iteration 5)

Target: `Ralphovi/autobook @ main` (`67232fc`). Worktree: `$PDCA_WORKTREE`
(`autobook.pdca-wt-l0`). Lines marked *main* are on `67232fc`. Lines marked *patched* are on
the tree after `patch.diff`.

## What this iteration had to fix

The iteration-4 carry-forward (C5, causal adequacy) said the checked compiler did not enforce
the quantifier grammar it promises (`? * + {n} {m,n} {m,}`, 0005 §6.1). v4's
`rule_pattern.py:558` and `:578` read counts through `_digits`, which turned any digit run
longer than 9 into a sentinel (`_HUGE_COUNT = 10**10`). It also let a `{` with no least
count through. The result, reproduced on v4 before changing anything:

| pattern | v4 | `re` reads it as | now |
|---|---|---|---|
| `^A{,2}Z` | accepted | `{0,2}`, which the whitelist does not list | refused: "a `{,n}` or `{,}` with no least count" |
| `^A{,}Z` | accepted | `*`, also not listed | refused, same reason |
| `^A{0000000002}Z` | refused: "over the step bound" | `{2}` | accepted; matches as `^A{2}Z` |
| `^.*A{2,0000000002}Z` | refused: "more than one variable quantifier" | fixed `{2}` beside `.*` | accepted |

### The change (all in the new module, plus docs and tests)

- `src/autobook/pipeline/rule_pattern.py:549-573` (*patched*): `_Scanner._counts` now reads
  `{` exactly as `re` does. On 3.11–3.14, `re/_parser.py` reads `{` the same way: lines
  653-682 on 3.11, 649-678 on 3.12 and 3.14, 648-677 on 3.13. A count is `int()` of the
  ASCII digits as written, leading zeros included, so `{02}` is `{2}` and `{2,02}` is fixed.
  Fixed versus variable (`most != least`) and reversed counts (`most < least`) are compared
  as numbers. `{,n}` and `{,}` are refused with the new reason `_NO_LEAST_COUNT`
  (`:115`, *patched*). A `{` that `re` would read as a literal is still refused as
  `_LONE_BRACE`.
- `rule_pattern.py:575-587` (*patched*): the new method `_Scanner._count` replaces v4's
  module-level `_digits`, and the `_COUNT_DIGITS` / `_HUGE_COUNT` constants are gone.
  - A count at or over `re`'s maximum (2³²−1) is no longer guessed at by the scanner. `re`
    itself refuses it with `OverflowError`, which `_compile` already catches as "does not
    compile" (`:273-277`). A fixed count that large is over the step bound anyway.
  - `int()` can raise `ValueError` only when the digit run is longer than the
    interpreter's `int` digit limit (default 4,300). That is impossible by default, since
    the scanner sees at most 4,096 characters, but possible if a caller lowered the limit.
    `re`'s own `int(lo)` fails the same way there, so the scanner refuses it as "does not
    compile", with nothing chained, rather than let a bare `ValueError` escape.
- Two cosmetic fixes in the same module:
  - `_CLASS_RANGE`'s reason now reads "…from or to **a** `\w`-style class" (`:119`).
  - `_compile`'s truncated comment ("over re's own") now reads "a count over `re`'s own
    maximum" (`:276`).
- `_Scanner`'s docstring (`:349-358`) now says counts are read as `re` reads them, and that
  `{,n}`/`{,}` are refused.

### Docs (0005 §6.1, the line the finding cites)

- `docs/design/proposals/draft/0005-beancount-ledger.md:902-905` (*patched*): a count `m`
  or `n` is written in the digits `0`–`9` and read as a decimal number, as `re` reads it
  (`{02}` is `{2}`). `{,n}` and `{,}` head the "Everything else is refused" list (write
  `{0,n}` and `*`).
- `:919-921`: the variable-quantifier rule adds that counts compare as numbers, so
  `{2,02}` is fixed.
- `:950-964`: criterion (5) says the fixed lists are "written in the test and named in the
  docs". v4's docs gave only two of the five worked boundaries and did not name the lists,
  so I added:
  - the other three worked boundaries: `^.*(){k}!` has `b = k+3`, `^.*(A){k}Z` has
    `b = 2k+3`, and `.*` before a class of `k` members has `b = k+3`;
  - one sentence naming the fixed adversarial lists in `tests/test_rule_pattern.py`: what is
    refused, the worst accepted shapes, and the timed failing probes of 4,000 and 16,000
    characters.

  This closes a gap a reviewer could have flagged against criterion (5). It was not in the
  carry-forward.

### Tests (`tests/test_rule_pattern.py`, the file the brief names)

New section `:336-394`, *the quantifiers*:

- `test_a_count_range_with_no_least_count_is_refused`: `^A{,2}Z`, `^A{,}Z`, `^A{,2}?Z`.
  It first asserts that `re` itself reads them as a quantifier (`re.compile(p).match("AZ")`),
  so the refusal is the language's, not `re`'s.
- `test_a_count_with_leading_zeros_is_the_same_count`: five equivalent pairs, including the
  finding's `^A{0000000002}Z` / `^A{2}Z` and `^.*A{2,0000000002}Z` / `^.*A{2}Z`. It checks
  that the module's matches equal plain `re.match` of the equivalent pattern on seven
  probes, with at least one match.
- `test_a_count_with_leading_zeros_costs_what_the_count_costs`: `^.*A{0000001021}Z` loads
  (`b` = 1,024); `^.*A{0000001022}Z` is refused for the step bound.
- `test_a_count_range_is_variable_when_its_counts_differ`: `^.*A{2,3}Z` and
  `^.*A{2,0000000003}Z` are still refused as a second variable quantifier. This guards the
  other direction, so leading zeros never make a range look fixed.
- `test_a_count_too_long_for_int_is_refused_as_re_refuses_it`: with
  `sys.set_int_max_str_digits(640)`, restored in `finally`, `re.compile` raises
  `ValueError`. The module refuses with exactly `rule-7: does not compile` and
  `__context__ is None`.
- `:242`: the privacy test (criterion 4, both modes, `traceback.format_exception`) gains a
  `no-least-count` case, so the new reason is held to the same "never the pattern"
  guarantee.

`tests/test_skeleton.py:31` lists the new module in `IMPLEMENTED`, as v3/v4 did.
Otherwise the stub check fails on a pipeline module with ten exports.

## Everything carried from v4, re-verified against the brief

The rest of the patch is v4's, built on the same brief. I re-checked it against every
criterion rather than trusting it:

- Miner switch:
  - `mining.py` *main* `:223` (`_FLAG`) and `:226-233` (`_anchored`) are removed.
  - `:262-267` (*main*) becomes `is_flag_word` at `:260` and `compile_flags` at `:263`
    (*patched*). The `MiningError` by position still fires first.
  - `:282` becomes `:278`.
  - `:376` becomes `compile_pattern(f"candidates[{position}].key", …)` at `:370`.
  - `:407` and `:479` become `pattern.matches(…)` at `:401` and `:473`.
  - `:512-513` becomes `literal_pattern(token)` and `compile_pattern("mined key", key)` at
    `:506-507`.
  - `import re` (*main* `:56`) stays, for `_tags` (`:130-132`), `_CREDITOR_ID` (`:142`) and
    `_LAYOUT` (`:143`).
- The literal form is byte-identical to `_anchored`: criterion (7). `tests/test_mining.py`
  is unmodified and passes, and its `:594`/`:613` still call `re.compile(key).match`.
- Mined keys are now `LiteralPattern`, the `str` subclass whose `repr` hides the key.
  - Nothing depends on a key's `repr` or exact type. `trial.py` never prints a key, and
    `mining.py:578` (*patched*) sorts keys with `str` ordering, which the subclass keeps.
  - `PAYPAL` in the tests is mandated by criterion (3). It is already `main`'s canonical
    flag example (`AGENTS.md:488`, 0004 `:127`, the glossary).
- Step-bound arithmetic: I recomputed every worked boundary of rule 6 with the
  implementation. `^.*(){k}!` → `b = k+3`; `^.*(A){k}Z` → `b = 2k+3`; `^.*A{k}Z` →
  `b = k+3`; `^.*A{k}Z$` → `b = k+4`; `^.*[^C(k)]!` → `b = k+3`. **No discrepancy with the
  brief.**
- Measured on this host (CPython 3.14.4) on failing probes of 4,000 characters, best of 3:

  | shape | time per 4,000 chars | margin under 1 s |
  |---|---|---|
  | `^.*(){1021}!` | 15.97 ms | 63× |
  | `^.*(A){510}Z` | 8.71 ms | 115× |
  | class of 1,021 | 2.40 ms | 416× |
  | `^.*A{1021}Z` | 0.62 ms | |

  The empty flag set takes 66 ns per match on 10,000,000 characters, 15,099× under 1 ms.
  These match the brief's figures (about 60× and about 70 ns).

## Differential checks (exploration only, not shipped)

Throwaway inline scripts, run with `timeout`, no files written:

1. **Under-refusal: random syntax, compared with `re`'s own parse tree.** 400,000 random
   patterns came from an alphabet of risky fragments: `{`, `{,`, `,}`, `00`, `007`, `\B`,
   `(?<=`, `(?P<n>`, `(?i)`, `(?>`, `&&`, `--`, `[^`, `\]`, and more. For every pattern
   `compile_pattern` accepted (65,010 of them), `re._parser.parse` was used to check:
   - only whitelisted node types;
   - no flags, no lookbehind, no `\A`/`\Z`/`\B`;
   - no repeat inside a lookahead, and no repeat holding a repeat or a branch;
   - at most one variable repeat, and `^` first;
   - the scanner's `(least, most)` for every quantifier equals `re`'s `(min, max)`;
   - every unescaped `{` outside a class is followed by a digit (this catches `{,`).

   **0 violations.** v4 had the same tree-level result. Only the syntactic `{,` check can
   see this finding, which is why tree-level testing alone missed it. The one tree node
   allowed beyond the list is `FAILURE`, `re`'s optimisation of an empty `(?!)`.
   `re._parser` is used only in this check. The module never imports it (brief rule 5).
2. **Over-refusal: patterns generated inside the documented grammar.** 200,000 patterns
   used counts with 0–40 leading zeros, lazy variants, classes, lookaheads, groups and
   alternations, and at most one variable quantifier.
   - On v4: 13,404 refused for the step bound, 11,858 as "reversed counts", and 7,029 as a
     second variable quantifier. All are artefacts of the 9-digit cutoff.
   - Now: only 20 are refused, all for the step bound, and those are genuine. One example
     gives the same `(a, b) = (1091, 1088)` with its leading zeros stripped.

## Alternatives ruled out

- **Accept `{,n}` and `{,}` as `{0,n}` and `*`, and document them.**
  - This widens the language. The brief's whitelist (rule 5) lists `{n} {m,n} {m,}` and
    says "everything else is refused"; the finding asks to *enforce* that grammar.
  - Refusing costs a user one character (`{0,n}`) and the error says so.
  - Relaxing later is additive (no accepted pattern becomes refused); tightening later is
    not. Flagged for the human below.
- **Keep a digit cap, but strip leading zeros before it** (v4's sentinel at 10 significant
  digits). It is the same size as the exact read (a sentinel still needs a branch). But it
  is not exact:
  - `{10000000000,10000000001}` would collapse to one sentinel value and be read as
    *fixed*;
  - it hard-codes an assumption about `re`'s private `MAXREPEAT`.

  The exact `int()` mirrors `re._parser` line for line and delegates overflow to `re`.
- **Refuse leading zeros outright** ("write `{2}`"). That narrows the language below the
  documented `{n}`, where `n` is any decimal count `re` accepts. The finding names the
  refusal of `{0000000002}` as the defect.
- **Read quantifiers with `re._parser`.** Forbidden by brief rule 5: private since 3.11, and
  the module must not import it.

## Refute-your-own-test (forced)

- **(a) Genuine red? Yes.**
  - C4-verify (`engine/scripts/run-verify.sh`, the project's runner, with `PDCA_BUNDLE` and
    `PDCA_WORKTREE` set) reverted the production hunks and re-ran both bundle test files:
    **138 of 142 failed**. Every one of the 137 tests in `tests/test_rule_pattern.py` failed,
    plus `test_skeleton`'s `IMPLEMENTED` check. The 4 that stayed green are unrelated
    `test_skeleton` checks.
  - With the fix, 142 of 142 pass. 0 collection errors in either leg; the module is imported
    in test bodies only, as the brief requires.
  - Criterion (10)'s three AST tests fail on their assertions against `main`'s `mining.py`,
    a genuine red. The rest fail with `ModuleNotFoundError`, the shallow red the brief
    anticipates.
  - For this iteration's defect specifically, I ran the new quantifier tests in memory
    against v4's module, extracted from `iteration-v4/patch.diff`: **8 failed**. They were
    the four `no-least-count` cases (three parametrized plus the privacy case), the two
    leading-zero pairs of 10 or more digits, the leading-zero step-bound test, and the
    `int`-limit test. All pass with this fix.
- **(b) Production path? Yes.** The tests import the production
  `autobook.pipeline.rule_pattern` and `autobook.pipeline.mining` from the worktree's
  `src/`. Criterion (10) parses the `mining.py` the import system resolves
  (`importlib.util.find_spec(...).origin`). There is no mock, copy or re-implementation:
  the leading-zero tests compare the module's `RulePattern.matches` with plain `re.match`
  on the equivalent pattern.
- **(c) Fixture includes the fault? Yes.**
  - The fixtures are the finding's own inputs (`^A{,2}Z`, `^A{,}Z`, `^A{0000000002}Z`, and
    `^.*A{2,0000000002}Z`, a fixed repeat beside a separate `.*`), plus the bound written
    with leading zeros and a digit run over `int`'s limit.
  - Criterion (5)'s adversarial lists are the brief's, verbatim, including the non-BMP
    `C(k)` classes.

## Commit-ready and gates

- `./engine/nox.sh gate` on the final tree is green: `ruff format --check`, `ruff check`,
  `mypy --strict`, pytest (1,967 passed, 1 skipped), licences, typos, and the docs lint.
- The three bundle test files (`test_rule_pattern`, `test_mining`, `test_skeleton`; 176
  tests) are also green on 3.11, 3.12 and 3.13 through the nox matrix sessions (`test-3.x`).
- Target pre-commit hooks:
  - `gitleaks stdin` is clean on every touched file;
  - `forbid-machine-local-files` matches none.
- `patch.diff` equals `git diff` of the worktree byte for byte, and reverse-applies cleanly.
  The bundle's `test_rule_pattern.py` is identical to the patch's.
- No push, no PR.

## For the human at sign-off

- **`{,n}` / `{,}` are refused, not accepted as `{0,n}` / `*`.** This follows the
  documented whitelist and the finding. If you would rather accept them, that is a
  one-line change, `least = 0` in place of the refusal at `rule_pattern.py:569-570`, plus
  a docs edit. It is additive.
- The brief's own sign-off items stand:
  - the v1 whitelist and limits are expressive enough;
  - `compile_flags` is a flag-word door, not a pattern door.
- **Input I read:** `brief.md`; the cited peer callsites in `mining.py` on `main`; and,
  because the carry-forward names it as the rejected approach this iteration fixes,
  `iteration-v4/patch.diff`. I built on that patch rather than rebuilding the module from
  zero. I did not read v4's `SUMMARY.md`, check files, build-notes or
  `deferred-findings.json`. The 8 deferred findings are, per the carry-forward, held for
  you and are not build work, so this iteration does not address them.
- No external dependency was missing (none listed, none needed), so there is no
  NEEDS-HUMAN marker.
