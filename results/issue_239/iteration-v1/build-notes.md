# Build notes — issue_239, reader-existing-core

Base: the stack base `pdca-integration/main-rd25cefd884af` (2ec2ca9 = `origin/main` 642945d
plus issue_195). `patch.diff` also merges cleanly onto `origin/main`
(`git merge-tree`, exit 0). Line numbers below are in the patched tree.

## What changed

**`src/autobook/contracts.py`**
- :100-:105 `EXISTING_NAME`, `EXISTING_VERSION = 1`, `PROPOSAL_ID`.
- :238-:289 the typed request: `ExistingSearch`, `ScreenWindow`, `ExistingRequest`.
  It lives here so the pipeline can build it without importing the ledger package.
- :290-:520 the answer types. Each validates itself, as `coa` and `corpus` do.
  - :331 `ExistingPosting.moves` and :358 `ExistingEntry.moves` are the one definition of
    "moves" (Settled 4).
  - :423 `SearchResult` checks the candidate's net movement against the search amount.
  - :493 `ExistingContract` checks the ID counts and the screen IDs against `ids`.
- :541 `_header` takes several body keys. The two old callers are unchanged.
- :560 `_cents` renamed to `_integer`, because `line` and `count` use it too.
- :592-:660 new validators. :629 `_from_cents` builds the Decimal from digits, so no
  caller context can round it.
- :836 `parse_existing`, :971 `serialise_existing`, :1077-:1083 JSON helpers.

**`src/autobook/book/reader.py`**
- :1-:6, :131-:134, :190-:194 docstrings ("arrives with the matcher" is gone).
- :207 `Reading._entries` (default, `repr=False`, `compare=False`), set at :295 only on a
  clean load.
- :219 `Reading.existing(request)`, gated like `coa()`/`corpus()`.
- :760 `_SUM_CONTEXT`, :782 eligibility (pad position), :801 ID match with `fullmatch`,
  :806 net movements, :824 candidates, :849 screen, :869-:910 the entry as loaded.

**`src/autobook/book/identity.py`** :48, :100, :110, :118: `_number` renamed to the public
`number_text`, so the reader writes numbers with the same function the hash uses.

**Docs**
- `.oss-scanner/threat_model.md:463-465`, the reader paragraph the brief names.
- `docs/design/architecture/05-building-block-view.md:89-163`. The brief does not list this
  file. §5.1 says a contract change "updates this section in the same PR", so I added the
  wire shape and moved the `existing` row from "Designed, not implemented" to
  "Version 1 implemented". It names #240 for the settlement evidence and the trade flag.

## Red → green

The harness fix for autobook-pdca#40 is present (uncommitted) in the harness working tree,
so the real C4 runner works. `engine/scripts/run-verify.sh`, run by hand on this bundle:

- green leg: ran 49, failed 0;
- red leg (production hunks reverted): ran 49, failed 49, collection errors 0;
- `C4 PASS`, exit 0.

If #40 is lost before Check re-runs, C4 will report UNVERIFIABLE again. It is still
uncommitted.

Other checks: `nox -s gate` green (2441 passed, 15 deselected). The new module also passes
on Python 3.11, 3.12 and 3.13. The target's pre-commit hook (gitleaks) passes on the staged
files.

## Refuting the test

- **(a) Genuine red?** Yes. With the production hunks reverted, all 49 of 49 failed. They
  ran and failed; none was a collection error.
- **(b) Production path?** Yes. Every ledger test goes through `reader.read(...)` and
  `Reading.existing(...)` on a file in `tmp_path`, loaded by real Beancount. The refusal
  tests run the real `parse_existing` on a document the reader produced.
- **(c) Fixture includes the fault?** Yes.
  - The pad test loads a real `pad` + `balance`, asserts the `P` entry is in the load, and
    gives the pad an `autobook-id` that Beancount copies onto that entry.
  - The plugin tests load a real plugin module.
  - A7 puts `-(2**63)` in two postings and builds under `prec=6`.
  - A9b rewrites the file after `read()`.
  - A9c has `open`, `custom` and `note` carrying the same ID.

## Decisions to check

1. **How sums are done.** The brief says "integer cents where a value is whole cents,
   otherwise Decimal under a context that traps Inexact". I sum every value as Decimal
   under the trapping context (`reader.py:806`), and compare with the search in integer
   cents (`reader.py:818`, using the existing `_whole_cents`). The values are identical,
   because the Decimal sum is exact or raises. A separate integer-cents summing path would
   be about 10 more lines, a second branch per posting. It would also have to re-render
   whole-cent sums, turning `1.5` shares into `1.50`.
2. **Precision 1000.** Ledger text cannot reach an inexact sum: Beancount rejects very long
   number literals ("Invalid number format", seen while writing the test). A plugin can.
   `decimal.Inexact` then propagates with no file or line, and one such entry anywhere makes
   the whole build raise. I kept that: the alternative is an incomplete contract.
3. **`net_movements` lists every account with a posting**, including a `0.00` one, because
   the brief says "every account the entry touches". "Moves" is stricter, and is its own
   method. That method has no production caller yet: #240's settlement evidence and
   three-postings rule need it.
4. **Edge of Settled 1.** A plugin that creates both a `pad` directive and transactions at
   the same synthetic position (say `<x>`, 0) would have those transactions excluded. This
   follows the settled rule as written. Beancount's own pad cannot do it to hand-written
   entries.
5. **Checks beyond the brief's three**: the claim key is the content hash or an Autobook ID;
   each `ids` count equals the number of entries listed with that ID; `date_to` is not
   before `date_from`; an (account, currency) movement is listed once.
6. **Not touched:** `pipeline/review_file.py:60` has its own copy of the proposal-ID
   pattern. Pointing it at `contracts.PROPOSAL_ID` is a separate cleanup.

## Size

About 1600 added lines: `contracts.py` ~690 (mostly types, parse and serialise), the reader
~220, tests ~660.

No external dependencies were needed.
