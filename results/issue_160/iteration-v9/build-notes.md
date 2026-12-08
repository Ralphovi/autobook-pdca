# Build notes — #160 ofx-parser-and-admission-core (iteration 9)

Base: `bc4cc46` (stack base `pdca-integration/main-ra9a0e7eafcd7`, the folded result of
#145). Worktree `autobook.pdca-wt-l0`. This iteration starts from iteration 8's patch
(`iteration-v8/patch.diff`, applied as is) and fixes the one attempt-8 finding of the
carry-forward: holds lost past the nesting limit when the wrappers are elements the scan
reads. The fix has red→green regression tests through `propose`: the five rows the
carry-forward names, plus two mixed rows. The parser has its own tests too.

Everything from iterations 1–8 still holds unless noted here:
- the parser is a pure `read_statements(bytes)`, standard library only;
- `config.py`;
- `staging.py`, with one `BEGIN IMMEDIATE` per call;
- the D4 seam is `staging.Store.admit`;
- the §5 call order;
- the closing-slash rule and the `--producer` usage error;
- the attempt-7 fixes the adversary verified, kept unchanged: `NAME`/`MEMO` verbatim, the
  declared character set, and the bounded hold-scan reads. `admission.py`, `staging.py`,
  `cli.py` and `config.py` are byte-identical to v8's (`cmp` against `build/v8/src`);
- the interim fail-closed rejections, which the human accepted until #161 and #31.

Line numbers below are in the worktree with the patch applied (= `bc4cc46` + `patch.diff`).
Logs, snapshots, probes and variants named `build/…` are git-ignored scratch files in the
worktree.

**Size.** `patch.diff` is 378.8 KB (378,774 bytes):
- production (`src/`): 141.5 KB (141,487 bytes; v8: 134.3 KB), under the human's 150 KB
  threshold;
- tests: 184.6 KB;
- docs and the rest: 52.7 KB.

The only production change from v8 is `src/autobook/pipeline/statement_source.py`: +186
−73 lines, 23.2 KB of diff text (`build/v9/parser-v8-to-v9.diff`). The tests change in
`tests/test_ofx.py` (176 lines added or removed) and `tests/test_admission.py` (68).
`tests/fixtures/synthetic/ofx_builder.py` is unchanged. Docs: ch.5 and the threat model.

## Runner results (all through the project's own runners, on the final tree)

- **C4-verify.** `engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` and `PDCA_WORKTREE`
  set (`build/verify9.log`): **`PDCA-EVIDENCE: C4 PASS — red without the fix (586 of 591
  failed), green with it`**.
  - Green leg: 591 passed. Red leg: 586 failed, with 0 setup errors and 0
    import/collection errors.
  - The 5 that stay green on the red leg are `tests/test_skeleton.py`'s 5 structural
    checks (it collects exactly 5; none is among the failures). They are the same 5 as in
    iterations 6–8.
  - Afterwards I re-diffed the worktree against `bc4cc46`
    (`build/patch-after-verify9.diff`). It is `cmp`-identical to `patch.diff`.
- **The gate.** `./engine/nox.sh gate` passes, exit 0 (`build/gate2.log`, the final tree):
  - fmt: "64 files already formatted";
  - lint: "All checks passed!";
  - types: mypy strict, "no issues found in 63 source files";
  - test-3.14: 1332 passed, 1 skipped (no `gnucash`, as before), 15 deselected;
  - licences, typos and docs.
  - The run before it (`build/gate.log`, the same results) predates a last docstring-only
    edit of `_let_go`. C4-verify, 3.12, 3.13 and the bundle checks were re-run after it.
- **Other Python versions.** `./engine/nox.sh test-3.12` and `test-3.13`
  (`build/test-3.12.9.log`, `build/test-3.13.9.log`): 1332 passed, 1 skipped on each.
- **Bundle checks.**
  - `engine/scripts/check-testenv-collect.sh`: PASS, 1352 tests collected in the
    test-environment image (`build/collect9.log`).
  - `engine/scripts/check-threat-model-touch.sh`: security-relevant paths are touched,
    and the threat model is updated (`build/tmtouch9.log`).
- **The target's commit hooks** (`.pre-commit-config.yaml`): the machine-local-file guard
  and gitleaks.
  - None of the 15 touched paths (`build/touched9.txt`) matches the guard's pattern.
  - gitleaks finds nothing, run the way the staged-blob hook runs it
    (`gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`). I ran it over each of
    the 15 touched files whole, `patch.diff`, and the bundle's three test copies.
  - A random `ghp_` token piped in on stdin makes the same command exit 1, so the check is
    not vacuous. The token was never written to a file. (Local gitleaks 8.21.2; the hook
    pins v8.30.1.)
  - The project's formatter is the gate's fmt session (ruff). It reformatted nothing.

## The carry-forward, item by item

**Red against v8.** Iteration 8's production `src/` is snapshotted unchanged in
`build/v8/src`. Only `statement_source.py` differs from the final tree. I ran the final
test modules on the nox test-3.14 interpreter, with `PYTHONPATH` pointing at the snapshot,
under `timeout 900` (`build/red-vs-v8.9.log`): **19 failed, 567 passed**.
- Every pre-existing test passes on v8.
- The 19 failures are new cases, each failing for the finding's own reason.
- The new cases that pass on v8 are guards, listed after the table.

| # | Finding | Fix | Red→green tests |
|---|---|---|---|
| 1 | Past the depth limit, v8's `open` refused a new level once every open level was one the scan reads (`scans`). So in wrappers of the kinds the scan reads, an unopened `STMTTRN` got no record mark and an unopened `LEDGERBAL` was never collected. A correction record in 45 `LEDGERBAL` or 45 `BANKACCTFROM` lost its `cash_correction` hold. A conflicting closing `LEDGERBAL` in 45 `STMTTRN` or 45 `BANKACCTFROM`, or a whole `STMTRS` in 45 `STMTTRN`, lost its `balance_conflict` hold and its identity. | **Every element is opened.** At the limit, `open` (`src/autobook/pipeline/statement_source.py:845-892`) still calls `error()` (`:853-855`), so the file is broken: exit 7, nothing staged. It then always calls `_let_go`, so the stack never holds more than `_MAX_DEPTH` levels (`:196`). v8's not-opening fallback is gone.<br>**Which level is let go of** (`_let_go`, `:894-928`). Never the root, and never the level the new one opens in. `_Open.reads` (`:585-587`, set at `:886`) marks a level the scan reads something of: a cash statement, an account aggregate, a closing balance or its `CURRENCY`, the sign-on's `FI`, and the levels of the sign-on's path. `_Parse.idle` (`:639`, kept at `:887`, `:920`, `:972`) counts the open levels the scan reads nothing of.<br>- Case 1 (`:914-916`): the innermost level below the top that the scan reads nothing of (wrappers of no profile, lists, message sets, records).<br>- Case 2 (`:917-918`): only where all 38 levels below the top are ones the scan reads, the innermost one but the statement the new level is in.<br>**What happens to the level let go of.** It ends as if closed there (`_ended(level, closed=True)`, `:928`): a record, closing balance or account counts as intact. The level below counts it as hidden (`hidden`/`covers`/`opaque`, `:588-595`, set at `:921-924`). While it is hidden:<br>- leaves are not read (`leaf`, `:826-827`);<br>- an element opened there is not counted or checked as the level below's child (`:856-860`);<br>- it is in the statement that level is in, unless a statement was let go of there (`covers`, `:861`);<br>- it gets a gone mark, so a correction marker in it counts at once (`:862`, `_mark` `:749-761`);<br>- but a record opened there gets its own mark (`:877`) and counts when intact, as below the limit;<br>- a `CURRENCY` opened directly in a hidden `LEDGERBAL` is not collected (`:885`).<br>**A record let go of** becomes `gone` (`:925-927`, `_Mark` `:531-546`). A marker read later in what is still open in it counts at once for its statement (`:758-759`). If that statement was let go of and reported already, `_count_marker` (`:763-772`) reports it again, with the marker. It copies the accounts list first (`:771`), so the first report's list is not changed.<br>**Closing tags** (`close`, `:930-959`). The first closing tag that reaches a hidden level ends it, whatever its name. The closing tag of an aggregate of the profile passes hidden levels when none of them was an aggregate of the profile (`opaque`, `:946`), as it passes open elements of no profile. Each closing tag is still matched in at most 40 steps.<br>**Memory** (`_report`, `:1003-1022`). A statement shares an equal neighbour's entry, so statements nested in one another cost one entry per run, not one per statement.<br>**Docstring.** The module docstring's scan claim (`:53-56`) and depth paragraph (`:67-89`) are rewritten to say what is now true, the remaining gap included (`:85-89`). | **Admission.** `tests/test_admission.py:1341`; matrix `WRAPPED_PAST_THE_DEPTH_LIMIT` `:1285-1301`, `_deep` `:1304`, `_raised` `:1318`, `DEEP = 45` `:1284`.<br>- Setup: JAN is admitted. The file holds a `CORRECTACTION` record and a closing balance of 100.00 dated 31 January, which conflicts with JAN's 985.00.<br>- Each row asserts: exit 7, "file 1: rejected: does not parse as OFX" (stderr and `statements.reason`), nothing staged, `balance_conflict` naming JAN's checksum and `cash_correction`, both for JAN's identity. The holds must also equal those of the same file wrapped 30 deep, below the limit.<br>- Rows: the five the carry-forward names, record in `LEDGERBAL` `:1289`, record in `BANKACCTFROM` `:1290`, `LEDGERBAL` in `STMTTRN` `:1295`, `LEDGERBAL` in `BANKACCTFROM` `:1296`, `STMTRS` in `STMTTRN` `:1299`; two mixes, `:1291` and `:1300`; and v8's 8 rows.<br>- **On v8 the five fail exactly as the finding says** (ID = ACCT-0001's identity):<br>&nbsp;&nbsp;- the two record rows: `('cash_correction', ID, []) in [('balance_conflict', ID, [JAN])]`;<br>&nbsp;&nbsp;- `LEDGERBAL` in `STMTTRN`: `('balance_conflict', …) in [('cash_correction', ID, [])]`;<br>&nbsp;&nbsp;- `LEDGERBAL` in `BANKACCTFROM`: the same, plus a stray `cash_correction` for `["bank",null,…]`;<br>&nbsp;&nbsp;- `STMTRS` in `STMTTRN`: `('balance_conflict', …) in [('cash_correction', None, [])]`, i.e. the identity is lost too.<br>**Parser** (`tests/test_ofx.py`):<br>- `:660`, `PAST_THE_DEPTH_LIMIT` `:631-656`, 20 rows: wrapped elements, refused `NOT_OFX`, scanned exactly as 30 deep and holding the clean file's scan. On v8 these fail: `[the-marked-record-in-closing-balances]`, `[…-in-account-aggregates]`, `[the-closing-balance-in-records]`, `[…-in-account-aggregates]`, `[the-statement-in-records]`, `[…-in-statements]`, `[…-in-a-mix]`, `[the-message-set-in-records]`.<br>- `:707`, `HOLDING_PAST_THE_DEPTH_LIMIT` `:678-701`, 14 rows: what an element holds after a nesting past the limit. On v8 these fail: `[the-marked-record-of-a-mix]`, `[the-balance-of-a-mix]`, `[the-statement-of-statements]`, `[the-sign-on-of-statements]`.<br>- `:745`: a marker in a record let go of, after its statement was let go of (the re-report). Fails on v8.<br>- `JUNK_FILES` `:1567-1570`, `[statements-nested-in-one-another-and-closed]`, via `:1587`. On v8: "peak 9.6 times the file's size", over the 8× bound. |

**The new cases that pass on v8** (and with the fix) are guards:
- 12 rows of `:660` (wrappers of no profile, lists, transaction responses, records in
  records, balances in balances, accounts-to, the record mix, statements in balances and
  in accounts, the message set in wrappers of no profile);
- 10 rows of `:707`;
- 10 of the 15 admission rows, the two mixes included;
- the memory row `[records-balances-accounts-and-statements-nested-without-end]`
  (`tests/test_ofx.py:1561-1564`): 1.21× the file's size now, 1.01× on v8;
- **the new `:733`** (`WRAPPED_HOLDING_A_NESTING` `:724-729`, 4 rows): an element the
  scan reads, wrapped 45 deep in `XWRAP`, that first holds a short nesting of its own,
  before its amount or ID. It pins the choice of case 1 over a pure-innermost rule: all 4
  rows are red on that rule (*Decisions*).

**Docs, same PR:**
- ch.5 statement source "As built"
  (`docs/design/architecture/05-building-block-view.md`):
  - the scan claim covers wrappers of any kind (`:233-236`);
  - the depth paragraph is rewritten (`:253-271`): which level is let go of, what a level
    let go of still yields, the 38-level residual, and shared entries;
  - the lines touched are reflowed.
- Threat model (`.oss-scanner/threat_model.md:132-138`): the eviction rule, and that
  wrappers of any kind hide nothing from the scan.

## Decisions, and the alternatives rejected (with their cost or the case they break)

- **Open every element and let go of a level, rather than mark an element that is not
  opened.** The carry-forward offered both.
  - An element that is not opened has no level, so its closing tag cannot be told from
    its parent's.
  - To know where an unopened record or balance ends, the parser would need state for
    every unopened level: a second stack as deep as the nesting.
  - `test_a_hostile_nesting_is_refused_not_crashed_on` (`tests/test_ofx.py:556`) opens
    50,000 levels, and the depth bound exists to prevent exactly that.
  - Letting go keeps the state at 40 open levels, plus one counter on a level for the
    levels let go of above it.
- **Which level to let go of: measured, not argued.** `build/probes/probe10.py` builds
  2,442 shapes:
  - 18 targets in three synthetic files (a bank statement, a card statement, two
    statements), each wrapped in 37 wrapper specs, closed and unclosed;
  - 15 holders, each holding a nesting of those 37 specs, closed and unclosed;
  - the 37 specs are 23 single kinds plus 14 two- and three-kind mixes.

  Each shape compares the hold facts (identity, marker, closing per identity) at 30
  levels with those at 48 and 102. LOSS is a fact below the limit that is missing past it.

  | Rule | Differing shapes | With a loss |
  |---|---|---|
  | v8 (outermost level not read, then not opening) | 1,369 | **1,353** |
  | my first v9 design, a fixed rank (collectors before statements) | — | 72 |
  | final rule, but preferring a level with nothing seen in it yet (`seen is None`) | — | 21 |
  | final rule, but preferring a level no fact was read from yet | — | 9 |
  | pure innermost (case 2 only, `build/variant-innermost9/src`) | 12 | 0 |
  | **final (case 1, else case 2)** | 81 | **0** |

  - The final rule's 81 differences are all EXTRA, extra markers only. A marker is
    counted at once for a record that holds an unclosed aggregate of the profile, a record
    that would not be intact below the limit. In a file that is rejected anyway, that is
    an extra `cash_correction` hold: more abstention, never an admission.
  - **Pure innermost** has fewer extras, but it loses what a wrapped element holds after
    a short nesting of its own. `build/probes/probe13.py` shows 3 of 9 such shapes lose
    at 45 and at 100 wrappers:
    - a `LEDGERBAL` holding 3 junk levels loses its closing;
    - a `BANKACCTFROM` holding 3 loses its account;
    - a card statement whose `LEDGERBAL` holds 3 loses its closing.

    Once the wrapper below it is gone, pure innermost lets go of the balance or account
    itself. (Two junk tags with nothing between them open only one level, because the
    inner one is an empty leaf. That is why 2 do not lose and 3 do.) The final rule and v8
    lose none of the 9.
  - `tests/test_ofx.py:733` pins this: 4 of 4 rows red on the variant, green on the final
    rule (`build/variant-innermost9/src`, run in this iteration).
  - The final rule costs **10 code lines** over pure innermost: the `reads` slot and its
    initialisation (`:565`, `:587`), `idle` (`:639`), `:886-887`, the case-1 branch
    (`:914-916`), `:920` and `:972`.
  - Depth parity in the probe. With mixed wrappers, a count that is not a multiple of the
    cycle puts another kind innermost. 45 and 100 do this for two- and three-kind cycles;
    48 and 102 (multiples of 6) do not. Run at 45 and 100, the probe reports 151
    differing and 55 lossy shapes. I checked all 55: each has another innermost wrapper
    kind than at 30 (`build/probe10.9-45-100.out`). These are different shapes, not
    losses.
  - The tests' mixes are all three-kind cycles, at 30 and 45 (both multiples of 3).
- **Closing tags: a counter and the aggregate-pass rule, not exact names.**
  - Without the `opaque` rule, the first closing tag of any name ends a hidden level.
    Then a marked record holding an unclosed nesting of no profile past the limit loses
    its marker (probe12 `unclosed-junk-in-record`). The record's `</STMTTRN>` is consumed
    by a hidden junk level, so the record never ends intact. Below the limit the same
    record is intact: junk left open in it ends with it. The rule costs 5 lines: the
    `opaque` slot and its initialisation, `:924`, the condition at `:946`, and the reset
    at `:950`.
  - Keeping each hidden level's name, to match closing tags exactly, would bring back a
    structure as deep as the nesting: one entry per level let go of, ≥8 bytes each as a
    list of interned names. A 1 MB file of alternating `<A><B>` (3 bytes a tag, ~333,000
    levels) needs at least 2.7 MB of it, with no bound from the depth limit. The
    carry-forward asks to keep that bound ("keeping the depth bound on parsing").
- **Re-report a statement on a late marker** (`_count_marker`, `:770-772`, 3 lines).
  Without it, a marker read in a record let go of, after the record's statement was let
  go of and reported, is lost. `tests/test_ofx.py:745` pins it.
- **Share an equal neighbour's entry** (`_report`, `:1017-1021`, 5 lines).
  - On v8, statements nested 37 deep and closed, repeated to 1 MB, peak at 9.75× the
    file's size (`build/probes/peak9.py`), over the suite's 8× bound. Now they peak at
    1.75×.
  - v8 already had this gap, but this iteration's shapes (statements as wrappers) made it
    reachable, so it is fixed here. The junk row `tests/test_ofx.py:1567-1570` pins it.
  - Only equal entries are shared, and equal entries yield equal `Scanned` values, so the
    scan's result (a set) is unchanged.
  - A re-report writes a new entry for its own slot; it never changes a shared one in
    place.
- **Hostile cost** (`build/probes/probe11.py`, `build/probe11.9.out`). 14 hostile 1 MB
  shapes: statement, record, balance and account nesting, alternations, wrappers of no
  profile then statements, sign-on paths, closing-tag junk. Each is refused in ≤0.68 s,
  with a peak ≤2.04× the file's size.

## Forced refutation — answered with evidence

- **(a) Genuine red? Yes.**
  - *Against base* (C4-verify, production hunks reverted; `build/verify9.log`): 586 of 591
    fail, with 0 collection and 0 setup errors. The 5 that pass are `test_skeleton.py`'s
    structural checks.
  - *Against v8*, the meaningful red for this iteration: 19 failed, 567 passed. The
    carry-forward's five admission rows fail with the exact symptom it describes:
    - the `cash_correction` hold is missing for the record in `LEDGERBAL`/`BANKACCTFROM`;
    - the `balance_conflict` hold is missing for `LEDGERBAL` in `STMTTRN`/`BANKACCTFROM`
      and for `STMTRS` in `STMTTRN`;
    - in the last row, the marker is held with no identity (`None`).
  - *Against the rejected pure-innermost variant*: the 4 rows of `tests/test_ofx.py:733`
    fail.
- **(b) Production path? Yes.**
  - Admission tests call `autobook.cli.main(["propose", …])` in process (`World.propose`),
    with real files in `tmp_path`, a real Beancount ledger read by the real reader, and a
    real `config.toml`.
  - The holds are read back from `correction_holds` with `sqlite3`, independently of
    `autobook.staging` (`_raised`, `tests/test_admission.py:1318-1333`).
  - Parser tests call `read_statements` from `autobook.pipeline.statement_source`.
    Nothing is mocked or stood in for.
- **(c) Fixture includes the fault? Yes.**
  - Each depth file carries 45 real wrapper levels (more than the 40 the parser keeps) of
    exactly the kinds the finding names (`LEDGERBAL`, `BANKACCTFROM`, `STMTTRN`; `STMTRS`
    in the parser's matrix). They wrap the actual correction record, closing balance or
    whole statement (`_deep`, `tests/test_admission.py:1304-1315`).
  - JAN is admitted as the conflict's anchor.
  - Each file is also compared with the same file wrapped 30 deep, below the limit, so a
    fact the deep file loses or gains fails the row.

## Residual gaps (for the human, none blocking)

- **The 38-level case.** Where all 38 levels below the one a new element opens in are
  ones the scan reads (for example a statement nested in 34 or more statements), the level
  let go of may be a statement, balance or account with facts still to come. Those facts
  are not read.
  - probe12 `rereport` (`build/probe12.9.out`): statement F, closing 5.00 on 31 January,
    wrapped in 36 or more statements, holds a record that holds a statement, two junk
    levels and a `CORRECTACTION`. F's marker still counts (the re-report), but its closing
    after the nesting is lost at 36, 37, 40 and 60 wrappers.
  - Stated in the module docstring (`statement_source.py:85-89`), the `_let_go` docstring
    and ch.5 (`:266-267`).
  - It needs a file built to defeat the scan, and that file is rejected.
- **Closing-tag approximations past the limit.**
  - A junk closing tag that reaches a hidden level ends it, whatever its name.
  - `opaque` and `covers` stay set until all of an element's hidden levels have ended
    (`:948-950`). So after a profile aggregate was let go of in an element, an aggregate's
    closing tag no longer passes that element's other hidden levels. And while a statement
    let go of is hidden in it, what opens there is in no statement known: a marker there
    is held with no identity.
  - Both happen only in files already rejected. probe10 shows no loss from them.
- **Conservative extras.** A marker read in a level let go of counts at once, even where
  the record around it would not have been intact below the limit (probe10: 81 shapes,
  extras only). The result is an extra `cash_correction` hold on a rejected file.
- **Still standing from iteration 8:** hold writes scale with distinct holds; and an
  unclosed leaf laid out on its own line keeps that line break.
- **Resolved from iteration 8:** "the all-scan-levels fallback". There is no fallback any
  more: every element is opened.
- **Iteration 7's residuals still stand** (iteration-v8 build notes):
  - `</STMTTRN x>` is read past;
  - Unicode white space around a value read through `text()` is trimmed;
  - a malformed record start tag makes no intact record;
  - an unescaped `<` before a letter refuses the file;
  - `<![CDATA[` is read as markup;
  - a marked `STMTTRN` inside `INVSTMTRS` gives a hold with no identity;
  - an empty marker element counts;
  - `<!-->` runs to the next `-->`;
  - in-place records of a file broken only at its end can exceed 8×.

## Self-review against the AGENTS.md rubric

- *Money*: no arithmetic touched; closings are integer cents, as before.
- *Ledger writes*: none. `propose` never writes the ledger.
- *Admission*:
  - nesting past 40 levels still rejects the whole file with the fixed reason, and stages
    nothing;
  - the hold scan now recovers records, closing balances, accounts and statements behind
    wrappers of any kind;
  - what differs from below the limit is extra holds, except the 38-level residual.
- *Idempotency*: line keys, checksums and `hold_id` are unchanged.
- *Abstention erosion*: the change only adds holds where v8 lost them. Its extras are
  extra holds on rejected files.
- *Double-booking, Documents, Out-of-scope rows*: untouched.
- *Boundary*: no new import, and the parser is still standard library only. Admission
  reaches staging only through `Store`.
- *Failure granularity*: a depth refusal is one file's rejection (exit 7). The other
  files of the call proceed.
- *Privacy*:
  - refusal reasons are fixed text;
  - the fixtures are invented (`ACCT-0001`, `CARD-0001`, `EXAMPLE ORG`, `XWRAP`, `JUNK`);
  - the patch's added lines hold no IBAN-shaped string, no institution or plugin name, and
    no personal name or path (grep checked).
- *Licence*: no new dependency.
- *Deferrals*: the interim rejections stand as accepted until #161/#31. Nothing new is
  deferred.

## Housekeeping

- Scratch files are all in the worktree's git-ignored `build/` (`.gitignore:5`), and none
  is in the patch:
  - snapshots and variants: `v8/src`, `variant-innermost9/src`;
  - diffs: `v9/parser-v8-to-v9.diff`, `patch-v9.diff` (= bundle `patch.diff`), and
    `patch-after-verify9.diff` (`cmp`-identical);
  - probes: `probes/probe9.py` to `probe13.py` and `probes/peak9.py`;
  - probe outputs: `probes/probe10.out`, `probes/probe10-v8.out`,
    `probes/probe10-innermost.out`, `probes/cur.keys`, `probes/v8.keys`, and the final
    tree's `probe10.9.out`, `probe10.9-45-100.out`, `probe11.9.out`, `probe12.9.out`,
    `probe13.9.out`;
  - logs: `gate.log`, `gate2.log`, `test-3.12.log` (before the last test rows), `test-3.12.9.log`,
    `test-3.13.9.log`, `verify9.log`, `collect9.log`, `tmtouch9.log`, `red-vs-v8.out`
    (before the last test rows), `red-vs-v8.9.log`;
  - `touched9.txt`.
- The worktree's own index was used only for `git add -N` of the four new files while
  diffing, then reset. Its content is unchanged.
- Nothing was deleted, and no `git stash` was used.

## For publish

- **Behaviour change:** nesting past 40 levels still refuses the file (exit 7, nothing
  staged). It no longer hides a record, closing balance, account or statement from the
  hold scan, whatever the wrappers' kind: elements of no profile, records, balances,
  account aggregates, statements, or a mix.
- **Memory:** statements nested in one another share one scan entry per run, so 1 MB of
  them peaks at 1.75× its size (9.75× before).
- **No new refusal reason and no API change** since iteration 8.
- **Questions for the human**, carried from iteration 8: should `ENCODING:utf-8` (lower
  case), or `ENCODING:UTF-8` with a `CHARSET` other than `NONE`, be accepted? Both are
  still refused.
- **Milestone-3a questions.** The PR body must list them (0005 "Milestone 3a: what v1
  answers conservatively (D3 of #160)"), unchanged this iteration.
- Nothing was pushed and no PR was opened.
