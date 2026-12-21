# Advisory security review: reader-existing-core

**Attacker-reachable inputs this diff touches: none.** The patch adds a read-only `existing` contract, built from the reader's one clean load (`src/autobook/book/reader.py:220-265`), and its JSON parse and serialise code (`src/autobook/contracts.py`). The threat model trusts the input: ledger files once the load guards pass, and plugins named by the main file (*Where untrusted input enters*, item 4; "Trusted" list, lines 570-578). No command calls the new code yet. A grep of `src/` finds no caller of `Reading.existing`, `parse_existing` or `serialise_existing` outside `contracts.py`. `export` does not print the contract either (`05-building-block-view.md`, the export hunk). So no OFX text, review file, paperless data or model output reaches it.

## What I checked (no finding)

- **Counterparty text arriving through the ledger.** In future, entries Autobook creates will carry narration that came from OFX memos, and `existing` passes payee and narration to the pipeline (`contracts.py:353-380`). Three things could go wrong, and none does:
  - **Forging an identity.** The content hash delimits every field. The patch adds null for a missing flag or narration (`identity.py:78-83`), and JSON `null` and `""` encode differently, so no text can make one entry look like another. Entries that already have both fields hash exactly as before, so leaving `ENCODING` unchanged is safe.
  - **Spoofing an Autobook ID.** An ID counts as Autobook's only when it is a `str` that `fullmatch`es `PROPOSAL_ID` (`reader.py:822-824`, `contracts.py:111`). Directives other than transactions are skipped (`reader.py:788-799`).
  - **Leaking to a log.** `ExistingEntry` keeps payee and narration in `repr`, but `CorpusRow` already does the same with `raw_memo` (`contracts.py:166-175`). Neither `reader.py` nor `contracts.py` logs anything. The values stay in process, which matches the threat model's updated reader paragraph (`.oss-scanner/threat_model.md:462-465`). Nothing reaches the model adapter, which is still a stub.
- **Money.** No float appears anywhere:
  - Search amounts are `int` only, non-zero and within ±2^63 (`contracts.py:670-675`).
  - The target amount is built from digits and exponent (`decimal_cents`).
  - Net movements are summed under a fixed, trapping 100-digit context (`reader.py:768-778`, `_exact_sum` at `:838-858`): a sum that would need more digits raises an error and is never rounded.
  - Comparing against the target is exact.
- **Double-booking and the match predicate** (*Ledger leads*, *Double-booking*):
  - Candidates are matched on account **and** currency, with inclusive dates (`reader.py:861-870`).
  - They are claim-blind and never chosen between, as the brief specifies.
  - The pipeline applies claims, and that part is out of scope here.
  - Pad entries are excluded only by an exact `(filename, lineno)` match with a `pad` directive in the same load (`reader.py:796-799`).
  - The contract is refused on any load error (`reader.py:231-232`), and parse refuses a non-empty `errors` (round-1 finding, now fixed).
- **Resource exhaustion and crashes.** The only sizes involved come from the trusted ledger or the pipeline's own request. A huge-exponent zero no longer reaches the sum (`reader.py:847-851`). On the wire path, decimal text Decimal cannot represent raises `ContractError`, under a fixed context (`contracts.py:678-690`).
- **Ledger writes and the boundary.** Nothing is written and no process is started. `beancount` is imported only under `src/autobook/book/`. The C4-ci gate (which includes `test_import_boundary`) is green.
- **Test fixtures.** `tests/ledger/test_existing.py` builds synthetic ledgers in `tmp_path`. I saw no real memo, IBAN or transaction.
- **Patch's own test and the attacker path.** This patch has no attacker-reachable path, so there is no hostile case for the test to cover. The hostile cases belong to the consumer of this contract (#36, the matcher), which adds counterparty-derived requests.

## Findings

None. This diff touches no input that the threat model counts as untrusted, and I found nothing in it that breaks a *What must hold* property.

<!-- pdca:leaf-complete -->
