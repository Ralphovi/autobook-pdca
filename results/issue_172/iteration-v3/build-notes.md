# Build notes — issue 172 (rejected-file scan order and attribution), iteration 3

Base: worktree HEAD `c6f8971` (origin/main 12f1bee plus the #171 fold, `pdca-integrate: issue_171`).
I re-resolved every location by symbol on that base. Line numbers below are in the patched tree.
The patch is `git diff -- .oss-scanner docs src tests`.

## Carry-forward from iteration 2, item by item

### 1. C5: pair-rule holds still depended on the call grouping (fixed)

**Cause.** `_chain` wrote its `DOES_NOT_RECONCILE` holds at judging, against the admitted set at
that moment: the failing neighbour pairs plus the failed rechecks with their anchors. The pair
rule names neighbours, so, like `_View.contradicting`, it is not monotone in the admitted set. In
one call, a file admitted *after* the rejected one can change which balance is the neighbour.
The judge-time hold then has a `hold_id` that the final set would never produce, and
`INSERT OR IGNORE` (`staging.py:1012-1026`) cannot absorb it. This is the same defect class as
iteration 1, reached through `_chain`.

**Fix: the same principle as iteration 2's covered scan. A non-monotone hold is never written
before the call's admissions are fixed.**
- `_chain` (`src/autobook/pipeline/admission.py:1222`) no longer writes holds. It raises
  `_Reject(DOES_NOT_RECONCILE, detail, pairs)` (`:1255`) with the failing pairs attached.
  `_Reject` gained a `pairs` field (`:166`). `_chain` lost its now-unused `store`/`statement`
  parameters, and its one caller was updated (`:821`).
- `_scan_rejected` (`:337`) runs after `_retry`/`_all_or_none` (`:227`). For each file the call
  finally rejects it now does three things against the final store:
  - the same-date `_scan` (`:365`);
  - `_scan_covered`;
  - a dry re-judgment: `_merged` plus `_statement` with a fresh `_Known()` and the end-of-call
    `conflict`. If that raises `_Reject` with pairs, those pairs are recorded as holds.

  `_statement` writes nothing now that `_chain` does not. Its store calls are all reads:
  `original_admitted`, `admitted`, `staged_lines`, `line_facts`. Only `_judge` calls
  `store.admit`/`store.recheck`.
- So the holds a rejected file records are by construction those of judging it against the
  final admitted set. That is what handing the same files over in successive calls produces
  (brief invariant (1)). If the re-judgment rejects the file earlier (a later admission makes the
  overlap fail, say) or would admit it, the pair rule records nothing, and the two-call path
  also records nothing for it.
- **Reason unchanged, detail aligned.** The reason stays the judge-time one: decisions are out
  of scope. Where the re-judgment still rejects for the same reason with pairs, the outcome's
  detail (the CLI's `(statement …)` naming, never persisted) now names the pairs actually held
  (`:377`). Without this, after the fix the CLI would say "(statement CLOSES)" while the only
  hold names BRIDGE, a new inconsistency the fix would otherwise introduce. If the re-judgment
  no longer reaches the pair rule, the judge-time detail stays. This is a small user-visible
  change beyond "holds"; it is flagged for sign-off below.

**Alternative rejected: keep the judge-time write and delete stale holds at the end.** That needs
a way to tell this call's judge-time pair holds apart from earlier calls' holds and from the
scan's. All of them share `kind='balance_conflict'` and the raiser `checksum` (schema
`staging.py:130-137`). So it needs either a schema column or an in-memory set of the hold_ids
written, threaded through `_judge`/`_retry`/`_chain`, plus a new `Store` delete method. That is
roughly +20–25 lines and a write-then-delete inside one transaction. The chosen fix is a net
change of +3 lines in `_chain`/`_Reject` plus 9 in `_scan_rejected`, and it never writes a wrong
hold.

**Cost (T3).** One extra `_statement` per finally rejected file that parses. That is the same
work `_judge` already did for it, so the cost is at most twice the judge cost for rejected files.
Files rejected because they do not parse skip it (`group.refused`).

### 2. T5: the observed-only case did not check the USD sum independently of coverage (fixed)

Through the CLI alone this cannot be observed. Any USD-covered day an observer shares with a USD
carrier makes the overlap rule (`_matched`, `others <= ours`) require the carrier to hold the line,
and `_dedup` gives it the same key, so the view counts it once either way. The adversary and I
both established this.

The test (`tests/test_balance_chain.py:567`) now also reads the **real store the end-to-end
test built**: `staging.open_current`, read-only, writes nothing. It runs it through the
**production** `admission._parts` and `admission._views`, then asserts:
- `not view.covered(Jan 31, Mar 31)`, so the gap really is there;
- `view.total(Jan 31, Mar 31) == -500`: March's line only, without the EUR statement's USD −7.00.

`total` does not consult coverage, so this is exactly the reviewer's "independently of coverage".
The imports are inside the function, which keeps the module's "nothing of Autobook at module
scope" rule (`# noqa: PLC0415`).

Mutation check: changing `_View.__init__`'s line comprehension from `carrying` to `parts` fails
this test and nothing else.

### 3. Prose claimed more than the code did (fixed)

Now that the pair rule's holds are final-set too, the docstrings make the full claim, and it is
true:
- the `_scan_rejected` docstring (`:337`);
- the module docstring (lines 14-17);
- `_chain`'s docstring.

0005 changes:
- The scan sentence (`docs/design/proposals/draft/0005-beancount-ledger.md:613-631`) now says
  "and so are the pair rule's".
- The pair-rule paragraph (`:650-655`) states it outright: the pairs held for a rejected
  statement are those its judging finds against the final admitted set, none where an earlier
  rule would then reject it, and the rejection names them.

The threat model (`.oss-scanner/threat_model.md:273-276`, `:294-301`) mirrors this, and I
re-wrapped one over-long line there.

### 4. The same-date half had no test (fixed)

There is a new parametrize case, `the-same-day-admitted-after-it`, in
`test_the_holds_of_a_rejected_file_do_not_depend_on_where_it_sorts_in_the_call` (`:458`).
- Setup: `FIRST_TEN` is admitted, then `EARLY_LINE` and `SAME_DAY` (`:415`, Feb 11–15 at 95.00).
- Sort order: `SAME_DAY`'s checksum sorts after `EARLY_LINE`'s. I checked this with the builder
  before writing the test; the default `line()` memo already does it.
- Expected: `[conflict(EARLY_LINE, EARLY_LINE, SAME_DAY)]` in both groupings.
- Mutation check: replacing the end-pass `conflict = _scan(...)` with `conflict = False` fails
  exactly this case.

## Tests (`tests/test_balance_chain.py`)

**(a)** `test_the_holds_of_a_rejected_file_do_not_depend_on_where_it_sorts_in_the_call` (`:458`)
runs five scenarios × {two-calls, one-call}. It now has a `reason` column. Each scenario asserts
the **whole** hold list: count, order, and raiser (the rejected file).
- `admitted-after-it`: the brief's case. R=`EARLY_LINE` against `FIRST_TEN`. That expected value
  is what the two-call order gives; it is green on the base in the two-call leg.
- `a-nearer-one-admitted-after-it`: iteration 1's refutation.
- `admitted-on-the-retry`: a file admitted only on `_retry` is in the final set.
- `the-same-day-admitted-after-it`: new, carry-forward item 4.
- `a-pair-completed-after-it`: new, carry-forward item 1. These are the adversary's B/Y/A/R/X,
  named `CLOSES`/`UNSTATED`/`OPENS`/`UNRECONCILED`/`BRIDGE` (`:420-424`). The reason is
  `DOES_NOT_RECONCILE` and the holds are `[conflict(R, R, BRIDGE)]` both ways. On the base the
  one-call holds are `[R–CLOSES]`; with iteration 2 they are `[R–CLOSES, R–BRIDGE]`.

**Detail.** `test_a_pair_rule_rejection_names_what_it_is_held_against_once_the_call_is_done`
(`:480`) is the one-call CLI run. Its stderr names `BRIDGE` and the hold list is
`[R–BRIDGE]`.

**Withdrawn-file pin.** `test_the_first_call_drops_the_holds_raised_only_against_what_it_discards`
(`:712`) is unchanged and green.

**(b)** The `several-statements-one-malformed` case (`:748`) is unchanged from iteration 2.

**(c)** `test_a_currency_a_statement_only_observes_covers_no_day_and_adds_no_line` (`:567`)
is extended as in item 2. It is green in both legs, a regression test only, as the brief
says.

**(d)** This is the doc check, made by reading 0005:613-631 against `_View.contradicting`
(`admission.py:700`). No gate checks it.

## Refutation answers

- **(a) Genuine red? Yes.** I ran `engine/scripts/run-verify.sh` with `PDCA_BUNDLE` set to my
  output directory, `PDCA_DEPS_STAMP` set to a `$TMPDIR` copy of the venv's stamp (the instance
  root is read-only to me) and `PDCA_WORKTREE` set to the worktree. It reverts the production
  hunks. Result: `PDCA-EVIDENCE: C4 PASS — red without the fix (7 of 69 failed), green with it`.
  - The red: all 5 one-call cases of (a), the detail test, and the (b) malformed case.
  - I also ran targeted mutations on the fixed tree, each of which fails exactly one test:
    - M1, no end-pass same-date `_scan`: fails `the-same-day…-one-call`.
    - M2, pair holds written at judging as well (iteration 2's behaviour): fails
      `a-pair-completed…-one-call`.
    - M3, observers' lines summed: fails the (c) test.
- **(b) Production path? Yes.** Every case goes through `World.propose` → `autobook propose` →
  `admit_statements` → `_judge` / `_retry` / `_all_or_none` / `_scan_rejected` → `_statement` /
  `_chain`, with a real temporary SQLite store and real OFX bytes from the synthetic builder. The
  extra (c) assertion reads that same real store through production `_parts`/`_View`. Nothing is
  mocked or re-implemented.
- **(c) Fixture includes the fault? Yes.** In each (a) scenario, the rejected file and the
  admission that changes the final set are in the **same** call, with the rejected file sorting
  first. That covers `NEXT_TEN`, `MIDDLE`, `GAPPED`+`UNDATED`, `SAME_DAY` and `BRIDGE`. The
  pair-rule fixture is the adversary's exact case. In (c) the observer's USD line is really
  staged.

## Gates run (in the worktree)

- `nox -R -s fmt lint types typos docs`: all green.
- `nox -R -s test-3.14`: 2936 passed, 15 deselected.
- `tests/test_balance_chain.py` + `tests/test_admission.py`: 375 passed.
- Pre-commit:
  - `pre-commit run` could not fetch the gitleaks hook repo (sandbox proxy, read-only
    credential store). I ran the installed `gitleaks detect --no-git` on `patch.diff`
    instead: no leaks.
  - `forbid-machine-local-files` matches no path in the patch.

## For sign-off

- This is a change to statement admission (holds, attribution). It is a §6 item by design.
- **Deviations from the brief's pinned design, for the human's OK:**
  - The brief said "the judge-time scans stay". The judge-time same-date `_scan` stays, since its
    result decides `CONFLICTING`. But iteration 2 already removed the judge-time `_scan_covered`,
    and this iteration also moves `_chain`'s pair-rule hold writing to the end of the call. Both
    are non-monotone, and Check refuted keeping them twice over. The pair rule's **decision**
    (`DOES_NOT_RECONCILE`) is still made at judging, unchanged.
  - The `DOES_NOT_RECONCILE` **detail** (CLI text only) now names the pairs held at the end, where
    the end re-judgment still rejects for that reason with pairs. Otherwise it would contradict
    the hold.
- **Left as is:** a file whose judge-time reason differs from what judging against the final set
  would give keeps its reason. Decisions are out of scope per the brief. Its holds are those of
  the final-set judgment.
