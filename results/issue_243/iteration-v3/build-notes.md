# Build notes — issue 243 / mined-rule-staleness (Do, iteration 3)

Base: `pdca-integration/main-rd25cefd884af` at `40cbe9c` (the folded 245 + 246 + #195 tree).
All `path:line` below are on the **patched** worktree unless marked "base".
Patch: `patch.diff` (15 files, ~128 KB with tests; `src/` alone ~64 KB). Test:
`tests/test_rule_staleness.py` (33 tests, a copy is in this bundle).

## What was built, and why this shape

**B1: the count, in `decide`'s transaction.** `_counted` (`src/autobook/pipeline/decide.py:567`)
looks at the *planned* changes. Those come from `_plan` after its changed-columns filter
(base `decide.py:531-535`), so a correction saved again unchanged never reaches it. For each
row a rule proposed (`StagedRow.rule_id`, new at `review_parser.py:152`, filled from
`ProposalRecord.rule_id`, which is read as `CASE WHEN method = 'rule' THEN rule_id END` at
`staging.py:735-749`), it counts one where the new `human_correction` has a `saved` key and
the held one, as `load_facts` read it, has none or a different `saved` (`_saved`,
`decide.py:560`). `_write` adds the counts (`decide.py:593`, `Store.count_corrections` at
`staging.py:1084`, an UPSERT that only adds). `decide` computes `_counted` before its
`check` return (`decide.py:648`), so a pre-v4 store refuses in `--check` too. `record` does
the same (`decide.py:620`). The pre-v4 refusal is a `staging.StoreError`, which
`cli._decided` already maps to exit 2 inside the rolled-back transaction. That is why the
store stays byte-identical.

The brief's B1 cases fall out of "compare `saved` only, against the held row":
- rebind and `rebind_unverified` write `replaced`, which has no `saved`;
- a reject that only replaces a match writes `{**kept}`, also no `saved`;
- a typed-over skip writes `saved`;
- a typed-over reject on a rebound row writes `{**kept, proposed, saved}` against a held
  `replaced`, so it counts;
- the second identical reject is R4's `noop`;
- `a` to the same X after a reject has the same `saved`, so it does not count again;
- withdrawal writes `None` and never decrements; made again, it counts.

**B4: the v4 schema step** (`staging.py:237`, `_SCHEMA_4`). It adds the table
`rule_corrections(rule_id PK, corrections)` and two columns on `rule_acceptances`:
`corrections_baseline` (default 0) and `suspended` (0/1, default 0). It is additive only,
and a v3 acceptance reads as baseline 0, not suspended. `_upgrade` runs `_SCHEMA_3` only
below v3, then `_SCHEMA_4` (`staging.py:565-580`). `open_current` now accepts
`2 <= version <= 4` (`staging.py:509`). Without that change, `decide` on a v3 store would
silently become exit 3 "no recorded review".

**B2: the stale set.** It is a new module, `src/autobook/pipeline/rule_staleness.py`:
- `stale_from(rules, records, corrections)` (`:49`) is pure;
- `stale_rules(rules, path=None)` (`:68`) reads the store as it is through `open_current`
  and writes nothing.

A rule of the *rules file* is stale when any of these holds:
- it has no acceptance record and is `created-by = "mined"`;
- its count is above the latest acceptance's baseline;
- its latest acceptance is a re-acceptance that kept the suspension (`suspended = 1`).

The test passes the set to `rules.classify(..., not_auto=…)`. That is base `rules.py:637`
and `_auto` at base `:709-710`, both unchanged. The file stays byte-identical.

**B3(i)/(ii): `trial mine`** (`trial.py`).
- `_held_by_rules` now returns the loaded `Rules` (`:1185`). `_decisions(held)` (`:1210`)
  reads, in one `open_current` store, the rejections, the accepted set, the records, the
  counts, and each stale rule's rows that hold a correction (`Store.rule_corrected`,
  `staging.py:833`).
- Stale IDs are taken out of the already-present suppression (`trial.py:1273`).
- `rule_staleness.corrected` (`rule_staleness.py:101`) mirrors the cited peer
  `decide.corrected_rows` (base `decide.py:605-628`). It reads raw memo and source,
  normalises with the run's normaliser, and keys on the rule. It keeps a row whose current
  `saved` is not the **mined destination**, whatever the row's status or date. A split is a
  miss with no one account. A withdrawn correction (null) or `saved` back to the target is
  not a miss.
- The rejection filter compares the *shown* combined numbers (`_shown`, `trial.py:1310`).

**B3: the candidate-file contract** (`rule_candidates.py`).
- An optional column before `check`, matched only when it starts with `stale:`
  (`_LINE`, `:103`).
- The check value covers the flag. An unflagged line's check is computed exactly as 245
  did, so old files still parse.
- `render(..., stale=…)` (`:339`) adds the corrected rows to coverage (none to correct)
  and as `# disagrees` comments, with `-` for a split's account. The flag column and the
  extra help block are written **only when some line is flagged**, so an unflagged file is
  byte-identical to 245's output.
- `parse` refuses a `stale:` column that does not read as `stale:N:C` (`:462`). That is
  reachable only by forging the check value.

**B3(iii)/(iv)/(vi): `rules accept`** (`rule_accept.py`).
- `_Records` (`:223`) carries acceptance counts and correction counts. It is read as-is
  for the lock-free pass and again under the lock (`:475`), before `store.upgrade()`.
- The ALREADY refusal now applies to unflagged lines only.
- A flagged `a` goes through `_check_offer` (`:380`). The order is: DELETED (rule not in
  the file), ACCEPTED_SINCE (N is not the current count), CORRECTED_AGAIN (C is not the
  current count), RULE_CHANGED. RULE_CHANGED compares `replace(rule, auto=True,
  held_out=None, mined_cutoff=None)` on both sides.
- TARGET_CHANGED is raised in `_check_lines` (`:285`), before the open-account checks.
- A flagged line appends nothing. `_record` (`:517`) stores baseline = C and
  `suspended = not _meets(line, bars)` (`_meets`, `:409`, is the old `_rule_text`
  predicate pulled out). The numbers are the line's combined columns.
- A first acceptance stores baseline = the rule's current count, so a correction made
  before acceptance does not count.
- The record-only path (base `:296-305`) raises CORRECTED_SINCE when the count is above 0
  (`:367`).
- B3(vi): when the file's entry says `auto = false` and the numbers meet the bars, a note
  is returned and printed by `cli._rules_accept` (`cli.py:595`, `:612`). The note names the
  rule ID only, and the file is not touched.

**B3(v).** A stale rule that mining no longer produces is collected in `_run_mine`. It is
printed only after `--out` was written (`trial.py:1429`, `_note` `:1438`), and the exit
code is 0.

**B5.** Ch.5 now covers:
- the built/not-built list;
- the trial-mine bullets, with corrected store-version wording (v3 holds both records;
  only v2 and older hold none);
- a "Stale rules" and a "stale rule offered again" bullet, with the evidence rule and the
  double-count note;
- the check value, re-acceptance and the staging bullet;
- the replay bullet;
- the schema block (`rule_corrections` and the two columns), "As built" (v4) and Upgrade.

The threat model's lines 77 and 79 are updated for re-offers and for rule IDs in messages.

**Tests of 246 and 245 updated** (the brief allows this):
- `test_staging.py`: v4 columns and table, and the unknown-version parameter 4 → 5;
- `test_admission.py`: the same two;
- `test_skeleton.py`: registers the new block;
- `test_rules_accept.py`: `version() == staging.SCHEMA_VERSION`, "Autobook uses 4",
  `rule_corrections` dropped where a v2 store is simulated, and the unforeseen-error test
  patching `rule_records`, the read `rules accept` now does;
- `test_rules_accept.py`, `_lines` helper: it now reads an optional `stale` column;
- `test_rules_accept.py`, `test_the_same_file_run_again_records_a_rule_a_kill_left`: it
  now asserts that the kill-left rule is offered again **flagged `stale:0:0`** instead of
  not offered. This is a behaviour change the brief requires: a mined rule with no record
  is stale, and `trial mine` writes a line for each stale rule. The test's other
  assertions, that the same unflagged file records it, still hold.

## Judgement calls the human should know about

1. **TARGET_CHANGED reading.** B3(iv) says: "A stale line whose target the user edited …
   `trial mine` still writes such a line". I implemented both readings:
   - an `a` on a flagged line whose *target column* was edited is refused TARGET_CHANGED;
   - `trial mine` writes the stale line even when the rules-file entry's target differs
     from the mined one (the entry is then refused RULE_CHANGED at accept).
   A stale rule is never dropped silently either way.
2. **"Rule's target" in B3(ii)** is the candidate's mined destination, which is what the
   line's numbers measure. For a rule whose file target differs, the line is refused
   RULE_CHANGED anyway.
3. **Flag-edit refusals.** A flag whose `stale:` prefix stays fails the check (EDITED).
   One destroyed into another token fails as "columns do not parse" (still exit 5). I
   kept that to preserve 245's tests, which require a 13th junk column to be a COLUMNS
   refusal.
4. **The `x` decision on a flagged line** records a rejection at the combined numbers, as
   the brief says. It does not lift anything.
5. **`decide` pre-v4 message:** "a correction against a rule needs the staging store at
   version 4, which `autobook review-file` upgrades it to; nothing was recorded". It
   names no value.
6. **Help text.** A four-line `_STALE_HELP` is added under the header only when a flagged
   line exists.

## What I tried / ruled out

- **A 13th column of any token** (`(?: +(\S+))?`). It was ruled out because 245's
  `test_an_edited_line_is_refused_with_its_number[target-Expenses: Fun…]` and
  `test_a_duplicated_id_and_broken_framing_are_refused` (`line + " extra"`) went from
  COLUMNS to EDITED. Restricting the column to `stale:\S*` fixed both and still binds
  every in-prefix edit to EDITED.
- **A separate `rule_baselines` table keyed on acceptance `sequence`,** instead of two
  `ALTER TABLE ADD COLUMN`s. Both are additive. Columns keep the read to one `SELECT`
  (`staging.py:803-822`), where the table would add a join. Downgrading for tests needs
  `ALTER TABLE … DROP COLUMN` (SQLite ≥ 3.35, present).
- **Reusing the `IndexRow`/`held_out_disagreeing` channel for staging rows.** Ruled out:
  `IndexRow.destination_account` must be a valid path (`classifier._check_row`), and a
  split has none. A fake path such as `("split",)` would put a non-account in an
  account-typed field. A small `Corrected` type (`rule_candidates.py:169`) costs about
  10 lines.
- **Keeping `accepted_rules()` as `rules accept`'s read** and adding a second read beside
  it. Ruled out because the counts and records must come from one snapshot under the
  lock. `_Records.read` does one call each to `rule_records()` and `rule_corrections()`.

## Refutation (forced)

- **(a) Genuine red? Yes.** I reverted the production hunks (`git diff -- src docs`,
  `git apply -R`) and ran `tests/test_rule_staleness.py`: **32 of 33 failed**. Then the
  project's runner `engine/scripts/run-verify.sh` (with `PDCA_BUNDLE`/`PDCA_WORKTREE`)
  over all five changed test files reported "C4 PASS — red without the fix (45 of 656
  failed), green with it". Afterwards the tree was checked byte-equal to `patch.diff`.
  - The red reasons are semantic: `ModuleNotFoundError` for `rule_staleness` (imported in
    test bodies only, so no collection error); `no such table: rule_corrections`; and
    `trial mine` writing **no line** for the corrected rule.
  - The decisive B3(ii)/(iii) tests assert coverage 4 / correct 3 / `stale:1:1` and the
    rule still in the stale set after re-acceptance. That is the opposite of v2's lift at
    3/3.
  - The one test green on the reverted tree is
    `test_an_unflagged_line_of_an_accepted_rule_is_still_refused`. It is a preservation
    test: B3(i) requires 246's refusal to remain.
- **(b) Production path? Yes.** Every action goes through `cli.main`:
  - `trial mine`, `rules accept`, `review-file` and `decide --from FILE` (a real
    Beancount ledger and config from `tests/test_decide.World`);
  - the stale set is `rule_staleness.stale_rules` on the real store, and its effect is
    asserted through the real `rules.classify(..., not_auto=…)`.

  Two exceptions:
  - The **rebind** case goes through `decide.record` with parsed decisions (the same
    `_plan`/`_counted`/`_write`). That is because `decide --from` refuses candidate-line
    decisions on this base (base `decide.py:588-595`), exactly as `test_decide`'s rebind
    test does.
  - **Rows with `method = 'rule'` are seeded with `sqlite3`.** The brief names this as the
    seam: no command writes them before #232.
- **(c) Fixture includes the fault? Yes.**
  - Each staleness test records a real typed-over correction through `decide` on the
    rule's own row. The suspended-at-3/4 test keeps the corrected row in staging while
    re-mining.
  - The withdrawn-correction test really withdraws it through `decide`.
  - The B4 tests downgrade a real store to v2/v3 (dropping v4's table and columns) and
    run the real commands against it.

  Two shortcuts, for a human to judge:
  - The "kill left the rule" state is made by deleting the acceptance records with
    `sqlite3` (rule in the file, no record), not by a real kill. 246's tests cover the
    kill mechanics themselves.
  - In `test_a_saved_split_and_another_rules_correction_are_told_apart`, the split
    correction and its count are seeded with SQL. A split-proposing rule row would need
    a split rule, which mining does not produce.

## Commit-readiness

These passed on the final tree:
- `nox -s fmt` (`--fix` applied, then `--check`), `lint`, `types` (mypy strict) and
  `typos`;
- `docs` (`lint_docs`, docs links, ADR index);
- full host pytest (`-m "not live_paperless"`): 2885 passed, 1 skipped (fava absent on
  host);
- `gitleaks stdin` over `patch.diff`: no leaks.

The `.nox/` directory the sessions created is ignored by git and not in the patch.

## Housekeeping

`results/issue_243/prod-only.tmp.diff` is a scratch copy of the production hunks that I
used for the manual red leg. It is not an artifact; the harness may reclaim it.
