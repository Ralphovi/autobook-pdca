# Security review (advisory) — issue 186, rule-pattern language

**Attacker-reachable inputs this diff touches:** one, the normalised token (threat model input 1: counterparty memo text). It is the subject of every match and the source of every mined key. Pattern text and flag words are not attacker-reachable on this tree: the only pattern source is the miner's own literal form, and flag words come from the user's `--ambiguity-flag` (`src/autobook/pipeline/trial.py:1104`).

**Verdict: no finding. Nothing here needs a human.**

Threat model read: `.oss-scanner/threat_model.md`. The tree at `$PDCA_TARGET` holds exactly `patch.diff`. I ran reproducers against it on CPython 3.14.4 and 3.11.15; the gate itself only ran 3.14 (`gate-logs/C4-ci.log`, 1969 passed).

## What I checked

- **A counterparty token cannot crash or stall the miner** — `src/autobook/pipeline/mining.py:506-507`.
  - Input: a token from a memo, turned into a key by `literal_pattern` and compiled by `compile_pattern`.
  - Tried: 200,000 tokens of metacharacters, backslashes, newlines, NUL, lone surrogates and non-ASCII digits.
  - Result: none was refused, every key equals `main`'s `"^" + re.escape(t) + r"(?!\w)"`, and each matches as plain `re` does.
  - The only refusable literal form is the empty token's, and `mining.py:499` skips blank tokens first.
- **The literal-form exemption cannot be forged** — `src/autobook/pipeline/rule_pattern.py:208`, `:270`.
  - The test is `re.escape(unescape(body)) == body`, so it passes only for text `re.escape` itself produces.
  - Tried: 400,000 metacharacter bodies; the 57,101 exempted were each exactly `literal_pattern(t)`.
  - `^(A+)+(?!\w)`, `^.*(?!\w)` and `^\(?!\w)` are not exempt and go through the scanner.
- **The scanner and `re` read every accepted pattern the same way** — `rule_pattern.py:423` (`_class`), `:463` (`_open`), `:535` (`_repeatable`), `:549` (`_counts`).
  - Tried: 1,300,000 random metacharacter strings, the 131,000 accepted ones re-read with `re`'s own parser, on 3.14 and 3.11.
  - Result: no accepted pattern held a second variable repeat, a repeat inside a repeat or a lookahead, a branch under a repeat, a lookbehind, a backreference, a flag, a late `^` or an early `$`.
  - Nothing but `RulePatternError` escaped `compile_pattern`, and with warnings turned into errors `re` raised none.
- **The step bound holds in practice** — `rule_pattern.py:211-213`, `:175`.
  - Tried: 246,000 accepted patterns built from the heavy constructs, each matched against five 3,000-character tokens.
  - Result: the slowest took 3.5 ms. `^.*(A){510}Z` stays at about 2.5 µs per character from 4,000 to 64,000 characters, so the cost is linear.
- **Flag matching is unchanged, so no flagged merchant becomes minable** — `mining.py:259-263`, `:278`; `rule_pattern.py:220-240`, `:71`.
  - Tried: 3,000 flag sets against 120,000 tokens, compared with `main`'s regex. No difference, the empty set included.
  - `Exclusions` still validates each word and raises `MiningError` by position before the module is called.
- **A refusal leaks neither the pattern nor a chained error** — `rule_pattern.py:243-249`, `:276`.
  - Tried: a refusal raised while the caller handles a `re.error` that carries the pattern. The formatted traceback has no pattern text; `__cause__` and `__context__` are `None`.
  - This is tighter than `main`, where `re.compile(candidate.key)` raised a `re.error` whose `.pattern` held the key.
- **The tests cover the attacker-reachable case, not only the friendly path** — `tests/test_rule_pattern.py:469` (worst accepted shapes on failing 4,000 and 16,000-character tokens), `:204` (empty flag set on a 10,000,000-character token), `:266` (42 refusal reasons, alone and inside an `except`), `:170` and `:495` (mined keys byte-identical and reloadable as plain `str`), `:455` (fixed-step limit alone).

## Not raised

- **Items already with the human at sign-off** (`brief.md:206`): fitness of the limits, the flag-list exemption, capturing-group memory and the 100-level nesting cap. I did not re-open them.
- **The threat model does not yet describe `pipeline/rule_pattern`.** The brief scopes that out (`brief.md:66`), because no pattern source is attacker-reachable until #42 and #45. That holds on this tree: `trial.py:519` builds its `RuleSet` only from `mine()`.
- **For #42, not this diff:** `RuleSet` now raises `RulePatternError` for a bad key (`mining.py:370`), and `trial._run` catches only `MiningError` (`trial.py:1175`). It cannot fire today, since every key is a literal form of a non-blank token. A caller that feeds file-sourced keys must catch it.

<!-- pdca:leaf-complete -->
