# Advisory security review — issue 35 / reader-existing-contract

**Inputs this diff touches that the threat model calls untrusted:** ledger content (*Where untrusted input enters*, item 4: the ledger's other writers, an editor or Fava saving any file, and, accidentally, the user's own hand-edits). That covers each transaction's flag, payee, narration, postings and `autobook-id` metadata. Ledger content reaches `Reading.existing()` and from there the new `existing` contract. Counterparty text arrives only indirectly, as narrations that earlier bookings copied into the ledger. The `ExistingRequest` is typed and built in process by the pipeline, so it is not an untrusted input. Nothing consumes the contract yet, so every finding below is latent until #36, #7 and #127.

## Findings

- NEEDS-HUMAN [human] — **High (latent; caused by accident, no attacker needed), `src/autobook/book/reader.py:783` with `src/autobook/contracts.py:111-112`.** Eligibility is decided by flag alone (`entry.flag in ("*", "!")`). The brief assumes every other flag belongs to the loader, and that does not hold. Beancount's grammar accepts `#`, `?`, `%`, `&` and the letters `P S T C U R M` as flags on a transaction the user writes, and the ledger loads with **no error**. Every one of those transactions disappears from `ids`, `candidates`, `screen` and `settlement`.
  - **Reproduced** on the target with a synthetic ledger, through the public API. Two entries each moved `Assets:Bank -42.90 EUR` within the search window: `2024-03-01 T "Shop" "x"`, which carried a valid `autobook-id: "AB-01HZZZZZZZZZZZZZZZZZZZZZZZ"`, and `2024-03-02 % "Shop" "y"`. The load gave `errors == ()`, `ids == []`, and the -4290 search returned only the `*` entry. `#` and `?` give the same result.
  - **What goes wrong once #36, #7 and #38 consume the contract:**
    - A movement the user booked by hand under such a flag is never a `match_existing` candidate. Apply's re-search in the source account cannot see it either, so Autobook creates a second booking (scale: *a row is booked twice*, High).
    - An entry Autobook created and the user then re-flagged (for example `#` as a personal marker) leaves `ids` and the transfer `screen`. The second side of that transfer can then be classified and booked (*a transfer from both statements*, High). Its ID also reads as "removed by someone".
    - Settlement evidence for §18.1 loses those entries too.
  - The threat-model text the patch adds (`.oss-scanner/threat_model.md:465-466`, "never one the loader generated") presents the flag test as an origin test. It is not one.
  - Why `[human]`: the brief settled eligibility as `*`/`!` (criterion 11). Flag alone cannot tell the loader's `P` from a hand-written `P`, and a pad's `P` entry even carries the pad directive's file and line (the patch's own test comment, `tests/ledger/test_existing.py`, near the pad test). The fix is therefore a design choice:
    - (a) identify the loader's own entries positively (for example, a `P` entry is the one whose metadata names a `pad` directive in the load) and include every other transaction whatever its flag; or
    - (b) fail loudly: refuse to build `existing`, the way a load error does, when a transaction with a flag other than `*` or `!` moves a searched, screened or settlement account or carries a valid `autobook-id`.
  - Either way, add a test with a hand-written `#` (or `T`) entry that carries a valid ID and moves the searched amount. Today's tests cover only the friendly flags (`*`, `!`) and the loader's pad.

## Checked, no finding

- **Proposal-ID handling.** Only a string that fully matches `^AB-[0-9A-HJKMNP-TV-Z]{26}$` is treated as Autobook's (`reader.py:752` `_written`; `contracts.py` `PROPOSAL_ID`). Any other value falls back to the content hash as claim key. Copies are counted ledger-wide and never collapsed, and the parser refuses a document whose counts or sections disagree with `ids`.
- **Money.** There is no float anywhere. Net movements are summed in an exact `Decimal` context that traps `Inexact`. `line_cents` turns a sum into cents only when it is whole cents in the signed 64-bit range, and it checks the exponent before any arithmetic, so a number like `1E+999999` cannot be blown up. Units, cost and price travel as `str(Decimal)` text, and parse refuses a float. A zero-amount search is refused (`contracts.py:280`), which closes the iteration-1 finding about self-cancelling entries being claimed.
- **Trade-evidence flag.** A posting that moves nothing no longer sets the clearing or settlement branch (`reader.py:862`, `_moves`). Cost, declared security and unknown-currency price set it as §18.1 says. It fails safe: a net-zero pair of non-zero postings on a clearing account still sets it.
- **Load errors.** `Reading.existing` refuses while the load has any error (`reader.py:225`), as `coa`/`corpus` do.
- **Payee, narration and file paths (confidentiality).**
  - They stay in the process: `export` does not print `existing`, and no `ContractError` message quotes a payee, narration or path. Account components are quoted only for a malformed request, never for reader-built data, because Beancount account names cannot contain `:` or whitespace.
  - A multi-line narration is carried verbatim (verified: `'multi\nline'`). That is correct for a contract. The review-file writer already replaces control and line-separator characters when it echoes text, so this is not a finding against this diff.
  - The threat model has the new confidentiality row (chapter 14) and the scanner-summary bullet (`.oss-scanner/threat_model.md:458-467`) that iteration 1 asked for.
- **Position (`ids.file`, `ids.line`).** It comes from `meta["filename"]`/`meta["lineno"]`, and the tests confirm it is the real path, not the snapshot. Candidates carry no position, and hashes ignore metadata and position.

Note, outside this lens: C4-verify is `unverifiable`, but only because the harness passed an unknown pytest marker (`-m … applier`, `gate-logs/C4-verify.log`). C4-ci ran the module green. This is a harness configuration issue, not a security finding.

<!-- pdca:leaf-complete -->
