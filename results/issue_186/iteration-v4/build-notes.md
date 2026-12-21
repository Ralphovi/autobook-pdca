# Build notes — issue 186 / rule-pattern-language (Do, re-plan build)

Target: Ralphovi/autobook @ `main` = `67232fc`. Worktree: `$PDCA_WORKTREE`
(`autobook.pdca-wt-l1`). Inputs read: `brief.md`, plus the peer callsites it cites
(`mining.py`, `normaliser.py:68-79,105-117,378-390`, 0005 §6.1 and *Relation*, 0004 `:115`,
`:184`, `:308-310`, `test_mining.py:63-95,491-502,594,613`, `test_skeleton.py`,
`pyproject.toml`, `trial.py:498,519`). I did **not** read v1–v3 (`iteration-v*/`); the
module is written from the brief's *Design*, not copied from v3.

## What changed (base lines are `67232fc`; new lines are the patched tree)

| File | Change |
|---|---|
| `src/autobook/pipeline/rule_pattern.py` (new, 589 lines) | The module. Surface as the brief names it: `literal_pattern` `:184`, `compile_pattern` `:199` (the one checked entry point), `compile_flags` `:223`, `is_flag_word` `:194`, `RulePattern` `:157`, `RulePatternError` `:136`, `LiteralPattern` `:147`, `MAX_PATTERN_LENGTH`/`MAX_STEPS`/`MAX_STEPS_PER_CHARACTER` `:53-58`. Scanner + step bound `:283-589`. No `compile_mined`. |
| `src/autobook/pipeline/mining.py` | Imports the module (`:65`). Drops `_FLAG` (base `:223`) and `_anchored` (base `:226-233`). Flag validation keeps `MiningError` by position, now via `is_flag_word` (base `:262-264` → `:259-261`); flag regex (base `:265-267`) → `compile_flags(self._flags)` (`:263`); `carries_flag` (base `:281-282` → `:277-278`). `RuleSet` compile (base `:376` → `:370`, rule id `candidates[<i>].key`), its type (base `:367-369` → `:363`). Match sites base `:407` → `:401`, base `:479` → `:473` (`_matching` param base `:464` → `:458`). Tier-4 key (base `:512-513` → `:506-507`, `literal_pattern` + `compile_pattern("mined key", …)`). Two docstrings (base `:21`, `:242-243`) point at the module. |
| `tests/test_rule_pattern.py` (new, 124 tests) | One block per criterion (1)–(6), (9), (10); module loaded via `importlib.import_module` inside each test body (never module level / fixture). |
| `tests/test_skeleton.py` | `autobook.pipeline.rule_pattern` added to `IMPLEMENTED` (`:31`); without it `test_every_block_has_one_entry_point_that_is_not_implemented` treats the module as a stub and fails. |
| `docs/design/proposals/draft/0005-beancount-ledger.md` | §6.1: *Memo pattern* bullet (base `:859` → `:859-860`) and the new **Rule-pattern language** passage (`:865-965`, before *Split templates*). *Relation to the other proposals*: "with one change" (base `:3476-3478`) → "**with two changes:**" (`:3579-3586`), the second replacing 0004 §2's `^TOKEN\b` with the §6.1 anchored form. 0004 is not touched (accepted/frozen). |

## Design decisions and why

- **Literal form** `"^" + re.escape(t) + r"(?!\w)"` byte for byte as base `mining.py:233`
  (tested by `test_the_literal_form_is_the_miners_anchoring_byte_for_byte`). Returned as
  `LiteralPattern(str)` with a `repr` of `LiteralPattern(...)`; it is a `str`, so
  `Candidate.key`, sorting (`mining.py` `mine()` sort), dict lookups and
  `test_mining.py:594,613`'s `re.compile(candidate.key)` are unaffected.
- **Exact-literal-form test** (`_is_literal_form`, `:263`): strip `^`/`(?!\w)`, unescape
  with `\\(.)`→`\1` (DOTALL), re-escape and compare. Exact: equality proves
  `pattern == literal_pattern(unescaped)`, and unescape∘escape is the identity, so every
  literal form is recognised. A literal form skips the length limit and the scanner, but
  still goes through `re.compile` and the empty-string check (so `^(?!\w)` is refused).
- **Matching** is `Pattern.match` (`RulePattern.matches`, `:171`), per rule 3.
- **Empty flag set** = compiled `^(?!)` (`:75`): anchored, so `match` gives up at
  position 0. Rejected alternative: a `None` short-circuit — also constant time, but +2 lines
  and an `Optional` type in `RulePattern`; the compiled `^(?!)` keeps `matches` one line.
- **Refusal** (`_refuse`, `:246-252`): `raise … from None`, clear `__context__`, bare
  `raise` (bare `raise` does not re-chain). Verified in both modes, including the path where
  the module itself is handling `re.error` (whose `.pattern` holds the text).
- **Non-string pattern** refused at its rule via `_string(rule_id, pattern: object)`
  (`:255`), following `normaliser.py:378-380` ("typed `object` so the runtime checks are
  not dead code"): `mypy --strict` with `warn_unreachable` flags an `isinstance` on a
  parameter typed `str`.
- **Scanner** is iterative (explicit group stack), so it cannot hit Python's recursion
  limit itself. It mirrors CPython's `re/_parser.py` reading (ASCII-only digits/letters for
  escapes and counts; `{` rules; class `]`/range rules) and refuses wherever `re` would read a
  character two ways.
- **Step bound** implemented exactly as rule 6: linear forms `(a, b)`; sequence fold
  `steps += ways·steps(x); ways *= ways(x)`; group `Σ(1 + steps(branch))`, ways `Σ`;
  lookahead 1 way; class `1 + members`; `^` and `$` 1 each; fixed `{n}` → `1 + n·s`; the one
  variable quantifier → `(1 + (m+1)s) + s·n`, ways `1 + n`. `_times` asserts no `n²` term
  (`:297`, `# noqa: S101` as `admission.py` does) — unreachable because the second variable
  quantifier is refused when read.
- **Arithmetic check against the worked boundaries — no discrepancy.** My model gives
  `^.*(){k}!` b = k+3, `^.*(A){k}Z` b = 2k+3, `^.*A{k}Z` b = k+3, `^.*A{k}Z$` b = k+4,
  `^.*[^C(k)]!` b = k+3; every "at the bound" shape is accepted and every "one over" shape is
  refused **for the step bound** (the test asserts the reason). Lists were not retuned.
- **Miner switch**: `mining.py`'s flag validation now calls `is_flag_word` instead of its own
  `_FLAG` regex (one definition of a flag word); the check is still `type(x) is str` + the
  same `[A-Z0-9]+`, so nothing that loads on `main` stops loading and nothing new loads. The
  `MiningError` by position is raised before `compile_flags` is called (criterion 9 asserts
  it). Mined keys are unchanged (`literal_pattern`), so R1/backtest numbers are unaffected.

## Deviations / additions the human should confirm at sign-off

1. **Groups nested more than 100 deep are refused ("does not compile").** Not in the brief.
   Measured on CPython 3.14.4: `re.compile` of `^` + `(`×490 … works from a shallow stack,
   ×500 raises `RecursionError` (same for `(?:` and `(?=`). A 4,096-character pattern can
   nest ~2,000 deep, so without a cap `compile_pattern` would let `RecursionError` escape
   (not naming the rule). Rejected alternative: catch `RecursionError` → refuse. Same size
   (+1 name in an `except` tuple vs +3 lines for constant/check/reason) but the outcome would
   depend on the caller's stack depth — the non-determinism the brief rejected timeouts for.
   The cap is documented in 0005 under "does not compile" and tested
   (`test_nesting_is_refused_deterministically_before_re_runs_out_of_stack`: 100 accepted,
   101 and 600 refused with `RulePatternError`).
2. **Escaping where `re` is ambiguous:** a `{` that starts no quantifier must be `\{`; a `]`
   first in a class must be `\]` (re would read both as literals). Stricter than `re`,
   documented in 0005 (`:906-908`). Also refused (stricter than `re`'s warn-only): any `--`,
   `&&`, `~~`, `||` and any unescaped `[` inside a class (the brief's rule, applied
   everywhere in the class rather than only where `re` warns).
3. **"Quantifier inside a lookahead" includes fixed `{n}`**, and **"a quantified group
   contains …" is checked at any depth** (an alternation inside a lookahead inside a
   quantified group counts). Literal reading of the brief's rules; both are additive to
   relax later.
4. **`compile_flags("PAYPAL")` (one string, not a list) is refused**
   (`ambiguity_flags: expected a list of words…`): iterating a string would silently make
   each letter a flag.
5. **`RulePattern(…)` cannot be constructed directly** (`TypeError` unless built by
   `compile_pattern`/`compile_flags`, same token pattern as `normaliser.py`'s
   `_BUILT_BY_LOAD`) — otherwise `RulePattern(re.compile(x))` would be an unchecked door.
6. **Method name** `RulePattern.matches(token) -> bool` (the brief fixes the class names, not
   the method). #42 should call `matches`.
7. **0004 reference:** the brief wrote "0004 *Privacy*"; 0004 has no heading of that name —
   it is the bold run-in **Privacy.** in §4 (`0004-…md:184`), so 0005 cites "0004 §4,
   *Privacy*".
8. **Not added:** the optional refusal of lowercase literal letters. Not exact-and-cheap:
   `'ª'.upper() == 'ª'` and `'ª'.islower()` is true, so "lowercase" ≠ "can never occur in an
   upper-cased token"; deciding it exactly needs the set of all characters `str.upper()` can
   emit (a 0x110000 scan at import).
9. The brief asks the human to **re-confirm** `compile_flags`' exemption from the length
   limit/step bound and that the v1 whitelist and limits are expressive enough.

Publish note (brief *Ordering note*): the PR must say **`Refs #186`**, not `Closes #186`.

## Evidence

**C4-verify** (`engine/scripts/run-verify.sh`, the project's gate script, run with
`PDCA_BUNDLE`/`PDCA_WORKTREE` on the final `patch.diff`):

```
== C4 green leg: bundle test(s) with the fix applied: tests/test_rule_pattern.py tests/test_skeleton.py
   (host: pytest exit 0; ran 129, failed 0, setup errors 0, import/collection errors 0)
== C4 red leg: bundle test(s) with the production change reverted
   (host: pytest exit 1; ran 129, failed 125, setup errors 0, import/collection errors 0)
PDCA-EVIDENCE: C4 PASS — red without the fix (125 of 129 failed), green with it
```

Red-leg breakdown: 121 tests fail with `ModuleNotFoundError: autobook.pipeline.rule_pattern`
(the shallow red the brief anticipates for (1)–(6), (9)); criterion (10) fails on real
assertions against `main`'s `mining.py`:
`assert ['__init__', '__init__', '_tier4'] == []` (exactly base `:267`, `:376`, `:513`),
`assert "_anchored" not in defined`, `assert imports`; plus `test_skeleton`'s `IMPLEMENTED`
check. 4 skeleton tests pass both ways.

**Full gate** (`./engine/nox.sh gate` = `nox -s gate` in the worktree, final tree): fmt,
lint, types (`mypy --strict`, 69 files), test-3.14 (**1954 passed, 1 skipped, 15
deselected**; includes `tests/test_mining.py` unmodified — criterion 7), licences, typos,
docs — all success.

**Mutation runs (my own binding evidence for the shallow-red criteria).** Each mutation was
applied to the patched `rule_pattern.py` inside the worktree, the test file run through
`./engine/nox.sh test-3.14 -- tests/test_rule_pattern.py`, and the file restored with `mv`
(sha256 identical afterwards). Every one goes red on the criterion that targets it:

| Mutation (the v3-class defect) | Red tests |
|---|---|
| empty flag set unanchored `(?!)` + `search` | (3) `test_the_empty_flag_set_matches_nothing_in_constant_time` |
| `$` costs nothing | (5) `…over_the_step_bound…[count-1021-and-dollar]` |
| class costs 1 | (5) `…over_the_step_bound…[class-of-1022]` |
| per-character limit 4,096 | 7 tests: (5) four "one over" shapes + class, pinned limits, (4) step-bound privacy case |
| class costs 1 **and** 4,096 (v3) | 8 tests incl. (5) `[slow-class]` |
| quantified lookahead allowed | (4) `^(?=A)*B` both lists |
| no exact-literal-form exemption | (6) `test_an_exact_literal_form_loads_whatever_its_length` |
| `__context__` not cleared | (4) every `test_a_refusal_names_the_rule…` case (handling mode) |

Not done: running the new tests against `iteration-v3/patch.diff` (optional per brief). It
needs a second scratch worktree, which is outside the roots I may write to; the mutation
table above covers the same defect classes against this module.

**Timing measured** (CPython 3.14.4, failing probe `"A"*(L-1)+"#"`): slowest accepted shape
`^.*(){1021}!` 19 ms at L = 4,000 and 63 ms at 16,000 (≈4–5 µs/char, ≈50× under the 1 s per
4,000 limit); the refused slow class `^.*[^C(2000)]{2000}!` takes 6.2 s at 4,000. Empty flag
set: well under 1 µs per match on 10,000,000 characters.

## Refute-your-own-test (forced)

- **(a) Genuine red? Yes.** `run-verify.sh` reverted only the production hunks
  (`rule_pattern.py`, `mining.py`, docs) and the bundle tests went red: 125 of 129 failed,
  0 collection errors (module imported in test bodies, so no UNVERIFIABLE). Criterion (10)'s
  three tests fail on assertions about `main`'s `mining.py`, not on a missing import. For the
  behavioural criteria the gate's red is shallow by construction (brief *Falsifiability*);
  the mutation table shows each of those tests goes red when the specific behaviour is broken.
- **(b) Production path? Yes.** Every test calls the shipped `autobook.pipeline.rule_pattern`
  (`compile_pattern`, `compile_flags`, `literal_pattern`, `RulePattern.matches`) and the real
  `mining.Exclusions`; criterion (10) parses the real `mining.py` located by
  `importlib.util.find_spec(...).origin`. No mock, copy or re-implementation; the only
  reference oracle is stdlib `re.compile(key).match`, which the criterion itself names.
- **(c) Fixture includes the fault? Yes.** The fixtures are the failing inputs themselves:
  punctuation-ending tokens (`MUSTER GMBH.`, `SHOP*`), the `ZETAX` near-miss, the brief's full
  refused lists including each "one step over the bound" shape and the 2,000-member non-BMP
  slow class, a 10,000,000-character token for the empty flag set, a 6,007-character literal
  form, 1,000 flags (a 13,000+-character combined pattern) through `mining.Exclusions`, a
  distinctive private name inside every refused pattern, and a live caller exception
  (`except ValueError:`) around the refusing call. Nothing is curated out.

## Commit-readiness

`ruff format` / `ruff check` (pinned 0.14.2 via `nox -s fmt -- --fix`, then `fmt`/`lint`
clean), `mypy --strict` clean, `typos` clean, docs lint/links clean. The target's
pre-commit hooks are secret guards only (`.pre-commit-config.yaml`: forbidden machine-local
files, gitleaks); `gitleaks` on both new files and on `patch.diff`: no leaks. Along the way:
ruff `S105` flagged a test constant named `SECRET` (renamed `PRIVATE_NAME`); `typos` flagged
the ASCII fragment of `CAFÉ` (`CAF`→`CALF`), so the non-ASCII sample is now Greek `ΑΛΦΑ`.

## External dependencies

None beyond the brief's (none). No NEEDS-HUMAN external dependency.

## Out of scope, noticed

- `docs/design/architecture/05-building-block-view.md:1201,1209` describe the mined pattern
  as `^` + *t* + `(?!\w)` and flags as `^FLAG(?!\w)` — still accurate after this change;
  not cited by the brief, so not edited. No CLI flag, config key, contract field or written
  format changed, so AGENTS.md *Docs currency* does not require an architecture edit here.
