# Build notes — issue 243 (mined-rule staleness)

Built on `pdca-integration/main-rd25cefd884af` (tip `40cbe9c`, folds 245, 246 and #195).
Line numbers below are in the patched worktree. Everything runs through
`./engine/nox.sh` (`test-3.14`, `fmt`, `lint`, `types`, `typos`, `docs`): all green,
full suite 2889 passed (was 2855 on the folded base plus my 34).

## What the patch does, by brief item

**B1 — counting (`src/autobook/pipeline/decide.py:554-613`, `:616`, `:642-645`).**
`_corrections(store, planned)` runs over the *planned* changes, so it sees exactly what
`_write` will store. A change counts when the row has `method = 'rule'` and a `rule_id`,
the new `human_correction` is a dict with a `saved` key, and the held value has no `saved`
or a different one (`:569-583`). That makes: typed-over `create`/`queued`/`typed_over`/
`skip`/`reject` count; `rebind`, `rebind_unverified` and a reject that kept only a rebind
(no `saved` key) not; an unchanged re-save not (the `_plan` filter drops an equal
`human_correction`, and the `saved` comparison covers the changed-`proposed` case);
re-correction to another account counts; withdraw (`human_correction → None`) then redo
counts again; the count is only ever incremented (`Store.count_corrections`,
`staging.py:1012`, an upsert `corrections + 1`). `_write(..., counted)` increments in the
same transaction that calls `decide_row` (`decide.py:593-605`); `record()` (`:616`) and
`decide()` (`:642`) both go through it, so there is no uncounted path.

**B4 refusal.** `_corrections` raises `StoreError` when something would be counted and
`store.schema_version < 4` (`decide.py:584-589`; `Store.schema_version`, `staging.py:814`).
The CLI already maps `StoreError` to exit 2 (`cli.py:537`); the call is made before
`_write` and also under `--check`, inside the `BEGIN IMMEDIATE` that `_decided` opens, so
the store is byte-identical (tested by digest, both modes, v2 and v3).

**B4 schema (`staging.py`).** `SCHEMA_VERSION = 4` (`:81`); `_SCHEMA_4` (`:239`) adds
`rule_corrections(rule_id PK, corrections)` and two columns on `rule_acceptances`:
`correction_baseline` and `suspended`, both `NOT NULL DEFAULT 0` (additive, no row
changed). `_upgrade` (`:568`) now runs schema 3 only below version 3 and schema 4 always.
`open_current` takes 2..4 (`:512`). `Store.rule_standings()` (`:790`) returns, per accepted
rule, `RuleStanding(acceptances, baseline, suspended, corrections)` of the *latest*
acceptance; on v3 it reads baseline 0, corrections 0 (no command wrote a rule row before
#232 could be corrected), on v2 it returns `{}`. `record_acceptance` (`:1045`) stores the
baseline as a sub-select of the current count in the same INSERT, so the baseline can't
differ from the count at commit time. `rules accept` already upgrades inside its own
transaction (`store.upgrade()` before `_record`, `rule_accept.py:454`), so the baseline is
recorded in the same commit as the schema step; refusals and `--check` never reach it.
`ProposalRecord` gained `method` and `rule_id` (defaults None) so `_corrections` needs no
extra query.

**The stale set (`src/autobook/pipeline/rule_staleness.py`, new).** `stale_rules(rules,
standings)`: a mined rule is stale if it has no acceptance record, or
`corrections > baseline`, or the latest acceptance is `suspended`. `stale_rules_as_is`
opens `open_current()` (read only, no upgrade) for #232. It is passed as
`classify(..., not_auto=…)`, which already only lowers `auto`; the rules file is never
written (B2).

**B3 — format and re-mining.** Candidate line gets an optional 13th column `stale:N`, `N`
= the number of acceptance records the rule has (`rule_candidates.py:99` regex,
`:288-304` writer, `:442` parser). The check value covers it, so it can be neither added
nor taken away by hand (test). `trial mine` (`trial.py:1225-1275`) computes the stale set
from the loaded rules and the store (read as it is), drops a stale rule from the "already
present / already accepted" suppression and flags it. It only offers a stale rule whose file
target equals the mined destination, because accepting it can never change the file.

**B3 — accepting again (`rule_accept.py:353-395`, `_offered`).** Every decided (`a` or
`x`) flagged line must be the latest offer of a rule that is in the file and stale:
- rule not in the file → exit 5, `NO_RULE`;
- `N` ≠ the store's acceptance count (saved offer older than the current acceptance) →
  `OLD_OFFER`;
- rule not stale → `NOT_STALE` (guards a hand-forged flag; the check value is not a
  signature);
- an `a` whose line target was edited (`_check_lines`, `:263-266`) or whose file rule
  target differs from the mined one → `TARGET_CHANGED`, wording "a rule's target is changed
  in the rules file…" with no account named.
An accepted flagged line then appends nothing (`_plan` skips it in the append loop,
`:324-325`) and is recorded by `_record` with `suspended = not bars.met_by(...)`; unflagged
`a` on a recorded rule keeps the A8 refusal (`:319-320`). When the new numbers meet the bars
and the file rule says `auto = false`, `_offered` returns a note naming the rule ID only;
`accept()` now returns the notes and the CLI prints them as `note: …` on stderr
(`cli.py:612-613`), under `--check` too. Nothing is ever written to the rules file by
re-acceptance.
`Bars.met_by` (`rule_candidates.py:135`) is the one exact comparison; `_rule_text` uses it
too (behaviour unchanged).

## Decisions worth a human look

1. **Re-acceptance is a new `rule_acceptances` row**, the latest wins. Alternative
   considered: a single row per rule with an UPDATE. Rejected: `sequence` is documented as
   "the order of the acceptances", and an UPDATE would lose the history that the replay
   check (`stale:N` vs the count) needs. Cost of the chosen one: `rule_standings` needs a
   latest-per-rule join (staging.py:790-812, ~12 lines).
2. **`suspended` column** instead of deriving "numbers missed the bars" from stored
   coverage/correct/bars at read time. Deriving would make a *first* acceptance below the
   bars (which writes `auto = false` itself) stale forever and flag it on every
   `trial mine`; the column is set only by a re-acceptance. Cost: one more column (the
   `ALTER` is one line).
3. **The 245 test `test_the_same_file_run_again_records_a_rule_a_kill_left` changed.** A
   mined rule left in the file by a kill has no acceptance record, so by the brief it is
   stale, and `trial mine` now offers it `stale:0` (it used to suppress it as "already
   present"). I changed that assertion to expect the flag; the rest of that test (the same
   saved *unflagged* file records it) is untouched and passes. The brief says this
   exemption explicitly ("exempt from 245's B3 already-present suppression") but the
   human may want to confirm this reading of the no-record case.
4. A flagged line with `stale:0` (rule in file, no record) is accepted through the same
   no-append path: its file rule is not compared to the freshly generated text (the old
   path would refuse it, since `held_out` differs).
5. `rules accept` notes under `--check` as well as on a real run (informational, no
   effect on exit code).
6. A replayed `x` on a flagged line is also an abort, not only `a` (it would otherwise
   record a rejection for a rule that is gone).

## Existing tests I had to touch (consequences of v4, no behaviour change)

`tests/test_rules_accept.py` (`world.version() == 3` → `staging.SCHEMA_VERSION`, the
"Autobook uses 3" message, the fake-v2 builders also drop `rule_corrections`,
`_lines` tolerates the 13th column, `accepted_rules` monkeypatch → `rule_standings`),
`tests/test_staging.py` (columns/tables of v4, unknown versions now 5 and 99),
`tests/test_admission.py` (same), `tests/test_skeleton.py` (new module listed).

## Tests (`tests/test_rule_staleness.py`, 34 cases)

Synthetic corpus and rules files in `tmp_path`; the two worlds of `test_rules_accept`
(trial mine / rules accept) and `test_decide` (review-file / decide) share one store through
`XDG_DATA_HOME`. Corrections are recorded the real way: pending `method='rule'` rows seeded
with sqlite (no command writes them until #232), then `review-file`, an edited copy,
`decide --from`. The only non-CLI route is the rebind, which `decide` refuses by design
("candidate lines cannot be recorded yet"): it goes through `decide.record`, as
`test_decide` does. Old stores are real stores with the v4 (and v3) objects dropped.

## Refute-your-own-test (forced)

- **(a) Genuine red?** Yes. I reverted exactly the `src/` hunks (`git apply -R` of
  `src-only.diff`, which includes deleting `rule_staleness.py`) and ran the file through
  `./engine/nox.sh test-3.14`: 33 of 34 failed (module missing, `no such table:
  rule_corrections`, `{} == {rule: 1}`, `3 == 4` for the version, and the missing
  `stale:` column). The one that stays green is a "behaves as on 246's result" guard
  (`test_decide_on_an_older_store_records_what_is_no_correction_of_a_rule[3]`), which is
  meant to hold both before and after. My first red run had 22 of them erroring on the *fixture* (my
  `downgrade` dropped a table the old code never had), so I made `downgrade` tolerant and
  re-ran: the failures above are all on behaviour.
- **(b) Production path?** Yes. No mock or re-implementation: the CLI entry points
  (`cli.main` for `trial mine`, `rules accept`, `review-file`, `decide`),
  `rule_staleness.stale_rules_as_is`, `rules.classify(..., not_auto=…)` and
  `decide.record` (rebind only). Counts and baselines are read back with sqlite.
- **(c) Fixture includes the fault?** Yes. The fault is a real typed-over correction on a
  `method='rule'` row of the very rule the file holds; the replay cases keep the real
  second correction after the deletion; the old stores keep their reviews and rows. The
  rules file is shown byte-identical rather than assumed.

## Not covered / for sign-off

- `rebind_unverified` has no dedicated test; it writes `{**rebound, human_correction:
  replaced}` with no `saved`, which the rebind test exercises identically.
- `propose` still does not pass the stale set (#232, out of scope by the brief).
- Bundle extras: `src-only.diff` (the production-only hunks used for the red run) and
  `tests/test_rule_staleness.py` (copy of the test shipped inside `patch.diff`).
- No NEEDS-HUMAN external dependency; everything ran headless on the host.
