# Build notes: issue 27 / paperless-read-client (iteration 2)

Base: Ralphovi/autobook `main` @ `7f84b1d`. Nothing was pushed and no PR was opened.
Line numbers below refer to the patched tree (`$PDCA_WORKTREE`). New files have no line on `main`.

Iteration 2 starts from the iteration-1 patch (`iteration-v1/patch.diff`, applied unchanged)
and fixes the five findings the carry-forward lists. Everything iteration 1 recorded still
holds. The first section below summarises it again.

## Read first at sign-off

1. **Carry-forward, all five addressed.** See the next section. Each fix has a loopback
   test, and each guard was mutated out on its own and caught (see "Refuting the tests").
2. **Plan miss, still in the patch: the testenv seed grants `autobook` view on three
   document types** (`testenv/seed/seed_paperless.py`, after main:199; not in the brief's
   Scope list). Without the grant, the restricted token cannot resolve `Rechnung` by name on
   3.3.0, and every `bills()` call fails with `PaperlessConfigurationError`. **For your real run:** the Autobook user needs
   view on every bill and credit-note type. This is one of the deferred findings.
3. **History transfers title and content values, and cannot be stopped from doing so**
   (T2, decided here, please confirm). `/history/` in 3.3.0 (`documents/views.py`, the
   `history` action, read in the running image) builds each entry by hand and includes
   `changes` unconditionally. It has `filter_backends=[]` and no field selection. The
   client keeps only `timestamp` and `actor.username`. The rest is dropped unread, and
   nothing is returned, logged or quoted. My reading of "the transfer limit" is this: the
   invariant is about what *leaves the client*, and that holds. The threat-model bullet now
   states the exception plainly instead of claiming "metadata only" for every endpoint
   (`.oss-scanner/threat_model.md`, the paperless bullet). Bill matching never calls
   history (#146). If you read the brief's statement 3 as a transfer limit, then history
   cannot be read at all, and that belongs in #146.
4. **History permission** (#146) is recorded, not resolved. The PR body must say `Refs #146`.

## Carry-forward: what changed

| Finding | Fix | Test |
|---|---|---|
| C5: a same-origin `next` dropped `fields`, and title/content came back | `_rows` (`paperless.py:474`) now **requests every page with the client's own query** plus `page=N`. It takes only the page number from `next` (`_next_page`, `:511`), after it has checked the origin and the path. The `fields` selection and the filters cannot be lost. Defence in depth: a document row with any key outside the requested fields is a `PaperlessError` (`:364`), raised before any metadata is fetched. | `test_every_page_keeps_the_field_selection` (page 2's query equals page 1's plus `page`), `test_a_list_that_ignores_the_field_selection_is_an_error` |
| T2: history `changes` vs the threat model | Decision above. The client is unchanged. The threat model, ch.5 (client paragraph), `testenv/README.md` ("`/history/` ignores `?fields=`") and the module docstring now say so. | Existing: `test_every_request_is_an_authenticated_get_for_metadata_only` serves title/content in `changes` and asserts that neither the records nor the log holds them |
| T3: untyped documents in the probe, and the real Secret Service | **Probe:** checked by hand on the testenv's paperless-ngx 3.3.0, through the real `/api/documents/` view with the `autobook` token (Django test client inside the container). In one transaction, one bill's type was set to NULL, then rolled back. `document_type__id__none=<Rechnung,Gutschrift,Kontoauszug>` went from 1 to 2. Total stayed 8, `__in` went from 7 to 6, so `none == total − in` both before and after. After the rollback the count was 1 again. Recorded in `testenv/README.md`. **Secret Service:** production `lookup_token` ran against a real `secret-tool` and a real `gnome-keyring-daemon`, in a private `dbus-run-session` with a throwaway keyring under `$PDCA_WORKTREE/.keyring-home`. A stored synthetic token came back exactly (`lookup ok: True`, trailing slash removed from the URL). A lookup for another URL raised `PaperlessSecretError` with exit 1 and no token in the text. Your own keyring (`~/.local/share/keyrings`, last modified 22:13, before this run at 22:40) was not touched. | Probe: no repeatable test. The seed has no untyped document, and adding one would break the brief's "probe returns exactly 1". The loopback test covers the client side. Secret Service: one manual run, not a gate test (it needs D-Bus and a keyring daemon) |
| T5: a 403 whose body broke off became "unreachable" | `_get` (`:529`) remembers the status once `getresponse()` returns. A read failure after a non-200 status raises `PaperlessRefusedError(status)`. Only a 200 whose body breaks off is unreachable. | `test_a_body_that_breaks_off_keeps_the_status` (200/302/403/500 × list/history; the broken body echoes token, title and content) |
| Unbounded pagination and duplicate records | `_rows` (`:474`): the first page's `count` bounds the walk. An empty page that has a `next` is an error. More unique rows than `count` is an error. Fewer rows at the end is an error. An `id` repeated on a page or across pages is an error, raised *before* the rows are yielded, so no metadata is fetched twice and no `Bill` is duplicated. `next` must name exactly page N+1 of the same path (`[1-9][0-9]{0,8}`, one `page` parameter). `_named` now sends `page_size` too. The reviewer's runaway server (always `results: []`, `next` = page+1) now costs **one** request. | `test_pagination_is_bounded_and_yields_each_document_once` (7 cases, each pinned to an exact request count, and no metadata path fetched twice), `test_a_next_link_must_be_the_following_page_of_the_same_list` (5 cases) |

Rejected: checking the `next` link's query against ours and refusing any difference, instead
of rebuilding it. The diff would be about the same size (about 6 lines either way), but a proxy or a
paperless version that reorders or re-encodes the query would then break pagination. Rebuilding
removes the cause: there is nothing in a link left to trust except the page number.
Rejected: a 3-request cross-check for the probe (`none == total − in`, else an error). With
3.3.0 shown to count untyped documents, it would only add two requests and a race (a document
added between the requests gives a false error).

## Changes, cited (unchanged from iteration 1 unless noted)

| File | Line | Change |
|---|---|---|
| `src/autobook/pipeline/paperless.py` | new | protocol (:161), `parse_total`, `lookup_token`, `PaperlessClient`; **it2:** `_BILL_FIELD_NAMES` :67, row check :364, `_named` page_size :429, `_rows` :474, `_next_page` :511, `_get` status :540 |
| `tests/test_skeleton.py` | main:22 set | add to `IMPLEMENTED` |
| `tests/fakes/{__init__,paperless,paperless_world,paperless_contract}.py` | new | fake, shared synthetic world, contract helper |
| `tests/test_paperless.py` | new | criteria (1)-(8); **it2:** :590, :620, :682, :721, :839 |
| `tests/live/test_paperless_client.py` | new | live criterion, plus following live `next` links |
| `tests/live/test_testenv_paperless.py` | after main:121 | date-field spike; `fields=`/`next` and type visibility |
| `testenv/seed/seed_paperless.py` | after main:199 | grant view on three document types |
| `AGENTS.md` | main:128, :681 | the `secret-tool lookup` exception |
| `docs/design/architecture/03-context-and-scope.md` | main:25 | the same exception |
| `docs/design/architecture/05-building-block-view.md` | main:28, :420-425 | layout row, [OPEN] replaced, client section; **it2:** pagination, history and refusal wording |
| `docs/design/architecture/08-crosscutting-concepts.md` | after main:265 | Secret Service attributes and the `secret-tool store` line |
| `.oss-scanner/threat_model.md` | main:32-34 | the bullet with the five statements; **it2:** history exception stated |
| `testenv/README.md` | main:13, after main:72 | seed row, findings; **it2:** probe runtime check, `/history/` ignores `fields` |

Peer patterns copied: request shape `tests/live/test_testenv_paperless.py:29,38-45`, name resolution
`testenv/seed/seed_paperless.py:90-93`, errors that never echo a value
`src/autobook/pipeline/trial.py:411-438`. `pyproject.toml` is unchanged (standard library only).

## Evidence (final tree)

- `engine/scripts/run-verify.sh` (C4-verify), on the final `patch.diff`:
  - green: host 145 passed; testenv 15 passed.
  - red: host 141 failed, 4 passed (the 4 are the other skeleton tests); testenv 5 failed,
    10 passed.
  - 0 setup errors and 0 collection errors in all four legs. The script printed
    `PDCA-EVIDENCE: C4 PASS — red without the fix (146 of 160 failed), green with it`.
- `./engine/nox.sh gate` on the worktree: success (fmt, lint, types, test-3.14 663 passed /
  1 skipped / 15 deselected, licences, typos, docs).
- Pre-commit: `gitleaks stdin --redact --ignore-gitleaks-allow` over every changed and new file
  found nothing. No file matches the `forbid-machine-local-files` pattern. The hook itself was not
  run, because nothing was staged.

## Refuting the tests

- **(a) Genuine red?** Yes. With the production module reverted by the gate, 141 host and 5
  testenv tests fail as real failures (0 setup errors, 0 collection errors). Nine single-guard mutants were
  also run against `tests/test_paperless.py`, and each was caught:
  - `next` link followed verbatim: `test_every_page_keeps_the_field_selection`.
  - no extra-field check: `test_a_list_that_ignores_the_field_selection_is_an_error`.
  - status dropped on a broken body: `…breaks_off_keeps_the_status[/api/documents/-302]`.
  - no empty-page check: `[empty-page]`.
  - no beyond-count check: `[beyond-count]`.
  - no duplicate-id check: `[id-twice]`.
  - no fewer-than-count check: `[short]`.
  - no next-number check: `[skips-a-page]`.
  - no next-path check: `…following_page_of_the_same_list[/api/tags/?page=2]`.

  Iteration 1's seven mutants still apply.
- **(b) Production path?** Yes. `PaperlessClient` speaks HTTP over real loopback sockets, and the
  live legs use real paperless 3.3.0. `lookup_token` runs a real subprocess: a `PATH` stub in
  the gate tests, and real libsecret with gnome-keyring in the manual run above. The fake is
  tested only as the fake, and the contract assertions also run against the live client.
- **(c) Fixture includes the fault?** Yes. Every new test serves the faulty answer itself:
  - a continuation without `fields`;
  - a server that ignores `fields` and sends title and content;
  - empty pages with a `next` link;
  - endless pages;
  - repeated ids;
  - a short list;
  - a skipped page or the same page again;
  - a foreign path;
  - truncated 403/302/500 bodies that echo the token, title and content.

  A runaway client is stopped by the server after 50 requests with a 500. The test asserts that
  this stop was not what raised.

## Manual validation for the real instance

1. `secret-tool store --label='Autobook paperless token' service autobook paperless <URL>`
2. Grant the Autobook user view permission on the bill and credit-note document types.
3. `python -c "from autobook.pipeline.paperless import *; u='<URL>'; c=PaperlessClient(u, lookup_token(u)); print(c.count_outside_types(['Rechnung','Gutschrift','Kontoauszug']))"`
   with your own type names. Expect 0 if the user sees only bills and statements. If your
   instance has documents with no type, they are counted, as checked on 3.3.0 above.

## Left behind

- Scratch files in the worktree, all untracked and none in `patch.diff`: `.verify.log`,
  `.gate.log`, `.paperless.py.orig` (the mutant baseline, identical to the patched module),
  and `.keyring-home/` (the throwaway keyring). The harness reclaims the worktree.
- The testenv (compose project `autobook-pdca-l0`) is still running. The rolled-back probe
  check left it as it was: after the rollback the count was 1 again.
