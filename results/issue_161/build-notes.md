# Build notes — issue 161, balance-chain-full (iteration 3)

Base: `d3eb5ff` (main plus #160's accepted patch, the wave fold). Lines marked "now:" refer to
the patched worktree. Nothing was committed or pushed, and no PR was opened.

This iteration keeps iteration 2's patch (`iteration-v2/patch.diff`, applied unchanged as
the starting point). It fixes the two findings the round-2 auto-iterate carried forward: one
production defect and one test gap.

## Iteration 3: what changed against iteration 2

### 1. C5: a failing recheck that is not a neighbouring pair lost its identity (fixed)

**Cause.** When the newcomer's own check passed, `_chain` evaluated only
`_View.disagreeing()`. That method compares *neighbouring* stated balances (now:
`admission.py:604-613`). A recheck's pair is (its anchor, itself). It need not be a
neighbouring pair, because a balance dated after its statement's period sits between the
two in `stated` but is no anchor (`_anchors`, now `:580`). In the reviewer's probe:
- statements: April 945.00 with −5.00, a balance-free 11–31 March, 1–10 March stating 950.00
  as of 20 March, January 985.00, then a February filler with −20.00;
- the failing neighbouring pair is (January, early March);
- (early March, April) agrees: 950 − 5 = 945;
- April's recheck, anchored on January, fails: 985 − 20 − 5 = 960 ≠ 945. The source was
  held, but neither the stderr report nor the hold named April. This went against 0005:555
  ("this statement is rejected …, naming it") and the rule that every recheck is evaluated
  (0005:545-551).

**Fix.** Now `admission.py:1001-1018`. Once any pair fails, every admitted statement is
rechecked against the same tentative views. Each recheck that fails adds its pair,
`(anchor, statement)`, to the failing set:
- The set is a dict keyed by checksum pairs. It dedups a pair that is both a neighbouring
  pair and a recheck pair, and it keeps insertion order deterministic.
- Each pair gets one `balance_conflict` hold.
- The report names every checksum except the newcomer's.

New helper `_anchor_of` (now `:666-672`). It recovers the anchor of a check that ran to its
sum. It reuses `_View.anchor`, the same lookup `_check` uses (now `:654`), so the hold names
exactly the anchor the recheck used.

The production change is +18 / −4 lines in `admission.py`. The success path is unchanged:
the rechecks after it (now `:1019-1025`) and the `assert` there stand. When no pair fails,
no recheck can fail, because agreement telescopes.

**Alternative ruled out:**
- **Scan every pair of stated balances, not only neighbours** (O(n²)). That would also name
  pairs no recheck uses, for example (January, April) when April's own anchor was something
  else. It is still not the set 0005:555 names, which is the statements whose recheck fails.
  The fix computes exactly that set.

**Docs.** In ch.5 *As built* (now `05-building-block-view.md:468-472`), the pair-rule bullet
now says that every failing neighbouring pair and every admitted statement whose recheck
fails is named, each with its own hold.

**Test.** `tests/test_balance_chain.py:295-319`,
`test_every_admitted_statement_whose_recheck_fails_is_named`. This is the reviewer's probe
as written. It asserts:
- the filler is rejected `DOES_NOT_RECONCILE` with exit 7, and nothing is staged;
- stderr contains the January, early-March **and April** checksums;
- the holds are exactly {(January, early March), (January, April)};
- April's record is still `uncovered_day`.

### 2. The one-day boundary of coverage runs (test added)

`tests/test_balance_chain.py:146-153`, `test_a_single_uncovered_day_leaves_the_check_not_possible`.
This is the reviewer's case:
- admit FEB, then January 1–30 at 985.00 with −15.00;
- 31 January is uncovered;
- expected: January is `no_predecessor`, FEB is `uncovered_day`, and there are no holds.

The production code was already correct, so this test pins it and is not part of the red
leg of this iteration's fix. It is still red on the base, because child 1 rejects January
with "earlier than an admitted statement".

### Mutation evidence

I ran the project's runner (`engine/nox.sh test-3.14 -- tests/test_balance_chain.py
tests/test_admission.py`) with one mutant at a time, and restored each mutant afterwards. I
confirmed the restore with `git diff` against `patch.diff`, which was byte-identical.

| Mutant | Result |
|---|---|
| failing-recheck loop disabled (`if _check(...) is None` → `if False`, now `:1011`) | 1 failed (`test_every_admitted_statement_whose_recheck_fails_is_named`), 360 passed |
| `first <= runs[-1][1] + 1` → `+ 2` (now `:555`) | 1 failed (`test_a_single_uncovered_day…`, got `passed`/98500), 360 passed |

Iteration 2's four mutants are killed by tests this iteration leaves unchanged. See the table
below.

## Refuting the test (iteration 3)

**(a) Genuine red?** Yes.
- `PDCA_BUNDLE=… PDCA_WORKTREE=… engine/scripts/run-verify.sh` on the final patch reported
  `PDCA-EVIDENCE: C4 PASS — red without the fix (51 of 361 failed), green with it`.
- There are 51 red tests, up from 49: both new tests are red on the base, and both fail as
  assertions, not on import.
- The new recheck-naming test is also red with only this iteration's fix reverted (the first
  mutant above). That is the red leg for the carried-forward C5.

**(b) Production path?** Yes.
- Both tests drive `autobook.cli.main(["propose", …])` with the real parser, a real
  `.beancount` ledger and the real SQLite store.
- The holds are read back from `correction_holds`. Nothing of Autobook is mocked.

**(c) Fixture includes the fault?** Yes.
- The after-period balance (early March, dated 20 March) sits between January and April, so
  April's failing pair is not a neighbouring pair. That is the condition that hid it.
- The single uncovered day (31 January) is in the fixture.

## Verification run (iteration 3)

- `engine/nox.sh gate` on the worktree is green: fmt (ruff format), lint, types (mypy),
  licences, typos and docs pass, and test-3.14 ran 1452 passed, 1 skipped, 15 deselected.
- After the ch.5 edit I re-ran `docs`, `typos` and `fmt`, and all three were green.
- `gitleaks stdin` over the diff found no leaks.
- No external dependency was missing.

## Still for you to decide at sign-off

- Everything in iteration 2's list below still stands.
- The reviewer's *fitness-to-purpose* item ("one witness" for a **rejected file's** scan,
  `_View.contradicting`, now `:615-633`) is unchanged. It is among the deferred findings
  that need your judgment, and it was not carried forward as build work.
- Your choice there is between the nearest witness and every witness in the covered run.
  Every-witness would be about 6 lines: return a list from `contradicting`, and loop in
  `_scan_covered`. While the admitted balances agree among themselves, a newcomer that
  disagrees with one balance in a covered run disagrees with all of them, so that choice adds
  holds without adding information. I left it as built.

---

# Iteration 2 notes (carried, still current except where iteration 3 says otherwise)

Base: `d3eb5ff` (main plus #160's accepted patch, the wave fold). "base:" lines refer to it,
"now:" lines to the patched worktree. Nothing was committed or pushed, and no PR was opened.

This iteration keeps iteration 1's patch (`iteration-v1/patch.diff`) and fixes the four
findings the auto-iterate carried forward: one production defect and three gaps in the tests.
The rejected approach was not re-submitted: the attribution rule changed, and each test gap
now has a test that the named mutant breaks.

## Iteration 2 — what changed against iteration 1

### 1. C5: a cash statement beside an investment statement started a periodless chain (fixed)

**Cause.** The parser scans an `INVSTMTRS` but adds no `Scanned` entry for it. The `_drop()`
at base `statement_source.py:895-897` drops it, and only cash statements append to
`entries`. So a `MULTIPLE` refusal of "configured cash statement + investment statement"
carried exactly one identity. `_attributed` (now `admission.py:303`) then attributed the
file to the cash source alone. In a call that also starts a periodless chain, the
periodless files were admitted and staged lines, which breaks 0005:631-635 ("a call holding
a file that is rejected without being attributed to exactly one source … starts no
periodless chain").

**Fix (removes the cause, does not guard the symptom).** `Refused` now says whether the file
also held an investment statement:
- `statement_source.py:452-463`: a keyword-only `investment: bool = False`.
- `statement_source.py:1443`: `raise Refused(MULTIPLE, scanned, investment=parse.invest > 0)`.
- `admission.py:310`: a `MULTIPLE` refusal is attributed only `and not
  group.refused.investment`. Docstring at `:304-307`.

The patch is 7 lines added and 3 removed in `statement_source.py`, plus 2 in `admission.py`.

**Scope note for sign-off.** The brief's Scope does not name `statement_source.py`. I touched
it because admission cannot see the investment statement any other way:
- `Refused` carries only `reason` and `scanned`.
- `scanned` dedups entries, so counting them does not recover the number of statements either.

Alternatives I ruled out, with their cost:
- **Treat every `MULTIPLE` refusal as unattributable.** One line in `admission.py`: drop the
  `elif` branch. But it contradicts 0005:633. A file of two statements of *one* source is
  attributed to that source, and the reviewer's own control probe relied on that ("the
  two-cash-statements control remained correctly attributable"). With this change, such a
  file would block every periodless chain that starts in the call.
- **Sniff the bytes for `INVSTMTRS` in admission.** Admission would re-parse text outside the
  parser, and the check would be wrong for case and SGML variants. Rejected.
- **Give the investment statement a `Scanned(None, …)` entry.** That changes what the hold
  scan sees for every investment file (base `statement_source.py:1126-1146`), which reaches
  well beyond this fix. Rejected.

**Test.** `tests/test_balance_chain.py:552-567` adds the parametrised case
`with-an-investment-statement`: `file_of(jan(), investment_statement())` next to P1. It asserts:
- P1 is rejected `MISSING`;
- the stray file is rejected;
- **no `statement_lines` row exists** (the reviewer asked for both the refusal and zero staged
  lines).

### 2. Per-currency coverage was not pinned (test added)

`tests/test_balance_chain.py:403-411`, `test_a_day_covered_in_another_currency_is_not_covered_in_this_one`.
This is the adversary's exact case:
- statements: EUR Jan 100.00, USD Feb 500.00 (no lines), EUR Mar 95.00 with −5.00;
- admitted in the order Mar, Feb, Jan;
- expected: EUR Mar is `UNCOVERED`, USD Feb is `NO_PREDECESSOR`, and there are no holds.

### 3. Lines in another currency were not shown to stay out of a currency's sum (test added)

`tests/test_balance_chain.py:414-420`, `test_a_line_in_another_currency_is_not_in_this_currencys_sum`:
- EUR Jan 100.00 is admitted.
- EUR Feb 90.00 has a −10.00 EUR line and a −7.00 USD line (`Txn(currency="USD")`).
- EUR Feb is admitted `passed(e1, 10000)`.

This one passes on the base too, because child 1 already excluded other-currency lines. It is
a regression pin for the `_View` sum (now `admission.py:559-564`), not a red-leg test.

### 4. The misleading comment (replaced by a real test)

I removed the comment at iteration-1 `tests/test_balance_chain.py:181`. Its assertion stays,
now `:181`. The adversary's case is added as
`test_a_balance_dated_after_its_period_anchors_no_later_check` (`:184-197`): Z (Feb 21–28,
no balance), JAN, X (Feb 1–10, −5.00, 980.00 dated Feb 20), M (Mar 1–31, −1.00), admitted
in that order. Expected: X and M are `UNCOVERED`, and there are no holds.

**One change from the adversary's sketch:** M closes at **979.00**, not 977.00. With 977.00,
the X(Feb 20)–M(Mar 31) pair would cover Feb 21–Mar 31 with a −1.00 sum (980 − 1 = 979 ≠ 977),
and the pair rule would reject M. The mutant could then not be told apart by M's record. At
979.00 the pair agrees, so the only difference is the anchor. On the patch, X's Feb 20
balance is no anchor and M runs from January across the uncovered Feb 11–20 (`UNCOVERED`).
The mutant anchors on X (`passed`, opening 98000).

### Mutation evidence (each carry-forward mutant, now killed)

I ran `tests/test_balance_chain.py` and `tests/test_admission.py` on the patched tree with one
mutant applied at a time. Each mutant was restored afterwards.

| Mutant | Result |
|---|---|
| `_attributed`: drop `and not group.refused.investment` | 1 failed (`[with-an-investment-statement]`), 358 passed |
| `_View._runs` from every part instead of `carrying` | 1 failed (`…another_currency_is_not_covered…`, got `passed`/10000), 358 passed |
| `if in_currency == currency` → `if True` | 1 failed (`…another_currency_is_not_in_this_currencys_sum`), 358 passed |
| `_anchors = list(self.stated)` | 1 failed (`…anchors_no_later_check`, got `passed`/98000), 358 passed |

## Still for you to decide at sign-off (carried from iteration 1, unchanged)

1. **A refused run records no holds.** 0005 §9.3 says a `propose` refused with exit 3 still
   records the source holds it would raise. The brief says "nothing written to staging", and I
   built that (now: `cli.py:310-312`, `admission.py:241-252`; the transaction rolls back).
   So a cash correction handed over in a refused run is not held until it is handed over
   again. ch.5, 0005 *Open questions* and the threat model say so and point to #46.
2. **A periodless currency change is not refused with exit 3.** I reject the file instead
   ("currency differs from the periodless chain's", exit 7, in `_periodless_link`, now
   `admission.py:1026`). The exit-3 version would be about 5 lines in `_same_modes`.
3. **A periodless source configured with two currencies** is rejected per file at admission.
   A configuration error (exit 2) would be about 3 lines in `config.py`, which is out of the
   brief's scope.
4. **Criterion 5 named too few child-1 cases. The PR body must list all three:**
   - `balance-after-period-end` (base `test_admission.py:904-909`): removed, because it is now
     admitted as `uncovered_day` (criterion 1, later as-of). Check flagged this too; it is in
     `deferred-findings.json`.
   - `earlier-than-admitted` (base `:947-952`): removed, because it is now admitted.
   - `periodless` (base `:953-957`): renamed `periodless-with-a-printed-period`. Its reason is
     now "periodless statement dates not as the profile writes them".

   No other child-1 assertion changed. Child 1 had no "no retry" assertion.
5. **I edited 0005 *Open questions*** (base `:3694-3705`), which is outside the brief's doc
   list. Child 1's split-boundary text there would now be false.
6. **New reason strings that 0005 does not spell out:** the three periodless shape and
   currency ones, plus the one in item 2.
7. **"Naming it"** (0005 §5, *Out of order*): the other statement's checksum is in the stderr
   report and in the hold's `balance_checksums`. The stored reason stays fixed text.
8. **New this iteration:** `statement_source.py` is touched outside the brief's scope list.
   See §1 above for why.

## What changed and why (iteration 1's design, still current)

`src/autobook/pipeline/admission.py`
- **Split boundary removed:** base `:79,84,88` (reasons), `:372-373` (periodless), `:382-384`
  (earlier), `:576-579` (balance after period end), `:460-474`, `:627-692`.
- **`_period` (now `:869`):** the covered cutoff is `min(DTASOF, DTEND)`.
- **`_missing` (now `:940`):** only a gap after the latest *earlier* covered day rejects.
- **`_Part`, `_View`, `_check` (now `:505-670`):** one representation for admitted statements
  and the newcomer.
  - Only statements carrying the currency give days or lines (0005:598-600).
  - The observed-only case is checked by reading only, as the brief allows.
- **`_chain` (now `:957`):** the own check first, then neighbouring pairs, then rechecks. The
  `assert` at `:1003` cannot fire, because agreement telescopes.
- **`_scan_covered` (now `:461`):** runs for every rejected file, refused ones included.
- **`_periodless_shape`, `_periodless_link`:** now `:1009`, `:1026`.
- **`_retry`, `_all_or_none`, `_attributed`:** now `:255`, `:274`, `:303`.
- **`_same_modes`:** now `:241`.

`src/autobook/staging.py`
- The columns already existed. It writes `coverage_start` and `periodless` from the row.
- New methods: `staged_lines` (`:306`), `periodless_modes` (`:325`), `recheck` (`:455`),
  `withdraw` (`:465`).

`src/autobook/cli.py`
- Exit 3 for the changed periodless setting (`_EXIT_GATE` at `:55`, raised at `:310-312`).

Docs: ch.5 "As built", the threat model, 0005 as above. The wording "attributed to no single
source" (ch.5 `:483`, threat model `:277`) already covers a file with an investment
statement, so I did not change the docs this iteration.

## Limits worth knowing

- **The retry cannot admit under D1.** Whatever supplies a retried file's gap also overlaps
  it, so the retry only changes the recorded reason until #31.
- **Each admission loads the source's admitted rows and lines.** That is linear per file. I
  did not benchmark it.

## Refuting the test

**(a) Genuine red?** Yes.
- The runner: `PDCA_BUNDLE=… PDCA_WORKTREE=… engine/scripts/run-verify.sh` reported
  `PDCA-EVIDENCE: C4 PASS — red without the fix (49 of 359 failed), green with it`.
- The red failures are assertion failures (split-boundary reasons, e.g. "periodless sources
  not supported yet"), not import or collection errors.
- The new investment case is among the 49.
- The other-currency-sum case passes on the base, as noted in §3; it is a regression pin.
- Each carry-forward mutant is now red (table above).

**(b) Production path?** Yes.
- Every case goes through `autobook.cli.main(["propose", …])` with the real parser, a real
  `.beancount` ledger and the real SQLite store. Rows are read back with `sqlite3`.
- Nothing of Autobook is mocked.
- The investment case uses the real parser's `MULTIPLE` refusal path on a real file that
  holds `STMTRS` + `INVSTMTRS`.

**(c) Fixture includes the fault?** Yes.
- The mixed cash/investment file is handed over in the same call as the periodless P1.
- The USD-only February sits between the EUR months.
- The −7.00 USD line sits inside the EUR statement.
- The after-period balance (X, dated Feb 20) is the only possible anchor besides January.

## Verification run

- `engine/nox.sh gate` on the worktree: everything green.
  - fmt (ruff format), lint (ruff), types (mypy), licences, typos and docs passed.
  - test-3.14: 1450 passed, 1 skipped (no gnucash), 15 deselected.
- The target's secret guard: `gitleaks stdin` over the diff found no leaks.
- No external dependency was missing.
