# Build notes — issue 186 / rule-pattern-language (Do, iteration 6)

Target: `Ralphovi/autobook @ main` (`67232fc`). Worktree: `$PDCA_WORKTREE`
(`autobook.pdca-wt-l0`). Lines marked *patched* are on the tree after `patch.diff`.

## What this iteration had to do

The iteration-5 carry-forward accepts the build as it stands and asks for **two independent
assertions in `tests/test_rule_pattern.py` only**: do not change `rule_pattern.py`,
`mining.py` or the docs. The reviewer had broken each of two guarantees in memory, and all
142 bundle tests still passed:

1. a long mined key loads when it comes back from a rules file as a plain `str`;
2. the fixed-step limit `MAX_STEPS` refuses a pattern on its own, with no per-character
   cost involved.

So I applied `iteration-v5/patch.diff` unchanged to a clean `67232fc` worktree and added the
two tests. Nothing else changed.

### The two tests (*patched* `tests/test_rule_pattern.py`)

- **`test_the_fixed_step_limit_refuses_on_its_own`** (`:455-465`, criterion 5 section, next
  to the over-the-bound test at `:447-452`).
  - `^A{65534}` has no variable quantifier, so its steps per character are 0, and only the
    `constant > MAX_STEPS` half of the check at `rule_pattern.py:212` (*patched*) can refuse
    it.
  - Its bound is 65,536 steps: the leading `^` adds 1 (`rule_pattern.py:371`), and the fixed
    count adds `1 + k·s` = 1 + 65,534 (`:531`). That is exactly the limit, so the pattern
    loads. The test asserts it matches `"A" * 65534` and does not match `"A" * 65533`.
  - `^A{65535}` is 65,537 steps. The test asserts that `re` itself compiles it and matches
    `"A" * 65535`, so the refusal is not a compile failure, and that the module refuses it
    with "step bound" in the reason (`_OVER_BOUND`, `:124-127`).
  - These are the carry-forward's own shapes and figures: (65536, 0) loads, (65537, 0) is
    refused. My arithmetic agrees with them.
- **`test_a_long_literal_form_loads_as_the_plain_string_a_rules_file_holds`** (`:495-505`,
  criterion 6 section, right after the `LiteralPattern` test at `:486-492`).
  - `key = str(module.literal_pattern("-" * 3000))`, then `assert type(key) is str`. A
    `str()` of a `str` subclass returns a genuine `str` with the same value, and the type
    assertion pins it, so the test cannot silently pass a `LiteralPattern`.
  - It asserts that the key equals `"^" + re.escape(token) + r"(?!\w)"` and is longer than
    `MAX_PATTERN_LENGTH`, so without the exemption it would be refused for length. It then
    asserts that `compile_pattern` loads it and that the result matches the token.
  - The exemption is decided by `_is_literal_form(pattern)` at `rule_pattern.py:208`, which
    reads the text (`:260-270`), not the type. This test is what pins that.

### Ruled out

- **A TOML round trip for the plain string** (`tomllib.loads(f"match = '{key}'")["match"]`).
  It would cost one stdlib import and the same number of test lines, so cost did not decide
  it. I ruled it out because it presupposes #42's rules-file syntax and quoting. 0005 §4.5
  (`docs/design/proposals/draft/0005-beancount-ledger.md:301`) makes configuration TOML, but
  this bundle does not fix the rules file's syntax (out of scope: #42). What binds the
  guarantee is the `type(key) is str` assertion, and `str()` gives that without assuming a
  format.
- **More boundary shapes for the fixed limit**, for example `^A{65533}$` against
  `^A{65534}$` to pin the `$` cost in `a`. The `$` cost is already pinned on the
  per-character side by `count-1021-and-dollar` / `count-1020-and-dollar`. The human asked
  for two assertions, so I kept to the carry-forward's shapes.
- **Adding the assertions inside the existing tests** (`:486`, `:433`). Separate tests name
  each guarantee in the failure report and keep the old tests as they were accepted.

## Evidence that each new test binds its guarantee

### Faults put back in memory (each edited in, run, then restored)

Each run was `./engine/nox.sh test-3.14 -- tests/test_rule_pattern.py` (the project's nox
session, editable install of the worktree):

| fault in `rule_pattern.py` (*patched*) | result | test that failed |
|---|---|---|
| `:208` `_is_literal_form(pattern)` → `isinstance(pattern, LiteralPattern)` (exemption by type) | 1 failed, 138 passed | `…plain_string_a_rules_file_holds` ("longer than 4,096 characters and not the literal form of a token") |
| `:212` `constant > MAX_STEPS or` removed (no fixed-step limit) | 1 failed, 138 passed | `…fixed_step_limit_refuses_on_its_own` ("DID NOT RAISE RulePatternError") |
| `:212` `>` → `>=` (off by one at the limit) | 1 failed, 138 passed | `…fixed_step_limit_refuses_on_its_own` (`^A{65534}` refused for the step bound) |

In all three runs the other 138 tests stayed green. That includes the old
`LiteralPattern`-only test at `:486` and the per-character over-the-bound tests at `:447`.
So the gap the reviewer found was real, and each new test is the only one that closes it.

After restoring, I compared the regenerated `patch.diff` with `iteration-v5/patch.diff`
(`diff`). The only differences are in the `tests/test_rule_pattern.py` section: its blob hash,
its hunk header (`+1,685` → `+1,711`) and the 26 added lines. The `rule_pattern.py`,
`mining.py`, 0005 and `test_skeleton.py` hunks are byte-identical to v5's, as the
carry-forward requires.

### Refute-your-own-test (forced)

- **(a) Genuine red? Yes.**
  - C4-verify (`engine/scripts/run-verify.sh`, run with `PDCA_BUNDLE` and `PDCA_WORKTREE`
    set) printed `C4 PASS — red without the fix (140 of 144 failed), green with it`.
    - Green leg: 144 ran, 0 failed, 0 collection errors.
    - Red leg (production hunks reverted): all 139 tests of `test_rule_pattern.py` failed,
      plus `test_skeleton`'s `IMPLEMENTED` check. Both new tests are in that red list.
  - For the new tests, that red is the shallow one the brief's *Falsifiability* expects:
    `ModuleNotFoundError`, because the module is imported in the test body and is absent
    with the fix reverted.
  - Their binding red is the fault table above. Each new test fails against a module that
    is present but has its guarantee broken, while every older test passes.
- **(b) Production path? Yes.** Both tests import the production
  `autobook.pipeline.rule_pattern` from the worktree's `src/` and call the real
  `compile_pattern` / `literal_pattern` / `RulePattern.matches`. Nothing is mocked or copied.
  The only reference used is plain `re`, to show that `re` accepts `^A{65535}`.
- **(c) Fixture includes the fault? Yes.**
  - The plain-string test feeds the exact input the fault mishandles: a genuine `str` (by
    type assertion) of a literal form over the length limit.
  - The step test sits exactly on the boundary: 65,536 loads, 65,537 is refused, both with
    no per-character cost. So it fails if the limit is removed, shifted by one, or charged
    differently.

## Commit-ready and gates

- `./engine/nox.sh gate` on the final tree is green in all 8 sessions: `ruff format --check`,
  `ruff check`, `mypy --strict`, pytest (1,969 passed, 1 skipped, 15 deselected; v5 had
  1,967), licences, typos and the docs lint.
- The three bundle-related test files (`test_rule_pattern`, `test_mining`, `test_skeleton`)
  give 178 passed on each of 3.11, 3.12 and 3.13, through the nox matrix sessions
  (`test-3.x`). v5 had 176.

- Target pre-commit hooks (`.pre-commit-config.yaml`):
  - `gitleaks stdin --redact --ignore-gitleaks-allow` is clean on all five touched files;
  - `forbid-machine-local-files` matches none of them.
- `patch.diff` equals `git diff 67232fc` of the worktree byte for byte, checked after the
  verifier restored the tree. The bundle's `test_rule_pattern.py` is identical to the
  patch's.
- No push, no PR.

## Unchanged from iteration 5 (accepted at its sign-off)

The production change, the docs and every other test are v5's, byte for byte. Their
rationale, line citations, step-bound arithmetic, timings and differential checks are in
`iteration-v5/build-notes.md` and still hold. The line numbers there for
`rule_pattern.py`, `mining.py` and 0005 are unchanged. In `tests/test_rule_pattern.py`,
v5's lines up to `:452` keep their numbers (so the carry-forward's `:433` and `:447` are
still right). v5's `:453-481` move down 13, so its `:473` is now `:486`. From v5's `:482`
on, lines move down 26, so v5's `:483` is now `:509`.

## For the human at sign-off

- The carry-forward says these are still with you and are not build work, so this
  iteration does not touch them:
  - the fitness of the v1 whitelist and limits, and the flag-list exemption;
  - the capturing-group memory finding;
  - the 100-level nesting cap (`deferred-findings.json`).
- **Input I read:**
  - `brief.md`;
  - `iteration-v5/patch.diff`, which I needed in order to keep the accepted build byte for
    byte as the carry-forward requires;
  - `iteration-v5/build-notes.md`, to carry its rationale forward;
  - `iteration-v5/session-carry-forward` and `size-signal.json`, and the bundle's
    `deferred-findings.json` (one item: the nesting cap).

  I did not read v5's `SUMMARY.md` or its check files. Beyond the patched module itself,
  the only target files I opened were the 0005 lines on configuration format (`:295-305`,
  `:860-880`, `:2886-2893`) and `noxfile.py` / `.pre-commit-config.yaml`, to find the gate
  and the hooks.
- No external dependency was missing (none listed, none needed), so there is no
  NEEDS-HUMAN marker.
