# Build notes: issue 35, the reader's `existing` contract

Base: `main` @ 642945d. Line numbers are on the patched tree unless marked "base".

## For sign-off: read these first

NEEDS-HUMAN external dependency: a C4 verify script that runs against this target's pytest config. `engine/scripts/run-verify.sh:209` passes `-m "not applier and not live_paperless"`. The target registers only `live_paperless` and sets `--strict-markers` (`pyproject.toml`, `[tool.pytest.ini_options]`). So pytest stops with `Unknown marker(s) in '-m' expression: applier`, and the gate reports `PDCA-UNVERIFIABLE: 0 tests ran`. **C4 gave no evidence for this bundle.** It would fail the same way for any bundle on this base.

```toml
[[doctor.checks]]
id    = "verify-markers"
cmd   = "! grep -q 'not applier' engine/scripts/run-verify.sh"
hint  = "Drop the retired `applier` marker from engine/scripts/run-verify.sh (lines 209 and 215)"
level = "WARN"
```

The red and green evidence below comes from the target's own runner (nox, under `timeout`). I did not edit the harness.

Decisions that need a human's eye:

1. **Contract change** (INTEGRATION §4). There is a new `existing` version 1.
2. **`sign` convention.** `debit` means money leaving the searched account (negative in the ledger) and `credit` means money entering it. I took this from the brief's "a credit in the destination of a debit line". It is the bank-statement meaning and the reverse of double-entry usage on an asset account. It is documented at `contracts.py` (`Direction`) and in ch.5 §5.1.
3. **Eligibility is exactly `*` and `!`, as the brief says.** Beancount also lets a user write `?`, `#`, `&`, `%` and others, and such entries are in no section. This matters most for `ids`: if a user re-flags an Autobook entry to `#`, the writer (#38) would not see its ID and could book it again. The brief's rationale ("the loader's own transactions") would also allow "every flag except P S T C U". I did not change the settled rule.
4. **Bookmarks** are not in version 1 (brief, open question 2). No issue owns them yet, so one should be filed and linked from #36 and #38. Ch.5 §5.1 now says they are needed before the first bookmark is written.
5. `autobook export` is unchanged (brief, open question 1).

## What changed

- `src/autobook/contracts.py`
  - The request types, `Search`, `ScreenWindow`, `SettlementWindow` and `ExistingRequest` (from :245).
  - The answer types (from :331 to `ExistingContract` at :533).
  - Validation helpers and `whole_cents` (:640).
  - `parse_existing` (:1046) and `serialise_existing` (:1117), with the JSON helpers. They follow `parse_coa` and `serialise_coa` (base :363 and :385).
- `src/autobook/book/reader.py`
  - `Reading._entries` (:211), declared like `_loaded` and set only for a clean load (:263).
  - `Reading.existing(request)` (:223), gated like `coa()`.
  - `_written`, `_existing`, `_trade_evidence` (:848) and `_ledger_entry` (:876).
  - It reuses `_securities`, `identity.content_hash` and `identity._number`.
- `docs/design/architecture/05-building-block-view.md`: the §5.1 wire shape, the table's state column and the export paragraph.
- `docs/design/architecture/14-threat-model.md`: one row for payee and narration crossing to the pipeline.
- `tests/ledger/test_existing.py`: 64 tests.

## Choices the brief left open

- **Request types live in `contracts.py`,** so the pipeline can build a request without importing the ledger package, which pulls in Beancount. They have no wire shape.
- **No request field has a default.** A forgotten `clearing_accounts` would silently clear the trade-evidence flag.
- **`net` carries both `number` (exact text) and `amount_cents` (int, or null if not whole cents).** The brief wants integer cents for amounts compared with lines. §18.1's trade predicate compares the clearing account's net, so it needs cents too. Parse checks that the two agree. Text only would have saved about 8 lines and left the pipeline to convert.
- **The entry has no tags or links.** The brief's field list omits them, and the content hash covers them. Adding them later needs version 2. Say if "the entry as loaded" in `ids` should include them.
- **Settlement** includes an entry whose postings on the account net to zero. Over-including only queues a row.
- **A search for amount 0 is accepted** and matches entries that net to zero. Refusing it would turn one odd line into a batch failure.
- **Parse cross-checks the counts** in `ids` and `screen` against the entries listed, so a copy cannot be collapsed.
- **Posting sums use an exact Decimal context** (`reader.py:715`), with `Inexact` trapped.
- **`_whole_cents` moved from the reader to `contracts.whole_cents`,** now signed. Parse needs the same arithmetic. Keeping both would duplicate about 13 lines. The corpus path takes `abs()` (`reader.py:705`), and the existing corpus tests pass.

## Ruled out

- Filtering in the pipeline, a second load, and `hash_entry`: the brief rejects all three.
- Building every `LedgerEntry` eagerly in `read()`. The request is not known then, and the trade flag depends on it.

## Refuting my own test

**(a) Genuine red?** Yes. With the production hunks reverted (`git apply -R --exclude='tests/*'`), `nox -s test-3.14 -- tests/ledger/test_existing.py` gave **64 failed**. With them restored it gave **64 passed**. Every red failure is a missing API (`AttributeError`), as expected for a new feature. That alone does not show each rule is pinned, so I also broke rules one at a time:

| Broken rule | Result |
|---|---|
| Loader flags made eligible | 1 failed |
| Three-postings branch removed | 1 failed |
| Screen ignores `sign` | 1 failed |
| First posting used instead of the net | 3 failed |
| Sum taken under the caller's Decimal context | 1 failed |
| A declared security allowed as a known currency | first **survived** (64 passed), then 1 failed after the fix |

The survivor was a weak test: its entry already tripped the security-units branch. It now uses two postings priced in the security with no units of it, which is the only case that isolates the rule.

**(b) Production path?** Yes. Every ledger test goes through `reader.read(...)` and `Reading.existing(...)` with Beancount's real loader. No mocks or stand-ins. The four request-validation cases construct the real contract classes.

**(c) Fixture includes the fault?** Yes. The excluded things are all present in the ledgers:

- A real `pad` whose generated `P` entry moves the account by exactly the searched amount. The pad carries an `autobook-id`, which Beancount copies onto the `P` entry, so only the flag keeps it out of `ids` and `screen`.
- Real copied IDs, including two byte-identical entries.
- Malformed IDs.
- Entries in another currency, out of the window, with a different net or the opposite sign.
- A ledger that really fails to load.
- A file saved after the load, to show there is no second load.

## Gate

`nox -s gate` on the final tree passed every session: fmt, lint, types, test-3.14 (2396 passed, 15 `live_paperless` deselected), licences, typos and docs. `gitleaks` over `patch.diff` found no leaks. Python 3.11 to 3.13 were not run; CI's matrix covers them.
