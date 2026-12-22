# Adversarial review: issue 172, rejected-file scan order and attribution (iteration 4)

**Bottom line:** I tried to refute the fix on the evidence, the order-independence claim, attribution, the parser change and the doc wording. I could not. There are **no NEEDS-HUMAN findings**. Two non-blocking notes are at the end.

## Evidence (re-run, not taken on trust)

- **Red→green reproduced on the production path.** I set up a local venv in my scratch directory (beancount 3.2.3, pytest) and ran the tests against a copy of `$PDCA_TARGET`.
  - `tests/test_balance_chain.py` plus `tests/test_admission.py`: **380 passed** with the patch.
  - `gate-logs/C4-verify.log`: 9 of 74 fail with the production hunks reverted. They are exactly the new one-call cases for (a), the pair-rule naming cases, and the two malformed-bundle cases for (b).
  - The tests go through `World.propose` (the CLI path). They are not a copy of the production logic, and each asserts the whole hold list (`holds(world) == [conflict(...)]`). An extra or missing hold would fail them.
- **Independent property probe (mine, not the builder's).** I wrote a scratch test that makes 400 random cases. Each admits a random "before" set, hands a random set of 2–5 files in **one call**, then replays them in a fresh world as "the files that call admitted" followed by "the files it rejected". It compares the full hold sets.
  - Pool: the bundle's fixtures (`FIRST_TEN`, `NEXT_TEN`, `EARLY_LINE`, `LAST_DAYS`, `MIDDLE`, `GAPPED`/`UNDATED`, `SAME_DAY`, `OPENS`/`UNSTATED`/`CLOSES`/`UNRECONCILED`, `BRIDGE`, `ITS_DAY`, `SPANNING`, `JAN`/`FEB`/`MAR`), plus contradicting variants, periodless `P1`/`P2`/`P3` and their bad twins, and well-formed, malformed and mixed-source multi-statement files.
  - On the **pre-fix** code it fails 15 of 400 (and 12 of 400 with a second seed), so it does detect the defect.
  - On the **patched** code it fails **0 of 400** for both seeds, with about 195 cases per seed that record holds. Every replay admitted and rejected the same files as the one call, so nothing was skipped.
  - That covers retry, `_all_or_none` withdrawal, same-date and covered-day comparisons, and the pair rule. I could not find a call grouping in which the holds depend on where a file sorts.

## Attempts to break the fix (none landed)

- **Re-judging could write or change state.** `_scan_rejected` (`src/autobook/pipeline/admission.py:337-383`) re-runs `_statement` (`:776-845`). I checked every `store.` call in the module. The only writes are `hold`, `withdraw`, `admit`, `recheck` and `reject`, at `:332`, `:381`, `:429-431`, `:475`, `:523` and `:589`. None of them is reachable from `_statement`, `_chain` (`:1233-1275`, where the `store` parameter is gone) or `_dedup`. So the claim that it "only reads staging" holds, and re-judging cannot change which files are admitted.
- **Stale judge-time holds (the iteration 1–3 failure mode).** The judge-time `_scan_covered` is gone from `_judge` (`:416-432`) and from `_all_or_none` (`:331-334`). Pair holds are no longer written inside `_chain` (`:1262-1266`). The only scan left at judge time is the same-date `_scan` (`:417`). It compares with every balance of the day, so it cannot go stale. A hold against a statement withdrawn later is deleted by `Store.withdraw`.
- **Pairs recorded under a non-pair-rule reason.** `pairs` is non-empty only when the re-judge reaches `_chain`'s `DOES_NOT_RECONCILE` (`:1266`). Every other judge-time reason (an overlap, the same-date conflict, a line before the period, a missing statement after the retry) still applies against the final admitted set, so the re-judge stops at the same rule. The only exception is a periodless file `_all_or_none` withdraws, and those have no pair rule.
- **The `malformed` flag.** I ran `statement_source.py` before and after the patch on 12 kinds of malformation, each placed in the first and in the second statement of a two-statement file. Examples: a repeated `CURDEF`, a repeated `TRNAMT`, a lower-case tag, a misplaced `DTASOF`, a repeated `BANKACCTFROM`, a `STMTTRN` outside its list, a nameless `CURRENCY` in a balance, an empty `AVAILBAL`, and a nameless `ORIGCURRENCY`. In every case `malformed=True` exactly when the same statement alone fails to parse. The refusal reason stays "holds more than one statement" (`statement_source.py:1648`).
- **The `_ended` change widening single-file refusals** (`statement_source.py:1212`, previously guarded by `done.keep`). I checked single-statement files with a nameless `CURRENCY` in a record, a balance, an unknown aggregate, `STMTTRNRS` and `SONRS`. Each is refused "does not parse as OFX" both before and after the patch, so this is no regression.
- **Criterion (d).** `0005-beancount-ledger.md:614-627` says: earlier first, the later one only if the earlier days are not covered, a same-day short-circuit, and one statement named. That matches `_View.contradicting` (`admission.py:710-728`) line for line. The argument for why the nearest balance suffices is also sound: the balances add up along covered days, and the pair rule keeps the admitted balances consistent with one another.

## Non-blocking notes (not NEEDS-HUMAN)

- **A kept reason can be one the final admitted set would not give.** `admission.py:382-383` keeps `DOES_NOT_RECONCILE` and drops its detail when the re-judge finds no failing pairs. In `tests/test_balance_chain.py`'s `the-same-date-comparison-first` one-call case, the file is reported "does not reconcile with an admitted statement", names no statement and has no pair hold. Handed in a later call it would be `CONFLICTING`. The brief pins this ("the reason given at judging stays"; which files are admitted must not change), and the holds do match, so I am not filing it. It is a candidate for a follow-up issue if the maintainer wants the reason to follow the final admitted set too.
- **Test (c) reaches into private helpers.** `tests/test_balance_chain.py:617-629` imports `admission._parts` and `_views` to read the USD sum. These are the production functions `_chain` uses, so this is not a parallel copy, but a refactor will break the test. It is a style point, not a defect.

Attempted to refute: the red→green evidence, order-independence across retry, withdrawal and the pair rule (400 random groupings per seed, two seeds), state leaking from the re-judge, pairs recorded under the wrong reason, the malformed flag's coverage, single-file parser regressions, and the doc–code agreement in (d). **Could not.**

<!-- pdca:leaf-complete -->
