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
