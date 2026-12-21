# Brief — issue 35 / reader-existing-contract

> Plan artifact, re-planned after the iteration-3 rejection (`iteration-v3/`). The design
> is proposal 0005 §4.4, §8.2, §18.1 and architecture ch.5 §5.1, all on main. This brief
> settles the choices they leave open. **Agreed at Plan (human, 2026-12-15): this brief is
> split into two children.** Part A becomes child 35a: the core contract, #36's input.
> Part B becomes child 35b: the §18.1 evidence, #127's input. 35b depends on 35a.
> Bookmarks (§8.2, §11.3) are owned by Ralphovi/autobook#238 (filed at this Plan). #36 must
> not ship without #238.

- **Slug:** reader-existing-contract
- **Defect:** Goal, not a defect. The pipeline may not import `beancount` (AGENTS.md;
  `tests/test_import_boundary.py`), so it cannot see what is already in the ledger. It
  needs the versioned `existing` contract (§4.4) to match a statement line to an entry
  instead of creating a second one. That contract is built from one load of the ledger. The
  reader decides no claims and no origins. Neither `contracts.py` nor `reader.py` on main
  has it (`src/autobook/book/reader.py:5`, `src/autobook/contracts.py:6`: it "arrives
  with" a later step).
- **Success criterion:** Part A's criteria A1–A10 and Part B's criteria B1–B6 (below) all
  hold, proven through the reader's public API by tests that build synthetic ledgers in
  `tmp_path`.
- **Falsifiability:** Red on the host under C4-verify (`engine/scripts/run-verify.sh`,
  pytest, no Docker). With the production hunks reverted, the reader has no `existing` API
  (Part B: no trade flag and no settlement section), so every test fails when it calls the
  API.
  - **Imports.** This only counts if the test module imports modules that already exist
    (`from autobook.book import reader, identity`, `from autobook import contracts`) and
    reaches the new names inside test bodies. A module-level import of a new name fails on
    the red leg, and C4 reports UNVERIFIABLE instead of red.
  - **Gate gap.** On current main, C4-verify cannot run any test.
    `run-verify.sh:209` selects `-m "not applier and not live_paperless"`, Autobook commit
    `2d0c81d` dropped the `applier` marker, and the target runs `--strict-markers`. Pytest
    exits 4 with 0 tests run (reproduced with pytest 9.2.0). This is a harness fix, which
    the human owns. It must land before Do, or no red→green evidence exists.
- **Invariant to restore:** Every transaction a person wrote into the ledger (as loaded,
  whatever its flag) is visible to the pipeline through `existing`. Every transaction
  nobody wrote is not. A section is never silently incomplete: the contract is built only
  from a load with no errors (the `coa()`/`corpus()` rule, `reader.py:185-198`). Source:
  proposal 0005 §8.2 ("Never guess"; the statement line is already in the ledger when the
  user wrote it by hand) and AGENTS.md (*Ledger leads*).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 26
- **Ordering note:** #26 is closed, so the parent has no open prereq. After the split,
  35a is wave 0 and 35b depends on 35a. Both edit `reader.py`, `contracts.py` and the test
  module, so they must never be built side by side. #36 depends on this issue and on #238.
  #127 needs 35b.
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:**
  - The `existing` contract in `src/autobook/contracts.py`: dataclasses,
    `parse_existing`/`serialise_existing` and the JSON helpers, under the same rules as
    `coa`/`corpus`: no float, no bool for a number, no missing or unknown field, and a
    version constant.
  - The reader in `src/autobook/book/reader.py` builds it from the single load `read()`
    performs, for a typed request passed in after the load.
  - Docstrings that say `existing` "arrives with the matcher" are updated.
  - The threat model gains a line: `existing` carries ledger payee and narration to the
    pipeline, in process (`.oss-scanner/threat_model.md:451-452`, whose rule is that every
    change that lands code updates it; `docs/design/architecture/14-threat-model.md`).

  / out of scope:
  - Any pipeline use of the contract: #36 (`match_existing`), #7 (correlation), #127
    (trade and settlement screens).
  - Bookmarks (#238).
  - `autobook export --contract existing` (export has no source of search windows).
  - Staging, and any write.
- **Repro instruction:** n/a (new contract). Load a synthetic ledger with
  `reader.read(path, source_accounts)` and build `existing` for a request from the returned
  `Reading`.
- **External dependencies:** none
- **Test file:** tests/ledger/test_existing.py
- **Citations expected:** Do must cite path:line on the target branch for every change.
  Peer callsites to mirror:
  - Build from the load the way `read()` builds `coa`/`corpus`, gated on a clean load
    (`src/autobook/book/reader.py:200-230`; `Reading.coa()` at `:185`).
  - Keep the loaded entries privately the way `Reading` keeps `_loaded` (`reader.py:183`):
    a default, `repr=False`, `compare=False`.
  - Parse and serialise as `parse_coa`/`serialise_coa` do (`src/autobook/contracts.py:363`,
    `:385`).
  - Hash with `identity.content_hash` (`src/autobook/book/identity.py:61`), never
    Beancount's `hash_entry`.
  - Write decimal text as `identity._number` does (`identity.py:118`).
  - Detect securities with `reader._securities` (`reader.py:591`).
- **Prior-art check (triage cycles):**
  - Searched by path (`src/autobook/book/reader.py`, `src/autobook/contracts.py`,
    `src/autobook/book/identity.py`). Merged: the B0 reader and content hash (#133, #138),
    `export` (#139), and the GnuCash clean-up `2d0c81d` (#223). That clean-up removed the
    `applier` marker; it did not change the reader's behaviour.
  - No open PRs, and no closed-unmerged PRs, touch these paths.
  - Three rejected attempts of this bundle sit in `iteration-v1..v3`. Their recurring
    findings are pinned as criteria below. The `*`/`!` eligibility allowlist they used is
    rejected.
- **Disposition hint:** new-feature

## Settled at Plan (human, 2026-12-15)

1. **Eligibility (replaces the rejected `*`/`!` allowlist).** A transaction is the
   loader's own, and appears in no section, exactly when a `pad` directive in the same load
   has the same `(filename, lineno)` in its metadata. Every other transaction is eligible
   whatever its flag (`*`, `!`, `#`, `?`, `%`, `&`, `P`, `S`, `T`, `C`, `U`, `R`, `M`),
   including one a ledger plugin generates (the reader adds no plugins; the user's plugins
   are the user's configuration, `reader.py:37-38`). The flag is carried unchanged.
   - Verified at Plan with Beancount 3.2.3: a pad's `P` entry carries the pad directive's
     own position, and a hand-written `P`/`#`/`?` loads with no error at its own position.
   - The loader's only built-in transaction synthesis is `beancount.ops.pad`;
     summarize/transfer/conversions never run during a load.
   - This differs on purpose from `corpus`, which takes `*` only (`reader.py:101-104`): a
     corpus row is history to learn from, not evidence of a movement.
2. **Numbers.**
   - A cash amount compared with a line is integer cents. A search amount lies in
     `[-(2**63), 2**63]`, non-zero. The OFX parser admits `-(2**63)`
     (`src/autobook/pipeline/statement_source.py:197`), so the equal destination search is
     `+2**63`.
   - A zero search amount is refused: a self-cancelling entry must never be a candidate.
   - Units, cost and price are exact decimal text, never a float and never rounded.
3. **The entry as loaded** (in `ids` and in candidates) carries every field the content
   hash covers (`identity.py:7-8`): date, flag, payee, narration, tags, links, and per
   posting its account (as components), flag, units, cost and price. The pipeline can then
   show exactly what an approval binds to.
4. **"Moves" means a non-zero posting.**
   - A posting moves an account only if its units are non-zero.
   - An entry whose only postings in an account are `0.00` does not move it: it is not
     settlement evidence, and it does not count toward the three-postings case.
   - An entry with a non-zero `+100` and `−100` in the account does move it, even though
     the net is zero. Evidence screens err toward more checked, never less (§11.3).
   - Source: §4.4 "every entry … that moves the settlement account".
5. **Versions.** 35a ships `existing` version 1. 35b adds its request inputs and sections
   and bumps the version to 2. The parser accepts only the current version.

## Part A — the core contract (child 35a; #36's input)

**Request (pipeline → reader), typed.** The reader reads nothing from staging or config.
- **Searches:** each `(account, currency, amount_cents, date_from, date_to)`, with
  inclusive dates. One per searched leg: the source account and, for a transfer, each
  own-account destination leg. The pipeline computes the window; the reader knows no
  window size.
- **Screen windows:** each `(account, currency, sign, date_from, date_to)`, where `sign`
  is `debit` or `credit`. It is the direction of the searched account's movement, which
  the pipeline derives (§4.4: "a credit in the destination of a debit line").

**Contract (reader → pipeline):** `{"contract": "existing", "version": 1, …}`.
- **`ids`:** every eligible entry whose `autobook-id` metadata is a string matching
  `^AB-[0-9A-HJKMNP-TV-Z]{26}$`, with its file, line, the entry as loaded, and the ID's
  ledger-wide count. Any other value belongs to the user.
- **`candidates`**, per search: every eligible transaction whose net movement in that
  account and currency (the sum of its postings there) equals the amount, dated in the
  window. Claim-blind. Each candidate carries:
  - its claim key (the valid `autobook-id`, else the content hash);
  - its content hash and its review fingerprint (the same value per `identity.py:7`, but
    carried as separate fields; parse refuses the two differing);
  - the entry as loaded;
  - its net movement per account and currency.

  Candidates carry no file or line.
- **`screen`**, per screen window: every eligible entry carrying a valid `autobook-id`
  whose net movement in that account and currency is non-zero, has the requested sign, and
  is dated in the window, at any amount. It is a list of occurrences (ID, review
  fingerprint, ledger-wide count). A copied entry is never collapsed.
- **`root_names`**, **`files`** (path and SHA-256, as `Reading.files`) and **`errors`**.
- **Consistency on parse.**
  - Account paths are canonical component lists: no empty component, and no component
    containing `:`.
  - A candidate's net movement in the searched account equals the search amount.
  - Every screen occurrence's ID appears in `ids`, with the same count.

**Criteria (35a):**
- **A1.** A ledger holds one hand-written entry and one with a valid `autobook-id`. Both
  move the source account by the same amount and currency in the window. Both are
  candidates. The Autobook entry's claim key is its ID; the hand-written one's is its
  content hash. Each carries its hash and fingerprint. The ID is listed once, with file,
  line and entry.
- **A2.** Adding unrelated lines above both entries changes the Autobook entry's `line` in
  `ids`. It changes neither entry's content hash nor its claim key.
- **A3.** None of these is a candidate:
  - an entry with the same number in another currency;
  - an entry dated outside the window;
  - an entry whose net movement differs (−100 and +20 in the account).
- **A4.** An `autobook-id` that does not match the pattern makes the entry the user's:
  its claim key is its content hash, and it is not in `ids`.
- **A5.** Two entries carrying the same valid ID both appear, each with a count of 2.
- **A6 — eligibility (Settled 1).**
  - Hand-written transactions flagged `#`, `P`, and `!`, each with a valid ID and moving
    the searched amount, are in `ids` and `candidates` with their flag carried. A `#`
    entry with no ID is a candidate too.
  - A `pad` that generates a `P` entry moving the account by exactly the searched amount
    is in no section.
- **A7 — numbers (Settled 2).**
  - One transaction moves the source account by `-(2**63)` cents and a destination account
    by `+2**63` cents. It is found by both searches, and the contract round-trips through
    the JSON helpers.
  - A zero-amount search is refused.
  - An entry whose movement is not whole cents is never a candidate.
- **A8.** The entry as loaded carries tags, links and posting flags (Settled 3).
- **A9 — `screen`.**
  - Two entries carrying the same valid ID, both moving the account in the requested sign
    and currency, give two occurrences with count 2 each.
  - These are absent: an opposite-sign movement, another currency, a movement outside the
    window, and an entry with no valid ID.
  - An occurrence at an amount equal to no search is present.
- **A10 — round trip and refusals.**
  - `parse(serialise(c)) == c`.
  - Parse refuses: an unknown version, a float amount, a bool amount, a fingerprint that
    differs from the content hash, a candidate whose net movement in the searched account
    differs from the search amount, and an account component containing `:`.
  - A ledger with a load error still reports its errors, files and root names, and refuses
    to build the contract, as `coa`/`corpus` do.

## Part B — the §18.1 evidence (child 35b; #127's input; depends on 35a)

**Request additions:**
- clearing accounts (active and retired);
- settlement accounts;
- known currencies;
- settlement windows `(account, date_from, date_to)`.

The fifth input of the trade flag, which commodities are securities, comes from the load
itself (`reader._securities`, `reader.py:591`).

**Contract additions (version 2):**
- **Per candidate, a `trade_evidence` flag,** exactly as §18.1 *What other lines may not
  take* defines it. It is set when any of these holds:
  1. a posting moves (Settled 4) a passed-in clearing account;
  2. the entry has three or more postings that move something, and one of them moves a
     passed-in settlement account;
  3. a posting is held at cost;
  4. a posting is in a declared security;
  5. a posting has a price, and its units' and price's currencies are not both passed-in
     known currencies.

  A security declaration wins over currency inference. The flag is evaluated on these
  inputs only, never on `open` directives.
- **`settlement`**, per settlement window: every eligible entry dated in the window that
  moves the account, at any amount, trade evidence or not, claim-blind.

**Criteria (35b):**
- **B1.** Each of the five branches sets the flag on its own; the clearing branch is
  tested with one active and one retired account.
- **B2.** The flag is clear for each of these:
  - a plain two-posting cash entry;
  - a three-posting entry on no settlement account;
  - a priced posting between two known currencies.
- **B3.** These do not set the flag:
  - a `0.00` posting on a clearing account;
  - a two-posting settlement-account entry plus a `0.00` memo leg (it does not reach three
    postings).
- **B4.** Settlement evidence for a settlement account includes:
  - an entry at a different amount;
  - an ordinary two-posting entry;
  - a `+100`/`−100` self-cancelling entry.

  It excludes an entry whose only posting there is `0.00`, an entry outside the window, and
  a pad-generated entry.
- **B5.** The contract round-trips; parse refuses version 1, and refuses a bool or float
  where a flag or an amount belongs.
- **B6.** A securities ledger needs no commodity directive from the caller: a
  `security: TRUE` commodity with no cost or price sets branch 4.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
