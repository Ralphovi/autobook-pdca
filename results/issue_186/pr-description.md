## Summary

**User impact:** A booking rule written the way the design described would silently never apply to a merchant whose name ends in punctuation, such as `MUSTER GMBH.`. And once users can write rules by hand, one badly formed pattern could make a run appear to hang.

This PR defines a single, restricted pattern language for rules, writes it into the design docs, and implements it in one place. A pattern outside the language is rejected when it is loaded, with a message that names the rule without quoting any statement text.

Reported in [#186](https://github.com/Ralphovi/autobook/issues/186). This delivers the language and moves the rule miner onto it. The rule engine and the rules file do not exist yet, so applying and reporting patterns there is left to #42, and the issue stays open until then.

## Motivation

The rules file (#42) will make match patterns something users write and keep. Their meaning needs to be settled before that:

- mined, hand-written and LLM-drafted rules must mean the same thing;
- a mined rule must survive being saved to the file and loaded again;
- ambiguity flags must match the same way rules do;
- no accepted pattern should be able to stall a run.

## What to look at

- **The language itself**, in the new "Rule-pattern language" passage of proposal 0005 §6.1. This is the part that is hard to change later. Loosening a limit is easy, tightening one would break users' rules.
- **What is deliberately not allowed:** among other things, backreferences, lookbehind, inline flags such as `(?i)`, named groups, more than one variable-length repeat (`.*.*`), and repeats of repeats (`(A+)+`).
- **The new module** `rule_pattern.py`, which checks and matches patterns. The miner now calls it, with no intended change in what gets mined.
- **To try it:** run `pytest tests/test_rule_pattern.py`, or call `compile_pattern("rule-1", r"^MUSTER GMBH\.(?!\w)")` and check that it matches `MUSTER GMBH.`; `"^(A+)+B"` is refused.

Known limits of this first version:

- Groups nested more than 100 deep are refused.
- The limits bound matching time, not the memory that plain capturing groups `(…)` can use on a very long memo. Memo length is not capped today. Whether to cap it, or to drop plain capturing groups, should be decided before #42 accepts hand-written rules.

## Root cause

Proposal 0004 §2 wrote a mined pattern as `^TOKEN\b`, and in Python's `re` a `\b` after a non-word character requires a word character next, so it cannot match at the end of `MUSTER GMBH.` or `SHOP*`. The miner worked around this with a private helper using `(?!\w)`, but nothing defined what any other pattern may contain or how long it may take to match.

## Fix

- **New `autobook.pipeline.rule_pattern`** (standard library only):
  - `literal_pattern(token)` builds `^` + `re.escape(token)` + `(?!\w)`, byte-identical to the miner's previous output.
  - `compile_pattern(rule_id, pattern)` is the only way to compile a pattern. A hand-written scanner enforces a whitelist, at most one variable quantifier, a 4,096-character length limit and a step bound (65,536 fixed, 1,024 per memo character). Patterns that match the empty string are refused.
  - An exact literal form is exempt from the length limit and step bound, since it cannot backtrack. Any mined key therefore loads again, however long.
  - `compile_flags(words)` takes flag words (`A-Z`, `0-9`), never pattern text, so long flag lists keep loading.
  - Refusals raise `RulePatternError` as `<rule id>: <reason>`, with no chained exception and no pattern or memo text.
- **`mining.py`** drops its own anchoring and compiles its keys and flags through the module.
- **Proposal 0005** gains the language in §6.1, and records that it replaces 0004's `^TOKEN\b`.

## Verification

Line numbers are as of this branch, against `main`.

- **Claim:** patterns for tokens ending in punctuation match, and `ZETA` does not match `ZETAX`.
  **Checked:** `src/autobook/pipeline/rule_pattern.py:181-188`; `tests/test_rule_pattern.py:91-119`.
- **Claim:** mined patterns are unchanged and match exactly as before.
  **Checked:** `tests/test_rule_pattern.py:154-175` compares them with plain `re`; `tests/test_mining.py` passes unmodified.
- **Claim:** the miner has no unchecked way of compiling a pattern left.
  **Checked:** `src/autobook/pipeline/mining.py:259-263`, `:370`, `:506-507`; `tests/test_rule_pattern.py:680-711` inspects the miner's source for this.
- **Claim:** a refusal names the rule and leaks neither the pattern nor a memo.
  **Checked:** `src/autobook/pipeline/rule_pattern.py:243-249`; `tests/test_rule_pattern.py:265-275`, including when raised while another error is being handled.
- **Claim:** patterns prone to runaway backtracking are refused, and the slowest accepted shapes stay fast.
  **Checked:** `src/autobook/pipeline/rule_pattern.py:208-213`; `tests/test_rule_pattern.py:433-480`, with failing probes of 4,000 and 16,000 characters and both step limits tested at their boundaries.
- **Claim:** long mined patterns reload from a plain string, and long flag lists still load.
  **Checked:** `tests/test_rule_pattern.py:486-505` and `:590-604`.
- **Claim:** the design docs state the language.
  **Checked:** `docs/design/proposals/draft/0005-beancount-ledger.md:865-977` and `:3591-3598`.
- **Test:** `tests/test_rule_pattern.py` (new). Without the change, 140 of the 144 tests run for it fail; with it, all pass. Most of those failures are only because the module does not exist yet; the checks on the miner's source fail on the old code itself. `nox -s gate` passes.

Refs #186
