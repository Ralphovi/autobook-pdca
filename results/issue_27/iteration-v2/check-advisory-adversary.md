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
