# Brief — reader-existing-core

> Child 1 of the issue-35 split (Part A of the parent brief). It is #36's input. The
> design is proposal 0005 §4.4 and §8.2, and architecture ch.5 §5.1, all on main.
> Bookmarks (§8.2, §11.3) are owned by Ralphovi/autobook#238 and are not in this slice.

- **Slug:** reader-existing-core
- **Defect / goal:** Goal, not a defect. The pipeline may not import `beancount`
  (AGENTS.md; `tests/test_import_boundary.py`), so it cannot see what is already in the
  ledger. To match a statement line to an existing entry instead of creating a second one,
  it needs the versioned `existing` contract (§4.4), built from one load of the ledger.
  The reader decides no claims and no origins. Neither `contracts.py` nor `reader.py` on
  main has it: `src/autobook/book/reader.py:5` and `src/autobook/contracts.py:6` say it
  "arrives with" a later step.
- **Success criterion:** Criteria A1–A10 below (with A3b, A9b and A9c) all hold. They are
  proven through the reader's public API by tests that build synthetic ledgers in `tmp_path`.
- **Falsifiability:** Red on the host under C4-verify (`engine/scripts/run-verify.sh`,
  pytest, no Docker). With the production hunks reverted, the reader has no `existing`
  API, so every test fails when it calls it.
  - **Imports.** This only counts if the test module imports modules that already exist
    (`from autobook.book import reader, identity`, `from autobook import contracts`) and
    reaches the new names inside test bodies. A module-level import of a new name fails on
    the red leg, and C4 reports UNVERIFIABLE.
  - **Gate gap (Plan-blocking, human-owned).** On current main, C4-verify cannot run any
    test. `run-verify.sh:209` selects `-m "not applier and not live_paperless"`, Autobook
    commit `2d0c81d` dropped the `applier` marker, and the target runs `--strict-markers`.
    Pytest exits 4 with 0 tests run (reproduced with pytest 9.2.0). Tracked as
    Ralphovi/autobook-pdca#40 (harness repo, not this target; a fix that builds the `-m`
    selector from the markers the target registers is staged in the harness working tree,
    uncommitted). It is a harness prerequisite, not a bundle, so it has no `Depends on` id.
    If #40 has not landed when Do runs: Do still builds the patch and the test and runs the
    test with plain `pytest tests/ledger/test_existing.py` (red on main, green with the
    fix), recording both runs in `build-notes.md`; Check's C4 will then report
    UNVERIFIABLE, and that is a §6 item sign-off must not accept past. Re-run Check after
    #40 lands.
- **Invariant to restore:** Every transaction in the ledger as loaded (whatever its flag,
  hand-written or added by the user's plugin) is visible to the pipeline through
  `existing`. The loader's own pad entries are not. A section is never silently incomplete: the contract is built only
  from a load with no errors (the `coa()`/`corpus()` rule, `reader.py:185-198`). Sources:
  proposal 0005 §8.2 ("Never guess"), and AGENTS.md (*Ledger leads*).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** The parent's prerequisite #26 is closed, so this child has no open
  bundle prerequisite and runs in wave 0. It does need the harness fix
  Ralphovi/autobook-pdca#40 before Check can verify it (see Falsifiability). child-2 (the §18.1 evidence) depends on this child.
  #36 depends on this child, on #240 (it reads the trade-evidence flag) and on #238. #36 must not ship without #238.
- **Surfaces:** data
- **Difficulty:** medium
- **Reproduction:** n/a (new contract). Load a synthetic ledger with
  `reader.read(path, source_accounts)` and build `existing` for a request from the
  returned `Reading`.
- **Repro instruction:** As above.
- **Scope (one logical fix) / out of scope:**
  - The `existing` contract, version 1, in `src/autobook/contracts.py`: dataclasses,
    `parse_existing`/`serialise_existing` and the JSON helpers. The rules are those of
    `coa`/`corpus`: no float, no bool for a number, no missing or unknown field, and a
    version constant.
  - The reader in `src/autobook/book/reader.py` builds the contract from the single load
    `read()` performs, for a typed request passed in after the load. Building it never
    reads a file again.
  - Net movements are summed **exactly**, whatever the caller's `decimal` context: integer
    cents where a value is whole cents, otherwise `Decimal` under a context that traps
    `Inexact` (an inexact sum is an error, never a rounded value). The reader's own rule is
    that arithmetic rounds to the context (`reader.py:667`), and the load's 28-digit
    context (`reader.py:253-262`) does not cover work done after the load.
  - Docstrings that say `existing` "arrives with the matcher" are updated.
  - The threat model's reader paragraph (`.oss-scanner/threat_model.md:451-457`, which
    says the reader "emits the chart of accounts and the corpus") also names `existing`,
    and that it carries ledger payee and narration to the pipeline, in process. This is
    here, not in #36, because the sentence becomes false when this child lands.
    `docs/design/architecture/14-threat-model.md` has no sentence listing what the reader
    emits and is not touched.

  Out of scope:
  - The §18.1 request inputs (clearing accounts, settlement accounts, known currencies,
    settlement windows), the `trade_evidence` flag and the `settlement` section. These are
    child-2.
  - Any pipeline use of the contract: #36, #7, #127.
  - Bookmarks (#238).
  - `autobook export --contract existing`.
  - Staging, and any write.
- **External dependencies:** none
- **Test file:** tests/ledger/test_existing.py
- **Citations expected:** Do must cite path:line on the target branch for every change.
  Peer callsites to mirror:
  - Load a plugin from `tmp_path` in a test as `tests/ledger/test_export.py:300-311` does
    (`monkeypatch.syspath_prepend`, `monkeypatch.delitem(sys.modules, …)`).
  - Build from the load the way `read()` builds `coa`/`corpus`, gated on a clean load
    (`src/autobook/book/reader.py:200-230`; `Reading.coa()` at `:185`).
  - Keep the loaded entries privately the way `Reading` keeps `_loaded`
    (`reader.py:183`): a default, `repr=False`, `compare=False`.
  - Parse and serialise as `parse_coa`/`serialise_coa` do
    (`src/autobook/contracts.py:363`, `:385`).
  - Hash with `identity.content_hash` (`src/autobook/book/identity.py:61`), never
    Beancount's `hash_entry`.
  - Write decimal text as `identity._number` does (`identity.py:118`).
- **Prior-art check (triage cycles):**
  - Searched by path (`reader.py`, `contracts.py`, `identity.py`). Merged: #133, #138,
    #139, and `2d0c81d` (#223), which removed the `applier` marker without changing the
    reader.
  - No open or closed-unmerged PRs touch these paths.
  - The parent bundle holds three rejected attempts (`results/issue_35/iteration-v1..v3`).
    Their recurring findings are pinned below as Settled 1–4 and A6–A10. The `*`/`!`
    eligibility allowlist they used is rejected.
- **Disposition hint:** new-feature

## Settled at Plan (human, 2026-12-15)

1. **Eligibility.**
   - A transaction is the loader's own, and appears in no section, exactly when a `pad`
     directive in the same load has the same `(filename, lineno)` in its metadata.
   - Every other transaction is eligible whatever its flag (`*`, `!`, `#`, `?`, `%`, `&`,
     `P`, `S`, `T`, `C`, `U`, `R`, `M`). That includes entries a user's ledger plugin
     generates: the reader adds no plugins (`reader.py:37-38`). The flag is carried
     unchanged.
   - Verified with Beancount 3.2.3: a pad's `P` entry carries the pad directive's own
     position, and a hand-written `P`/`#`/`?` loads at its own position.
   - `beancount.ops.pad` is the loader's only built-in synthesis.
   - This deliberately differs from `corpus` (`*` only, `reader.py:101-104`).
2. **Numbers.**
   - A cash amount is integer cents. A search amount lies in `[-(2**63), 2**63]` and is
     non-zero. The OFX parser admits `-(2**63)`
     (`src/autobook/pipeline/statement_source.py:197`), so the matching destination search
     is `+2**63`.
   - A zero search amount is refused.
   - Units, cost and price are exact decimal text, never a float and never rounded.
3. **The entry as loaded** (in `ids` and in candidates) carries every field the content
   hash covers (`identity.py:7-8`): date, flag, payee, narration, tags, links, and per
   posting its account (as components), flag, units, cost and price.
4. **"Moves" means a non-zero posting.** A posting moves an account only if its units are
   non-zero. An entry with `+100` and `−100` in an account does move it, even though the
   net is zero (§4.4, §11.3). child-2's evidence relies on this rule, so define it once,
   here.
5. **Version.** This child ships `existing` version 1. The parser accepts only the current
   version.

## Request (pipeline → reader), typed

The reader reads nothing from staging or config.

- **Searches:** each `(account, currency, amount_cents, date_from, date_to)`, with
  inclusive dates. There is one per searched leg: the source account and, for a transfer,
  each own-account destination leg. The pipeline computes the window.
- **Screen windows:** each `(account, currency, sign, date_from, date_to)`, where `sign`
  is `debit` or `credit`. It is the direction of the searched account's movement, which
  the pipeline derives.

## Contract (reader → pipeline)

The contract is `{"contract": "existing", "version": 1, …}`.

- **Entries are transactions.** Every section lists transactions only. An `autobook-id`
  on any other directive (`open`, `balance`, `custom`, `note`, …) is ignored: it is not
  listed, not counted in a ledger-wide count, and not screened. (Autobook writes the ID
  only on transactions; its bookmark, #238, is a `custom` directive with no
  `autobook-id`, `tests/ledger/test_custom_bookmark.py:31-33`.) "Eligible entry" below
  means an eligible transaction (Settled 1).
- **`ids`:** every eligible entry whose `autobook-id` metadata is a string matching
  `^AB-[0-9A-HJKMNP-TV-Z]{26}$`. Each carries its file, line, the entry as loaded, and the
  ID's ledger-wide count. Any other value belongs to the user.
- **`candidates`**, per search: every eligible transaction whose net movement in that
  account and currency equals the amount and that is dated in the window. Claim-blind.
  Each candidate carries:
  - its claim key (the valid `autobook-id`, else the content hash);
  - its content hash and its review fingerprint, as separate fields (parse refuses the two
    differing);
  - the entry as loaded;
  - its net movement per account and currency, for every account the entry touches, each
    as an exact decimal string (as `identity._number` writes one), never cents: a
    security leg (`1.5` shares) or a sub-cent leg (`0.004 USD`) is representable. Only
    the searched account's movement must be whole cents, because it equals the search.

  Candidates carry no file or line.
- **`screen`**, per screen window: every eligible entry carrying a valid `autobook-id`
  whose net movement in that account and currency is non-zero, has the requested sign,
  and is dated in the window, at any amount. It is a list of occurrences (ID, review
  fingerprint, ledger-wide count). A copied entry is never collapsed.
- **`root_names`**, **`files`** (path and SHA-256, as `Reading.files`) and **`errors`**.
- **Consistency on parse.**
  - Account paths are canonical component lists: no empty component, and no component
    containing `:`.
  - A candidate's net movement in the searched account (decimal text) equals the search
    amount: `Decimal(text) * 100 == amount_cents`, compared exactly, not as text.
  - Every screen occurrence's ID appears in `ids`, with the same count.

## Criteria

- **A1.** One hand-written entry and one with a valid `autobook-id` both move the source
  account by the same amount and currency in the window. Both are candidates. The
  Autobook entry's claim key is its ID; the hand-written one's is its content hash. Each
  carries its hash and fingerprint. The ID is listed once, with file, line and entry.
- **A2.** Adding unrelated lines above both entries changes the Autobook entry's `line` in
  `ids`. It changes neither entry's content hash nor its claim key.
- **A3.** None of these is a candidate: the same number in another currency, an entry
  outside the window, or a different net movement (−100 and +20 in the account).
- **A3b — non-cash legs.** An entry that moves the source account by the searched cash
  amount and also has a security leg (`1.5` units at a cost) and a sub-cent leg in
  another currency is a candidate. Its other legs are carried as exact decimal text, and
  it round-trips.
- **A4.** An `autobook-id` that does not match the pattern makes the entry the user's: its
  claim key is its content hash, and it is not in `ids`.
- **A5.** Two entries carrying the same valid ID both appear, each with a count of 2.
- **A6 — eligibility.**
  - Hand-written `#`, `P` and `!` transactions, each with a valid ID and moving the
    searched amount, are in `ids` and `candidates` with their flag carried. A `#` entry
    with no ID is a candidate too.
  - A `pad` that generates a `P` entry moving exactly the searched amount is in no
    section.
  - A transaction a ledger plugin (loaded from `tmp_path`, see Citations) adds to the
    entries, with a valid ID and moving the searched amount, is in `ids` and
    `candidates`.
- **A7 — numbers.**
  - One transaction moves the source account by `-(2**63)` cents and a destination by
    `+2**63` cents. Both searches find it, and the contract round-trips.
  - A zero-amount search is refused. So are `2**63 + 1` and `-(2**63) - 1`, both when the
    request is constructed and when a contract carrying them is parsed.
  - With the caller's `decimal` context set to `prec=6` around the build, the `±2**63`
    searches still find the entry and every net movement is exact.
  - A movement that is not whole cents is never a candidate.
- **A8.** The entry as loaded carries tags, links and posting flags.
- **A9 — `screen`.**
  - Two same-ID entries moving the account in the requested sign and currency give two
    occurrences, with count 2 each.
  - These are absent: an opposite-sign movement, another currency, a movement outside the
    window, and an entry with no valid ID.
  - An occurrence at an amount equal to no search is present.
- **A9b — one load.** After `read()` returns, the ledger file is changed on disk (the
  matching entry deleted). Building `existing` for two different requests from that one
  `Reading` still finds the entry in both: the build uses the loaded entries, not a
  reload.
- **A9c — transactions only.** An `open` and a `custom` directive each carrying a valid
  `autobook-id` equal to a transaction's ID: the ID's count in `ids` is 1, and neither
  directive appears in any section.
- **A10 — round trip and refusals.**
  - `parse(serialise(c)) == c`.
  - Parse refuses: an unknown version, a float amount, a bool amount, a fingerprint that
    differs from the hash, a candidate whose net movement in the searched account differs
    from the search amount, and an account component containing `:`.
  - A ledger with a load error still reports its errors, files and root names, and
    refuses to build the contract.
  - Assert the version through the contract's version constant, not the literal `1`, so
    child-2's bump does not have to rewrite these tests.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: Revised for the reviewer's findings. The harness blocker is named as
Ralphovi/autobook-pdca#40, with what Do does if it is still open. The net movement is
pinned as exact decimal text per leg (A3b). The new criteria cover plugin entries (A6),
the bounds just outside the range and a low-precision caller context (A7), one load
(A9b), and transactions only (A9c). Exact summation is now in scope. The threat-model
citation is corrected and the ch.14 edit dropped. The tracker record is in the parent
bundle, not this child: `results/issue_35/notes.json`, `results/issue_35/iteration-v1..v3`,
and the Settled block as the human agreed it at `results/issue_35/brief.md:95` and
`results/issue_35/split-proposal.md:161`. This child's Settled block is copied from there
unchanged.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Keep valid plugin transactions available to matching. A clean load with an exact one-cent net raises `Inexact`, and another clean load fails to build the contract for an exact finite posting with a seven-digit exponent (`src/autobook/book/reader.py:806`, `src/autobook/contracts.py:117`).; T5 Judgment — Correct the arithmetic test oracle. It expects `Inexact` for whole-cent postings, so the suite can pass while valid whole-cent matches are unavailable. Cover exact cancellation and finite decimal round-tripping from plugin transactions (`tests/ledger/test_existing.py:445`).; `src/autobook/contracts.py:507` and `:846`: `parse_existing` accepts a document whose `errors` list is not empty while its `ids`, `candidates` and `screen` are filled. **Failing case:** take `full_document(tmp_path)` from the test, set `document["errors"] = ["main.beancount:3: boom"]`, and `contracts.parse_existing(document)` returns a contract with no complaint. The brief's invariant ("A section is never silently incomplete: the contract is built only from a load with no errors", brief.md:38) holds on the reader side, because `reader.py:219` refuses an unclean load. But it does not hold on the wire path the contract exists for (fixtures, `--json`, a later `export --contract existing`). Parse already checks other cross-field rules (`ids`/`screen` counts, the fingerprint matching the hash, the searched movement), so this is the one invariant it skips. **Fix:** in `ExistingContract.__post_init__`, refuse a non-empty `errors`, or refuse any filled section when `errors` is not empty. Add a refusal row to `test_parse_refuses`. Since the reader never builds a contract that has errors, the field is always `()` in practice. If the human would rather drop the field than police it, re-tag this `[human]`.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Keep the full matching snapshot available for clean plugin loads and reject unusable numbers at the wire boundary. A plugin ID at synthetic line `-1` aborts the entire request, and an unrepresentable exponent can escape validation and raise `InvalidOperation` during parsing or use (`src/autobook/book/reader.py:244`, `src/autobook/contracts.py:392`, `src/autobook/contracts.py:630`, `src/autobook/contracts.py:439`).; T5 Judgment — Add regressions for a clean plugin load with a negative synthetic line and for decimal exponents that cannot be represented, so green tests verify both matching availability and reliable rejection at the parser boundary (`tests/ledger/test_existing.py:374`, `tests/ledger/test_existing.py:651`).; `src/autobook/contracts.py:119` (`_DECIMAL_TEXT`) and `:439` (`SearchResult.__post_init__`, `Decimal(movement.amount) == wanted`). `parse_existing` lets a raw `decimal.InvalidOperation` escape instead of raising `ContractError`. That breaks the module's rule at `contracts.py:19` that `parse_*` rejects a bad document with `ContractError`. **Failing case:** build a document from a clean one-entry ledger, set `candidates[0].candidates[0].net_movements[0].amount = "1E+99999999999999999999"`, and call `contracts.parse_existing(doc)`. It raises `InvalidOperation`. The regex accepts any length of exponent, but `Decimal()` cannot represent this one. The result also depends on the decimal context, which this contract promises it never does: in a context where `InvalidOperation` is not trapped, the same document fails with `ContractError` ("does not move the searched account"). The same text in `postings[*].units.number` parses cleanly, but then `ExistingEntry.moves()` raises `InvalidOperation` at `contracts.py:336`. That contradicts its own comment, "exact in any decimal context". **Fix:** in `_decimal_text`, also refuse text `Decimal` cannot represent: build it under a fixed trapping context and turn the error into `ContractError`. Add a refusal row to `test_parse_refuses`. Only the wire path is affected (fixtures, `--json`); the reader cannot produce such text.; `src/autobook/book/reader.py:858` (`_screen` window check) and `tests/ledger/test_existing.py:568`. The screen window is meant to have inclusive dates (brief: "with inclusive dates"; A9), but nothing tests that. **Failing case:** I changed `window.date_from <= row.entry.date <= window.date_to` to strict `<` at `reader.py:858`, and all 51 tests still pass. Every screened entry in the test is dated `2026-03-02` or `2026-04-01`, so a debit dated on `2026-03-01` or `2026-03-31` is never checked. The candidate search does have this boundary test (A3: the `erster`/`letzter` entries), but the screen has none. **Fix:** add `2026-03-01` and `2026-03-31` entries with an ID to the screen test, and assert they are present.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Human overrode the size backstop: the slice stays as one; do not re-plan or split it. Fix the two remaining findings in this round: - C5/T5: a clean load where a plugin adds a balanced transaction with an unset flag or narration must not abort the whole `existing` request (reader.py `_existing_entry`, contracts.py ExistingEntry). Add clean-load regressions with each field unset, asserting listing, matching, screening and round-trip. - Pin `ExistingPosting.moves` (contracts.py:339): add an entry with a single negative posting in the searched account and assert it moves, so `!= 0` vs `> 0` is distinguished. Optional, small: give the A3b cost leg a label (e.g. {64.00 EUR, "lot-1"}) so `label=cost.label` is pinned.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Human overrode the size backstop: the slice stays as one; do not re-plan or split it.
  Fix the two remaining findings in this round:
  - C5/T5: a clean load where a plugin adds a balanced transaction with an unset flag or narration must not abort the whole `existing` request (reader.py `_existing_entry`, contracts.py ExistingEntry). Add clean-load regressions with each field unset, asserting listing, matching, screening and round-trip.
  - Pin `ExistingPosting.moves` (contracts.py:339): add an entry with a single negative posting in the searched account and assert it moves, so `!= 0` vs `> 0` is distinguished.
  Optional, small: give the A3b cost leg a label (e.g. {64.00 EUR, "lot-1"}) so `label=cost.label` is pinned.
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Human keeps the slice as one (size backstop override from round 3 stands; do not split, do not switch to beanquery — BQL would not fix the conversion-side failures and its sum() rounds at 28 digits). Fix only the round-4 clean-load findings, all the same class as the round-3 ruling (a plugin's balanced transaction on a clean load must not abort the whole `existing` request): 1. Carry plugin values as Beancount loaded them: an entry's currency (and account components) are checked as non-empty text, not against the hand-written `_CURRENCY`/`_account` rules (contracts.py:147, :301, :625-633); the request's own `ExistingSearch.currency` stays strict. Regression: plugin entry with `eur` outside the window/currency does not hide a matching hand-written EUR entry. 2. Bound the exact-sum context (reader.py `_SUM_CONTEXT`, ~:763/:820): a finite precision (e.g. 100 digits) with Inexact/Rounded trapped, so a pathological exponent (zero posting `0E-10000000000` in the searched account) yields a clean error or exact result, never MemoryError. Regression through the public API with the fine-scale value summed with cash in the same account. 3. CostSpec on a plugin posting (reader.py ~:899-926): either carry it (or omit the unbooked cost) so the request still succeeds, or refuse it deliberately and document that in ch.5 §5.1 — Do picks, states which in build-notes, and adds a clean-load regression with a CostSpec posting either way. No other scope changes.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Human keeps the slice as one (size backstop override from round 3 stands; do not split, do not switch to beanquery — BQL would not fix the conversion-side failures and its sum() rounds at 28 digits).
  Fix only the round-4 clean-load findings, all the same class as the round-3 ruling (a plugin's balanced transaction on a clean load must not abort the whole `existing` request):
  1. Carry plugin values as Beancount loaded them: an entry's currency (and account components) are checked as non-empty text, not against the hand-written `_CURRENCY`/`_account` rules (contracts.py:147, :301, :625-633); the request's own `ExistingSearch.currency` stays strict. Regression: plugin entry with `eur` outside the window/currency does not hide a matching hand-written EUR entry.
  2. Bound the exact-sum context (reader.py `_SUM_CONTEXT`, ~:763/:820): a finite precision (e.g. 100 digits) with Inexact/Rounded trapped, so a pathological exponent (zero posting `0E-10000000000` in the searched account) yields a clean error or exact result, never MemoryError. Regression through the public API with the fine-scale value summed with cash in the same account.
  3. CostSpec on a plugin posting (reader.py ~:899-926): either carry it (or omit the unbooked cost) so the request still succeeds, or refuse it deliberately and document that in ch.5 §5.1 — Do picks, states which in build-notes, and adds a clean-load regression with a CostSpec posting either way.
  No other scope changes.
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
