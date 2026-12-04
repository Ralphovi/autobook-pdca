# Build notes — issue 27 / paperless-read-client

Base: Ralphovi/autobook `main` @ `7f84b1d`. Nothing was pushed and no PR was opened.

## Read first at sign-off

1. **Plan miss, fixed in the testenv seed. It also affects your real instance.**
   The restricted `autobook` token **cannot see the document types**. paperless shows a user
   only the types it owns, unowned ones and granted ones, and the seed's types are owned by
   `admin`. I saw this on 3.3.0: `GET /api/document_types/?name__iexact=Rechnung` returned
   `count: 0` for `autobook` and 1 for `admin`. The brief's Plan check covered values and
   queries, not name resolution. As briefed (names resolved through the API, restricted
   token), the live criterion could not pass.
   - Fix: `testenv/seed/seed_paperless.py` (after main:199) grants `autobook` view on
     `Kontoauszug`, `Rechnung` and `Gutschrift`; `Privat` stays hidden. It runs on every
     seed, so an environment seeded earlier gets it too. This file is **not** in the brief's
     Scope list.
   - **For your real run:** the Autobook paperless user needs view permission on every bill
     and credit-note type, or `bills()` raises `PaperlessConfigurationError` (loud, never
     empty). Recorded in ch.5 and `testenv/README.md`, and held by a live test.
   - Rejected: filtering documents by `document_type__name__iexact` without resolving ids.
     Not a cost argument: an unknown name and "no documents" would then look the same, which
     criterion (4) forbids, and Scope says to resolve names to ids.
2. **"content/title are never transferred" is true of the document list only.**
   `/metadata/` returns `original_filename` and file metadata. `/history/` returns `changes`,
   which can hold old and new titles or content. The brief requires both endpoints. The
   client drops those keys unread and no error quotes a response. The threat-model bullet
   says exactly this rather than the shorter claim.
3. **History permission** (#146) is recorded, not resolved. PR body must say `Refs #146`.
4. **Not run:** Python 3.11 (not installed here; 3.12, 3.13 and 3.14 passed). The real
   `secret-tool` against a real keyring (stubbed in tests, as briefed).

## Changes, cited on `main`

| File | main line | Change |
|---|---|---|
| `src/autobook/pipeline/paperless.py` | new | protocol (:155), `parse_total` (:184), `lookup_token` (:268), `PaperlessClient` (:312), `_same_origin` (:476), `_get` (:489) |
| `tests/test_skeleton.py` | :26 (set at :22) | add to `IMPLEMENTED` |
| `tests/fakes/{__init__,paperless,paperless_world,paperless_contract}.py` | new | fake, shared synthetic world, contract helper |
| `tests/test_paperless.py` | new | criteria (1)-(8) |
| `tests/live/test_paperless_client.py` | new | live criterion, plus live `next` following |
| `tests/live/test_testenv_paperless.py` | after :121 | date-field spike; `fields=`/`next` and type-visibility checks |
| `testenv/seed/seed_paperless.py` | after :199 | grant view on three document types |
| `AGENTS.md` | :130, :681 | the `secret-tool lookup` exception |
| `docs/design/architecture/03-context-and-scope.md` | :25 | same exception (beyond the brief's list: the line would otherwise be false) |
| `docs/design/architecture/05-building-block-view.md` | :21, :28, :421-425 | layout row, [OPEN] replaced, client section |
| `docs/design/architecture/08-crosscutting-concepts.md` | after :265 | Secret Service attributes and `secret-tool store` line |
| `.oss-scanner/threat_model.md` | :32-34 | bullet rewritten with the five statements |
| `testenv/README.md` | :13, after :74 | seed row, findings |

Peers mirrored: request shape `tests/live/test_testenv_paperless.py:29,38-45`; name
resolution `testenv/seed/seed_paperless.py:90-93`; errors that never echo
`src/autobook/pipeline/trial.py:411-438`.

`pyproject.toml` is unchanged: standard library only.

## Design choices

- **`http.client`, not `urllib.request`.** The invariant is "the token goes to no origin but
  the configured one". `http.client` connects to the host it is given: no redirects, no
  proxy variables. A `next` link contributes only path and query. With `urllib.request` two
  default behaviours must be switched off, and one is easy to miss: it honours `http_proxy`,
  which would send `Authorization` to a proxy for an `http` URL. The sketch:
  `class _NoRedirect(HTTPRedirectHandler): redirect_request -> None` (3 lines),
  `build_opener(ProxyHandler({}), _NoRedirect())` (1 line), an `HTTPError`/`URLError` split
  (about 6 lines) and an `S310` noqa. Similar size, but guards instead of construction.
  Consequence: **a user who reaches paperless only through an HTTP proxy cannot**.
- **No redirect is followed, same-origin ones included.** Every request path ends in `/`.
- **A foreign `next` raises `PaperlessConfigurationError`**: the likely cause is
  `PAPERLESS_URL` or proxy headers (for example `http` links behind an `https` proxy).
- **A malformed answer raises the base `PaperlessError`.** The brief names five types and
  none fits. I did not add a sixth.
- **Two checks beyond the brief**, both a few lines: a returned document outside the type
  or date filter is an error (django-filter silently ignores unknown parameters), and a
  repeating `next` is an error (it would otherwise loop forever).
- **A non-monetary `total_field` is a configuration error**; otherwise every document would
  be "unparseable".
- **The token is validated** as printable ASCII without spaces, because `http.client` quotes
  a header value it refuses, which would put the token in an exception.
- **Names are never echoed** in errors; they are located by position (`document_types[1]`).
  That is less friendly, but a type name is not in the invariant's allowed list.
- **Probe** = one request with `document_type__id__none`. Django's exclude keeps NULL types
  (checked in the generated SQL). If the parameter were ignored, the count would be too
  high, which is the loud direction. The testenv has no typeless document, so only the
  loopback tests exercise that case.
- **No logging at all.**
- `parse_total` is public so the fake parses totals with production code. The contract tests
  compare against literal expected values, so this does not make them circular.
- `raise ... from None` hides causes that quote server data or secret bytes. The original
  object still sits on `__context__`, suppressed from tracebacks.

## Evidence

- `engine/scripts/run-verify.sh` (the C4-verify gate), final tests:
  - green: host 123 passed; testenv 15 passed;
  - red: host 119 failed, 4 passed (all 118 in `tests/test_paperless.py` plus the skeleton
    entry-point check; the 4 passes are the other skeleton tests); testenv 5 failed, 10
    passed (the 5 client tests; the 10 passes test paperless itself, not Autobook);
  - `PDCA-EVIDENCE: C4 PASS`; tree restored afterwards.
- `nox -s gate` on the final tree: success (641 passed, 1 skipped, 15 deselected; mypy,
  ruff, typos, docs, licences).
- Live tests also pass from a cold `testenv/run down` + `up`.
- Pre-commit: the hook's gitleaks build with the secret-guard policy, run over each changed
  file via `stdin`: no findings. I did not stage files or run the hook itself.

## Refuting the tests

- **(a) Genuine red?** Yes. Production reverted by the gate: all 118 new host tests fail as
  test failures (0 setup errors, 0 collection errors). Seven single-guard mutants were also
  each caught: no `next` origin check (5 failures), `title` requested (1), transport error
  quoted (1), stderr echoed (1), parse error chain kept (1), token not validated (4),
  audit-disabled not told apart (1).
- **(b) Production path?** Yes. `PaperlessClient` speaks HTTP over real loopback sockets and
  the live tests use real paperless 3.3.0. `lookup_token` runs a real subprocess (only the
  `secret-tool` binary is a stub on `PATH`). The fake is tested only as the fake, with the
  same contract assertions run against the live client twice (loopback and testenv).
- **(c) Fixture includes the fault?** Yes. A real second server receives the foreign
  redirects, `next` links and proxy variables and must record nothing. Error bodies echo the
  token, title and content. There is a closed port, a non-HTTP answer, a timeout, every bad
  total, a forbidden history, a disabled audit log, a typeless document, and the real
  restricted user being refused history.

## Manual validation for the real instance

1. `secret-tool store --label='Autobook paperless token' service autobook paperless <URL>`
2. Grant the Autobook user view permission on the bill and credit-note document types.
3. `python -c "from autobook.pipeline.paperless import *; u='<URL>'; c=PaperlessClient(u, lookup_token(u)); print(c.count_outside_types(['Rechnung','Gutschrift','Kontoauszug']))"`
   with your own type names. Expect 0 if the user sees only bills and statements.

## Left behind

The testenv (compose project `autobook-pdca-l0`, the one C4-verify uses for this lane) is
still running. Remove it with
`AUTOBOOK_TESTENV_PROJECT=autobook-pdca-l0 testenv/run down` if it is not wanted.
