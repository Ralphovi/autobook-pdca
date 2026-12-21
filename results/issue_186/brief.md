# Design proposal — issue 186 / rule-pattern-language

> The Plan artifact for Ralphovi/autobook#186, **re-planned after three build rounds**
> (v1–v3 archived in `iteration-v1..v3/`). It decides the language a rule's `match`
> pattern is written in, before the rules file (#42) fixes it in a format users write by
> hand. It ships two things: the decision written into the design docs, and one small
> library module that implements it, which #42's rule engine and rules-file parser and
> #179's candidate file then use. Do reads ONLY this file, plus the peer callsites named
> under *Citations expected*.
>
> Decided with the human at Plan (2026-12-10): the note **amends proposal 0005 §6.1**.
> Proposal 0004 is accepted, so `docs-immutability` freezes it and it cannot be amended.
> Re-plan decisions (2026-12-11, human-confirmed) are folded into *Design* below and
> listed in *Re-plan decisions*. Everything this brief does not change from v3 is kept:
> mined keys byte-identical, private refusals, the fixed adversarial lists, the scanner.

- **Slug:** rule-pattern-language
- **Kind:** enhancement (design proposal)
- **Goal:** One definition of what a rule's memo pattern is and how it matches a normalised token, written in proposal 0005 §6.1 and implemented once in `src/autobook/pipeline/rule_pattern.py`. It covers a mined pattern, a hand-written one, an LLM-drafted one and an ambiguity flag. The module has **one** compile entry point for a pattern, which checks every pattern (the flag constructor `compile_flags` takes validated flag *words*, never pattern text; see *Module surface*); an exact literal form (what the miner emits) is always accepted by it, whatever its length, so every mined key can be written into #42's rules file and loaded back unchanged. The miner (`mining.py`) uses the module instead of its private anchoring. A pattern outside the language is refused when it is loaded, naming the rule and never a memo.
- **Success criterion:** On synthetic tokens, `tests/test_rule_pattern.py` shows all of the following:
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
- **Falsifiability:** RED is produced on the host by C4-verify (`engine/scripts/run-verify.sh`, pytest on the bundle's tests in the per-cycle worktree, no container). The gate reverts only the production hunks and keeps the test. Once reverted, `autobook.pipeline.rule_pattern` does not exist.
  - That gives a genuine red only if the test module does **not** import it at module level. Import it inside each test body (`importlib.import_module("autobook.pipeline.rule_pattern")`), never in a fixture: a fixture's import error is a setup *error*, not a test failure (the lesson of #27). Each test then fails with `ModuleNotFoundError`. A module-level import would make the red leg a collection error, which the gate reports as UNVERIFIABLE.
  - v3 used exactly this shape, and C4-verify reported "red without the fix (174 of 178 failed), green with it".
  - For criteria (1)–(6) and (9) the red is shallow: it proves only that the module was absent. Their behavioural proof is the green leg. Criterion (10) has a **genuine** red: with the production hunks reverted, `mining.py` is `main`'s, which still holds `_anchored` and the three key compiles, so it fails on its assertions rather than on a missing module.
  - **Not gate evidence:** v3 is not on `main`, and no gate runs these tests against it. The v3 failures each criterion was tightened for are *rationale* only: (3) v3's unanchored `(?!)`; (5) v3's 4,096 per-character limit, one-step class and free `$`; (4) `^(?=A)*B`; (6) the long literal form. Neither Check nor the reviewer may treat them as demonstrated. If Do wants that evidence, it may run the new test file once against `iteration-v3/patch.diff` in a scratch worktree and record the result in build-notes, as optional evidence.
  - Criterion (7) is a regression guard and stays green both ways. The docs criterion (8) is checked by grep at review.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** none
- **Conflicts with:** none
- **Ordering note:**
  - The PR says `Refs #186`, **not** `Closes #186`. #186's *Done when* items 2 and 3 ("matches that token **in the rule engine**", "reported **at its rule**") move to #42 (human-confirmed at re-plan). #42 compiles every `match` through this module and reports refusals with file and position, and #42's PR closes #186.
  - #42 depends on this bundle (its brief already says `Depends on: 186`), and #179 reaches it through #42.
  - Of this run's other bundles, only #42 edits 0005 §6.1, and it is already ordered after this one. The rest (#126, #194, #195, #198, #199, #32, #33) edit other sections of 0005, so there is no file-section conflict. The same holds for the second 0005 edit, *Relation to the other proposals* (`:3448`, the "one change" sentence at `:3476`). At the plan-review revision I grepped every brief in this run for that section, its line numbers and "one change" / "two changes", and none edits it. (#42 cites only §6, §6.1, §17 and §18.1.) The only other brief that cites `:3476-3478` is #92's, which is merged and not in this run; it made that sentence.
- **Surfaces:** data
- **Scope:** Decide and document the rule-pattern language, and implement it as one module: build the literal form, compile and refuse a written pattern (exact literal forms always accepted), match a token, and match an ambiguity flag. Switch `mining.py` to it. / out of scope: the rules file, its parser, the rule engine and the precedence cascade (#42; this bundle provides what #42 calls); the candidate file (#179); mining itself (#178, merged; only its anchoring and compile source change); LLM-drafted patterns (#45); any change to normalisation (`normaliser.py`), including any token-length cap; any new runtime dependency (the third-party `regex` package's timeout was considered and rejected, see *Alternatives*); the threat model (`.oss-scanner/threat_model.md`): no attacker-reachable pattern source exists until #42/#45, and the gate classifies this path as not security-relevant.
- **Difficulty:** medium. One new module (v3's, revised), one existing call-site group (`mining.py`'s `_anchored`, `RuleSet`'s compile at `:376`, the miner's compile at `:512-513`, the match sites `:407` and `:479`, and the `Exclusions` flag regex `:265-267`, `:282`), plus a docs amendment. The reach is moderate, but it defines a contract #42, #179 and #45 all inherit, and a subtle mismatch silently changes which rows a rule decides.
- **External dependencies:** none
- **Test file:** `tests/test_rule_pattern.py` (new). The module under test is imported inside test bodies, never at module level (see *Falsifiability*). `tests/test_skeleton.py` may be updated to list the new module, as in v3.
- **Citations expected:** Do must cite path:line on `main` (`67232fc`) for every change. Peer callsites Do MAY open and must mirror or replace:
  - `src/autobook/pipeline/mining.py:226-233` (`_anchored`: `"^" + re.escape(text) + r"(?!\w)"`, with its docstring explaining why not `\b`). The module's literal form MUST reproduce it byte for byte, so R1 measurements stay comparable.
  - `mining.py:262-267` (`Exclusions.__init__`'s flag validation, and the flag regex `^(?:FLAG|…)(?!\w)` or `None` when there are no flags) and `:282` (`self._flagged is not None and self._flagged.match(token)`). The `None` short-circuit is the constant-time rejection criterion (3) restores.
  - `mining.py:376` (`re.compile(candidate.key)`), `:407` and `:479` (`pattern.match(token)`), `:512-513` (`key = _anchored(token)`, `re.compile(key)`): each becomes a call into the module. Every key compiles through the one checked entry point.
  - The normalised token's shape: `src/autobook/pipeline/normaliser.py:105-117`, `raw_memo.upper()`, profile rules substituted by a space, whitespace runs collapsed to one space, no length cap. The language is defined against that shape. The `repr` precedent: `normaliser.py:68-79` (`NormalisedMemo`, `field(repr=False)`).
  - The design text: proposal 0005 §6.1 `docs/design/proposals/draft/0005-beancount-ledger.md:847-862` (`:859`, "**Memo pattern**: a regular expression on the normalised memo") and *Relation to the other proposals* `:3476-3478` ("**0004 still applies, with one change:**"). Proposal 0004 §2 `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:115` (`^TOKEN\b`) and *Risks* "A pattern too broad" `:308-310` are cited as the motivation, never edited.
- **Prior-art check (triage cycles):** Re-run at re-plan (2026-12-11) by path against GitHub, across merged, open and closed PRs. `rule_pattern`: no PR ever. `src/autobook/pipeline/mining.py`: only #187 (#178, merged), which chose `(?!\w)` over `\b`. `0005-beancount-ledger.md`: merged docs PRs only (latest #189, which accepted and froze 0004), none touching the memo-pattern text. No rejected or closed-unmerged work on any of these paths. `origin/main` is still `67232fc`, the base v3 built on.
- **Disposition hint:** new-feature

## Motivation

Proposal 0004 §2 writes the mined merchant pattern as `^TOKEN\b`. In Python's `re`, `\b` after a non-word character needs a word character next, so `^MUSTER\ GMBH\.\b` never matches the token `MUSTER GMBH.` at its end. #178 worked around it inside the miner with `(?!\w)`. Once #42 lets users write patterns by hand in a TOML file, the language becomes a user-facing contract:

- Mined, hand-written and LLM-drafted rules must mean the same thing.
- A mined rule must survive being written to the rules file and loaded back.
- Flags (tier 3) must match like tier-4 patterns.
- A user-written pattern must not be able to hang a run through catastrophic backtracking.

## Design

**The decisions** (written into 0005 §6.1 as a "Rule-pattern language" passage, and implemented by `rule_pattern.py`):

1. **Dialect.** A pattern is Python `re` syntax (`str` patterns, Unicode semantics, no flags), restricted to a **safe subset** (rule 5). It is the same language for mined, hand-written and LLM-drafted rules; only provenance differs (0004 §1).
2. **Subject.** A pattern matches the **normalised token**: upper-case (`str.upper()`), noise removed by the source's profile, whitespace runs as one space. Matching is case-sensitive against that token, so patterns are written in upper case. There are no inline flags, so `(?i)` cannot change it. Memos may be in any script and language; the language restricts **structure**, never which characters a literal or a class may contain.
3. **Match semantics.** The meaning is `search`'s: the pattern's own anchors decide where it may match. Every accepted pattern starts with `^`, and no flags (so no `MULTILINE`) are allowed, so `search` and `match` give the same result. The module **implements it with `Pattern.match`**. That way the constant-time miss does not depend on CPython's `search` optimisation for a leading `^`, and it is the same call the miner and `test_mining.py:594,613` use (criterion 2). The optimisation does exist: at re-plan, `^(?!)` under `search` took about 130 ns on a 10,000,000-character token on 3.14.4.
4. **Anchoring and token boundary.** The **literal form** of a token `T` is `^` + `re.escape(T)` + `(?!\w)`. It starts at the token's start and ends where no word character follows, and it is byte-identical to today's `mining._anchored`. An **ambiguity flag** `W` (`[A-Z0-9]+`) carries on a token iff the literal form of `W` matches. The combined flag pattern is anchored at `^`, including for the empty flag set (for example `^(?!)`, or a short-circuit that never looks at the token), so a miss is constant-time. A hand-written rule MAY use `\b`, and the docs warn that `\b` after a non-word character does not mean "end of token", recommending `(?!\w)`.
5. **Safe subset.** It is checked at compile, never by a run-time timeout. It is a **whitelist**, read by a small hand-written scanner in the module (as in v3). The module MUST NOT import `re._parser`, `sre_parse` or `sre_compile`: they are private or deprecated since 3.11 (`requires-python = ">=3.11"`, `pyproject.toml:10`).
   - **The scanner accepts only:**
     - literal characters and escaped literals (`\.`, `\*`, …);
     - the classes `\w \W \d \D \s \S`;
     - bracket classes `[…]`/`[^…]`, without an unescaped `[` inside and without the set operators `--`, `&&`, `~~`, `||`;
     - `.`;
     - `\b`;
     - a leading `^` (required) and a trailing `$`;
     - non-capturing groups `(?:…)` and plain groups `(…)`;
     - lookahead `(?=…)`/`(?!…)`;
     - alternation `|` **inside a group**;
     - the greedy or lazy quantifiers `? * + {n} {m,n} {m,}`.
   - **Everything else is refused,** including backreferences, lookbehind, inline/scoped flags, named groups, conditionals, atomic groups `(?>…)` and possessive quantifiers. The last two are 3.11 features, refused because the language stays a portable subset.
   - **A pattern is refused when:**
     - it does not compile, or uses anything outside the whitelist;
     - it does not start with `^`, has `|` outside every group (that branch would lack the anchor), `^` after the start, or `$` before the end;
     - it holds **more than one variable quantifier** (`?`, `*`, `+`, `{m,n}` with `m < n`, `{m,}`; a fixed `{n}` or `{n,n}` does not count);
     - a quantifier applies to `\b`, `^`, `$` or a lookahead, or appears inside a lookahead;
     - a quantified group contains a quantifier or an alternation (`(A+)+`, `(A|AA)+`);
     - its **step bound** (below) is over the limits;
     - it is longer than 4,096 characters, **unless it is an exact literal form** (rule 7);
     - it matches the empty string (`^`, `^.*`, `^(?!\w)`): such a pattern decides a row with no token text behind it. A pattern that matches every **non-empty** token (`^.`) is accepted on purpose. How broad a rule is gets judged by its held-out numbers and the conflict report (0004 *Risks*, "A pattern too broad"), not by the language.
6. **Step bound.** An upper bound `a + b·n` on the backtracking steps of one match on a token of `n` characters, read from the pattern's structure (v3's `_Cost`/`_branch_cost` model, kept, with three changes marked **new**). A pattern is refused when `a > 65,536` (`MAX_STEPS`) or `b > 1,024` (`MAX_STEPS_PER_CHARACTER`, **new**: v3 had 4,096).
   - **Per-item costs:**
     - A literal, an escaped literal, `.`, `\w`-style classes and `\b` cost **1 step**, 1 way.
     - A bracket class costs **1 + its number of members** steps, 1 way (**new**). A member is a single character, a range `X-Y`, or an escape such as `\w` or `\.`. The negating `^` is not a member. Why: `re` checks a class it cannot fold into a bitmap (for example scattered non-BMP characters) one member at a time. v3 counted a class as 1, and a 2,000-member class under `{2000}` took 18.6 s on an 8,000-character memo.
     - The trailing `$` costs **1 step** (**new**: v3 charged nothing). The leading `^` adds 1 to `a`.
   - **Combining items:**
     - A fixed count `{n}` on an item of `s` steps costs `1 + n·s`.
     - The one variable quantifier with least count `m` on an item of `s` steps costs `(1 + (m+1)·s) + s·n` steps, with `1 + n` ways.
     - A group costs the sum over its branches of `1 + steps(branch)`, and its ways are the sum of its branches' ways. A lookahead has 1 way.
     - In a row of items, `steps(x, rest) = steps(x) + ways(x)·steps(rest)`, and the ways multiply. Two terms that both depend on `n` never multiply, because there is only one variable quantifier.
   - **Worked boundaries:** these follow from the model and appear in criterion (5). `^.*(){k}!` has `b = k+3`; `^.*(A){k}Z` has `b = 2k+3`; `^.*A{k}Z` has `b = k+3`; `^.*A{k}Z$` has `b = k+4`; `"^.*[^" + C(k) + "]!"` has `b = k+3` (`.*` is 1 step per character, plus the class's `1 + k`, plus `!`). Note that a class under the variable quantifier is charged too: `[AB]*` costs 3 steps per character, not 1. If Do's arithmetic disagrees with these for a shape, the model as written here wins. Do states any discrepancy in build-notes rather than retuning the lists.
   - **No separate cap on members per class:** the member cost already refuses a class too large to be fast.
   - These limits are deliberately tight for v1. Raising one is additive (no accepted rule becomes refused) and needs a worst-case argument. At 1,024 per character the slowest accepted shape costs about 4 µs per token character on CPython 3.14. A rule `^.*(?:M1|…|M100)` with about 100 eight-character alternatives still fits.
7. **Exact literal forms.** A pattern is an exact literal form iff it equals `literal_pattern(t)` for some string `t`. That is decidable exactly: strip `^` and `(?!\w)`, undo the escaping, and check that re-escaping gives back the same text. An exact literal form has no quantifier and no alternation and cannot backtrack.
   - It is accepted **whatever its length**, and the step bound does not apply to it. Its cost is bounded by the shorter of the pattern and the token.
   - The empty-string rule still applies: the literal form of the empty token is refused. The miner never mines an empty or whitespace token (`mining.py:505-506`).
   - So a mined key from any token compiles through the one entry point, and the same key loads unchanged from #42's rules file.
   - If a later Python changed `re.escape`, an old literal form would simply be checked as a hand-written pattern. That is still safe.
8. **Refusal.** One exception type, whose message is `<rule id>: <reason>`. It is raised so that neither `__cause__` nor `__context__` holds anything, even when the caller is handling an error at the time (v3's `_refuse`: raise `from None`, clear `__context__`, bare re-raise; kept). It never includes the pattern text (a hand-written pattern may hold a private name, 0004 *Privacy*) and never a memo or token. The caller (#42's parser) adds the file and line.

**Module surface.** Behaviour is fixed. The names follow v3: `literal_pattern`, `compile_pattern`, `compile_flags`, `is_flag_word`, `RulePattern`, `RulePatternError`, `MAX_PATTERN_LENGTH`, `MAX_STEPS`, `MAX_STEPS_PER_CHARACTER`.
- **One** compile entry point, `compile_pattern(rule_id, pattern)`, which runs every check, with the exact-literal-form exemption of rule 7. There is **no** unchecked compile function: v3's `compile_mined` is removed.
- **`compile_flags(flags)` is not a pattern door.** It takes flag *words*, never pattern text. It checks each word with `is_flag_word` (`[A-Z0-9]+`, the same set as `mining._FLAG`, `mining.py:223`) and refuses any other word with `RulePatternError` (criterion 9). It then builds `^(?:W1|…|Wn)(?!\w)` from the sorted, de-duplicated, escaped words, or a constant-time no-match for the empty set.
  - The length limit and the step bound do **not** apply to it. The result is anchored at position 0 and holds only literals and one alternation, with no quantifier. So a match costs at most the total length of the words plus a constant, whatever the token's length.
  - A long flag list must keep loading, because it is a valid configuration on `main` today (`trial.py:498` passes the CLI's `--ambiguity-flag` words to `mining.Exclusions`).
  - This extends the human's Q1/Q2 decisions (no unchecked pattern door, and nothing that loads today stops loading) to flags. The human re-confirms it at sign-off.
- `repr()` of anything the module returns contains neither pattern text nor token, following the `NormalisedMemo` precedent at `normaliser.py:68-79`. v3's `LiteralPattern` str subclass is kept.
- Standard library only. It is a pipeline module, so it never imports `gnucash` or `beancount`.

**Miner switch.** `mining.py` builds its tier-4 keys with `literal_pattern`, compiles every key (both in mining and in `RuleSet`) through `compile_pattern`, and builds its `Exclusions` flag matcher with `compile_flags`. It drops `_anchored`. Its flag validation keeps raising `MiningError` by position before the module is called. Mined keys stay byte-identical, and their matching is unchanged. The rule id the miner passes is Do's choice; it never appears in practice, since an exact literal form of a non-empty token is never refused.

## Alternatives considered

- **`\b` as 0004 §2 wrote it.** It fails on punctuation-ending tokens, which is the bug #178 hit.
- **The third-party `regex` package with a timeout.** It is present only as Beancount's dependency, and Autobook deliberately never imports it (`pyproject.toml:116-121`, ADR-0007). A timeout makes a rule's result depend on machine load, which breaks determinism (0005 §6).
- **A non-regex language** (literal prefixes plus `*`). Too weak for LLM-drafted patterns that cover varying tokens (0004 §2, source 3).
- **`re.fullmatch` semantics.** That forces every hand-written pattern to end in `.*`, which is easy to get wrong. `search` with explicit anchors is the ordinary regex meaning.
- **Over-long mined keys (re-plan Q1):** accepting and documenting that a mined key from a very long token cannot be loaded from the rules file breaks the round trip. Capping the token changes the normaliser or the miner (out of scope). Both were rejected for the exact-literal-form exemption.
- **An unchecked `compile_mined` for the miner's keys (v3; re-plan Q2):** a second, unchecked door, which #179 would open to file-sourced keys. It was rejected for a single checked entry point.
- **A 256-path limit and a ban on repeated groups that can match no text (v1):** the step bound replaced both in v3. They stay dropped.
- **Restricting which characters a class may contain** (for the slow-class finding): rejected, since memos can be any Unicode. Instead a class costs its members.
- **A separate cap on members per class:** rejected as a second rule for what the member cost already bounds.
- **Keeping 4,096 steps per character:** rejected for 1,024. That is about 4× less worst-case time, the expressiveness cost is small, and raising it later is additive.

## Impact & compatibility

No behaviour change for R1/backtest: mined keys are byte-identical, and their matching is unchanged. #42 MUST compile every rules-file `match` through `compile_pattern` and report refusals with file and line. #179's candidate file shows the literal form, and any key it reads back goes through `compile_pattern`. A rules file does not exist yet, so nothing needs migrating. The per-character limit drops from v3's (unshipped) 4,096 to 1,024, so this changes nothing on `main`.

## Re-plan decisions (2026-12-11, human-confirmed)

From v3's sign-off (`iterated-to-Plan`) and the deferred findings:
- **Bracket classes:** cost `1 + members`; no restriction on scripts; no separate cap (rule 6).
- **Q1 over-long mined keys:** exact literal forms are exempt from the length limit and the step bound (rule 7).
- **Q2 `compile_mined`:** removed; one checked entry point (*Module surface*).
- **Q3 limits:** 65,536 fixed; 1,024 per character (lowered from 4,096).
- **Q4 extra restrictions:**
  - Ratified: `|` only inside a group; `^` only at the start; `$` only at the end; no quantifier on `\b`, `^`, `$` or a lookahead; no quantifier inside a lookahead.
  - The quantified lookahead `(?=A)*` was accepted by v3, so refusing it is new.
  - The 256-path limit and the empty-repeat ban stay dropped.
- **Q5:** `Refs #186`; *Done when* items 2–3 move to #42.
- **Also fixed:** constant-time empty flag set (criterion 3); `$` counted in the step bound (rule 6).
- **Size backstop:** reviewed and **not split**. The rounds were spent on open contract questions, now settled here; v3's build held on everything else.

## Open questions

- None blocking. The human re-confirms at sign-off that the v1 whitelist and limits are expressive enough for expected hand-written rules. Relaxing them later is additive.
- **Decided with the human at Plan (2026-12-10):** refusing a pattern with lowercase literal letters (it can never match an upper-case token) is optional; Do may add it if cheap and exact.

## Plan-review responses (revision pass, 2026-12-11)

- Plan-review response: **`compile_flags` as a second door.** Revised. *Module surface* now says `compile_flags` takes validated flag words, not pattern text. It is exempt from the length limit and the step bound, with the cost argument for that, and it refuses a non-word with `RulePatternError`. The miner's `MiningError` by position still fires first. New criterion (9) pins a 1,000-word list loading, through `Exclusions` too, and pins the refusal. The human re-confirms this at sign-off.
- Plan-review response: **The miner switch has no verifier.** Revised. New criterion (10) checks `mining.py`'s AST: no `re.compile` outside module level and `_tags` (the three `main` sites `:267`, `:376` and `:513` are named), no `_anchored`, and an import of `rule_pattern`. It goes genuinely red when the gate reverts the production hunks. The switch itself stays in scope: Q2 (the single checked door) was decided with the human at re-plan, and an unswitched miner would leave the unchecked `re.compile(candidate.key)` that Q2 removed.
- Plan-review response: **"Written to fail against v3".** Revised. *Falsifiability* now calls the v3 failures rationale, not gate evidence, and forbids Check from treating them as demonstrated. Running the tests against `iteration-v3/patch.diff` is optional build-notes evidence.
- Plan-review response: **The second 0005 section.** Checked, and the brief stands. No brief in this run edits *Relation to the other proposals* or its "one change" sentence. Only #92 (merged, not in this run) cites `:3476-3478`. The ordering note records this.
- Plan-review response: **Wall-clock criteria and the `search` claim.** Revised. Rule 3 now implements the match with `Pattern.match`, so the constant-time miss does not rest on CPython's `search` optimisation. That optimisation was nevertheless measured at re-plan (about 130 ns under `search` and 70 ns under `match` for `^(?!)` on 10,000,000 characters, against about 20 ms for an unanchored `(?!)`, on 3.14.4). Criteria (3) and (5) keep their timing thresholds, now taken as best-of-N, with their margins stated (about 7,000× and 60×). Each separates the accepted from the refused shape by orders of magnitude, which is what the criterion is there to show.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the checked compiler enforce the promised quantifier grammar before rules are persisted. It accepted unlisted `^A{,2}Z` and `^A{,}Z`, refused `^A{0000000002}Z` despite its equivalence to accepted `^A{2}Z`, and counted `{2,0000000002}` as variable, misrefusing a valid fixed-repeat pattern with a separate `.*` (`src/autobook/pipeline/rule_pattern.py:558`, `src/autobook/pipeline/rule_pattern.py:578`, `docs/design/proposals/draft/0005-beancount-ledger.md:902`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: Rebuild only to add two independent assertions to tests/test_rule_pattern.py. The build is otherwise accepted as it stands: do not change rule_pattern.py, mining.py or the docs. - Long mined key reloaded as a plain string: the literal form of a long token (for example "-" * 3000, a pattern of over 6,000 characters), converted to a plain `str` as a rules file would hand it over (not the LiteralPattern the module returns), compiles through compile_pattern and matches its token. Today's test at tests/test_rule_pattern.py:473 only passes the LiteralPattern. - Fixed-step limit in isolation: a pattern with no per-character cost whose fixed cost is exactly 65,536 steps compiles, and one at 65,537 is refused for the step bound (on this build `^A{65534}` has bound (65536, 0) and loads; `^A{65535}` has (65537, 0) and is refused). Today every over-the-bound shape at tests/test_rule_pattern.py:433 and :447 is over the per-character limit, so MAX_STEPS is pinned only as a constant. Why: the reviewer broke each guarantee in memory and all 142 bundle tests still passed. The behaviour itself is correct on this build; only the tests are missing. Not build work, still with the human at the next sign-off: fitness of the v1 whitelist and limits and the flag-list exemption; the capturing-group memory finding; the 100-level nesting cap. The 21 carried findings from earlier rounds and plan review were cleared at this sign-off.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Rebuild only to add two independent assertions to tests/test_rule_pattern.py. The build is otherwise accepted as it stands: do not change rule_pattern.py, mining.py or the docs.
  - Long mined key reloaded as a plain string: the literal form of a long token (for example "-" * 3000, a pattern of over 6,000 characters), converted to a plain `str` as a rules file would hand it over (not the LiteralPattern the module returns), compiles through compile_pattern and matches its token. Today's test at tests/test_rule_pattern.py:473 only passes the LiteralPattern.
  - Fixed-step limit in isolation: a pattern with no per-character cost whose fixed cost is exactly 65,536 steps compiles, and one at 65,537 is refused for the step bound (on this build `^A{65534}` has bound (65536, 0) and loads; `^A{65535}` has (65537, 0) and is refused). Today every over-the-bound shape at tests/test_rule_pattern.py:433 and :447 is over the per-character limit, so MAX_STEPS is pinned only as a constant.
  Why: the reviewer broke each guarantee in memory and all 142 bundle tests still passed. The behaviour itself is correct on this build; only the tests are missing.
  Not build work, still with the human at the next sign-off: fitness of the v1 whitelist and limits and the flag-list exemption; the capturing-group memory finding; the 100-level nesting cap. The 21 carried findings from earlier rounds and plan review were cleared at this sign-off.
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
