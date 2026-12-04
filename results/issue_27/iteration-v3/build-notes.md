# Build notes: issue 27 / paperless-read-client (iteration 3)

Base: Ralphovi/autobook `main` @ `7f84b1d`. Nothing was pushed and no PR was opened.
Line numbers below refer to the patched tree (`$PDCA_WORKTREE`). New files have no line on `main`.

Iteration 3 starts from the iteration-2 patch (`iteration-v2/patch.diff`, applied unchanged
to a clean `main`). It fixes only the three findings of the sign-off carry-forward. As the
carry-forward asks, everything else is kept as built: origin binding, field selection,
money parsing, the docs and the seed. Iteration 2's notes (`iteration-v2/build-notes.md`)
still hold for all of that, including the open items for the human:

- the seed's document-type grant;
- history transferring `changes`;
- the history permission rule (#146);
- `Refs #146` in the PR body.

The iteration-3 delta is 224 changed lines in `paperless.py` and 467 lines of the patch overall
(tests and the two doc paragraphs included). `patch.diff` is now 2909 lines.

## Carry-forward: what changed

| # | Finding | Fix | Test |
|---|---|---|---|
| 1 | `raise … from None` inside `except` still leaves the original on `__context__`. That exposes `UnicodeDecodeError.object` (the secret), `TimeoutExpired.stdout` (the partial secret) and `JSONDecodeError.doc` (the whole body) | **Every client error is now raised after the handler that caught its cause.** `_shape`, the context manager, is replaced by `_shaped(what, read, *args)` (`paperless.py:223`). It runs `read` under `contextlib.suppress(*_SHAPE_ERRORS)` (`:232`) and raises `PaperlessError` after the `with`. All nine call sites now use it (`:453, :484, :493, :501, :514, :519, :524, :552, :626`). The multi-line blocks became small pure readers: `_listed` `:275`, `_list_page` `:293`, `_named_rows` `:301`, `_monetary_field` `:305` and `_history_entries` `:311`. `lookup_token` (`:373-402`) records the failure in the handler and raises after it. The decode error goes through `suppress`. `_get` (`:611-621`) keeps only the type name in the handler and raises refused or unreachable after `finally`. Misleading `from None` comments removed. The module docstring (`:26-28`), ch.5 (`05-building-block-view.md:468-470`) and the threat model (`.oss-scanner/threat_model.md:46-50`) now say that errors chain to nothing | `_assert_leaks_nothing` (`tests/test_paperless.py:335`) now asserts `__cause__ is None` and `__context__ is None`. It also walks the whole chain, suppressed context included (`_chain`, `:322`), and checks `repr`, `args` and `vars` of every link for the token, title and content. All 13 existing callers get this, which covers `lookup_token` (binary, timeout, not-installed) and every `_get` path (closed port, not-HTTP, closed, timeout, broken bodies 200/302/403/500). New: `test_an_answer_that_is_not_v10_chains_to_nothing` (`:1004`), with 10 cases, one per reachable `_shaped` site. Most plant a value the inner exception would keep: a non-JSON body for `JSONDecodeError.doc`, and `CONTENT` as a date for the `ValueError` message |
| 2 | Pagination can silently drop a bill: a concurrent delete+insert between pages passes the count/duplicate checks | `_PAGE_SIZE = 100_000` (`paperless.py:73`). That is paperless's own maximum: `StandardPagination.max_page_size = 100000`, read in the running 3.3.0 image at `/usr/src/paperless/src/paperless/views.py:61-64`. Every documents viewset uses that class. A list below that size is one request, so it cannot change between pages. The name lookups send the same size (`:499`). The `_rows` docstring (`:532-545`) now says what the checks guarantee (a bounded walk, each row at most once) and what they do not (completeness of a longer list that changes mid-walk). It also says why the page size is the remedy. ch.5 (`:456-462`) says the same | `test_a_list_that_changes_while_it_is_read_loses_no_bill` (`:1030`): 150 bills. The server follows paperless's page-size rule (25 by default, at most 100000), and after every list request it deletes the first bill and adds a new one. The test asserts that all 150 come back from **one** list request with `page_size=100000`, and that the name lookups ask for the same size. With iteration 2's 100 per page, bill 1101 was silently dropped and 1151 was taken instead |
| 3 | A base URL that http.client rejects (`http://127.0.0.1:1/my docs`) was reported as `PaperlessUnreachableError` | `_base_url` (`paperless.py:336-342`) refuses a URL with anything but printable ASCII without space (`_PRINTABLE`, `:84`), as `PaperlessConfigurationError`. The message says how to fix it (percent-encode the path, `xn--` host). This covers everything http.client refuses: `_validate_path` and `_validate_host` reject `[\x00-\x20\x7f]`, and the request line is ASCII-encoded. It also catches what `urlsplit` would hide: it silently strips tabs, newlines and leading spaces. The empty string still gets the "not an http or https URL" message. `lookup_token` calls `_base_url` first, so it refuses such a URL before it runs `secret-tool`. `_TOKEN` was renamed `_PRINTABLE`, because the token and the URL now share it | `test_a_url_http_client_would_refuse_is_a_configuration_error` (`:1095`), with 7 cases: space, tab, newline, leading space, non-ASCII, DEL, and a space in the host. The client constructor and `lookup_token` both raise the configuration error, nothing is chained, and the stub `secret-tool` never ran |

### Rejected alternatives (cost shown)

- **Keep `_shape` as a context manager, raise after the `except` inside it.** I tested this
  and it does not work. A generator context manager is resumed from `__exit__`, inside the
  `with` statement's own handler. In a 10-line probe, a `RuntimeError` raised after the
  `except` in the generator still had `__context__ = ValueError("…'SECRET'")`. The `suppress`
  function had `__context__ = None`. Clearing `__context__` by hand would need a
  catch-and-re-raise at each of the 9 call sites. That would be about 4 lines × 9 = 36
  lines, against the 5-line `_shaped` and its helpers, and it is easy to forget at a new site.
- **Refuse multi-page lists outright**, as `count > len(first page)` → error. This removes the
  drop entirely for paged lists. But criterion (1) requires the client to read a list split
  over two pages linked by `next`, so it is not an option. The 100000 page size makes paging
  practically unreachable on a personal instance.
- **Re-check `count` with a second request after the walk.** That adds a request, and it still
  misses a delete+insert, because the count is unchanged by construction.

### Not covered by a test, on purpose

- `_shaped("document type", _int_at, row, "id")` (`:514`) cannot fail. `_list_page` has already
  validated every row's `id` on the same rows (`:296`). The site stays as a guard, and it uses
  the same `_shaped`.
- **Traceback frames.** The chain is clean, but `error.__traceback__` still references frames.
  `_shaped`'s `args` hold the parsed JSON, and every client method frame holds `self._token`.
  Nothing in Autobook renders frame locals, and `logging`/`traceback.format_exception` do not
  either. Only a local-capturing formatter would, such as pytest `--showlocals` or `rich`
  tracebacks with `show_locals`. Stripping frames from every error does not fit this slice.
  If you want it ruled out by policy, it belongs with ch.8 §8.5's logging rules.

## Evidence (final tree)

- **`./engine/nox.sh gate`** on the worktree: success. fmt, lint, types (mypy strict, 57 files),
  test-3.14 (681 passed, 1 skipped, 15 deselected), licences, typos and docs all passed. The
  first run failed on fmt/lint, because one test line was 101 columns. I fixed it and re-ran
  the whole gate green.
- **`engine/scripts/run-verify.sh`** (C4-verify) on the final `patch.diff`:
  - green: host 163 passed; testenv (real paperless-ngx 3.3.0, Docker) 15 passed;
  - red: host 159 failed, 4 passed (the other skeleton tests); testenv 5 failed, 10 passed;
  - 0 setup errors and 0 collection errors in all four legs;
  - printed `PDCA-EVIDENCE: C4 PASS — red without the fix (164 of 178 failed), green with it`.

  The live green leg also shows that real 3.3.0 accepts `page_size=100000` for document lists
  and name lookups.
- `patch.diff` applies cleanly to `main` (`git apply --cached --check` against a temporary
  index read from `HEAD`).
- **Commit hooks:** `gitleaks stdin --redact --ignore-gitleaks-allow` found nothing in any
  changed or new file, or in `patch.diff`. No file matches `forbid-machine-local-files`.

## Refuting the tests

- **(a) Genuine red?** Yes, at three levels:
  1. *Whole fix reverted* (the gate's red leg): 159 host tests and 5 testenv tests fail as real
     failures, with no setup or collection errors.
  2. *Iteration 2's module swapped in* (the rejected attempt), all tests otherwise unchanged:
     37 fail. That covers all 10 new shape cases, all 7 URL cases and the changing-list test.
     It also covers the strengthened chain assertion in the closed-port, no-HTTP-answer,
     broken-body, existing not-v10 and secret (binary/timeout/not-installed) tests. Before
     this change those were the tests that passed while the leak existed.
  3. *Single-guard mutants of the final module*, each caught by its own test and only by it:
     - `_PAGE_SIZE = 100`: only the changing-list test fails;
     - no URL check: the 7 URL cases fail;
     - `_shaped` raising inside its `except … from None`: all shape cases fail;
     - `_get` raising inside its handler: the closed-port, no-answer and broken-body cases fail;
     - `lookup_token` raising inside the run handler: `timeout` and `not-installed` fail;
     - the decode raising inside a handler: `binary` fails.
- **(b) Production path?** Yes. Every new test drives `PaperlessClient` or `lookup_token`
  from `src/autobook/pipeline/paperless.py`. The client uses real `http.client` over loopback
  sockets, and `lookup_token` starts a real subprocess (the `PATH` stub). No mock replaces the
  client, and the testenv leg runs the same module against real 3.3.0.
- **(c) Fixture includes the fault?** Yes. The servers send the faulty input themselves:
  - non-JSON bodies holding the token, title and content;
  - malformed pages, rows, fields, metadata, history and counts, with content as a date;
  - a list that loses a bill and gains one after every request, under paperless's real
    page-size rule;
  - URLs with a space, tab, newline, leading space, non-ASCII character, DEL, or a space in
    the host;
  - the `secret-tool` stub emits the token before it times out, and binary bytes around the
    token.

## Manual validation for the real instance

Unchanged from iteration 2: store the token with
`secret-tool store --label='Autobook paperless token' service autobook paperless <URL>`, grant
the Autobook user view on the bill and credit-note types, then run the probe one-liner from
`iteration-v2/build-notes.md`.

## Left behind

These scratch files are in the worktree. All are untracked, and none is in `patch.diff`:

- `.gate.log` and `.verify.log`;
- `.paperless.v2.py.orig` (iteration 2's module) and `.paperless.v3.py.keep` (identical to the
  final module), the mutation baselines;
- `.mutants/`, the six mutants;
- `.tmp-index`, the temporary index used for the apply check.

The harness reclaims the worktree. The testenv (compose project `autobook-pdca-l0`) is still
running, as before.
