# Build notes: issue 35, the reader's `existing` contract (iteration 3)

Base: `main` @ 642945d. Worktree `autobook.pdca-wt-l1`. Line numbers are on the patched tree.

This iteration starts from the iteration-2 patch (`iteration-v2/patch.diff`), applied unchanged. Only the two
implementation findings in the round-2 carry-forward are addressed. Everything else round 2 passed is
untouched, and the 11 deferred human-judgment findings are not build work.

## For sign-off: read these first

1. **Contract change** (INTEGRATION §4): this adds `existing` version 1. It is NEEDS-HUMAN whatever the gates say.
2. **Bookmarks** are not in version 1 (brief, open question 2). No issue owns them. File one and link it from #36 and #38.
3. **Eligibility is exactly `*`/`!`** (the brief's settled rule). Round 2's adversary showed that a `?`/`#`/`%`/`&` copy of an
   Autobook entry is invisible to `ids`, so its count stays 1. That finding is tagged `[human]` and is in
   `deferred-findings.json`. I did not change it, because the brief settles the flag set.
4. **C4 wrapper `applier` marker.** Round 2's C4-verify ran 0 tests: `run-verify.sh` passes `-m 'not applier'` to a
   target that registers only `live_paperless` under `--strict-markers`. The harness is not mine to change. If it still
   does this:

   NEEDS-HUMAN external dependency: verify-markers — C4-verify's pytest selector names a marker this target does not register, so C4 ran 0 tests; the red→green evidence below comes from the target's own nox runner (`./engine/nox.sh test-3.14`)

   ```toml
   [[doctor.checks]]
   id    = "verify-markers"
   cmd   = "! grep -q 'not applier' engine/scripts/run-verify.sh"
   hint  = "Drop the retired `applier` marker from engine/scripts/run-verify.sh"
   level = "WARN"
   ```

## Carry-forward: each finding and what changed

### Settlement branch counts a posting that moves nothing (adversary, `[impl]`)
`src/autobook/book/reader.py:875-881`. The clearing and settlement branches now share one set:
`moved = {account of every posting with non-zero units}` (`:877`). The clearing branch is `moved & clearing`
(`:878`), and the settlement branch is `len(postings) >= 3 and moved & settlement` (`:880`).

- The posting count is still literal, all postings. An entry with a moving settlement leg plus a 0.00 leg elsewhere
  is still flagged. That direction is safe, because it queues the row and never lets a wrong line take the entry.
- The behaviour of the clearing branch is unchanged. It is the round-1 `_moves` check, written as a set.

New test: `test_the_trade_evidence_flag[settlement-leg-of-zero]` (`tests/ledger/test_existing.py:401-412`). It reproduces
the adversary's ledger exactly: −42.90 split 30.00/12.90 plus `Aktiva:Broker:Verrechnung 0.00 EUR`, and expects the flag
clear. The existing `three-postings-on-settlement` case still expects `True`.

### T5: internally inconsistent evidence, and joined account paths
Every check is in the contract objects' `__post_init__`, as for every other rule in `contracts.py` (the comment at
`:177-179`). The reader's own output and a parsed document therefore pass through the same checks. A reader bug
now fails loudly as `ContractError` instead of shipping contradictory evidence.

**Joined accounts.** There is a new `_account` helper (`contracts.py:821-832`) and pattern `_COMPONENT = [^\s:]+` (`:144`).
It runs `_path` and then refuses a component containing `:` or white space. It is used for every account in
`existing`: `Search` `:277`, `ScreenWindow` `:300`, `SettlementWindow` `:316`, the clearing and settlement accounts of
`ExistingRequest` `:345`, `EntryPosting` `:392` and `NetMovement` `:412`. The reviewer's probe
`Search(("Aktiva:Girokonto",), …)` is now refused when the request is built, so the reader never sees it.
- **Not changed:** `_path` itself (`:724`), which `coa`/`corpus` use (`:199-200`, `:230`). The brief keeps those
  contracts unchanged. Tightening them is a one-line swap at those three call sites, and it is worth a follow-up issue.

**Inconsistent evidence.** There are four levels of check:
- **Entry.** `LedgerEntry.__post_init__` refuses a `net` that is not the sum of its postings by account and currency, in
  first-posted order (`:461-463`, `_net_of` `:635-650`). `_net_of` is exact: it uses `_EXACT` and starts from the first
  number, not zero, which is the reader's rule at `reader.py:762-763`. Without this check the amount checks below could be
  fooled by editing `net` alone.
- **Candidate.** `SearchResult.__post_init__` refuses an entry that does not move the searched account by
  `amount_cents` in the search's currency within the window (`:498-500`, `_answers` `:654-660`). This catches the
  reviewer's probe: the search echoed as −4291 while the candidate was −4290.
- **Settlement.** `SettlementResult.__post_init__` refuses an entry with no posting on the account in the window
  (`:538-540`, `_settles` `:674-675`). That is the reader's definition in `within()`.
- **Across sections.** `ExistingContract.__post_init__` (`:605-629`) requires that the entries carrying a proposal ID in
  each `candidates` and `settlement` result are **exactly** (as a multiset) the `ids` entries that answer that search or
  window (`_same_ids` `:678-684`). It also requires that each screen's `(autobook_id, review_fingerprint)` occurrences are
  exactly those of the `ids` entries `_screened` finds: in the window, a non-zero net in that account and currency, in
  the requested direction (`:663-671`). This refuses the reviewer's unrelated screen fingerprint, an occurrence or
  candidate left out (a hidden copy), and an ID entry that differs between sections.
- **Entries without an ID** (claim key = content hash) can only be checked per entry, because no other section lists
  them. The contract has no Beancount and therefore cannot recompute a content hash.

**Why exact-multiset and not just "each item is consistent":** the screen is fully determined by `ids` plus the window,
because every eligible ID-bearing entry is in `ids`. Checking only membership would still let a document drop one of
two copies, and §18.1 forbids exactly that collapse (the comment at `:596`).

**Cost.** Checking is O(sections × ids) when a contract is built, plus one exact sum per entry. The gate's full suite
time was unchanged at about 42 s.

**Docs.** Ch.5 §5.1 (`docs/design/architecture/05-building-block-view.md:159-168`) now states:
- that the zero-posting rule covers settlement too;
- the consistency rules;
- the single-component rule.

No threat-model change was needed. The contract carries nothing new.

### New tests (18)
- `test_the_trade_evidence_flag[settlement-leg-of-zero]`.
- `test_parse_refuses[...]`, each mutating a real reader-built document:
  - `candidate-at-another-amount`
  - `candidate-in-another-currency`
  - `candidate-outside-the-window`
  - `net-not-the-postings`
  - `candidate-in-ids-left-out`
  - `candidate-not-as-in-ids`
  - `unrelated-screen-fingerprint`
  - `occurrence-left-out`
  - `occurrence-in-the-other-direction`
  - `settlement-off-the-account`
  - `joined-search-account`
  - `joined-posting-account`
- `test_a_request_is_checked[...]`:
  - `joined-component`
  - `spaced-component`
  - `joined-screen-account`
  - `joined-settlement`
  - `joined-clearing-account`
- Helpers: `booked`/`drop_booked` (`:625-635`). They locate the ID-bearing candidate and assert that it equals `ids[0].entry` in the document before it is mutated.

## Refuting my own test

**(a) Genuine red?** Yes. I reverted the fix twice through a temporary commit in the worktree, restored afterwards, and ran
`./engine/nox.sh test-3.14 -- tests/ledger/test_existing.py` each time:
- **Base production code** (`git checkout HEAD~1 -- src`, test kept): **94 failed**, all with `AttributeError` on the
  missing API. Collection succeeds because the module imports only `autobook.contracts` and
  `autobook.book.{identity,reader}`, so this is a real red, not UNVERIFIABLE.
- **Iteration-2 production code** (`git apply --include='src/*' iteration-v2/patch.diff`): **18 failed, 76 passed**. The
  18 failures are exactly the 18 new cases above. Every new test binds this round's findings.
- **This patch: 94 passed.**

**(b) Production path?** Yes:
- The flag test goes through `reader.read(...).existing(...)` on a real Beancount load.
- Every refusal test mutates the JSON of a real reader-built contract (`full()`, `:588`) and calls the real
  `parse_existing`.
- The request tests build the real `contracts.Search`/`ScreenWindow`/`SettlementWindow`/`ExistingRequest`.

There are no mocks.

**(c) Fixture includes the fault?** Yes:
- The settlement case contains the actual `0.00 EUR` settlement posting from the adversary's reproduction.
- Each inconsistency is injected into a contract that otherwise came out of the reader, so the fault is present and is
  the only thing that differs. `booked()` asserts that the ID candidate and the `ids` entry are equal before the spoil.

## Gate and commit-readiness
- `./engine/nox.sh gate` on the final tree passed fmt, lint, types, test-3.14 (2426 passed, 15 `live_paperless`
  deselected), licences, typos and docs. The first run found three mypy errors, now fixed:
  - a `found` name reused across types in `ExistingContract.__post_init__`, renamed `shown`;
  - `part` untyped in `_account`, now narrowed by an `assert isinstance(value, tuple)` after `_path`;
  - an `Any` return in the `booked` test helper.
- `./engine/nox.sh fmt -- --fix` (ruff format plus `ruff check --fix`) was applied.
- Pre-commit hooks: none of the touched files matches `forbid-machine-local-files`, and `gitleaks stdin` over `patch.diff`
  reported no leaks.
- Python 3.11 to 3.13 were not run locally; CI's matrix covers them.
