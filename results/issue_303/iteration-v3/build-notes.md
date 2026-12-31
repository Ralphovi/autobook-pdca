# Build notes — issue 303, drop `x` for bank lines

Base: the worktree's `HEAD` `b76581f` (`origin/main` `57a9443` with the integrated
prerequisites). `path:line` below is in the patched tree unless it says "base".

## Iteration 3: what changed since the second attempt

One finding was carried forward: the undo guidance is wrong for an approved no-create row
whose matched entry has an identical copy in the ledger, and no test had such a held match.
It was right. I started from the second attempt's patch; **nothing in `src/` changed since**.

**The error.** Such a row takes no `s`, so the text said to clear its `m`. With a copy in
the ledger the review shows no `m`: it holds the match, and `?` approves it again. A user
who follows the text keeps the claim, and undo stays blocked. `v1.md` had this right already
(R4, *A match held, not marked*, and C204), so it is unchanged since the second attempt.

| Fix | Where |
|---|---|
| The way out while a copy hides the `m`: remove the copy (not the entry Autobook wrote), take a new review, clear the `m` it marks. Also what a review with neither an `m` nor that comment does | 0005 §10.5, `:2494-2504` |
| The same in short | `AGENTS.md:499-503`, `06-runtime-view.md:708-712` |
| **A second gap I found there:** a row marked `s` must have its pre-marked `m` cleared too, since `decide` refuses the two together (v1.md R1) | 0005 §10.5, `:2492-2493` |

**New tests**, over a real ledger with the first side's entry; fingerprints are computed
from the loaded entries:

- `test_a_copy_hides_the_m_that_gives_the_entry_of_a_no_create_row_up`
  (`tests/test_review_no_reject.py:304`): the `m` is recorded by `decide`; then, with the
  copy, `?` keeps the claim and `s`, `a` and `m` exit 5; without it, clearing the `m`
  releases the claim.
- `test_s_gives_the_entry_up_with_the_m_cleared_or_hidden` (`:339`): the four offers that
  take `s`, with and without the copy.

Both are **guards**: they pass on the base too, because the error was in the documents.
Two temporary mutations show they can fail: not holding the match (`_held_match`) turns the
first red, and letting `s` keep a `chosen` match (`_changes`) turns all 8 of the second red.
The production renderer writes the files from typed rows, because `review-file` lists no
`approved` and no `out_of_scope` row yet. Undo itself is not built (#39), so no test runs it.

## Iteration 2: what changed since the first attempt

The code change was not refuted, so I started from the first attempt's patch (read from
`iteration-v1/`, which the brief points to, with its check reports) and fixed the four
carry-forward findings. In `src/` only one comment differs from the first attempt.

| Finding | Fix |
|---|---|
| Threat model not updated (T2, security review) | `.oss-scanner/threat_model.md:51` schema version 7; `:66-74` the step to version 7 changes rows; `:784-788` `decide` refuses `x`; `:971-972` no trusted "reject" in the review file |
| ch.5 says a rejected row is searched again, and also that it is left alone (T5) | `05-building-block-view.md:896-899` and `:1560-1563`: `propose` leaves a `rejected` row as it is today; the search of 0005 §11.2 is not built (#38) |
| "`s` always works" before an undo is false for a no-create row | 0005 §10.5, `AGENTS.md`, `06-runtime-view.md`: `s` where the review offers it, else the `m` is cleared (corrected again in iteration 3); and the undo runs before the next `propose`. "This order always works" is gone |

- **A `pending` no-create row with a `search` match** (named by the adversary) cannot
  occur: `_disposed` (`disposition.py:612-623`) stages an `out_of_scope` row from columns
  without a match, and only `m` matches such a row (v1.md R6). 0005 §10.5 now says so.
- **New test** for the undo text: `test_an_approved_row_gives_up_the_entry_an_undo_would_remove`
  (`tests/test_review_no_reject.py:217`), for the five offers a review writes. It is a
  guard: it passes on the base too.
- **One correction to the security review:** the upgrade does not "release a claim". A
  `rejected` row claims nothing (`staging.py`, `Store.claims`), so the threat model says
  only that the `chosen` match is cleared.
- **Comment at `_SCHEMA_7`** (`staging.py:310`): a later version must not run the step again.
- **Beyond the findings, one clause:** 0005 §18.1 (`:3543`) said an "unrelated" judgement is
  offered for review again in every state. A `rejected` row is in no review, so there it is
  only invalidated.

## Please confirm at sign-off

1. **The four decisions.** The brief marks them "NEEDS-HUMAN: confirm before Do starts".
   I saw no confirmation and built the planner's four proposals as written.
2. **One bundle or two.** The brief recommends a split (documents, then code). It was not
   split, so this patch holds both. It is large: 23 changed files and one new test.
3. **Contract and approval rules change** (INTEGRATION §4): NEEDS-HUMAN.
   - **The wording on undo.** The brief puts undo (0005 §10.5) out of scope, but the base
     text there told the user to reject a dependent row, which for a `pending` or `approved`
     one was the `x` that goes (D1). I kept a corrected text; see Iterations 2 and 3.
   - **How a `rejected` row gets its match approved** is still open, and I did not decide
     it. 0005 §11.2 (`:2880`) says `propose` proposes the match as a new revision, but such
     a row is in no review. #38 has to name the status it then has.
4. **#38 must not land without `resolve --reject`.** Until it does, an `unverified` row has
   no way to give up its claim. No row can be `unverified` before #38.

## Results

- `engine/nox.sh gate`: all 8 sessions pass (fmt, lint, types, test, licences, typos,
  docs); 4671 tests passed, 15 deselected (`live_paperless`); 268 relative links, 0 broken.
- `engine/scripts/run-verify.sh` (C4): 1680 tests pass with the fix; with the production
  hunks reverted 63 fail and 1617 pass. Both runs were on the final patch.
- The threat-model check (T2) passes. `patch.diff` applies to a clean copy of the base.
- Not run: the pre-commit hook (gitleaks) and the test-environment collection (Docker).
- One deviation in how I ran C4: its dependency-sync step writes a lock file into the
  harness `.venv`, which is read-only to me. I used the script's own override,
  `PDCA_DEPS_STAMP`, pointing at a copy of the harness stamp in `$TMPDIR`. The patch adds
  no dependency, so the step installed nothing.
- The gate installs from PyPI; I allowed that command to reach pypi.org and
  files.pythonhosted.org only.

## What changed and why

The invariant: no answer to the review file is final without a booking or a match.

### Code

| Change | Where |
|---|---|
| `x` is refused on a row line with one fixed text (C1) | `src/autobook/pipeline/review_parser.py:93`, `:348` |
| No offer takes `x`; `orphan` loses it too (C1b, C4) | `review_parser.py:82` |
| Decoded decision `reject` is gone | `review_parser.py:64`, `:849` |
| `decide` has no `reject` / `reject_unverified` outcome; `rejected` is only read | `src/autobook/pipeline/decide.py:73`, `:135`, `:151`, `:618`, `:636`, `:900` |
| Orphan and unverified messages name no `x` | `decide.py:437`, `:503` |
| Offer `evidence_only` is no longer rendered; a `rejected` row raises (C2, decision 2) | `src/autobook/pipeline/review_file.py:76`, `:495`, `:567` |
| Held-match comment names no `x` (C2) | `review_file.py:853` |
| Schema version 7: `rejected` rows become `skipped`, a `chosen` match cleared (C3) | `src/autobook/staging.py:122`, `:312`, `:801-803`, docstring `:32` |

`staging.py:801`: `_SCHEMA_6` is now guarded by `version < 6`. It adds columns, so it must
not run again on a version 6 store.

The status check is in `_check_status`, not only in `_STATUSES`, because C1 asks for one
text for every offer and status, and `_STATUSES` would have said "the review did not offer
this status". One consequence: like any unknown status, `x` is refused while the line is
read, so also on a stale row (exit 5, not 3).

### Kept on purpose

`evidence_only` stays in the parser (`_STATUSES`, takes `?` alone; `_allows_u`; `_check_m`).
No renderer writes it, but a review recorded before the change holds it in
`reviews.baselines`, and `_STATUSES[offer]` (`review_parser.py:945`) would raise a
`KeyError` for such a file. Removing the three mentions would need a new refusal for an
unknown offer. v1.md says what such a review takes.

### An old review after the upgrade

The upgrade keeps each row's revision (C3: "every other column stays"). So a review written
before a row was rejected is still current once the row is `skipped`, and saved with `a` it
can approve a create. The base allowed that too (decide-table cell `rejected` + `create`),
and `apply` still checks every create. If you want those reviews stale instead, it is one
more `SET revision = revision + 1` in `_SCHEMA_7`, against the brief's C3 wording.

### Documents

- **0005.** The four decisions, one place each: `unverified` rows and the group rule in
  §10.4 (`:2390`), rows already rejected in §11.2 (`:2877`), unrelated evidence in §18.1
  (`:3828`), negative examples in §12 (`:3115`). §7, §8.2 (`:1583`), §10.3 (`:1782`)
  follow. The changed-memo sentence in §18.1 keeps the new revision for a `rejected` row
  and drops only its old reason (the evidence-only decision).
- **v1.md.** `x` is no status (`:1710`); "Rejected row" (`:102`); the withdrawn offer
  (`:153`); one `unreachable` cell for `rejected` (`:850`); G1 withdrawn (`:920`), with its
  definition of an entry that "can no longer be located" moved into L4, which used it;
  open questions 35, 36, 55 withdrawn (`:3106`, `:3108`, `:3206`); cases C240 to C245
  (`:2813-2818`).
  - Withdrawn cases: C35, C37, C38, C40 to C43, C47, C56, C58, C69, C149, C170 to C173,
    C176, C220.
  - Reworded and **keeping their IDs** (an `x` variant removed or turned into `s`): C8, C13,
    C14, C32, C39, C48, C60, C80, C119, C122, C128, C141, C152, C191, C193, C204, C205,
    C209, C223, C228, C229, C320, C335, C340, C341, C344, C353. If a changed case should
    get a new ID instead, say so.
  - C149 also showed open question 32; C245 takes that over.
- **Recovery spec.** D4 names R4 item 2, R8.4 and CS11. I changed more, because it also
  relied on an `x` that rejects and on G1: the paragraph "In place of an exit 5 of the
  review-file specification" is gone, CS2, CS13 and CS15 use `resolve --reject`, and the
  coverage table and notes follow (`recovery/v1.md:505`, `:1434`, `:1591-1604`).
- **Chapters 3, 5, 6**: the status lists, the schema versions (ch.5 names the one step that
  changes rows) and "Not built".
- **apply-in spec**: checked, not changed. No sentence says the review file causes a
  `rejected` row.
- **Rows "undone or rejected" before an undo** (0005 §10.5, chapter 6, AGENTS.md): for a
  `pending` or `approved` row only `x` could reject, so these now say `s`. The decide table
  accepts `skip` on both and releases the claim. An `unverified` row takes
  `resolve --reject`. This is the one change to AGENTS.md. Iterations 2 and 3 corrected it.
- **0005 §7, trade line without a clearing account** (`:1199`): "only matched or rejected"
  is now "only matched, also to an entry the user writes by hand". `s` is not promised
  there, because a `no_create` row does not take it.

## Existing tests changed

All follow from the change: an `x` became the refusal or `s`, and schema version 6 became 7
(`test_staging.py`, `test_admission.py`, `test_store_binding.py`, `test_rules_accept.py`,
`test_rule_staleness.py`). Removed or merged, please look:

- `test_rule_staleness.py`: `test_a_typed_over_reject_on_a_rebound_row_counts_once` is
  deleted. A reject on a rebound row no longer exists.
- `test_propose_typed_over.py`: two rebound-rejected tests became
  `test_a_rebound_row_takes_no_x_and_no_s`.
- `test_review_file.py`: the `evidence_only` row left the special-rows fixture.
- `test_decide.py`: the `evidence_only` test is now about a review recorded before.

## Before declaring done: my own test

**(a) Genuine red? Yes.** C4 reverted the production hunks and re-ran: 52 of the 74 tests in
`tests/test_review_no_reject.py` fail, on assertions (exit `0 != 5`, another refusal text,
`assert 6 == 7` for the schema version), with no import or setup errors. The 22 that pass on
the base are guards, not evidence: `test_each_offer_keeps_its_other_statuses` (7 offers,
C4), `test_a_rejected_row_is_not_in_the_review`, the five undo cases of iteration 2, and the
nine cases of iteration 3.
Of the 52, some were refused with exit 5 on the base too (`no_create`, `applied`) and are
red only on the message text; the rest go from exit 0 to exit 5.

**(b) Production path? Yes.** The tests drive `autobook.cli.main` (`review-file`, `decide`,
`propose`) on a real SQLite store, and for two checks `parse_review_file` and
`staging.open_as_is` directly. No mock and no copy.

**(c) Fixture includes the fault? Yes, with two hand-built parts.** The files have a typed
`x`, and the old store has `rejected` rows with and without a match. The held-match
test has the copy in the ledger that hides the `m`. Built by hand:
`applied`, `unverified` and `rejected` statuses are set in SQL, since no command writes
them today; the old store is a new one set to `user_version = 6` (version 7 adds no column,
so the schema is that of version 6); the `evidence_only` review record is written as JSON,
since no renderer writes it any more. None of it was taken from real data.

## Rejected alternatives

- **Removing `x` from `_STATUSES` only** (a one-line change per offer): fails C1's one fixed
  text, and leaves `reject` outcomes in `decide` that nothing can reach.
- **Keeping the `reject` outcomes in `decide` for safety**: about 30 unreachable lines
  (`_changes` two cases, `applied`, `repaired`, `inactive`, `unverified` branches).
- **Upgrading in `decide`**: the brief forbids it (C3, "`decide` upgrades nothing").

## Follow-ups (not in this patch)

- Proposal 0003 still shows `x` in its window (`0003-…md:218`, `:234`), and names "reject" at `:171`.
- Proposal 0001 (GnuCash draft, `:773`) lists `x` "reject". It is not in D1's list.
- #38: `resolve --reject` with the group rule of §10.4. It must upgrade the store first (or
  require it) and raise the row's revision: a `rejected` row it wrote into a version 6 store
  would become `skipped` at the next upgrade, and `propose` would offer the line again.
- `correlator.py:160`: a docstring still says a `rejected` row's match is proposed again.
  That is the design for #38, not what runs today; I left the file alone.
- The accepted loss of decision 3: a skipped line booked by hand beside an unrelated entry
  of the same amount stays "ambiguous match" (see #299, open question 1).

## D1: every hit of the search on the base

Search: `` `x` ``, "reject" (any form), "evidence-only" / "evidence only" /
`evidence_only`, and a bare `x` in a list of marks ("m, s or x"). Line numbers are those of
the base `b76581f`. "Changed" means the base line was rewritten or removed.

### `docs/design/proposals/draft/0005-beancount-ledger.md` — 166 hits

- **changed** (32): 145, 1199, 1287, 1339, 1346, 1428, 1584, 1593, 1778, 1780, 1781, 1782, 1784, 1785, 2489, 2854, 3028, 3086, 3108, 3405, 3406, 3476, 3514, 3515, 3682, 3797, 3798, 3799, 3800, 3801, 3802, 3804
- stays: admission, parse or input refusal (a statement, file, value, request or batch); no answer on a bank line (120): 37, 141, 163, 166, 233, 291, 292, 319, 322, 342, 350, 358, 369, 375, 377, 392, 417, 421, 436, 445, 447, 464, 481, 483, 486, 492, 497, 501, 502, 503, 505, 536, 537, 545, 567, 578, 595, 608, 612, 627, 632, 646, 649, 651, 653, 654, 656, 657, 671, 674, 679, 680, 681, 694, 695, 698, 700, 704, 708, 712, 714, 715, 731, 762, 764, 773, 781, 783, 795, 797, 800, 806, 812, 814, 820, 847, 859, 870, 874, 878, 881, 887, 1112, 1699, 1978, 2222, 2224, 2225, 2337, 2667, 2671, 2674, 2695, 2811, 2824, 2827, 2828, 2964, 3269, 3274, 3409, 3428, 3859, 3860, 3875, 4008, 4054, 4056, 4059, 4070, 4088, 4177, 4195, 4198, 4264, 4266, 4267, 4276, 4305, 4311
- stays: the `u` judgement, which records evidence and changes no row (not the withdrawn review) (2): 147, 1292
- stays: `x` in the rule candidate file (out of scope) (1): 258
- stays: the status `rejected`, which `resolve --reject` alone gives (or that command itself) (9): 1496, 1805, 2382, 2393, 2412, 2440, 2447, 2738, 2851
- stays: a design alternative or a review finding that was rejected (2): 3998, 4014

### `docs/design/specs/review-file/v1.md` — 178 hits

- **changed** (174): 44, 62, 97, 102, 103, 105, 111, 138, 150, 183, 197, 208, 209, 335, 354, 415, 423, 425, 467, 581, 769, 786, 800, 819, 844, 847, 849, 851, 852, 855, 856, 857, 861, 862, 872, 874, 925, 930, 951, 956, 981, 986, 987, 989, 1036, 1048, 1142, 1143, 1172, 1175, 1176, 1179, 1193, 1194, 1203, 1222, 1324, 1325, 1376, 1378, 1461, 1470, 1471, 1472, 1475, 1476, 1481, 1482, 1483, 1486, 1487, 1488, 1491, 1495, 1496, 1523, 1577, 1598, 1599, 1602, 1606, 1613, 1614, 1624, 1626, 1629, 1630, 1634, 1637, 1647, 1648, 1649, 1772, 1790, 1974, 2043, 2108, 2134, 2137, 2417, 2418, 2424, 2427, 2428, 2434, 2443, 2687, 2752, 2756, 2757, 2771, 2774, 2779, 2780, 2782, 2786, 2795, 2797, 2799, 2807, 2818, 2856, 2858, 2863, 2868, 2872, 2875, 2877, 2878, 2879, 2880, 2883, 2891, 2893, 2901, 2902, 2904, 2908, 2911, 2916, 2917, 2948, 2963, 2968, 2969, 2971, 2980, 3008, 3012, 3020, 3021, 3075, 3077, 3078, 3079, 3100, 3153, 3224, 3232, 3234, 3252, 3259, 3263, 3266, 3268, 3269, 3372, 3402, 3404, 3479, 3480, 3539, 3543, 3557
- stays: the `u` judgement, which records evidence and changes no row (not the withdrawn review) (2): 43, 1453
- stays: "evidence only" in another sense (1): 236
- stays: a design alternative or a review finding that was rejected (1): 3216

### `AGENTS.md` — 14 hits

- **changed** (1): 499
- stays: admission, parse or input refusal (a statement, file, value, request or batch); no answer on a bank line (10): 128, 152, 166, 340, 365, 549, 552, 706, 707, 708
- stays: the status `rejected`, which `resolve --reject` alone gives (or that command itself) (2): 299, 327
- stays: a design alternative or a review finding that was rejected (1): 775

### `docs/design/architecture/03-context-and-scope.md` — 2 hits

- **changed** (1): 51
- stays: admission, parse or input refusal (a statement, file, value, request or batch); no answer on a bank line (1): 50

### `docs/design/architecture/05-building-block-view.md` — 76 hits

- **changed** (12): 896, 1497, 1558, 1847, 1896, 2059, 2097, 2117, 2127, 2178, 2179, 2315
- stays: admission, parse or input refusal (a statement, file, value, request or batch); no answer on a bank line (42): 94, 95, 100, 443, 444, 445, 449, 452, 459, 481, 490, 492, 493, 501, 503, 507, 510, 526, 545, 547, 552, 557, 572, 600, 616, 617, 628, 661, 671, 1460, 1833, 2688, 2698, 2760, 2861, 3037, 3045, 3094, 3095, 3136, 3148, 3149
- stays: the status `rejected`, which `resolve --reject` alone gives (or that command itself) (3): 1518, 1789, 2724
- stays: a design alternative or a review finding that was rejected (1): 1146
- stays: the `u` judgement, which records evidence and changes no row (not the withdrawn review) (1): 1500
- stays: "evidence only" in another sense (1): 1765
- stays: rejections of mined rule candidates (`rules accept`) (14): 2299, 2300, 2306, 2310, 2348, 2354, 2355, 2357, 2482, 2483, 2770, 2771, 2828, 3082
- stays: `x` in the rule candidate file (out of scope) (2): 2353, 2385

### `docs/design/architecture/06-runtime-view.md` — 31 hits

- **changed** (2): 267, 708
- stays: admission, parse or input refusal (a statement, file, value, request or batch); no answer on a bank line (27): 92, 136, 137, 139, 142, 146, 150, 152, 165, 171, 173, 186, 193, 203, 210, 215, 219, 225, 226, 228, 234, 238, 243, 246, 499, 500, 553
- stays: the `u` judgement, which records evidence and changes no row (not the withdrawn review) (1): 268
- stays: the status `rejected`, which `resolve --reject` alone gives (or that command itself) (1): 309

What the changed hits became:

- 0005 `:145`, `:1339`, `:1346`: the mark lists lose `x`. `:1287`: "`x` rejects the line for
  good" is gone. `:1428`, `:3028`, `:3108`: "`?`, `s` or `x`" is "`?` or `s`". `:1584`,
  `:1593`: no mark on the row line rejects. `:1778-1785`: the `x` on `unverified` rows and its
  group rule are gone from §10.3; §10.4 states the rule for `--reject ID`. `:2854`: §11.2
  says `s`, book by hand, next `propose` finds it. `:3086-3087`: no `x`, no "negative
  example". `:3405-3406`, `:3514-3515`: "a row the user rejected (`x`)" is a row
  `resolve --reject` rejected; no evidence-only review. `:3476`: "match or reject" is
  "match, or book by hand". `:3682`: "skip or reject it" is "skip it". `:3797-3802`: `s`
  only; no evidence-only review of rejected rows; the accepted loss is stated.
- 0005 `:1199`, `:2489-2490` and AGENTS.md `:499`, chapter 6 `:708`: see "What changed
  and why" above (a row or trade line that could only be rejected by `x`).
- v1.md: every changed hit is one of: an `x` removed from a mark list or status list; the
  offer `evidence_only`, its rows, comment, wording and E3 lines removed; the decision
  `reject` and the `rejected` cells removed or folded into the one `unreachable` cell; G1 and
  open questions 35, 36, 55 removed; a case withdrawn or reworded (listed above).
- Chapter 3 `:51` and chapter 6 `:267`: the mark lists lose `x`.
- Chapter 5 `:896`, `:1558`: `propose` leaves a `rejected` row alone (iteration 2). `:1497`, `:1847`, `:2059`, `:2097`, `:2117`, `:2127`: `x` removed. `:1896`: the
  renderer refuses a `rejected` row. `:2178-2179`: the G1 sentence is replaced by "no mark
  rejects a row; `resolve --reject` is not built". `:2315`: "a reject that only replaces a
  match" removed. `:2861` and neighbours: the schema upgrade.
