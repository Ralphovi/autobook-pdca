# Advisory security review — issue 28 / bill-matcher

**Attacker-reachable inputs this diff touches:** paperless-ngx metadata (entry 7 in `.oss-scanner/threat_model.md:140`): each `Bill`'s total, currency, `created`, correspondent id, `original_checksum`, and the document list itself, including duplicates and documents that change between the two queries. Statement-derived rows (`BankRow`: amount, sign, currency, post date, merchant token) also come in, but only as already-normalised values. Nothing calls the module yet.

Rubric: `.oss-scanner/threat_model.md` and the `AGENTS.md` review rubric. The current threat model's Known gaps already cover the out-of-batch second-link residual (`.oss-scanner/threat_model.md:248`) and the retype-between-queries miss (`:255`), so I did not raise either again.

## Findings

None. What I checked:

- **A link changes nothing else / Boundary.** `RowMatch` (`src/autobook/pipeline/bill_matcher.py:172-183`) holds only the key and the three doc fields. `BankRow` is frozen and checked again inside `match_bills` (`:320-322`). The only imports are `autobook.contracts` and `autobook.pipeline.paperless` (`:29-30`). No `beancount`, `gnucash` or `autobook.book`, and no I/O.
- **Money.** Totals are compared as integer cents with exact `==` (`:280`). `_check_row` refuses a non-`int` or `bool` amount (`:101-103`). The matcher parses no money string. Currency is compared exactly, so a mismatch fails to link (`:279`).
- **Wrong bill picked by chance / order deciding.** A pair needs exactly one candidate on the row side, exactly one claim on the bill side, and an invoice seen in one form only (`:298`). Weak candidates count toward ambiguity. Dedup keeps the lowest id over a `sorted` set (`:253-257`), and the single form is unpacked from a frozenset of size 1 (`:299`). I found no path where iteration order changes a result. The test's seeded permutations and greedy-defeating chain cover this (`tests/test_bill_matcher.py:348`).
- **Second link through a copy the matcher does see.** A checksum group with any already-linked member is dropped whole (`:254-256`). `already_linked` is type-checked so an id of another type cannot silently equal nothing (`:262-267`). Tested at `tests/test_bill_matcher.py:321`, `:330`.
- **Documents that change between the two queries.** A document returned in two forms stays a candidate in every form but is never paired (`:242-246`, `:289`, `:298`). It is also left out of `BatchMatch.bills` (`:390-395`). The batch is not aborted, which fixes the round-1 finding, and no new link is promoted, which fixes the round-2 finding. Tested at `tests/test_bill_matcher.py:608`, `:643`, `:679`. That covers the attacker-reachable cases, not only the friendly path.
- **Correspondent rule.** A bill whose correspondent's associations exclude the token is no candidate (`:284`). Only a bill with a non-empty confirmed set containing the token can be `linked` (`:301`). An empty association set is treated as unconfirmed, so the result is `weak`, never `linked` (tested `tests/test_bill_matcher.py:237`). Association tokens must be non-empty (`:168-169`), so an empty row token cannot reach `linked`.
- **Crash or hang from input.** The query bounds are clamped to `date.min..date.max` (`:336-343`, tested `tests/test_bill_matcher.py:560`). This fixes the round-1 overflow. Matching is O(rows × bills), in proportion to the batch. `Bill` is a frozen dataclass with a tuple `tag_ids` (`src/autobook/pipeline/paperless.py:143-153`), so the frozenset of forms cannot raise on hashing.
- **Privacy.** The reader receives only type names, the date range and the field name (`:376-381`). No token, correspondent name or document content reaches it. Error messages name the field and never the key or token (`:58-59`, `:100`, `:324`). Fixtures use the testenv's invented names (`Beispielmarkt GmbH`, `EUR42.90`) and contain no IBANs.
- **Weak results carry a `doc_id`.** This is by design (brief rule 6). The threat model now says only `linked` is a link, and that a consumer taking `doc_id` alone is in scope (`.oss-scanner/threat_model.md:61`). That is a future concern for #41, not this diff.

## Observation for the record (not a finding)

When copies with one checksum carry different metadata, only the lowest-id copy's metadata decides (brief rule 1). For example: copy 10 has no correspondent and copy 11 has a correspondent confirmed only for other tokens. The row then gets `weak` with doc 10, where copy 11 alone would give `none`. Both copies are the same original file, the result is only `weak`, and the brief specifies this behaviour, so it is not a defect.

<!-- pdca:leaf-complete -->
