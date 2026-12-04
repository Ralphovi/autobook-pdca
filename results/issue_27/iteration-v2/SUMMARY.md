# Result — issue 27 / paperless-read-client

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: This is missing functionality, not a regression: no code in Autobook reads bills from paperless-ngx. `git grep -i paperless origin/main -- src` finds nothing, and `src/autobook/pipeline/bill_matcher.py:13-18` is still the skeleton stub (`match_bills()` raises `NotImplementedError`). The only paperless calls in the repository are raw `urllib` calls inside test and seed code (`tests/live/test_testenv_paperless.py:38-45`, `testenv/seed/seed_paperless.py:34`). Ralphovi/autobook#103 is settled (`7f84b1d`, PR #144): Autobook **keeps its paperless read client** (proposal 0005, *Relation to the other proposals*: "§4: Autobook reads bills from paperless over its REST API, with a token from the Secret Service — Unchanged"). Ch.5 has not caught up: `docs/design/architecture/05-building-block-view.md:420-425` still calls that choice **[OPEN]** and points at an open question 0005 no longer has. This slice builds the read side that D2b (#28) and D2c (#29) build on: a `PaperlessReader` protocol, a live client, and an in-memory fake under `tests/fakes/`.
- Success criterion: A new gate-run test module, `tests/test_paperless.py`, passes with the patch applied. No Docker and no network are involved, apart from a loopback HTTP server the tests start on `127.0.0.1`, and every response it serves is synthetic. Every import of `autobook.pipeline.paperless` and of `tests.fakes.paperless` happens **inside the test function bodies**: not at module level, and not in fixtures (see Falsifiability). The tests assert all of the following.
  **(1) Bill query, live client.** The live client is pointed at a loopback server that serves paperless REST API v10-shaped JSON (a document list split across **two pages** linked by `next`, per-document `/metadata/`, `/document_types/`, `/custom_fields/`). Asked for bills of the given document-type **names**, a created-date range (inclusive) and a monetary custom-field **name**, it returns exactly the planted records from both pages. Each record has: document id; total as **integer cents** plus currency, parsed with `Decimal` from paperless's prefixed form (`EUR42.90` → 4290 `EUR`, `EUR59` → 5900 `EUR`, `USD10.00` → 1000 `USD`, the currency carried as-is); `created` as a `datetime.date`; correspondent id, or `None` when unset; document-type id; tag ids; and `original_checksum` from the document's `/metadata/`.
  **(2) Totals that are not guessed.** A document whose monetary field is missing or empty, has no currency code (`42.90`), does not parse, has more than two decimal places (`EUR1.005`) or is negative or zero produces **no record**. The query result counts it under that reason. Nothing is rounded or defaulted.
  **(3) Read-only, and bound to one origin.** Every request the loopback server records is a `GET`. Each one carries `Authorization: Token <token>` and `Accept: application/json; version=10`. A `next` link or an HTTP redirect that points at a *different* origin (a second loopback server on another port) is not followed with the token: the call fails with the client's error, and the second server records no request carrying an `Authorization` header.
  **(4) Failures say what happened and leak nothing.** A closed loopback port raises the client's **unreachable** error. An HTTP 4xx or 5xx raises a different **refused** error, which names the status. An unknown document-type name or field name raises a **configuration** error; it never returns an empty result. In none of these cases does the exception text, or any log record captured with `caplog` at `DEBUG`, contain the token, a synthetic document title, or the synthetic `content` text the server serves.
  **(5) Document history.** For a document, the client returns its history entries in the API's order, each with its timestamp and the actor's username, or `None` when the API gives no actor. The two ways paperless-ngx 3.3.0 refuses history are told apart, because they mean different things to the user. HTTP 400 with body `Audit log is disabled` raises an **audit-log-disabled** error (`PAPERLESS_AUDIT_LOG_ENABLED` is off). HTTP 403 raises **refused**, which means the token may not read this document's history (see Scope › *History permission*).
  **(6) Visibility probe.** Given a set of allowed document-type names, the client returns how many documents visible to its token have a document type outside that set or none at all. This is the question "does the dedicated user see anything but bills" (proposal 0002 *Open questions*, *Paperless permissions*).
  **(7) Token from the Secret Service.** The lookup runs libsecret's `secret-tool lookup` with exactly the attributes `service` = `autobook` and `paperless` = the configured base URL, with any trailing `/` removed (the stub asserts its argv is `lookup service autobook paperless <url>`). It returns the secret without its trailing newline. The test puts a stub `secret-tool` script on `PATH` (in `tmp_path`, via `monkeypatch`). A missing entry (exit 1, empty output) and a missing `secret-tool` each raise the client's error, and the error text never contains a token.
  **(8) The fake keeps the live contract.** The in-memory fake `tests/fakes/paperless.py` is typed as the `PaperlessReader` protocol, so mypy strict in the gate checks it. A set of **contract assertions** passes against the fake seeded with the world of (1): the same records, the same skip counts, inclusive date bounds, type filtering, history actors and the probe. The assertions live in one helper so that the live test below can reuse them.
  With the production change reverted, every one of these tests fails; with it applied, all pass.
  **Supplementary evidence (not binding, the same C4-verify run when Docker is present):** `tests/live/test_paperless_client.py` (marker `live_paperless`, skipped unless `AUTOBOOK_PAPERLESS_TOKENS` is set, as `tests/live/test_testenv_paperless.py:22-27`) runs the live client against the testenv paperless-ngx 3.3.0 with the restricted `autobook` token. Over 2026-01-01…2026-02-28, with types `Rechnung` and `Gutschrift` and field `Betrag`, it finds `bill_market` (4290 EUR), `bill_energy` and `bill_energy_dup` (two ids, one checksum), `bill_no_corr` (correspondent `None`) and `credit_note` (490 EUR). It finds no `Kontoauszug` document. The **history** of `bill_market`, read by a client holding the seed's `admin` token, names `admin`. Read by the restricted `autobook` token, the same call raises **refused**. That records the 3.3.0 permission rule as a test (Scope › *History permission*). The probe with allowed `{Rechnung, Gutschrift, Kontoauszug}` returns exactly 1, the seeded unowned `Privat` document. The live test also runs the contract assertions of (8) against the live client. The D0 date-field spike is added to `tests/live/test_testenv_paperless.py`: `custom_field_query=["Rechnungsdatum","range",["2026-01-01","2026-01-09"]]` finds exactly `bill_market` (field value 2026-01-02) and `credit_note` (2026-01-05). Record that in `testenv/README.md`.
  *Checked at Plan on a throwaway testenv (paperless-ngx 3.3.0, seed of `7f84b1d`, the `autobook` token):*
  - `created` is 2026-01-02 for `bill_market`, 2026-01-01 for both energy bills (paperless read "Januar 2026" first), 2026-02-14 for `bill_no_corr` and 2026-01-05 for `credit_note`. All of them fall inside the range above.
  - The monetary values come back as `EUR42.90`, `EUR59.00` and `EUR4.90`.
  - The `range` query above returns exactly those two documents. `AND` of `gte` and `lte` gives the same result.
  - `?fields=id,created,correspondent,document_type,custom_fields,tags` returns only those keys. Without it, the list carries `content`, `title`, `notes` and more.
  - `next` is an absolute URL on the configured origin (`http://paperless:8000/api/documents/?page=2…`).
  - `/metadata/` returns `original_checksum` to the `autobook` token.
  - `/history/` returns **403 "Insufficient permissions"** to the `autobook` token, even after `auditlog.view_logentry` was granted to it by hand.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Add the paperless **read** side in a new module, `src/autobook/pipeline/paperless.py`. It is the paperless client that ch.5's bill matcher uses, and the only module in Autobook that opens a network connection.
  **Contents of the module:**
  - a `PaperlessReader` protocol (`typing.Protocol`) covering the bill query, document history and the visibility probe;
  - a frozen `Bill` record holding exactly the fields of criterion (1), and the query result: records plus skip counts by reason;
  - the history-entry record;
  - the live client;
  - the Secret Service token lookup;
  - the client's error types: unreachable, refused, audit-log-disabled, configuration, secret.
  **Live client.** It takes the base URL (`http` or `https` only), the token, and per-call names; there is no configuration file. It resolves names to ids through the API once per call, as the seed's `by_name` does. It pins `Accept: application/json; version=10`, sets a timeout on every request, follows `next` only on the configured origin and never carries the token across origins, and issues `GET` only. It reads the checksum from `/api/documents/{id}/metadata/` **without** `?version=` pinning, which is the current version. That is right for deduplicating bills: one stored file, one checksum. Say so in ch.5, because which representation is read is a NEEDS-HUMAN item. Request only the fields the record needs, so that `content` and `title` are never transferred. 3.3.0 honours `?fields=…` on the document list, as checked at Plan.
  **History permission (a D0 finding, recorded here and not resolved).** In paperless-ngx 3.3.0, `GET /api/documents/{id}/history/` (`src/documents/views.py:2007-2018` in the image) requires **both** the `auditlog.view_logentry` permission **and** that the document is unowned, owned by the requesting user, or the user is a superuser. A dedicated view-only user that does not own the bills therefore can **never** read their history. Yet proposal 0002 §5.2 tag provenance assumes it can, while the permission model (0002 *Open questions*, ch.14) needs every other document owned. This slice only makes the client report the two refusals distinctly (criterion 5) and records the rule in `testenv/README.md` and in ch.5's description of the client. Choosing between them (bills owned by the Autobook user, or provenance read some other way) is a design question for the human and for D4, filed as **Ralphovi/autobook#146**. It is **out of scope** here, and D2 does not need history. The PR body says `Refs #146`.
  **Standard library only.** Use `urllib.request`/`http.client`, `json`, `decimal` and `subprocess` for `secret-tool`. Add **no** dependency: `pyproject.toml` stays unchanged (ADR-0005/0007, and the issue says "not `requests`"). ruff's `S` rules apply to `src/`: any `noqa` (e.g. `S310`, `S603`) carries its reason inline. A `noqa` on the `secret-tool` call cites the AGENTS.md exception below.
  **`secret-tool` is a recorded exception (human decision at Plan review).** `AGENTS.md:128` says Autobook "starts no editor and no other program", and the rubric's *Boundary* class (`AGENTS.md:681`) lists "any other program". The human chose to keep `secret-tool` and record a narrow exception in this PR, not to add a D-Bus dependency. In the same PR, amend both places:
  - `:128`: the sole exception is libsecret's `secret-tool lookup`, run to read Autobook's own credential from the Secret Service (`:541`). Autobook never runs it to store or clear a secret, and starts nothing else.
  - `:681`: "any other program" excludes that one lookup.
  The call itself must stay exactly that narrow:
  - an argv list with no shell, running `secret-tool lookup` and nothing else;
  - the token is read from stdout and never passed on the command line;
  - stderr is not echoed into errors or logs;
  - a timeout is set.
  `secret-tool` is resolved from `PATH`, so the test's stub is the one that runs.
  **Fake.** Add `tests/fakes/__init__.py` and `tests/fakes/paperless.py`: an in-memory `PaperlessReader` built from a list of synthetic documents, with the same filtering, inclusive bounds, skip reasons, history and probe semantics as the live client, and no network. #28 and #29 will use it, so keep it importable as `tests.fakes.paperless` and fully typed.
  **Skeleton.** Add `autobook.pipeline.paperless` to `IMPLEMENTED` in `tests/test_skeleton.py:22`.
  **Docs currency (AGENTS.md / ch.8 §8.9, same PR):**
  - `AGENTS.md:128` and `:681`: the `secret-tool lookup` exception above, worded as narrowly as it is stated there.
  - ch.5: the package-layout row (`05-building-block-view.md:28`) lists `paperless`. Replace the **[OPEN]** sentence at `:420-425` with the settled statement (Autobook keeps its read client, proposal 0005 *Relation to the other proposals*, #103), and describe the reader's API and its error types.
  - ch.8 §8.8 (`08-crosscutting-concepts.md:255`): the paperless token's Secret Service attributes, exactly as criterion (7) pins them (`service=autobook`, `paperless=<base URL without trailing />`), and the `secret-tool store` line the human runs. #29 and the human's real run depend on these names.
  - `.oss-scanner/threat_model.md:32-34`: rewrite the **paperless-ngx client** bullet so it describes what the code now does. The advisory `T2-threat-model` gate already flags any patch to `src/autobook/*paperless*` that leaves this file untouched. Check must find these five statements in the bullet:
    1. it issues `GET` only;
    2. it sends the token only to the configured origin, never across a `next` link or redirect to another origin;
    3. it requests only metadata fields, never `content` or `title`, and never logs them;
    4. the token comes from the Secret Service;
    5. it downloads no statement, and stamping does not exist yet.
    Rewriting the rest of that file is out of scope.
  - `testenv/README.md:71-72` (*What the environment showed*): the date-field query, the `fields=` finding, and the history permission rule.
  **Out of scope:**
  - matching (#28) and the report (#29);
  - any write to paperless or stamping (#41);
  - statement download (the driver's job);
  - correspondent-name lookup and anything about the review file;
  - the TOML configuration file and any config key;
  - retries, caching and `?version=` pinning;
  - closing the **[OPEN]** permission markers in ch.3:56, ch.14 §14.3/§14.5 and proposal 0002. Those close on the human's D2 run over the real instance, not here.
  - any real document, correspondent name, amount or token in a fixture.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (146 of 160 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: AGENTS.md src/autobook/pipeline/paperless.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #27, which adds Autobook’s read-only paperless-ngx client for bill metadata, document history, visibility counts and Secret Service token lookup.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines eight observable outcomes and a test-body failure oracle, which gives this read-client slice a clear acceptance boundary (`brief.md:10–19`, `brief.md:29–34`). |
| C2 Reproduction (red pre-fix) | PASS | With the client stashed, the existing matcher raised `NotImplementedError` and all 52 independently runnable client cases failed in their test bodies. The frozen run records all 140 client-module cases failing before the fix (`src/autobook/pipeline/bill_matcher.py:18`, `review-isolated-red.log:264`, `gate-logs/C4-verify.log:3542`). |
| C3 Change | PASS | The read-only slice preserves the matcher and ledger boundaries, requires no new package, and keeps the approved executable exception to reading Autobook’s own credential (`src/autobook/pipeline/paperless.py:32`, `AGENTS.md:128`, `docs/design/architecture/05-building-block-view.md:427`). |
| C4 Verification (red→green) | PASS | The local subset went 52 red to 52 green. The frozen run records 141 host and five Docker failures before the fix, then 145 host and 15 Docker passes, with no collection or setup errors. The nox run succeeded and the container collected 683 cases (`review-isolated-green.log:2`, `gate-logs/C4-verify.log:15–20`, `gate-logs/C4-verify.log:3541–3542`, `gate-logs/C4-verify.log:3649–3651`, `gate-logs/C4-ci.log:99–107`, `gate-logs/C4-testenv-collect.log:41–42`). |
| C5 Causal adequacy | PASS | Continuation requests preserve the original field selection and filters on the configured origin. The count, empty-page and duplicate-ID checks keep incomplete or repeated results out of matching. A truncated refusal also retains its known HTTP status (`src/autobook/pipeline/paperless.py:474–507`, `src/autobook/pipeline/paperless.py:547–557`, `tests/test_paperless.py:590`, `tests/test_paperless.py:682`, `tests/test_paperless.py:839`). |
| T1 Structure | PASS | The reader protocol lets the next two slices use the same live and fake contracts, and the strict type run verifies the fake’s conformance (`src/autobook/pipeline/paperless.py:161`, `tests/fakes/paperless.py:132`, `tests/fakes/paperless_contract.py:52`, `gate-logs/C4-ci.log:25–31`). |
| T2 Shape | NEEDS-HUMAN | Decide whether the metadata-only boundary permits receiving and parsing raw history changes — the fixture includes title and content values in the response even though the reader returns only timestamps and usernames. The threat-model touch check passed (`.oss-scanner/threat_model.md:39–46`, `tests/test_paperless.py:221–228`, `src/autobook/pipeline/paperless.py:401–415`, `src/autobook/pipeline/paperless.py:561–565`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | NEEDS-HUMAN | Confirm the real Secret Service lookup, untyped-document visibility and the audit-disabled response format — the keyring is stubbed, untyped visibility has a documented ad hoc run outside the frozen suite, and audit-disabled classification rests on a source reading and a plain-text fixture (`tests/test_paperless.py:1050–1086`, `testenv/README.md:84–95`, `testenv/compose.yaml:89`, `src/autobook/pipeline/paperless.py:401–407`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive PR-body and commit-message audit reruns at publish (`check-gates.json:104–112`, `gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm affected-path coverage of merged and closed or rejected work — the brief records a path-based search and related PRs, and the supplied checkout has only the snapshot commit and no remote or PR metadata (`brief.md:100`, `src/autobook/pipeline/bill_matcher.py:16`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the current version’s original checksum for deduplication and confirm that the reader’s metadata and visibility counts meet D2’s needs on the intended instance — re-versioned files and the instance’s permission setup determine which bills can be matched safely (`docs/design/architecture/05-building-block-view.md:435–448`, `docs/design/architecture/05-building-block-view.md:478–487`). |

The target matched the supplied patch and was restored after the reruns. This sandbox denied loopback sockets and Docker daemon access, and its system Python lacked scikit-learn for the full selection. The frozen logs supply those runs. Local checks also passed for the import boundary, documentation, spell-check and the licence checker’s unit tests.

For runtime sign-off:

- On the intended desktop, store the token using the documented attributes and run `PYTHONPATH=src python3 -c 'import sys; from autobook.pipeline.paperless import lookup_token; assert lookup_token(sys.argv[1])' "$PAPERLESS_URL"`. A successful lookup exits zero without printing the secret. The reviewer’s session-bus probe was denied (`docs/design/architecture/08-crosscutting-concepts.md:266–283`).
- In a disposable testenv, run `testenv/run up` and `testenv/run shell`. Using the synthetic seed’s admin token, send `PATCH /api/documents/{bill_market_id}/` with `{"document_type": null}`. With the restricted token, `PaperlessClient.count_outside_types(("Rechnung", "Gutschrift", "Kontoauszug"))` should increase from one to two (`tests/live/test_paperless_client.py:141`, `testenv/README.md:84–87`).
- In a fresh disposable testenv, set `PAPERLESS_AUDIT_LOG_ENABLED` to `"false"` in the Compose file before `testenv/run up`. From `testenv/run shell`, use the seed’s admin token and `bill_market` ID to call `PaperlessClient.history()`. Expect `AuditLogDisabledError`. A local transport-free probe classified the plain body that way and classified JSON string and JSON object forms as `PaperlessRefusedError`, so the wire format determines the result (`testenv/compose.yaml:89`, `tests/live/test_paperless_client.py:125–138`, `src/autobook/pipeline/paperless.py:401–407`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 27 / paperless-read-client

Scope: `patch.diff` against `$PDCA_TARGET` (`src/autobook/pipeline/paperless.py` and the new tests and fakes). Probes are in `probes/` in this sandbox. They run against the target's `src/` with synthetic data only.

## Red→green evidence: could not refute

- `gate-logs/C4-verify.log` (red leg): every test in `tests/test_paperless.py` and `tests/live/test_paperless_client.py` fails in the red leg with `ModuleNotFoundError: autobook.pipeline.paperless`. That error is raised inside the test bodies, through `_client()` (`tests/test_paperless.py:254-257`), or inside the contract helper's import. It is not a collection or setup error. Of the 14 tests that pass in the red leg, 4 are on the host and 10 in the test environment. On the host, all 140 tests of `tests/test_paperless.py` fail, plus `test_every_block_has_one_entry_point_that_is_not_implemented`. The 4 that pass are the other `tests/test_skeleton.py` tests. In the test environment, the 5 `tests/live/test_paperless_client.py` tests fail, and the 10 that pass are the `tests/live/test_testenv_paperless.py` smoke tests. Those don't use the new module, so the evidence doesn't depend on them. I checked this by comparing the collected test ids with the `FAILED` lines.
- The loopback server in `tests/test_paperless.py:161-200` is not a tautology. It applies `document_type__id__in`, `document_type__id__none` and `created__gte`/`created__lte` to the synthetic world. It caps the page size at 7, so pagination really happens. It honours `fields=` and serves `title` and `content` when `fields=` is absent. So the bill-query, probe and field-selection tests exercise the production code against real filtering.
- Re-run on this host: 144 of 145 tests pass with the fix. The one failure is `tests/test_skeleton.py::test_building_blocks_and_contracts_do_not_import_gnucash`, from `No module named 'sklearn'` in my sandbox interpreter. That is a missing tool, not a defect, and the same test is green in the gate's run.
- The fake is checked against `PaperlessReader` by mypy strict (`tests/fakes/paperless.py:134`; `noxfile.py:58` includes `tests` in `SOURCES`).

## Attacks on the fix

- **Not followed or leaked across origins (could not refute).** `paperless.py:529-559` always connects to the configured `(scheme, host, port)`. Of a `next` link, only the page number is used (`:505-507`, `:511-527`). `http.client` follows no redirect and reads no proxy variable. A 3xx becomes `PaperlessRefusedError` (`:562-563`). No crafted `next` link or `Location` header can make it open a connection anywhere else.
- **Money (could not refute).** `parse_total` (`paperless.py:190-210`) builds the amount from a string with `Decimal` and converts it with `as_integer_ratio`, so no float is involved and nothing is rounded. Values I tried:
  - `EUR-0.00` and `EUR0` → not positive;
  - `EUR42.` and `EUR+5` → unparseable;
  - `EUR42.90\n` → unparseable, because `.` does not match a newline under `fullmatch`;
  - a bare integer or float JSON value → unparseable;
  - `EUR00042.90` → 4290.

  The currency is carried as-is, never assumed.
- Low severity, not blocking: **offset pagination can still drop a bill silently** (`paperless.py:474-509`). The docstring at `:479-481` says the count checks stop rows from falling short of `count`. A concurrent delete and insert during the walk gets past them. In `probes/probe_race.py`, a document already read on page 1 is deleted and a new one is consumed before page 2. `count` stays at 8, the ids are all distinct, `len(seen) == count`, and `bills()` returns successfully. Bill 4 is missing, and the deleted bill 2 is returned. The impact is limited: #28 would leave a line unlinked, and nothing reaches the ledger from this. It does contradict the docstring, though. A cheap fix is to ask for `page_size` up to paperless's maximum, so that one request returns the whole list in practice. Alternatively, reword the docstring. A follow-up issue is enough for this; it is not a round.
- Low severity, not blocking: **a base URL that `http.client` refuses is reported as unreachable, not as a configuration error.** `_base_url` (`paperless.py:254-268`) accepts `http://127.0.0.1:1/my docs`. Every call then raises `PaperlessUnreachableError ... (InvalidURL)` (`:550-557`), which sends the user looking at the network when the problem is a typo. Nothing leaks.

## Leak invariant: one concrete gap

- NEEDS-HUMAN [impl] — The `from None` comments at `paperless.py:298` and `:311` promise more than they do. `raise ... from None` inside an `except` block only sets `__suppress_context__`. The original exception stays reachable as `__context__`:
  - **Token.** With a stub `secret-tool` that prints `tok-SECRET-\377\n`, `lookup_token()` raises `PaperlessSecretError` whose `e.__context__.object == b'tok-SECRET-\xff\n'`: the secret's bytes. The comment at `:311` says this is exactly what it prevents.
  - **Partial stdout.** The `TimeoutExpired` case at `:297-301` keeps its partial `stdout` the same way.
  - **Document content.** In `_shape` (`:213-219`), a truncated JSON body keeps `JSONDecodeError.doc` (the whole body, title and content included) on `e.__context__`. I checked this with `probes/probe_misc.py`.

  `traceback.format_exception` and `logging` respect `__suppress_context__`, so the exception text and the `caplog` criterion still hold. But the brief's invariant covers "its exceptions" as a whole, and these objects leave the client carrying the token or the content. The fix is mechanical: decide inside the `except` and `raise` after the block (or set `error.__context__ = None`). Add a test that asserts `e.__context__ is None`, or that no secret or content string can be reached from the exception chain. Scope: this diff only; the code is new.

## Verdict claims

- `check-gates.json` C4-verify "146 of 160 failed": confirmed. All of the evidence is in the failing paperless tests (see above), and I found nothing the gates claim that they do not show.
- T3 (real `secret-tool`, a real untyped document on 3.3.0) is still provisional. It was already deferred to the human in iteration 1, so I am not filing it again.

Summary: I tried to refute the red→green evidence (a parallel implementation, tautological server filtering, setup or collection errors), origin binding, money parsing and field selection, and could not. The one concrete defect is the exception-context retention. The two low-severity notes under *Attacks on the fix* are for a follow-up issue, not another round.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 27 / paperless-read-client

**Attacker-reachable inputs this diff touches:** item 7 of the threat model, paperless-ngx metadata and the document list. That means every JSON body, status line, `next` link and redirect the configured paperless (or a proxy in front of it) returns to `PaperlessClient`, including document-author-controlled custom-field totals, `created` dates, history entries, and `/metadata/`. Two trusted inputs also reach the new code: the configured base URL (user config) and the token (from the Secret Service), through `secret-tool` stdout.

## Findings

No finding at Critical, High or Medium. No NEEDS-HUMAN item. The patch holds the brief's invariant on every path I could reach. What I checked, each against the code:

- **Token goes to one origin only.** `_get` (`src/autobook/pipeline/paperless.py:529-559`) opens `http.client.HTTP(S)Connection` to the stored `(scheme, host, port)`. It follows no redirect: a 3xx becomes `PaperlessRefusedError` at `:562-563`. It reads no proxy variables. A `next` link is never requested as given. `_next_page` (`:511-527`) checks the link's origin against the configured one (hostname lowercased, default port filled in), its path, and that it carries exactly one numeric `page`. Each page is then rebuilt from the client's own query (`:507`), so a same-origin continuation that drops `fields` cannot pull in `title` or `content` (the round-1 C5 finding). Rows carrying extra keys are refused anyway (`:364-368`). HTTPS uses the default verifying context. Tests: `:488`, `:517`, `:549`, `:590`, `:620`.
- **Header and URL injection.** The token is limited to printable ASCII with no space (`:78`, `:327`), so a CR/LF in a stored secret cannot inject a header, and the error does not quote it (test `:951`). The base URL rejects userinfo, query and fragment (`:262-267`). Document ids are formatted with `:d` (`:402`, `:465`). Query values pass through `urlencode`.
- **Money.** A document author controls the custom-field text. `parse_total` (`:190-210`) accepts only `[A-Z]{3}` plus an ASCII decimal of at most 15 integer digits. It checks the decimal count before building the `Decimal`, rejects values ≤ 0, and computes cents exactly from `as_integer_ratio` with no dependence on the decimal context. A JSON number (a float from `json.loads`) is not a `str`, so it becomes `UNPARSEABLE` and never reaches `Decimal`. Unicode digits are rejected (the regex ranges are ASCII). Every reason is counted and none is rounded. Tests: `tests/test_paperless.py:402`, `:435`.
- **Nothing leaks.** The module logs nothing. Every `_shape`, `_get` and `lookup_token` error is raised `from None`, and its text holds only a type, a status or a location, never a body, a name or the token. A refusal with a truncated body keeps its status (`:550-553`, the round-1 T5 finding). History keeps only `timestamp` and `actor.username` (`:409-415`). `changes` is never read. Tests feed title, content and token into status lines, bodies and HTML and check both the exception text and `caplog` at DEBUG (`tests/test_paperless.py:762-956`).
- **`secret-tool`.** The argv is a list with no shell and the URL is validated first (`:281`), so it cannot start with `-`. stdin is `/dev/null`. stderr is dropped and the timeout is set. A `TimeoutExpired` (which carries the partial stdout) and a `UnicodeDecodeError` (which carries the secret's bytes) are both suppressed with `from None` (`:297-312`). This matches the narrow exception AGENTS.md records. Tests: `tests/test_paperless.py:1066-1122`.
- **Pagination hang and duplicates (round-1 finding).** `_rows` (`:474-509`) now rejects an empty non-last page, a page whose rows push the total past `count`, a total that falls short of `count`, and an id seen twice. The endless `results: []` walk and the duplicate `Bill` case are closed. Tests: `:563`, `:682`, `:721`.
- **The server can ignore a filter.** `bills()` checks every returned row's type and `created` range again on the client and fails if one is outside (`:381-382`). An empty type list is refused, so it cannot mean "all documents" (`:347-349`).
- **Fixtures.** Only invented data: the token `synthetic-token-…`, the seed's invented names and amounts. No IBAN or real document in `tests/` or `tests/fakes/`.

Low observations, filed for the record and not as findings (both fall under Low, "reachable only through a misconfiguration", or are outside the threat model's scope because paperless-ngx itself is out of scope):

- Low — `src/autobook/pipeline/paperless.py:539,549`: the timeout applies to each socket operation, not to the whole request, and `response.read()` has no size limit. A misbehaving server or proxy at the configured origin can drip bytes to stall a call for a long time, or send a very large body. A document author cannot trigger this, because list rows are field-limited and the history body only holds what paperless stores. The total work is also bounded by the server's own `count`. No action needed for this slice.
- Low — `src/autobook/pipeline/paperless.py:249,325`: a plain `http://` URL to a non-loopback host is accepted, so the token then crosses the network in clear text. The brief allows `http` explicitly (testenv is http on an internal network), and choosing it is the user's configuration.

Gate evidence: the C4-verify green leg passes 145 host tests and 15 testenv tests with no failures (`gate-logs/C4-verify.log:15-19`). The red leg fails 146 of 160 as intended.

**Verdict:** the inputs paperless controls reach `bills()`, `history()`, `count_outside_types()` and the pagination walk. I checked the origin binding, redirects, proxies, header injection, money parsing, content and token leakage through errors and logs, the `secret-tool` invocation, the pagination bounds and duplicate ids, and the re-check of filters the server ignores. No security finding needs a human or another build round.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T2 Shape — Decide whether the metadata-only boundary permits receiving and parsing raw history changes — the fixture includes title and content values in the response even though the reader returns only timestamps and usernames. The threat-model touch check passed (`.oss-scanner/threat_model.md:39–46`, `tests/test_paperless.py:221–228`, `src/autobook/pipeline/paperless.py:401–415`, `src/autobook/pipeline/paperless.py:561–565`, `gate-logs/T2-threat-model.log:10`).
- [ ] T3 Runtime — Confirm the real Secret Service lookup, untyped-document visibility and the audit-disabled response format — the keyring is stubbed, untyped visibility has a documented ad hoc run outside the frozen suite, and audit-disabled classification rests on a source reading and a plain-text fixture (`tests/test_paperless.py:1050–1086`, `testenv/README.md:84–95`, `testenv/compose.yaml:89`, `src/autobook/pipeline/paperless.py:401–407`).
- [ ] T5 Judgment — Confirm affected-path coverage of merged and closed or rejected work — the brief records a path-based search and related PRs, and the supplied checkout has only the snapshot commit and no remote or PR metadata (`brief.md:100`, `src/autobook/pipeline/bill_matcher.py:16`).
- [ ] Validation — fitness-to-purpose — Approve the current version’s original checksum for deduplication and confirm that the reader’s metadata and visibility counts meet D2’s needs on the intended instance — re-versioned files and the instance’s permission setup determine which bills can be matched safely (`docs/design/architecture/05-building-block-view.md:435–448`, `docs/design/architecture/05-building-block-view.md:478–487`).
- [ ] The `from None` comments at `paperless.py:298` and `:311` promise more than they do. `raise ... from None` inside an `except` block only sets `__suppress_context__`. The original exception stays reachable as `__context__`:
- [ ] **The Secret Service lookup conflicts with a MUST rule in AGENTS.md.** The brief's Scope says the module uses "`subprocess` for `secret-tool`", and criterion (7) says "The lookup runs libsecret's `secret-tool lookup`". But `AGENTS.md:128` says "**Autobook is not the driver.** It starts no editor and no other program". The review rubric's *Boundary* defect class (`AGENTS.md:681`) lists "Autobook starting an editor, the converter or any other program". `AGENTS.md:541` says "via libsecret", not via a CLI. The brief never mentions this conflict. It only pre-authorises `noqa: S603`, which hides the lint signal instead of resolving the rule. A reviewer applying the rubric must flag the binding criterion (7). The alternatives are not free:
- [ ] **Criterion (7) checks against attributes that don't exist yet, so it can't be falsified.** "with the attributes ch.8 §8.8 documents", but ch.8 §8.8 (`08-crosscutting-concepts.md:255-264`) documents no Secret Service attributes. It only says "they go in the Secret Service". This patch writes those attributes into ch.8 itself, so any attribute set passes. The test and the doc just have to agree with each other. If the attribute names matter (#29 and the human's real `secret-tool store` both depend on them), the brief should pin them now, e.g. `service=autobook` and `paperless=<base-url>`. Then Check has a fixed value to test against.
- [ ] **The brief's statements about the live tests contradict the issue and AGENTS.md.** The issue (`notes.json`) says "One `live_paperless` test, deselected from the gate" and "the live test runs only by hand". `AGENTS.md:61-63` says live-paperless tests "are not part of `gate`". The brief goes further on three points:
- [ ] **The docs edits go beyond one module.** Besides ch.5 and ch.8, Scope rewrites the `.oss-scanner/threat_model.md:32-34` bullet. That bullet currently describes listing statements, downloading statement originals and stamping. Scope also adds three findings to `testenv/README.md` (one of them the history-permission rule tracked as #146). Each is defensible under the AGENTS.md docs-currency rule. But the threat-model rewrite is a security-surface statement no gate checks, and the brief's own criterion never mentions it. Either drop it to a follow-up, or name the exact sentence Check must find there.
- [ ] size backstop — this slice is behaving oversized: patch is 106 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Confirm prior art by affected path and across closed or rejected work before sign-off. The brief records path checks and dispositions, and the supplied checkout contains one synthetic base commit with no remotes (`brief.md:100`).
- [ ] `testenv/seed/seed_paperless.py:200-207` (diff lines 761-779) is a change the brief does not list. It brings in an operational requirement the brief did not foresee. Name resolution (`paperless.py:418-433`, via `/api/document_types/?name__iexact=`) only works if Autobook's paperless user owns the bill and credit-note document types, or has been granted view on them. Without that, a restricted token gets `PaperlessConfigurationError`. The patch reports this honestly (ch.5 "Two permission rules", `testenv/README.md` lines added at :75-78). But the seed grant now shapes the world the supplementary live evidence was measured in, and the human's real D2 run (#29) will need the same grant. Whoever owns the permission model (ch.3:56, ch.14 [OPEN] markers) should confirm that granting view on types is acceptable, rather than taking type ids from configuration later.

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
- Iteration delta (if iterating): Rebuild for implementation fixes only; scope and slicing unchanged (size backstop is test-heavy, not a split). 1. Exception-chain leak (adversary, paperless.py:297-312 and _shape :213-219): `raise ... from None` inside `except` still leaves the original exception on `__context__` — the secret's bytes (UnicodeDecodeError.object), partial stdout (TimeoutExpired), and the full response body (JSONDecodeError.doc, title/content included). Decide inside the `except`, raise after the block (or clear `__context__`), and fix the misleading comments. Add tests asserting `e.__context__ is None` / no token or synthetic title/content reachable anywhere on the exception chain, for lookup_token and every _shape/_get error path. 2. Pagination can silently drop a bill (paperless.py:474-509): a concurrent delete+insert between pages passes the count/duplicate checks. Request page_size up to paperless's maximum so one request returns the list in practice, and make the docstring claim only what the checks guarantee. Add a loopback test. 3. Base URL that http.client rejects (e.g. `http://127.0.0.1:1/my docs`) is reported as PaperlessUnreachableError; validate it in _base_url (paperless.py:254-268) and raise the configuration error instead. Add a test. Keep everything else as built — security review found nothing; do not regress origin binding, field selection, or money parsing.
- By / date: Eduard Ralph / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
