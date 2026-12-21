# Adversarial review — issue 179 / rule-candidates-trial-mine (iteration 2)

I tried to refute the red→green evidence, all six carry-forward fixes (score binding, re-accept from `auto = false`, a count that never goes down, refusing ledger paths, the append/rewrite race, the "may hold" wording), strict parsing, privacy and concurrency. I could not break any of those. Two scope/threshold findings remain for the human. Nothing is routed back to Do.

## Evidence

- **Red→green: holds, adjudicated from the frozen logs.** I could not re-run pytest here because `sklearn` is missing and `rule_candidates` imports it through `rules`/`mining`. That is a gap in my sandbox, not a refutation.
  - `gate-logs/C4-verify.log` shows the red leg with 83 of 460 failing. 79 of those are `tests/test_rule_candidates.py`, and they fail on assertions such as `tests/test_rule_candidates.py:182` (`(code, out) == (0, "")`). None are collection or setup errors. The green leg has 460 passing.
  - `C4-ci` has 2471 passing.
  - New names are imported inside test bodies (`tests/test_rule_candidates.py:155-156`, `:259-262`), so the red leg is real red.
- **Correction-count triggers: probed directly against the production schema.** `src/autobook/staging.py:221-256`, using `open_store` on a scratch store in my cwd.
  - Correct → 1. Re-set to the same value → 1. Withdraw → 1. Correct again → 2. X→Y → 3.
  - A kNN-corrected row whose method becomes `rule` → 4.
  - Deleting the rows leaves it at 4.
  - So the count only goes up, and it only errs toward stale, the safe direction. Carry-forward 3 is met on the production path, not only through the test's SQL seeding (`tests/test_rule_candidates.py:229-243`).

## Findings

- NEEDS-HUMAN [human] — **Staleness reaches no production caller of the cascade.**
  - `rules_not_auto` (`src/autobook/pipeline/rule_candidates.py:248-251`) has no caller in `src/`. The only code that passes it to `rules.classify` is the test helper `World.classify` (`tests/test_rule_candidates.py:257-279`). So criterion (5) ("a stale rule is passed to #42's cascade as not-`auto`") is proven against wiring the test builds itself.
  - `rules.classify` defaults `not_auto` to the empty set (`src/autobook/pipeline/rules.py:616`). The issue that wires the cascade into `propose` can therefore leave it out with no test failing. Every stale or unrecorded mined rule would then pre-mark again, including a rules file copied from elsewhere, which is exactly what 0004 *Risks* is about.
  - No harm today, because nothing calls `rules.classify` in production (the brief says so). The human should decide whether to file or name the tracking issue, so that the `propose` wiring must pass `rules_not_auto` (for example, a test that fails when `not_auto` is omitted). #42's module is out of scope here.
- NEEDS-HUMAN [human] — **The bars have no floor, so a rule wrong on every held-out row can get `auto = true`.**
  - `parse_bars` accepts `--min-precision 0` (`src/autobook/pipeline/rule_candidates.py:114`, `:171-177`).
  - `Bars.met` only requires `coverage > 0` (`:162-168`).
  - Concrete case: `trial mine --min-precision 0 --min-held-out 1` and a candidate with `0/1` held out. `Fraction(0, 1) >= 0` is true, so `rules accept` writes `auto = true`.
  - The brief makes how the bars are applied a human threshold decision (*Impact*). This is the boundary case for sign-off: allow it, or refuse a precision bar that makes held-out evidence meaningless (rubric: *Abstention erosion*).

## Tried and not raised (informational, no action)

- **The check column is an unkeyed hash** (`src/autobook/pipeline/rule_candidates.py:189-192`). Anyone who recomputes it can raise a line's score. The module says so (`:23-28`), and it is no stronger than hand-editing `auto`, which the rules file allows (`tests/test_rule_candidates.py:889-897`). It meets carry-forward 1 ("e.g. a check column").
- **A tiny window in the rewrite path.** `_replace` unlinks the displaced old file (`src/autobook/pipeline/rule_candidates.py:1095`) right after comparing it (`:1086-1089`). An editor saving in place into that old inode in the microseconds between would be lost. The window is tiny, the file is the rules file and not the ledger, and the check-then-swap-back design covers realistic saves (`tests/test_rule_candidates.py:1207-1241`).
- **`trial mine --out` and include globs.** `--out` at a path that does not exist yet but that a ledger include glob would match is not refused (`src/autobook/pipeline/trial.py:1219`; `trial` opens no ledger). The result is a loud load error, not a silent booking. Every existing ledger file is refused by `replaceable` (`src/autobook/pipeline/rule_candidates.py:423-437`), which meets carry-forward 4.
- **Strict parser.** I tried an edited score, header, tier, match, source, sign or offer, a duplicated ID, a bad status, a closed or edited target, and target equal to source. All exit 5 by line (`src/autobook/pipeline/rule_candidates.py:687-799`). Tokenising quoted keys with `\"`, `\\` and spaces is sound (`:119`, `:278-300`).
- **Re-accepting a stale rule.** It works from `auto = false` (`tests/test_rule_candidates.py:840-868`). An outdated file is refused by the `stale:N` comparison (`src/autobook/pipeline/rule_candidates.py:954-967`). A hand-edited table is refused by the exact-span check (`:369-374`, `:871-887`).
- **Writes and the transaction.** All writes happen inside one `BEGIN IMMEDIATE` (`src/autobook/cli.py:688-699`). A busy commit after the write fails safe (no record, so the rule is stale) and says "may hold" (`src/autobook/cli.py:657-665`).

<!-- pdca:leaf-complete -->
