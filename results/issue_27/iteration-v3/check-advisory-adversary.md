# Adversarial review — issue 27 / paperless-read-client (iteration 3)

What I tried to refute:

- **The red→green evidence.** The gate evidence holds up. `gate-logs/C4-verify.log:4388-4498`: in the red leg, all 158 `tests/test_paperless.py` cases fail on `ModuleNotFoundError` raised inside the test bodies (`tests/test_paperless.py:255`). There are 0 setup errors and 0 collection errors. The 4 host passes are skeleton tests. The 5 live tests also go red in the testenv. On the host, `tests/test_paperless.py` gives 162/162 green with `PYTHONPATH=src`. The one skeleton failure there comes from a classifier dependency my sandbox lacks, and it is not related to this patch. The tests import the production module, not a copy of it. The fake and the live client run the same contract helper.
- **The three fixes from iteration 2.**
  - Exception chaining: errors are now raised after the handler (`src/autobook/pipeline/paperless.py:232-234`, `:390-402`, `:611-621`), and the test checks `__context__`/`__cause__` and walks the whole chain (`tests/test_paperless.py:322-345`).
  - `page_size=100000` is sent on every list (`:448`, `:499`), and `tests/test_paperless.py:1077-1079` asserts it.
  - A base URL with a space now raises the configuration error (`:336-342`, `tests/test_paperless.py:1085`).
  I could not break any of the three.
- **Origin binding, read-only, field selection.** I could not refute these either. `_get` always connects to `self._origin` (`:595-599`). The `next` link only supplies a page number, which is checked (`:565-587`). http.client follows no redirects and reads no proxy variables. Only `GET` is sent. A row with fields nobody asked for raises an error (`:276-278`).
- **Money parsing.** I tried `EUR42.`, `EUR 42.90`, `eur42.90`, `EURO42`, `EUR42.90\n`, `EUR1e2`, a JSON float, `EUR-0` and `EUR1.000`. Each one ends up with the right `SkipReason`. Nothing gets rounded, and the conversion to cents is exact (`:200-220`).

Concrete failing cases I found (all low severity, and all need a misbehaving configured origin or reverse proxy):

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/paperless.py:86` and `:626`: a deeply nested JSON body escapes as a bare `RecursionError` instead of the client's `PaperlessError`. `_SHAPE_ERRORS` has no `RecursionError`, so `_shaped` does not catch it. Probe: a same-origin loopback server answered the document list with `b"[" * 200000 + b"]" * 200000`. `bills()` raised `RecursionError` ("Stack overflow … while decoding a JSON array"), and `isinstance(e, PaperlessError)` was `False`. The message holds no body, so nothing leaks. But a caller that handles `PaperlessError` (#28/#29) would crash, and ch.5's error table does not hold. Fix: add `RecursionError` to `_SHAPE_ERRORS`, and add a loopback test.
- `src/autobook/pipeline/paperless.py:599` (and ch.5 `docs/design/architecture/05-building-block-view.md:454`, "a timeout on every request"): the timeout applies to each socket operation, not to the whole request. Probe: with `timeout=1.0`, a server that sent a 39-byte body one byte every 0.3 s kept `bills()` running for 12.0 s, and the call then succeeded. A stalled or trickling proxy could hold a run open with no limit. The origin is trusted, so I am not raising this for sign-off. Still, the ch.5 sentence promises more than the code does.
- `src/autobook/pipeline/paperless.py:473` and `:521-524`: if one document's `/metadata/` returns 404 (deleted after the list was read), the whole `bills()` call fails with `PaperlessRefusedError(404)` (probe confirmed). Failing loudly fits this repo. But for #28 it means one vanished document stops bill matching for the whole run (rubric, *Failure granularity*). Decide that in #28, not here.

An unwarranted-scope point for the human:

- NEEDS-HUMAN [human] — `testenv/seed/seed_paperless.py:200-207`: the patch changes the testenv's permission world. The brief does not list this file. It grants the restricted `autobook` user view on `Kontoauszug`/`Rechnung`/`Gutschrift`, because without that the client cannot resolve the type names (`PaperlessConfigurationError`, "0 … visible"). So the live evidence ("the restricted `autobook` token finds the bills") only holds after this grant was added. It also makes the grant a new prerequisite for the real instance, which ch.5 now documents. The brief's Plan-time check did not foresee this. The human should confirm two things: that changing the seed belongs in this slice, and that the grant fits the still-[OPEN] permission model (ch.3:56, ch.14 §14.3/§14.5).

Summary: I could not refute the core fix, meaning origin binding, field selection, token handling, unchained errors and money parsing. Only one bullet is a defect the builder can fix (the `RecursionError` escape). The rest are low-severity observations and one scope question.

<!-- pdca:leaf-complete -->
