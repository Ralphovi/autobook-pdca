# Security review — issue 186 / rule-pattern-language

**Attacker-reachable inputs this diff touches:** one — the **normalised token** (threat model, *Where untrusted input enters*, item 1: memo text a counterparty or the converter wrote). The miner now turns it into a pattern (`literal_pattern`) and compiles and matches it through the new module (`src/autobook/pipeline/mining.py:506-507`, `:370`, `:401`, `:473`, `:278`). **Pattern text itself is not attacker-reachable on this diff:** the only caller of `rule_pattern` is `mining.py`, whose keys are all literal forms, and the flag words come from the user's command line. The scanner becomes a defence only when #42 (rules file), #45 (LLM-drafted patterns) and rule packs feed it.

One finding, Low, for the human. Everything else I checked came back clean.

## Finding

- NEEDS-HUMAN [human] — **Low** (not reachable on this diff; reachable once #42 loads a rules file) — `src/autobook/pipeline/rule_pattern.py:531`, with `_repeatable` at `:537` and the match at `:178`. **The step bound limits time, not memory, and a variable quantifier on a group costs 32–80 bytes of heap per token character.**
  - **Input and who controls it:** the token's length is the counterparty's or the converter's (no cap, `src/autobook/pipeline/normaliser.py:105-117`; the brief keeps a cap out of scope). The pattern is the user's own rule today, and later a pack's or the LLM's (threat model items 7 and 8).
  - **What goes wrong:** `re` keeps a backtracking frame for every repeat of a group, so one match of an accepted pattern can take about 80 times the token's size in memory. The match raises `MemoryError`, which nothing catches, and the run ends. Time stays linear.
  - **Reproducer (synthetic, CPython 3.14.4 and 3.11.15, one process per case):**

    | Pattern (all accepted) | Token | Peak RSS added |
    |---|---|---|
    | `^(A)*Z` (bound `a=5, b=3`) | `"A" * 2_000_000 + "#"` | 152 MiB |
    | `^(A)*Z` | `"A" * 8_000_000 + "#"` | 609 MiB |
    | `^(?:AB)*Z` | `"AB" * 1_000_000 + "#"` | 61 MiB |
    | `^(?:A(?=A))*Z` | `"A" * 2_000_000 + "#"` | 122 MiB |
    | `^.*Z`, `^[AB]*Z`, `^(?:A)*Z` | same 2M token | 0 |

    Under a 1 GiB address-space limit, `compile_pattern("r", "^(A)*Z").matches("A" * 20_000_000 + "#")` raises `MemoryError`.
  - **Test coverage:** `tests/test_rule_pattern.py` (criterion 5) times the accepted shapes; nothing measures memory.
  - **Why this is a human decision:** the brief whitelists plain groups and a quantified group (rule 5), so the builder cannot refuse them without leaving the brief. The docs say raising a limit is additive (`docs/design/proposals/draft/0005-beancount-ledger.md:929` onward); refusing a shape later is not, because it breaks rules files already written. The cheap moment to decide is before #42 fixes the format.
  - **Options:** accept it and say in §6.1 that the bound covers time only; refuse a variable quantifier on a group in v1 and relax it later; or leave it to #42 together with a tracked decision on token length.

## Checked, no finding

- **Can a memo crash or mis-match the miner through its own literal form?** (`mining.py:499`, `:506-507`; `rule_pattern.py:263`.) No. 200,000 random tokens (regex metacharacters, backslashes, control characters, non-BMP, lone surrogates) on 3.11 and 3.14: every literal form is recognised as one, none is refused when `token.strip()` is non-empty, and every match agrees with `re.compile(key).match`.
- **Does the scanner read a pattern differently from `re`?** (`rule_pattern.py:351-578`.) No. 1.2 million random patterns per interpreter on 3.11, 3.12, 3.13 and 3.14, about 89,000 accepted on each. Re-read with `re`'s own parser, every accepted one has at most one variable repeat, no repeat inside a repeat or a lookahead, no alternation inside a repeat, only `^`, `$` and `\b` as assertions, no flag, backreference, lookbehind, atomic group or possessive quantifier, a leading `^`, and does not match the empty string. No exception other than `RulePatternError` escaped.
- **Does any accepted shape run slower than the docs claim?** No. The brief's worst shape `^.*(){1021}!` costs 3.9 µs per character on 3.14 and 4.2 µs on 3.11, linear from 4,000 to 16,000 characters. Shapes I built to beat it (alternation fan-out before and after `.*`, lazy `.*?`, capturing alternations, a chain of 20 lookaheads, a 1,000-member class under `+`) all stay at or under 1 µs per character.
- **Does a refusal leak the pattern?** (`rule_pattern.py:246-252`, `:276-280`.) No. For every refusal path, including the one where `re` itself raises with the pattern attached (`^…[Z-A]`), called alone and inside an `except` block: no pattern text in `str`, `repr`, `args` or the formatted traceback, and `__cause__` and `__context__` are `None`. `repr` of `LiteralPattern` and `RulePattern` shows nothing, also inside a list or dict; `Candidate.key` keeps `repr=False` (`mining.py:328`).
- **Ambiguity flags (abstention erosion).** (`mining.py:260-263`, `:277-278`; `rule_pattern.py:223-243`.) Same word set and same matching as `main`. The empty set matches nothing. A word with a trailing newline, a fullwidth letter, an Arabic-Indic digit, or a non-`str` is refused by position without its value.
- **Other rubric classes.** Boundary: the new module imports the standard library only (`rule_pattern.py:33-37`). Privacy: every token, pattern and flag in the new test is invented. Licence: no new dependency. Money, ledger writes, admission, idempotency, double-booking and documents are not touched.
- **Threat model not updated.** The brief scopes it out and the T2 gate passed (`gate-logs/T2-threat-model.log`), so I do not raise it. #42 and #45 make this module the only check on pattern text from a pack or a model, and should describe it there.

## What I could not re-run

The system interpreters here lack scikit-learn, so the five tests in `tests/test_rule_pattern.py` that import `mining` and all of `tests/test_mining.py` did not run locally; the other 119 passed. The frozen gate log shows both files passing on 3.14 (`gate-logs/C4-ci.log:66`, `:82`, `:93`). The gate ran 3.14 only; my fuzzing of the module covered 3.11 to 3.14. No finding rests on this.

<!-- pdca:leaf-complete -->
