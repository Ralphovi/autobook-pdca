# Result — issue 29 / linkage-backtest-report

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: This is missing functionality, not a regression: nothing measures whether linked bills shrink the residual. `src/autobook/pipeline/trial.py:22-23` says `run_trial` "is still the stub for the rest of the trial tooling (rule builder, assistant detector, pack validator, linkage backtest)". Ch.9 row 4 (`docs/design/architecture/09-build-order-and-roadmap.md:47`, D0 + D2) is `planned`. Proposal 0002 §8 *D2* defines the report, and it is the decision point on which proposal 0002 is accepted or reworked. The pieces exist once this run's earlier waves land: the corpus (`autobook export`, #26, merged `df91385`), the rolling-origin kNN (`trial.backtest`, `trial.py:284`), the paperless reader and fake (#27), and the bill matcher (#28).
- Success criterion: A new gate-run test module, `tests/test_linkage.py`, passes with the patch applied. It uses a **hand-built synthetic corpus** (invented memos, `autobook.contracts.CorpusRow`) and #27's in-memory fake reader with **planted bills**. Every name this patch adds to `autobook.pipeline.trial` is reached **inside the test function bodies**. `from autobook.pipeline import trial` at module level is fine, since the module exists on the base. Fixtures must not touch new names (see Falsifiability). The tests assert:
  **(1) The planted numbers.** The report function runs with an explicit window, currency, type names, field name and kNN thresholds, and with **no** confirmed associations (proposal 0002 §4.4: historical links use amount and date alone, so every pair is `weak`). Its report holds **exactly** the counts the fixture plants, written as literals in the test:
  - `rows`; `paired` (linked + weak); `ambiguous`; `none`; and the three rates, each count / `rows`;
  - the same four counts per calendar month;
  - the **lag** histogram: for every paired row, `post_date − created` in whole days, signed, as `{lag: count}`;
  - the reader's skip counts by reason, and the number of checksum duplicates dropped;
  - the **visibility probe** count (#27) for allowed types = bill types ∪ credit-note types;
  - the **residual block**, over the rolling-origin test months as `trial.backtest` defines them (every month after the first; history = rows dated before the month's first day; the gated kNN of `trial._knn_outcome`). It holds the number of rows the kNN **abstains** on. Of those, it holds how many gained a pair, split **four** ways: the bill has no correspondent; the correspondent has **no pair in an earlier month**; the correspondent's dominant token, derived **only from pairs in months before the row's month** (the same dominant-token rule as the association block), **agrees** with the row's token; it **disagrees**. The split uses no future data: it is the history rule of the backtest applied to associations. The fixture plants one correspondent whose earlier-month pairs disagree with a later abstained row's token while its pairs over all months agree, so a split derived from all months gives a different count and fails the test. The block carries `"residual_basis": "knn_abstentions"`, and the test asserts it. Rule tiers (creditor IDs, the ambiguity flag, memo rules) do not exist yet, so this is a **proxy** for proposal 0002 D2's "rows that 0001's cascade would abstain on". The report and ch.5 say so in those words;
  - the **association block**. For every correspondent with at least one pair over the whole corpus, its *dominant* token is its most frequent paired token, with ties broken by the smallest token in code-point order. Its *agreement* is dominant pairs / pairs. The block holds the number of correspondents and pairs per agreement band, using `trial.BANDS` edges. It is labelled as derived from all months, future included: an upper bound, like `upper_bound` in the backtest report.
  **(2) Batches as a monthly run sees them.** Rows are matched one calendar month at a time in date order. A bill paired in an earlier month is passed to #28 as *already linked* in later months. The fixture plants one bill that two months' rows could each take. It is counted paired once, in the earlier month.
  **(3) Counts only.** The report serialised with `json.dumps` contains none of the fixture's memos, tokens, account components, amounts (as cents or as decimal text), ISO dates, document ids, correspondent ids or type names. The test checks each value's string form against the JSON text. Allowed: counts, rates, versions, thresholds, window days, the currency code, lag days and `YYYY-MM` month labels, as in the backtest report.
  **(4) The command line.**
  - `trial.main(["linkage", …])`, with the Secret Service lookup and the live-client constructor monkeypatched to return a token and the fake, writes the same report to `--out` and returns 0.
  - With either of them patched to raise #27's **unreachable** error, it returns non-zero, writes **no** report, and its standard error names the error kind ("unreachable") but never the token or the URL's path or query.
  - A missing required flag is argparse's own refusal. `trial.main` calls `_parser().parse_args(argv)` bare (`trial.py:443`), so it **raises** `SystemExit(2)` and does not return 2. That path stays unchanged (do not wrap `parse_args`, because that would change `backtest` too). The test uses `pytest.raises(SystemExit)`, checks the code is 2, and asserts that stderr names `--paperless-url`, a flag only `linkage` has, as required. On the reverted tree argparse says "invalid choice" instead, so the test is red.
  - Every other invalid input is refused by the command's **own code after parsing**, not by an argparse `type=`. `main` **returns** 2 with its own `_fail`/`_refused` message and writes no report. The inputs are a negative window, overlapping bill and credit-note types, and a corpus file that is not a `corpus` contract.
  - Before any refusal, it **neither** calls the lookup **nor** constructs the client; both are patched to fail the test if called.
  - Every CLI test asserts something only the new command produces, such as its own message or the report's `"report": "linkage"`. Argparse's own "invalid choice" exit 2 on the reverted tree must not pass them.
  **(5) Backtest untouched.** `tests/test_backtest.py` passes unmodified, and `trial.backtest`'s report keys and values are unchanged.
  With the production change reverted, every test in `tests/test_linkage.py` fails; with it applied, all pass.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Add the **linkage backtest** to `src/autobook/pipeline/trial.py`.
  **The report function.** Its inputs: a `CorpusContract`, a `Normaliser`, a `PaperlessReader`, `currency`, `before_days`/`after_days`, the bill and credit-note type names, the monetary field name, and `max_distance`/`min_margin`. It returns the report as a `dict`: `"report": "linkage"`, its own `report_version` (1), `normaliser_version`, the thresholds (with `half_life_days`), the window, the currency, and the blocks of criterion (1).
  - *Rows to the matcher.* Each corpus row becomes a #28 bank row: its key (the row's position), `amount_cents`, `sign`, `post_date`, the normalised token (as `classifier.index_rows` normalises it), and the **given** `currency`. The `corpus` contract carries no currency. Multi-currency corpora are out of scope (the FX milestone), so ch.5 says that the report assumes one currency.
  - *Batches.* Calendar months in date order, with earlier pairs passed as already linked (criterion 2). No confirmed associations.
  - *kNN.* Reuse the backtest's month loop semantics and `_knn_outcome`. Refactoring the internals is allowed only if `trial.backtest`'s output stays identical and `tests/test_backtest.py` stays green unchanged.
  - *The probe and the skip counts* come from #27's reader. The duplicate count comes from #28's reader function, and so does each paired bill's `created` and correspondent id: #28's brief makes that function return the deduplicated bills it matched against.
  - *Residual split.* The association used for a test month is derived from the pairs of earlier months only (criterion 1). The all-months association block is a separate, labelled upper bound.
  Update the module docstring (`trial.py:1-26`) and `__all__`.
  **The command.** `python -m autobook.pipeline.trial linkage` takes:
  - `--corpus`, `--out`, `--max-distance`, `--min-margin` and `--normaliser-dir`, as `backtest` does;
  - `--currency`, `--before-days`, `--after-days`;
  - `--paperless-url`;
  - `--bill-type` and `--credit-note-type` (each repeatable, at least one bill type);
  - `--total-field`.
  Every input is checked first; only then does it read the token through #27's Secret Service lookup and construct #27's live client. It writes nothing on any failure. Failure messages name the kind of error and never echo values, tokens or URLs (`trial._fail` / `_refused`, `trial.py:411-438`). A refused input exits 2, as `backtest` does. A paperless error (unreachable, refused, audit-log-disabled) or a secret error also exits non-zero. Use 2 provisionally, as `trial.main` does for every refusal, and do not claim proposal 0005 §4.3's codes 3–7.
  **Docs currency (same PR):**
  - ch.5, the trial tooling (`05-building-block-view.md:676-700`): "Built so far" gains the linkage backtest and its method: every block of criterion (1), the batch rule, the single-currency assumption, the history-only residual split, and that the residual is **kNN abstentions, not 0001's full cascade**.
  - ch.5, the command table (`:953`): add `autobook trial linkage …` (*Linkage backtest, proposal 0002 D2*, reads paperless). Update `:973-975`: the command runs as `python -m autobook.pipeline.trial linkage` for now. Update `:38-39` too: the overview says that only the backtest runs as `python -m autobook.pipeline.trial backtest`.
  - ch.6 §6.6 (`06-runtime-view.md:401-420`): the command line.
  - ch.9 row 4 status: the client, the matcher and the report are built; the D0 checks and the report on real data are the human's run.
  **Out of scope:**
  - the human's run over real data and recording its numbers or decision in proposal 0002;
  - choosing window defaults;
  - deriving *confirmed* associations, or any association file;
  - document history and tag provenance;
  - moving the command under `autobook trial`;
  - rule mining (R1);
  - any change to `trial.backtest`'s report;
  - any change to #27's or #28's modules, beyond what a defect found while using them forces. Any such change must be named in build-notes;
  - any real memo, name, amount or document in a fixture.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (33 of 33 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/bill_matcher.py src/autobook/pipelin
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #29’s read-only linkage backtest and CLI for measuring how many rolling-origin kNN abstentions gain a bill.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by all affected paths before sign-off. The brief records path history for `trial.py` and `test_linkage.py` and a repository-wide closed-PR check. The supplied target has one synthetic commit and no remote or PR refs, so merged and closed/rejected work cannot be independently checked by path. `brief.md:91` |
| C2 Reproduction (red pre-fix) | PASS | With tracked production changes stashed and the added tests retained, all 33 linkage cases ran and failed with zero setup or collection errors. The required-flag case checks the linkage-specific argparse refusal. `tests/test_linkage.py:570`, `gate-logs/C4-verify.log:4130` |
| C3 Change | NEEDS-HUMAN | Decide whether to extend atomic replacement to the existing `backtest` CLI. Both versions returned 0 for a symlinked `--out`, but the patched version replaced the link and left its destination stale. `src/autobook/pipeline/trial.py:800`, `src/autobook/pipeline/trial.py:880`, `brief.md:28` |
| C4 Verification (red→green) | PASS | Restoring the patch passed all 33 linkage and 21 unchanged backtest tests. The frozen CI log records 741 passes and the Docker log records 761 collected tests. `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The planted cases distinguish a later-month pair, same-month association leakage, and future association leakage from the intended month-by-month result. The all-month association numbers are labelled as an upper bound. `tests/test_linkage.py:248`, `tests/test_linkage.py:291`, `src/autobook/pipeline/trial.py:583`, `src/autobook/pipeline/trial.py:646` |
| T1 Structure | PASS | The synthetic fixture exercises the public report and CLI while keeping the new names out of collection and fixture setup. The planted assertions independently check the full report. `tests/test_linkage.py:72`, `tests/test_linkage.py:183`, `tests/test_linkage.py:209` |
| T2 Shape | PASS | The threat model covers the new CLI caller, read-only client and aggregate output. The synthetic privacy test checks the serialized report for input identifiers and values, and the unchanged import-boundary tests passed. `target/.oss-scanner/threat_model.md:76`, `tests/test_linkage.py:335`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The synthetic CLI wrote the expected JSON and preserved an existing linkage report when a 64-byte file limit forced a partial write. The test also checks that no temporary report remains. `tests/test_linkage.py:425`, `tests/test_linkage.py:445` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Reject a deterministically unusable output path before credential handling. With a filename one byte beyond the filesystem limit and a writable parent, linkage called both credential lookup and client construction before returning 2. `src/autobook/pipeline/trial.py:779`, `src/autobook/pipeline/trial.py:827`, `tests/test_linkage.py:635` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the real corpus shows enough residual benefit to proceed with proposal 0002. The CLI evidence uses a fake reader and stubbed Secret Service lookup, so the real paperless-ngx visibility and the live `secret-tool` path remain for the attended run. `tests/test_linkage.py:400`, `docs/design/architecture/09-build-order-and-roadmap.md:47` |

### Verification details

- The supplied target matched the patch, and the patch was restored after the reruns. The linkage, backtest, matcher and import-boundary tests passed together (99 tests). Ruff formatting and lint, mypy, spelling, the documentation checks and the runtime licence scanner passed locally.
- The sandbox denied AF_INET sockets in 100 existing paperless cases during the broader host rerun, leaving 641 passes. It also denied Docker daemon access. The frozen CI log shows the paperless module passed in the full host suite, and the Docker log shows successful collection in the built image. The Docker gate exercised imports. `tests/test_paperless.py:115`, `gate-logs/C4-ci.log:62`, `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`
- The `backtest` output probe used an empty valid corpus and `report.json` symlinked to a file containing `{}`. Before the patch the symlink remained and its target held the report. With the patch the symlink became a regular file and its original target retained `{}`. The overlong-filename probe used the synthetic corpus and fake reader, observed `lookup` and `client` in that order, then exit 2 with no report. `src/autobook/pipeline/trial.py:800`, `src/autobook/pipeline/trial.py:827`, `tests/test_linkage.py:400`

### Attended validation

From the installed checkout, set the shell variables below to the single-currency corpus export, explicit thresholds and window, and the intended paperless-ngx configuration. Use the Secret Service entry for `service=autobook` and that base URL without a trailing slash. Add `--credit-note-type "$CREDIT_NOTE_TYPE"` when configured. `src/autobook/pipeline/paperless.py:373`, `docs/design/architecture/06-runtime-view.md:455`

```bash
python -m autobook.pipeline.trial linkage \
  --corpus "$CORPUS" --out "$REPORT" \
  --max-distance "$MAX_DISTANCE" --min-margin "$MIN_MARGIN" \
  --currency "$CURRENCY" --before-days "$BEFORE_DAYS" --after-days "$AFTER_DAYS" \
  --paperless-url "$PAPERLESS_URL" --bill-type "$BILL_TYPE" --total-field "$TOTAL_FIELD"
```

Check that the report contains only the expected aggregates, review skip counts and the visibility probe against the intended account access, then assess `residual.paired / residual.abstained` when there are abstentions. Use the earlier-month agreement split when deciding whether the measured share justifies proceeding. `docs/design/architecture/05-building-block-view.md:904`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:562`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 29 / linkage-backtest-report (iteration 2)

**Verdict: I tried to refute the fix and could not.** I found no concrete failing input
in the production path. Two scope notes for the human are below. The red→green evidence
holds.

## Evidence (red→green)

- **Not re-run locally.** The sandbox's `python3` has no scikit-learn, so I judged the
  frozen `gate-logs/C4-verify.log` instead. This is a toolchain gap, not a refutation.
  The log shows 33 passed with the fix and 33 failed without it, with 0 setup or
  collection errors.
- **Every red is for the right reason.** I checked each failure:
  - The report tests fail on `AttributeError: … no attribute 'linkage'`, reached from
    the test body through `_report` (`tests/test_linkage.py:183`), not from a fixture.
  - The CLI tests fail on `SystemExit: 2` from argparse's "invalid choice". None of them
    accepts that as a pass: each asserts `return == 0/2` plus the command's own stderr
    text or `"report": "linkage"`.
  - `test_cli_a_missing_flag_is_argparses_refusal` passes `SystemExit(2)` on the
    reverted tree but fails on the `--paperless-url` stderr assertion
    (`gate-logs/C4-verify.log:1837`). That is exactly the falsifiability the brief asks
    for.
- **The tests exercise the production path, not a copy.**
  `test_the_residual_is_what_the_backtest_abstains_on`
  (`tests/test_linkage.py:274-284`) checks `abstained` against the real `trial.backtest`
  kNN strata.
- **The planted numbers catch each mutation I tried:**
  - *Same-month leakage into the residual association.* Moving the update at
    `src/autobook/pipeline/trial.py:597-602` above the split at `:583-595` changes
    `agrees`/`disagrees`. March's RADWERK row would tie `{ZOO…:1, RADWERK…:1}` and go to
    "agrees", and February's NEU rows would leave `no_earlier_pair`.
  - *An all-months split.* This flips the planted RADWERK/WECHSEL case
    (`tests/test_linkage.py:251-253`).
  - *Dropping `already_linked`.* `test_an_earlier_month_takes_the_bill_two_months_could`
    goes red.
  - *A sign flip on the lag.* The `-3` and `-2` keys catch it.

## Attempts on the fix

I attempted each of these and **could not refute** any of them:

- **Overflow from a huge window** (`--before-days 99999999999`). The matcher works on
  ordinals and clamps the range (`src/autobook/pipeline/bill_matcher.py:372-374`,
  `:487-492`). No `OverflowError` escapes `main`.
- **NaN or inf thresholds** reaching `json.dumps(allow_nan=False)` uncaught at
  `trial.py:793`. `KnnIndex.build` refuses them first (`classifier.py:327-334`, the
  chained comparisons are false for NaN), and that check runs before the token
  (`trial.py:461`, `:817`).
- **An empty token or a bad row aborting the run after credential use.** `BankRow`
  allows an empty token, and the corpus contract already enforces `amount_cents >= 1`
  (`contracts.py:119`). Both match `bill_matcher.py:165`/`:171`.
- **The URL, token or a value leaking through stderr.** `_refused` passes on only a
  `_FIELD`-shaped location whose root is in `_SETTINGS`/`_THRESHOLDS`
  (`trial.py:761-765`). The URL refusals are tested with a query, userinfo and a
  non-http scheme before the token (`tests/test_linkage.py:603-605`).
- **Input checks running after credential work** (carried forward from iteration 1).
  `check_base_url` and `_check_out` now run before `lookup_token`
  (`trial.py:827-829`). The unreachable test runs with the real URL check active
  (`tests/test_linkage.py:471-485`).
- **A truncated report** (carried forward). It is fixed by the temp-file-then-replace
  write (`trial.py:786-804`) and covered by the `RLIMIT_FSIZE` test.
- **Band edges.** `_agreement_bands` uses the same `bisect_right` rule as `_bands`
  (`trial.py:491` vs `:253`).
- **Privacy of the report.** The report carries only counts, versions, thresholds,
  window days, the currency, lag keys and `YYYY-MM` labels (`trial.py:604-652`). The
  test checks memos, tokens, accounts, amounts in both forms, ISO dates, document IDs,
  correspondent IDs and type names.

## Findings

- NEEDS-HUMAN [human] — **This PR changes two upstream modules, against the brief's
  "beyond what a defect … forces; must be named in build-notes" rule.** I can't see
  build-notes, so I can't confirm the builder named these changes.
  - `src/autobook/pipeline/bill_matcher.py:107-111,208-209,557-558` relaxes #28's
    `MatchConfig` contract: `credit_note_types` was a required non-empty tuple and may
    now be empty, with the second query skipped.
  - `src/autobook/pipeline/paperless.py:361-367` adds a new public API to #27,
    `check_base_url`, and adds it to `__all__`.

  Both are plausibly forced. The brief makes `--credit-note-type` optional, and the
  carry-forward T5 finding asked for URL checks before the token. Still, both widen
  #27's and #28's APIs in #29's PR. The new matcher behaviour is tested only indirectly,
  through `tests/test_linkage.py:313-320`; nothing in `tests/test_bill_matcher.py`
  covers an empty `credit_note_types`. A human should confirm that these upstream
  changes are acceptable in this PR.
- (Informational, not NEEDS-HUMAN.) **The `backtest` command's output file changes, not
  just `linkage`'s.** `main` now writes `backtest`'s report through `_write_report`
  (`trial.py:879-882`) instead of `Path.write_text`. Two things change:
  - The report is created by `tempfile.mkstemp`, so it is now mode `0600` instead of
    following the umask (usually `0644`).
  - A `--out` that is a symlink is now replaced instead of written through.

  The brief's criterion (5) holds: the report's keys and values are unchanged and
  `tests/test_backtest.py` is untouched. The change also arguably helps privacy and
  atomicity. Even so, it is a visible behaviour change to the command the brief puts
  out of scope, and the docs don't mention it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue 29, linkage-backtest-report

**Attacker-reachable inputs this diff touches:** paperless-ngx metadata (threat model, "Where untrusted input enters" item 7: totals, `created` dates, correspondent IDs, the document list) that #27's reader returns and #28's matcher pairs; and the counterparty memo text inside the corpus export (item 1), which reaches the report only as normalised tokens. The CLI arguments (`--paperless-url`, the type names, `--out`) are the user's own settings, so they are trusted. Getting them wrong is at most Low ("reachable only through a misconfiguration the user made"). The Secret Service token is a protected asset, not an input.

## Findings

No finding at Critical, High or Medium. One Low note, which needs no action:

- **Low (informational, no NEEDS-HUMAN):** `src/autobook/pipeline/bill_matcher.py:208-209` and `:557-558`. The matcher now accepts an empty `credit_note_types` and then skips the second query. The input is the paperless document list, which a document author controls. A credit note whose checksum equals a bill's can no longer turn that invoice into a conflict, because the credit note is never read. Example: a bill and a credit note with the same checksum, run with no `--credit-note-type`, give one consistent invoice that can pair. This is the documented Known gap "What the bill matcher cannot see" ("what the read does not return, the matcher cannot see"). The patch adds the user's own configuration as one more way to reach that gap. Today the only caller is the backtest, which writes no link, so at worst the counts are skewed. The relaxation is needed because the brief makes `--credit-note-type` optional. The docstring at `:181-183` states the consequence, and `test_no_credit_note_type_is_a_valid_setting` covers it. When #41 starts writing links, whoever builds it should decide whether "no credit-note type" stays a valid setting. It is not filed here because this patch writes no link.

## What I checked (no finding)

- **The ordering found in round 1 is fixed.** `trial.py:_run_linkage` (lines ~808-836) checks the numbers, the `MatchConfig` and the currency regex, then `paperless.check_base_url` (`paperless.py:361`, the same `_base_url` the client uses), then `_check_out`. Only after all of that does it call `lookup_token` and construct `PaperlessClient`. `test_cli_refuses_an_input_before_it_reads_the_token` uses `_forbid` and covers a query-bearing URL, userinfo in the URL, an `ftp:` scheme, negative windows, overlapping types and a bad currency. `test_cli_refuses_a_report_path_it_cannot_write_before_it_reads_the_token` covers a missing parent and an `--out` that is a directory. These tests cover the hostile cases as well as the friendly path.
- **The token and URL stay out of stderr.** `trial.py:750-765` (`_refused`) prints only the exception type, plus a leading field path when that path's root is in `_SETTINGS` or `_THRESHOLDS`. The client's error texts that carry a value, such as "paperless could not be reached (…)" and the secret-tool failure, have no `_FIELD`-shaped location, so nothing from them is printed. `test_cli_unreachable_paperless_writes_nothing` plants the token, a URL path and a query inside the error text, and asserts the exact stderr line for all three failure points (lookup, client constructor, first query).
- **The report is private.** The report holds counts, rates, versions, thresholds, window days, `lag_days` keys (integers), `YYYY-MM` labels, `SkipReason.value` enum names and the currency. The currency is the one caller string the report repeats, and it is forced through `[A-Z]{3}` (`trial.py:106`). Correspondent IDs and tokens exist only in the local `associations` Counter and never reach the dict. `test_the_report_holds_no_personal_data` checks each planted memo, token, amount, date, doc ID, correspondent ID and type name against the JSON text.
- **No float reaches money.** `BankRow.amount_cents` is the corpus's integer `amount_cents`. Floats appear only in rates and thresholds. A threshold of `nan` or `inf` is refused by `KnnIndex.build` (`classifier.py:331`: a NaN fails `0 <= x < 1`) before the token is read, so `json.dumps(allow_nan=False)` cannot raise after the network read.
- **Nothing but `--out` is written.** The CLI only issues `GET`s through #27's client. There is no link, no stamp and no staging or ledger write. `_write_report` (`trial.py:786-805`) creates the file with `mkstemp` in `out.parent` (mode `0600`, `O_EXCL`), calls `fsync`, then `os.replace`, and unlinks the temporary file on any `BaseException`. An existing `--out` survives a failed write: `test_cli_a_failed_write_leaves_the_earlier_report` forces this with `RLIMIT_FSIZE`. If `--out` is a symlink, the link itself is replaced and its target is left alone.
- **The match lookup is safe.** `bills[match.doc_id]` (`trial.py` in `linkage`) relies on #28 returning the lowest-ID bill of every consistent, unconsumed invoice (`bill_matcher.py:259-262`, `:518`). A paired `doc_id` therefore always has an entry, and the lookup has no `KeyError` path that could put a document ID into a traceback.
- **The residual split uses no future data.** The `associations` from a month's pairs are updated only after that month's residual split. Neither the matcher nor the split reads a stamp, history or document content.
- **The threat model is current.** `.oss-scanner/threat_model.md` now names the linkage backtest as the client's and the matcher's one caller, and describes its input-first ordering and its report-only write. This addresses the round-1 T2 finding, and `gate-logs/T2-threat-model.log` passes.
- **No new dependency.** `contextlib`, `os` and `tempfile` are in the standard library.

No NEEDS-HUMAN items.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by all affected paths before sign-off. The brief records path history for `trial.py` and `test_linkage.py` and a repository-wide closed-PR check. The supplied target has one synthetic commit and no remote or PR refs, so merged and closed/rejected work cannot be independently checked by path. `brief.md:91`
- [ ] C3 Change — Decide whether to extend atomic replacement to the existing `backtest` CLI. Both versions returned 0 for a symlinked `--out`, but the patched version replaced the link and left its destination stale. `src/autobook/pipeline/trial.py:800`, `src/autobook/pipeline/trial.py:880`, `brief.md:28`
- [ ] T5 Judgment — Reject a deterministically unusable output path before credential handling. With a filename one byte beyond the filesystem limit and a writable parent, linkage called both credential lookup and client construction before returning 2. `src/autobook/pipeline/trial.py:779`, `src/autobook/pipeline/trial.py:827`, `tests/test_linkage.py:635`
- [ ] Validation — fitness-to-purpose — Decide whether the real corpus shows enough residual benefit to proceed with proposal 0002. The CLI evidence uses a fake reader and stubbed Secret Service lookup, so the real paperless-ngx visibility and the live `secret-tool` path remain for the attended run. `tests/test_linkage.py:400`, `docs/design/architecture/09-build-order-and-roadmap.md:47`
- [ ] **This PR changes two upstream modules, against the brief's "beyond what a defect … forces; must be named in build-notes" rule.** I can't see build-notes, so I can't confirm the builder named these changes.
- [ ] **Criterion (4) "a missing required flag … returns 2" cannot be met by the current `main` without a change to the shared CLI.** `trial.main` calls `_parser().parse_args(argv)` bare (`trial.py:443`). Argparse handles a missing required flag by raising `SystemExit(2)`, so `main` never returns 2 for it. No precedent exists for this: every refusal test in `tests/test_backtest.py` (`:263`, `:276`, `:287`, `:307`, `:317`) gets past argparse. That leaves Do two options, both bad. (a) Wrap `parse_args` in `main`. That changes the `backtest` subcommand's behaviour too, which is a hidden second change against "any change to `trial.backtest`'s report" and criterion (5). (b) Test with `pytest.raises(SystemExit)`. On the reverted tree, "invalid choice" also raises `SystemExit(2)`, so this test only stays RED if it checks the "required" text on stderr. The same question applies to a negative window if it is checked by an argparse `type=`. The brief should say which mechanism it expects, and whether a change to `backtest`'s argparse path is allowed.
- [ ] **The residual block uses future data but carries no upper-bound label.** Criterion (1) labels only the association block as "derived from all months, future included: an upper bound". The residual block splits kNN-abstained rows by whether "the bill's correspondent's derived association **agrees** with the row's token". That derived association is the same all-months derivation, so the residual block's agree/disagree split also uses the future. The brief's own invariant says "Anything that does use the future is labelled an upper bound", and proposal 0002 calls this the "number that matters" (`sources/0002…md:572-574`) and the one the decision rests on. Either derive the association from each month's history only, or require (and test for) an upper-bound label on the residual split. As written, the criterion cannot fail when that label is missing.
- [ ] **"kNN abstains" stands in for "0001's cascade would abstain", and the brief never says so.** D2's "Done when" asks for "the share of rows that 0001's **cascade** would abstain on that gain a linked bill" (`sources/0002…md:572-573`). The cascade includes creditor-ID rules, the ambiguity flag (which forces `?` on rows like `AMAZON`/`PAYPAL` that the kNN may accept) and memo rules (AGENTS.md precedence table). Rule tiers don't exist yet (R1 is out of scope), so kNN-only is a reasonable proxy. But a human reading the report will decide proposal 0002 on this number. The brief should require the report (and ch.5's method text) to name the residual as *kNN abstentions, not the full cascade*. Otherwise the decision rests on a quantity other than the one D2 defines.
- [ ] **Both prerequisites are only PLANNED, and the criterion depends on their API details.** `dependency-state.json`: #27 and #28 both `"state": "PLANNED"`. Nothing paperless- or secret-related exists in the target (`grep paperless|secret` over `src/` finds nothing). The criterion needs #27 to provide reader skip counts **by reason**, a visibility-probe count, an in-memory fake, a monkeypatchable Secret Service lookup, a live-client constructor and an "unreachable" error kind. It needs #28 to provide a batch matcher with an *already linked* input and a reader function that reports checksum duplicates. The brief cites them only "as #27 lands them". If either lands without one of these, Do is stranded or forced into the "change #27's/#28's modules" exception. Before Do starts, confirm against #27's and #28's accepted briefs that each of these exists.
- [ ] **The docs-currency list misses one place that will be stale.** `docs/design/architecture/05-building-block-view.md:38-39` says "the backtest runs as `python -m autobook.pipeline.trial backtest`" next to the `autobook` command overview. Scope lists `:676-700`, `:953` and `:973-975` but not this line. Minor, but AGENTS.md makes docs currency a merge requirement for a new CLI command.
- [ ] Memos that normalise to an **empty token** count as agreement, and that inflates exactly the numbers proposal 0002 is accepted on. See `src/autobook/pipeline/trial.py:479` (`_dominant(tokens)[0] == token`), `:599` (`tokens[rows[position].token] += 1`, blank included) and `:482-491`. A concrete case I ran against the production `trial.linkage` with an empty normaliser:

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Reject a deterministically unusable output path before credential handling. With a filename one byte beyond the filesystem limit and a writable parent, linkage called both credential lookup and client construction before returning 2. `src/autobook/pipeline/trial.py:779`, `src/autobook/pipeline/trial.py:827`, `tests/test_linkage.py:635`. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
