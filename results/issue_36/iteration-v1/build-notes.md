# issue_36 — match-existing search and claims: build notes

Base: `44d81be` (the wave's folded branch; it carries `trade_evidence` and `bookmarks`).
Paths below are in the patched tree.

## For sign-off: one deviation from the brief

**NEEDS-HUMAN: the creator-claim condition is wider than the brief pins**
(`src/autobook/staging.py:829-849`).

The brief pins `disposition IN ('create', 'create_split')`. I added
`OR approved_account IS NOT NULL OR approved_splits IS NOT NULL`.

Why: `decide` never writes `disposition`. `DecisionColumns` has no such field
(`staging.py:387-394`) and `decide_row` updates only those columns (`staging.py:1111-1118`).
So these rows keep a non-create disposition although they create an entry:

- a `queue` row (an abstention, or "pending transfer") that the user gave an account;
- a `match_existing` row whose proposed match the user overrode with a create
  (`decide.py:398-404` clears `matched_entry`).

Under the pinned condition neither claims its entry. A second payment of that amount in the
same account would then "match" it and never be booked. That breaks the brief's own rule
("rows that created one") and AGENTS.md's "an entry is claimed for an account when a staged
row of that account created it". The added clause cannot over-claim in a way that matters:
the key is the row's own proposal ID, which no entry carries unless that row wrote it.

No store can hold such a row in `applied` today, because no writer exists (#38). If you
prefer the pinned text, delete that one `OR` line and
`test_a_row_the_user_made_a_create_claims_its_entry_too`. #38 would then have to set
`disposition` when it applies a row.

## What changed

- `src/autobook/pipeline/correlator.py`
  - `Line`, `MatchResult` (`:41-62`); `match_existing` (`:65-92`); predicate and holds
    (`:95-136`); window and bookmark (`:139-167`); `__all__` (`:25`).
  - `correlate_transfers` is unchanged (`:180-182`).
- `src/autobook/staging.py:438-440, 829-850`: creator claims; one SELECT, so at most one
  tuple per row by construction.
- `tests/test_skeleton.py:27`: `IMPLEMENTED`.
- `tests/test_match_existing.py`: new.
- Docs, beyond the brief's scope list. AGENTS.md requires the architecture doc to stay
  current, and the T2 check asks for the threat model:
  - `05-building-block-view.md:837-850` (new paragraph), `:1451-1453` and `:1572-1575`
    (both said "correlation is not built").
  - `.oss-scanner/threat_model.md:87-88, 361-372`: it called the correlator a stub.

## Choices the brief left open, or did not cover

1. **Identical copies of a claimed entry queue** (`correlator.py:117`). Two entries with the
   same fields share one content hash. If one row claims that hash and two entries carry it,
   removing "every entry claimed" leaves no candidate, and classification could create a
   third booking. Matching it would give two rows one claim key, which `decide` refuses. So
   it queues "ambiguous match". This is one condition more than the brief's table.
2. **A claim also matches by content hash** (`_keys`, `:170-173`), so an entry matched by
   hash stays claimed if it later gains an `autobook-id`.
3. **Skipped and rejected lines claim nothing within a call** (`:90`). Such a line and a
   later pending line can both get the same entry back; only the pending one claims it.
4. **Multi-currency source with no candidate gives no match, not queue.** The hold is read
   like the other four, as stopping a match, in line with your answer to Open question 1.
   #232 must still never pre-mark these lines (proposal 0005 §7).
5. **Missing search raises `ValueError`** (`:156`). "No match" for a window nobody asked
   about would book a line twice. The function accepts any search that covers D±5 and
   filters to D±5 itself. Exact-equality lookup was rejected: it would force every caller to
   reproduce the window to the day.
6. **`Line` is its own type**, not `staging.ProposalRecord`. The writer (#38) does not read
   staging, and would have had to invent `DecisionColumns` to call the search.

## Left open (not this slice)

- #229's residue: `decide._check_claims` still drops a creator claim for a creator row
  decided in the same file. PR text must say `Refs #229`, never `Fixes`.
- A creator row that is `unverified` in the **same** account and currency removes its entry
  from the candidates, so that line gets no match. §8.2 says such an entry also queues every
  create whose screen it enters. That screen belongs to apply (#38) and is not built.
- #232 should not search rows that are already `applied` or `unverified` creators: the
  search would offer them a second entry.

## Red to green

Runner: `engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` set to the Do output directory.
In this sandbox the instance `.venv` is read-only, so its dependency-sync lock cannot be
written. I set `PDCA_DEPS_STAMP` to a copy of the recorded stamp in the output directory;
the dependency list was unchanged, so nothing was installed. The C4-verify gate run by the
driver needs no such setting.

- Fix applied: 45 passed.
- Production hunks reverted: 39 failed, 6 passed. The new-search cases fail with
  `AttributeError` on `correlator.Line`; the claim cases fail on their assertion
  (`assert [] == [(...)]`).
- `engine/nox.sh gate` on the final tree: fmt, lint, `mypy --strict`, 3330 tests, licences,
  typos, docs all pass. Only Python 3.14 is installed here, so the other versions did not run.
- T2 threat-model check: pass. gitleaks over each changed file: clean.

## Refuting the test

**(a) Genuine red? Yes.** Reverted as above. Because most reds are `AttributeError`, I also
broke each rule on its own, with the rest in place. All 14 breakages were caught: bookmark
filter, window filter, claim subtraction, leftover copy, in-call claim, released lines
claiming, sort order, each of the five holds, the saved-destination clause, and the creator
statuses.

The non-regression guards are green before and after, as intended:
`test_a_matched_rows_claim_is_what_it_was` (criterion 8b) and
`test_a_create_that_wrote_nothing_yet_claims_nothing`.

**(b) Production path? Yes.** Lines are admitted by `cli.main(["propose", …])`, statuses
are set with `Store.decide_row`, `existing` comes from `reader.read(...).existing(...)`, and
the claim refusal goes through `decide.load_facts` and `decide.record`. Nothing is mocked.
One exception: `disposition` is set with SQL, because no store method writes it yet.

**(c) Fixture includes the fault? Yes.** The ledger holds the entry that must not be taken:
the claimed one, the one before the bookmark, the one outside the window (with the caller
asking for a wider window), the duplicate ID, the two-currency and trade entries. Claiming
rows are real staged rows.
