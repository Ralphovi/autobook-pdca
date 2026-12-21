# Build notes — issue 243 / mined-rule-staleness, iteration 6

Target: Ralphovi/autobook, built on the wave's folded base `40cbe9c`
(`pdca-integration/main-rd25cefd884af`, `$PDCA_VERIFY_BASE`). `patch.diff` applies cleanly
to `40cbe9c`; I checked that with `git apply --cached --check` against a fresh index of that
commit. Line numbers below are on the patched tree (`$PDCA_WORKTREE` = `40cbe9c` +
`patch.diff`).

## Starting point

The worktree was clean at `40cbe9c`. I applied iteration 5's `patch.diff`, which applies
cleanly, and fixed only the three items of the iteration 5 carry-forward. The human kept
the design and the no-split decision ("the rest of the design stands").

This iteration's delta over iteration 5 is 9 files, +381/−136 lines. In production code it
touches `rule_accept.py`, `staging.py`, `trial.py`, `rule_staleness.py` (docstring only) and
`rule_candidates.py` (help text only). Production diff against the base: 80.4 KB (iteration
5: 74.1 KB). The whole patch is 188 KB (tests 64 KB, docs 43 KB).

## (1) A `stale:0:C` line with C > 0 never lifts, and nothing appended for it is `auto = true`

**What the human asked for.** The acceptance is recorded, the rule stays stale, and nothing
is appended with `auto = true`.

**What is built:**

- `src/autobook/pipeline/rule_accept.py:478-488`, `_lifts(rule, stale, recorded)`. It is
  False for a `stale:0:C` line with C > 0, and for every later line of a rule whose first
  acceptance was such a line (`recorded.corrected_first`).
- `rule_accept.py:382-404`, in `_plan`:
  - `lifts` is computed per line and passed to `_rule_text`;
  - `lifting[rule.id] = lifts` is recorded;
  - the rules that cannot lift go to `_Plan.suspended` (`:237-246`).
- `rule_accept.py:525-541`, `_rule_text(..., lifts=...)`: `auto = lifts and as_mined and
  _meets(...)`. A rule appended from such a line is `auto = false`.
- `rule_accept.py:585` and `:618-639`. `_record` takes `plan.suspended`: `suspended = rule
  in held or not _meets(...)`. The acceptance is recorded with C as its baseline and
  `suspended = 1`, whatever the numbers.
- `rule_accept.py:417-437`, `_notes`. Where such a line meets both bars, standard error says
  "the rule <id> meets both bars but stays suspended: review corrected it before any
  acceptance measured it". The ID is always `mined-<16 hex>`, because `_check_lines`
  requires the line's ID to be its own hash.
  - In that case the B3(vi) note ("may be set to true by hand") is no longer printed. It
    would be false: setting `auto` by hand does not lift the suspension.
  - I put both notes in this helper to keep `_plan` within ruff's PLR0912 branch limit
    without a `noqa`.
- `rule_accept.py:249-266`. `_Records.corrected_first` is read from the new
  `staging.RuleRecord.first_baseline` (`src/autobook/staging.py:369-379`, filled at
  `:806-828`): the correction count the rule's first acceptance saw. There is no schema
  change; it is the first row's existing `corrections_baseline`.
- Docstrings:
  - the `_check_offer` docstring the carry-forward named (`rule_accept.py:458-463`; it
    was `:419-422` in iteration 5);
  - `rule_accept.py` module (`:88-101`), `_plan`, `_record`, `_rule_text`;
  - `rule_staleness.py:14-16` and `:30-34`;
  - the candidate file's stale help text (`rule_candidates.py:127-129`).

### Decision for the human (1): I also closed the two-step

Applied literally, "a `stale:0:C` line never lifts" leaves the same gap one step later.

1. Accept the `stale:0:1` line at `--min-precision 0 --min-held-out 1`. It is recorded,
   suspended, and its record now holds the bars 0/1.
2. Mine again at 0/1. The line is `stale:1:1`, and the bars ratchet only requires bars at
   least as strict as that record's, 0/1.
3. Accept: the suspension lifts. A kill-left rule still in the file has `auto = true`, so it
   pre-marks again.

The rule's own bars were lost with the record a kill did not make, or never set. The first
recorded bars were chosen with the correction in view, so every later acceptance is
anchored to bars the user could have lowered after seeing the miss.

I therefore made `_lifts` False for every acceptance of a rule whose first acceptance
already saw a correction. Such a rule's suspension never lifts.

**The concrete alternative (the literal rule only)** is about 25 lines smaller:

- `rule_accept.py:488` becomes `return not first`;
- `_Records.corrected_first` goes (2 lines), and so does `RuleRecord.first_baseline` with
  its read (3 lines);
- the probe test loses its second step (`tests/test_rule_staleness.py:1045-1056`,
  12 lines);
- two doc sentences go.

I ran exactly that as mutation 2 below. The second acceptance at 0/1 then lifts the "kept"
rule with exit 0 and no message, and it pre-marks again. That is the bypass the carry-forward
asks to close, so I did not ship it.

**What this costs:**

- A rule corrected before any acceptance measured it can never regain `auto` under its
  mined ID. That includes a rule whose only correction was later withdrawn, because C is
  the monotonic count, as the human's rule says.
- `trial mine` keeps offering it flagged, and each `a` records another acceptance that
  never lifts, with the note when it meets both bars. An `x` hides it, with item (2)'s note.
- The user's way back is a hand-written rule with an ID of their own.
- This is abstention-biased. It never makes a rule pre-mark that otherwise would not.

I considered a second check in `rule_staleness.stale_from` (`record.first_baseline > 0`
→ stale) as defence in depth. I left it out: every acceptance of such a rule is already
recorded `suspended = 1`, so it would be a second source of truth that no test can tell
apart.

### Tests (1)

All in `tests/test_rule_staleness.py`.

- `:991-1008`, `UNMEASURED` and `_corrected_unmeasured`. These are the three ways a
  corrected rule has no acceptance record that measured it:
  - "kept": a kill-left rule still in the file, with `auto = true`;
  - "taken out": the user removed its block;
  - "never accepted".
- `:1011-1056`, `test_bars_lowered_for_a_rule_no_acceptance_measured_never_lift_it[kept |
  taken out | never accepted]`. This is the adversary's probe and the "taken out" variant
  the carry-forward asked for, plus the third variant and the second step.
  - Mining again at 0/1 shows `stale:0:1` at 4/3.
  - The accept exits 0 with exactly the stays-suspended note.
  - "kept": the rules file is byte-identical. The other two: the appended block says
    `auto = false` and never `auto = true`.
  - The record is (4, 3), with baseline 1 and suspended 1. `stale_rules()` == {rule}, and
    `classify(..., not_auto=stale)` is not pre-markable.
  - Second step: mining again at 0/1 shows `stale:1:1`, and the accept gives the same note.
    The rules file is unchanged, both records are suspended, and the rule stays stale and
    not pre-markable.
- `:470-517`, `test_a_correction_before_acceptance_is_taken_in_only_by_the_flagged_line`,
  rewritten as the human asked in iteration 3 (refusal plus the flagged re-offer). The 9/10
  case now expects `auto = false`, `suspended = 1`, stale, and the note. Iteration 5 asserted
  `auto = true` and a lift there, which this carry-forward rejects.
- Iteration 5's `test_a_rule_a_kill_left_and_review_corrected_comes_back_only_from_its_flagged_line`
  (the 3/4 miss) is unchanged and still green.

## (2) A rejected `stale:0:C` recovery offer is named on standard error

- `src/autobook/pipeline/trial.py:1304-1309`. The rejected note now covers
  `decisions.flagged.keys() & hidden`: every rule offered only flagged whose line a
  rejection hides. That includes the `stale:0:C` offer of a rule the rules file lacks.
  Iteration 5 covered only `decisions.stale`, the rules of the file.
- The rule is still hidden. The note is the same one, word for word, as the human asked.
- Every ID in `hidden` is `_rule_of(candidate)`, so it is always `mined-<16 hex>`.
- Docstrings: `trial.py:21-29`, `_run_mine`, `_rejected` (`:1313-1316`).
- Docs:
  - ch.5 `:1660-1664`;
  - ch.14 row 77;
  - `.oss-scanner/threat_model.md:373-381`.

### Test (2)

`tests/test_rule_staleness.py:1154-1183`,
`test_a_rejected_recovery_offer_is_hidden_and_named_on_standard_error`, over the same three
variants.

- The offer is mined as `stale:0:1` and rejected with `x`.
- The next `trial mine` writes no line and prints exactly the note, with no secret. Store
  and rules file are byte-identical.
- After a further correction the line is offered again as `stale:0:2` at 5/3, with no note.
- "kept" was already covered by iteration 5. "taken out" and "never accepted" are the gap.

### Decision for the human (2)

The same gap exists for "mining no longer finds" a recovery offer of a rule the file
lacks: `_not_offered(decisions.stale - found)`, at `trial.py:1308`. I left it silent.

- No `auto` is in force anywhere for such a rule, and "stays suspended" would be wrong for
  it.
- The carry-forward named only the rejected case.
- If you want it named, change `trial.py:1308` to `decisions.flagged.keys() - found`
  (1 line). The ID filter `_not_offered` already applies keeps it safe.

## (3) The split correction goes through `decide --from`

`tests/test_rule_staleness.py:718-773`,
`test_a_saved_split_and_another_rules_correction_are_told_apart`.

- The hand `INSERT INTO rule_corrections` and the hand-set `human_correction` are gone.
- A `create_split` row of the rule (`proposed_splits = test_decide.SPLITS`, −89.00) and a
  row of another mined rule are both pending.
- One `review-file` output is edited the way a user types over: the split's part `.2`
  becomes `Expenses:Fun`, and the other row's account becomes `Expenses:Fun`. It is
  recorded by one `decide --from`.
- A pass-through wrapper on `decide._counted` (monkeypatched; it calls the real function and
  returns its result unchanged) asserts that it returned `{rule: 1, other_rule: 1}` in that
  one transaction.
- The test also asserts:
  - `rule_corrections` holds both counts;
  - the stored `human_correction.saved` is the split;
  - the rule is stale;
  - `trial mine` shows `stale:1:1` at 4/3, with the `disagrees 2026-07-16 -` comment.

## Refuting my own test

**(a) Genuine red? Yes.**

- `engine/scripts/run-verify.sh` (C4-verify, `PDCA_BUNDLE` set to this bundle) on the final
  `patch.diff` reports "C4 PASS — red without the fix (68 of 679 failed), green with it".
  The log is `verify.tmp.log`.
- 55 of the 56 items in `tests/test_rule_staleness.py` fail on the red leg, all 6 new
  items among them.
- The one that stays green is `test_an_unflagged_line_of_an_accepted_rule_is_still_refused`.
  It pins 246's existing ALREADY refusal, which holds on the base by design, as in every
  earlier iteration.

Each fix was broken alone in the final tree and then restored. The tree was checked
byte-identical afterwards (git tree `aa77539c…`).

| Mutation | What it reverts | Result |
|---|---|---|
| 1. `_lifts` → `return True` | item 1 entirely | 4 red: the probe test ×3, and the 9/10 `stale:0:1` case |
| 2. `_lifts` → `return not first` | only the two-step closure | 3 red: the probe test ×3 on its second step. "kept" lifts silently (exit 0, no note); the other two print the "set by hand" note, so they lifted too |
| 3. `trial.py:1309` back to `decisions.stale & hidden` | item 2 | 2 red: the recovery test, "taken out" and "never accepted" |
| 4. `decide._counted` skips a `saved` that is not a list of strings | the split counting | 1 red: the split test (`counted == [{other_rule: 1}]`) |

**(b) Production path? Yes.**

- Every test drives `autobook.cli.main` with real files in `tmp_path`:
  - `trial mine`, with the bars on its command line;
  - `rules accept`;
  - `review-file`;
  - `decide --from`.
- They also call the library's `rule_staleness.stale_rules` and the real
  `rules.classify(..., not_auto=…)`.
- The `_counted` wrapper calls the real function and returns its result unchanged. Nothing
  is stood in.

**(c) Fixture includes the fault? Yes.**

- The probe is a real `trial mine` at 0/1, after a real correction recorded by `decide`.
- The kill is the missing acceptance record. Iteration 5's tests produce it the same way,
  by deleting `rule_acceptances` after a real accept.
- The "taken out" variant really removes the block.
- The split is a real typed-over split from the review file.
- Rows are seeded pending with `sqlite3`, the brief's stated seam until #232.

## Commit-ready and gates

All run through the project's own wrappers, with `PDCA_WORKTREE` set:

- `./engine/nox.sh fmt -- --fix`: "82 files left unchanged", "All checks passed".
- `./engine/nox.sh gate` on the final tree: success.
  - It covers fmt, lint, mypy `--strict`, tests, licences, typos and docs.
  - Tests: 2911 passed, 15 deselected. Iteration 5 had 2905.
- `engine/scripts/run-verify.sh` (C4-verify): PASS, as above.
- `engine/scripts/check-threat-model-touch.sh` (T2): passes.
- `engine/scripts/check-testenv-collect.sh` (C4-testenv-collect, Docker): "PASS — the test
  environment imports every test module", 2923 collected. The log is `collect.tmp.log`. The
  test file's imports are unchanged from iteration 5.
- The target's commit hook is a secret guard (`.pre-commit-config.yaml`: machine-local
  files, and gitleaks). The patch adds no machine-local file, and `gitleaks stdin
  --ignore-gitleaks-allow` reports nothing on any of the 16 changed files.

No external dependency was missing.

## Housekeeping

Final artifacts:

- `patch.diff`, written from a throwaway index, so the worktree's own index was never
  touched;
- `build-notes.md`;
- the test at `tests/test_rule_staleness.py`, plus a copy at the bundle root,
  `test_rule_staleness.py`, which replaces iteration 5's. Both are identical to the one in
  the patch.

Scratch files I added to the bundle directory:

- throwaway git index files: `v5-index.tmp`, `v6-index.tmp`, `v6-check-index.tmp`,
  `base-check-index.tmp`;
- `v5-tree.tmp.txt` and `v6-tree.tmp.txt`, the tree hashes used to diff against iteration 5
  and to check the restores;
- `verify.tmp.log` and `collect.tmp.log`, overwritten with this iteration's runs.

Earlier iterations' scratch files are stale; ignore them:

- `.patch-recheck.diff`, `iter4-src.tmp.diff`, `iter5-delta.tmp.diff`;
- `test_rule_staleness.iter4.tmp.py`, `prod-only.tmp.diff`, `src-only.diff`;
- `v4-index.tmp`, `base-index.tmp`, `gate.tmp.log`, `all.tmp.txt`, `red-failed.tmp.txt`.

Nothing was written outside the worktree and this bundle, and nothing was pushed.
