# Advisory security review — issue 186 / rule-pattern-language

**Attacker-reachable inputs this diff touches:** the normalised memo token (OFX memo text, counterparty-controlled; threat model *Where untrusted input enters* item 1). It is the subject of every `RulePattern.matches` call. The pattern side reaches `compile_pattern` only from tests today. Its planned callers are the user's own rules file (#42, trusted), rule packs (item 8, untrusted) and LLM-drafted patterns (item 7, untrusted). So a ReDoS hole in the safe-subset scanner is latent now and becomes a statement-reachable hang once #45 or packs feed patterns through it.

## Findings

- NEEDS-HUMAN [impl] — **Low today; rises when packs or #45 call `compile_pattern`.** `src/autobook/pipeline/rule_pattern.py:344-349` (`_bracket_class` adds a plain `_Atom()`, one step), with the docs at `docs/design/proposals/draft/0005-beancount-ledger.md:918` ("Each item counts one step").
  - **What goes wrong.** The cost model counts every bracket class as one step. `re` checks a class whose members it cannot fold into a bitmap one by one. Non-BMP literals that are not next to each other are such members; they need no backslash escape, so the scanner accepts them. So a class of about 2,000 such characters costs about 2,000 operations per test while the bound counts 1. Put it under a fixed count after the one variable quantifier and the 4,096-steps-per-character budget becomes millions of operations per character.
  - **Concrete input (synthetic).** `items = "".join(chr(0x10000 + 2*i) for i in range(2000))`. The pattern `"^.*[^" + items + "]{2000}!"` is 2,013 characters and is accepted by `compile_pattern`.
  - **Measured on the target, Python 3.14.4.**

    | Token | Time |
    |---|---|
    | `"A"*2499 + "#"` | 1.55 s |
    | `"A"*3999 + "#"` | 6.2 s |
    | `"A"*7999 + "#"` | 18.6 s |
    | `^.*[^#]{2000}!` on the 8,000-character token (control) | 0.002 s |

    The test's own bound (`tests/test_rule_pattern.py:415-426`, 1 s per 4,000 characters) and the docs' "at most 4,096 steps per character" (`0005…md:925-927`) are both broken by more than 1,000×.
  - **Who controls what.** The pattern's author picks the class: a pack publisher or an LLM. The counterparty only has to send a memo longer than the count; no special characters are needed. The result is a hang on one statement line, per rule, per row.
  - **Fix (builder can do it).** Cost a bracket class by its member count (for example, steps = 1 + number of members), or cap a class's size. Add this shape to `_AT_THE_STEP_BOUND` / `_OVER_THE_STEP_BOUND` so the timing leg covers a slow class, not only fast ones. The patch's tests cover only friendly classes (`[A-Z ]`, `[AB]`).
- **Note, Low, no action asked.** `rule_pattern.py:138-145`: `compile_mined` is public (`__all__`) and compiles any string with no check. Its only caller today is `RuleSet` (`mining.py:369`), whose candidates come only from `mine()` (`mining.py:592`, `trial.py:519`). The brief allows skipping the checks for mined keys. If #179's candidate file is ever read back into `RuleSet`, a key from that file would bypass the safe subset. A cheap guard would be to check that the key is a literal form (`^` + escaped text + `(?!\w)`). I'm flagging this for #179, not for this patch.

## Checked, no finding

- **Privacy of refusals.** Every reason is fixed text. The message is `<rule_id>: <reason>`. `_refuse` (`rule_pattern.py:65-78`) clears `__cause__` and `__context__` even when the caller is already handling an error, and `re.error` is kept out of the chain (`:126-132`). `RulePattern` and `LiteralPattern` hide their text in `repr` (`:85`, `:101-102`).
- **Miner switch.**
  - Mined keys are still `^` + `re.escape(token)` + `(?!\w)`, byte for byte (`:112`).
  - `search` on `^`-anchored keys and on the flag pattern equals the old `match`.
  - An empty flag set now gives `(?!)` (matches nothing) where it used to give `None` / False, so behaviour is the same.
  - Flag validation still raises `MiningError` by position before `compile_flags` runs (`mining.py:258-262`).
  - Tier-3 flags and tier-4 patterns share one anchoring. Nothing here lets a flagged merchant through (no abstention erosion).
- **Scanner whitelist.**
  - Refused: alphanumeric escapes (backreferences, `\A`, `\Z`, `\x`, `\N`, `\u`), lookbehind, named, atomic and inline-flag groups, possessive and doubled quantifiers, a top-level `|`, a `^` after the start, a `$` before the end, a quantifier inside a lookahead, a quantified group holding a quantifier, and an unfinished class or a class with a set operator.
  - Deep nesting that makes `re` raise `RecursionError` is caught (`:128`).
  - Every shape that earlier rounds found slow, including group counts after the quantifier, is now in the test's lists. The probes fail at the end (`#`), so they exercise the slow path.
- **Boundaries.** No new dependency. No `beancount`, `gnucash` or `ofxstatement` import. No money path, ledger write, staging write, log or network change. Test data is synthetic (`QUOKKAWERKE`, `A…A#`).
- **Gate evidence.** C4-ci, C4-verify (174 of 178 tests red without the fix) and C4-testenv-collect all pass. T2 reports no security-relevant path touched; that is consistent with the module having no attacker-reachable pattern source yet.

## Housekeeping

Running my reproducer imported the module from `$PDCA_TARGET/src`, which left gitignored `__pycache__/*.pyc` files under `src/autobook/` and `src/autobook/pipeline/`. The tracked tree is unchanged. My scripts are in `scratch/` in this sandbox.

<!-- pdca:leaf-complete -->
