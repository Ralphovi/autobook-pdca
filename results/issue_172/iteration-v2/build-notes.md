# Build notes — issue 172 (rejected-file scan order and attribution), iteration 2

Base: worktree HEAD `c6f8971` (origin/main 12f1bee + the #171 fold, `pdca-integrate: issue_171`).
Every location was re-resolved by symbol on that base. Line numbers below are in the patched
tree.

## The carry-forward, and what changed because of it

Iteration 1 kept the judge-time covered-days scan (`_scan_covered`, called from `_judge`'s
rejection path) and *added* an end-of-call pass. Check refuted it. `_View.contradicting`
(`src/autobook/pipeline/admission.py:670`) names only the **nearest** covered balance, so the
judge-time scan can name a balance that is no longer the nearest once a file admitted later in
the call covers the gap. That hold has a different `hold_id` (`staging.py:1012-1026`, keyed on
the balance pair), so `INSERT OR IGNORE` does not absorb it. It stayed behind as a stale extra
hold.

**Root cause:** for a rejected file, the covered-days comparison is not monotone in the
admitted set (the nearest balance changes as coverage grows). Running it before the admitted
set is final therefore *writes* holds that the final set would not raise. Adding more scans
afterwards cannot remove them.

**Fix (removes the cause, does not patch the symptom):** the covered-days comparison for a
rejected file now runs **only** at the end of the call:
- `_judge` no longer calls `_scan_covered` on its rejection path (the removed line was before
  `detail = …` in `_judge`, `admission.py:388` pre-patch).
- `_all_or_none` no longer calls `_scan_covered` on a file it withdraws (removed at
  `admission.py:324` pre-patch).
- New `_scan_rejected` (`admission.py:329-347`), called from `admit_statements` right after
  `_retry` and `_all_or_none` (`admission.py:219`). For every file whose final decision is
  `rejected` (including a withdrawn one) it runs `_scan` (same-date) and `_scan_covered`
  (covered days) against the store as it then stands, which is the final admitted set.

**Same-date `_scan` still runs at judge time** (`admission.py:375`). Its `conflict` result
decides the `CONFLICTING` rejection, so it must stay (brief). It is safe to keep there because
it is monotone: it compares with *every* admitted balance of the same day, not the nearest. A
hold it raises at judge time is against a statement that is either still admitted at the end,
in which case the end pass raises the same `hold_id` and `INSERT OR IGNORE` dedups it, or
withdrawn by `_all_or_none`, in which case `Store.withdraw` (`staging.py:996-1010`) has already
deleted it. So judge-time plus end-pass same-date holds equal the final-set result exactly.

**Deviation from the brief's pinned design, flagged for sign-off.** The brief said "the
judge-time scans stay" (plural). I kept the judge-time `_scan`, which is the one whose reason the
brief gives (`conflict` decides `CONFLICTING`). I removed the judge-time `_scan_covered`. Its
result decides nothing (it returns `None`), and keeping it is exactly what Check refuted. The
brief's own justification only covers `_scan`. Its invariant (1) ("the holds it would raise
against every statement the call ends up admitting") is unsatisfiable while a non-monotone scan
writes before the set is final.

**Alternative rejected: keep both scans and delete this call's judge-time covered holds at the
end** (the adversary's suggestion). It needs a new `Store` method that tells this call's
covered holds of a file apart from earlier calls' holds and from the same-date and recheck
holds. All of them share `kind = 'balance_conflict'` and the same raiser `checksum`; nothing in
`correction_holds` (`staging.py:130-137`) marks which scan wrote a row or in which call. So it
needs either a new column (a schema change, `_SCHEMA_*` migration) or an in-memory set of the
hold_ids written by judge-time `_scan_covered`, threaded through `_judge`, `_retry` and
`_all_or_none`, plus a `DELETE … WHERE hold_id IN (…)`. Sketch: about 6 lines for a
`Store.drop_holds(ids)` method, a `set[str]` parameter on `_judge`/`_scan_covered` (4
signatures, 4 call sites), and the subtraction in `_scan_rejected`, so roughly 20–25 changed
lines against a net 0 here (-2 call lines, the end pass was already there). It would also
first write a hold and then delete it inside one transaction. The chosen fix never writes the
wrong hold.

**Finally admitted files are unchanged.** Could a file rejected in the first pass as
`MISSING_STATEMENT`, then admitted on retry, previously have kept a judge-time covered hold
that it now loses? No. At its first judging, the gap before it means only a *later* covered
balance could be named. On retry it is admitted only if the pair rule (`_statement`'s
`disagreeing()`, `admission.py:~1186`) finds every neighbouring pair agreeing with its coverage
in, and that includes the same (it, later) pair. So no such hold existed. A periodless source's
view is empty (`_scan_covered`, `chained`), so its files never had one.

**Out of scope, noted:** the `DOES_NOT_RECONCILE` holds `_statement` writes
(`admission.py:~1200`) are the evidence of that rejection decision itself, and that decision can
differ with the fixed order (which the brief puts out of scope). I did not touch them. The
0005 and threat-model sentences say "the holds this scan records", not "every hold".

## The other parts (unchanged from iteration 1; Check could not refute them)

2. **A malformed multi-statement file is attributed to no source.** `Refused` gets a keyword
   field `malformed` beside `investment` (`statement_source.py:463-483`). `read_statements` sets
   it from `parse.misshapen` on the `MULTIPLE` refusal (`statement_source.py:1630`). The reason
   text stays `MULTIPLE` ("holds more than one statement"). `Refused.scanned` and `Scanned` are
   untouched (#171's). `_attributed` returns `None` when it is set (`admission.py:350-365`).
3. **Spec.** In `docs/design/proposals/draft/0005-beancount-ledger.md:613-628` the pair-scan
   sentence now matches `_View.contradicting` (`admission.py:670-688`): the nearest earlier
   covered balance if one exists, else the nearest later one; one statement named; why the
   nearest suffices; and that it runs against what the call finally admits. Check's wording
   nit is fixed: the periodless parenthetical now hangs off the scan, not off the
   "suffices" sentence. `:674-675` adds the malformed multi-statement case to the list of files
   attributed to no single source, matching the `_attributed` change.
4. **Threat model** (`.oss-scanner/threat_model.md:287-296`), addressing Check's T2 item. It
   said each admitted balance is compared on other dates too. It now says nearest, earlier
   first, why that suffices, and that the scan uses the call's final admitted set. Architecture
   ch.5 already says "nearest" (brief), so it is not touched.

## Tests (`tests/test_balance_chain.py`)

- (a) `test_the_holds_of_a_rejected_file_do_not_depend_on_where_it_sorts_in_the_call`
  (`:428`), three scenarios × {two-calls, one-call}. Each asserts the **whole** hold list
  `holds(world) == [conflict(rejected, rejected, against)]` (count, order, raiser = the
  rejected file).
  - `admitted-after-it`: the brief's case. `FIRST_TEN` admitted, R=`EARLY_LINE` and `NEXT_TEN`.
    Expected `against = FIRST_TEN`, the value the two-call order gives (determined by running it:
    it is green on the base in the two-call leg).
  - `a-nearer-one-admitted-after-it`: the adversary's refutation. `LAST_DAYS` and `FIRST_TEN`
    admitted, R and `MIDDLE` in one call. Iteration 1's design leaves
    `[R–FIRST_TEN, R–LAST_DAYS]`. The pre-fix base leaves `[R–LAST_DAYS]`. Both must be
    `[R–FIRST_TEN]`.
  - `admitted-on-the-retry`: the final set includes a file admitted only on `_retry`. `GAPPED`
    is rejected as `MISSING` in the first pass and admitted after `UNDATED`. R=`LATE_LINE` is
    held against `GAPPED`.
  - The withdrawn-file pin `test_the_first_call_drops_the_holds_raised_only_against_what_it_discards`
    (`:653`) is unchanged and green.
- (b) New `several-statements-one-malformed` case of
  `test_a_file_attributed_to_no_single_source_starts_no_periodless_chain` (`:692`). This is the
  brief's file (`base.file_of(base.jan(), base.jan())` with the first `<CURDEF>EUR` doubled). P1
  must be `MISSING`. The well-formed siblings are unchanged.
- (c) `test_a_currency_a_statement_only_observes_covers_no_day_and_adds_no_line` (`:524`). The
  later USD statement is `UNCOVERED` while February is covered only by a EUR statement
  carrying a USD line.
  - **Limitation (honest):** "that line is not in the USD sum" cannot be observed as an
    exclusion on its own. The USD sum is consulted only over days covered in USD. The overlap
    rule (`_matched`: `others <= ours` for a currency only the old statement carries) makes any
    USD statement covering the line's day carry that line itself.
  - What the test pins instead: (i) the EUR statement covers no USD day (`UNCOVERED`); (ii) once
    a USD February carries the line, the USD sums are 500.00 − 7.00 and 493.00 − 5.00 (the
    line counted once although two admitted statements hold it). Iteration 1's extra
    "leaving_out" leg was dropped: it tested the overlap rule, not this, and dragged in an
    unrelated hold.
  - (c) is regression only, green in both legs, as the brief said.
- (d) is a doc check, done by reading `0005:613-628` against `_View.contradicting`. No gate.

## Refutation answers

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`, run with `PDCA_BUNDLE` = my output
  directory, reverts the production hunks (`git apply -R`, tests excluded) and re-runs. Red
  leg: 4 of 64 fail.
  - `admitted-after-it-one-call`: holds `[]`.
  - `a-nearer-one-admitted-after-it-one-call`: holds `[R–LAST_DAYS]`.
  - `admitted-on-the-retry-one-call`: holds `[]`.
  - `several-statements-one-malformed`: P1 admitted (`None`).

  Green leg: 64/64. I also put iteration 1's design back in (re-added the judge-time
  `_scan_covered` line). The runner's green leg then fails exactly
  `a-nearer-one-admitted-after-it-one-call`, so the test binds the carry-forward defect, not
  only the original one.
- **(b) Production path?** Yes. Every case goes through `World.propose` → the `autobook propose`
  CLI → `admit_statements` → `_judge`/`_retry`/`_all_or_none`/`_scan_rejected`, with a real
  temporary SQLite store and real OFX bytes from the synthetic builder. Nothing is mocked or
  re-implemented.
- **(c) Fixture includes the fault?** Yes. In each (a) scenario the rejected file and the file
  that changes the final set (`NEXT_TEN`, `MIDDLE`, `GAPPED`+`UNDATED`) are in the **same** call,
  with the rejected file sorting before the admission that matters. (b)'s file is the real
  duplicate-`CURDEF` two-statement file from the issue.

## Gates run (in the worktree)

- `nox -R -s fmt lint types typos docs`: all green after `ruff format` re-wrapped one test line.
- `nox -R -s test-3.14` (the full suite, `-m "not live_paperless"`): 2931 passed, 15 deselected.
- C4 via `engine/scripts/run-verify.sh`: `PDCA-EVIDENCE: C4 PASS — red without the fix (4 of 64
  failed), green with it`.
- pre-commit (gitleaks, forbid-machine-local-files) was not run. The patch touches no
  credential-bearing file. It is `git diff -- .oss-scanner docs src tests`. The worktree's
  untracked `.claude/*` and `.mcp.json` are harness or sandbox placeholders and are not in it.

## For sign-off

- This changes statement admission (holds, attribution), a §6 item by design (brief's
  sign-off notes).
- The deviation above (judge-time `_scan_covered` removed rather than kept) needs the human's
  OK against the brief's "the judge-time scans stay".
