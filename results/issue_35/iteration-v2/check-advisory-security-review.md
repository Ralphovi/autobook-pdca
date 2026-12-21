# Advisory security review — issue 35 / reader-existing-contract

**Attacker-reachable inputs this diff touches:** ledger file content, through the reader's clean load (threat model, *Where untrusted input enters* item 4: the ledger's other writers and accidental edits, plus counterparty text that is already in payee and narration); and the typed `ExistingRequest`, which a future pipeline will fill from OFX amounts, currencies and dates (item 1, indirectly). Nothing in the pipeline calls `Reading.existing` yet, and no command prints or parses the contract (`.oss-scanner/threat_model.md:458-467`, as patched). So every finding below can only happen once #36/#7/#127 use the contract.

## Findings

- NEEDS-HUMAN [human] — **High once consumed (double-booking / identity uniqueness); accident, not attacker; unconfirmed, because Beancount is not installed in this sandbox.**
  - **Where:** `src/autobook/book/reader.py` `_existing` (patch hunk `@@ -685,6 +720,231 @@`, the `written = [...] if ... entry.flag in ENTRY_FLAGS` filter) together with `src/autobook/contracts.py` `ENTRY_FLAGS = ("*", "!")`.
  - **The rule:** eligibility treats every flag other than `*`/`!` as loader-generated. As far as I know, Beancount's lexer also accepts other flags that a user can write by hand: `#`, `?`, `%`, `&` and the capital letters `P S T C U R M`. Beancount books such an entry like any other transaction.
  - **Who controls the input:** the user, or any of the ledger's other writers, by writing or changing a flag in a ledger file.
  - **What goes wrong:**
    - (a) A hand-written entry `2026-03-04 ? "synthetic shop"` with `Aktiva:Girokonto -42.90 EUR` is in no `candidates`, `screen` or `settlement` section. The −42.90 EUR line from the bank statement then finds no match and is proposed as a create, so the movement is booked twice.
    - (b) A copy of an Autobook entry whose flag was edited to `#` keeps its `autobook-id` but is left out of `counts`. The surviving entry then reports `count == 1`. That defeats "a copied entry must never look like the only one" (`contracts.py` `ExistingContract.__post_init__`) and the threat model's "identity must resolve to exactly one entry in the whole ledger" (`.oss-scanner/threat_model.md:713-717`).
  - **Why this needs a decision:** the brief settled `*`/`!` eligibility at Plan, so changing the rule moves a decided boundary. One option is to tell loader-generated entries apart by their origin (a `meta["filename"]` that is one of `Reading.files`) instead of by their flag. Another is to count IDs ledger-wide over every `data.Transaction` even where the other sections filter.
  - **Reproducer** (needs Beancount): add `spend("odd", flag="?")` and `spend("copy", autobook_id=ID_A, flag="#")` next to `spend("booked", autobook_id=ID_A)` in `tests/ledger/test_existing.py`. Then assert that the `?` entry is no candidate and that `ids` reports `count == 1` for `ID_A`, while the ledger holds two entries carrying that ID.

## Checked, no finding

- **Money:** sums use an exact context (`_EXACT`, Inexact trapped). `line_cents` gates on exponent before any arithmetic, and the line range matches the statement source. Units, cost and price are carried as `str(Decimal)` text, and parse refuses floats and bools (test `int-flag`; round-trip tests). No float on any path.
- **Zero search (carry-forward):** `Search.__post_init__` refuses `amount_cents == 0`. Test `test_a_line_of_zero_cannot_claim_an_entry_that_cancels_out` covers it, together with the `zero-amount` and `zero-search` parse cases.
- **Clearing leg of zero (carry-forward):** `_trade_evidence` now requires `_moves(posting)`. This is pinned by the `clearing-leg-of-zero` case.
- **Currency:** both candidates and screen key on `(account, currency)`, so there is no match on the number alone. Test (3) covers another currency.
- **`autobook-id`:** only a string that fully matches `PROPOSAL_ID` counts. Any other value is the user's, and the claim key falls back to the content hash (test `test_another_value_of_autobook_id_is_the_users`). Memo or narration text cannot forge an ID, because the ID is read from metadata only.
- **Identity:** `identity.content_hash` is used, not `hash_entry`. Candidates carry no file or line. Test `test_lines_added_above_move_the_entry_but_not_its_identity` pins that adding lines above an entry changes neither hash nor claim key.
- **Load errors:** `existing()` refuses when the load reported errors. `_entries` is only set on a clean load and is `repr=False`/`compare=False`.
- **Privacy:**
  - Payee and narration stay in process. No `ContractError` message quotes payee, narration or file text (`_text` names only the type).
  - `LedgerEntry`'s default `repr` does include payee and narration. That matches the existing `CorpusRow.raw_memo`, so it is not new debt.
  - The threat-model update now covers the contract (`.oss-scanner/threat_model.md:458-467`, chapter 14 row).
  - The fixtures are synthetic: placeholder ISIN `XS0000000000`, made-up IDs and accounts.
- **Boundary:** `beancount` imports are added only in `src/autobook/book/reader.py`. `contracts.py` stays standard-library only.
- **Resource use:**
  - Parse bounds the exponent (`_MAX_EXPONENT`) before any `scaleb`, so `"0E-999999999"` is refused cheaply.
  - The reader scans each window over the entries posting to its account: O(searches × entries in that account), with no date index. That is bounded by input size and is not a finding today.
- **Gates:** C4-ci shows `tests/ledger/test_existing.py` passing (2408 passed). C4-verify is UNVERIFIABLE because of an unknown `applier` marker in the harness's `-m` expression (`gate-logs/C4-verify.log`). That is a harness configuration issue, not a security finding, and the red leg is unproven.

<!-- pdca:leaf-complete -->
