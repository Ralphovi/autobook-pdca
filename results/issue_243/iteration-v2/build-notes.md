# Build notes: issue 243 (mined-rule staleness), iteration 2

Built on `pdca-integration/main-rd25cefd884af` (tip `40cbe9c`, which folds 245, 246 and #195),
in `$PDCA_WORKTREE`. This iteration starts from the v1 patch (`iteration-v1/patch.diff`,
applied unchanged) and adds the five carry-forward items on top of it. Line numbers are in
the patched worktree. All gates were run through `./engine/nox.sh` and are green: `fmt`,
`lint`, `types`, `typos`, `docs`, `licences`, and `test-3.14` with 2899 passed. The new test
file has 44 cases, up from 34 in v1.

The v1 design (B1 counting, B2 stale set, B4 schema v4) is unchanged. `iteration-v1/build-notes.md`
covers it. Below is only what changed and why.

## Carry-forward, item by item

### 1. `stale:N:C`: no re-acceptance on numbers nobody measured

The rejected flaw: v1's baseline was the live correction count at `rules accept`. A
correction made after `trial mine` measured the numbers, but before the offer was accepted,
was absorbed into the new baseline and so was "seen" without ever being measured.

- **Format.** The 13th column is now `stale:N:C`. The regex is at
  `src/autobook/pipeline/rule_candidates.py:103`. The new dataclass `Stale(acceptances,
  corrections)` is at `rule_candidates.py:147`, and the parser at `:462`. The check value
  covers the whole column, as before. A hand change of `N` or `C`, or removing the column,
  is refused as EDITED (exit 5). The test is
  `test_a_flag_that_is_taken_away_or_changed_by_hand_refuses_the_file`, parametrized over
  `""`, `stale:1:0`, `stale:0:1` and `stale:2:1` (`tests/test_rule_staleness.py:511`).
- **Writer.** `trial mine` reads `Store.rule_corrections()` (new, `staging.py:813`). It
  returns the count per rule ID, accepted or not, and `{}` below v4. The read is in
  `_decisions` (`trial.py:1198-1209`), and `C` is written at `trial.py:1261`. The store is
  still read as it is, with no write and no upgrade.
- **Refusal.** In `rules accept`, `_offered` refuses the whole file when
  `line.stale.corrections != live count` (`rule_accept.py:422-423`). The reason is
  `CORRECTED_SINCE` (`:136`): "the rule was corrected after the offer was mined, so its
  numbers are not measured: mine the candidates again". It is in the style of OLD_OFFER,
  names no account and no rule ID, and is exit 5 with the line number. `_plan` runs twice,
  once lock-free and once inside `_commit`'s transaction under the lock
  (`rule_accept.py:496`, `_Records.of(store)`). So the check happens under the same lock
  as the record. A correction cannot land between the check and the insert, because
  `decide` needs the same writer lock. The baseline insert (`record_acceptance`'s
  sub-select, `staging.py`) therefore stores exactly `C`.
- **Order of checks** in `_offered`: rule missing (NO_RULE), then `N` (OLD_OFFER), then
  `C` (CORRECTED_SINCE), then not stale (NOT_STALE). For an `a` line, the target is
  checked next (TARGET_CHANGED) and then the other fields (RULE_CHANGED). The `N`/`C`
  checks apply to `x` lines too, as `N` did in v1, so replayed rejections are refused the
  same way.
- **Test:** `test_an_offer_saved_before_a_further_correction_is_refused_and_changes_nothing`
  (`tests/test_rule_staleness.py:610`). The steps are: accept, correct, mine (`stale:1:1`),
  save `a`, correct again (count 2). Then `--check` and a real run both give exit 5 with
  CORRECTED_SINCE. The rules file and the store stay byte-identical, the rule stays stale,
  the baselines are unchanged, and the error names no account or rule. Mining again then
  gives `stale:1:2`, and accepting that records baseline 2 and lifts the suspension.

### 2. Stale path: refuse a rule that differs from the mined one in any field

`_offered` now builds the rule the line describes. It uses `_rule_text`, the same text an
ordinary acceptance would append, loaded through `rules.loads` via the new `_loaded` helper
(`rule_accept.py:372`). `_plan` uses that helper too, which removes the duplicated
try/except. `_offered` then compares the built rule with the file's rule, with `auto`,
`held_out` and `mined_cutoff` blanked on both sides (`_unmeasured`, `:382`; compared at
`:431-432`). A difference gives `RULE_CHANGED` (`:144`): "a rule is changed in the rules
file since it was mined: accepting it again does not change the file". The target is
checked first, so a target edit still gives the B3 wording, `TARGET_CHANGED`.

Why those three fields are exempt:
- `auto` is the user's, and the case where it is false is the B3 note.
- `held_out` is the old numbers, which differ from the new ones by construction.
- `mined_cutoff` moves forward with each mining.

Every other `Rule` field (`rules.py:218-234`) must match: `kind`, `source`, `sign`,
`pattern`, `creditor_id`, `target`, `splits`, `priority` and `created_by`.

### 3. `trial mine` still writes a target-edited (or otherwise edited) stale line

The v1 filter `rule.target == candidate.destination` is gone. `trial.py:1258` now offers
every stale rule the file holds that has a mined candidate with its ID, and `rules accept`
then refuses it with TARGET_CHANGED or RULE_CHANGED. I applied the same rule to the other
field edits (creditor, pattern, priority). Offering them and refusing them with a reason
fits B3's "refused, never honoured, never silently dropped" better than filtering some of
them in `trial mine`. If the human would rather have field-edited stale rules silently
left out of the offer, that is a one-line filter at `trial.py:1258`.

The test is `test_a_stale_rule_changed_in_the_file_is_offered_and_its_acceptance_refused`
(`tests/test_rule_staleness.py:712`). It is parametrized over field (target, creditor ID,
priority) and over timing (edited before mining, edited after saving the offer), so 6
cases. Each case checks:
- the line is still written as `stale:1:1`;
- `--check` and a real run both exit 5 with the right reason;
- the error names no account, no creditor and no rule ID;
- both files stay byte-identical;
- the suspension and the baselines stand.

For the creditor case it also checks that the edited rule decides the other creditor's row
without pre-marking it. That is the exact scenario of review T5: the edit used to clear the
stale set and make the row pre-markable. It replaces v1's
`test_a_stale_rule_whose_target_was_changed_in_the_file_is_not_offered`, which asserted
the opposite.

### 4. Unchanged-`saved` guard test

`test_a_create_to_the_account_a_reject_on_a_rebound_row_saved_counts_once`
(`tests/test_rule_staleness.py:416`). The steps:
1. On a rebound row, a typed-over `x` to FUN stores `{**kept, **_correction}` and the
   count is 1.
2. An `a` to FUN on the same row then stores `_correction` alone.

The test asserts that the stored value changed and `saved` did not, and that the count
stays 1. This is the case where the guard at `decide.py:581` is the only thing preventing a
second count. `_plan`'s equal-value filter does not apply, because the value changed.

### 5. Threat model

- `.oss-scanner/threat_model.md` (the file the T2 gate reads):
  - The `trial mine` bullet no longer says "an accepted rule is never offered again". It now
    describes the stale re-offer and `stale:N:C`.
  - The `rules accept` bullet now says that *refusals* never name a rule ID. The one note
    that does (`auto = false` and the bars are met) names nothing else.
  - A new bullet covers the re-offer's refusals.
- `docs/design/architecture/14-threat-model.md`: the rows at `:77` (leak: the note's rule
  ID) and `:79` (the route into the rules file: re-offers and their refusals) are updated.
- `docs/design/architecture/05-building-block-view.md`: `stale:N` becomes `stale:N:C`
  throughout. The "not offered with another target" sentence is replaced. The
  all-or-nothing paragraph now says "No refusal quotes … a rule ID", plus the note
  exception. The *Stale mined rules* section describes `C` and the full-field refusal.

## Existing tests touched this iteration

`tests/test_rules_accept.py:2722`: the 245 kill-left test now expects `stale:0:0` instead of
`stale:0`. That is a format change only. The v1 touches to `test_rules_accept`,
`test_staging`, `test_admission` and `test_skeleton` are kept unchanged.

## Refute-your-own-test (forced)

- **(a) Genuine red?** Yes. I checked this two ways, both through
  `./engine/nox.sh test-3.14 -- tests/test_rule_staleness.py`:
  1. **All production hunks reverted.** I ran `git apply -R src-only.diff`, which also
     removes `rule_staleness.py`. Result: 40 of 44 failed. The 4 that stay green are
     intended to hold both before and after the change: the two
     `decide_on_an_older_store_records_what_is_no_correction_of_a_rule[2|3]`, the v3
     refusal that leaves the store at v3, and the unflagged-`a` A8 refusal.
  2. **Single-line mutations of the carry-forward logic,** applied to my final code and
     each restored afterwards. I checked the restore by `cmp` against `src-only.diff`.
     - M1, the `C` check removed (`rule_accept.py:422` changed to `if False`): exactly
       `test_an_offer_saved_before_a_further_correction…` fails.
     - M2, the field comparison removed (`:431`): exactly the 4 creditor and priority
       cases of `test_a_stale_rule_changed_in_the_file…` fail.
     - M3, the unchanged-`saved` guard removed (`decide.py:581`): exactly
       `test_a_create_to_the_account_a_reject_on_a_rebound_row_saved_counts_once` fails.
     - M4, v1's target filter restored in `trial mine` (`trial.py:1258`): exactly the
       `before-mining-target` case fails.

     I also ran the new test file against v1's production code. 16 failed, but mostly
     on the flag format, so that run says little. The mutations are the evidence that
     binds the logic.
- **(b) Production path?** Yes. The tests drive:
  - `cli.main` for `trial mine`, `rules accept`, `review-file` and `decide --from`;
  - `rule_staleness.stale_rules_as_is` and `rules.classify(..., not_auto=…)`.

  The rebind is the one exception: it goes through `decide.record`, because `decide`
  refuses candidate lines by design, as `test_decide` does. Nothing is mocked. The rules
  files are literal TOML, and the counts and baselines are read back with sqlite.
- **(c) Fixture includes the fault?** Yes.
  - The further correction is a real typed-over `decide` on a `method='rule'` row of the
    very rule offered.
  - The edited rule is the actual file rule with its creditor ID, target or priority
    changed, made both before mining and after saving.
  - The rebound row carries a real `kept` record from the reject.

  Pending `method='rule'` rows are seeded with sqlite because no command writes them
  before #232, as the brief prescribes.

## Not covered / for sign-off

- **First acceptance is not bound to `C`.** An ordinary, unflagged first acceptance still
  records the live count as its baseline. The brief says a correction before acceptance
  does not count. A correction can only exist against a rule ID that has `method='rule'`
  rows, which in practice means a rule that is in the file, and such a rule is offered
  flagged (`stale:0:C`) and *is* bound. The gap that remains is a mined rule deleted from
  the file and then mined afresh. Closing it would put `C` on every line, which changes
  245's format beyond this brief's scope. I am raising it here rather than fixing it.
- `rebind_unverified` still has no dedicated test, as in v1.
- `propose` still does not pass the stale set; that is #232 and out of scope.
- Bundle extras: `src-only.diff` (the production-only hunks used for the red run; it
  overwrites v1's copy) and `tests/test_rule_staleness.py` (a copy of the test that
  `patch.diff` ships).
- Housekeeping slip: one gate run's output was redirected to `/tmp/gate243.log`, outside
  the harness roots. It is a plain log with no secrets. I did not delete it, since cleanup
  is the harness's.
- No NEEDS-HUMAN external dependency. Everything ran headless on the host.
