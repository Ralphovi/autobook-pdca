## Summary
**User impact:** Autobook cannot yet link a bank payment to the bill behind it,
because it has no way to read your bills from paperless-ngx. Nothing changes for
you yet: this adds the reading part that bill matching and its report will use.

This PR adds a read-only paperless-ngx client. It fetches only bill metadata
(total, date, correspondent, type, tags, checksum), never a document's title or
text. It changes nothing in paperless, and it sends its token only to the
paperless address you configured.

Reported in [#27](https://github.com/Ralphovi/autobook/issues/27).

## What to look at
- **The client** is one new module, `src/autobook/pipeline/paperless.py`. Nothing
  calls it yet. The matcher (#28) and the report (#29) will.
- **Safety properties to review together:** it only reads, the token goes to the
  configured server alone, only metadata is fetched, and no error or log line
  carries the token or document text.
- **A recorded exception to "Autobook starts no other program".** The token is
  read from the Secret Service with libsecret's `secret-tool lookup`. AGENTS.md
  now names that one lookup as the only exception, and the client never stores or
  clears a secret.
- **A setup step for the real instance:** Autobook's paperless user must own, or
  be granted view on, the `Rechnung`, `Gutschrift` and `Kontoauszug` document
  types (ch.8 §8.8).
- **An open design question, not solved here:** paperless-ngx 3.3.0 lets a user
  read a document's history only if that user owns the document or nobody does.
  A view-only Autobook user therefore cannot read the history of bills it does
  not own. The client reports this as its own refusal, and the rule is
  documented. Choosing a way around it is tracked in Refs #146.
- **Try it:** `nox -s gate` runs the new tests offline, against a local test
  server with synthetic data. With Docker,
  `testenv/run up && testenv/run test -m live_paperless` runs the client
  against a real paperless-ngx 3.3.0.
- **On a real instance:** run
  `secret-tool store --label='Autobook paperless token' service autobook paperless <URL>`,
  grant the view permission above, then
  `python -c "from autobook.pipeline.paperless import *; u='<URL>'; print(PaperlessClient(u, lookup_token(u)).count_outside_types(['Rechnung','Gutschrift','Kontoauszug']))"`.
  `0` means the user sees only bills and statements.

## Root cause
This is missing functionality, not a regression. On `main`, no code under `src/`
reads from paperless: `src/autobook/pipeline/bill_matcher.py:16-18` still raises
`NotImplementedError`, and the only paperless calls are raw `urllib` calls in
test and seed code. #103 settled that Autobook keeps its own paperless read
client (7f84b1d297a1b94b00c9de9aaf29ab1b252b135c, #144). ch.5
(`docs/design/architecture/05-building-block-view.md:420-425`) still listed that
choice as open.

## Fix
- **`src/autobook/pipeline/paperless.py` (new):**
  - the `PaperlessReader` protocol, the frozen `Bill`, `BillQueryResult` and
    `HistoryEntry` records, and the live `PaperlessClient`;
  - `lookup_token()`, which reads the token from the Secret Service;
  - one error type each for unreachable, refused (with the HTTP status), audit log
    disabled, configuration and secret errors.
- **How it reads:** standard library only (`http.client`, `json`, `decimal`,
  `subprocess`); `pyproject.toml` is unchanged. Every list page is requested with
  the same metadata-only field selection and paperless's largest page size.
  Pagination is bounded by the first page's `count`, and duplicate ids, empty
  middle pages and a `next` link to another page or origin are refused.
- **What leaves the client:** error messages name a type and a location, never a
  value. Errors are raised outside their `except` blocks, so no exception chain
  holds a response body, stdout or the secret.
- **`tests/fakes/` (new):** an in-memory `PaperlessReader` and a shared contract
  helper that both the fake and the live client must pass.
- **Docs:**
  - `AGENTS.md`: the `secret-tool lookup` exception at the "no other program" rule
    and in the review rubric's *Boundary* class;
  - ch.5: the settled decision, the reader's API and its errors;
  - ch.8 §8.8: the Secret Service attributes, the `secret-tool store` line and the
    document-type permission;
  - `.oss-scanner/threat_model.md`: the paperless client bullet;
  - `testenv/README.md`: the date-field query, the field selection and the history
    permission rule.
- **Test environment and skeleton:** the testenv seed grants the restricted user
  view on those three types. `tests/test_skeleton.py` lists the new module as
  implemented.

## Verification
Line numbers in new files refer to this branch. Other `path:line` references are
on `main` (7f84b1d297a1b94b00c9de9aaf29ab1b252b135c).

- **Claim:** bills come back exactly, with totals as integer cents, from every
  page of the list.
  - **Checked:** `paperless.py:201` (`parse_total`, `Decimal`, the currency
    prefix) and `:532-570` (`_rows`, bounded by `count`, refusing a repeated id).
  - **Tests:** `test_bill_query_returns_the_planted_records_from_both_pages`
    (`tests/test_paperless.py:356`), `test_a_prefixed_total_becomes_exact_cents`
    (`:420`), `test_pagination_is_bounded_and_yields_each_document_once` (`:700`),
    `test_a_list_that_changes_while_it_is_read_loses_no_bill` (`:1057`).
- **Claim:** totals are never guessed. A missing, currency-less, unparsable,
  sub-cent or non-positive total gives no bill and is counted by reason.
  - **Tests:** `test_documents_without_a_usable_total_are_counted_by_reason`
    (`:392`), `test_a_total_that_would_have_to_be_guessed_is_a_reason` (`:453`).
- **Claim:** the client only sends `GET`, sends the token only to the configured
  origin, and requests metadata only.
  - **Checked:** `paperless.py:590-622` (`_get`: `http.client`, which follows no
    redirect and reads no proxy variable), `:572-588` (`_next_page`: origin check),
    `:69` (the field list).
  - **Tests:** `test_every_request_is_an_authenticated_get_for_metadata_only`
    (`:462`), `test_a_next_link_to_another_origin_is_not_followed` (`:506`),
    `test_a_redirect_to_another_origin_is_not_followed` (`:535`),
    `test_proxy_variables_do_not_divert_the_token` (`:567`),
    `test_every_page_keeps_the_field_selection` (`:608`).
- **Claim:** failures are told apart and leak neither the token nor document
  text, in the message, in the logs or on the exception chain.
  - **Checked:** `paperless.py:87` (shape errors, including `RecursionError`) and
    `:363-402` (`lookup_token`: argv list, no shell, stderr dropped, timeout).
  - **Tests:** `test_a_closed_port_is_unreachable` (`:780`),
    `test_an_error_status_is_refused_and_named` (`:829`),
    `test_a_body_that_breaks_off_keeps_the_status` (`:857`),
    `test_a_name_that_does_not_fit_is_a_configuration_error` (`:900`),
    `test_an_answer_nested_too_deeply_is_an_error_that_chains_to_nothing` (`:960`),
    `test_a_token_that_cannot_be_read_is_an_error_without_it` (`:1309`).
- **Claim:** history refusals are distinguished, and the probe counts documents
  outside the allowed types.
  - **Tests:** `test_a_disabled_audit_log_is_not_a_refusal` (`:1192`),
    `test_forbidden_history_is_a_refusal_and_not_a_disabled_log` (`:1207`),
    `test_the_probe_counts_documents_of_other_types_and_of_none` (`:1236`).
- **Claim:** the token lookup uses exactly
  `secret-tool lookup service autobook paperless <URL without trailing />`.
  - **Test:** `test_the_token_is_looked_up_with_the_pinned_attributes` (`:1273`),
    which uses a stub `secret-tool` on `PATH`.
- **Claim:** the fake keeps the live client's contract.
  - **Tests:** `test_the_fake_keeps_the_contract` (`:1330`), and
    `tests/live/test_paperless_client.py`, which runs the same contract against
    paperless-ngx 3.3.0.
- **Red → green:**
  - With the production module removed, 165 of 179 tests fail inside their test
    bodies, with no setup or collection errors. With it, all pass.
  - That covers the host tests and the live tests against paperless-ngx 3.3.0 in
    Docker.
  - `nox -s gate` passes: 682 passed, mypy strict clean, licences and docs lint
    clean.
- **Not covered by tests:** reading the token from a real Secret Service (the
  tests use a stub) and the permission setup on a real instance. These need the
  manual steps under *What to look at*.

Refs #146

Fixes #27
