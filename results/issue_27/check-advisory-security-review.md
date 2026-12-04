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
