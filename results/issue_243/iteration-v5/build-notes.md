# Build notes — issue 243 / mined-rule-staleness, iteration 5

Target: Ralphovi/autobook, built on the wave's folded base `40cbe9c`
(`pdca-integration/main-rd25cefd884af`, `$PDCA_VERIFY_BASE`). `patch.diff` applies cleanly
to `40cbe9c` (checked with `git apply --cached --check` against a fresh index of that
commit). Line numbers below are of the patched tree (`$PDCA_WORKTREE` = base +
`patch.diff`).

## Starting point

The worktree was clean at `40cbe9c`. I applied iteration 4's `patch.diff`, which applies
cleanly, and fixed only the three items in the iteration 4 carry-forward on top of it.

- The human kept the design and the no-split decision ("Size is fine … do not split"), so I
  did not rebuild the rest.
- This iteration changes 9 files by +264/−56 lines over iteration 4. In production code,
  that is `rule_accept.py`, `staging.py`, `trial.py`, `rule_candidates.py` (one help line)
  and `rule_staleness.py` (docstring).
- Everything iteration 4 built is unchanged (B1 counting, B2 stale set, B3, B4 v4 schema,
  option A).

## (a) Lowered bars no longer lift a suspension

**The defect.** `_record` set `suspended = not _meets(line, saved.bars)`. `saved.bars` is
the new candidate file's header, which the user picks when mining. So after seeing a miss,
the user could mine again at `--min-precision 0 --min-held-out 1` and lift on those bars.

**What I built: a refusal.** A flagged `a` line is refused, the whole file, with exit 5, the
line number and a fixed reason, when either header bar is below the one in the rule's
latest acceptance record.

- `src/autobook/staging.py:378`. `RuleRecord.bars` carries the latest record's
  `(min_precision, min_held_out)`.
- `staging.py:814-825`. `rule_records()` reads them from `rule_acceptances`. The v3
  query reads them too, since v3 has those columns. Values are returned raw, as
  `rule_rejections()` does, so `trial mine` gains no new way to fail on a damaged store.
- `src/autobook/pipeline/rule_accept.py:244` and `:248-251`. `_Records.bars`. It is read
  both before the lock (`--check`, `_recorded_as_is`) and again under the lock in
  `_commit`.
- `rule_accept.py:432-434`. The new last check in `_check_offer`, after RULE_CHANGED.
  `:376` passes it `saved.bars`.
- `rule_accept.py:437-446`. `_as_strict` compares precision as a `Fraction`, so `0.90`
  equals `0.9`, and held-out rows as integers. A damaged recorded value raises
  `ValueError`/`TypeError`. The CLI already maps those to "a record or a rule cannot be
  read; nothing was recorded" (`cli.py`, `_rules_accept`).
- `rule_accept.py:191-196`. The reason `BARS_LOWERED`: "a bar of this file is below the
  one the rule was last accepted with: mine again with bars at least as strict". It names
  no data.
- Docstrings: the module (`:78-86`), `_check_offer` (`:409-422`) and `_record` (`:567-571`).
- One line of the candidate file's stale help text: `rule_candidates.py:127`.

**Why a refusal, not "judge the lift at the stricter of the two bars".** I rejected that
alternative on behaviour, not on size. It would be about the same size (~15 lines: a
`_stricter(saved.bars, recorded.bars[id])` in `_record` and in the B3(vi) note, plus
handing the records from `_plan` to `_record`). Its problems:

1. **It is silent.** The user sees a header at 0/1 and a line that meets it, gets exit 0,
   and the rule stays suspended with no message.
2. **It changes what a record means.** A record would have to store the effective bars,
   not the header's. The brief's B3(iii) cites "the bars in the candidate file's header,
   which … 246 stores in the acceptance record".
3. **Storing the header's bars instead leaves a two-step bypass.** Accept at 0/1 while
   suspended (the suspension stays), and the latest record now says 0/1. The next accept
   at 0/1 is then judged against 0/1 and lifts. Closing that needs "the strictest of all
   records" rather than the "latest" the human named.

The refusal keeps 246's meaning: a record's bars are the header's. By construction each
acceptance of a rule is held to bars at least as strict as the one before, so "latest" is
also the strictest.

### Decisions for the human (a)

- **No acceptance record means no bars to hold to.** A `stale:0:C` line has no record:
  the rule was never accepted, a kill lost its record, or the store is v2. It is held to
  the header's bars only, like a fresh candidate. One case follows from this: a W3
  kill-left rule whose record never committed, then a correction, then a re-mine at 0/1,
  lifts on 0/1. The original bars were never recorded anywhere; the rules file keeps
  `held_out` but not the bars. Closing this would need the bars written into the rules
  file or a record a kill cannot lose. That is a format change 246 owns and is out of
  scope here.
- **The user cannot accept again at lower bars, ever.** That includes a user whose first
  bars were too strict. This is the ratchet the human asked for. A rule's bars can only
  stay the same or rise.

### Tests (a)

All in `tests/test_rule_staleness.py`. `World.mine` now takes the bars (`:208`).

- `:635`, `test_bars_lowered_after_a_correction_do_not_lift_the_suspension`. This is the
  required test, parametrised over 0/1, 0.5/3 and 0.9/2.
  - Accepted at 0.9/3 and corrected; the re-mine shows `stale:1:1` at 4/3.
  - `world.refuses` checks exit 5 with the exact reason, both files byte-identical, under
    `--check` and the real run, and no secret in the message.
  - Still one acceptance record; the rule is still stale; `classify` says not
    pre-markable.
  - The 0.9/2 case would miss anyway. It pins that a lower record is never written, which
    is what makes the two-step bypass impossible.
- `:660`, `test_bars_as_strict_written_otherwise_lift_the_suspension`. 9/10 at `0.90`
  lifts.
- `:673`, `test_the_bars_of_the_latest_acceptance_are_the_ones_held_to`.
  - A stricter re-acceptance at 0.95/4 misses and stays suspended.
  - The first acceptance's 0.9/3 is then refused, and so is 0.95/3 (held-out rows lowered
    only).

## (b) A rejected stale offer is named on standard error

- `src/autobook/pipeline/trial.py:1304-1308`. `hidden` holds the rules whose candidates
  the rejection filter dropped. For `decisions.stale & hidden`, `_rejected` (`:1312-1320`)
  adds the note "the stale rule <id> is not offered: its line was rejected at the same
  held-out numbers; it stays suspended, and is offered again once they change". The rule
  is still hidden.
- **ID rule.** Every ID in `hidden` is `rule_id(candidate_id(…))`, so it is always of the
  `mined-<16 hex>` form iteration 3 required. The note names nothing else.
- Docstrings: `trial.py:21-29`, `:1242-1245`; `rule_staleness.py:21-23`.

### Decision for the human (b)

The note covers `decisions.stale`: the suspended rules of the rules file, which is what the
finding was about ("hides that suspended rule"). A flagged `stale:0:C` line for a rule the
rules file does *not* hold has no `auto` in force anywhere. A rejection hides it silently,
like any rejected candidate in 245. "Stays suspended" would be false for it. If you want
that case named too, change `trial.py:1308` to `set(decisions.flagged) & hidden` and give
it a variant of the message without "stays suspended" (about 6 lines).

### Test (b)

`:1005`, `test_a_rejected_stale_offer_is_hidden_and_named_on_standard_error`.

- Accept, correct, mine (`stale:1:1` at 4/3), save the line with `x`.
- The next `trial mine` writes no line and prints exactly the note: the mined ID and no
  secret.
- Store and rules file are byte-identical. The rule is still stale.
- After a further correction the numbers change to 5/3: the line is offered again as
  `stale:1:2`, with no note.

## (c) Hostile staging memo, and threat-model item 1

- `:724`, `test_a_hostile_memo_from_staging_stays_one_comment_line`.
  - A pending `method = 'rule'` row has a synthetic memo with `"`, `}`, `[[rule]]`, LF,
    CR, TAB, U+2028, U+0085, U+202E and DEL. It is corrected through the real
    `review-file` → `decide --from`, then `trial mine` runs.
  - The file holds one candidate line and no `\x7f \x85 \u2028 \u202e \r \t`. Every line
    is a comment or a candidate line. The `disagrees` comment's JSON decodes to the exact
    token. `rule_candidates.parse` reads `stale (1, 1)` at 4/3.
- **A fixture problem I hit and fixed.** My first memo put U+202E and DEL next to
  whitespace, and the normaliser drops them there. The token then carried nothing hostile,
  so the escaping would not have been tested at all.
  - The test now puts them inside words (`QUARZ\u202eDIENST`, `VULKAN\x7fWERK`), as 245's
    corpus test does.
  - It also asserts that `"`, U+202E and DEL survive normalisation, so they really reach
    the writer.
- I wrote local checks instead of reusing `_one_line_each`/`_round_trip` from
  `tests/test_rule_candidates.py`, as the security review suggested. Those helpers assert
  12 columns, and a flagged line has 13.
- `.oss-scanner/threat_model.md`:
  - `:605-610` (item 1): memos reach the candidate file through a corpus export *and*
    straight from staging, as tokens in a stale rule's `disagrees` comments.
  - `:381-385`: the same in the trial-mine bullet.
  - `:372-380`: the note now covers rejected stale lines too.
  - `:412-424`: the bars refusal.
- `docs/design/architecture/14-threat-model.md`:
  - row 76: staging tokens are escaped too;
  - row 77: which rule IDs are printed;
  - row 79: the bars refusal.
- `docs/design/architecture/05-building-block-view.md`:
  - `:1613`: the notes;
  - `:1616-1618`: a stale line's rejection is keyed on the numbers it shows;
  - `:1657-1664`: the rejected-stale note;
  - `:1754-1764`: the bars refusal and the no-record case.

## Not addressed here: "Fix the Check reviewer's codex approval setting"

This is a harness setting outside Do's roots (the worktree and this bundle), so I did not
touch it. A pointer for whoever runs the next cycle:

- `iteration-v4/check-review.error.log` shows that `codex exec` refused because the thread
  is "configured to ask a human for approval".
- The reviewer argv is at `pdca.toml:211`:
  `["codex", "exec", "--sandbox", "workspace-write", "--skip-git-repo-check"]`.
- Adding `"-c", "approval_policy=\"never\""` is what the error message suggests.

## Refuting my own test

- **(a) Genuine red? Yes.**
  - `engine/scripts/run-verify.sh` (C4-verify) on the final `patch.diff` reports "C4 PASS
    — red without the fix (62 of 673 failed), green with it".
  - 49 of the 50 items in `tests/test_rule_staleness.py` fail on the red leg. All 7 new
    items are among them.
  - The one that stays green is `test_an_unflagged_line_of_an_accepted_rule_is_still_refused`.
    It pins 246's existing ALREADY refusal, which holds on the base by design, as it did in
    iteration 4.
  - Item by item, each against the final code with one fix broken and then restored:
    - bars check disabled (`and False`): the 3 refusal cases and the latest-bars test fail
      (4 red);
    - precision compared as text: `…written_otherwise…` and `…latest_acceptance…` fail;
    - rejected note dropped: the (b) test fails on the missing note;
    - staging tokens written unescaped in `render`: the hostile test fails. The writer's
      own read-back refuses the file, and `trial mine` exits 2.
  - The tree was restored byte-identical to `patch.diff` each time (sha256 `b0a72575…`).
- **(b) Production path? Yes.**
  - The tests drive `autobook.cli.main` for `trial mine` (with the bars on its command
    line), `rules accept`, `review-file` and `decide --from`, on real files in
    `tmp_path`.
  - They also call the library's `rule_staleness.stale_rules` and the real
    `rules.classify(..., not_auto=…)`.
  - The hostile memo goes through the real normaliser. Nothing is mocked or stood in.
- **(c) Fixture includes the fault? Yes.**
  - (a): the lowered bars are a real `trial mine` run at those bars, after a real
    correction recorded by `decide`.
  - (b): the rejection is a real `rules accept` of an `x` line, recorded in staging.
  - (c): the hostile characters are asserted to reach the writer, as above.
  - Rows are seeded pending with `sqlite3`, the brief's stated seam until #232.

## Commit-ready and gates

All run through the project's own wrappers, with `PDCA_WORKTREE` set to the worktree:

- `./engine/nox.sh fmt -- --fix` (ruff 0.14.2): "82 files left unchanged", "All checks
  passed".
- `./engine/nox.sh gate`: success, on the final tree. It covers fmt, lint, mypy
  `--strict`, tests (2905 passed, 15 deselected; iteration 4 had 2898), licences, typos
  and docs lint.
- `engine/scripts/run-verify.sh` (C4-verify): PASS, as above.
- `engine/scripts/check-threat-model-touch.sh` (T2): passes.
- `engine/scripts/check-testenv-collect.sh` (C4-testenv-collect, Docker, lane 0, nothing
  else was running): "PASS — the test environment imports every test module", 2917
  collected. The test file's imports are identical to iteration 4's.

No external dependency was missing.

## Housekeeping

- Final artifacts:
  - `patch.diff` (`git diff HEAD --binary` of the worktree, with the two new files added
    with `git add -N` as before);
  - `build-notes.md`;
  - the test, at `tests/test_rule_staleness.py` and at the bundle root
    `test_rule_staleness.py`. Both are identical to the one in the patch. The root copy
    replaces iteration 4's stale one.
- Scratch files I added to the bundle directory:
  - `v4-index.tmp` and `base-index.tmp`: throwaway git index files, used to diff against
    iteration 4 and to check that the patch applies to the base;
  - `iter5-delta.tmp.diff`: this iteration's delta over iteration 4;
  - `gate.tmp.log`, `verify.tmp.log`, `collect.tmp.log`: the gate logs above;
  - `all.tmp.txt`, `red-failed.tmp.txt`.
- Iteration 4's scratch files are still there and are stale; ignore them:
  `.patch-recheck.diff`, `iter4-src.tmp.diff`, `test_rule_staleness.iter4.tmp.py`,
  `prod-only.tmp.diff`, `src-only.diff`.
- One empty directory, `.nox/tmp*`, is inside the worktree's git-ignored `.nox/`. It is
  left from a quick normaliser probe.
- Nothing was written outside the worktree and this bundle, and nothing was pushed.
