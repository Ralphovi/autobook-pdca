# Build notes: issue #172, iteration 4

Target: `Ralphovi/autobook` @ `main`. The worktree base is `c6f8971` ("pdca-integrate: issue_171",
which is `main` 12f1bee plus the #171 fold). "base:N" below means that tree. Unprefixed `path:N`
means the patched tree, i.e. the base with `patch.diff` applied.

The patch touches 5 files, +377 / −53 (`git diff --numstat`):

| file | + | − |
|---|---|---|
| `src/autobook/pipeline/admission.py` | 82 | 19 |
| `src/autobook/pipeline/statement_source.py` | 35 | 8 |
| `tests/test_balance_chain.py` | 210 | 7 |
| `docs/design/proposals/draft/0005-beancount-ledger.md` | 28 | 8 |
| `.oss-scanner/threat_model.md` | 22 | 11 |

## What the patch does

1. **Admission: holds against the final set.** A rejected file's balance holds come from
   comparing it with what the call *finally* admits.
   - A new pass, `_scan_rejected` (`admission.py:337-383`), is called at `admission.py:227`. It
     runs after `_retry` and `_all_or_none`, once per file whose final status is `rejected`,
     including files that `_all_or_none` withdrew.
   - For each such file it runs `_scan` (same-date comparison and markers) and `_scan_covered`
     (nearest covered balance). It then judges the file again with `_merged` + `_statement`
     against the final admitted set, and records the pair-rule holds that this second judging
     finds (`admission.py:378-381`).
2. **Non-monotone holds are no longer written at judging.**
   - The judge-time `_scan_covered` calls are gone: base:362 (in `_judge`) and base:324 (in
     `_all_or_none`).
   - `_chain` no longer writes the pair-rule holds (base:1198-1200). It now hands the failing
     pairs to its caller in `_Reject.pairs` (`admission.py:166-176`, raised at
     `admission.py:1266`), and drops its `store`/`statement` parameters (`admission.py:1233-1237`,
     call site `admission.py:832`).
   - `_statement` writes nothing to staging: every store call under it is a read
     (`admitted`, `original_admitted`, `staged_lines`, `line_facts`). That is what makes the second
     judging safe (docstring `admission.py:785-787`).
3. **The detail of a `DOES_NOT_RECONCILE` rejection** (`admission.py:382-383`). It is the detail of
   the second judging when that judging holds pairs, and none otherwise. The reason fixed at
   judging stays.
4. **Several statements, one of them malformed.**
   - `Refused` gets a keyword field `malformed`, next to `investment`
     (`statement_source.py:465-489`). It is set from `parse.misshapen` when the file is refused as
     `MULTIPLE` (`statement_source.py:1648`).
   - `_attributed` treats such a file as attributed to no source (`admission.py:396-400`), so a
     periodless source's first call starts no chain. The `MULTIPLE` reason text is unchanged.
     `Refused.scanned` / `Scanned` are untouched, because #171 owns them.
5. **Parser: a nameless `CURRENCY` is now seen in every statement.**
   - The old check was `done.keep and node.text("CURSYM") is None` (base:1187). It only saw a
     `CURRENCY` inside the reader's kept tree, which is the first statement.
   - A new `_Open.named` flag (`statement_source.py:608`, `:628`) is set in `leaf()` from a
     `CURRENCY`'s first `CURSYM`, whether the element is kept or not
     (`statement_source.py:973-975`).
   - `_ended` misshapes on `not done.named` (`statement_source.py:1212`). A nameless `CURRENCY` in
     a later statement now makes the file `misshapen`.
6. **Docs.**
   - 0005 §5's scan sentence (`0005-beancount-ledger.md:614-632`) now says what
     `_View.contradicting` does: the nearest admitted balance on either side over covered days,
     earlier one first, one statement named. It includes the same-day short-circuit
     (`admission.py:720-721`) and says why comparing with the nearest one is enough. It also
     states the rule "holds against the final set; the reason is kept".
   - The pair-rule paragraph (`:653-658`) now says which pairs are held and named for a rejected
     statement. The all-or-none parenthetical (`:683-684`) now mentions the malformed bundle.
   - The threat model mirrors all three (`.oss-scanner/threat_model.md:274-281`, `:291-301`,
     `:313-315`), and the module docstrings were updated to match.

## Carry-forward from iteration 3, item by item

1. **C5: "a CLI run still started P1 on a malformed bundle [second statement's STMTTRN
   CURRENCY with CURRATE but no CURSYM]".**
   - Root cause: the parser only checked a `CURRENCY` inside the tree it keeps, which is the first
     statement (base:1187). The second statement's nameless `CURRENCY` never set `misshapen`, so
     v3's `malformed` was false.
   - Fixed by change 5 plus the `_attributed` check from change 4.
   - Test: case `several-statements-a-later-one-malformed` (`tests/test_balance_chain.py:792-794`).
     Its fixture is `base.file_of(base.jan(), jan_with(NAMELESS))`, i.e. a record's `CURRENCY`
     with `CURRATE` and no `CURSYM`, inside the second statement.

   **C5, second part: "another named the January 31 closing while the hold cited January 10".**
   - Root cause: v3 named the pair-rule statements found at judging, while it took the holds from a
     later pass, so the two could disagree.
   - Fixed by changes 1-3. The holds and the name now both come from the same end-of-call second
     judging.
   - Test: `test_a_pair_rule_rejection_names_only_what_the_call_ends_holding_it_against`
     (`tests/test_balance_chain.py:481-524`). Case `the-overlap-rule-first` reproduces exactly
     that: the hold is against OPENS (Jan 10), nothing is named, and
     `checksum(CLOSES) not in result.err`.
2. **T5: "assert the exact MULTIPLE refusal; cover malformed later statements and replay that
   stops before the pair rule; the test passed when the refusal was changed to NOT_OFX".**
   - `test_a_file_attributed_to_no_single_source_starts_no_periodless_chain` now asserts
     `second == reason` with the exact text (`tests/test_balance_chain.py:776-816`, assertion
     `:810`). It used to assert `second is not None`.
   - Mutation M8 below is precisely the reviewer's "change it to NOT_OFX" mutation, and it now
     goes red.
   - The replays that stop before the pair rule are the cases `the-same-date-comparison-first`
     and `the-overlap-rule-first`.
   - A negative control, `test_several_well_formed_statements_of_another_source_do_not_stop_a_periodless_chain`
     (`:825-831`), pins that a well-formed bundle (with a named `CURRENCY`) is still attributed
     to its source.
3. **"A DOES_NOT_RECONCILE rejection can name a statement it holds nothing against".** Fixed by
   change 3. The name now comes from the same second judging whose pairs are held, and is empty
   where that judging holds none. All three cases of the pair-rule test pin this through the CLI's
   stderr.
4. **(d): the 0005 sentence left out the same-day short-circuit.** Added: "Where an admitted
   balance is dated on the statement's own day, the same-date comparison above alone judges it,
   and neither side is compared." (`0005-beancount-ledger.md:621-623`). The sentence also covers
   the one-statement naming and why the nearest balance is enough (`:618-627`).

The deferred findings (`deferred-findings.json`) are for the human and were not acted on.

## Why this design, and what I ruled out

**The invariant.** A rejected file's holds must not depend on where it sorts in the call (brief
criterion (a)).

Two of the three comparisons are *nearest-neighbour* comparisons:
- `_View.contradicting` (`admission.py:710-728`), used by `_scan_covered`;
- the pair rule in `_chain`.

These are **not monotone in the admitted set**. Take a balance that is nearest at judging. A
statement admitted later in the same call can cover the days between, and the nearest covered
balance then becomes a different one:
- the test case `a-nearer-one-admitted-after-it`: at judging the nearest is LAST_DAYS, at the end
  it is FIRST_TEN;
- the pair rule judged before BRIDGE fails against CLOSES, but at the end it fails against BRIDGE.

A hold written at judging can therefore be one that the file would never raise if it were handed
over alone. The same-date comparison (`_scan`) compares with *every* balance of that day, so it is
monotone. A withdrawal is the only way an admitted statement disappears, and `Store.withdraw`
already deletes the holds that name it (`staging.py:1006-1010`).

**Deviation from the pinned design (for the human).** The brief pinned "end-of-call `_scan` +
`_scan_covered` for every finally rejected file, judge-time scans stay". I kept the judge-time
`_scan`, which decides `CONFLICTING`, and added both end-of-call passes. I **removed** the
judge-time `_scan_covered` and moved the pair-rule hold writes to the end of the call.

If I had kept them, the call would still record a stale nearest-neighbour hold. For
`a-nearer-one-admitted-after-it` that is `[R–LAST_DAYS, R–FIRST_TEN]` in one call against
`[R–FIRST_TEN]` in two calls. Mutation M2 shows that writing the pair holds at judging as well
turns 3 cases red. The brief's literal FIRST_TEN/NEXT_TEN example would pass either way, because
nothing is covered at judging. The general invariant it names would not.

**Rejected alternative: keep the judge-time writes and delete the stale holds at the end.**
- The schema cannot tell a hold this call wrote from one an earlier call wrote.
  `correction_holds` has `hold_id, kind, balance_checksums, ofx_identity, checksum, ts`
  (`staging.py:130-137`), and `Store.hold` is `INSERT OR IGNORE` by `hold_id`
  (`staging.py:1012-1028`).
- So "delete what is stale" also needs a "did this hold exist before the call" probe before every
  write.

Sketch of what it would take:
```
admission.py
  _scan_covered / _chain return the holds they wrote          ~ +6
  _judge / _retry thread a `written: dict[str, set]`          ~ +4
  probe "existed before" before each write                    ~ +6
  end-of-call: for stale in written - final: store.unhold(..) ~ +6
staging.py (security-relevant path)
  Store.unhold(kind, checksum, identity, pair)  DELETE by id  ~ +8
  Store.has_hold(hold_id)                                     ~ +8
```
That is about +38 lines, two new `Store` methods, and a write-then-delete inside the
transaction. The chosen change is −7 lines at judging (two `_scan_covered` calls, three hold
writes, two parameters) and +31 lines of code (`_scan_rejected` with its signature, plus
`_Reject.pairs`). It needs no new `Store` method and no deletes. It is the smaller change, and it
restores the invariant by removing the cause, the writes at judging, instead of cleaning up
after them.

**Parser: two options.**
- **P1, keep every `CURRENCY`'s leaves**, so the old `node.text` check works everywhere. Ruled
  out: a `CURRENCY` that is open while the parser drops a subtree (`_drop()`, e.g. under a
  `STMTRS` nested in a `CURRENCY`, which has no `_PLACE` entry) still gets no leaves. It would
  also decode every `CURRATE` for nothing.
- **P2, chosen: one boolean per open element**, set in `leaf()` from the first `CURSYM`,
  whatever is kept. +4 lines of code (`statement_source.py:608`, `:628`, `:973-975`) plus a
  one-line change in `_ended`.

What does *not* count as malformed:
- A nested statement: its only defect is "several statements".
- An invalid `BALAMT`: that is an admission-level `NOT_OFX`, and a single-statement file with one
  is still attributed.

**Observation for sign-off (pre-existing, harmless).** `Refused.malformed` is also true for a file
that holds a cash statement and an investment statement.
- The base profile places `CURDEF` only in cash statements and `DTASOF` only in balances
  (`statement_source.py:289-319`, `:296`, `:314`). An `INVSTMTRS`'s own `CURDEF`/`DTASOF` trip
  `_Open.admit` (`statement_source.py:640-645`).
- I confirmed this with a probe that spies on `_Parse.misshape`. Mutation M8 shows it too: the
  `with-an-investment-statement` case also turns red.
- It has no effect. The only reader of `malformed` is `_attributed`, and it checks `investment`
  first (`admission.py:396-400`).
- I stated it in the `Refused` docstring (`statement_source.py:472-474`) rather than add an
  unobservable `and not parse.invest` condition.

**The detail rule** (`admission.py:382-383`). 0005 now says "The rejection names their statements,
and none where there are none". A `DOES_NOT_RECONCILE` rejection can therefore print with no
parenthetical, for example `the-same-date-comparison-first` one-call: `rejected: <DOES_NOT_RECONCILE>`
with no statement. In that case a later rule (same-date, overlap) would reject the file now; the
reason still stays the one judging fixed.

**Edge argued unreachable.** A file rejected `MISSING`, then admitted on the retry, used to keep
the covered-scan holds written at its first judging (base:362). Now there are none. That cannot
matter:
- if its balance contradicted a covered neighbour N at first judging, the retry's pair rule sees
  the same covered pair (R, N), because admissions only add coverage, and rejects R as
  `DOES_NOT_RECONCILE`;
- so a file admitted on the retry never had such a hold.

**Cost.** Each *finally rejected* file that parses is judged a second time (reads only). That is
at most twice the judging cost, and only for rejected files. `_scan` keeps its bounded-reads
property per call.

**Reasons can still differ between one call and two calls.** In the one-call legs the reason stays
the one fixed at judging (e.g. `DOES_NOT_RECONCILE` where two calls would give `CONFLICTING`).
The brief keeps `_order`/`_retry`/`_all_or_none` admission decisions out of scope, and 0005 now
says "it keeps the reason it was rejected for". The tests pin this explicitly (`reason = alone`
against `DOES_NOT_RECONCILE`).

## Tests (`tests/test_balance_chain.py`)

**`test_the_holds_of_a_rejected_file_do_not_depend_on_where_it_sorts_in_the_call`** (`:420-463`)
covers criterion (a).
- Parametrised two-calls × one-call over four scenarios:
  - `admitted-after-it`: the brief's FIRST_TEN / R=EARLY_LINE / NEXT_TEN;
  - `a-nearer-one-admitted-after-it`;
  - `admitted-on-the-retry`;
  - `the-same-day-admitted-after-it`.
- Each asserts the reasons and `holds(world) == [conflict(rejected, rejected, against)]`, with R
  as the raiser.
- Premise asserted: `checksum(EARLY_LINE) < checksum(SAME_DAY)`.

**`test_a_pair_rule_rejection_names_only_what_the_call_ends_holding_it_against`** (`:481-524`)
covers carry-forward items 1-3.
- Parametrised the same way over `the-pair-rule`, `the-same-date-comparison-first` and
  `the-overlap-rule-first`.
- Asserts the recorded reason, the exact stderr line, that CLOSES is not named, and the one hold.
- Premise asserted: `checksum(UNRECONCILED) < checksum(ITS_DAY)`.

**`test_a_currency_a_statement_only_observes_covers_no_day_and_adds_no_line`** (`:602-638`)
covers criterion (c).
- A USD chain whose gap month (February) is covered only by a EUR statement with a USD line:
  - the later USD statement is `UNCOVERED`, and nothing is held;
  - the USD view over Jan 31 → Mar 31 is not covered, and its sum leaves out the observer's line
    (`total == -500`, March's line only);
  - a USD February carrying the line is then admitted, and both checks pass (500.00 − 7.00, then
    493.00 − 5.00).
- The sum over an uncovered day cannot be observed through the CLI: no check reads it, and the
  overlap rule and dedup give the observer's line and the carrier's line one key. So the test
  reads it through the private `_parts`/`_views` after end-to-end admissions. That is a read-only
  probe of staging; every admission in it goes through production.

**`test_a_file_attributed_to_no_single_source_starts_no_periodless_chain`** (`:776-816`) covers
criterion (b) and T5.
- New cases:
  - `several-statements-one-malformed`: the brief's `CURDEF` written twice in the first statement;
  - `several-statements-a-later-one-malformed`: the C5 bundle.
- Every case now asserts the exact reason. The existing inputs stay.

**`test_several_well_formed_statements_of_another_source_do_not_stop_a_periodless_chain`**
(`:825-831`) is the negative control: the file gives `[None, SEVERAL]`.

The brief's "stays green unchanged" items are byte-identical in the patched file:
- base `tests/test_balance_chain.py:353-385` (now `:355-387`, shifted by the two imports);
- `test_the_first_call_drops_the_holds_raised_only_against_what_it_discards` (`:747-761`).

## Refutation of my own test (forced)

**(a) Genuine red? Yes.**
- Ran `engine/scripts/run-verify.sh` on the final `patch.diff`, with `PDCA_BUNDLE=$PDCA_DO_OUTPUT`
  and `PDCA_DEPS_STAMP` set to a copy of the instance stamp. It reverts the production hunks and
  keeps the tests.
- Result: `PDCA-EVIDENCE: C4 PASS — red without the fix (9 of 74 failed), green with it`. The
  worktree was restored afterwards (`git diff == patch.diff` checked).

The 9 that fail without the fix:

| test | case | fails because |
|---|---|---|
| holds-do-not-depend | `admitted-after-it` one-call | base gives `[]` |
| holds-do-not-depend | `a-nearer-one-admitted-after-it` one-call | base gives `[R–LAST_DAYS]` |
| holds-do-not-depend | `admitted-on-the-retry` one-call | base gives `[]` |
| holds-do-not-depend | `the-same-day-admitted-after-it` one-call | base gives `[]` |
| pair-rule test | all 3 one-call cases | base names CLOSES and holds R–CLOSES |
| (b) | `several-statements-one-malformed` | P1 is admitted on base |
| (b) | `several-statements-a-later-one-malformed` | P1 is admitted on base |

The rest are green on base by design:
- the two-call legs, whose expected value *is* base's two-call outcome;
- the (c) test, which characterises existing behaviour as a regression guard;
- the negative control.

**Mutation check.** Each mutation was applied with a throwaway script, run with
`./engine/nox.sh test-3.14 -R -- tests/test_balance_chain.py`, and restored. Afterwards the
worktree was checked against `patch.diff`. M1-M7, M9 and M10 ran on the code before the final
docstring-only edits; M8 ran on the final code.

| mutation | red |
|---|---|
| M1: no end-of-call `_scan` | 2 (`the-same-day-admitted-after-it` one-call, `the-same-date-comparison-first` one-call) |
| M2: pair holds also written at judging | 3 (pair-rule one-call cases) |
| M3: an observed currency's lines summed | 1 (the (c) test) |
| M4: v3's detail behaviour | 2 (`the-same-date-comparison-first`, `the-overlap-rule-first` one-call) |
| M5: `_attributed` ignores `malformed` | 2 (both malformed (b) cases) |
| M6: `CURSYM` read only where kept (v3 parser) | 1 (`several-statements-a-later-one-malformed`) |
| M7: `malformed=True` always | 1 (negative control) |
| M8: a misshapen bundle refused as `NOT_OFX` (T5's mutation) | 3 (both malformed (b) cases and `with-an-investment-statement`) |
| M9: no end-of-call `_scan_covered` | 13 |
| M10: pair holds never recorded | 3, in *existing* tests (`recheck_that_fails`, `two_admitted_balances_whose_days`, `every_admitted_statement_whose_recheck_fails`) |

**(b) Production path? Yes.**
- Every test drives `World.admit` / `World.propose`, which run the real `autobook propose`
  command → `cli._admit` → `admission.admit_statements` → `_judge` / `_retry` / `_all_or_none` /
  `_scan_rejected`.
- That path uses the real SQLite staging store and synthetic OFX bytes through the real
  `read_statements` parser.
- The holds are read back from `correction_holds`, and the stderr is the CLI's own.
- Nothing is mocked. The only private access is the (c) test's read-only `_parts`/`_views` probe,
  explained above.

**(c) Fixture includes the fault? Yes.**
- The rejected file really sorts *before* the admission that changes its comparison, in the same
  call. This is checked by the checksum premises (two cases share a day) or by last-day ordering.
- The retry case really goes through `_retry`: GAPPED is `MISSING` first, then admitted after
  UNDATED.
- The malformed statement is really in the file's bytes: the second statement, a record's nameless
  `CURRENCY` (or a duplicated `CURDEF`). It is parsed by the production parser.
- The observer's USD line is really staged by the EUR statement.

## Gates and commit-readiness

All runs went through `./engine/nox.sh` (the project runner), with `PDCA_WORKTREE` pointing at the
worktree.

- `fmt lint types typos docs -R`: all pass on the final tree.
  - ruff format: 82 files already formatted.
  - mypy: 81 files.
  - docs: lint_docs OK; 179 links, 0 broken; adr_index has 0 problems.
  - Earlier, ruff format wanted one line joined; I applied `nox -s fmt -- --fix`.
- `test-3.14 -R` (full suite): 2941 passed, 15 deselected. After the final docstring-only edit, the
  three touched modules (`test_balance_chain`, `test_admission`, `test_ofx`) passed again: 736
  passed.
- `licences-3.14`: pass (14 distributions, 0 problems). It needed pypi access, and the patch
  changes no dependency. 3.11-3.13 were not re-run with network.
- Commit hooks (`.pre-commit-config.yaml`):
  - gitleaks (`gitleaks stdin --redact --ignore-gitleaks-allow`) over `patch.diff` and every
    touched file: no leaks.
  - forbid-machine-local-files: no changed path matches.
- T2: the threat model was updated alongside the security-relevant changes.
- The patch is a working-tree diff. Nothing is committed or pushed, and no PR was opened. The
  publisher's commit must carry a DCO `Signed-off-by`.
- No external dependency beyond the brief was needed, so there is no NEEDS-HUMAN item.
