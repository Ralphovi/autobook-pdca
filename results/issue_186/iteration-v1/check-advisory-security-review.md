# Security review (advisory): issue 186, rule-pattern language

**Attacker-reachable inputs this diff touches:** OFX memo text from a counterparty (threat model *Where untrusted input enters* item 1). It reaches the miner as a normalised token and is turned into a mined key (`literal_pattern`) and a flag match (`compile_flags`). The patch also defines `compile_pattern`, which will later be the safety boundary for rule packs (item 8) and LLM-drafted patterns (item 7). On `main` nothing calls it yet: #42 (rules file, which the threat model trusts) and #45 are its future callers.

## Findings

- NEEDS-HUMAN [impl] — **Low** (for now: today the only planned caller is the user's own trusted rules file; this becomes a hang reachable from a statement once #45 or rule packs feed patterns through `compile_pattern`). `src/autobook/pipeline/rule_pattern.py:322-324`. Fixed repeat counts `{n}` are exempt from both the variable-quantifier rule and the size limits. The 4,096-character limit (`:41-42`) bounds the pattern's text, but not its repeat counts, because `{999999}` is only 8 characters. So one variable quantifier followed by a large fixed count is accepted, and its match time grows with the square of the token's length. That contradicts the docs' claim at `docs/design/proposals/draft/0005-beancount-ledger.md:919-921` ("grows only linearly with the token's length").
  - **Who controls what:** the pattern author picks `n`. The counterparty controls the token's length, because the memo has no length cap (brief, *Design* rule 5).
  - **Measured on the patched module** (synthetic data):
    - `compile_pattern("r", r"^.*A{20000}B")` on `"A"*40000` takes 0.08 s.
    - `compile_pattern("r", r"^.*A{100000}B")` on `"A"*200000` takes 1.9 s. That is quadratic, so a 2 MB memo would take about 3 minutes per row.
  - **Contrast:** the same shape written as a literal is bounded by the pattern-length cap (`^.*` + 4,000 `A` + `B`, O(N·4096)).
  - **Test gap:** the `_WORST_ACCEPTED` list (`tests/test_rule_pattern.py:34`) has no "variable quantifier plus large fixed count" shape, so the test cannot catch this.
  - **Cheap fix:** cap each fixed count, or the sum of all repeat counts weighted by what they repeat, at a bound such as `MAX_PATTERN_LENGTH`. Then add `^.*A{2000}B` (or a count just past the cap) to the refused or worst-accepted list.
  - **Alternative:** if the human prefers to leave it open, mark it "deferred to #45".

## Checked, no finding

- **Byte-identical mined keys and flags.** `literal_pattern` is the old `_anchored` byte for byte. `compile_flags` builds the same `^(?:W1|W2)(?!\w)` from sorted, de-duplicated words, and an empty flag set becomes `(?!)`, which never matches. `.search` on a `^`-anchored pattern with no MULTILINE equals the old `.match` (`mining.py:262, 369, 400, 472, 506`).
  - So no ambiguity flag stops applying and no merchant suddenly looks familiar: no abstention erosion.
  - A memo cannot break out of its mined key, because `re.escape` covers every character. `test_a_mined_key_is_never_refused_for_its_characters` runs U+0000 to U+024F through it.
- **`compile_mined` skips the checks.** That is safe for its only inputs (literal forms: no quantifier, no alternation). Its docstring limits it to the miner's own keys. #42 must not use it for file patterns; that is out of this diff's scope.
- **Scanner robustness.** I fuzzed 200,000 random patterns built from whitelisted and banned constructs (lookbehind, `(?i)`, backreferences, possessive and doubled quantifiers, nested groups, `\b`, braces, classes).
  - It raised no exception other than `RulePatternError`.
  - Every refusal had `__cause__` and `__context__` equal to `None`.
  - None of the 13,083 accepted patterns took more than 50 ms on 3,000-character adversarial tokens.
  - Deeply nested groups (about 2,000 levels within 4,096 characters) are refused with "does not compile", with no chained `RecursionError`. A 20-digit repeat count (`OverflowError`) is refused the same way.
- **Privacy.**
  - Refusal messages are `<rule id>: <fixed reason>`. A pattern holding a distinctive name never appeared in `str()`. `compile_flags` errors name the index only.
  - `repr(RulePattern)` is `RulePattern()`.
  - No logging, no model adapter, no new dependency (stdlib `re`, `math`, `dataclasses`). No `beancount` or `gnucash` import.
  - Test data is synthetic (`MUSTER GMBH.`, `QUOKKAWERKE`, `ZETA`).
- **Not touched by this diff:** ledger writes, admission, money, documents and paperless, staging, the review file. No finding on those surfaces.
- **T2 gate** says "no security-relevant path touched". That fits a pipeline-library change with no caller on an untrusted pattern path yet. When #42 or #45 connect `compile_pattern` to a file or a model, the threat model should describe it as the boundary for patterns.

<!-- pdca:leaf-complete -->
