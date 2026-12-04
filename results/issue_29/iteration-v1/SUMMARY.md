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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (27 of 27 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/bill_matcher.py — decide at sign-of
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #29’s read-only linkage backtest and CLI for measuring how many rolling-origin kNN abstentions gain a bill pair.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | D2 has a falsifiable synthetic target for bill reuse, historical association agreement, and report privacy. The decision on real data is reserved for sign-off. `brief.md:10`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:562` |
| C2 Reproduction (red pre-fix) | PASS | Stashing both production changes while keeping the new test module made all 27 tests fail in their bodies. The reverted CLI rejected `linkage` as an invalid choice. `tests/test_linkage.py:207`, `tests/test_linkage.py:529`, `gate-logs/C4-verify.log:3215` |
| C3 Change | PASS | The matcher change supports installations without a credit-note type, which the CLI must accept. The reader and existing backtest tests are untouched, and the change fits the agreed scope. `src/autobook/pipeline/bill_matcher.py:208`, `tests/test_linkage.py:437` |
| C4 Verification (red→green) | PASS | Restoring the patch passed 396 focused tests, including all 27 linkage and 21 unchanged backtest tests. Frozen CI passed 735 tests and Docker collected 755. `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make failure leave the report destination intact. With a 64-byte file-size limit, `linkage` returned 2 and replaced an existing valid report with truncated JSON. `src/autobook/pipeline/trial.py:837` |
| T1 Structure | PASS | Shared month and history logic keeps linkage and the existing backtest on the same calendar boundaries, including empty months. `src/autobook/pipeline/trial.py:188`, `tests/test_linkage.py:277`, `tests/test_linkage.py:307` |
| T2 Shape | NEEDS-HUMAN | Decide whether the threat model needs to cover the first CLI caller and the local aggregate report. The scanner flagged the matcher and the model still says the matcher and client have no callers. `.oss-scanner/threat_model.md:32`, `.oss-scanner/threat_model.md:61`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The exercised matching path consumes a shared bill in the earlier month, views associations only after their month ends, and exposes aggregate data. The live-transport evidence available here is the frozen CI run. `tests/test_linkage.py:246`, `tests/test_linkage.py:289`, `tests/test_linkage.py:333`, `gate-logs/C4-ci.log:62` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Finish local input checks before credential work. A query-bearing URL reaches the lookup entry point, and a missing output parent reaches both lookup and client construction. The unreachable test bypasses real URL validation. `src/autobook/pipeline/trial.py:792`, `src/autobook/pipeline/trial.py:839`, `tests/test_linkage.py:471` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide after the attended D0 checks and real single-currency run whether the observed residual share justifies advancing proposal 0002. The synthetic tests exercise kNN abstentions as a proxy and do not exercise the operator’s paperless-ngx permissions or Secret Service. `docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:569` |

### Evidence and sign-off

- Local nox formatting, lint, types, licences, spelling, and docs passed. The full local test leg passed 635 tests. Loopback socket creation raised `PermissionError` in one test and 99 test setups. Docker daemon access was denied locally. The frozen logs show the full host suite and Docker collection passed in the gate environment, with one host GnuCash test skipped. `gate-logs/C4-ci.log:43`, `gate-logs/C4-ci.log:69`, `gate-logs/C4-testenv-collect.log:10`, `tests/test_paperless.py:115`
- For C5, I used the planted corpus and fake reader, seeded `--out` with valid JSON, and applied a process file-size limit only for the report write. For T5, the real URL validator refused before launching `secret-tool`, and a separate missing-directory probe with credential and client spies recorded both calls before the output error. Both probes returned a value-free error and exit 2. A valid URL can exercise the unreachable case while the injected exception text still carries a private path and query for the redaction assertion. `src/autobook/pipeline/paperless.py:355`, `src/autobook/pipeline/paperless.py:370`, `tests/test_linkage.py:464`
- Prior art was checked by affected path against merged PR #52 and the comparison from its commit to `main`. The comparison names all three architecture docs among the net changes and none of the three changed Python paths. The original trial path is in #52, and the matcher is in the open #28 prerequisite. The closed-unmerged PR search and closed linkage-backtest issue search returned no matches. [Backtest PR #52](https://github.com/Ralphovi/autobook/pull/52), [comparison to main](https://github.com/Ralphovi/autobook/compare/66b0732...main), [reader PR #147](https://github.com/Ralphovi/autobook/pull/147), [matcher PR #148](https://github.com/Ralphovi/autobook/pull/148)
- For fitness-to-purpose, run the following command attended with the real corpus export, a configured Secret Service entry, and the intended read-only Paperless user. Repeat `--bill-type` as needed and supply `--credit-note-type` where configured. Check the visibility probe against the D0 permissions expectation. Use `residual.paired / residual.abstained` together with the four-way split to judge whether the historic matches offer enough usable evidence to advance D2. `docs/design/architecture/06-runtime-view.md:453`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:562`

```sh
python -m autobook.pipeline.trial linkage \
  --corpus "$CORPUS_JSON" --out "$REPORT_JSON" \
  --max-distance "$MAX_DISTANCE" --min-margin "$MIN_MARGIN" \
  --currency "$CURRENCY" --before-days "$BEFORE_DAYS" --after-days "$AFTER_DAYS" \
  --paperless-url "$PAPERLESS_URL" --bill-type "$BILL_TYPE" --total-field "$TOTAL_FIELD"
```

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 29 / linkage-backtest-report

Scope: `patch.diff` (trial.py linkage report + `linkage` subcommand, a #28 `bill_matcher.py` relaxation, docs, `tests/test_linkage.py`), grounded on `$PDCA_TARGET` with the patch applied.

## The evidence: attempted to refute it and could not

- **Red→green re-run.** On the patched target, with the instance venv: `tests/test_linkage.py`, `tests/test_backtest.py` and `tests/test_bill_matcher.py` give 74 passed. `gate-logs/C4-verify.log` shows 27 of 27 red on the reverted tree. Each red is an `AttributeError` on `trial.linkage` inside a test body, or argparse's `invalid choice: 'linkage'`. There are 0 setup or collection errors, so no fixture or module-level import hides a new name.
- **The tests exercise the production path, not a copy.** I applied six mutants to a scratch copy of `src/autobook/pipeline/trial.py`, and the suite killed every one:
  - residual split judged on an association map built from all months (the brief's planted case): 1 fail;
  - this month's pairs joining the history before its own residual (`trial.py:580` vs `:594-599`): 1 fail;
  - no `already_linked` carried between months (`trial.py:562`): 4 fail;
  - tie-break flipped to the largest token (`trial.py:462-467`): 1 fail;
  - lag sign flipped: 2 fail;
  - kNN residual also counted for the first month: 3 fail.
  Removing the empty-query skip at `bill_matcher.py:557` also turns 2 linkage tests red. `test_the_residual_is_what_the_backtest_abstains_on` checks `abstained` against the real `trial.backtest` output, not against a re-implementation.
- **The CLI tests can't pass for the wrong reason.** Every CLI test asserts the command's own stderr text or `"report": "linkage"`. `test_cli_a_missing_flag_is_argparses_refusal` requires `--paperless-url` in stderr, which the reverted tree's "invalid choice" message lacks. The verify log confirms it goes red.
- **Privacy and exit paths hold.** `_refused` (`trial.py:747-760`) only echoes a leading field path whose root is in `_SETTINGS`. #27's URL, secret and unreachable messages never start with one, so the URL path, query and token can't reach stderr. `lookup_token` validates the URL (`paperless.py:363-369`) before it runs `secret-tool`. NaN or infinite thresholds are refused by `KnnIndex.build`'s range check. The corpus contract requires `amount_cents >= 1`, as `BankRow` does, so no valid corpus row can make the matcher abort the report.
- **The backtest is untouched.** The `_by_month` / `_history` refactor keeps `backtest`'s month set and history rule. `tests/test_backtest.py` passes unmodified (C4-ci: 735 passed; the one skip is the pre-existing `gnucash` import).

## Findings

- NEEDS-HUMAN [human] — Memos that normalise to an **empty token** count as agreement, and that inflates exactly the numbers proposal 0002 is accepted on. See `src/autobook/pipeline/trial.py:479` (`_dominant(tokens)[0] == token`), `:599` (`tokens[rows[position].token] += 1`, blank included) and `:482-491`. A concrete case I ran against the production `trial.linkage` with an empty normaliser:
  - Three rows with memo `"0815 4711"` (all digits, so the token is `''`), booked to three *different* destination accounts.
  - Each row is paired to a bill of the same correspondent.
  - Result: `residual.split.agrees == 2` and `agreement_bands["[0.9,1]"]` → `{"correspondents": 1, "pairs": 3}`.

  Bank memos made only of reference numbers are typical of direct debits, which are the rows bills are most likely to pair with. Such rows say nothing about a correspondent↔merchant association, yet they land in `agrees` and the top band. ch.5 discloses the behaviour (`05-building-block-view.md:923-924`: "counts here like any other"), and the brief's definition does not exclude blank tokens. Whether a blank token should count as `agrees`, be split out, or be counted separately is therefore a decision on what D2 is meant to measure, not a builder slip.
- Informational (no action unless the human wants it): the patch changes #28's contract at `bill_matcher.py:209`. `credit_note_types=()` is now valid for **every** `MatchConfig` caller, including future staging, not only for the linkage backtest. That relaxation is tested only indirectly, through `tests/test_linkage.py`; `tests/test_bill_matcher.py` has no case that accepts an empty tuple or checks the skipped second query. The brief allows a #28 change only if a defect forces it and build-notes name it. I can't see build-notes, so the human should check that at sign-off together with the existing T2 `UNVERIFIABLE` row for `bill_matcher.py`. I think the change itself is safe: the skip at `:557` avoids the live client's "ask for all" refusal rather than bypassing it.
- Informational: `main`'s catch-all `except (OSError, UnicodeDecodeError)` (`trial.py:835`, "cannot read the corpus") now also wraps paperless I/O. An `OSError` that escapes #27's client would be misreported as a corpus read failure, for example from `paperless.py:600`, where the HTTPS connection is built outside `_get`'s `try`. It still exits 2, writes no report and leaks nothing, so the only cost is a misleading message. It is low-probability and arguably #27's surface, so I'm not filing it.

Summary: I tried to refute the red→green evidence (re-run, six invariant mutants plus a matcher mutant, CLI false-pass), the no-future residual split, the batch carry-over, the privacy and exit paths, and the backtest's integrity, and could not. The one substantive finding is a definitional question for the human: blank tokens count as agreement.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 29 / linkage-backtest-report

**Untrusted inputs this diff touches:** paperless-ngx metadata (threat model entry 7: bill totals, `created` dates, correspondent IDs, the document list and its duplicates). It reaches the new `trial.linkage` through #27's `PaperlessClient` and #28's `read_and_match_bills`. Counterparty memo text (entry 1) also reaches it, already normalised, through the `corpus` contract's `raw_memo`. The CLI flags and `--paperless-url` are user configuration: trusted, and a misconfiguration rates Low at most. The Secret Service token is a credential that must not leak.

This patch writes nothing to the book, the review file, staging or paperless. It only issues GETs through #27's read-only client and writes `--out`. So none of the book-integrity properties (approval, `num`, `session.save()`, read-back, undo, stamping, link writing) are in reach. The relevant properties are "Nothing personal leaves the machine" (in a report or log) and "a credential never reaches an error".

## What I checked (no Critical, High or Medium finding)

- **Token and URL never reach stderr.**
  - Every new failure path goes through `_refused` (`src/autobook/pipeline/trial.py:747-762`). It prints only a fixed kind string from `_PAPERLESS_KINDS` (`trial.py:738-744`), the exception type, and a field path, and only when that path's root is in `_SETTINGS`.
  - A message such as `no answer from https://…?q=… for <token>` has a leading segment that does not match `_FIELD`, so it is dropped.
  - `lookup_token` validates the URL (`paperless.py:369`, `_base_url`) before it starts `secret-tool`. Its own errors never quote the URL or stdout (`paperless.py:393-403`).
  - The test `tests/test_linkage.py:464-484` covers the hostile case: the error text carries both the token and a secret query string, at all three raise sites (lookup, constructor, mid-run query). It asserts stderr exactly and that neither value appears. The secret-error case (`:494`) puts the URL in the message and is covered too.
- **Order: inputs, then token, then network.**
  - `_run_linkage` (`trial.py:772-805`, token read at `:792`) parses every number with `_number`, which raises with `from None` and never quotes the value. It then runs `_linkage_config` (currency regex, `MatchConfig` validation, kNN thresholds), and only then calls `lookup_token` and constructs the client.
  - Tests `:560-590` patch both to fail if they are called on a refused input, including a corpus file that is not a valid contract.
- **The report holds counts only.**
  - The `linkage` return value (`trial.py:601-649`) holds counts, rates, versions, thresholds, window days, `YYYY-MM` labels and signed lag days.
  - The one caller string it repeats is `currency`, which is held to `[A-Z]{3}` (`trial.py:103`, `:447`).
  - Tokens and correspondent IDs exist only in the local `associations` dict and are never emitted. Type names, the field name, amounts, dates and document IDs are not in the report.
  - The test of criterion (3) checks memos, tokens, amounts as cents and as decimals, dates, document and correspondent IDs, and type names against the JSON text.
- **Nothing sent to paperless.** No memo or token goes to paperless. `read_and_match_bills` sends only document types, a `created` range and the field name (`bill_matcher.py:556-565`).
- **Synthetic fixtures.** The memos (`OPTIK JUWEL`, `APOTHEKE VIOLA`, …) and `TOKEN` (`tests/test_linkage.py:46`) are invented. No real data.
- **The `bill_matcher.py` change fails closed.**
  - `credit_note_types` may now be empty (`bill_matcher.py:107-111`, `:209`).
  - The second query is skipped (`:557-558`) rather than sent with an empty filter. With an empty filter, paperless would return every document. #27's client refuses an empty filter as well (`paperless.py:438-440`).
  - Inbound rows map to `credit_note` (`bill_matcher.py:68-70`), so with no credit-note query they get no candidate. They are counted `none`, not linked to a bill.
  - Disjointness is still enforced. The test `tests/test_linkage.py:320-327` and `:437-443` covers the empty setting.
- **Crash surface.**
  - An empty corpus is guarded: `rates` is `None` when there are no rows, and `months[0]` is only reached inside the loop.
  - The paperless client catches socket and HTTP errors itself and raises typed errors that are caught here.
  - I found no reachable uncaught exception that would print a traceback holding personal data.

## Findings

- NEEDS-HUMAN [impl] — **Low** (threat-model accuracy, no exploit). `.oss-scanner/threat_model.md:32` and `:61` still say the paperless client and the bill matcher are "built; nothing calls it yet", and `:249` says "Nothing calls the matcher yet". After this patch, `trial linkage` calls both: it reads the token from the Secret Service, contacts the user's paperless, and writes a report derived from paperless metadata to `--out`. The T2 gate flagged exactly this (`gate-logs/T2-threat-model.log`: `bill_matcher.py` changed without a threat-model update). The threat model's own rule is that "each change that lands code updates it to describe the code".
  - Suggested fix: note that the linkage backtest is the first caller. It is read-only (GETs only, writes only `--out`, links nothing), and its report is counts only.
  - Also note that the *Known gaps* matcher blind spots (a missing copy, a retype between queries, skipped bills) can bias D2's counts, which decide proposal 0002, though they write nothing.
  - Shown by: `grep -n "nothing calls it yet" .oss-scanner/threat_model.md` on the patched tree.

Nothing else found. The new CLI is the first code that turns #27's token handling into a runnable command. Its refusal paths keep the token and the URL out of every message, and the patch's own tests exercise the hostile strings, not just the friendly path.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make failure leave the report destination intact. With a 64-byte file-size limit, `linkage` returned 2 and replaced an existing valid report with truncated JSON. `src/autobook/pipeline/trial.py:837`
- [ ] T2 Shape — Decide whether the threat model needs to cover the first CLI caller and the local aggregate report. The scanner flagged the matcher and the model still says the matcher and client have no callers. `.oss-scanner/threat_model.md:32`, `.oss-scanner/threat_model.md:61`, `gate-logs/T2-threat-model.log:10`
- [ ] T5 Judgment — Finish local input checks before credential work. A query-bearing URL reaches the lookup entry point, and a missing output parent reaches both lookup and client construction. The unreachable test bypasses real URL validation. `src/autobook/pipeline/trial.py:792`, `src/autobook/pipeline/trial.py:839`, `tests/test_linkage.py:471`
- [ ] Validation — fitness-to-purpose — Decide after the attended D0 checks and real single-currency run whether the observed residual share justifies advancing proposal 0002. The synthetic tests exercise kNN abstentions as a proxy and do not exercise the operator’s paperless-ngx permissions or Secret Service. `docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:569`
- [ ] Memos that normalise to an **empty token** count as agreement, and that inflates exactly the numbers proposal 0002 is accepted on. See `src/autobook/pipeline/trial.py:479` (`_dominant(tokens)[0] == token`), `:599` (`tokens[rows[position].token] += 1`, blank included) and `:482-491`. A concrete case I ran against the production `trial.linkage` with an empty normaliser:
- [ ] **Low** (threat-model accuracy, no exploit). `.oss-scanner/threat_model.md:32` and `:61` still say the paperless client and the bill matcher are "built; nothing calls it yet", and `:249` says "Nothing calls the matcher yet". After this patch, `trial linkage` calls both: it reads the token from the Secret Service, contacts the user's paperless, and writes a report derived from paperless metadata to `--out`. The T2 gate flagged exactly this (`gate-logs/T2-threat-model.log`: `bill_matcher.py` changed without a threat-model update). The threat model's own rule is that "each change that lands code updates it to describe the code".
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/bill_matcher.py — decide at sign-of
- [ ] **Criterion (4) "a missing required flag … returns 2" cannot be met by the current `main` without a change to the shared CLI.** `trial.main` calls `_parser().parse_args(argv)` bare (`trial.py:443`). Argparse handles a missing required flag by raising `SystemExit(2)`, so `main` never returns 2 for it. No precedent exists for this: every refusal test in `tests/test_backtest.py` (`:263`, `:276`, `:287`, `:307`, `:317`) gets past argparse. That leaves Do two options, both bad. (a) Wrap `parse_args` in `main`. That changes the `backtest` subcommand's behaviour too, which is a hidden second change against "any change to `trial.backtest`'s report" and criterion (5). (b) Test with `pytest.raises(SystemExit)`. On the reverted tree, "invalid choice" also raises `SystemExit(2)`, so this test only stays RED if it checks the "required" text on stderr. The same question applies to a negative window if it is checked by an argparse `type=`. The brief should say which mechanism it expects, and whether a change to `backtest`'s argparse path is allowed.
- [ ] **The residual block uses future data but carries no upper-bound label.** Criterion (1) labels only the association block as "derived from all months, future included: an upper bound". The residual block splits kNN-abstained rows by whether "the bill's correspondent's derived association **agrees** with the row's token". That derived association is the same all-months derivation, so the residual block's agree/disagree split also uses the future. The brief's own invariant says "Anything that does use the future is labelled an upper bound", and proposal 0002 calls this the "number that matters" (`sources/0002…md:572-574`) and the one the decision rests on. Either derive the association from each month's history only, or require (and test for) an upper-bound label on the residual split. As written, the criterion cannot fail when that label is missing.
- [ ] **"kNN abstains" stands in for "0001's cascade would abstain", and the brief never says so.** D2's "Done when" asks for "the share of rows that 0001's **cascade** would abstain on that gain a linked bill" (`sources/0002…md:572-573`). The cascade includes creditor-ID rules, the ambiguity flag (which forces `?` on rows like `AMAZON`/`PAYPAL` that the kNN may accept) and memo rules (AGENTS.md precedence table). Rule tiers don't exist yet (R1 is out of scope), so kNN-only is a reasonable proxy. But a human reading the report will decide proposal 0002 on this number. The brief should require the report (and ch.5's method text) to name the residual as *kNN abstentions, not the full cascade*. Otherwise the decision rests on a quantity other than the one D2 defines.
- [ ] **Both prerequisites are only PLANNED, and the criterion depends on their API details.** `dependency-state.json`: #27 and #28 both `"state": "PLANNED"`. Nothing paperless- or secret-related exists in the target (`grep paperless|secret` over `src/` finds nothing). The criterion needs #27 to provide reader skip counts **by reason**, a visibility-probe count, an in-memory fake, a monkeypatchable Secret Service lookup, a live-client constructor and an "unreachable" error kind. It needs #28 to provide a batch matcher with an *already linked* input and a reader function that reports checksum duplicates. The brief cites them only "as #27 lands them". If either lands without one of these, Do is stranded or forced into the "change #27's/#28's modules" exception. Before Do starts, confirm against #27's and #28's accepted briefs that each of these exists.
- [ ] **The docs-currency list misses one place that will be stale.** `docs/design/architecture/05-building-block-view.md:38-39` says "the backtest runs as `python -m autobook.pipeline.trial backtest`" next to the `autobook` command overview. Scope lists `:676-700`, `:953` and `:973-975` but not this line. Minor, but AGENTS.md makes docs currency a merge requirement for a new CLI command.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Make failure leave the report destination intact. With a 64-byte file-size limit, `linkage` returned 2 and replaced an existing valid report with truncated JSON. `src/autobook/pipeline/trial.py:837`; T2 Shape — Decide whether the threat model needs to cover the first CLI caller and the local aggregate report. The scanner flagged the matcher and the model still says the matcher and client have no callers. `.oss-scanner/threat_model.md:32`, `.oss-scanner/threat_model.md:61`, `gate-logs/T2-threat-model.log:10`; T5 Judgment — Finish local input checks before credential work. A query-bearing URL reaches the lookup entry point, and a missing output parent reaches both lookup and client construction. The unreachable test bypasses real URL validation. `src/autobook/pipeline/trial.py:792`, `src/autobook/pipeline/trial.py:839`, `tests/test_linkage.py:471`; **Low** (threat-model accuracy, no exploit). `.oss-scanner/threat_model.md:32` and `:61` still say the paperless client and the bill matcher are "built; nothing calls it yet", and `:249` says "Nothing calls the matcher yet". After this patch, `trial linkage` calls both: it reads the token from the Secret Service, contacts the user's paperless, and writes a report derived from paperless metadata to `--out`. The T2 gate flagged exactly this (`gate-logs/T2-threat-model.log`: `bill_matcher.py` changed without a threat-model update). The threat model's own rule is that "each change that lands code updates it to describe the code".. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
