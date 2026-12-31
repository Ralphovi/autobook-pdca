# issue_299: candidate lines and chosen match (build notes, iteration 4)

Base: `62a292a`. `path:line` refers to the tree with `patch.diff` applied. Nothing is committed
or pushed.

**Input.** Besides the brief I read `iteration-v3/`: its `patch.diff`, `build-notes.md` and
`check-*.md`. The carry-forward cites lines that exist only there and cuts several findings
short. No finding rejected the approach, so this is that patch with the defects fixed. I did not
build from `deferred-findings.json`.

**First checks of the brief:** the base's `propose` writes `matched_entry` and proposes a row
again from its `human_correction`; `v1.md` holds C227 and C230.

`rf` = `src/autobook/pipeline/review_file.py`, `co` = `src/autobook/pipeline/correlator.py`,
`de` = `src/autobook/pipeline/decide.py`, `rp` = `src/autobook/pipeline/review_parser.py`. A bare
`:line` is in `tests/test_review_candidates.py`.

## The carry-forward, point by point

| Finding | What changed | Test |
|---|---|---|
| C5: a saved split that adds up to more than 2**63 cents in one account ended `review-file` for the whole queue | such an amount is read as a whole settlement window and filtered by amount (`co:291`, `co:791`, `co:951`) | `:1264` (an unrelated row beside it; saved back) |
| T5: the comment promised `m` for a match that another row claims | the comment of a match goes by what `decide` would take now (`rf:629`) | `:554`, ordinary and offered |
| Adversary: the matched entry has gained a copy, no warning, and the refusal of `a` asks for an account | comment "the entry this row was matched to (`<line>`) cannot be confirmed now: remove its copy …" (`rf:679`). The refusal no longer asks for an account; it says that `a` does not confirm the entry (`rp:109`, `rp:860`) | `:514`, six kinds of copy; follows the advice to an approval |
| Adversary: the same with a copy of the ID outside the window | the same comment; copies are counted in the whole ledger (`co:849`) | `:514[on another day]` |
| Untested: origins `{}` | the code was right | `:1131` |
| Untested: `held_currencies()` ignored | the code was right | `:847` |
| Untested: `creatable` always true | the code was right | `:1854`, `:2013` |
| Untested: the one-currency condition of `(split)` | the code was right | `:1722[two currencies]` |
| For information: constants in `_confirming` | each is tested now | `:1854` |

## Found beyond it

- **A false promise of my own.** "Remove its copy" was also said where another row claims one of
  the two entries; the one left would then be that row's. Such a line is no longer named
  (`rf:768`), `:922`.
- **Which of several `m` lines does `a` confirm?** The comment says so now (`rf:675`), `:1145`.
- **Rows queued "the entry moves more than one currency"** or "ambiguous match" had no comment
  naming the line that takes `m`, although `review-file --help` sends the user to that comment.
  They have one now (`rf:764`), `:695`, `:718`.
- **The notice of a kept edit** now ends with the way on: run `propose` and review again
  (`de:841`), `:2171`.
- **What a ledger plugin prints must stay out of the review file.** The code was right and
  nothing tested it (`:2447`).
- Code that turned out to have no effect is gone, among it a second search of the whole ledger.

## Criteria of the brief and their tests

1 `:428` · 2 `:782`, `:790` · 3 `:806`, `:830`, `:958`, `:977` · 4 `:1036`, `:1053` · 5 `:1313` ·
6 `:1343` · 7 `:1371` to `:1510` · 8 `:1531` to `:1629` · 9 `:1678` to `:2111` · 10 `:2171`,
`:2190` · 11 `:2204`, `:2221` · 12 `:2300` to `:2368` · 13 `:2384` · 14 `:2420`, `:2431`, `:2480`

## Please judge these at sign-off

1. **The brief's open questions 1, 2, 4 and 5**, built as the brief has them: an ambiguous row of
   a one-currency source takes no `m`, except on an entry section 7 offers; `u`, `out_of_scope`
   rows and trade matches need an issue, and until it exists the PR should say `Refs #299`;
   claimed entries are shown; one slice.
2. **An account of the user's own typed over takes another `propose`** (criterion 10), since
   every review now records what it searched. This is the largest change to existing flows.
3. **"Remove its copy" is the specification's wording** (R4, C233). Where a copied `autobook-id`
   sits on a genuine second payment, the user should change the ID and not delete the entry. The
   comment does not say that.
4. **A small departure from R3:** an amount of more than 640 digits is recorded as `units` also
   where it is whole cents (`rf:1193`), because Python's limit on integers as text can be set that
   low. The file looks the same.
5. **Two amounts still end the whole review with exit 2:** one longer than a line of the file
   (`rf:1189`, R7), and an entry that moves one account by postings summing to over 100 digits,
   the reader's documented limit (`:2480`).
6. **The file grows with rows times entries**, and over 4 MiB the whole review is refused. The
   last security review saw that with about 300 equal payments beside 300 equal entries. It rated
   this Low and suggested a follow-up.
7. **The interim "already in the ledger" comment stays in one case:** the matched entry is in the
   ledger and no `m` line shows it (`rf:1359`).
8. **No comment where another row claims every matching entry:** that is the second payment of
   open question 4.
9. **`review-file` loads the ledger inside `BEGIN IMMEDIATE`**, as `propose` does, so a slow
   ledger holds the store lock.
10. **PR #333** changes the same blank-description condition in the renderer, according to an
    earlier review. I did not look at it.

## Changes to existing tests

- Tests that run `review-file` with pending rows get a configuration and a ledger.
- Assertions on the interim comment now assert the candidate line.
- **`before_searches`** (`tests/test_propose_classify.py:260`) empties a review's `baselines`, to
  model a review written before this change. Gate and typed-over tests that need an own-account
  edit approved at once use it, so they no longer cover the reviews written today. Look at this
  most closely.
- `approve_as_proposed` (`tests/test_propose_correlate.py:286`) runs `propose` and `a` again for
  such an edit.
- `tests/test_propose_typed_over.py`: `searched()`, which faked the record with SQL, is gone, and
  `approved_at_once` now expects `pending`.
- Expected texts follow the new comments and the longer notice.

## Ruled out, with the cost

- **Raise the contract's search limit** (1 line, `src/autobook/contracts.py:133`). The range is
  part of `existing`, tied to what an OFX amount can be, and `propose` shares it; a split with
  more parts would pass any new limit. The fix as built is about 30 lines in `correlator.py`.
- **Refuse such a split in the parser** (about 5 lines: one condition, one message). The finding
  is about a valid saved split, which R10 and R11 accept.
- **Other words for a copy**, such as "change its autobook-id" (2 constants, 1 condition): they
  would contradict the specification's text; see item 3 above.
- **Warn on every held row** (1 line: `may_be_in_ledger=bool(pending.match_held)`). It would also
  repeat the queue reason on rows where nothing takes `m`.
- **`propose` stages the candidates.** The brief rejects it: they are stale after any edit of the
  ledger (C222, C225).
- **`decide` searches again for the approved set.** It would bind entries nobody saw (R3).
- **Refuse the `a` instead of warning.** Criteria 2 and 4 want it accepted.

## Refuting the test

**(a) Genuine red?** Yes. With the base's `src`, **154 of the new module's 162 tests fail**, all
inside the test bodies, none in setup; with the patch all pass. The eight that pass on the base
are guards or behaviour it already had: `:545`, `:989`, `:1131`, `:1648`, `:2357`, `:2384` and
`:2420` twice. `run-verify.sh` counts 725 of 1392 over all changed modules, but many of those are
existing tests that now pass `--config` to a `review-file` without that option, so that number
proves little.

I also broke the changed code on purpose, one place at a time:

- 197 hand-written variants: 195 fail the tests. The two survivors change `known_currencies`,
  which feeds only a flag that neither command reads before #127.
- Mechanical variants of every changed condition: in the last full run 26 of 667 survived. I
  looked at each, and none changes what a command records. Most ask the ledger for more and filter
  it the same way, or change a frozen flag or a default that production always sets. The rest are
  exact limits, type checks and states that nothing sets today. After the last source change I
  re-ran only the 39 of that function; all fail the tests.

**(b) Production path?** Yes: `autobook.cli.main` with the real Beancount loader and the real
SQLite store, nothing of Autobook mocked. SQL sets what no command writes: `proposed_account` for
G3 (the brief asks for it), an `applied` row, another row's later claim, and criterion 12's
approved row, whose review the production renderer writes. Criterion 13 calls the renderer for
its comparison.

**(c) Fixture includes the fault?** Yes. The ledger holds the second candidates, copies inside and
outside the window, claimed and bookmarked entries, and the oversized amounts. Entries are added,
edited, deleted, copied or bookmarked **after** `propose` or after the review was written.

## Checks run

- `engine/nox.sh gate` on the final tree: all 8 sessions passed (4614 tests, 15 `live_paperless`
  deselected).
- `engine/scripts/run-verify.sh`: C4 PASS. The instance's `.venv` is read-only to me, so
  `PDCA_DEPS_STAMP` pointed to a copy of the stamp; nothing was installed.
- **Python 3.11 to 3.13**, the eleven changed test modules: 3.12 and 3.13 pass. On 3.11 one test
  fails,
  `tests/test_propose_classify.py::test_with_a_standard_descriptor_closed_the_rows_are_classified[error]`.
  It fails the same way with the base's `src`, so the patch does not cause it. I did not look for
  the reason.
- `patch.diff` applies to a clean copy of the base and gives the same files. `gitleaks`, the
  target's commit hook, finds nothing in it.
- **Comments against `decide`:** scratch scripts, not in the patch, build random ledgers, rows and
  later edits, and compare every comment with what `decide --check` then does. 15,400 scenarios on
  the final source gave no mismatch.
- Not run: the container collection (`C4-testenv-collect`).

## Known gaps (not built here)

- `out_of_scope` rows are not listed; `u` is refused (`de:1029`, #127).
- The second search before writing (#38) and the version gate (#46).
- `decide.record` (typed decisions, no caller in `src/`) has no ledger, so it applies neither G4,
  G3's exception nor the ledger half of G2.
- A matched row that takes `m` on another offered line does not say so.
- `record_approvals` reads every review record, and the searches are matched to the rows one by
  one, so both slow down with many reviews or rows. I did not measure it.
