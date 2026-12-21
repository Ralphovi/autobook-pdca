# Adversarial review: issue 186, rule-pattern-language

**Verdict: I tried to refute the fix and could not.** None of the bullets below is a NEEDS-HUMAN item. My own sandbox lacks `sklearn`, so the 5 tests that import `mining` failed here on `ModuleNotFoundError`. That is an environment fault, not a defect. The gate's frozen logs cover those tests (`gate-logs/C4-ci.log:93`: 1954 passed).

## The evidence

- **Criterion (10) has a genuine red, and the red→green claim holds.** `gate-logs/C4-verify.log:4364-4403` shows the three AST tests failing on their **assertions** when the production hunks are reverted. They do not fail on a missing module:
  - `['__init__', …, '_tier4'] == []`;
  - `'_anchored' not in {…}`;
  - `assert []`.

  The tests locate `mining.py` with `find_spec`, so they check the production file, not a copy (`tests/test_rule_pattern.py:545-550`). Criteria (1)–(6) and (9) have only a shallow red (the module is missing), as the brief already says. Their behavioural proof is the green leg. I re-ran 119 of the 124 module tests on CPython 3.14.4 and they all passed. The other 5 are the `sklearn` cases above.
- **I found no tautology in the criterion (2) and (5) tests.** They compare against plain `re`, not a mirror of the code under test:
  - `test_a_pattern_inside_the_language_matches_as_re_does` checks against `re.compile(p).match` (`tests/test_rule_pattern.py:488-495`).
  - The over-bound tests also assert that the error's reason is `"step bound"` (`:385-389`). A shape refused for some other reason, such as a second variable quantifier, would not pass by accident.

## The fix

- **Fuzzing found no case that breaks the scanner.** I ran 200,000 random patterns, built from scanner-hostile tokens (`(?`, `{,2}`, `[^`, `-]`, `\]`, `|`, `$`, `\b`, …), through `compile_pattern` (`src/autobook/pipeline/rule_pattern.py:199-220`):
  - No exception other than `RulePatternError` (no `IndexError`, `AssertionError` from `_times` at `:297`, or `RecursionError`).
  - No chained `__cause__` or `__context__`.
  - No accepted pattern whose `matches` differed from `re.match` on 9 probes.
  - No accepted pattern that took more than 50 ms on a failing probe of 4,000 characters.
- **Hand-built patterns at the step limit stay inside the brief's figures.** `_quantifier` / `_close` (`rule_pattern.py:481-535`) let each of these through, and each stayed well under the brief's ~4 µs per character:
  - a 1,018-character literal in a lookahead after `.*`: 0.76 µs/char;
  - `(?:[^C(100)]){9}` after `.*`: 0.78 µs/char;
  - `.*` followed by 1,019 × `\w`: 2.56 µs/char, the slowest I found;
  - a lazy `.*?` before a class of 1,021 members: 0.60 µs/char;
  - a `*` on a class of 1,000 members: 0.78 µs/char;
  - 30 alternatives of 30-member non-BMP classes: 0.10 µs/char.

  An alternation multiplied inside a lookahead, `(?=(?:A|B){×8}#)`, was correctly refused for the step bound. Ways do multiply inside the lookahead's branch (`:338-342`).
- **The literal-form exemption is exact.** `_is_literal_form` (`rule_pattern.py:263-273`) accepts a body only if it is a fixed point of `re.escape(unescape(·))`, so the body must be `re.escape` output. `re.escape` never ends a body in a lone `\`, so a body cannot reach into the trailing `(?!\w)`. A near-literal form (one `\-` changed to `\d`) falls through to the length check, and its test covers this. The empty-token form is still refused at `:218`.
- **The miner switch keeps behaviour.**
  - Mined keys are `literal_pattern(token)` (`src/autobook/pipeline/mining.py:506-507`). That is a `str` subclass equal to the old `_anchored` output. `Candidate.key` was already `repr=False` (`mining.py:327`), so its repr is unchanged.
  - `MiningError` by position still fires before `compile_flags` (`mining.py:259-263`).
  - The empty flag set is anchored `^(?!)` (`rule_pattern.py:75`), so a miss stays constant-time, as the old `None` short-circuit was.
- **A minor test gap, not worth another round.** The criterion (10) AST check in `compile_sites` (`tests/test_rule_pattern.py:555-588`) counts only `re.compile` / `from re import compile`. A later `re.match(key, token)` in `mining.py` would compile a key implicitly without failing it. Today `mining.py` holds no such call: its only `re.` calls are the module-level ones at `mining.py:140,150-151`. Per the rubric's *Definition of done*, I am noting this, not filing it.

## The verdict

- **No reviewer claim looks unwarranted.** `check-gates.json`'s claim "red without the fix (125 of 129 failed), green with it" matches the log. The brief says the v3 failures are rationale, not gate evidence, and the gates do not rely on them.
- **Two items already belong to the human at sign-off, under the brief itself:**
  - whether the v1 whitelist and limits are expressive enough;
  - that `compile_flags` is exempt from the length limit and the step bound.

  These are not findings from this review, so I raise no NEEDS-HUMAN item for them.

<!-- pdca:leaf-complete -->
