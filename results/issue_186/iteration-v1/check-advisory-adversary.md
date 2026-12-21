# Adversarial review — issue 186 / rule-pattern-language

I re-ran probes against the patched module at `$PDCA_TARGET`, running `python3 -I` with `src` on the path. For the red→green proof I relied on the frozen `gate-logs/C4-verify.log`.

## The evidence

- **The red→green proof holds up, though the red leg alone proves little.** In `gate-logs/C4-verify.log`, 112 of 116 tests fail on the red leg. Every failure in `tests/test_rule_pattern.py` is `ModuleNotFoundError`, raised from `_load()` inside the test body, as the brief requires. The 4 tests that pass are in `tests/test_skeleton.py`. Because every red failure has the same cause, the red leg shows only that the module was missing. The behavioural proof comes from the green leg plus `test_mining.py`, which C4-ci runs. The tests call the production `compile_pattern`, `compile_mined` and `compile_flags` directly, not a copy of them. Criterion (2)'s equivalence test (`tests/test_rule_pattern.py:734-740`) compares against `re.compile(key).match`, so it is not a tautology. I could not refute the evidence.

## The fix

- NEEDS-HUMAN [impl] — **The docs claim the run time grows "only linearly", and that is false.** See `docs/design/proposals/draft/0005-beancount-ledger.md:919-921`. A fixed count `{n}` is not treated as a variable quantifier, and its size is not capped (`src/autobook/pipeline/rule_pattern.py:324`). So one `.*` followed by a long fixed count backtracks in O(n·m) time. Up to 256 such branches are allowed (`MAX_ALTERNATIVES`, `rule_pattern.py:46`), which multiplies that cost.
  - **Concrete case:** `"^.*(?:" + "|".join(["A{1999}Z"]*256) + ")"` is 2,310 characters long and `compile_pattern` accepts it.
  - **Measured on a token of `A…A!`:**

    | Token length (chars) | Count used in the pattern | Time |
    |---|---|---|
    | 4,000 | `{1999}` | 0.205 s |
    | 8,000 | `{3999}` | 0.806 s |
    | 16,000 | `{7999}` | 3.18 s |

    The time grows about 4× each time the token length doubles, which is quadratic.
  - **Why it still passes:** the case stays under the test's 1 s bound at 4,000 characters, and the brief's goal still holds in practice because OFX memos are short. But the design text makes a worst-case guarantee that it does not keep, and the token has no length cap (brief: "the full memo with no length cap").
  - **Fix options:** either correct the sentence to say the cost is bounded by about 256 · n · (largest fixed count), or cap `{n}`/`{m,n}` bounds (for example at `MAX_PATTERN_LENGTH`) and add the case above to the refused list.
- **Zero-width patterns are accepted (minor, not a finding).** `^\b` and `^(?=ZETA)` pass `compile_pattern`, because the empty-match check runs only on `""` (`src/autobook/pipeline/rule_pattern.py:102`). Both still read the token's text, so this fits the brief's literal rule ("matches the empty string"). I'm noting it so the human knows these zero-width-but-token-dependent shapes are accepted. I'm not flagging it.
- **Attempts that did not refute the fix:**
  - **The miner switch** (`mining.py`):
    - `search` with a `^` anchor and no MULTILINE flag behaves like `match`.
    - An empty flag set compiles to `(?!)`, which never matches. That is the same result as the old `None` guard.
    - The keys come from `re.escape`, unchanged byte for byte, so `_matching`'s sorted-prefix shortcut stays sound.
  - **Scanner escapes:** these were refused or handled correctly: `\0`, `\N{…}`, `\n`, `[\b]`, `\b*`, a nested `[`, set operators, `(?#`, `(?P`, a caret inside a group, a quantified lookahead, a fixed count inside a lookahead, and a bare `{`.
  - **Privacy of refusals:** the reasons are constant strings, and every refusal is raised `from None`. The `re.error` is turned into `None` inside the `except` block and raised afterwards, so `__context__` stays `None`.

## The verdict

- `check-gates.json` reports C4-ci, C4-verify and C4-testenv-collect as `pass`, and the logs support that. The one claim I judge unwarranted is the linearity statement in the design docs (above). It is a contract that #42, #45 and #179 will inherit, so it should either be true or be reworded. Apart from that, I could not refute the fix.

<!-- pdca:leaf-complete -->
