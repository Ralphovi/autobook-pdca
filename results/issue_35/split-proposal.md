<!-- pdca:split-proposal v1 -->
# Split proposal — issue 35

<!-- Each child is a COMPLETE brief, not a sketch. A filled Slug alone makes `state.state`
     classify the materialised file as PLANNED, so `pdca flow` skips Plan and sends it
     straight to Do — a child missing `Repo + branch target` then builds successfully and
     has nowhere to publish. Fill every field. -->

<!-- Delimiters are HTML comments, not headings, DELIBERATELY: each child body is a full
     draft brief and may contain arbitrary headings and fenced code blocks, so anything
     that could also appear inside a child cannot be its boundary. `pdca split --accept`
     parses these markers; keep them exactly as written. -->

## Why this slice is oversized

The brief describes two outcomes that each have their own consumer, their own criteria
and their own contract version. The human already agreed this split at Plan on
2026-12-15 (brief header). This proposal only writes it down along the seam the brief
drew.

1. **The core `existing` contract (Part A, criteria A1–A10).** This is the typed request
   (searches and screen windows), contract version 1 with `ids`, `candidates`, `screen`,
   `root_names`, `files` and `errors`, the eligibility rule (pad-generated entries out,
   every other flag in), the numeric rules, and parse/serialise. It is what #36
   (`match_existing`) needs. It can ship alone: #36 builds on it without the trade flag
   or the settlement section.
2. **The §18.1 trade and settlement evidence (Part B, criteria B1–B6).** This adds four
   request inputs (clearing accounts, settlement accounts, known currencies, settlement
   windows), the five-branch `trade_evidence` flag on each candidate, the `settlement`
   section, and the bump to version 2. It is what #127 needs. It is a real slice, not "the
   rest of the file": it has its own defect (the pipeline cannot tell a trade leg or a
   settlement movement from a cash line), its own criteria, and its own test. Its
   behaviour is defined on top of child-1's candidates, its eligibility rule and its
   "moves" rule (Settled 4).

There is no third seam worth a cycle.

- The threat-model line belongs with the code that first carries ledger text across the
  boundary, which is child-1.
- The docstring updates are a few lines in the same files.
- The C4-verify gate gap (`run-verify.sh:209` selects the dropped `applier` marker, and
  under `--strict-markers` pytest exits 4 with no tests run) is a harness fix in this
  instance. It is not Autobook work, so it is not a child. The human owns it, and it must
  land before **either** child reaches Do, or neither child can show a red→green result.

Two children is the smallest split that gives each consumer issue a single input to wait
on. Splitting further, for example `ids`/`candidates` apart from `screen`, would cost a
full cycle for a part that has no consumer of its own.

## Wave sketch

- **Wave 0: child-1** (core contract, version 1). It has no open prerequisite. The
  parent's only dependency, #26, is closed.
- **Wave 1: child-2** (§18.1 evidence, version 2). It has `Depends on: child-1`, so it
  builds on child-1's accepted result after the wave fold. The `trade_evidence` flag is a
  field on child-1's candidates. The settlement section reuses child-1's eligibility and
  "moves" rules. The version bump from 1 to 2 only makes sense against a shipped version
  1.

The two children are never side by side. Both edit `src/autobook/book/reader.py` and
`src/autobook/contracts.py`, so they must never share a base. The `Depends on` edge
already puts them in different waves, so neither child also declares `Conflicts with`. A
sibling `Conflicts with` would only repeat what the dependency already enforces, and the
convergence report would flag it. Nothing here runs in parallel. That is expected for a
split whose second half extends the first half's data type.

Outside the split, as context for the human (it is not encoded in either child):

- #36 should depend on **child-1** and on #238 (bookmarks).
- #127 should depend on **child-2**.
- Once the child ids exist, re-point those two issues' `Depends on` from 35 to the child
  ids. Otherwise they wait on a parent that only goes to sign-off.

<!-- pdca:child child-1 -->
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
- **Success criterion:** Criteria A1–A10 below all hold. They are proven through the
  reader's public API by tests that build synthetic ledgers in `tmp_path`.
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
    Pytest exits 4 with 0 tests run (reproduced with pytest 9.2.0). This harness fix must
    land before Do.
- **Invariant to restore:** Every transaction a person wrote into the ledger (as loaded,
  whatever its flag) is visible to the pipeline through `existing`. Every transaction
  nobody wrote is not. A section is never silently incomplete: the contract is built only
  from a load with no errors (the `coa()`/`corpus()` rule, `reader.py:185-198`). Sources:
  proposal 0005 §8.2 ("Never guess"), and AGENTS.md (*Ledger leads*).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** The parent's prerequisite #26 is closed, so this child has no open
  prerequisite and runs in wave 0. child-2 (the §18.1 evidence) depends on this child.
  #36 depends on this child and on #238. #36 must not ship without #238.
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
    `read()` performs, for a typed request passed in after the load.
  - Docstrings that say `existing` "arrives with the matcher" are updated.
  - The threat model gains a line: `existing` carries ledger payee and narration to the
    pipeline, in process (`.oss-scanner/threat_model.md:451-452`;
    `docs/design/architecture/14-threat-model.md`).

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
  - its net movement per account and currency.

  Candidates carry no file or line.
- **`screen`**, per screen window: every eligible entry carrying a valid `autobook-id`
  whose net movement in that account and currency is non-zero, has the requested sign,
  and is dated in the window, at any amount. It is a list of occurrences (ID, review
  fingerprint, ledger-wide count). A copied entry is never collapsed.
- **`root_names`**, **`files`** (path and SHA-256, as `Reading.files`) and **`errors`**.
- **Consistency on parse.**
  - Account paths are canonical component lists: no empty component, and no component
    containing `:`.
  - A candidate's net movement in the searched account equals the search amount.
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
- **A4.** An `autobook-id` that does not match the pattern makes the entry the user's: its
  claim key is its content hash, and it is not in `ids`.
- **A5.** Two entries carrying the same valid ID both appear, each with a count of 2.
- **A6 — eligibility.**
  - Hand-written `#`, `P` and `!` transactions, each with a valid ID and moving the
    searched amount, are in `ids` and `candidates` with their flag carried. A `#` entry
    with no ID is a candidate too.
  - A `pad` that generates a `P` entry moving exactly the searched amount is in no
    section.
- **A7 — numbers.**
  - One transaction moves the source account by `-(2**63)` cents and a destination by
    `+2**63` cents. Both searches find it, and the contract round-trips.
  - A zero-amount search is refused.
  - A movement that is not whole cents is never a candidate.
- **A8.** The entry as loaded carries tags, links and posting flags.
- **A9 — `screen`.**
  - Two same-ID entries moving the account in the requested sign and currency give two
    occurrences, with count 2 each.
  - These are absent: an opposite-sign movement, another currency, a movement outside the
    window, and an entry with no valid ID.
  - An occurrence at an amount equal to no search is present.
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
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
# Brief — reader-existing-trade-evidence

> Child 2 of the issue-35 split (Part B of the parent brief). It is #127's input. The
> design is proposal 0005 §18.1 (*What other lines may not take*) and §4.4. It extends
> the `existing` contract that child-1 ships. It builds on child-1's accepted result.

- **Slug:** reader-existing-trade-evidence
- **Defect / goal:** Goal, not a defect. With child-1, the pipeline can find candidate
  ledger entries for a statement line. It still cannot tell that a candidate is a trade
  leg, which a cash line may not take (§18.1). It also cannot see every movement of a
  settlement account in a window, which #127's trade and settlement screens need. The
  pipeline may not import `beancount`, so it can only get this evidence from the reader,
  through the `existing` contract.
- **Success criterion:** Criteria B1–B6 below all hold. They are proven through the
  reader's public API by tests that build synthetic ledgers in `tmp_path`.
- **Falsifiability:** Red on the host under C4-verify (`engine/scripts/run-verify.sh`,
  pytest, no Docker). With this child's production hunks reverted (child-1's contract
  present), the request takes none of the four new inputs. Candidates have no
  `trade_evidence` field, there is no `settlement` section, and the version is 1. So
  every test fails in its body.
  - **Imports.** As in child-1: import only modules that already exist (`reader`,
    `identity`, `contracts`), and reach the new names inside test bodies. Otherwise C4
    reports UNVERIFIABLE instead of red.
  - **Gate gap.** The same human-owned `run-verify.sh:209` / `--strict-markers` fix must
    have landed, or no red→green evidence exists.
- **Invariant to restore:** Two properties.
  - A candidate that §18.1 says is trade evidence is always flagged, and evidence screens
    err toward more checked, never less (§11.3).
  - Every eligible entry that moves a settlement account in a window is visible to the
    pipeline, at any amount and whether it is trade evidence or not.

  Eligibility and "moves" are child-1's (pad-generated entries are out; a posting moves
  an account only if its units are non-zero). Sources: proposal 0005 §18.1, §4.4 ("every
  entry … that moves the settlement account"), and §11.3.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** child-1
- **Ordering note:** This child depends on child-1. The flag is a field on child-1's
  candidates, the settlement section reuses child-1's eligibility and "moves" rules, and
  the bump to version 2 presumes a shipped version 1. Both children edit `reader.py`,
  `contracts.py` and the `existing` tests. The dependency edge already keeps them in
  separate waves, so no `Conflicts with` is declared. #127 depends on this child.
- **Surfaces:** data
- **Difficulty:** medium
- **Reproduction:** n/a (new contract sections). Load a synthetic ledger with
  `reader.read(path, source_accounts)`. Build `existing` for a request that carries
  clearing accounts, settlement accounts, known currencies and settlement windows.
- **Repro instruction:** As above.
- **Scope (one logical fix) / out of scope:**
  - Request additions, typed:
    - clearing accounts (active and retired);
    - settlement accounts;
    - known currencies;
    - settlement windows `(account, date_from, date_to)`.

    The fifth input of the flag, which commodities are securities, comes from the load
    itself (`reader._securities`, `reader.py:591`).
  - Contract version 2 in `src/autobook/contracts.py`: a `trade_evidence` flag on each
    candidate, and a `settlement` section, both parsed and serialised under the same
    rules. The version constant is bumped. The parser accepts only version 2.
  - The reader in `src/autobook/book/reader.py` computes both from the same single load.
  - **The four request inputs are required and have no default.** An omitted clearing or
    settlement list would silently flag fewer trades, so less would be checked. This
    child therefore updates every existing constructor and caller of the request on its
    base. That includes child-1's tests in `tests/ledger/test_existing.py`, and the caller
    in #36's code if #36 has landed by then. Those tests must stay green.
  - The threat-model line from child-1 is extended if the `settlement` section carries
    entry text beyond what candidates already do (`.oss-scanner/threat_model.md`).

  Out of scope:
  - The core sections (`ids`, `candidates`, `screen`) beyond adding the flag. These are
    child-1.
  - Any pipeline use: #127's screens, #36.
  - Bookmarks (#238).
  - Staging, and any write.
- **External dependencies:** none
- **Test file:** tests/ledger/test_existing_evidence.py
- **Citations expected:** Do must cite path:line on the target branch for every change.
  Peer callsites to mirror:
  - Detect securities with `reader._securities` (`src/autobook/book/reader.py:591`).
  - Extend the request, parse and serialise as child-1's `existing` code does. That code
    mirrors `parse_coa`/`serialise_coa` (`src/autobook/contracts.py:363`, `:385`). Cite
    child-1's merged lines on the branch you build from.
  - Write decimal text as `identity._number` does (`src/autobook/book/identity.py:118`).
- **Prior-art check (triage cycles):**
  - Searched by path (`reader.py`, `contracts.py`). Merged: #133, #138, #139, #223. None
    implements §18.1 evidence.
  - No open or closed-unmerged PRs touch these paths.
  - The parent bundle's rejected attempts (`results/issue_35/iteration-v1..v3`) carried
    Part B together with Part A. Their findings on "moves" and on `0.00` legs are pinned
    as B3/B4.
- **Disposition hint:** new-feature

## The `trade_evidence` flag (per candidate)

The flag follows §18.1 *What other lines may not take* exactly. It is set when any of
these holds:

1. a posting moves a passed-in clearing account;
2. the entry has three or more postings that move something, and one of them moves a
   passed-in settlement account;
3. a posting is held at cost;
4. a posting is in a declared security;
5. a posting has a price, and its units' and price's currencies are not both passed-in
   known currencies.

A security declaration wins over currency inference. The flag is evaluated on these
inputs only, never on `open` directives. "Moves" means a non-zero posting (child-1,
Settled 4). An entry whose only postings in an account are `0.00` does not move it, and
does not count toward the three-postings case.

## The `settlement` section (per settlement window)

This is every eligible entry dated in the window that moves the account, at any amount,
trade evidence or not, claim-blind.

## Criteria

- **B1.** Each of the five branches sets the flag on its own. The clearing branch is
  tested with one active and one retired account.
- **B2.** The flag is clear for each of these:
  - a plain two-posting cash entry;
  - a three-posting entry on no settlement account;
  - a priced posting between two known currencies.
- **B3.** These do not set the flag:
  - a `0.00` posting on a clearing account;
  - a two-posting settlement-account entry plus a `0.00` memo leg (it does not reach
    three postings).
- **B4.** Settlement evidence for a settlement account includes:
  - an entry at a different amount;
  - an ordinary two-posting entry;
  - a `+100`/`−100` self-cancelling entry.

  It excludes an entry whose only posting there is `0.00`, an entry outside the window,
  and a pad-generated entry.
- **B5.** The contract round-trips. Parse refuses version 1, and refuses a bool or float
  where a flag or an amount belongs.
- **B6.** A securities ledger needs no commodity directive from the caller: a
  `security: TRUE` commodity with no cost or price sets branch 4.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
<!-- pdca:end child-2 -->
