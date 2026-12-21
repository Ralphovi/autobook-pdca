# Adversarial review — issue 186 / rule-pattern-language

**Re-ran the evidence.** I ran `tests/test_rule_pattern.py` against `$PDCA_TARGET/src`: 119 passed. The C4-verify log (`gate-logs/C4-verify.log`) shows a real red leg, not a collection error. 120 of 124 tests fail with `ModuleNotFoundError`, because every test imports the module inside its body (`tests/test_rule_pattern.py` `_load`). The 4 tests that pass in the red leg are `test_skeleton.py` cases, as expected. The tests call the module itself, not a copy of it. The miner switch (`src/autobook/pipeline/mining.py:369`, `:505-506`) is covered by the unmodified `tests/test_mining.py`. I could not collect that file here (no `beancount` in my sandbox). C4-ci (`gate-logs/C4-ci.log`) shows `test-3.14: success`, so I take that as settled rather than a refutation.

**Attacks that failed (stated so the signal is clear):**
- I fuzzed the scanner for 150 s across three seeds: about 305k randomly generated patterns from the grammar that `compile_pattern` accepted. I timed each one against five hostile 16,000-character tokens. None took longer than 0.33 s, and none grew faster than linearly.
- These hand-written probes found no hole:
  - a long literal inside a lookahead under `*`;
  - lazy quantifiers;
  - `{0,4000000000}`;
  - zero-width groups under `*` and `{n}`;
  - `\` followed by a non-ASCII digit, and `\` followed by a newline;
  - POSIX-like `[[:alpha:]]` and `[\w-z]` (both refused);
  - lookahead nesting.
- The refusal privacy rules hold: no pattern text in the message, and `from None` (`src/autobook/pipeline/rule_pattern.py:109`, `:116`).
- Criterion (2) holds: module match equals `re.match` for mined keys. Every key starts with `^`, so `search` and `match` agree.
- Last round's `LiteralPattern` repr leak is closed (`rule_pattern.py` `LiteralPattern.__repr__`). `Candidate.key` keeps `repr=False` (`mining.py:327`).

**Findings:**

- NEEDS-HUMAN [impl] — **The "at the step bound" timing tests never run the slow path, so they cannot fail.** See `tests/test_rule_pattern.py:354-372`. Every accepted pattern in `_AT_THE_STEP_BOUND` *succeeds quickly* on `_HOSTILE_TOKEN` and `_LONG_HOSTILE_TOKEN` (`:41`, `:363`), because both tokens are `A…A!`. Measured on 16,000 characters: `^.*A{4094}` and `^.*A{3990}!$` both match in about 0 s. The whole test runs in 0.01 s. The worst case the bound admits is a *failing* match. For example, `^.*A{3990}#$` on the same token takes 0.012 s. `^[AB]*(){4000}!` takes 0.0001 s on `A…A!` but **0.30 s on `"A"*16000 + "#"`** (`rule_pattern.py:396` accepts it, at about 4,001 steps per character). The timing leg therefore does not test the 4,096-steps-per-character limit. Fix: use probes that end in a character absent from each pattern, so every pattern fails. Also add at least one shape repeated through the engine's general group repeat, such as `(){4000}` or `(?:A){n}` after the variable quantifier. Those are the slow kind; single-character `A{n}` is the engine's fast path.
- NEEDS-HUMAN [human] — **"Linear" is true, but the constant the bound admits is large.** One accepted rule costs about 17 µs per token character. `^[AB]*(){4000}!` measured 0.004 s on a 200-character memo, 0.30 s on 16,000 characters and 1.70 s on 100,000 characters (`rule_pattern.py:48` `MAX_STEPS_PER_CHARACTER = 4096`). At ordinary memo lengths, 100 such rules × 10,000 rows is roughly 4,000 s for one run. The brief did not set these limits (65,536 and 4,096). The builder chose them to answer last round's quadratic `{n}` finding. The docs call them "deliberately tight" (`docs/design/proposals/draft/0005-beancount-ledger.md:925-931`). The human should confirm the constants, or lower the per-character limit, before #45 and rule packs send patterns that are not the user's own through `compile_pattern`.
- NEEDS-HUMAN [human] — **A premise in the brief is false, and the patch documents the gap rather than closing it.** Brief rule 5 says that "no mined key is ever refused by" the 4,096-character limit. But normalised tokens have no length cap, and `re.escape` can double their length. I checked: `compile_pattern("r", literal_pattern(". " * 1023))` (a 2,046-character token) is **refused**, and so is `literal_pattern("A" * 4093)`. The miner avoids this with `compile_mined` (`rule_pattern.py:122`), which skips the checks. The docs say so (`0005-beancount-ledger.md:934-937`). But the brief also requires #42 to compile *every* rules-file `match` through `compile_pattern`. So a mined candidate from a long token, once written out (#179) and loaded again, is refused. The human should decide: accept this, cap mined token length, or exempt literal forms from the length limit.
- **Nothing else from this diff to file.** I checked `mining.py`'s use of `compile_mined(candidate.key)` (`mining.py:369`). It passes any tier-2+ `Candidate.key` through without checks, but the line it replaces had the same behaviour (`re.compile`), so it is existing debt outside this diff. Lower-case patterns (`^zeta`) are accepted. Plan made refusing them optional.

<!-- pdca:leaf-complete -->
