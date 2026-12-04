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
