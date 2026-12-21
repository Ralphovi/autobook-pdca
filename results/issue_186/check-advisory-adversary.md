# Adversarial review: issue 186 / rule-pattern-language (iteration 6)

This round's scope, from the brief's iteration-5 carry-forward: add two independent assertions to `tests/test_rule_pattern.py`, with no production change. I tried to show that each new test would pass even if the guarantee it pins were broken. **I could not refute either one.**

## What I tried

- **Plain-`str` round trip** (`tests/test_rule_pattern.py:495-505`).
  - **Wrong-reason pass?** The test calls `str()` on the `LiteralPattern` and asserts `type(key) is str` (`:500-501`). `LiteralPattern` does not override `__str__` (`src/autobook/pipeline/rule_pattern.py:144-150`), so the key really is a plain `str`. It also asserts the key is byte-identical to `"^" + re.escape(token) + r"(?!\w)"` and is longer than `MAX_PATTERN_LENGTH` (`:502-503`). So the 4,096-character limit would apply to it if the exemption did not.
  - **Mutation test.** In a sandbox copy I changed `compile_pattern`'s exemption (`rule_pattern.py:208`) to `isinstance(pattern, LiteralPattern)`. The new test goes red, and the older `:486-492` test stays green, which is exactly the gap the carry-forward named. The exemption is decided from the text (`rule_pattern.py:260-270`), not from the type.
  - **Can a non-literal long pattern pass as a literal form?** I tried a trailing lone `\` before `(?!\w)`, an escaped `(` at the end of the body, and `\d`-style escapes. `_is_literal_form` rejects all of them, because it un-escapes and then re-escapes the body and compares the result (`rule_pattern.py:67`, `:270`).
- **Fixed-step limit on its own** (`tests/test_rule_pattern.py:455-465`).
  - **Do the boundary numbers fit the brief's model?** Per rule 6, the leading `^` costs 1 and `A{65534}` costs 1 + 65,534, so `^A{65534}` costs 65,536 and has no per-character term. One more repetition gives 65,537.
  - **Mutation test.** I applied three mutations to `rule_pattern.py:212`: `>` changed to `>=`, the `constant > MAX_STEPS` limb deleted, and the limit raised to `MAX_STEPS + 1`. All three turn `test_the_fixed_step_limit_refuses_on_its_own` red. Before this round, every one of them passed the suite (the `:433` / `:447` tests only pin the constant, or go over the per-character limb).
  - **Cost-model changes.** If `^` cost 0, or `{n}` cost `n` instead of `1 + n`, `^A{65535}` would be accepted, so the one-over assertion catches it.
  - **Could it pass for the wrong reason?** One weakness remains: `_OVER_BOUND` is a single message for both limbs (`rule_pattern.py:125-126`), so the test cannot tell which limb refused. With no variable quantifier, though, `b` is 0 and only the `constant` limb can fire. And any mutation that gave `{n}` a per-character cost would also refuse the at-the-limit case (`:459`). This is not a refutation.
- **The red→green evidence.** The gate logs show C4-verify "red without the fix (140 of 144 failed), green with it" and C4-ci at 1,969 passed (`gate-logs/C4-ci.log:93`). For the two new tests the red is shallow: they fail only because the module is absent. The brief's *Falsifiability* section says so, and the reviewer has no basis to claim more. The behavioural proof is the green leg plus the mutations above, which I ran myself.
- **Local re-run.** On the host (CPython 3.14.4, `PYTHONPATH=target/src`), 134 of 139 tests in `tests/test_rule_pattern.py` pass. The 5 failures are `ModuleNotFoundError: beancount`: `mining` → `classifier` imports it (`src/autobook/pipeline/classifier.py:30`), and my sandbox Python lacks the package. The frozen C4-ci log shows them green. This is a missing toolchain, not a refutation, and it does not touch the two new tests.
- **Scope ("do not change rule_pattern.py, mining.py or the docs").** I cannot check this directly, because `iteration-v5/patch.diff` is not among my inputs. The test count went from 142 (carry-forward) to 144 (C4-verify), which fits a tests-only change. The scope guard belongs to the reviewer and the human, who can diff `patch.diff` against `iteration-v5/patch.diff`. I raise no finding.

## Findings

None. I tried to refute both new assertions, the evidence and the exemption logic. Each mutation that breaks a pinned guarantee now fails the suite, and I found no input that breaks the fix in this round's scope. The items carried for the human (fitness of the whitelist and the limits, the flag-list exemption, capturing-group memory, the 100-level nesting cap) are settled deferrals from the iteration-5 sign-off. I do not raise them again.

<!-- pdca:leaf-complete -->
