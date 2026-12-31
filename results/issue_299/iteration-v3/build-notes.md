# issue_299: candidate lines and chosen match (build notes, iteration 3)

Base: `62a292a`. `path:line` refers to the tree with `patch.diff` applied. Nothing is committed
or pushed.

**Input.** Besides the brief I read `iteration-v2/`: its `patch.diff`, `build-notes.md` and
`check-*.md`. The carry-forward cites lines that exist only there and cuts several findings
short. No finding rejected the approach, so this patch is that one with the defects fixed. I
did not build from `deferred-findings.json`.

**First checks of the brief:** the base's `propose` writes `matched_entry` and proposes a row
again from its `human_correction`; `v1.md` holds C227 and C230.

## The carry-forward, point by point

`rf` = `src/autobook/pipeline/review_file.py`, `co` = `src/autobook/pipeline/correlator.py`.
Tests are in `tests/test_review_candidates.py` unless named.

| Finding | What changed | Test |
|---|---|---|
| A valid 111-digit posting stopped the whole queue | an amount is refused only if it is longer than a line of the file can be; the old bound was 100 digits (`rf:1102`) | `:1524` (111 to 5001 digits, beside an unrelated row, saved back), `:1549` (9001 digits still refused, named as the cause) |
| "`m` confirms it" where G2 refuses that `m` | the ledger read says which entries the row can take now: the identity is in the whole ledger once and no other row claims it (`co:854`). All comments that promise `m` use it (`rf:660`) | `:513`, `:537`, `:747`, `:1238` |
| Sent to `propose` for ever: trade line, source not configured | each has its own way out (`rf:686`) | `:384`, `:398` (follows the advice to an approval) |
| No warning for entries on `e` lines | new comment (`rf:710`) | `:657`, `:672`, `:685` |
| `review-file`'s owned-file check untested | the code was right (`src/autobook/cli.py:643`) | `tests/test_store_binding.py:348` |
| Claim per account and currency untested | the code was right | `:490` |
| Lost match with an own account typed over untested | the code was right | `:1028` |
| `queued` and `typed_over` end an approval, untested | the code was right | `:1305` |
| G3's exception, finer conditions (C233, C234) untested | the code was right | `:1167`, `:1193` |

Chapter 5 (*Entries under a row*) and the threat model say the same. The threat model had
claimed a warning that did not exist for `e` lines.

## Choices in the fixes

- **The `e` comment is always written** where `a` would create, also beside "queued: transfer
  amounts disagree". The security review suggested leaving it out there. But `propose` queues
  no row for an entry found only in the destination account, however early it was booked, and
  the pairing gives the same reason text for two *lines* that disagree. So the reason does not
  prove that this entry was told of.
- **The advice to run `propose`** now says that it matches the row "if no other fits". With two
  entries that fit, `propose` queues the row as ambiguous.
- **`m` only on some lines.** Where one entry can be taken and another has a copy, the comment
  adds "where the ledger holds no copy of it". I did not list line IDs: with hundreds of
  candidates that comment could pass the line limit and stop the review.

## Please judge these at sign-off

1. **A small departure from the specification, R3.** An amount of more than 640 digits is
   recorded as `units` also where it is whole cents; R3 gives such an amount as integer
   `amount_cents`. Python refuses to read or write longer integers as text where its limit is
   set that low (the default is 4300), and JSON goes through that limit. The file looks the
   same either way. Beancount refused the 3001- and 8301-digit literals I tried, so in practice
   only a product or a plugin gives such a number.
2. **An amount longer than a line still ends the whole review** (R7, *A file over a limit*).
   Leaving the entry out would bind an approval to less than the ledger holds.
3. **An entry that moves one account by several postings summing to over 100 digits** still
   fails the reader's request, as the base documents in chapter 5. I left that alone.
4. **The interim "already in the ledger" comment stays in one case:** the matched entry is in
   the ledger and no `m` line shows it. The brief says the candidate line replaces the comment;
   here there is no line.
5. **No "may be this line" comment where another row claims every matching entry.** That is the
   second payment of the brief's open question 4.
6. **Own-account edits take another `propose`** (criterion 10), since every review now records
   what it searched. This is the largest change for existing flows.
7. **`review-file` loads the ledger inside `BEGIN IMMEDIATE`**, as `propose` does, so a slow
   ledger holds the store lock.
8. **Very many candidates** count towards the 4 MiB limit. The security review measured the
   refusal at about 230 equal lines beside 230 equal entries and suggests a tracking issue.
9. **PR #333** changes the same blank-description condition in the renderer, per the review.
   I did not look at it.

## Changes to existing tests

As in iteration 2; the only one added is the owned-file test in `test_store_binding.py`.

- Tests that run `review-file` with pending rows get a configuration and a ledger.
- Assertions on the interim comment now assert the candidate line.
- **`before_searches`** (`test_propose_classify.py`) empties a review's `baselines`, to model a
  review written before this change. Gate and typed-over tests that need an own-account edit
  approved at once use it, so they no longer cover the reviews written today. Look at this most
  closely.
- `test_propose_typed_over.py`: `searched()`, which faked the record with SQL, is gone, and
  `approved_at_once` now expects `pending`.

## Ruled out

- **`decide` searching again to build the approved set**: it would bind entries nobody saw.
- **`propose` staging the candidates**: stale after any edit of the ledger (C222, C225).
- **Refusing the `a` instead of warning**: criteria 2 and 4 and 0005 §8.2 want it accepted.

## Refuting the test

**(a) Genuine red?** Yes. `run-verify.sh` reverted the production hunks: **96 of the 101 tests
of the new module failed**, and all 101 pass with the patch. The five that pass on the base are
guards: criterion 13, the two empty-queue cases, the kept "already in the ledger" comment, and
the pre-marked row left out. Over all test modules the script counts 656 of 1323 failed; most of
those are existing tests that now pass `--config` to a `review-file` without that option, so
they prove little. The owned-file test is red on the base for that reason too; its mutant below
is the better evidence.

I also broke each new or untested rule alone, 24 mutants, among them those the adversary named.
21 failed the tests at once. Three survived (`any` for `all` in G3's exception, the count of
entries on an `m` line, the `e` comment on a row whose `a` is refused); I added cases for them,
and all three now fail.

**(b) Production path?** Yes: `autobook.cli.main` with the real Beancount loader and the real
SQLite store, nothing of Autobook mocked. SQL sets what no command writes: `proposed_account`
for G3 (the brief asks for it), another row's later claim, an `applied` row with its hash, and
criterion 12's approved row, whose review the production renderer writes. Criterion 13 calls the
renderer for its comparison.

**(c) Fixture includes the fault?** Yes. The ledger holds the second candidates, copies inside
and outside the window, claimed and bookmarked entries, and the oversized amounts. Entries are
added, edited, deleted, copied or bookmarked **after** `propose` or after the review was written.

## Checks run

- `engine/nox.sh gate` on the final tree: `fmt`, `lint`, `types`, `test-3.14` (4545 passed, 15
  `live_paperless` deselected), `licences`, `typos` and `docs` all passed.
- `engine/scripts/run-verify.sh`: C4 PASS. The instance's `.venv` is read-only to me, so I set
  the script's `PDCA_DEPS_STAMP` to a copy of the stamp; the dependencies were unchanged and
  nothing was installed.
- `gitleaks`, the target's commit hook, finds nothing in the patch.
- Not run: Python 3.11 to 3.13, and the container collection (`C4-testenv-collect`).

## Known gaps (not built here)

- `out_of_scope` rows are not listed; `u` is refused (#127).
- The second search before writing (#38) and the version gate (#46).
- `decide.record` (typed decisions, no caller in `src/`) has no ledger, so it applies neither G4,
  G3's exception nor the ledger half of G2.
