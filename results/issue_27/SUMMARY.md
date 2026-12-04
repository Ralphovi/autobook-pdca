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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (165 of 179 failed), green with it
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

Issue #27 adds Autobook’s read-only paperless-ngx client for bill metadata, document history and a visibility count, with Secret Service token lookup and a typed test fake.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines an observable read contract for the later matcher and report, including failure classes and credential handling (`brief.md:9`, `src/autobook/pipeline/paperless.py:172`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, the matcher still raised `NotImplementedError` and 59 selected cases failed in their test bodies because the reader was absent, with zero setup or collection errors (`src/autobook/pipeline/bill_matcher.py:16`, `tests/test_paperless.py:1330`). |
| C3 Change | PASS | The two requested corrections cover over-nested JSON and the document-type permissions needed for real-instance setup. The accepted seed grants support the restricted test account (`src/autobook/pipeline/paperless.py:87`, `docs/design/architecture/08-crosscutting-concepts.md:282`, `testenv/seed/seed_paperless.py:203`). |
| C4 Verification (red→green) | PASS | All 59 selected cases passed after restore. The frozen verifier recorded 160 host and 5 container failures before the fix and 164 host and 15 container passes with it applied. The CI and testenv collection logs also show success (`gate-logs/C4-verify.log:15`, `gate-logs/C4-verify.log:4402`, `gate-logs/C4-verify.log:4510`, `gate-logs/C4-ci.log:99`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The shared JSON error boundary catches the decoder failure at its source, so a deeply nested reply reaches callers as a sanitized client error with an empty exception chain (`src/autobook/pipeline/paperless.py:224`, `src/autobook/pipeline/paperless.py:624`). |
| T1 Structure | PASS | The protocol gives the matcher and report a stable read interface and lets their tests substitute the in-memory fake. Strict mypy passed (`src/autobook/pipeline/paperless.py:172`, `tests/fakes/paperless.py:134`, `gate-logs/C4-ci.log:29`). |
| T2 Shape | PASS | The origin and GET-only boundaries match the threat model, which records all five requested controls and the accepted 3.3.0 response limits (`src/autobook/pipeline/paperless.py:572`, `src/autobook/pipeline/paperless.py:590`, `.oss-scanner/threat_model.md:32`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The frozen run exercised paperless-ngx 3.3.0 with the restricted seed account, including paginated bills, history refusal and the visibility count (`tests/live/test_paperless_client.py:106`, `tests/live/test_paperless_client.py:125`, `tests/live/test_paperless_client.py:141`, `gate-logs/C4-verify.log:17`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The deferred gate performs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | The regression checks that the decoder actually hits its nesting limit and that the client error has an empty chain. The setup note names the required grants and explains the configuration failure an operator will see without them (`tests/test_paperless.py:960`, `docs/design/architecture/08-crosscutting-concepts.md:282`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the deployed account can resolve the bill, credit-note and statement types and retrieve its token from the real Secret Service — the Docker seed supplies explicit grants and the token tests use a PATH stub, so deployment depends on those settings (`docs/design/architecture/08-crosscutting-concepts.md:266`, `tests/test_paperless.py:1273`, `testenv/seed/seed_paperless.py:203`). |

The local run collected all 179 cases in the changed test modules. Socket creation and Docker access were denied in the review sandbox. The local `nox -s gate` passed spelling, docs and the licence checker’s unit tests. Dependency installation blocked the other sessions, and missing Beancount and scikit-learn blocked local whole-suite collection. The frozen CI log records the successful full gate, and the frozen Docker collection log records 702 collected cases. I independently checked the threat model against the patch and verified that the restored target matched the supplied diff.

A probe substituted the same deeply nested response used by the regression test at the HTTP response boundary. It reproduced the raw `RecursionError` when the added exception type was removed in memory, then observed `PaperlessError` with `__cause__` and `__context__` both empty with the fix in place (`tests/test_paperless.py:957`, `src/autobook/pipeline/paperless.py:87`).

The previous sign-off accepted the brief’s prior-art search by affected path, including merged and closed work. Local Git confirms the pre-fix file state from the disposable checkout’s single synthetic base commit (`brief.md:100`, `brief.md:137`).

For deployment validation, use the credentials setup in section 8.8. From the repository root with `PAPERLESS_URL` set to the deployed instance URL, the following read-only check resolves the three type names with Autobook’s stored token and prints only the number of visible documents outside those types. Compare the count with the access intended for the dedicated account.

```sh
PAPERLESS_URL="$PAPERLESS_URL" PYTHONPATH=src python3 - <<'PY'
import os
from autobook.pipeline.paperless import PaperlessClient, lookup_token

url = os.environ["PAPERLESS_URL"]
reader = PaperlessClient(url, lookup_token(url))
print(reader.count_outside_types({"Rechnung", "Gutschrift", "Kontoauszug"}))
PY
```

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 27 / paperless-read-client (iteration 4)

The iteration-3 sign-off limits this round to two items: `RecursionError` in `_SHAPE_ERRORS` with a loopback test, and the ch.8 view-grant note. It cleared everything else and said not to reopen it. I attacked only those two items and the evidence for them.

**Result: I could not refute the fix. There are no NEEDS-HUMAN findings.**

## Refutation attempts

- **The red→green evidence holds, and the test fails for the right reason** (`src/autobook/pipeline/paperless.py:87`, `tests/test_paperless.py:960-981`). In a sandbox copy on Python 3.14, the full `tests/test_paperless.py` passes (159 passed). I then removed only `RecursionError` from `_SHAPE_ERRORS`. Exactly one test failed, `test_an_answer_nested_too_deeply_is_an_error_that_chains_to_nothing`, with the bare `RecursionError` from `json/decoder.py`. The other 158 still passed. Putting it back made the run green again. The test calls the production path: `_bills(_client(server.url))` goes through `_get` → `_decode` → `_shaped("answer", json.loads, …)` (`paperless.py:627`). The test is not tautological. It asserts `type(...) is PaperlessError` exactly, so a subclass would fail it. It checks that the message names the v10 shape, that the exception chain is empty (`:980`), and it runs `_assert_leaks_nothing`. The frozen `gate-logs/C4-verify.log:2674` also shows the test red in the reverted leg.
- **The test's precondition holds on other Pythons** (`tests/test_paperless.py:967`). The test assumes that `json.loads(b"["*200000 + b"]"*200000)` raises `RecursionError` and does not crash the interpreter. I confirmed that on Python 3.12, 3.13 and 3.14. No 3.11 interpreter was available here, and the gate's own run was `test-3.14` only (`gate-logs/C4-ci.log:104`). The CI matrix covers 3.11, and 3.11's C JSON scanner also uses `Py_EnterRecursiveCall`, so I see no reason to expect a different result. This is a note, not a refutation.
- **The error chains to nothing** (`paperless.py:233-235`). `contextlib.suppress` ends the handling of the `RecursionError`, and `PaperlessError` is raised after the `with` block, so `__context__` is None. A deep `RecursionError` unwinds to the shallow `__exit__` before suppression runs, so suppression cannot itself fail for lack of stack.
- **Nesting just below the limit does not get through later** (`paperless.py:276-319`). I passed a decodable value nested 990 deep through `_listed` (as the total, and as `tags`), `_named_rows` (as `name`) and `_history_entries` (as `actor.username`). The total became `SkipReason.UNPARSEABLE`. Every other case raised `PaperlessError` with `__context__` None. No helper recurses over a value (no `repr`, and no deep `==` against a list), so there is no second `RecursionError` outside `_shaped`.
- **Other exception types are covered** (`paperless.py:87`). These are the error types paperless's JSON can still cause:
  - invalid UTF-8 raises `UnicodeDecodeError`;
  - an oversized integer string raises `ValueError` (the int-digits limit);
  - a lone-surrogate date raises `UnicodeEncodeError`.

  All three are `ValueError` subclasses, so `_SHAPE_ERRORS` catches them. I found no path that indexes paperless data by integer position, so `IndexError` and `OverflowError` cannot arise there.
- **The ch.8 view-grant note is in the right place and matches the seed** (`docs/design/architecture/08-crosscutting-concepts.md:282-287`). It sits next to the `secret-tool store` line as the sign-off asked. It names the three types the seed grants (`testenv/seed/seed_paperless.py:203`) and the configuration error that name resolution raises (`paperless.py:503-507`). The phrase "statement types Autobook asks for by name" is loose: Autobook names `Kontoauszug` only as an allowed type for the visibility probe, and it never reads statements. But the human dictated this wording at sign-off, so I am not raising it.

The rubric's defect classes this diff touches are Privacy, Documents and Boundary. The new code adds nothing to them: no logging, no quoted values, and no new program or import.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 27, paperless-read-client, round 4

**Inputs this diff touches that the threat model calls untrusted:** paperless-ngx metadata and response bodies (threat model "Where untrusted input enters" #7), meaning the document list, `next` links, `/metadata/`, `/history/`, `/document_types/` and `/custom_fields/`. It also touches the paperless token, a Secret Service credential that is trusted but must never leak. No statement file, memo, review file, model output or ledger write is reachable from this diff.

**Verdict: no finding.** The brief limits this round to two changes: `RecursionError` added to `_SHAPE_ERRORS`, and the ch.8 §8.8 view-grant setup note. Neither one weakens a property the threat model requires. All other items were cleared at the round-3 sign-off, so this review does not reopen them.

## What I checked (target with the patch applied)

- **`RecursionError` in `_SHAPE_ERRORS`** (`src/autobook/pipeline/paperless.py:87`, used at `:233-235`).
  - Input: a body from the configured origin nested too deeply for the decoder, controlled by the paperless server or a proxy in front of it.
  - Before this round, it escaped as a bare `RecursionError` that is not a `PaperlessError`. A caller handling only the client's errors would then crash.
  - Now it becomes `PaperlessError("… not in the expected v10 shape")`. The error is raised after the `contextlib.suppress` block, so `__context__` and `__cause__` stay `None`.
  - `RecursionError` carries no body bytes, so nothing could leak through it anyway. Adding it to `_SHAPE_ERRORS` does not widen what `_shaped` suppresses into anything security-relevant. Every call through `_shaped` (`:454`, `:485`, `:494`, `:502`, `:515`, `:520`, `:525`, `:553`, `:627`) only decodes or reads shape.
  - Test: `tests/test_paperless.py`, `test_an_answer_nested_too_deeply_is_an_error_that_chains_to_nothing` (patch.diff around line 2535). It serves `b"[" * 200_000 + b"]" * 200_000` on `/api/documents/`. It first confirms that `json.loads` really raises `RecursionError`, so the test can't pass for the wrong reason. It then asserts the exact type, an empty exception chain, and no token, title or content in the exception or in DEBUG logs. This covers the case reachable from paperless, not only the normal path.
- **Origin binding and read-only behaviour** (not regressed).
  - `_get` (`:590-622`) connects only to `self._origin`, with `http.client`: `GET` only, no redirect following, no proxy variables.
  - `_rows` and `_next_page` (`:532-588`) take only the page number from a `next` link, after checking its origin and path. Each page is requested with the client's own query, so `fields=` is kept.
  - `_listed` (`:277-279`) rejects any row that has a field nobody asked for.
- **Token handling** (not regressed).
  - `_PRINTABLE` (`:84`, `:418`) rejects header injection before `http.client` can quote the value.
  - `lookup_token` (`:363-403`) runs an argv list with no shell. The URL has already been validated as `http(s)`, so it cannot start with `-`. The token comes only from stdout, stderr is dropped, a timeout is set, and its errors chain to nothing.
- **Money** (`parse_total`, `:201-221`): `Decimal` from a regex-bounded string, exact `as_integer_ratio`, and no float anywhere. Values that are missing, have no currency, have more than two decimals or are not positive are counted under a skip reason and are never rounded.
- **ch.8 view-grant note:** documentation only. It adds no code path and gives the token no new capability. It records a permission that the round-3 sign-off accepted.
- **Gates:** `gate-logs/C4-verify.log` shows the tests red without the fix (165 of 179 failed) and green with it. The new test is among them. C4-ci and C4-testenv-collect passed.

## Seen and not raised (cleared at an earlier sign-off, or Low under the threat model)

`_get` calls `response.read()` with no size limit (`:611`), and the timeout applies to each socket operation, not to the whole request (`:600`). So the configured paperless, or its proxy, could send a very large or very slowly dripped answer. That source is the user's own instance, which the threat model puts out of scope ("paperless-ngx" and "code already running as the user"). At worst it is Low ("issues reachable only through a misconfiguration"). This round did not change it, and the round-3 sign-off cleared the pagination and resource questions. I am noting it here and not filing it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Validation — fitness-to-purpose — Confirm that the deployed account can resolve the bill, credit-note and statement types and retrieve its token from the real Secret Service — the Docker seed supplies explicit grants and the token tests use a PATH stub, so deployment depends on those settings (`docs/design/architecture/08-crosscutting-concepts.md:266`, `tests/test_paperless.py:1273`, `testenv/seed/seed_paperless.py:203`).
- [x] **The Secret Service lookup conflicts with a MUST rule in AGENTS.md.** The brief's Scope says the module uses "`subprocess` for `secret-tool`", and criterion (7) says "The lookup runs libsecret's `secret-tool lookup`". But `AGENTS.md:128` says "**Autobook is not the driver.** It starts no editor and no other program". The review rubric's *Boundary* defect class (`AGENTS.md:681`) lists "Autobook starting an editor, the converter or any other program". `AGENTS.md:541` says "via libsecret", not via a CLI. The brief never mentions this conflict. It only pre-authorises `noqa: S603`, which hides the lint signal instead of resolving the rule. A reviewer applying the rubric must flag the binding criterion (7). The alternatives are not free:
- [x] **Criterion (7) checks against attributes that don't exist yet, so it can't be falsified.** "with the attributes ch.8 §8.8 documents", but ch.8 §8.8 (`08-crosscutting-concepts.md:255-264`) documents no Secret Service attributes. It only says "they go in the Secret Service". This patch writes those attributes into ch.8 itself, so any attribute set passes. The test and the doc just have to agree with each other. If the attribute names matter (#29 and the human's real `secret-tool store` both depend on them), the brief should pin them now, e.g. `service=autobook` and `paperless=<base-url>`. Then Check has a fixed value to test against.
- [x] **The brief's statements about the live tests contradict the issue and AGENTS.md.** The issue (`notes.json`) says "One `live_paperless` test, deselected from the gate" and "the live test runs only by hand". `AGENTS.md:61-63` says live-paperless tests "are not part of `gate`". The brief goes further on three points:
- [x] **The docs edits go beyond one module.** Besides ch.5 and ch.8, Scope rewrites the `.oss-scanner/threat_model.md:32-34` bullet. That bullet currently describes listing statements, downloading statement originals and stamping. Scope also adds three findings to `testenv/README.md` (one of them the history-permission rule tracked as #146). Each is defensible under the AGENTS.md docs-currency rule. But the threat-model rewrite is a security-surface statement no gate checks, and the brief's own criterion never mentions it. Either drop it to a follow-up, or name the exact sentence Check must find there.
- [x] size backstop — this slice is behaving oversized: patch is 118 KB (threshold 100 KB); 3 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] `testenv/seed/seed_paperless.py:200-207` (diff lines 761-779) is a change the brief does not list. It brings in an operational requirement the brief did not foresee. Name resolution (`paperless.py:418-433`, via `/api/document_types/?name__iexact=`) only works if Autobook's paperless user owns the bill and credit-note document types, or has been granted view on them. Without that, a restricted token gets `PaperlessConfigurationError`. The patch reports this honestly (ch.5 "Two permission rules", `testenv/README.md` lines added at :75-78). But the seed grant now shapes the world the supplementary live evidence was measured in, and the human's real D2 run (#29) will need the same grant. Whoever owns the permission model (ch.3:56, ch.14 [OPEN] markers) should confirm that granting view on types is acceptable, rather than taking type ids from configuration later.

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
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
