# Result — issue 186 / rule-pattern-language

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: One definition of what a rule's memo pattern is and how it matches a normalised token, written in proposal 0005 §6.1 and implemented once in `src/autobook/pipeline/rule_pattern.py`. It covers a mined pattern, a hand-written one, an LLM-drafted one and an ambiguity flag. The module has **one** compile entry point for a pattern, which checks every pattern (the flag constructor `compile_flags` takes validated flag *words*, never pattern text; see *Module surface*); an exact literal form (what the miner emits) is always accepted by it, whatever its length, so every mined key can be written into #42's rules file and loaded back unchanged. The miner (`mining.py`) uses the module instead of its private anchoring. A pattern outside the language is refused when it is loaded, naming the rule and never a memo.
- Success criterion: On synthetic tokens, `tests/test_rule_pattern.py` shows all of the following:
  - (1) **Punctuation-ending tokens.** The literal form built by the module for `MUSTER GMBH.` matches the token `MUSTER GMBH.` and `MUSTER GMBH. FILIALE 3`. The literal form for `SHOP*` matches `SHOP*` and `SHOP* 123`.
  - (2) **Token boundary.** The literal form for `ZETA` matches `ZETA` and `ZETA MARKT` but not `ZETAX`. A hand-written pattern `^ZETA(?!\w)` compiled through the module behaves identically on the same three tokens. **Module match equals `re.match` for mined keys:** for the literal forms of a fixed synthetic token set (including `MUSTER GMBH.`, `SHOP*`, `ZETA`, `ZETA MARKT`) and a fixed set of probe tokens, the module's match function returns a match exactly when `re.compile(key).match(probe)` does. This keeps `mining._matching`'s sorted-prefix shortcut (`mining.py:463-481`) sound.
  - (3) **Ambiguity flags use the same matching.** A flag word `PAYPAL` carries on `PAYPAL .VENDORX` and on `PAYPAL`, not on `PAYPALX`, through the module's flag function. **The empty flag set rejects in constant time:** the empty flag set matches no token, and the mean time of 100 matches of the empty flag set against a 10,000,000-character token is under 1 ms, taking the **best of 5** such runs so a loaded host does not fail it. (Measured at re-plan on CPython 3.14.4 at that length: v3's unanchored `(?!)` under `search` takes about 20 ms each; an anchored `^(?!)` takes about 70 ns under `match` and about 130 ns under `search`. The threshold sits about 7,000× above the anchored time and 20× below the unanchored one.)
  - (4) **Refusal names the rule, never the memo.** Compiling each of these raises the module's error:
    - a pattern that does not compile;
    - a construct outside the whitelist of rule 5: a backreference, a lookbehind, an inline flag group `(?i)`, a named group, an atomic group `(?>…)`, a possessive quantifier `A*+`;
    - a pattern without a leading `^`, with a `|` outside every group (`^A|B`), with `^` after the start, or with `$` before the end;
    - a quantifier on `\b` (`^A\b*`) or on a lookahead (`^(?=A)*B`), or a quantifier inside a lookahead;
    - a quantified group containing a quantifier (`^(A+)+`) or an alternation (`^(A|AA)+$`);
    - a second variable quantifier (`^\w*\w*Z`, `^.*.*X`);
    - a pattern over the step bound (criterion 5);
    - a pattern longer than 4,096 characters **that is not an exact literal form**;
    - a pattern that matches the empty string (`^.*`, `^`, and the literal form of the empty token, `^(?!\w)`).

    Each error's `str()` contains the rule id passed in and a reason, and contains neither the pattern text nor any token. Each error has `__cause__` and `__context__` equal to `None`. This holds when the caller calls it on its own, and also when the caller calls it while handling another exception (in an `except` block). The full `traceback.format_exception` output then holds no text of the pattern or of the caller's error. A test asserts all of this with a distinctive synthetic pattern string, in both modes.
  - (5) **No super-linear backtracking survives load; the step bound is pinned.** The test holds these fixed lists, written in the test and named in the docs. `C(k)` is the string of `k` synthetic non-BMP characters `chr(0x10000 + 2*i)` for `i in range(k)`. They are not adjacent, so `re` cannot fold them into a bitmap.
    - **Refused at compile:** `^(A|AA)+$`, `^(A*)*B`, `^(A+)+B`, `^\w*\w*\w*\w*Z`, `^.*.*.*X`, `^A?A?A?A?A?AAAAA`, `^\w{0,999}\w{0,999}Z`, the unanchored `\w*Z`, the security reviewer's slow class `"^.*[^" + C(2000) + "]{2000}!"`, and the shapes one step over the bound: `^.*(){1022}!`, `^.*(A){511}Z`, `^.*A{1022}Z`, `^.*A{1021}Z$` (over only because `$` counts one step), and `"^.*[^" + C(1022) + "]!"` (over only because a class costs its members).
    - **Accepted and fast (worst accepted shapes):** `^.*Z`, `^\w*Z`, `^(?:A|B|AB)\w{0,200}Z`, `^[A-Z ]+Z(?!\w)`, the literal form of a 1,000-character token, and the shapes exactly at the bound (`b = 1,024`): `^.*(){1021}!` (re's slow general group repeat), `^.*(A){510}Z`, `^.*A{1021}Z`, `^.*A{1020}Z$`, and the large legal class `"^.*[^" + C(1021) + "]!"`.

    Each accepted shape is run through the module against **failing** probes `"A" * (L - 1) + "#"` with `L` = 4,000 and 16,000 (no pattern contains `#`). The test asserts the probe does not match, and that each match returns within 1 s per 4,000 characters of probe, taking the best of 3 timings. (The slowest accepted shape costs about 4 µs per character, about 16 ms per 4,000 characters, so the margin is about 60×. A refused shape of the same family costs seconds.) The test also asserts `MAX_STEPS == 65536` and `MAX_STEPS_PER_CHARACTER == 1024`.
  - (6) **Exact literal forms always load; nothing compiles unchecked.**
    - The literal form of a synthetic 3,000-character token of `-` characters (a pattern of over 6,000 characters, since `re.escape` doubles each `-`) compiles through the one compile entry point, and matches that token.
    - A 4,097-character pattern that is *not* an exact literal form is refused for length. Two cases: `"^" + "A" * 4096`, and the long literal form above with one `\-` replaced by `\d`.
    - The module exports no function that compiles a pattern without the checks: `hasattr(module, "compile_mined")` is false. That `mining.py` holds no `re.compile` of a key is checked mechanically by criterion (10).
  - (7) **Miner unchanged in behaviour.** `tests/test_mining.py` still passes unmodified. Its asserts at `:594` and `:613` keep calling `re.compile(key).match` directly, so they pin that mined keys stay valid plain-`re` patterns, byte-identical to today's `_anchored` output.
  - (8) **Docs.** Proposal 0005 §6.1 contains a "Rule-pattern language" passage stating the decisions under *Design* below, including the step-bound model with class and `$` costs, the two limits (65,536 and 1,024 per character), and the exact-literal-form exemption. 0005's *Relation to the other proposals* says that 0004 applies "with two changes", the second being that 0004 §2's `^TOKEN\b` is replaced by the anchored form defined in §6.1.
  - (9) **A long flag list loads, and a non-word is refused.** `compile_flags` on 1,000 distinct synthetic flag words of 12 characters each (a combined pattern of over 13,000 characters, far over 4,096) returns a matcher, and that matcher carries on the 1st, 500th and 1,000th word followed by ` X`, and not on the 500th word followed by `X`. `mining.Exclusions(coa, (), those words)` (with a synthetic coa built as `tests/test_mining.py`'s `coa()` helper builds one, `:491`) constructs without error, as it does on `main` today. `compile_flags` on a list holding a non-flag word (`"A.B"`, `"(?I)X"`, `"lower"`, `""`) raises `RulePatternError` with the same privacy guarantees as criterion (4). `Exclusions` with the same list still raises `MiningError` naming `ambiguity_flags[i]` by position, because its validation runs before the module is called.
  - (10) **The miner switch is mechanical, not asserted.** The test locates `mining.py` with `importlib.util.find_spec("autobook.pipeline.mining").origin` inside the test body and parses it with `ast`. It asserts all of these:
    - every `re.compile(…)` call sits at module level or inside `_tags`. On `main` there are three more, in `Exclusions.__init__` (`:267`), `RuleSet.__init__` (`:376`) and `_tier4` (`:513`), so this assertion is red before the fix;
    - no function named `_anchored` is defined;
    - the module imports `autobook.pipeline.rule_pattern`, or a name from it.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Decide and document the rule-pattern language, and implement it as one module: build the literal form, compile and refuse a written pattern (exact literal forms always accepted), match a token, and match an ambiguity flag. Switch `mining.py` to it. / out of scope: the rules file, its parser, the rule engine and the precedence cascade (#42; this bundle provides what #42 calls); the candidate file (#179); mining itself (#178, merged; only its anchoring and compile source change); LLM-drafted patterns (#45); any change to normalisation (`normaliser.py`), including any token-length cap; any new runtime dependency (the third-party `regex` package's timeout was considered and rejected, see *Alternatives*); the threat model (`.oss-scanner/threat_model.md`): no attacker-reachable pattern source exists until #42/#45, and the gate classifies this path as not security-relevant.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (125 of 129 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #186’s shared memo-pattern language and miner integration, including literal token boundaries, private refusals, and bounded matching before #42 exposes rules-file patterns.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines what must round-trip unchanged, which patterns are refused, and what #42 still owes, so the library can be judged without treating it as the finished rule engine (`brief.md:19`, `brief.md:52`, `brief.md:62`). |
| C2 Reproduction (red pre-fix) | PASS | With production changes stashed, the miner AST tests found three direct key/flag compiles, retained private anchoring, and no shared import. Most other failures show only that the new module is absent (`tests/test_rule_pattern.py:591`, `gate-logs/C4-verify.log:4358`). |
| C3 Change | NEEDS-HUMAN | Decide whether to add the new 100-level nesting cap to the public grammar before #42 adopts it. A synthetic pattern nested 101 levels compiled and matched in CPython 3.14 but was refused by the patch, so this is a compatibility choice beyond the brief’s compile-failure rule (`brief.md:109`, `src/autobook/pipeline/rule_pattern.py:476`, `docs/design/proposals/draft/0005-beancount-ledger.md:909`). |
| C4 Verification (red→green) | PASS | Independent Python 3.13 run with production stashed/restored went from 125 failed and 38 passed to 163 passed, including unchanged mining tests. Frozen logs show the exact nox gate and container collection passed (`gate-logs/C4-ci.log:123`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-verify.log:4544`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the checked compiler enforce the promised quantifier grammar before rules are persisted. It accepted unlisted `^A{,2}Z` and `^A{,}Z`, refused `^A{0000000002}Z` despite its equivalence to accepted `^A{2}Z`, and counted `{2,0000000002}` as variable, misrefusing a valid fixed-repeat pattern with a separate `.*` (`src/autobook/pipeline/rule_pattern.py:558`, `src/autobook/pipeline/rule_pattern.py:578`, `docs/design/proposals/draft/0005-beancount-ledger.md:902`). |
| T1 Structure | PASS | The matcher stays in the pipeline with standard-library imports, and the two miner key sites share one checked API without changing classification order or ledger access (`src/autobook/pipeline/rule_pattern.py:31`, `src/autobook/pipeline/mining.py:370`, `src/autobook/pipeline/mining.py:390`, `src/autobook/pipeline/mining.py:506`). |
| T2 Shape | PASS | The draft proposal amends the frozen proposal by reference, and no rules-file or model input is wired to the matcher in this patch. The frozen threat-model selector recorded no security-relevant path touched (`docs/design/proposals/draft/0005-beancount-ledger.md:3584`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The stipulated timing cases passed locally, including an empty flag set on a 10-million-character token and at-limit failing matches at 4,000 and 16,000 characters. The over-limit controls were refused (`tests/test_rule_pattern.py:203`, `tests/test_rule_pattern.py:384`, `tests/test_rule_pattern.py:392`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The gate deferred the user-impact opener and tracker audit to its required publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by all five changed paths before publishing, including closed or rejected work. The brief records path-level searches for the miner, proposal and rule-pattern module, but does not show both test paths were checked, and the disposable target has only a synthetic base commit and no remote (`brief.md:76`, `tests/test_rule_pattern.py:1`, `tests/test_skeleton.py:31`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that v1 covers the hand-written patterns expected in #42 and that uncapped literal keys and validated flag lists are the right compatibility exceptions. That choice determines what users can load despite the general matching limits (`brief.md:140`, `brief.md:183`, `docs/design/proposals/draft/0005-beancount-ledger.md:946`). |

The applied target matched the supplied patch by reverse-apply check. The local docs, spelling, licence unit tests, and formatting and lint on the changed Python files passed. The broader local run had 1,851 passes, with failures confined to the unchanged Paperless tests where the sandbox denied socket creation, and skips for missing GnuCash and Fava. Docker access was denied locally. The frozen nox log records 1,954 passes, with GnuCash skipped as expected, and the frozen Docker log records 1,974 tests collected. Neither local restriction is a defect in the patch (`tests/test_paperless.py:237`, `tests/test_paperless.py:780`, `gate-logs/C4-ci.log:91`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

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

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether to add the new 100-level nesting cap to the public grammar before #42 adopts it. A synthetic pattern nested 101 levels compiled and matched in CPython 3.14 but was refused by the patch, so this is a compatibility choice beyond the brief’s compile-failure rule (`brief.md:109`, `src/autobook/pipeline/rule_pattern.py:476`, `docs/design/proposals/draft/0005-beancount-ledger.md:909`).
- [ ] C5 Causal adequacy — Make the checked compiler enforce the promised quantifier grammar before rules are persisted. It accepted unlisted `^A{,2}Z` and `^A{,}Z`, refused `^A{0000000002}Z` despite its equivalence to accepted `^A{2}Z`, and counted `{2,0000000002}` as variable, misrefusing a valid fixed-repeat pattern with a separate `.*` (`src/autobook/pipeline/rule_pattern.py:558`, `src/autobook/pipeline/rule_pattern.py:578`, `docs/design/proposals/draft/0005-beancount-ledger.md:902`).
- [ ] T5 Judgment — Confirm prior art by all five changed paths before publishing, including closed or rejected work. The brief records path-level searches for the miner, proposal and rule-pattern module, but does not show both test paths were checked, and the disposable target has only a synthetic base commit and no remote (`brief.md:76`, `tests/test_rule_pattern.py:1`, `tests/test_skeleton.py:31`).
- [ ] Validation — fitness-to-purpose — Confirm that v1 covers the hand-written patterns expected in #42 and that uncapped literal keys and validated flag lists are the right compatibility exceptions. That choice determines what users can load despite the general matching limits (`brief.md:140`, `brief.md:183`, `docs/design/proposals/draft/0005-beancount-ledger.md:946`).
- [ ] **Low** (not reachable on this diff; reachable once #42 loads a rules file) — `src/autobook/pipeline/rule_pattern.py:531`, with `_repeatable` at `:537` and the match at `:178`. **The step bound limits time, not memory, and a variable quantifier on a group costs 32–80 bytes of heap per token character.**
- [ ] **`compile_flags` is a second compile door, and the brief does not say whether it is checked or what happens when it refuses.**
- [ ] **The miner switch is a second change with no red→green proof, and criterion 6's "mining.py holds no `re.compile` of a key" has no verifier.**
- [ ] **"Written to fail against v3" is not something any gate checks.**
- [ ] **The docs edit touches a second 0005 section, and the ordering note only clears conflicts for §6.1.**
- [ ] **Two criteria assert wall-clock time, and one rests on an engine detail the brief has not shown.**
- [ ] C1 Spec — Decide how long mined keys should cross into #42. A 4,097-character key made from a valid normalised token matched in the miner but was refused by the written-rule loader, so byte-identical mining, the universal 4,096-character cap, and round-trip compatibility cannot all hold as stated (`src/autobook/pipeline/normaliser.py:105`, `src/autobook/pipeline/rule_pattern.py:107`, `src/autobook/pipeline/rule_pattern.py:349`).
- [ ] C3 Change — Ratify the new dialect restrictions or return them to Plan. The 256-path limit, grouped-only alternation, and ban on repeating groups that can consume no text refuse forms not expressly excluded by the brief and affect which patterns users can load (`docs/design/proposals/draft/0005-beancount-ledger.md:903`).
- [ ] T5 Judgment — Clear prior art by affected path before accepting novelty. The brief records merged PRs #187 and #189 and no overlapping PR, but path-scoped local history exposes only the snapshot and GitHub was unreachable for independent merged and closed/rejected checks (`brief.md:41`, `src/autobook/pipeline/mining.py:505`).
- [ ] **Criterion (5) requires a rule the Design leaves optional.** Criterion (5) says "`^(A|AA)+$`-shaped … patterns are refused at compile". `^(A|AA)+$` has **no nested quantifier**: it is one `+` over an alternation of literals. Design rule 5 only commits to "At minimum, nested quantifiers are refused". The overlapping-alternation rule is left to Do ("Do states the exact rule") and to sign-off (*Open questions*: "The exact nested-quantifier and overlap rule … the human confirms at sign-off"). So the test spec forces Do to design and implement overlap detection, which is heuristic in general, and the human only sees the rule after the fact. Fix: pin the exact refusal rule in the brief. One option: refuse any quantified group that contains an alternation or a quantifier. Alternatively, drop the `(A|AA)+` case from (5).
- [ ] **Criterion (5) cannot fail, and it does not cover the stated motivation.** The Motivation says "a user-written pattern must not be able to hang a run". But (5) times only "every accepted pattern **in the test**", and Do chooses those patterns. Polynomial blow-up with no nesting, no group and no alternation passes rule 5 as written: `\w*\w*\w*\w*Z`, or `.*.*.*X`. Rule 3 makes this worse. `search` semantics (`brief.md:54`) retries at every start position and adds a factor of *n* over the miner's current `.match` (`mining.py:407,479`). An unanchored hand-written pattern on a 4,000-character token can run for minutes in CPython `re`. Fix one of two ways. Either state a fixed set of adversarial *accepted-shape* patterns in (5) (adjacent unbounded quantifiers, unanchored), or narrow the claim to "exponential backtracking" and record the polynomial risk as accepted. Bounding adjacent unbounded quantifiers or requiring a `^` anchor would also close it.
- [ ] **The dialect is underspecified for Python ≥ 3.11 constructs, and the brief does not say how structure is inspected.** `pyproject.toml:10` says `requires-python = ">=3.11"`. 3.11 added atomic groups `(?>…)` and possessive quantifiers `*+`, `++`, `?+`. Rule 5 neither allows nor refuses them, and a "nested quantifier" walker has to classify `POSSESSIVE_REPEAT`/`ATOMIC_GROUP` nodes. The checks in rule 5 need a parse tree. The only stdlib source is the private `re._parser`; `sre_parse` is deprecated since 3.11 and warns. "Standard library only" (`brief.md:66`) silently accepts depending on a private, version-unstable API. Fix: say whether `re._parser` is sanctioned, or require a hand-written tokenizer. Decide whether atomic groups and possessive quantifiers are allowed (they are a ReDoS mitigation) or refused.
- [ ] **The issue's "Done when" is not met by this bundle, and the brief does not say so.** The thread says: "A pattern mined from a token ending in punctuation matches that token **in the rule engine**" and "A pattern the language refuses is **reported at its rule**". The brief defers the engine and parser to #42 (`brief.md:32`) and tests only module-level behaviour. That is a reasonable split, but the brief should state that this bundle's PR must not close #186, or that #186's last two Done-when items move to #42. Otherwise sign-off may accept an issue as done while its acceptance text is still unmet.
- [ ] **The claim in criterion (6) that the test "now runs through the module" is only half true.** `tests/test_mining.py:613` and `:594` assert with `re.compile(candidate.key).match(...)` directly, not through the module. Since the test stays "unmodified", it keeps proving that mined keys are valid under plain `re.match`, not that the module's `search`-based matcher agrees. Either let (6) allow those two asserts to call the module's match function, or add a case to (1)/(2) that shows module-match equals `re.match` for mined keys. That equivalence is what keeps the `_matching` bisect-prefix shortcut (`mining.py:463-481`) sound.
- [ ] **Refusal privacy only covers `str()`.** Criterion (4) checks that the error's `str()` holds no pattern text. If Do wraps `re.error` with `raise … from err`, the chained `__cause__` keeps `err.pattern` (the full private pattern) and shows up in tracebacks and logs. Add "raised `from None`, or `__cause__`/`__context__` carry no pattern" to (4), since privacy (0004 *Privacy*) is the stated reason for the rule.
- [ ] **The empty-token refusal does not match its stated rationale.** Rule 5 refuses a pattern that "matches the empty token (it would decide every row)". But `.`, `^\S` and `\w` match every non-empty token and pass. Either narrow the rationale or state that match-all patterns are accepted on purpose. This matters because 0005 §6.1 (`0005-beancount-ledger.md:859`) is the spec users read.
- [ ] C1 Spec — Decide whether an over-limit mined key must be promotable unchanged into a #42 rule — the brief promises one language and uncapped mined keys, but a synthetic 4,098-character key matched in the miner and was refused by the written-rule compiler (`brief.md:58`, `brief.md:70`, `src/autobook/pipeline/rule_pattern.py:122`, `src/autobook/pipeline/rule_pattern.py:416`).
- [ ] T5 Judgment — Confirm the affected-path search covered merged and closed or rejected work so this language does not reopen a settled decision. The brief records #187 and #189, but local `git log --all -- <changed paths>` returned only the synthetic base `5d1b5c4`, and the target has no remote (`brief.md:41`).
- [ ] **"Linear" is true, but the constant the bound admits is large.** One accepted rule costs about 17 µs per token character. `^[AB]*(){4000}!` measured 0.004 s on a 200-character memo, 0.30 s on 16,000 characters and 1.70 s on 100,000 characters (`rule_pattern.py:48` `MAX_STEPS_PER_CHARACTER = 4096`). At ordinary memo lengths, 100 such rules × 10,000 rows is roughly 4,000 s for one run. The brief did not set these limits (65,536 and 4,096). The builder chose them to answer last round's quadratic `{n}` finding. The docs call them "deliberately tight" (`docs/design/proposals/draft/0005-beancount-ledger.md:925-931`). The human should confirm the constants, or lower the per-character limit, before #45 and rule packs send patterns that are not the user's own through `compile_pattern`.
- [ ] **A premise in the brief is false, and the patch documents the gap rather than closing it.** Brief rule 5 says that "no mined key is ever refused by" the 4,096-character limit. But normalised tokens have no length cap, and `re.escape` can double their length. I checked: `compile_pattern("r", literal_pattern(". " * 1023))` (a 2,046-character token) is **refused**, and so is `literal_pattern("A" * 4093)`. The miner avoids this with `compile_mined` (`rule_pattern.py:122`), which skips the checks. The docs say so (`0005-beancount-ledger.md:934-937`). But the brief also requires #42 to compile *every* rules-file `match` through `compile_pattern`. So a mined candidate from a long token, once written out (#179) and loaded again, is refused. The human should decide: accept this, cap mined token length, or exempt literal forms from the length limit.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the checked compiler enforce the promised quantifier grammar before rules are persisted. It accepted unlisted `^A{,2}Z` and `^A{,}Z`, refused `^A{0000000002}Z` despite its equivalence to accepted `^A{2}Z`, and counted `{2,0000000002}` as variable, misrefusing a valid fixed-repeat pattern with a separate `.*` (`src/autobook/pipeline/rule_pattern.py:558`, `src/autobook/pipeline/rule_pattern.py:578`, `docs/design/proposals/draft/0005-beancount-ledger.md:902`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
