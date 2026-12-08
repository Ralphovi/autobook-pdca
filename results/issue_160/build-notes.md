# Build notes — #160 ofx-parser-and-admission-core (iteration 10)

Base: `bc4cc46` (stack base `pdca-integration/main-ra9a0e7eafcd7`, the folded result of
#145). Worktree `autobook.pdca-wt-l0`.

This iteration starts from iteration 9's patch (`iteration-v9/patch.diff`) and fixes the two
attempt-9 findings of the carry-forward:
1. an intraday `DTASOF` on a stated balance other than the closing one (C5);
2. a dropped record ended early by a stray closing tag at the depth limit (adversary).

Each fix has red→green regression tests through `propose`, plus parser tests.

Everything from iterations 1–9 still holds unless noted here:
- the parser is a pure `read_statements(bytes)`, standard library only;
- `config.py`;
- `staging.py`, with one `BEGIN IMMEDIATE` per call;
- the D4 seam is `staging.Store.admit`;
- the §5 call order;
- the closing-slash rule and the `--producer` usage error;
- the attempt-7 and attempt-8 fixes the carry-forward says to keep: unclosed
  `NAME`/`MEMO` text, the declared encoding, the bounded hold-scan reads, and the cross-kind
  depth holds (`_let_go`'s choice of level is unchanged);
- the interim fail-closed rejections, which the human accepted until #161 and #31.

`cli.py`, `staging.py` and `config.py` are byte-identical to v9's (`diff` against
`build/v9tree/src`, a snapshot of base + v9's `src/` hunks).

Line numbers below are in the worktree with the patch applied (= `bc4cc46` + `patch.diff`).
Logs, snapshots, probes and variants named `build/…` are git-ignored scratch files in the
worktree.

**Size.** `patch.diff` is 399.1 KB (399,126 bytes):
- production (`src/`): **146.6 KB** (146,638 bytes; v9: 141,487), under the human's 150 KB
  threshold;
- tests: 197.8 KB (197,759 bytes);
- docs and the rest: 54.7 KB (54,729 bytes).

Production changes from v9:
- `src/autobook/pipeline/admission.py`: +9 −4 lines (`_period`);
- `src/autobook/pipeline/statement_source.py`: +207 −112 lines, 26.5 KB of diff text
  (`build/parser-v9-to-v10.diff`).

`tests/fixtures/synthetic/ofx_builder.py` is unchanged: it already writes `AVAILBAL` and
`BALLIST` entries with their own `DTASOF` (`ofx_builder.py:157-175`).

## Runner results (all through the project's own runners, on the final tree)

- **C4-verify.** `engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` and `PDCA_WORKTREE` set
  (`build/verify10.log`): **`PDCA-EVIDENCE: C4 PASS — red without the fix (652 of 657
  failed), green with it`**.
  - Green leg: 657 passed. Red leg: 652 failed, with 0 setup errors and 0
    import/collection errors.
  - The 5 that stay green on the red leg are `tests/test_skeleton.py`'s 5 structural checks,
    the same 5 as in iterations 6–9.
  - Afterwards I re-diffed the worktree against `bc4cc46`
    (`build/patch-after-verify10.diff`). It is `cmp`-identical to `patch.diff`.
- **The gate.** `./engine/nox.sh gate` exits 0 on the final tree (`build/gate2.log`):
  - fmt: "64 files already formatted";
  - lint: "All checks passed!";
  - types: mypy strict, "no issues found in 63 source files";
  - test-3.14: 1398 passed, 1 skipped (no `gnucash`, as before), 15 deselected;
  - licences, typos and docs.
  - The run before it (`build/gate.log`) failed one new memory row, at 10.8× the file's
    size. That failure led to the `sys.intern` fix under *Decisions*.
  - After `gate2.log`, the only edit was a reflow of the threat model's prose. Then I re-ran
    docs, typos, C4-verify and the threat-model check, and regenerated `patch.diff`.
- **Other Python versions.** `./engine/nox.sh test-3.12` and `test-3.13`
  (`build/test-3.12.10.log`, `build/test-3.13.10.log`): 1398 passed, 1 skipped on each.
- **Bundle checks.**
  - `engine/scripts/check-testenv-collect.sh`: PASS, 1418 tests collected in the
    test-environment image (`build/collect10.log`).
  - `engine/scripts/check-threat-model-touch.sh`: security-relevant paths are touched, and
    the threat model is updated (`build/tmtouch10.log`).
- **The target's commit hooks** (`.pre-commit-config.yaml`): the machine-local-file guard
  and gitleaks.
  - None of the 15 touched paths (`build/touched10.txt`) matches the guard's pattern.
  - gitleaks finds nothing, run the way the staged-blob hook runs it
    (`gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`). I ran it over each of
    the 15 touched files whole, `patch.diff`, and the bundle's three test copies.
  - A random `ghp_` token piped in on stdin makes the same command exit 1, so the check is
    not vacuous. The token was never written to a file. (Local gitleaks 8.21.2; the hook
    pins v8.30.1.)
  - The project's formatter is the gate's fmt session (ruff, `-- --fix` once). It rewrapped
    test literals only, nothing in `src/`; the re-check reports every file formatted.

## The carry-forward, item by item

**Red against v9.** I ran the final test modules against v9's production `src/`
(`build/v9tree/src`, `PYTHONPATH`), through `./engine/nox.sh test-3.14 -r` under
`timeout 900` (`build/red-vs-v9.10.log`). Result: **33 failed, 619 passed**.
- Every pre-existing test passes on v9.
- The 33 failures are all new cases. Each fails for the finding's own reason, except the
  5 rows of the work test, which fail on v9 only because v9 has no `_NAME`. That test's
  honest red is below.

| # | Finding | Fix | Red→green tests |
|---|---|---|---|
| 1 | Intraday `DTASOF` on a stated balance other than `LEDGERBAL`. `_period` checked only `LEDGERBAL.DTASOF`, but `_dated_currencies`/`_carried` (`admission.py:433-450`) count every dated balance as carrying its currency. So a noon `AVAILBAL` was admitted, and its currency counted as covered for the whole day. The reviewer's three-file run showed it: February, a EUR statement with a noon USD `AVAILBAL`, was admitted and recorded as carrying USD, so March's USD statement was admitted over the USD gap. | **The intraday rule applies to every stated balance** (`_period`, `src/autobook/pipeline/admission.py:557-570`). Each `statement.balances` entry (`LEDGERBAL`, `AVAILBAL`, the money entries of `BALLIST`, `statement_source.py` `Statement.balances`) whose `DTASOF` has a usable day and a time other than none, `000000` or `235959` rejects the statement as "intraday cutoff not supported". As for `LEDGERBAL` before, this holds even where the balance's amount is empty (0005 §4.6 rule 2: such a balance dates nothing, but its `DTASOF` is still checked).<br>This is 0005's rule as written: §4.6 rule 9 (`0005-beancount-ledger.md:426-430`) and §5 (`:505-508`) say "`DTASOF`", any of them. The *Open questions* bullet already said an empty balance's "`DTASOF` is read for the intraday check only".<br>The check stays in `_period`, at the same step of the §5 order. The rejected statement is never admitted, so it carries nothing.<br>Docs: the 0005 bullet now states it outright (`:3716-3717`); ch.5 (`05-building-block-view.md:423-426`); threat model (`.oss-scanner/threat_model.md:180-184`). | **(a)** `tests/test_admission.py:849-878`: six new rows of `test_each_rejection_rejects_the_whole_statement_and_stages_nothing` (`CASES`): `intraday-available-balance` (noon), `…-without-an-amount`, `…-without-a-closing-one`, `…-by-a-fraction` (`235959.5`), `intraday-balance-list-entry`, `…-without-an-amount`. Each asserts exit 7, "file 1: rejected: intraday cutoff not supported" on stderr, the stored reason, nothing staged, and no proposals or lines added. **On v9 all six fail with `assert 0 == 7`** (admitted).<br>**(b)** `tests/test_admission.py:2040`, `test_a_balance_dated_during_the_day_does_not_bridge_a_gap_in_its_currency`, with `FEB_MULTI_INTRADAY_AVAILABLE_USD` (`:2034`). This is the reviewer's three-file case: `JAN_MULTI_USD` (carries EUR and USD), a February EUR statement whose only stated balance is a noon USD `AVAILBAL`, then March in USD. It runs both call by call and in one call (`--json`). Expected: admitted; "intraday cutoff not supported"; "previous statement not admitted". Nothing of February or March is staged. **On v9 both variants fail.** In the one-call variant v9 exits 0, all three admitted, which is the reviewer's observation. |
| 2 | Dropped record ended early by a stray closing tag at the depth limit. In v9, `_let_go` let go of the record, marked its parent `opaque`, and `close` ended that hidden level at the next closing tag of **any** name. A later `CORRECTACTION` was read with `record = None` and dropped, so no `cash_correction` hold. This happened at exactly 34 `BANKACCTFROM` before `<CORRECTACTION>` plus `</FOO>`, and at 45 mixed wrappers right after `<FITID>`. | **Closing tags are matched exactly past the limit, as below it.** v9's approximation is gone: the `opaque`/`hidden`/`covers` slots and the "first closing tag of any name" rule.<br>Every open element, kept or let go of, stands on one path (`_Parse.__init__`, `statement_source.py:630-642`):<br>- `kinds`: a bytearray of codes (`_CODES` for an aggregate of the profile, 0 for one of no profile, `_ROOT_CODE`);<br>- `names`: where each element's name stands in the body;<br>- `same`: the open element of the same name around it;<br>- `link`: the next name's innermost element in its bucket;<br>- `blocks`: the open aggregates of the profile;<br>- `statements`: the open cash statements.<br>**`close`** (`:1032-1052`):<br>- an aggregate's closing tag ends the innermost open aggregate if it has that name, O(1);<br>- a closing tag of no profile finds the innermost open element of its name (`_innermost`, `:1000-1007`) in a hash table of the names open, whose bucket count doubles as names open (`_grow`, `:1015-1025`). Names are read again where they stand (`_name`, `:1027-1030`), so no name string is kept;<br>- it ends that element only above the innermost open aggregate, exactly the rule below the limit ("as long as no aggregate of the profile of another name is open in it");<br>- anything else is stray: an error, nothing ends. A leaf's name is never opened, so its closing tag is always stray.<br>**A level let go of** ends for the scan where it is let go of (`_let_go`, `:916-946`; unchanged choice of level). It stays on the path until its own closing tag, or one around it, ends it (`_end_top`, `:1061-1067`).<br>**Hidden.** Whether what is read now is in a level let go of, and whether a statement let go of is around it, is derived from the path (`_hidden`, `:948-954`). It is used by `open` (`:873-884`), `leaf` (`:846-847`) and `_mark` (`:770-782`).<br>**A record let go of** keeps its `gone` mark: a marker read in it counts at once (`_Mark`, `:545-560`).<br>**Docstrings.** The module docstring (`:67-91`) now says what is true; the depth bound (`_MAX_DEPTH`, `:202`) is kept. The claim the carry-forward names (`:53-65`, "a record that is itself well formed … is intact wherever it stands") now holds past the limit.<br>Docs: ch.5 (`05-building-block-view.md:259-276`), threat model (`.oss-scanner/threat_model.md:132-155`). | **Admission** (`tests/test_admission.py`):<br>- the depth matrix runs at 34 **and** 45 (`SHALLOW, DEPTHS = 30, (34, 45)`, `:1315`). `test_holds_are_raised_past_the_depth_limit` (`:1411`) covers its 15 rows at both depths, through `_held_alike` (`:1388`): exit 7, "does not parse as OFX", nothing staged, both holds for JAN's identity, and the same holds as 30 deep;<br>- **new** `test_a_correction_record_holding_a_nesting_is_read_to_its_own_closing_tag` (`:1449`), `NESTED_IN_THE_CORRECTION_RECORD` (`:1428`), 7 rows × depths 34 and 45. It covers the carry-forward's `"<BANKACCTFROM>"*N + "</BANKACCTFROM>"*N + "</FOO>"` before `<CORRECTACTION>`, the same with `</NAME>` and `</CURRENCY>`, nestings of `LEDGERBAL` and `STMTRS`, and the nesting right after `<FITID>` of the marked record, in `BANKACCTFROM` and in `CCSTMTRS/INVSTMTRS/STMTRS/BANKACCTFROM`. Each asserts exit 7, nothing staged, a `cash_correction` hold for JAN's identity (and the `balance_conflict` hold), equal to 30 deep.<br>- **On v9, 7 of the 14 fail**, each at the critical depth, with exactly the finding's symptom: `('cash_correction', ID, []) in [('balance_conflict', ID, [JAN])]`. That is the six 34-rows and `in-fitid-in-a-mix-45`.<br>**Parser** (`tests/test_ofx.py`):<br>- `:823`, `NESTED_IN_THE_MARKED_RECORD` (`:803`), 11 rows. Each sweeps **every depth 31–50** (`AROUND_THE_DEPTH_LIMIT`, `:768`) against 30 (`_differs`, `:777`) and asserts no depth differs. Stray closing tags are of no profile, a leaf, `FITID`'s own and an aggregate's; nestings are of accounts, balances, statements, records, no profile and two names; plus the `FITID` placements. **8 rows fail on v9.**<br>- `:856`, `HELD_IN_AN_ELEMENT_OF_NO_PROFILE` (`:838`), 11 rows: a decoy `BALAMT` after a stray closing tag in junk, an element left open around the nesting, the nesting itself left open, all in the closing balance. **5 rows fail on v9** (`build/probes/p8.py`): in the 2 decoy rows v9 reads 999.00 as the closing balance from depth 34 on; in the other 3 it loses the closing balance from depth 33 or 34 on.<br>- `JUNK_FILES` gets 2 memory rows (`:1679-1684`): distinct names nested without end, and nesting with stray closing tags.<br>- `:1734` (`MANY_OPEN`, `:1724`, 5 rows): a closing tag finds what it ends in fewer than 5 name reads per tag at 1 MB, however many names are open (*Decisions*). |

**The new cases that pass on v9** (and with the fix) are guards:
- the 15 matrix rows at 34 (v9 was right there);
- 7 admission nesting rows at the depth v9 handled;
- 3 parser record rows (`of-records`, `of-no-profile`, `of-no-profile-two-names`);
- 6 parser junk rows with closed `XWRAP` and `XWRAP/YWRAP` nestings;
- the 2 memory rows.

## Decisions, and the alternatives rejected (with their cost or the case they break)

- **Exact closing-tag matching rather than the fail-closed marker the carry-forward
  offered** ("a correction marker read outside any record in a `broken` file still counts").
  - The fail-closed option fixes only the marker. The same stray-tag mechanism also lost
    closing balances and accounts: a decoy `BALAMT` in junk was read as the balance's, and
    a junk element left open ate the balance's own amount. Those are the 5 v9 failures of
    `tests/test_ofx.py:856`.
  - It would also change semantics below the limit: a marker outside any record would
    count where today it does not. That is an extra hold on every broken file with a stray
    marker.
  - Exact matching makes the module's claim true without a new rule. Below the limit,
    nothing changes: the differential agrees with v9 on 8,000 of 8,000 shallow files per
    seed, seeds 1–5 (`build/probes/diff.py`).
- **A hash table of names open, not fixed chains.** My first exact design hashed names
  into 4,096 fixed chains, passing runs of one name in one step.
  - It is quadratic for many names in turn. 10,000 names cycled open, then stray closing
    tags, took 1.11 s at 1 MB and 10.48 s at 4 MB (`build/probes/p5.py`). Each stray tag
    walked about (open elements)/4096 entries.
  - The hash table (`_enter`/`_leave` and `_innermost`/`_relink`/`_grow`, `:956-1025`)
    keeps one entry per **distinct** name open, chains the elements of one name through
    `same`, and doubles its buckets as names open grow. It is about 50 lines where the
    chains were about 15: +35 lines, and the src diff grew 1.9 KB with the docstring
    rewrite (144,399 → 146,283 bytes). The same 4 MB file now takes 2.60 s, and all four
    4 MB shapes take 2.36–2.63 s: linear.
  - Name reads per tag at 1 MB (`build/probes/p6.py`):
    - one name 1.00, two names 1.00;
    - 10,000 names then stray tags 2.18, then their own tags 1.87;
    - a name each 3.89;
    - in a record 2.28.

    The fixed-chain variant (`build/chaintree/src`, built by
    `build/probes/chainvariant.py`) reads 8.10 names per tag on the stray-tag row. So
    `tests/test_ofx.py:1734`'s `[many-names-then-stray-closing-tags]` is red on it and
    green now.
  - The hash is Python's randomized `str` hash. With `PYTHONHASHSEED` fixed, a file could be
    crafted so its names share a bucket. That is the same exposure every `dict` has, and it
    is noted in the threat model (`:149-152`).
- **Rejected: a `dict` of names to positions.** By estimate it costs about 100–140 bytes
  per distinct name open (key string, int, slot). At 1 MB of `<A%d>` (125,000 names) that
  is 12–17× the file's size, over the suite's 8× bound. The table here costs 4–8 bytes per bucket,
  and the names are never stored.
- **Rejected: a walk bounded at K steps.** A walk that gives up after K steps misses a
  junk element left open with more than K of other names in it. Then the balance's own
  amount after `</X>` is lost (`the-nesting-left-open` rows).
- **Rejected: raising `_MAX_DEPTH`.** The carry-forward says to keep the depth bound.
- **No more `sys.intern` of tag names** (`upper`, `:686-695`; `_KNOWN`, `:162-165`).
  - The first full gate run failed the new memory row `distinct-names-nested-without-end`
    at 10.8× (`build/gate.log`). The same row passed alone at 4.75×.
  - Cause (`build/probes/p7.py`): every distinct name was interned, which grows CPython's
    process-wide interned-string table. That table is never shrunk (939 KiB still held
    after a parse), and how big its resize is depends on what the process interned
    before.
  - Now a name of the profile is mapped to one shared string (`_KNOWN`), so the tree still
    shares them, and any other name is left as read.
  - The row now peaks at 3.21× standalone and passes in the full gate run; nothing is held
    after the parse.
  - This was a pre-existing v9 behaviour (interning came with the parser in an earlier
    iteration); the new row exposed it. The names read are the same strings by value, so
    the parse is unchanged. The differential, re-run after the change (seed 1), still shows
    only case-2 losses and 8,000 of 8,000 shallow files agreeing with v9.
- **Keep `_let_go`'s choice of level** (case 1, else case 2). The carry-forward keeps the
  cross-kind depth holds. With exact matching, the only loss left past the limit is the
  documented case-2 residual (*Residual gaps*).
- **Intraday: reject, not exclude.** The carry-forward allowed either rejecting or
  leaving an intraday-dated balance out of the carried currencies.
  - Rejecting is what 0005 §4.6 rule 9 and §5 say ("`DTASOF` … rejects the statement").
  - The other option would admit a statement the spec rejects, and needs a second rule in
    `_dated_currencies`.
  - The cost is the same 4 lines either way.

## Forced refutation — answered with evidence

- **(a) Genuine red? Yes.**
  - *Against base* (C4-verify, production hunks reverted; `build/verify10.log`): 652 of 657
    fail, with 0 collection and 0 setup errors. The 5 that pass are `test_skeleton.py`'s
    structural checks.
  - *Against v9*, the meaningful red for this iteration (`build/red-vs-v9.10.log`): 33
    failed, 619 passed.
    - Finding 1: the 6 intraday rows fail with `assert 0 == 7` (admitted). The three-file
      test fails in both variants; in one call, v9 admits all three.
    - Finding 2: the admission rows fail at depth 34 (and the mix at 45) with the
      `cash_correction` hold missing, exactly the adversary's symptom. The parser rows fail
      at the depths the sweep finds.
  - *The work test against the fixed-chain variant*: 8.10 names per tag against a bound of
    5, so red. On v9 it errors only because `_NAME` is absent, which I do not count as
    evidence.
- **(b) Production path? Yes.**
  - Admission tests call `autobook.cli.main(["propose", …])` in process (`World.propose`),
    with real files in `tmp_path`, a real Beancount ledger read by the real reader, and a
    real `config.toml`.
  - The holds are read back from `correction_holds` with `sqlite3`, independently of
    `autobook.staging` (`_raised`, `tests/test_admission.py:1356`).
  - Parser tests call `read_statements` from `autobook.pipeline.statement_source`.
  - The work test counts calls of the module's own `_NAME.match` through a counting
    wrapper (`monkeypatch.setattr`); the parse itself is the production one. This is the
    one white-box seam, used only to count, never to change behaviour.
- **(c) Fixture includes the fault? Yes.**
  - Finding 1: the files carry a real noon `DTASOF` on `AVAILBAL` and on a `BALLIST` entry.
    The three-file case carries JAN in EUR and USD, a February whose only USD coverage is
    the noon `AVAILBAL`, and March in USD, so the gap exists only if February is
    rejected.
  - Finding 2: the files carry the adversary's exact insertions at the critical depth (34
    `BANKACCTFROM` plus `</FOO>` before `<CORRECTACTION>`, and the 45-level mix right after
    `<FITID>`). JAN is admitted as the conflict's anchor, and each file is compared with
    the same file at 30 levels, below the limit.
  - The parser sweep covers every depth 31–50, so the critical depth of each shape is
    included, whichever it is.

## Residual gaps (for the human, none blocking)

- **Case 2, as in v9** (module docstring `statement_source.py:87-91`, `_let_go`, ch.5).
  Where all 38 levels below a new element are ones the scan reads, the level let go of may
  be a statement, account, closing balance or sign-on level with facts still to come. Its
  facts after that point are not read.
  - `build/probes/p3.py`: a closing balance holding `<J><J><J></J></J></J>` or
    `<BAL><BAL></BAL></BAL>`, wrapped in 36 or more `LEDGERBAL`/`BANKACCTFROM`, loses its
    closing.
  - The differential (`build/probes/diff.py` seeds 1–5, `build/probes/markers.py` seeds
    5–7): every loss is case 2. **No marker is ever lost.** A marker can move to identity
    `None`, which is a hold with no identity, when a statement is let go of around it.
  - It needs a file built to defeat the scan, and that file is rejected (exit 7).
- **Conservative extras.** A marker read in a level let go of counts at once, even where
  the record around it would not be intact below the limit. The differential reports
  these as EXTRA (about 440–450 per 4,000 files). The result is an extra `cash_correction`
  hold on a rejected file.
- **Hash flooding with a fixed seed** (see *Decisions*).
- **Cost.** A hostile 1 MB nesting now takes up to 2.1 s (`<A>` without end; v9: 1.2 s),
  because each element is entered in, and left from, the name table. It is still linear.
  - Peaks: at most 5.49× the file's size for one-name nestings (`build/probes/peaks.py`),
    3.21× for a name each, and 1.8–3.3× for the stray-tag shapes (`peaks2.py`, `p5.py`).
  - The suite's bound is 8×.
- **Still standing from iterations 7–9:** hold writes scale with distinct holds; an
  unclosed leaf laid out on its own line keeps that line break; `</STMTTRN x>` is read
  past; Unicode white space around a value read through `text()` is trimmed; a malformed
  record start tag makes no intact record; an unescaped `<` before a letter refuses the
  file; `<![CDATA[` is read as markup; a marked `STMTTRN` inside `INVSTMTRS` gives a hold
  with no identity; an empty marker element counts; `<!-->` runs to the next `-->`.
- **Resolved from v9:** "Closing-tag approximations past the limit". Matching is now exact,
  so `opaque` and `covers` no longer hang over an element's later levels.

## Self-review against the AGENTS.md rubric

- *Money*: no arithmetic touched. Closings are integer cents, as before.
- *Ledger writes*: none. `propose` never writes the ledger.
- *Admission*:
  - an intraday `DTASOF` on any stated balance now rejects the whole statement and stages
    nothing, as 0005 says;
  - nesting past 40 levels still rejects the whole file with the fixed reason;
  - the hold scan no longer loses a marker to a stray closing tag.
- *Idempotency*: line keys, checksums and `hold_id` are unchanged.
- *Double-booking*: only tightened. An intraday-dated balance can no longer make a
  statement look like coverage, which would let a later one skip the missing-statement
  rule.
- *Abstention erosion*: none. Both fixes add rejections or holds, and remove none.
- *Boundary*: no new dependency. The parser still uses the standard library only: this
  iteration adds `from array import array` (`statement_source.py:102`) and drops
  `import sys`. Admission reaches staging only through `Store`.
- *Failure granularity*: both rejections are one file's (exit 7). The other files of the
  call proceed; the in-one-call test shows it.
- *Documents, Out-of-scope rows*: untouched.
- *Privacy*:
  - reasons are fixed text;
  - fixtures are invented (`ACCT-0001`, `ACCT-0010`, `XWRAP`, `N1234`);
  - a grep of the patch's 8,304 added lines finds no IBAN-shaped string, no institution or
    converter-plugin name, and no personal name or home path.
- *Licence*: no new dependency.
- *Deferrals*: the interim rejections stand as accepted until #161/#31. Nothing new is
  deferred.
- *Reviewer protocol*: DCO is publish's (nothing committed here). No settled deferral is
  reopened. Nothing is out of scope.

## Housekeeping

- Scratch files are all in the worktree's git-ignored `build/` (`git check-ignore`
  confirmed), and none is in the patch:
  - snapshots and variants: `v9tree/src` (base + v9's `src/` hunks) and `chaintree/src`
    (the fixed-chain variant);
  - diffs: `patch-v10.diff` (= bundle `patch.diff`), `patch-after-verify10.diff`
    (`cmp`-identical) and `parser-v9-to-v10.diff`;
  - probes: `probes/p1.py`–`p8.py`, `peaks.py`, `peaks2.py`, `diff.py`, `diffv9.py`,
    `markers.py`, `show.py` and `chainvariant.py`, and the `probes/sample-*.ofx` files
    `diff.py` writes for each kind of loss;
  - logs: `gate.log` (the failed run, before the `sys.intern` fix), `gate2.log`,
    `test-3.12.10.log`, `test-3.13.10.log`, `verify10.log`, `collect10.log`,
    `tmtouch10.log` and `red-vs-v9.10.log`;
  - `touched10.txt` and `added10.txt`;
  - `tmp-index`, a scratch index (`GIT_INDEX_FILE`) on which `git apply --cached --check`
    confirmed that `patch.diff` applies cleanly to `bc4cc46`.
- **One deviation.** Early in this iteration I ran `rm -f build/probes/sample-*.ofx` on
  scratch files I had just written into the worktree's `build/probes/`. Cleanup is the
  harness's, so I should not have; nothing else was removed.
- The worktree's own index was used only for `git add -N` of the four new files while
  diffing, then reset. Its content is unchanged.
- No `git stash` was used.

## For publish

- **Behaviour changes:**
  - a stated balance other than the closing one (`AVAILBAL`, a money `BALLIST` entry)
    whose `DTASOF` carries a time of day now rejects the statement, "intraday cutoff not
    supported", as the closing balance's always did;
  - past the 40-level nesting limit, closing tags are matched exactly, so a stray closing
    tag after a nesting in a record no longer hides its correction marker, and a decoy
    amount in junk is never read as a balance's;
  - tag names are no longer interned.
- **No new refusal reason and no API change** since iteration 9.
- **Questions for the human**, carried from iteration 8: should `ENCODING:utf-8` (lower
  case), or `ENCODING:UTF-8` with a `CHARSET` other than `NONE`, be accepted? Both are
  still refused.
- **Milestone-3a questions.** The PR body must list them (0005 "Milestone 3a: what v1
  answers conservatively (D3 of #160)"). The bullet on stated balances now says each
  one's `DTASOF` is held to the intraday rule (`0005-beancount-ledger.md:3716-3717`).
- Nothing was pushed and no PR was opened.
