# Security review (advisory): reader-existing-core

**Untrusted inputs this diff touches:** the ledger's own text, as other writers leave it: hand-written entries, `autobook-id` metadata values and `pad` directives (threat model, *Where untrusted input enters* item 4: "The ledger's other writers"). It also touches the entries a plugin named by the main file adds; the threat model trusts that plugin as the user's own configuration. Separately, an `existing` JSON document reaching `parse_existing`/`existing_from_json` is a wire path only: no caller in `src/` uses it yet, and `export` does not print it.

**Verdict: no finding.** The patch only reads. It writes nothing to the ledger, staging or a log, sends nothing to a model, and links no document. Most of the rubric therefore does not apply: ledger writes, documents, model adapter, admission, writer lock. I checked the surfaces this patch does touch:

- **Who owns an ID** (*Idempotency*: "a value that does not match the proposal-ID pattern treated as Autobook's").
  - `src/autobook/book/reader.py:820-822` (`_autobook_id`) accepts only a `str` that `PROPOSAL_ID.fullmatch`es. The pattern `src/autobook/contracts.py:107` is unanchored, so it relies on `fullmatch`. That is used at both call sites (`reader.py:822`, `contracts.py` `_proposal_id`). A value like `AB-…\n` or `xAB-…` is the user's.
  - Synthetic probe: `autobook-id: "AB-01ARZ3NDEKTSV4RRFFQ69G5FAVX"`, 27 characters, is not listed in `ids`, and its claim key is the content hash. Test A4 covers this.
- **IDs on other directives** (A9c). `_existing_rows` (`reader.py:784-795`) keeps only `data.Transaction`. The `Counter` at `reader.py:229` counts over those rows. So an `open` or `custom` directive carrying a copied ID cannot raise an ID's count, or hide or forge an occurrence.
- **Leaving out the loader's pad entries** (`reader.py:790-795`).
  - It is keyed on `(filename, lineno)` equal to a `pad` directive's position. A hand-written transaction cannot share a pad's file and line, so ledger text cannot use this to hide a real entry from matching, which would lead to a duplicate create.
  - Only a plugin can forge a pad's position, and the plugin is trusted.
  - A plugin entry with no position (`None, None`) is never excluded, because every pad has a file.
- **Money exactness** (*Money*).
  - No float appears anywhere in the diff, test file included: amounts in the test are strings or ledger text.
  - Net movements are summed under a fixed `_SUM_CONTEXT` that traps `Inexact`/`Rounded` (`reader.py:762-772`).
  - The search amount is built exactly by `decimal_cents` (`contracts.py` near `_decimal_text`). It is compared to the sum as a `Decimal`, never multiplied or rounded in the caller's context.
  - `bool` is refused as an amount (`_search_amount`, `type(value) is not int`).
  - The ±2^63 bounds are inclusive, matching the OFX parser's range.
- **Matching uses amount *and* currency, on the searched account** (*Double-booking*). `_candidates` keys on `(account, currency)` (`reader.py:836-841`). The parse-side check in `SearchResult.__post_init__` compares account, currency and exact amount together. A candidate set is never narrowed or picked from, so the reader "never guesses".
- **Resource use from ledger text.**
  - The exact sum at `MAX_PREC` grows only with the spread between a number's exponents.
  - Beancount's number grammar has no exponent. A large exponent from arithmetic needs roughly one ledger character per digit, so memory stays proportional to the input. Only a trusted plugin can produce larger exponents.
  - On the wire path, `_decimal_text` refuses text `Decimal` cannot hold, under a fixed trapping context (`contracts.py` `_decimal_text`, the previous round's finding). It caps the quoted text at 40 characters.
- **Privacy.**
  - `existing` carries ledger payee and narration in process only. The threat-model paragraph is updated to say so (`.oss-scanner/threat_model.md:463-465`, the T2 gate passed).
  - No `ContractError` message quotes a payee, narration, tag or link. `_text` reports only the type (`contracts.py:582-587`). The values that are quoted are a currency, an ID, an account component (only on parse) and a truncated number.
  - The test data is synthetic (`Aktiva:Girokonto`, `ACME`, made-up IDs). It contains no IBAN and no real-looking counterparty.
- **Boundary.** `beancount` is imported only in `src/autobook/book/reader.py`. `contracts.py` adds only `decimal` and `collections`, both standard library.
- **Test coverage of the reachable cases.** The test covers the cases ledger text can reach:
  - an invalid-pattern ID (A4);
  - a copied ID (A5, A9);
  - IDs on non-transactions (A9c);
  - a pad producing the exact amount (A6);
  - a currency mismatch (A3);
  - a sub-cent movement that is never a candidate (A7);
  - a load error refusing the build (A10).

  C4-verify passes: 67 of 67 tests fail without the fix and pass with it.

No NEEDS-HUMAN items from the security lens.
<!-- pdca:leaf-complete -->
