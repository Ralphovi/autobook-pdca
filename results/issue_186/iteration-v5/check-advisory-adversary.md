# Adversarial review: issue 186, rule-pattern-language

Verdict: **could not refute.** I made a real attempt on each point below and none broke the fix. No NEEDS-HUMAN items.

## The evidence (red→green)

- I attempted to show the red leg was shallow or a tautology, and could not. `gate-logs/C4-verify.log` shows 138 of 142 tests failing without the fix. For criterion (10), the three AST tests (`tests/test_rule_pattern.py:654`, `:661`, `:671`) fail on their assertions, not on a missing module. They parse `mining.py` through `find_spec` (`tests/test_rule_pattern.py:609-614`), so they read the production file, not a copy. With `main`'s `mining.py` they genuinely go red, as the brief requires.
- I attempted to find a test that passes for the wrong reason, and could not. Every behavioural test reaches `compile_pattern`, `compile_flags` or `RulePattern.matches` through `importlib.import_module` (`tests/test_rule_pattern.py:38`), which is the production module. The re-parity test `test_a_pattern_inside_the_language_matches_as_re_does` (`:551`) compares the module against plain `re` on the same probes, so it does not just mirror the module. `test_mining.py` is unmodified, and the C4-ci log has it green (1967 passed).
- I re-ran the green leg locally on 3.14.4: 132 of 137 tests pass. The 5 that fail cannot import `sklearn` in my sandbox (through `mining`), so that is my environment, not the fix. The same tests are green in `gate-logs/C4-ci.log`.
- I attempted to show the timing criteria hold only on the gate's interpreter, and could not. C4-ci ran only `test-3.14`, but the CI matrix also runs 3.11–3.13, so I timed the accepted worst shapes and the empty flag set on 3.11.15, 3.12.15 and 3.13.17. The slowest was `^.*(){1021}!` at about 69 ms on 16,000 characters, against a 4 s budget. `^(?!)` took about 65 ns, against a 1 ms budget. On all three versions the over-bound twins (`^.*(){1022}!`, `^.*A{1022}Z`, the 1,022-member class) and `{,n}` were refused.

## The fix (looking for an input that breaks it)

- **Step bound soundness** (`src/autobook/pipeline/rule_pattern.py:288-295`, `:330-345`, `:514-533`). I tried these shapes, and none ran super-linear or past its bound:
  - multiplied alternation ways before `.*`: `(?:A|…|A)×3` is accepted at b=1024 (4.5 ms on 16k); `(?:A|A)×8` gives b=512;
  - 100 identical 8-character alternatives after `.*`: b=1001, 4.7 ms on 16k;
  - a 1,000-character lookahead after `.*`, and 500 stacked lookaheads: b≈1003, at most 27 ms on 16k;
  - `[\w\W\d\D\s\S]*`, `.{0,4000}Z`, `()*Z`, `(?:)*Z` and `(?:(?=A)A)*Z`.

  `holds_alternation` and `holds_quantifier` propagate through lookaheads and nested groups (`:485-486`). That shuts the "alternation hidden in a lookahead inside a repeated group" route, as `^(?:A|AA){0}.*Z` is refused for nesting. The `_times` assertion (`:294`) cannot fire, because only one item can ever carry an `n` term.
- **Grammar / `re` divergence** (`:549-587`, `:423-461`). These were all refused: `{,2}` and `{,}`; an Arabic-Indic digit in a count, as a lone brace; `\x41`; `\N{…}`; `(?#…)`; `(?i)` and `(?i:…)`. `{02}` and `{2,02}` read as fixed counts, which matches what `re` does. `\` followed by a non-ASCII digit is a literal in both the scanner and `re`. A class with a range next to a `-` (`[A-B-C]`) is counted as `re` reads it. I found no character that the scanner reads as a literal but `re` reads as an operator.
- **Exact-literal exemption** (`:260-270`). I tried to get a non-literal pattern past it: a body ending in a lone `\` (`^A\(?!\w)`), and an extra `(?!\w)` inside the body. Both fail the re-escape round trip and are scanned like any other pattern. Re-escaping only ever puts `\` before punctuation that `re` reads as a literal, so the exemption cannot admit a quantifier or an alternation.
- **Miner switch** (`src/autobook/pipeline/mining.py:263`, `:370`, `:506-507`). I looked for a mined key that `compile_pattern` would refuse, which would crash a mining run that works on `main`. The only key it refuses is the empty token's literal form, and `mining.py:498-499` skips blank tokens first. The only producer of `RuleSet` candidates is `mine()` (`mining.py:594`, `trial.py:519`), so no non-literal key reaches it on `main`. `compile_flags` sorts the words (`rule_pattern.py:236`), so `PAY` comes before `PAYPAL`. That stays correct because `re` backtracks into the alternation when `(?!\w)` fails.

## The verdict (claims in check-gates.json and the brief)

- I could not find a C4 row whose evidence fails to back its claim. T2 says "no security-relevant path touched", which matches the brief's scope argument: no attacker-reachable pattern source exists until #42/#45.
- This note is cosmetic and below the rubric's bar, so it carries no tag. A trailing `(?` with nothing after it (`rule_pattern.py:473`, via `_extension` at `:590-598`) is refused with the reason "an inline flag, a comment or a conditional group" rather than "does not compile". It is still refused and still private.

Attempted to refute the red→green evidence, the step-bound model, the scanner's agreement with `re`, the literal-form exemption, the miner switch, and the timing margins on 3.11–3.13; could not.

<!-- pdca:leaf-complete -->
