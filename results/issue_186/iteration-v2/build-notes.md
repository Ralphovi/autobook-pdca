# Build notes — issue 186 / rule-pattern-language (iteration 2)

Target: Ralphovi/autobook @ main (worktree at `67232fc`). PR wording: `Refs #186`, **not**
`Closes #186` (brief, *Ordering note*). This iteration starts from the v1 patch
(`iteration-v1/patch.diff`) and changes only what the carry-forward names, plus the rules
that the new step bound makes redundant.

## What the carry-forward asked, and what changed

### 1. The literal form's `repr` showed the token (C5)

v1's `literal_pattern` returned a plain `str`, so `repr(key)` printed the token
(`rule_pattern.py:74` in v1). Now it returns `LiteralPattern`, a `str` subclass with
`__slots__ = ()` and a `__repr__` of `LiteralPattern(...)` (`src/autobook/pipeline/rule_pattern.py:76-96`).

- Why a `str` subclass and not a wrapper object: the key must stay byte-identical and usable
  as a plain pattern string. `tests/test_mining.py:594` and `:613` (unmodified) call
  `re.compile(candidate.key).match(...)`, and `mining.py` sorts and compares keys with
  creditor IDs (`mining.py:576` on main). A wrapper (frozen dataclass holding the text) would
  break `re.compile(candidate.key)` unless `Candidate.key` stored the plain text again,
  which brings the leak back. The subclass compares, hashes, sorts, `str()`s and compiles
  as the text; only `repr` changes.
- `Candidate.key` is already `field(repr=False)` (`mining.py:327` on main), so `Candidate`
  never leaked; the leak was the bare return value.
- Limit, stated honestly: a *derived* string (`key[1:]`, `key + "x"`, `str(key)`) is a plain
  `str` again. That is inherent to `str`; the module never hands one out.
- Test: `test_the_literal_form_does_not_show_its_token_in_its_repr`
  (`tests/test_rule_pattern.py:285`). It checks equality, `str()`, `hash` and `re.compile`
  still behave as the text, and that `repr`, `!r`, and a `repr` of a list and a dict holding
  the key show no token.

### 2. "Grows only linearly" was false: fixed counts were uncapped (adversary + security)

v1 counted only variable quantifiers, so `^.*A{100000}B` (and the adversary's 256-branch
`^.*(?:A{1999}Z|…)`) was accepted and runs in time quadratic in the token's length.

Fix: one **step bound**, computed by the scanner from the pattern's structure, of the form
`a + b·n` for a token of `n` characters (`rule_pattern.py:166-243`, check at `:300-310`,
quantifier costs at `:388-399`):

- each item: 1 step, 1 way;
- fixed count `{n}` over an item of `s` steps: `1 + n·s` steps, 1 way;
- the one variable quantifier, least count `m`: `1 + (m+1)·s + s·n` steps (it repeats at
  most `m + n + 1` times; `re` stops a loop on an iteration that takes no text), and
  `n + 1` ways;
- a group: its branches' steps and ways add up (plus 1 step per branch); a lookahead has
  1 way (it is atomic in `re`);
- a row: `steps(x, rest) = steps(x) + ways(x) · steps(rest)`; ways multiply.

Only the one variable quantifier depends on `n`, so every sum and product stays linear;
`_Cost.__mul__` refuses a product of two `n`-dependent terms with the same reason as the
second-quantifier rule (`:186-192`) — unreachable today because the scanner refuses a second
variable quantifier first, but it keeps the arithmetic honest if a later change relaxes that.

Limits: `MAX_STEPS = 65,536` for `a`, `MAX_STEPS_PER_CHARACTER = 4,096` for `b`
(`rule_pattern.py:44-48`). The numbers are mine; they are the knobs.

- 4,096 per character: on the slowest accepted shape I found (`^.*A{4093}Z`), a
  64,000-character token took 0.061 s, 16,000 took 0.012 s (linear). Typical OFX memos are
  under 100 characters.
- 65,536 fixed: well above any literal form under the 4,096-character text limit (a literal
  form's `a` is its token length + 3, e.g. 1,003 for the 1,000-character token), so the bound
  never refuses a key the text limit lets through.

**Is the model a real upper bound on CPython `re`?** Not provable here (sre is C), so I
checked it empirically. One-off fuzz, not committed: 10.7 M random patterns from a grammar of
literals, classes, `\b`, lookaheads, `(?:A|AA)`, `(A|)`, `(?:)`, all quantifiers incl.
`{300}`, `{0,50}`, lazy forms; 1.9 M accepted; each matched against three 4,000-character
hostile tokens (`A…A!`, `ABAB…!`, `A… A…`). The worst ratio of measured time to the bound was
7.6 ns per bound step (on a sub-microsecond match where call overhead dominates); every
large-bound case was ≤ 4.3 ns/step. No accepted pattern was slow relative to its bound.

**This subsumes two of v1's own additions, which are removed** (the C3 deferred item asked
the human to ratify them; there are now fewer non-brief rules to ratify):

- v1's `MAX_ALTERNATIVES = 256` path cap. Alternations in a row (`(?:A|AA)` × k) now fail
  the step bound at k = 14 (k = 13: `a` = 49,148, 0.1 ms). A single 257-branch group is now
  accepted (linear, harmless); lookaheads holding alternations no longer count as paths
  (they are atomic), so `(?=(?:A|AA))` × 60 is accepted.
- v1's "a repeated group that can match no text" refusal. Its only danger was a huge fixed
  count (`(?:){4000000000}`), which the step bound refuses. A *variable* quantifier over a
  zero-width group (`^(?:(?=A))*Z`) is accepted now; `re` ends such a loop after one empty
  iteration (measured: 0.0 s on the hostile token).

**Rejected alternative: cap each repeat count at a number** (about 3 lines in
`_quantifier`, e.g. `if least > MAX_PATTERN_LENGTH: refuse`). It does not restore the
invariant: the cost is count × (alternation branches) × (token length), so the adversary's
case (`{1999}` × 256 branches after `.*`) passes any per-count cap ≥ 1,999. The fix would
need a second limit on branches anyway, i.e. two ad-hoc numbers instead of one model.
**Rejected: just reword the docs claim** (the adversary's first option): leaves a
quadratic hang reachable once #45 or rule packs feed `compile_pattern`.

Tests added (`tests/test_rule_pattern.py:324-373`): `_OVER_THE_STEP_BOUND` (refused: 14 and
60 `(?:A|AA)` pairs, 60 `(A|)`, `^.*A{4095}`, `^.*A{100000}B`, the adversary's 256-branch
case, `^A{70000}`, `^\w{70000,}Z`, the four `{4000000000}` zero-text cases from v1) and
`_AT_THE_STEP_BOUND` (accepted and each < 1 s on 4,000- and 16,000-character hostile tokens:
13 pairs, `^.*A{4094}` (exactly `b` = 4,096), `^.*A{3990}!$`, 256 branches before `\w*`, 257
branches, 60 lookaheads, `^(?:){65000}A`). The brief's two fixed lists are unchanged
(`:24-39`).

Docs: 0005 §6.1 passage rewritten where it named the removed rules; the step bound, its
formula and limits, the three shapes it closes, and the corrected claim ("grows at most
linearly … by at most 4,096 steps per character") are at
`docs/design/proposals/draft/0005-beancount-ledger.md:907-937`; the test lists at `:939-947`.

## Still for sign-off (unchanged from v1, still true)

- `\b` is accepted (rule 4 says hand-written rules MAY use it; rule 5's whitelist omits it).
- `|` outside every group is refused (`^A|\w*Z` has an unanchored branch).
- Bracket-class strictness: unescaped `[`, `--`, `&&`, `~~`, `||` refused; `{,n}`, `{,}`, and a
  literal `{` refused.
- Deferred C1 (not build work, per the carry-forward): a mined key over 4,096 characters is
  matched by the miner (`compile_mined`) but refused by `compile_pattern`. Not changed here.
- Lowercase-literal refusal (optional): not added; not exact (`[A-z]`, `(?!a)`).

## Changes (line numbers on `main` → what happened)

- New `src/autobook/pipeline/rule_pattern.py`: `MAX_PATTERN_LENGTH` :43, `MAX_STEPS` /
  `MAX_STEPS_PER_CHARACTER` :47-48, `RulePatternError` :53, `RulePattern` :66,
  `LiteralPattern` :76, `literal_pattern` :89, `compile_pattern` :99, `compile_mined` :122,
  `is_flag_word` :132, `compile_flags` :137, the cost model :166-243, the scanner :272-413,
  `_refusal` :416. No `re._parser`/`sre_*`. Stdlib only (`math` import from v1 dropped).
- `src/autobook/pipeline/mining.py` (same as v1): `:63` import; `:223-233` `_FLAG` and
  `_anchored` removed; `:243` docstring; `:263` `is_flag_word`; `:266-267`, `:282`
  `compile_flags`/`.matches`; `:367-369`, `:376` `RulePattern`/`compile_mined`; `:407`,
  `:479` `.matches(...)`; `:464`, `:469` `_matching` type/docstring; `:512-514`
  `literal_pattern` + `compile_mined`.
- `tests/test_skeleton.py:30` (insert): the module added to `IMPLEMENTED`.
- `docs/design/proposals/draft/0005-beancount-ledger.md`: `:859` bullet; the
  "Rule-pattern language" passage inserted before *Split templates* (`:864`); `:3476-3478`
  "with two changes". 0004 untouched.

## Self-refutation

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` (production hunks reverted, tests
  kept): 120 of 124 failed, every `test_rule_pattern.py` case with `ModuleNotFoundError` in
  the body (no collection error), plus the skeleton test; green 124/124. Beyond the
  module-missing red, the two iteration-2 fixes are red against **v1's module** specifically
  (probe exec'ing v1's `rule_pattern.py` from `iteration-v1/patch.diff`): v1's
  `repr(literal_pattern("QUOKKAWERKE"))` contains the name; v1 accepts `^.*A{4095}`,
  `^.*A{100000}B`, the adversary's 256-branch case, `^A{70000}`, `^\w{70000,}Z` — all in
  the new refused list.
- **(b) Production path?** Yes. Tests import `autobook.pipeline.rule_pattern` and call
  `compile_pattern`, `compile_mined`, `compile_flags`, `literal_pattern` directly; no mock.
  The miner switch is covered by `tests/test_mining.py`, unmodified, green in the gate.
- **(c) Fixture includes the fault?** Yes. The refused list holds the exact shapes the
  reviewers measured as quadratic; the at-the-bound list runs the worst accepted shapes on
  real 4,000- and 16,000-character `A…A!` tokens; the repr test uses the distinctive name.

## Verification run

- `./engine/scripts/run-verify.sh` (PDCA_BUNDLE/PDCA_WORKTREE set): `C4 PASS — red without
  the fix (120 of 124 failed), green with it`.
- `./engine/nox.sh gate` on the worktree: fmt, lint, types, test-3.14 (1949 passed,
  1 skipped, 15 deselected), licences, typos, docs — all green. `nox fmt -- --fix` reflowed
  one dict entry in the test. Only Python 3.14 ran locally; 3.11–3.13 left to CI.
- `gitleaks stdin` over `git diff` (the target's commit-hook scanner): no leaks.
- Housekeeping: the gate's output was redirected to `/tmp/claude-gate-186.log` (outside the
  worktree/bundle roots, my slip); it holds only nox/pytest output, no data. Nothing pushed,
  no PR opened. No external dependency was missing.
