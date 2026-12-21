# Security review (advisory): reader-existing-core

**Attacker-reachable inputs this diff touches:** only the loaded ledger (input class 4 in the threat model, "the ledger's other writers and the code a ledger load can run"). That covers hand-written entries, including copied or forged `autobook-id` values, and entries a user plugin adds. Payee and narration text in the ledger can also hold counterparty text that came from an earlier memo. No OFX, review-file, paperless, model or rule-pack input is touched. The `existing` JSON wire path (`parse_existing` / `existing_from_json`) is new, but nothing feeds it yet: `export --contract existing` and every pipeline consumer are out of scope (brief.md:73-80). So it is not attacker-reachable in this diff.

## What I checked

- **Money / exactness:**
  - `src/autobook/book/reader.py:764-773`: `_SUM_CONTEXT` uses `MAX_PREC`, `MIN_EMIN`/`MAX_EMAX`, and traps `Inexact`, `Rounded`, `InvalidOperation` and `Overflow`. The sum is exact whatever the caller's context, and a float can't get in: `_net_movements` (`reader.py:808`) refuses any units number that isn't a finite `Decimal`.
  - Matching compares `Decimal`s exactly against `decimal_cents()` (`contracts.py:635`). That value is built from a digit tuple, not by multiplying under a context.
  - `ExistingSearch` refuses `bool`, `0` and anything outside ±2**63 (`contracts.py:623`).
  - Parse never multiplies decimal text: `SearchResult.__post_init__` compares `Decimal(text) == wanted`, and string construction is exact.
  - Resource use is proportional to the digits actually written in the ledger, because the beancount lexer has no exponent syntax. The only way to get extreme exponents is a plugin, and plugins are trusted configuration (threat model, item 4). No finding.
- **Double-booking / claim identity:**
  - Candidates are filtered on account, currency and amount together, inside an inclusive window (`reader.py:823-833`).
  - Account components containing `:` are refused (`contracts.py:598`), so the `":".join` key can't be ambiguous.
  - The claim key is the valid `autobook-id` or else the content hash (`reader.py:835`), and the hash comes from `identity.content_hash`, not `hash_entry`.
  - An ID that doesn't match `PROPOSAL_ID` falls back to the user's entry (`reader.py:803-805`, tested by A4).
  - Copied IDs are counted, never collapsed (A5, A9). A copied ID on an `open` or `custom` directive doesn't add to the count (A9c).
  - No file or line rides on a candidate, so nothing can identify a matched entry by file and line.
- **Eligibility:** pad synthesis is excluded by an exact `(filename, lineno)` match with a `pad` directive (`reader.py:784-800`). A hand-written transaction can't share a pad's position. Plugin entries stay visible (A6). No finding.
- **Clean-load rule:**
  - `Reading.existing` refuses when `errors` is non-empty or `_entries is None` (`reader.py:226-227`), and `_entries` is set only when the load is clean (`reader.py:297`).
  - The round-1 gap on the wire path is closed: `ExistingContract.__post_init__` (`contracts.py:495`) now refuses non-empty `errors`. The `test_parse_refuses` row for it was red before the fix and green after (gate-logs/C4-verify.log).
- **One load:** the build uses only the stored `_entries`. No file is reopened (A9b).
- **Boundary:** `contracts.py` adds only `decimal` and `collections`, not `beancount`. The `beancount` imports in `reader.py` stay inside `book/`.
- **Privacy:** `existing` now carries ledger payee and narration, in process. The threat model's reader paragraph (`.oss-scanner/threat_model.md:462-465`) was updated to say so. The patch adds no log, model-adapter or file sink. The test fixtures are synthetic: German placeholder narrations, `AB-` IDs, no IBANs and no real names.
- **Writes:** none. The reader still only reads.

## Findings

- **Low** (advisory, not reachable today), `src/autobook/contracts.py:398` (`Candidate.__post_init__`) and `:495` (`ExistingContract.__post_init__`). On the wire path, `parse_existing` accepts a candidate whose `claim_key` is a well-formed `AB-` ID that appears nowhere in `ids`, or that differs from the ID on the entry listed there. The reader never produces such a document: its claim key is always the entry's own listed ID or its hash. Once a later step serialises `existing` and parses it back (a fixture, `--json`), a hand-edited document could make a hand-written entry look like Autobook's. A test that would show it: take the test's full document and set `candidates[0].candidates[0].claim_key = "AB-" + "0"*26`, an ID absent from `ids`. `parse_existing` accepts it. The brief's required parse checks (brief.md:178-183) don't include this one, and no untrusted source feeds this path in this diff. I'm recording it for whoever builds the first consumer (#36 or the export), not asking for a rebuild here.

No Critical, High or Medium finding. The diff opens no new path from an untrusted OFX, memo, review-file, document or model input to a booking, a ledger write or a model backend.

<!-- pdca:leaf-complete -->
