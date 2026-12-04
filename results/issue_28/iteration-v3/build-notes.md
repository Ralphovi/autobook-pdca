# Build notes: issue 28 / bill-matcher (iteration 3)

Base: `74d265b` (the folded line: #27 on top of `7f84b1d`). The start condition held:
`src/autobook/pipeline/paperless.py` and `tests/fakes/paperless.py` are both present.
#27's API matches the brief, so there is no mismatch to report. Neither `paperless.py` nor
the fake changed. Nothing was pushed and no PR was opened.

Line numbers below are in the patched tree (`$PDCA_WORKTREE`).

## Iteration 3: the carry-forward finding and the fix

**Finding (C5, iteration 2):** "Preserve abstention when an observed conflict hides a
plausible candidate." In v2, a document that the two queries returned in different
forms (retyped between them) was **dropped**, together with its checksum group. The
reviewer's replay used doc 3 (retyped from bill to credit note) plus a stable bill 7 and
a stable credit note 8, all with the same amount, date and confirmed correspondent, and
one `out` row plus one `in` row:

- In either stable state of paperless, one of the two rows is `ambiguous` with 2
  candidates.
- In v2's mixed read, doc 3 was dropped, so the rows got `linked 7` **and** `linked 8`.
  That is more links than either consistent state gives.

**Why dropping was the cause:** dropping can only *remove* candidates. Removing a
candidate turns an ambiguous row into a linked one. So dropping does not "only fail to
link". The invariant needs the conflicting document to **stay a candidate and never
pair**.

**Fix**, in `src/autobook/pipeline/bill_matcher.py`:

- `_Invoice` (`:210-220`): one checksum group, carried by its lowest document id, with
  **every** form (record and kind) that document was given in.
- `_deduplicate` (`:231-259`) no longer drops conflicting documents. It groups
  documents by `original_checksum`. The lowest id stands for each group, in all its
  forms (`:247-257`). Consumed groups are still dropped whole (`:252-254`).
- `_is_candidate` (`:288-289`): an invoice is a candidate when **any** of its forms fits
  the row (`_fits`, `:276-285`, which is v2's `_is_candidate` unchanged).
- `_row_match` (`:298`): a pair also needs `len(forms) == 1`. A conflicting invoice can
  therefore make a row `ambiguous` but never `linked` or `weak`.
- `BatchMatch.conflicts` (`:187-203`) replaces v2's `conflicts_dropped`. It is the same
  count (documents seen in more than one form), renamed because nothing is dropped any
  more.
- `BatchMatch.bills` (`:390-395`) holds only invoices with a single form. Those are the
  only ones a `doc_id` can name.

**The forms that count are the lowest id's own.** A conflicting *copy* (a higher id in
the group) changes nothing: in every state paperless passes through, the lowest id
stands for the group with its own form. Brief rule 1 says the same: the lowest document
id stands. Test: `test_a_copy_that_changed_between_the_queries_leaves_the_lowest_id_standing`
(`tests/test_bill_matcher.py:679`).

**A document returned with two different checksums** (paperless never does this) is
put in both groups (`:247-251`). Each group is then judged on its own, so the document
is the lowest id of its own group, has two forms, and never pairs. I first wrote a
union-find that merged those groups. I dropped it: in the merged group, doc 2 stood
for both and linked, whereas in the state where doc 3 has its own checksum, the row has
2 candidates. That is the same fault the finding names, in a narrower case. The
per-checksum version is 4 lines shorter, and the test (`:799-811`) is red against the
union-find version (`{'r': ('linked', 2, 1)} != {'r': ('ambiguous', None, 2)}`).

**Rejected alternatives:**

- **Keep v2 (drop the conflicting group).** This is the rejected approach, and it
  promotes links (above).
- **Raise and defer the batch.** One document would stop the whole batch, which is the
  rubric's *Failure granularity* class and goes against proposal 0002 §4.3 ("never
  block"). Iteration 1 did this, and it was rejected.
- **Count every member's forms, not just the lowest id's.** Identical copies are
  different `Bill` records (their `document_id` differs), so every duplicate group
  would become a conflict, and brief case (3) would break. I ran this as a mutation:
  4 tests fail, (3), (9) and (11) among them.
- **Compare copies field by field** (kind, total, currency, created, correspondent) and
  treat copies that disagree as a conflict. This is the deferred finding "Copies of one
  invoice that disagree are still resolved by taking the lowest id". It would change
  brief rule 1 ("keeping the lowest document id"), and that finding is held for the
  human in `deferred-findings.json`. I left the rule as the brief states it. With the
  `_Invoice.forms` structure, the change would be about 5 lines in `_deduplicate`: take
  the union of the members' forms, keyed by every field except `document_id`.

## Tests added or changed this iteration (`tests/test_bill_matcher.py`)

- `retyped()` (`:601`): builds a `RetypingReader` (`:576`, unchanged from v2) from one
  synthetic-document list per queried type. Each query sees its own state of paperless,
  whichever query runs first.
- `test_a_change_between_the_queries_links_nothing_a_stable_paperless_would_not`
  (`:643`): **the reviewer's replay, verbatim.**
  - It first asserts the two stable states as literal values.
  - It then asserts the mixed read gives `("ambiguous", None, 2)` for both rows and
    `conflicts == 1`.
  - Last, it checks that every link in the mixed read is a link in both stable states.
  - On v2's code it fails with `linked 7` / `linked 8`.
- `test_a_document_changed_between_the_queries_only_fails_to_link` (`:608`):
  - Expectations changed from `none` to `("ambiguous", None, 1)` for `paid` and
    `refunded`. The copy 4 stays unlinked, the unrelated row still links to 5, and
    `duplicates_dropped == 1`.
  - On v2's code it fails (`none` ≠ `ambiguous`).
- `test_a_copy_that_changed_between_the_queries_leaves_the_lowest_id_standing` (`:679`):
  new. It fails on v2's code, which dropped the whole group.
- `test_input_that_would_make_order_decide_or_link_again_is_not_taken` (`:769`):
  - A document given as both kinds is now `("ambiguous", None, 1)` (was `none`).
  - New case: a document given with two checksums, run over all 6 input orders.
- Field rename `conflicts_dropped` → `conflicts` in the (11) and empty-batch tests.

## Docs and threat model (kept current with the code)

- **ch.5** `05-building-block-view.md`:
  - rule 1 (`:455-466`): the lowest document stands in every form; it is a candidate
    but is never paired; a changed copy changes nothing;
  - rule 3 (`:474-477`): "given in one form only";
  - `match_batch` table row (`:436`): the count and `bills` wording;
  - new residual paragraph (`:495-500`, below).
- **ch.6** §6.4 `06-runtime-view.md`: steps 2 (`:208-212`) and 4 (`:218-220`), the same
  rule.
- **Threat model** `.oss-scanner/threat_model.md`:
  - The matcher bullet (`:72-75`) now says a changed document still counts as a
    candidate in each form.
  - New *Known gaps* entry (`:255-259`), described below.

## Not fixable here, flagged for sign-off (the deferred T5 item)

The reviewer's second replay retypes a credit note to a bill *after* the bill query
has run. Neither query returns the document, so the matcher never sees it, and the two
rows link. Within criterion 11's **exactly two** queries, nothing can detect this: the
matcher sees exactly what it sees when the document does not exist. Closing it needs a
consistent read (a third query, or a snapshot or version check in the reader), and that
changes #27's API or criterion 11. Both are outside this brief. It is recorded:

- as a residual in ch.5 (`:495-500`);
- in threat-model *Known gaps* (`:255-259`), as High once #41 writes links.

This is the T5 item "decide whether mutable Paperless data is acceptable for D3/D4",
which `deferred-findings.json` holds for the human.

## Unchanged from v2 (see `iteration-v2/build-notes.md` for the rationale)

- `BankRow`/`_check_row`, `MatcherConfig` and its checks, and `RowMatch`.
- The overflow-safe query range (`_shifted`, `:336-343`).
- The two queries per batch, the skip-count sum, and the no-query empty batch.
- `tests/test_skeleton.py:25` (`IMPLEMENTED`).
- The rest of the ch.5/ch.6/threat-model text from v2.

## Choices the brief did not spell out (bill-match conditions are NEEDS-HUMAN, INTEGRATION §4)

1. **The fifth result value, `conflicts`.** The brief lists four. A changed document
   now makes rows ambiguous without dropping anything, so #29 should be able to report
   why.
2. **`duplicates_dropped`** = distinct document ids − the number of groups' lowest ids.
3. **`bills`** excludes consumed groups and conflicting invoices.
4. Everything else is as in v2: an empty token set counts as weak; type names are
   casefolded; empty type sets are refused; bills are `(Bill, kind)` tuples.

## Self-refutation

- **(a) Genuine red? Yes.**
  - `engine/scripts/run-verify.sh` on the final `patch.diff`: C4 PASS. The red leg had
    55 of 60 failed, 0 setup errors and 0 collection errors; the 5 passes are
    `tests/test_skeleton.py`. The green leg had 60 of 60 passed. The worktree matched
    `patch.diff` afterwards.
  - Against **v2's** production `bill_matcher.py` (the rejected approach, rebuilt from
    `iteration-v2/patch.diff` into `.nox/`): the three retype tests fail on
    **assertion values**, not on the rename. The replay gives `linked 7`/`linked 8`;
    the others give `none` where the expected value is `ambiguous`, or `none` where the
    expected value is `linked 3`. The rename makes the (11), empty-batch and pure-input
    tests fail as well.
  - Mutations, each restored afterwards (`cmp` checked):
    - dropping `len(forms) == 1` in `_row_match` fails the pure-input test;
    - the union-find grouping fails the two-checksum case;
    - counting every member's forms fails 4 tests.
- **(b) Production path? Yes.** Every test calls `autobook.pipeline.bill_matcher`
  (`match_batch` / `match_bills`). The only stand-in is #27's `FakePaperless` behind
  `PaperlessReader`, as the brief asks. `RecordingReader` and `RetypingReader` delegate
  to it, choosing which fake answers each query, and re-implement nothing.
- **(c) Fixture includes the fault? Yes.**
  - The replay fixture holds the retyped document **and** the plausible stable partners
    (7 and 8) whose ambiguity v2 lost. It also asserts the stable states literally, so
    the fixture shows it actually holds the competing candidates.
  - The copy fixture retypes the non-lowest copy.
  - The pure fixture gives one document two checksums, in all orders.

## Checks run

- `nox -s fmt -- --fix`, then `nox -s gate`: all 8 sessions passed (fmt, lint, types,
  test-3.14, licences-3.14, typos, docs).
- The commit hook's `gitleaks stdin` over every changed file: nothing flagged.
- `engine/scripts/check-threat-model-touch.sh`: "security-relevant paths touched and the
  threat model updated".
- `check-testenv-collect.sh` was not re-run. It needs Docker; the module was already
  collected in v1, and this iteration only adds tests to it.

## Housekeeping

Scratch files sit in the worktree's git-ignored `.nox/`; none of them is in the patch:

- `bm_v3.py.keep` (the union-find draft);
- `bm_v3b.py.keep` (the final version);
- `base_bm.py`, `v2_bm.py`, `v2_bm_out.py` (v2's file, rebuilt);
- `v2_bm.diff`.

Iteration 2's `/tmp/x` (noted there) is untouched.
