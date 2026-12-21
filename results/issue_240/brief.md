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
  - **Base.** This bundle is in the wave after #239 (`Depends on: 239`). Do builds on,
    and C4-verify resets to, the wave's folded integration branch (`$PDCA_VERIFY_BASE`,
    which `engine/scripts/run-verify.sh:60-73` honours). That branch carries #239's
    accepted patch, so "child-1's contract present" holds without a merge to `main`. If
    #239 is not accepted, the flow never reaches this bundle.
  - **Gate gap.** The same harness fix as #239 is needed: Ralphovi/autobook-pdca#40
    (`run-verify.sh` selects the removed `applier` marker under `--strict-markers`, so
    0 tests run). It is a harness prerequisite, not a bundle or an external dependency of
    this slice, so it is neither in `Depends on` nor in `External dependencies`. If it has
    not landed, Do runs the test with plain pytest (red on the folded base, green with the
    fix) and records both runs in `build-notes.md`. C4 UNVERIFIABLE is then a §6 item
    sign-off must not accept past.
- **Invariant to restore:** Two properties.
  - A candidate that §18.1 says is trade evidence is always flagged, and evidence screens
    err toward more checked, never less (§11.3). This applies to **movements**. A
    `0.00` posting records no movement, so it neither makes an entry trade evidence nor
    makes it settlement evidence (Settled below).
  - Every eligible entry that moves a settlement account in a window is visible to the
    pipeline, at any amount and whether it is trade evidence or not.

  Eligibility and "moves" are child-1's (pad-generated entries are out; a posting moves
  an account only if its units are non-zero). Sources: proposal 0005 §18.1, §4.4 ("every
  entry … that moves the settlement account"), and §11.3.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 239
- **Ordering note:** This child depends on child-1. The flag is a field on child-1's
  candidates, the settlement section reuses child-1's eligibility and "moves" rules, and
  the bump to version 2 presumes a shipped version 1. Both children edit `reader.py`,
  `contracts.py` and the `existing` tests. The dependency edge already keeps them in
  separate waves, so no `Conflicts with` is declared. #127 depends on this child.
  Ralphovi/autobook#238 (bookmarks) also depends on #239, edits `reader.py`/`contracts.py`
  and bumps the `existing` version, so it would share this child's wave and collide. It
  has no bundle yet. When it is briefed, it must declare `Conflicts with: 240` (or
  `Depends on: 240`). This brief does not declare the reverse edge on an id with no
  bundle (NEEDS-HUMAN: confirm when #238 is briefed).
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
  - The next contract version (2 on child-1's base) in `src/autobook/contracts.py`: a `trade_evidence` flag on each
    candidate, and a `settlement` section, both parsed and serialised under the same
    rules. The version constant is bumped by one (to 2 on child-1's base). The parser
    accepts only the current version. Tests assert through the constant, never a literal,
    because #238 also bumps it (see Ordering note).
  - The reader in `src/autobook/book/reader.py` computes both from the same single load.
  - **The four request inputs are required and have no default.** An omitted clearing or
    settlement list would silently flag fewer trades, so less would be checked. This
    child therefore updates every existing constructor and caller of the request on its
    base. On the folded base that means child-1's tests in `tests/ledger/test_existing.py`,
    and they must stay green. No pipeline caller exists there: #36, the first caller,
    declares `Depends on: 239, 240`, so it is always built after this child and builds
    its request with the four inputs (`results/issue_36/brief.md:91`).
  - The threat-model line child-1 adds to the reader paragraph
    (`.oss-scanner/threat_model.md:451-457`) also names the `settlement` section, which
    carries ledger payee and narration like the candidates. This is always required.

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

## Settled at Plan (human, 2026-12-15; carried from the parent)

The human settled the `0.00`-posting reading in the parent bundle, Settled 4
(`results/issue_35/brief.md:120-126`): "An entry whose only postings in an account are
`0.00` does not move it: it is not settlement evidence, and it does not count toward the
three-postings case." It is source-cited there to §4.4 ("every entry … that **moves** the
settlement account", `0005-beancount-ledger.md:305`).

- **Three-postings branch.** This is a deliberate reading of §18.1's "three or more
  postings" (`0005-beancount-ledger.md:3524-3527`) as three or more postings that move
  something. Three rejected rounds flagged a valid match as a trade because a zero memo
  leg was present (`results/issue_35/iteration-v1/check-review.md:9`,
  `iteration-v2/check-advisory-adversary.md:28`,
  `iteration-v3/check-advisory-adversary.md:19-21`). That sends a valid match to manual
  review on a leg that records nothing.
- **Settlement section.** §4.4 (`:305`, "moves the settlement account") and §18.1's
  settlement screen (`:3552-3555`, "every entry there") differ on an entry whose only
  posting in the account is `0.00`. §4.4's reading wins: such an entry has no posting
  that is a movement of that account. This resolves the open question from
  `results/issue_35/iteration-v3/check-review.md:5` (C1). Check judges B3 and B4 by this
  rule.

## The `trade_evidence` flag (per candidate)

The flag follows §18.1 *What other lines may not take* exactly. It is set when any of
these holds:

1. a posting moves a passed-in clearing account;
2. the entry has three or more postings that move something, and one of them moves a
   passed-in settlement account;
3. a posting is held at cost;
4. a posting is in a declared security, as `reader._securities` determines it
   (`reader.py:591-606`: `isin:`, `ofx-secid:` or `security: TRUE`). The flag **must**
   reuse `_securities`, not a detection of its own;
5. a posting has a price, and its units' and price's currencies are not both passed-in
   known currencies.

A security declaration wins over currency inference. The flag is evaluated on these
inputs only, never on `open` directives. "Moves" means a non-zero posting (child-1,
Settled 4). An entry whose only postings in an account are `0.00` does not move it, and
does not count toward the three-postings case.

## The `settlement` section (per settlement window)

This is every eligible entry dated in the window that moves the account, at any amount,
trade evidence or not, claim-blind.

Each settlement entry has the same shape as a candidate and reuses child-1's candidate
type plus the flag: claim key, content hash, review fingerprint, the entry as loaded,
net movement per account and currency, and `trade_evidence`. It has no file or line.
It therefore carries ledger payee and narration, as candidates do.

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
- **B5.** The contract round-trips. Parse refuses the previous version (constant − 1), and refuses a bool or float
  where a flag or an amount belongs.
- **B6.** A securities ledger needs no commodity directive from the caller. Parametrised
  over each marker on its own (`isin:`, `ofx-secid:`, `security: TRUE`): a posting in
  that commodity, with no cost or price, sets branch 4. A commodity with none of the
  three does not.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: Revised. (1, 2) The `0.00`-posting reading of both §18.1's
three-postings branch and the settlement section is the human's Settled 4 in the parent
(`results/issue_35/brief.md:120-126`). It is now carried here with its source, the
three rounds of findings that led to it, and an explicit "§4.4 wins over §18.1 for the
settlement section" rule for Check. (3) The base is the wave-folded branch
(`$PDCA_VERIFY_BASE`) carrying #239's accepted patch. `Depends on: 239` gates dispatch,
so no merge to `main` is needed first. (4) The harness fix is named as
Ralphovi/autobook-pdca#40, with what Do does if it is still open. It is a harness
prerequisite, so it is not an external dependency of this slice. (5) The conditional
scope is now definite. #36 always comes after this child, so it has no caller to update.
The settlement entry's shape is pinned to the candidate's, and the threat-model line is
always required. Also: #238 shares this child's files and version bump, so the order is
flagged in the Ordering note and the version is asserted through the constant. (6) B6 covers each of the three markers, and reuse of `_securities` is
required.
