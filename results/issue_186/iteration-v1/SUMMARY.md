# Result — issue 186 / rule-pattern-language

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: One definition of what a rule's memo pattern is and how it matches a normalised token, written in proposal 0005 §6.1 and implemented once in `src/autobook/pipeline/rule_pattern.py`. It covers a mined pattern, a hand-written one, an LLM-drafted one and an ambiguity flag. The miner (`mining.py`) uses the module instead of its private anchoring, so the mined form and the engine's matching cannot drift apart. A pattern outside the language is refused when it is loaded, naming the rule and never a memo.
- Success criterion: On synthetic tokens, `tests/test_rule_pattern.py` shows all of the following:
  - (1) **Punctuation-ending tokens.** The mined form built by the module for `MUSTER GMBH.` matches the token `MUSTER GMBH.` and `MUSTER GMBH. FILIALE 3`. The mined form for `SHOP*` matches `SHOP*` and `SHOP* 123`.
  - (2) **Token boundary.** The mined form for `ZETA` matches `ZETA` and `ZETA MARKT` but not `ZETAX`. A hand-written pattern `^ZETA(?!\w)` compiled through the module behaves identically on the same three tokens. **Module match equals `re.match` for mined keys:** for the mined forms of a fixed synthetic token set (including `MUSTER GMBH.`, `SHOP*`, `ZETA`, `ZETA MARKT`) and a fixed set of probe tokens, the module's match function returns a match exactly when `re.compile(key).match(probe)` does. This equivalence keeps `mining._matching`'s sorted-prefix shortcut (`mining.py:463-481`) sound.
  - (3) **Ambiguity flags use the same matching.** A flag word `PAYPAL` carries on `PAYPAL .VENDORX` and on `PAYPAL`, not on `PAYPALX`, through the module's flag function.
  - (4) **Refusal names the rule, never the memo.** Compiling each of these raises the module's error: a pattern that does not compile; a construct outside the whitelist of rule 5 (a backreference, a lookbehind, an inline flag group `(?i)`, a named group, an atomic group `(?>…)`, a possessive quantifier `A*+`); a pattern without a leading `^`; a quantified group containing a quantifier (`^(A+)+`) or an alternation (`^(A|AA)+$`); a second variable quantifier (`^\w*\w*Z`, `^.*.*X`); a quantifier inside a lookahead; a pattern longer than the module's stated limit; and a pattern that matches the empty string (`^.*`, `^`). Each error's `str()` contains the rule id passed in and a reason, and contains neither the pattern text nor any token. Each error has `__cause__` and `__context__` equal to `None` (raised `from None`), so a traceback cannot carry `re.error.pattern`. A test asserts all of this with a distinctive synthetic pattern string.
  - (5) **No super-linear backtracking survives load.** The test holds a **fixed** adversarial list, and every entry is refused at compile: `^(A|AA)+$`, `^(A*)*B`, `^(A+)+B`, `^\w*\w*\w*\w*Z`, `^.*.*.*X`, `^A?A?A?A?A?AAAAA`, `^\w{0,999}\w{0,999}Z` and the unanchored `\w*Z`. Every pattern of a fixed **worst accepted shapes** list (`^.*Z`, `^\w*Z`, `^(?:A|B|AB)\w{0,200}Z`, `^[A-Z ]+Z(?!\w)`, and the mined form of a 1,000-character token), run through the module against a 4,000-character `A…A!` token, returns within a wall-clock bound stated in the test (for example 1 s). Both lists are written in the test and named in the docs, so neither is Do's to choose.
  - (6) **Miner unchanged in behaviour.** `tests/test_mining.py` still passes unmodified. Its asserts at `:594` and `:613` keep calling `re.compile(key).match` directly, so they pin that mined keys stay valid plain-`re` patterns. Criterion (2)'s equivalence case is what ties the module's matcher to them.
  - (7) **Docs.** Proposal 0005 §6.1 contains a "Rule-pattern language" passage stating the decisions under *Design* below. 0005's *Relation to the other proposals* says that 0004 applies "with two changes", the second being that 0004 §2's `^TOKEN\b` is replaced by the anchored form defined in §6.1.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Decide and document the rule-pattern language, and implement it as one module: build the mined/literal form, compile and refuse a written pattern, match a token, and match an ambiguity flag. Switch `mining.py` to it. / out of scope: the rules file, its parser, the rule engine and the precedence cascade (#42; this bundle provides what #42 calls); the candidate file (#179); mining itself (#178, merged; only its anchoring source changes); LLM-drafted patterns (#45); any change to normalisation (`normaliser.py`); any new runtime dependency (the third-party `regex` package's timeout was considered and rejected, see *Alternatives*).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (112 of 116 failed), green with it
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

Review issue #186’s shared memo-pattern language, including punctuation-safe mined keys, ambiguity flags, and load-time refusal of unsafe written patterns.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide how long mined keys should cross into #42. A 4,097-character key made from a valid normalised token matched in the miner but was refused by the written-rule loader, so byte-identical mining, the universal 4,096-character cap, and round-trip compatibility cannot all hold as stated (`src/autobook/pipeline/normaliser.py:105`, `src/autobook/pipeline/rule_pattern.py:107`, `src/autobook/pipeline/rule_pattern.py:349`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, all 111 focused tests ran and failed in their bodies because the shared module was absent. This reproduces the missing shared contract, not a punctuation regression in the old miner (`tests/test_rule_pattern.py:45`, `tests/test_rule_pattern.py:65`). |
| C3 Change | NEEDS-HUMAN | Ratify the new dialect restrictions or return them to Plan. The 256-path limit, grouped-only alternation, and ban on repeating groups that can consume no text refuse forms not expressly excluded by the brief and affect which patterns users can load (`docs/design/proposals/draft/0005-beancount-ledger.md:903`). |
| C4 Verification (red→green) | PASS | Independently observed 111 focused failures before and 111 passes after. Frozen runs show the full bundle went from 112 failures to 116 passes, CI passed including mining, and the container collected 1,961 tests (`tests/test_rule_pattern.py:119`, `gate-logs/C4-verify.log:13`, `gate-logs/C4-verify.log:3864`, `gate-logs/C4-ci.log:66`, `gate-logs/C4-ci.log:92`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the literal-form return value safe to represent in diagnostics. Its `repr()` exposed the synthetic private name even though compiled values hid it, and the privacy test only covers compiled values (`src/autobook/pipeline/rule_pattern.py:74`, `tests/test_rule_pattern.py:273`). |
| T1 Structure | PASS | The matcher stays in a standard-library pipeline module, the miner preserves the sorted-prefix shortcut, and the frozen accepted proposal is not edited (`src/autobook/pipeline/rule_pattern.py:23`, `src/autobook/pipeline/mining.py:456`, `docs/design/proposals/draft/0005-beancount-ledger.md:3551`). |
| T2 Shape | PASS | Synthetic tests compare both compile paths with plain `re.match` and check ambiguity flag boundaries and sanitised refusals. The frozen threat-model scanner reported no covered path touched, which does not assess regex safety (`tests/test_rule_pattern.py:119`, `tests/test_rule_pattern.py:138`, `tests/test_rule_pattern.py:250`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | All seven accepted-shape timing cases met the one-second bound on the 4,000-character fixture, and the fixed adversarial list was refused at load. This verifies the stated fixture budget, not latency for every legal pattern (`tests/test_rule_pattern.py:40`, `tests/test_rule_pattern.py:288`, `tests/test_rule_pattern.py:327`). |
| T4 Contribution | N/A | The PR description is absent by design at Check. The contribution-artifact audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Clear prior art by affected path before accepting novelty. The brief records merged PRs #187 and #189 and no overlapping PR, but path-scoped local history exposes only the snapshot and GitHub was unreachable for independent merged and closed/rejected checks (`brief.md:41`, `src/autobook/pipeline/mining.py:505`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether this strict v1 dialect is usable for hand-written and LLM-drafted rules before #42 makes it a public contract. The synthetic cases validate mechanics and the stated timing limit, not coverage of representative rule packs (`docs/design/proposals/draft/0005-beancount-ledger.md:865`, `docs/design/proposals/draft/0005-beancount-ledger.md:919`). |

Reviewer evidence

- The normaliser preserved the lengths of synthetic all-letter tokens of 4,089 and 4,090 characters. The first yielded a 4,096-character pattern accepted by both paths. The second yielded a 4,097-character pattern that `compile_mined` matched and `compile_pattern` refused with a rule ID and the length reason. The checked-in equivalence matrix exercises only short keys (`tests/test_rule_pattern.py:90`).
- For the same synthetic marker, the literal key exposed it in `repr()` and all three compiled wrappers omitted it. The direct shared boundary definition replaces the private miner implementation. There is no optional-capability probe or symptom guard on that path (`src/autobook/pipeline/rule_pattern.py:74`, `src/autobook/pipeline/mining.py:505`).
- The local nox rerun passed spelling and docs, including all six docs-check tests. Package resolution blocked the other full nox sessions, the system Python lacked existing application dependencies for the mining and full skeleton reruns, and the Docker socket was unavailable. The frozen CI and collection outputs substantiate those passes on the gate host. These are reviewer-host limitations, not an unmet dependency of the patch (`gate-logs/C4-ci.log:12`, `gate-logs/C4-ci.log:90`, `gate-logs/C4-testenv-collect.log:10`).
- Path-scoped `git log --all` returned the synthetic base commit for the proposal, `mining.py`, and `test_skeleton.py`, and no history for the two new files. It cannot establish the history of merged or rejected alternatives. The target matched the supplied patch after restoring it.

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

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

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Decide how long mined keys should cross into #42. A 4,097-character key made from a valid normalised token matched in the miner but was refused by the written-rule loader, so byte-identical mining, the universal 4,096-character cap, and round-trip compatibility cannot all hold as stated (`src/autobook/pipeline/normaliser.py:105`, `src/autobook/pipeline/rule_pattern.py:107`, `src/autobook/pipeline/rule_pattern.py:349`).
- [ ] C3 Change — Ratify the new dialect restrictions or return them to Plan. The 256-path limit, grouped-only alternation, and ban on repeating groups that can consume no text refuse forms not expressly excluded by the brief and affect which patterns users can load (`docs/design/proposals/draft/0005-beancount-ledger.md:903`).
- [ ] C5 Causal adequacy — Make the literal-form return value safe to represent in diagnostics. Its `repr()` exposed the synthetic private name even though compiled values hid it, and the privacy test only covers compiled values (`src/autobook/pipeline/rule_pattern.py:74`, `tests/test_rule_pattern.py:273`).
- [ ] T5 Judgment — Clear prior art by affected path before accepting novelty. The brief records merged PRs #187 and #189 and no overlapping PR, but path-scoped local history exposes only the snapshot and GitHub was unreachable for independent merged and closed/rejected checks (`brief.md:41`, `src/autobook/pipeline/mining.py:505`).
- [ ] Validation — fitness-to-purpose — Decide whether this strict v1 dialect is usable for hand-written and LLM-drafted rules before #42 makes it a public contract. The synthetic cases validate mechanics and the stated timing limit, not coverage of representative rule packs (`docs/design/proposals/draft/0005-beancount-ledger.md:865`, `docs/design/proposals/draft/0005-beancount-ledger.md:919`).
- [ ] **The docs claim the run time grows "only linearly", and that is false.** See `docs/design/proposals/draft/0005-beancount-ledger.md:919-921`. A fixed count `{n}` is not treated as a variable quantifier, and its size is not capped (`src/autobook/pipeline/rule_pattern.py:324`). So one `.*` followed by a long fixed count backtracks in O(n·m) time. Up to 256 such branches are allowed (`MAX_ALTERNATIVES`, `rule_pattern.py:46`), which multiplies that cost.
- [ ] **Low** (for now: today the only planned caller is the user's own trusted rules file; this becomes a hang reachable from a statement once #45 or rule packs feed patterns through `compile_pattern`). `src/autobook/pipeline/rule_pattern.py:322-324`. Fixed repeat counts `{n}` are exempt from both the variable-quantifier rule and the size limits. The 4,096-character limit (`:41-42`) bounds the pattern's text, but not its repeat counts, because `{999999}` is only 8 characters. So one variable quantifier followed by a large fixed count is accepted, and its match time grows with the square of the token's length. That contradicts the docs' claim at `docs/design/proposals/draft/0005-beancount-ledger.md:919-921` ("grows only linearly with the token's length").
- [ ] **Criterion (5) requires a rule the Design leaves optional.** Criterion (5) says "`^(A|AA)+$`-shaped … patterns are refused at compile". `^(A|AA)+$` has **no nested quantifier**: it is one `+` over an alternation of literals. Design rule 5 only commits to "At minimum, nested quantifiers are refused". The overlapping-alternation rule is left to Do ("Do states the exact rule") and to sign-off (*Open questions*: "The exact nested-quantifier and overlap rule … the human confirms at sign-off"). So the test spec forces Do to design and implement overlap detection, which is heuristic in general, and the human only sees the rule after the fact. Fix: pin the exact refusal rule in the brief. One option: refuse any quantified group that contains an alternation or a quantifier. Alternatively, drop the `(A|AA)+` case from (5).
- [ ] **Criterion (5) cannot fail, and it does not cover the stated motivation.** The Motivation says "a user-written pattern must not be able to hang a run". But (5) times only "every accepted pattern **in the test**", and Do chooses those patterns. Polynomial blow-up with no nesting, no group and no alternation passes rule 5 as written: `\w*\w*\w*\w*Z`, or `.*.*.*X`. Rule 3 makes this worse. `search` semantics (`brief.md:54`) retries at every start position and adds a factor of *n* over the miner's current `.match` (`mining.py:407,479`). An unanchored hand-written pattern on a 4,000-character token can run for minutes in CPython `re`. Fix one of two ways. Either state a fixed set of adversarial *accepted-shape* patterns in (5) (adjacent unbounded quantifiers, unanchored), or narrow the claim to "exponential backtracking" and record the polynomial risk as accepted. Bounding adjacent unbounded quantifiers or requiring a `^` anchor would also close it.
- [ ] **The dialect is underspecified for Python ≥ 3.11 constructs, and the brief does not say how structure is inspected.** `pyproject.toml:10` says `requires-python = ">=3.11"`. 3.11 added atomic groups `(?>…)` and possessive quantifiers `*+`, `++`, `?+`. Rule 5 neither allows nor refuses them, and a "nested quantifier" walker has to classify `POSSESSIVE_REPEAT`/`ATOMIC_GROUP` nodes. The checks in rule 5 need a parse tree. The only stdlib source is the private `re._parser`; `sre_parse` is deprecated since 3.11 and warns. "Standard library only" (`brief.md:66`) silently accepts depending on a private, version-unstable API. Fix: say whether `re._parser` is sanctioned, or require a hand-written tokenizer. Decide whether atomic groups and possessive quantifiers are allowed (they are a ReDoS mitigation) or refused.
- [ ] **The issue's "Done when" is not met by this bundle, and the brief does not say so.** The thread says: "A pattern mined from a token ending in punctuation matches that token **in the rule engine**" and "A pattern the language refuses is **reported at its rule**". The brief defers the engine and parser to #42 (`brief.md:32`) and tests only module-level behaviour. That is a reasonable split, but the brief should state that this bundle's PR must not close #186, or that #186's last two Done-when items move to #42. Otherwise sign-off may accept an issue as done while its acceptance text is still unmet.
- [ ] **The claim in criterion (6) that the test "now runs through the module" is only half true.** `tests/test_mining.py:613` and `:594` assert with `re.compile(candidate.key).match(...)` directly, not through the module. Since the test stays "unmodified", it keeps proving that mined keys are valid under plain `re.match`, not that the module's `search`-based matcher agrees. Either let (6) allow those two asserts to call the module's match function, or add a case to (1)/(2) that shows module-match equals `re.match` for mined keys. That equivalence is what keeps the `_matching` bisect-prefix shortcut (`mining.py:463-481`) sound.
- [ ] **Refusal privacy only covers `str()`.** Criterion (4) checks that the error's `str()` holds no pattern text. If Do wraps `re.error` with `raise … from err`, the chained `__cause__` keeps `err.pattern` (the full private pattern) and shows up in tracebacks and logs. Add "raised `from None`, or `__cause__`/`__context__` carry no pattern" to (4), since privacy (0004 *Privacy*) is the stated reason for the rule.
- [ ] **The empty-token refusal does not match its stated rationale.** Rule 5 refuses a pattern that "matches the empty token (it would decide every row)". But `.`, `^\S` and `\w` match every non-empty token and pass. Either narrow the rationale or state that match-all patterns are accepted on purpose. This matters because 0005 §6.1 (`0005-beancount-ledger.md:859`) is the spec users read.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the literal-form return value safe to represent in diagnostics. Its `repr()` exposed the synthetic private name even though compiled values hid it, and the privacy test only covers compiled values (`src/autobook/pipeline/rule_pattern.py:74`, `tests/test_rule_pattern.py:273`).; **The docs claim the run time grows "only linearly", and that is false.** See `docs/design/proposals/draft/0005-beancount-ledger.md:919-921`. A fixed count `{n}` is not treated as a variable quantifier, and its size is not capped (`src/autobook/pipeline/rule_pattern.py:324`). So one `.*` followed by a long fixed count backtracks in O(n·m) time. Up to 256 such branches are allowed (`MAX_ALTERNATIVES`, `rule_pattern.py:46`), which multiplies that cost.; **Low** (for now: today the only planned caller is the user's own trusted rules file; this becomes a hang reachable from a statement once #45 or rule packs feed patterns through `compile_pattern`). `src/autobook/pipeline/rule_pattern.py:322-324`. Fixed repeat counts `{n}` are exempt from both the variable-quantifier rule and the size limits. The 4,096-character limit (`:41-42`) bounds the pattern's text, but not its repeat counts, because `{999999}` is only 8 characters. So one variable quantifier followed by a large fixed count is accepted, and its match time grows with the square of the token's length. That contradicts the docs' claim at `docs/design/proposals/draft/0005-beancount-ledger.md:919-921` ("grows only linearly with the token's length").. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
