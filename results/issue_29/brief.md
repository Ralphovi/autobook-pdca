# Brief — issue 29 / linkage-backtest-report

> The Plan artifact (docs 02 §PLAN). Human-authored. Do reads ONLY this file.
> The field labels below are parsed by the driver — keep the `- **Label:** value`
> shape. The success criterion is the load-bearing field: it is the sentence
> Check tests "did this work" against.

- **Slug:** linkage-backtest-report
- **Defect:** This is missing functionality, not a regression: nothing measures whether linked bills shrink the residual. `src/autobook/pipeline/trial.py:22-23` says `run_trial` "is still the stub for the rest of the trial tooling (rule builder, assistant detector, pack validator, linkage backtest)". Ch.9 row 4 (`docs/design/architecture/09-build-order-and-roadmap.md:47`, D0 + D2) is `planned`. Proposal 0002 §8 *D2* defines the report, and it is the decision point on which proposal 0002 is accepted or reworked. The pieces exist once this run's earlier waves land: the corpus (`autobook export`, #26, merged `df91385`), the rolling-origin kNN (`trial.backtest`, `trial.py:284`), the paperless reader and fake (#27), and the bill matcher (#28).
- **Success criterion:** A new gate-run test module, `tests/test_linkage.py`, passes with the patch applied. It uses a **hand-built synthetic corpus** (invented memos, `autobook.contracts.CorpusRow`) and #27's in-memory fake reader with **planted bills**. Every name this patch adds to `autobook.pipeline.trial` is reached **inside the test function bodies**. `from autobook.pipeline import trial` at module level is fine, since the module exists on the base. Fixtures must not touch new names (see Falsifiability). The tests assert:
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
- **Falsifiability:** RED comes from the C4-verify gate (host pytest, `PYTHONPATH=$WT/src`, on the wave-folded base that carries #27's and #28's accepted patches via `$PDCA_VERIFY_BASE`). The gate reverts this patch's non-`tests/` hunks, which restores `trial.py` without the linkage function or subcommand, and keeps `tests/test_linkage.py`. Each test then **runs and fails**: an attribute lookup on `trial` fails inside the body, or the CLI's output lacks the command's own marker. Three things would break that, and Do must avoid each:
  - a module-level `from autobook.pipeline.trial import <new name>`, which becomes a collection error, reported UNVERIFIABLE;
  - new names reached in a **fixture**, which becomes a setup error. `engine/scripts/lib/junit_count.py` does not count that as a failure, so the gate reports C4 FAIL;
  - a CLI test that only checks "exit 2", which argparse also produces on the reverted tree. Some failures would still come from the other tests, but that test would prove nothing.
  The kNN abstentions are planted through the thresholds and novel tokens, on the instance venv's scikit-learn (already a declared dependency). RED can be produced on the environment Do gets.
- **Invariant to restore:** The linkage report is evidence that a human decides on, so it must be **reproducible and private**. It is a pure function of (corpus, normaliser, bills the reader returns, explicit parameters). No row's own future decides its kNN outcome (the backtest's history rule). The matcher sees the months as a run would. Anything that does use the future is labelled an upper bound. The report holds counts, rates, versions, thresholds and months, never personal data. The command changes nothing anywhere: it reads paperless through #27's read-only client and writes only `--out`. Sources:
  - proposal 0002 §8 *D2* ("read-only … No writes anywhere"; the five quantities);
  - the `trial.py` module docstring, `:9-20` (no future votes; "counts, rates, versions, thresholds and months only"; "It is evidence; thresholds are set by a human");
  - ch.8 §8.5 (logs and reports carry IDs, counts and versions);
  - AGENTS.md: real data never enters fixtures.
  Self-test: one guard cannot satisfy this. It spans the month loop, the matcher batches, the association derivation, every report field and every CLI exit path.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 27, 28
- **Conflicts with:** none
- **Ordering note:** Third wave of the chain #27 → #28 → #29. It declares #27 as well as #28 because it calls #27's live client, Secret Service lookup and probe directly in the CLI, and uses #27's fake in its tests. The wave order is the same either way. Its other prerequisite, #26 (`autobook export`, the corpus), is merged (`df91385`, PR #139). It edits `trial.py`, which neither #27 nor #28 touches, so it has no file conflict beyond ch.5, and the chain already serialises that. The issue carries the `human-run` label: the milestone closes on the human's run over real data, outside PDCA (INTEGRATION §1), and that is not part of this slice.
- **Surfaces:** data
- **Difficulty:** high. Most of the change is in one existing module (`src/autobook/pipeline/trial.py`: a new report function and a `linkage` subcommand), plus one new test module and docs in ch.5, ch.6 §6.6 and ch.9. But it composes the corpus contract, the normaliser, the kNN backtest's month loop, #27's client and #28's matcher. Its numbers are what proposal 0002 is accepted or reworked on. A reviewer must hold the no-future rule, the batch semantics, the report's privacy and three upstream APIs in view at once.
- **Scope:** Add the **linkage backtest** to `src/autobook/pipeline/trial.py`.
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
- **Repro instruction:** On `main` (`7f84b1d`) plus #27 and #28, `python -m autobook.pipeline.trial linkage --help` exits 2 with argparse's "invalid choice". Build the fixture by hand as `CorpusRow`s, about 4 months and a few dozen rows, so that every count is planted on purpose. A seeded `corpus_builder.build_corpus` (`tests/fixtures/synthetic/corpus_builder.py:69`) is not suitable here, because its amounts are random. Get each memo's token through `autobook.pipeline.normaliser.load(<empty dir>)` in the test. The bills go into #27's fake, reusing the seed's invented names (`testenv/seed/seed_paperless.py`, `PLAN`).
- **External dependencies:** `docker` and `testenv` (not needed for the binding host red→green. The gating `C4-testenv-collect` row fires because the patch adds a test module, and without Docker it reports UNVERIFIABLE to §6). The human's real run also needs the real paperless-ngx instance and libsecret's secret-tool; that is outside PDCA, with no check
- **Test file:** tests/test_linkage.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - **The month loop and the no-future history rule:** `src/autobook/pipeline/trial.py:300-325` (inside `backtest`, `:284`).
  - **The gated kNN per row:** `_knn_outcome`, `trial.py:231-256`.
  - **Normalising corpus rows:** `src/autobook/pipeline/classifier.py:163-185` (`index_rows`).
  - **The CLI shape, never echoing values:** `trial._parser`, `_fail`, `_refused` and `main` (`trial.py:389-470`).
  - **The in-process CLI call in tests:** `tests/test_backtest.py:111-125` (`_cli` → `trial.main([...])`) and `:317`.
  - **Bands:** `trial.BANDS`, `trial.py:67`.
  - **The reader, the Secret Service lookup, the probe and the fake:** as #27 lands them. **The batch matcher and its reader function:** as #28 lands them. These are the APIs that #27's and #28's briefs pin, and nothing more:
    - from #27: skip counts by reason (#27 criterion 2), the probe (6), the fake (8), the token lookup (7), the live client's constructor, and the **unreachable** error (4);
    - from #28: the *already linked* input and the reader function's return of results, skip counts, duplicate count and deduplicated bills (#28 criterion 11).
    **Start condition for Do:** if any of these is missing from the wave-folded base, stop and name it in build-notes. Do not build it here.
- **Prior-art check (triage cycles):** By path on `origin/main`: `src/autobook/pipeline/trial.py` comes from `66b0732` (PR #52, the backtest and its CLI), with no linkage work. There is no `tests/test_linkage.py` in any history. PRs: none open, and no closed-unmerged PRs exist in the repository. Merged prerequisites: #139 (`autobook export`, issue #26) and #144 (settles #103). Proposal 0002 *D2* and ch.9 row 4 define the target. Proposal 0002 is still `draft` and is accepted on this report's human run.
- **Disposition hint:** likely-fix

- **Plan-review response:** Revised for every finding. (1) A missing flag stays argparse's `SystemExit(2)` and is tested through its stderr naming `--paperless-url`. Other refusals are the command's own code and return 2. `parse_args` is unchanged, so `backtest` is unaffected. (2) The residual split now derives associations from earlier months only, with a planted case that fails a split derived from all months. (3) The report carries `residual_basis: knn_abstentions`, and the report and ch.5 call it a proxy for the full cascade. The issue itself defines the residual as kNN-abstained rows. (4) The upstream APIs are pinned to #27's and #28's briefs. #28 now returns the deduplicated bills #29 needs, and a missing API is a stop. (5) Added ch.5 `:38-39` to the docs list.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make failure leave the report destination intact. With a 64-byte file-size limit, `linkage` returned 2 and replaced an existing valid report with truncated JSON. `src/autobook/pipeline/trial.py:837`; T2 Shape — Decide whether the threat model needs to cover the first CLI caller and the local aggregate report. The scanner flagged the matcher and the model still says the matcher and client have no callers. `.oss-scanner/threat_model.md:32`, `.oss-scanner/threat_model.md:61`, `gate-logs/T2-threat-model.log:10`; T5 Judgment — Finish local input checks before credential work. A query-bearing URL reaches the lookup entry point, and a missing output parent reaches both lookup and client construction. The unreachable test bypasses real URL validation. `src/autobook/pipeline/trial.py:792`, `src/autobook/pipeline/trial.py:839`, `tests/test_linkage.py:471`; **Low** (threat-model accuracy, no exploit). `.oss-scanner/threat_model.md:32` and `:61` still say the paperless client and the bill matcher are "built; nothing calls it yet", and `:249` says "Nothing calls the matcher yet". After this patch, `trial linkage` calls both: it reads the token from the Secret Service, contacts the user's paperless, and writes a report derived from paperless metadata to `--out`. The T2 gate flagged exactly this (`gate-logs/T2-threat-model.log`: `bill_matcher.py` changed without a threat-model update). The threat model's own rule is that "each change that lands code updates it to describe the code".. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Reject a deterministically unusable output path before credential handling. With a filename one byte beyond the filesystem limit and a writable parent, linkage called both credential lookup and client construction before returning 2. `src/autobook/pipeline/trial.py:779`, `src/autobook/pipeline/trial.py:827`, `tests/test_linkage.py:635`. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
