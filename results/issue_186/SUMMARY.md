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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (140 of 144 failed), green with it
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

Review of #186 — define one checked memo-pattern language, preserve mined keys and ambiguity-flag matching, and prove that the fixed-step limit and long-key reload hold independently.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The criteria pin token boundaries, private refusals, both budgets and compatibility, with the rules-file and engine integration explicitly left to #42 (`brief.md:19`, `brief.md:40`, `brief.md:62`, `brief.md:208`). |
| C2 Reproduction (red pre-fix) | PASS | The base with the bundle tests retained produced 140 failures and 4 passes. The three miner AST assertions fail on the old compile sites, helper and missing import, independently of the expected new-module import failures (`tests/test_rule_pattern.py:680`, `tests/test_rule_pattern.py:687`, `tests/test_rule_pattern.py:697`, `gate-logs/C4-verify.log:5040`). |
| C3 Change | NEEDS-HUMAN | Ratify the documented 100-level nesting cap as part of v1 — it rules out otherwise valid deeply nested patterns to keep regex compilation away from CPython's recursion ceiling (`docs/design/proposals/draft/0005-beancount-ledger.md:912`, `tests/test_rule_pattern.py:327`, `brief.md:212`). |
| C4 Verification (red→green) | PASS | An independent CPython 3.13 run went from 140 failures to 144 passes, with 53 further mining and import-boundary tests passing. Frozen evidence confirms the same red→green, 1,969 CI tests passed and 1,989 container tests collected (`gate-logs/C4-verify.log:5044`, `gate-logs/C4-ci.log:93`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | One checked compiler closes the unchecked miner path while preserving the literal boundary at punctuation and the sorted-prefix assumption. The fix addresses the shared rule semantics directly and introduces no optional-capability probe (`src/autobook/pipeline/rule_pattern.py:181`, `src/autobook/pipeline/rule_pattern.py:207`, `src/autobook/pipeline/mining.py:370`, `src/autobook/pipeline/mining.py:463`, `tests/test_rule_pattern.py:154`). |
| T1 Structure | PASS | The standard-library-only pattern module leaves ledger, process and dependency boundaries intact. The miner still gives ambiguity flags precedence over tier-4 decisions, so the extraction does not erode abstention (`src/autobook/pipeline/rule_pattern.py:31`, `src/autobook/pipeline/mining.py:390`, `tests/test_import_boundary.py:46`). |
| T2 Shape | PASS | Current callers compile mined literal keys or validated flag words, with parser-supplied pattern text deferred to #42. Synthetic tests exercise private exception output, and the threat-model gate reports no classified path touched (`src/autobook/pipeline/mining.py:259`, `src/autobook/pipeline/mining.py:506`, `tests/test_rule_pattern.py:265`, `gate-logs/T2-threat-model.log:10`, `brief.md:66`). |
| T3 Runtime | NEEDS-HUMAN | Decide whether v1 can carry the capturing-group memory risk into hand-written rules — the step budget and timing tests constrain match work but do not bound capture bookkeeping on long tokens (`src/autobook/pipeline/rule_pattern.py:463`, `src/autobook/pipeline/rule_pattern.py:514`, `tests/test_rule_pattern.py:468`, `brief.md:212`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The substantive PR-body and tracker audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm that prior art on both affected test paths needs no reconciliation — the brief records the merged and closed/rejected search for the three product paths, but does not name either test path, and the supplied one-commit snapshot has no PR history (`brief.md:76`, `tests/test_rule_pattern.py:455`, `tests/test_skeleton.py:31`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the v1 whitelist and limits cover expected #42 hand-written rules and that the validated flag-list exemption preserves the configurations worth supporting — these choices set the persisted rules-file contract (`brief.md:143`, `brief.md:183`, `docs/design/proposals/draft/0005-beancount-ledger.md:895`, `docs/design/proposals/draft/0005-beancount-ledger.md:950`). |

Both requested assertions catch their intended regression. In independent in-memory probes, restricting the literal exemption to `LiteralPattern` failed the plain-string reload assertion, and raising the fixed-step ceiling by one failed the one-over refusal assertion (`tests/test_rule_pattern.py:495`, `tests/test_rule_pattern.py:455`).

The local docs, typos and import-boundary checks passed. The wider local suite hit a host restriction only in Paperless socket tests, reproduced on the unchanged base (`tests/test_paperless.py:115`, `tests/test_paperless.py:787`). The frozen 3.14 CI run passed the Paperless tests and the pinned format, lint, type and licence checks. Docker was inaccessible locally, so the frozen container collection log supplies that evidence (`gate-logs/C4-ci.log:79`, `gate-logs/C4-ci.log:123`, `gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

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

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C3 Change — Ratify the documented 100-level nesting cap as part of v1 — it rules out otherwise valid deeply nested patterns to keep regex compilation away from CPython's recursion ceiling (`docs/design/proposals/draft/0005-beancount-ledger.md:912`, `tests/test_rule_pattern.py:327`, `brief.md:212`).
- [x] T3 Runtime — Decide whether v1 can carry the capturing-group memory risk into hand-written rules — the step budget and timing tests constrain match work but do not bound capture bookkeeping on long tokens (`src/autobook/pipeline/rule_pattern.py:463`, `src/autobook/pipeline/rule_pattern.py:514`, `tests/test_rule_pattern.py:468`, `brief.md:212`).
- [x] T5 Judgment — Confirm that prior art on both affected test paths needs no reconciliation — the brief records the merged and closed/rejected search for the three product paths, but does not name either test path, and the supplied one-commit snapshot has no PR history (`brief.md:76`, `tests/test_rule_pattern.py:455`, `tests/test_skeleton.py:31`).
- [x] Validation — fitness-to-purpose — Confirm that the v1 whitelist and limits cover expected #42 hand-written rules and that the validated flag-list exemption preserves the configurations worth supporting — these choices set the persisted rules-file contract (`brief.md:143`, `brief.md:183`, `docs/design/proposals/draft/0005-beancount-ledger.md:895`, `docs/design/proposals/draft/0005-beancount-ledger.md:950`).
- [x] **`compile_flags` is a second compile door, and the brief does not say whether it is checked or what happens when it refuses.**
- [x] **The miner switch is a second change with no red→green proof, and criterion 6's "mining.py holds no `re.compile` of a key" has no verifier.**
- [x] **"Written to fail against v3" is not something any gate checks.**
- [x] **The docs edit touches a second 0005 section, and the ordering note only clears conflicts for §6.1.**
- [x] **Two criteria assert wall-clock time, and one rests on an engine detail the brief has not shown.**
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] C3 Change — Decide whether to add the new 100-level nesting cap to the public grammar before #42 adopts it. A synthetic pattern nested 101 levels compiled and matched in CPython 3.14 but was refused by the patch, so this is a compatibility choice beyond the brief’s compile-failure rule (`brief.md:109`, `src/autobook/pipeline/rule_pattern.py:476`, `docs/design/proposals/draft/0005-beancount-ledger.md:909`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_186: decide before #42 whether to cap memo length or drop plain capturing groups — the capturing-group memory risk was accepted at this sign-off, and no memo length cap exists on `main`.
