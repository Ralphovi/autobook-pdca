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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (38 of 38 failed), green with it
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

Issue #29 adds a counts-only linkage backtest and CLI to measure how many kNN abstentions gain a bill match.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | D2 has measurable synthetic outcomes for matching, lag and residual coverage, with the real-data acceptance decision reserved for the human run. `brief.md:10`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:562` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, `linkage --help` exited 2 with `invalid choice` and all 38 tests failed in their bodies. `tests/test_linkage.py:210`, `gate-logs/C4-verify.log:4926` |
| C3 Change | PASS | The planned D2 report and CLI are present on the folded prerequisite base, including support for installations without a credit-note type and local URL validation before credential lookup. `src/autobook/pipeline/trial.py:498`, `src/autobook/pipeline/paperless.py:361`, `src/autobook/pipeline/bill_matcher.py:205` |
| C4 Verification (red→green) | PASS | All 38 linkage cases passed after restoring the patch, within 407 focused passes. The frozen full suite reported 746 passes and Docker collected 766 tests. `tests/test_linkage.py:210`, `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Protect the source export from an output-path mistake — when `--out` and `--corpus` named the same file, the CLI called lookup and client construction, returned 0 and replaced the input corpus with aggregate JSON. `src/autobook/pipeline/trial.py:809`, `src/autobook/pipeline/trial.py:873`, `src/autobook/pipeline/trial.py:902` |
| T1 Structure | PASS | The linkage measurement shares the established rolling-origin history and exact-cent matcher, so the two reports can use the same classification and pairing rules. `src/autobook/pipeline/trial.py:205`, `src/autobook/pipeline/trial.py:535`, `src/autobook/pipeline/trial.py:585` |
| T2 Shape | PASS | The threat model covers the new paperless caller and local report. The synthetic privacy test checks JSON for row and document identifiers and values, and the CLI tests confirm redaction of upstream error text. `.oss-scanner/threat_model.md:76`, `tests/test_linkage.py:336`, `tests/test_linkage.py:502`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The planted cases exercise the month boundary and a residual split that would change if future pairs were used. A forced partial write also preserved the existing report. `tests/test_linkage.py:249`, `tests/test_linkage.py:292`, `tests/test_linkage.py:446` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Preserve existing `backtest` output behavior — the pre-fix CLI updated the destination of a report symlink. With the patch the same invocation returned 0 after replacing the symlink itself, leaving readers of the destination with stale data. `src/autobook/pipeline/trial.py:809`, `src/autobook/pipeline/trial.py:907`, `src/autobook/pipeline/trial.py:933` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide from the real-data run whether bill coverage and history-only agreement justify proceeding with proposal 0002 — the linkage tests used the in-memory reader and substituted Secret Service lookup, so the actual corpus, paperless view and credential store remain unexercised for D2. `tests/test_linkage.py:426`, `docs/design/architecture/09-build-order-and-roadmap.md:47` |

- The local rerun also passed pinned Ruff and mypy, documentation lint, link and ADR checks, typos and 52 licence-checker unit tests. The sandbox denied loopback sockets and Docker daemon access. The frozen logs show the paperless unit tests passing in the full host suite, the runtime licence audit reporting zero problems and the Docker collection passing. `gate-logs/C4-ci.log:62`, `gate-logs/C4-ci.log:82`, `gate-logs/C4-testenv-collect.log:42`
- Compared the `backtest()` report from the same planted corpus before and after the patch and got identical JSON values. The symlink probe exercised the CLI with the same arguments on both trees. The corpus-overwrite probe used the existing synthetic corpus and fake reader. `tests/test_linkage.py:73`, `src/autobook/pipeline/trial.py:337`, `src/autobook/pipeline/trial.py:932`
- Checked merged history on `main` for all eight changed paths and inventoried the closed PRs. `trial.py` last changed in `66b0732`, `tests/test_linkage.py` has no merged history, and all 41 closed PRs were merged. The two open prerequisite PRs overlap in the supporting modules and documentation, consistent with the brief's merge order. [Trial history](https://github.com/Ralphovi/autobook/commits/main/src/autobook/pipeline/trial.py), [closed PRs](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed), [Paperless client](https://github.com/Ralphovi/autobook/pull/147), [bill matcher](https://github.com/Ralphovi/autobook/pull/148)
- For the human D2 run, use the `python -m autobook.pipeline.trial linkage` invocation in the runtime guide with a real corpus export, a separate `--out` path and the read-only Paperless credential in Secret Service. Check `documents.outside_types` against expected visibility, then assess `residual.paired` against `residual.abstained` and inspect the history-only `residual.split` before deciding on proposal 0002. `docs/design/architecture/06-runtime-view.md:455`, `src/autobook/pipeline/trial.py:630`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 29, linkage-backtest-report (round 3)

**Verdict: I could not refute the core fix.** The linkage report, the month batching, the history-only residual split, the privacy guarantee and the command's refusals all held. Two side effects of the atomic report write are real. One of them is a scope decision for the human (raised to §6).

## The evidence

- I re-ran the tests on the patched tree with the instance venv: `tests/test_linkage.py` and `tests/test_backtest.py` gave **59 passed**. `gate-logs/C4-verify.log` shows the red side: **38 of 38 failed** with the production hunks reverted, with 0 setup errors and 0 collection errors. Every new name is reached through `trial.` inside a test body.
- The tests exercise the production code, not a copy of it:
  - `tests/test_linkage.py:213` compares the **whole** report as a literal dict.
  - `tests/test_linkage.py:289` cross-checks `abstained` against the real `trial.backtest`.
  - The CLI tests patch the module attributes `paperless.lookup_token` and `paperless.PaperlessClient`, which `src/autobook/pipeline/trial.py:874-878` calls through.
- I checked by hand that the tests catch three wrong implementations:
  - Updating `associations` before the residual is judged in the same month would turn the two same-month NEU rows from `no_earlier_pair` into `disagrees`.
  - Splitting on all months would move RADWERK's March row from `disagrees` to `agrees` (the comment at `tests/test_linkage.py:258`).
  - Passing `already_linked=()` per month would break `tests/test_linkage.py:301-307`.
  The exact-dict assertion catches all three.

## Attempts that failed (no defect found)

- **Non-finite thresholds and huge windows:**
  - `--max-distance inf`, `--max-distance nan` and `--min-margin nan` are refused before the token is read, with exit 2 (`trial.py:856-870`).
  - `--before-days 10**12` and `--after-days 10**12` do not overflow, because `bill_matcher.py:487-492` and `:375-378` work on ordinals. The run completes with exit 0.
- **A missing report bill:** `pairs[position] = bills[match.doc_id]` (`trial.py:576`) cannot raise `KeyError`. `doc_id` is always `invoice.document_ids[0]`, the representative (`bill_matcher.py:425`), and the only invoices left out of `batch.bills` are consumed ones, which are never candidates (`bill_matcher.py:390`).
- **Bands and privacy:**
  - The band edges agree with the backtest's `bisect_right` (`trial.py:492` vs `:254`).
  - The currency is the only caller string the report repeats, and it is held to `[A-Z]{3}` (`trial.py:107`, `:451`).
  - The location of a paperless refusal is filtered through `_SETTINGS` (`trial.py:727-738`, `_refused` at `:751`), so a URL or token never reaches stderr.

## Findings

- NEEDS-HUMAN [human] — **`backtest`'s command line changed, not just `linkage`'s.**
  - `main` now sends every subcommand through `_ReportFile` (`src/autobook/pipeline/trial.py:890-897`, `_ReportFile` `:780-818`, `:933`). The base used `args.out.write_text`.
  - Three cases that worked on the base now behave differently (all checked):
    1. `backtest --out /dev/null` (or `/dev/stdout`) now **returns 2**, with "cannot write the report: PermissionError", because `mkstemp` cannot create a file in `/dev`.
    2. An existing report that is writable, in a directory that is not, now **returns 2**. The base overwrote it.
    3. A symlinked `--out` is now **replaced by a regular file**, and the symlink's target is left stale. The base wrote through the link.
  - The report's mode is also now forced to `0600`. The base gave whatever the umask gave.
  - The report's keys and values are unchanged, so criterion (5) holds as worded. But the brief says "Backtest untouched" and lists "any change to `trial.backtest`'s report" as out of scope. ch.6 (`06-runtime-view.md`, the added lines at `:441-443`) documents the move but not these new refusals.
  - The human should decide whether to accept atomic writes as an improvement to `backtest`, or have the builder limit `_ReportFile` to `linkage`.
- **Low, advisory, not raised to §6: a killed run leaves a file beside `--out`.**
  - `_check_out` reserves the temporary file **before** the token is read and keeps it open for the whole paperless read (`trial.py:821-848`, the reserve at `:844`, the lookup at `:874`).
  - `discard` runs only from a `finally` (`trial.py:896-897`). SIGTERM, which is how a driver timeout usually stops a process, skips it.
  - Checked: SIGTERM during `reader.bills` left a zero-byte `.report-XXXX.tmp` (mode 0600) in `--out`'s directory, with exit 143. That conflicts with "writes nothing on any failure".
  - Possible fix: create and unlink the file during the check, and create it again at write time. A write that then fails is already handled.
- **Scope note, not raised to §6: the patch edits two upstream modules.**
  - #27's `paperless.py` gains a public `check_base_url` (`src/autobook/pipeline/paperless.py:361-367`).
  - #28's `bill_matcher.py` now accepts an empty `credit_note_types` (`src/autobook/pipeline/bill_matcher.py:107-112`, `:208-209`, `:557-558`).
  - Both look forced: the brief makes `--credit-note-type` optional, and round 1's T5 finding required the URL check before the token lookup. Neither has a direct test in its own module (`tests/test_bill_matcher.py`, `tests/test_paperless.py`); the only coverage is through `tests/test_linkage.py:323-330` and the CLI.
  - The brief requires such changes to be named in `build-notes.md`, which I was not given. I could not confirm that they are.

## Housekeeping

My probes ran with `python -I`, and `-I` ignores `PYTHONDONTWRITEBYTECODE`. They therefore left git-ignored `__pycache__/` directories in the sandbox's `target/` copy. Nothing tracked changed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue 29 / linkage-backtest-report

**Untrusted inputs this diff touches:** paperless-ngx metadata (threat model entry 7: totals, `created` dates, correspondent IDs, the document list, and duplicate copies) through #27's reader into #28's matcher and the report. Corpus memo tokens (entry 1, counterparty text) reach the kNN and the in-memory association counters. Neither reaches the report. The CLI flags and the Secret Service token belong to the user and count as trusted, but the "What must hold" privacy property still covers them: no credential or value may appear in an error or the report.

## Findings

- **Low** (misconfiguration only; nothing is linked today) — `src/autobook/pipeline/bill_matcher.py:208-209` and `:557`.
  - **Input:** the patch changes #28's `MatchConfig` contract, which now accepts an empty `credit_note_types`. The second query is then skipped.
  - **What goes wrong:** with no credit-note type configured, a credit note that shares a checksum with a bill is never read. The threat model (`.oss-scanner/threat_model.md:286`) says such a pair forms "one conflicting invoice" that cannot link, but here the bill is read alone and can link (or pair, in the backtest).
  - **Today:** the only caller is the linkage backtest. It writes no link, so the only effect is a skewed `paired` count. That is reachable only through the user's own settings, which makes it Low on the threat model's scale.
  - **Later:** the relaxation is in the matcher's shared config, so #41 (link writing) inherits it. With an empty list, the protection against "bill and credit note copies disagree" disappears without any warning.
  - **Docs:** ch.5 `:424-437` documents the empty case. The threat model's *Known gaps* list does not.
  - **Reproduce:** `MatchConfig(credit_note_types=())`, then a fake reader holding a bill and a credit note with the same checksum and amount, plus one outgoing row in the window. `match_bills` returns `weak` with a `doc_id`. With the credit-note type configured, it returns no pair.
  - This change to #28's module goes beyond the brief's scope ("any change to #27's or #28's modules, beyond what a defect … forces"). Whether link-writing callers may run with no credit-note type is a contract decision.
- NEEDS-HUMAN [human] — **Low**, `src/autobook/pipeline/bill_matcher.py:209`. Should `MatchConfig` keep accepting empty `credit_note_types` for every caller, or should only the backtest be allowed it? The alternative is that #41 refuses it or adds the case to the threat model's *Known gaps*. With it empty, a bill whose credit-note twin shares its checksum can link instead of conflicting (reproducer above). Today the effect is only on the backtest's counts.

## Checked, no finding

- **Credential before input checks:** `_run_linkage` (`src/autobook/pipeline/trial.py:787-813`) does these before `lookup_token` / `PaperlessClient`, in this order:
  1. parses the numbers without argparse `type=`;
  2. validates currency, window, types, field and thresholds (`_linkage_config`);
  3. checks the URL (`paperless.check_base_url`, `paperless.py:361`, which runs the same `_base_url` as the client and the lookup);
  4. checks `--out` (`_check_out`).

  `tests/test_linkage.py:607-688` cover each refusal with both credential paths patched to fail.
- **Error text:** `_refused` (`trial.py:751-766`) prints only a leading field path whose root is in `_SETTINGS`, never the error's own text. The new `PaperlessError` branch (`:922-924`) maps each type to a fixed phrase.
  - `tests/test_linkage.py:502-527` plants the token, a URL path and a query in the error text and asserts that none of them reaches stderr.
  - `:557-568` asserts that a refused type name is shown only as `document_types[0]`.
  - `_check_out`'s `OSError` is raised `from None`, so no path reaches stderr.
- **Report privacy:** the report holds only these:
  - counts, rates, `SkipReason` enum values, `_label` months and integer lags;
  - `currency`, restricted to `[A-Z]{3}` (`trial.py:203`, `:293`);
  - the thresholds, after `KnnIndex.build` has rejected NaN and inf.

  Correspondent IDs and tokens stay in the local `associations` dict (`:397`) and leave it only as band counts. `tests/test_linkage.py:336-364` searches the JSON for every memo, token, account component, ISO date, document ID, correspondent ID, type name and amount (as cents and as decimal text). This is the attacker-relevant case, and it is covered.
- **No future data / batch semantics:** `associations` is updated only after the month's residual split (`trial.py:440-445`). The kNN history is `_history`, rows dated before the month. Bills paired earlier are passed as `already_linked` (`:404-409`). This skews only the counts and the human's decision; it is not a booking path. The one gap, a re-link when an earlier copy is missing from a later read, is already in *Known gaps* (`threat_model.md:273-276`).
- **Crash from paperless data:** `bills[match.doc_id]` (`trial.py:418`) cannot raise `KeyError`. A paired `doc_id` is the invoice's lowest ID (`bill_matcher.py:425`), and `bills` holds the lowest-ID representative of every consistent, unconsumed invoice (`:518-523`). Reader errors propagate to `main` and become exit 2 with no report.
- **Writes nothing but `--out`:** the new `_ReportFile` (`trial.py:586-624`):
  - creates its temporary file with `mkstemp`: `O_EXCL`, mode 0600, beside `--out`;
  - fsyncs it, then `os.replace`s it, so an existing symlink or hard link at `--out` is replaced, not written through;
  - always discards the temporary file in `main`'s `finally` (`:899-904`).

  `_check_out` refuses a directory, and another user's file in a sticky directory. Tests `:446-472`, `:502-527` and `:691-711` assert that no `.report-*.tmp` is left and that an earlier report survives a failed write. The client is GET-only (#27, untouched apart from the `check_base_url` wrapper). Nothing touches the ledger, staging or paperless.
- **Money / boundary:** `BankRow.amount_cents` comes from the corpus's integer cents (`trial.py:382`). The only floats are rates over counts. No `beancount`, `gnucash` or `ofxstatement` import is added. No new program is started beyond #27's `secret-tool lookup`.
- **Backtest:** its write path now also goes through `_ReportFile`. Its report becomes 0600 instead of following the umask. That is more private and changes no keys or values.
- **Threat model currency:** `.oss-scanner/threat_model.md:32-33`, `:62-63`, `:76-91` and `:266-269` now describe the linkage backtest as the matcher's and client's one caller, which writes no link. T2 passed (`gate-logs/T2-threat-model.log`). This closes the previous round's Low finding.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Protect the source export from an output-path mistake — when `--out` and `--corpus` named the same file, the CLI called lookup and client construction, returned 0 and replaced the input corpus with aggregate JSON. `src/autobook/pipeline/trial.py:809`, `src/autobook/pipeline/trial.py:873`, `src/autobook/pipeline/trial.py:902`
- [x] T5 Judgment — Preserve existing `backtest` output behavior — the pre-fix CLI updated the destination of a report symlink. With the patch the same invocation returned 0 after replacing the symlink itself, leaving readers of the destination with stale data. `src/autobook/pipeline/trial.py:809`, `src/autobook/pipeline/trial.py:907`, `src/autobook/pipeline/trial.py:933`
- [x] Validation — fitness-to-purpose — Decide from the real-data run whether bill coverage and history-only agreement justify proceeding with proposal 0002 — the linkage tests used the in-memory reader and substituted Secret Service lookup, so the actual corpus, paperless view and credential store remain unexercised for D2. `tests/test_linkage.py:426`, `docs/design/architecture/09-build-order-and-roadmap.md:47`
- [x] **`backtest`'s command line changed, not just `linkage`'s.**
- [x] **Low**, `src/autobook/pipeline/bill_matcher.py:209`. Should `MatchConfig` keep accepting empty `credit_note_types` for every caller, or should only the backtest be allowed it? The alternative is that #41 refuses it or adds the case to the threat model's *Known gaps*. With it empty, a bill whose credit-note twin shares its checksum can link instead of conflicting (reproducer above). Today the effect is only on the backtest's counts.
- [x] **Criterion (4) "a missing required flag … returns 2" cannot be met by the current `main` without a change to the shared CLI.** `trial.main` calls `_parser().parse_args(argv)` bare (`trial.py:443`). Argparse handles a missing required flag by raising `SystemExit(2)`, so `main` never returns 2 for it. No precedent exists for this: every refusal test in `tests/test_backtest.py` (`:263`, `:276`, `:287`, `:307`, `:317`) gets past argparse. That leaves Do two options, both bad. (a) Wrap `parse_args` in `main`. That changes the `backtest` subcommand's behaviour too, which is a hidden second change against "any change to `trial.backtest`'s report" and criterion (5). (b) Test with `pytest.raises(SystemExit)`. On the reverted tree, "invalid choice" also raises `SystemExit(2)`, so this test only stays RED if it checks the "required" text on stderr. The same question applies to a negative window if it is checked by an argparse `type=`. The brief should say which mechanism it expects, and whether a change to `backtest`'s argparse path is allowed.
- [x] **The residual block uses future data but carries no upper-bound label.** Criterion (1) labels only the association block as "derived from all months, future included: an upper bound". The residual block splits kNN-abstained rows by whether "the bill's correspondent's derived association **agrees** with the row's token". That derived association is the same all-months derivation, so the residual block's agree/disagree split also uses the future. The brief's own invariant says "Anything that does use the future is labelled an upper bound", and proposal 0002 calls this the "number that matters" (`sources/0002…md:572-574`) and the one the decision rests on. Either derive the association from each month's history only, or require (and test for) an upper-bound label on the residual split. As written, the criterion cannot fail when that label is missing.
- [x] **"kNN abstains" stands in for "0001's cascade would abstain", and the brief never says so.** D2's "Done when" asks for "the share of rows that 0001's **cascade** would abstain on that gain a linked bill" (`sources/0002…md:572-573`). The cascade includes creditor-ID rules, the ambiguity flag (which forces `?` on rows like `AMAZON`/`PAYPAL` that the kNN may accept) and memo rules (AGENTS.md precedence table). Rule tiers don't exist yet (R1 is out of scope), so kNN-only is a reasonable proxy. But a human reading the report will decide proposal 0002 on this number. The brief should require the report (and ch.5's method text) to name the residual as *kNN abstentions, not the full cascade*. Otherwise the decision rests on a quantity other than the one D2 defines.
- [x] **Both prerequisites are only PLANNED, and the criterion depends on their API details.** `dependency-state.json`: #27 and #28 both `"state": "PLANNED"`. Nothing paperless- or secret-related exists in the target (`grep paperless|secret` over `src/` finds nothing). The criterion needs #27 to provide reader skip counts **by reason**, a visibility-probe count, an in-memory fake, a monkeypatchable Secret Service lookup, a live-client constructor and an "unreachable" error kind. It needs #28 to provide a batch matcher with an *already linked* input and a reader function that reports checksum duplicates. The brief cites them only "as #27 lands them". If either lands without one of these, Do is stranded or forced into the "change #27's/#28's modules" exception. Before Do starts, confirm against #27's and #28's accepted briefs that each of these exists.
- [x] **The docs-currency list misses one place that will be stale.** `docs/design/architecture/05-building-block-view.md:38-39` says "the backtest runs as `python -m autobook.pipeline.trial backtest`" next to the `autobook` command overview. Scope lists `:676-700`, `:953` and `:973-975` but not this line. Minor, but AGENTS.md makes docs currency a merge requirement for a new CLI command.
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] Memos that normalise to an **empty token** count as agreement, and that inflates exactly the numbers proposal 0002 is accepted on. See `src/autobook/pipeline/trial.py:479` (`_dominant(tokens)[0] == token`), `:599` (`tokens[rows[position].token] += 1`, blank included) and `:482-491`. A concrete case I ran against the production `trial.linkage` with an empty normaliser:
- [x] C1 Spec — Confirm prior art by all affected paths before sign-off. The brief records path history for `trial.py` and `test_linkage.py` and a repository-wide closed-PR check. The supplied target has one synthetic commit and no remote or PR refs, so merged and closed/rejected work cannot be independently checked by path. `brief.md:91`
- [x] C3 Change — Decide whether to extend atomic replacement to the existing `backtest` CLI. Both versions returned 0 for a symlinked `--out`, but the patched version replaced the link and left its destination stale. `src/autobook/pipeline/trial.py:800`, `src/autobook/pipeline/trial.py:880`, `brief.md:28`
- [x] **This PR changes two upstream modules, against the brief's "beyond what a defect … forces; must be named in build-notes" rule.** I can't see build-notes, so I can't confirm the builder named these changes.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
