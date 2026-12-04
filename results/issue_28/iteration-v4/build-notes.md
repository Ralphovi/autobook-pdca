# Build notes — issue 28 / bill-matcher (attempt 4, re-planned brief)

Withheld from the reviewer. For the human at sign-off.

Target: `Ralphovi/autobook @ main`, built on the wave-folded base `74d265b`
(`pdca-integrate: issue_27`, i.e. `main` `7f84b1d` plus #27). All `path:line` citations
are on that base, with `patch.diff` applied (the worktree `$PDCA_WORKTREE`). Files the
patch does not touch have the same lines as on `74d265b`.

Final numstat:

| File | Added | Removed |
|---|---|---|
| `.oss-scanner/threat_model.md` | 22 | 5 |
| `05-building-block-view.md` | 98 | 20 |
| `06-runtime-view.md` | 24 | 11 |
| `src/autobook/pipeline/bill_matcher.py` | 552 | 7 |
| `tests/test_bill_matcher.py` | 865 | 0 |
| `tests/test_skeleton.py` | 1 | 0 |

## Start condition: met, with no difference from the brief

`src/autobook/pipeline/paperless.py` and `tests/fakes/paperless.py` are on the base. I
compared #27's API with the brief's description of it and found **no difference**, so I
used it as shipped:

- `Bill` (`paperless.py:142-153`) has exactly the eight fields the brief names.
- `BillQueryResult(bills, skipped)` is at `paperless.py:156-161`.
- `PaperlessReader.bills(*, document_types, created_from, created_to, total_field)` is at
  `paperless.py:172-187`.
- `FakePaperless(documents, *, document_types=…, …)` is at `tests/fakes/paperless.py:40-53`.
  - It keys documents by ID (`:48`) and answers in ID order (`:69`).
  - It parses totals with the production `parse_total` (`:75`).
  - It returns `dict(skipped)` (`:91`), so `{}` when nothing is skipped.
- `SyntheticDocument` (`tests/fakes/paperless_world.py:27-44`) takes an
  `original_checksum`.

**No change to #27's module or its fake.**

## What the patch does

**`src/autobook/pipeline/bill_matcher.py`.** The stub on the base (`__all__ =
["match_bills"]`, `def match_bills() -> None: raise NotImplementedError`) becomes the
real block.

- **Records.** Frozen dataclasses that check themselves through module functions. That
  is the classifier's pattern (`classifier.py:106-140`: `IndexRow.__post_init__` calls
  the module function `_check_row`), so a subclass cannot skip the check and the matcher
  can run it again on input built around the constructor. The exact-type field helpers
  (`:82-117`) follow the classifier's (`classifier.py:76-103`).
  - `BankRow` (`:123-141`), checked by `_check_row` (`:152-164`).
  - `MatchConfig` (`:167-190`), checked by `_check_config` (`:193-209`).
    - It has no defaults.
    - Overlapping bill and credit-note names are a configuration error. They are
      compared with `casefold`, because paperless resolves names ignoring case
      (`:201-207`).
    - The associations are copied into a read-only mapping (`:190`).
  - `BillForm` (`:212-220`, `_check_form` `:223-226`).
  - `BillMatch` (`:229-242`), `BillMatching` (`:245-259`) and `BillMatchReport`
    (`:262-274`).
  - `BillMatchError(ValueError)` (`:69`), like `KnnError` (`classifier.py:64-69`) and
    `CorpusRow`'s errors (`contracts.py:105-129`).
- **The pure function**, `match_bills(rows, forms, *, config, already_linked) ->
  BillMatching` (`:486-519`).
  - `matches` is in row order.
  - It also returns `duplicates_dropped`, `conflicts` and `bills` (`:505-519`).
- **The reader function**, `read_and_match_bills(reader, rows, *, config, already_linked)
  -> BillMatchReport` (`:522-563`).
  - It checks all its input before any I/O (`:536-538`).
  - It asks `reader.bills(...)` twice, bills first (`:539-542`, `:548`), over the clamped
    range from `_created_range` (`:469-483`).
  - It wraps each bill with the kind of its query (`:554`) and sums `skipped` over both
    calls.
  - It calls `match_bills` once (`:556-563`).
  - An empty batch makes no call (`:545`).

The rules map to code like this:

| Rule | Code |
|---|---|
| 1a: group by checksum **or** document ID, transitively | `_invoices` `:297-322`. A breadth-first walk over the document–checksum graph, started from each ungrouped ID in ascending order. This gives connected components, which do not depend on input order. |
| 1b: conflicting when a document is in more than one form, or copies disagree on (total, currency, created, correspondent, kind) | `_invoice` `:331-333`, `_terms` `:291-294`. Tags and the type ID are not in `_terms`. |
| 1b: a consistent invoice is represented by its lowest ID | `:334-338`. A conflicting invoice has none. |
| 1c: consumed if any document is already linked; consumed consistent dropped, consumed conflicting kept | `:343` and `_candidates` `:381` |
| 2: a candidate through **any** form: currency, exact cents, kind for sign, inclusive window, compatible correspondent | `_candidates` `:368-398`, `_fit` `:351-359` (`None` → weak; an empty set counts as none), `_in_window` `:362-365` (on ordinals, so no overflow) |
| 3–6: exactly one candidate, claimed by one row, consistent; strong → `linked`, weak → `weak`; `doc_id` = lowest ID, linked and weak only | `_pairs` `:401-429`, claim check at `:411` |

**`tests/test_skeleton.py:25`.** Adds `"autobook.pipeline.bill_matcher"` to
`IMPLEMENTED`.

**`tests/test_bill_matcher.py`.** The new test, mapped under "Criterion → test" below.

**Docs.**

- ch.5 *Bill matcher* (`05-building-block-view.md:402-496`) states:
  - the API table, the inputs and the query paragraph;
  - rules 1–6, and each "say plainly" sentence;
  - the one-sentence refinement of 0002 §4.3 (`:475-478`);
  - the other results for #29 (`:480-483`);
  - rule 1's residual and the retyping residual (`:485-493`). The retyping one names
    only credit note → bill, with no "or the reverse".
- In *The paperless client*, the "still a stub" sentence is rewritten (`:506-507`), and
  "deduplicating bills" becomes "grouping the copies of a bill into one invoice"
  (`:526`).
- ch.6 §6.4 steps 1–6 (`06-runtime-view.md:204-228`):
  - step 1 gives the query order;
  - step 2 is "group into invoices";
  - step 3 no longer demands a confirmed association, so it agrees with the weak rule.

**Threat model** (`.oss-scanner/threat_model.md`):

- the matcher bullet (`:61-72`) says it is built but uncalled, that only `linked` is a
  link, and that copies are grouped by checksum and ID;
- input item 7 (`:139-140`) no longer says "deduplicated by original checksum";
- *Known gaps* (`:246-253`) has both residuals, deferred to staging, High once #41
  writes links.

## A correction made in the last pass

Checking these notes against the tree turned up one over-claim in my own module
docstring.

- **Before.** It said "because the amount must be exactly equal, a misread total gives
  no match rather than a wrong one".
- **Why that was wrong.** The base's own threat model already says otherwise: the
  *Document author* row lists "a misread total that links the wrong bill"
  (`threat_model.md:112`), and *Known gaps* says "A wrong bill can be linked when an
  equal-amount charge … owns it" (`:243-245`).
- **After.** The docstring (`bill_matcher.py:10-16`) says what is true:
  - a misread total usually matches nothing (0002 §4.2);
  - the matcher cannot tell it from a true one, so where it happens to fit another row
    by every rule, it links there;
  - "can only fail to link" holds except in ch.5's two residuals.
- **The same fix in the threat model.** The new bullet (`threat_model.md:67-70`) said
  "can only fail to link" while the same file's *Known gaps* entry lists two
  exceptions. It now ends "except in the two cases under *Known gaps*".

Both edits are wording only. I re-ran everything after them (see "Gates run here").

## Choices, and what I ruled out

1. **The pure function returns the counts as well.** The reader function must return
   the per-row results plus `skipped`, `duplicates_dropped`, `conflicts` and `bills`, and
   it "calls the first". So `match_bills` returns `BillMatching`, and
   `read_and_match_bills` adds `skipped` (`:556-563`). Grouping is derived once, in one
   place.
   - Rejected: `match_bills` returns only the matches, and the reader function derives
     the counts. The 15-line counts block (`:505-519`) would move rather than shrink, so
     the line count is about even. But the reader function would need its own
     `_invoices(...)` call. Every batch would then be grouped twice, by two callers that
     can drift on what an invoice is.
   - Also rejected: one result type for both, with `skipped={}` from the pure function.
     It saves the 13-line `BillMatchReport` (`:262-274`), but the pure function would
     then say "nothing was skipped" when it read nothing.
2. **`Bill` fields are not type-checked.** #27's client checks the shape at the paperless
   boundary (`paperless.py:238-291`: `_int`, `_str`, `_list`, `_listed`; a shape error
   is a `PaperlessError` and propagates). Every value a well-typed `Bill` can hold is
   handled without raising:
   - dates use ordinal arithmetic (`:362-365`, `:478-483`), and a test covers
     `date.min` and `date.max`;
   - fields are compared by equality only;
   - no money is parsed.

   I considered three ways to handle a malformed `Bill`:

   | Option | Why not |
   |---|---|
   | Raise on it | One document would abort the batch, against the brief's "no document aborts the batch". |
   | Skip it | That drops one copy of an invoice, so its twin could link. Skipping can only create links, which rule 1 exists to prevent. |
   | Mark its invoice conflicting | About 45–50 lines for a state the boundary already excludes. |

   The last option's cost breaks down as:
   - one exact-type check per field, 8 fields per `paperless.py:142-153`, about 12 lines;
   - a branch in `_invoices` that gives a malformed bill a pseudo-identity (for example
     `id(form)`) when its `document_id` or `original_checksum` is unhashable, and marks
     its invoice conflicting, about 10–12 lines;
   - one test per field, about 25 lines.

   `BillForm` still checks `type(bill) is Bill` and the kind (`:223-226`). A wrong type
   there is a programming error, not a document.
3. **Rows, the configuration and the linked IDs raise `BillMatchError` when invalid.**
   These are caller or configuration errors, not documents.
   - A duplicate row key is refused (`:444-445`), because results come back by key.
   - Messages name the field and position, never a token, key or configured name (ch.8
     §8.5). An example is the overlap error at `:206`. This is the classifier's rule
     (`classifier.py:64-69`).
4. **The overlap check uses `casefold`.** Overlapping names would return every such
   document from both queries, so every invoice would conflict and nothing would link.
   That is safe but useless, so it is refused up front (`:201-207`).
5. **(9) also shuffles the bills themselves.** The fake keys documents by ID and answers
   in ID order (`tests/fakes/paperless.py:48`, `:69`). So shuffling the list the fake is
   built from, as the brief asks, never changes the order in which bills reach the
   matcher. The test does that shuffle anyway (`tests/test_bill_matcher.py:517`), and
   also gives `bm.match_bills` the same bills as `BillForm`s in shuffled order
   (`:522-529`).
6. **Error propagation uses a third reader, `Unreachable`** (`test :263-283`, protocol
   check `:286-291`). It only raises the injected `PaperlessUnreachableError`, and the
   test asserts the same object comes out (`:687-694`). It is separate from the two
   wrappers the brief names (`Recording` `:202`, `TwoStates` `:232`), which only choose
   which fake answers.
7. **The test reaches no matcher name at module level or in a fixture.** It has no
   fixtures. `bm.*` is used only inside function bodies, and in annotations, which stay
   unevaluated strings under `from __future__ import annotations`. Parametrize arguments
   are plain data.

I did not read the earlier iterations (`iteration-v1..v3/`), or the old
`results/issue_28/test_bill_matcher.py`, which predates this build and which I overwrote
with this build's test. The brief's warning against re-shipping iteration 3's
per-checksum lowest-ID grouping is honoured. Mutation M9 below shows that a
checksum-only grouping fails (12d).

## Criterion → test (`tests/test_bill_matcher.py`)

| Criterion | Test function (line) |
|---|---|
| (1) | `test_one_bill_and_one_row_link` (:297). Also asserts the (11) literals `(0, 0, [3])`. |
| (2) | `test_ambiguity_stays_unlinked` (:308) |
| (3) | `test_identical_copies_are_one_invoice` (:321). Both sub-cases; the twin's total is written `EUR42.9`. (11) literals `(1, 0, [3])`. |
| (4) | `test_a_bill_without_a_confirmed_correspondent_is_weak` (:344). No correspondent, an unconfirmed one, and an empty confirmed set. |
| (5) | `test_a_correspondent_associated_elsewhere_is_no_candidate` (:352) |
| (6) | `test_the_window_is_inclusive_and_asymmetric` (:369). Four parametrized cases, through the reader **and** with the bill handed to `match_bills` directly, so the matcher's own window is tested and not just the query range. |
| (7) | `test_a_match_is_exact` (:380) |
| (8) | `test_a_bill_linked_earlier_is_no_candidate_nor_is_its_copy` (:398). Both copies tried as the linked one. |
| (9) | `mixed_batch` (:417) and `test_the_result_does_not_depend_on_the_order_of_rows_or_bills` (:477). Literal map row by row, the greedy chain, mixed-batch counts `(4, 2, […])`, 20 seeds. |
| (10) | `test_a_link_changes_nothing_else` (:586). Frozen rows and result shape **first**, then the AST walk (`_full_names` :539, `_called` :549, `ledger_imports` :557) with its self-test. |
| (11) | `test_the_bills_are_read_in_two_queries_bills_first` (:634). Exact call list and order; `skipped` summed over both calls, with `NOT_POSITIVE` from both; an empty batch makes no call. |
| (12a)–(12g) | `:700`, `:711`, `:721`, `:741` (12d, two states, 20 seeds), `:767` (12e), `:781` (12f), `:797` (12g). Each asserts the brief's literal tuples and the (11) literals `(duplicates_dropped, conflicts, bill IDs)`. The two-state cases also run `assert_mixed_pairs_are_stable` (:187). |
| Extra | `test_dates_at_the_ends_of_the_calendar_do_not_abort_the_batch` (:673) |
| Extra | `test_errors_from_the_reader_propagate_unchanged` (:687) |
| Extra: rule 1b, two records of one document | `test_a_document_given_as_two_records_never_pairs` (:807), pure function |
| Extra: input checks | `test_the_configuration_is_checked` (:823), `test_rows_and_their_batch_are_checked` (:845) |

## Refuting my own test

**(a) Is the red genuine? Yes.** I ran the project's C4 runner
(`engine/scripts/run-verify.sh`, with `PDCA_BUNDLE`/`PDCA_WORKTREE` set) on the **final**
`patch.diff`:

- Green leg: `host: pytest exit 0; ran 31, failed 0, setup errors 0, import/collection
  errors 0`.
- Red leg (production hunks reverted, stub back): `host: pytest exit 1; ran 31, failed
  26, setup errors 0, import/collection errors 0`.
- Verdict: `PDCA-EVIDENCE: C4 PASS — red without the fix (26 of 31 failed), green with it`.

The 5 passes in the red leg are `tests/test_skeleton.py`, which passes on either tree.
Each of the 26 matcher tests fails with `AttributeError` on a `bm.` name inside its own
body.

Beyond the stub, I checked that the tests bind on each rule. I applied single-rule
mutants to the production module one at a time and ran the same runner's green leg.
Every mutant went red:

| Mutant | Fails |
|---|---|
| M1: an invoice is never conflicting | 9 tests: (9), (12a)–(12g), two-records |
| M2: a consumed conflicting invoice is dropped | (12g) |
| M3: weak fits are not candidates | (2), (4), (9), (10), (12c) |
| M4: no "candidate for exactly one row" check | (2), (9) |
| M5: `before`/`after` swapped in the window | (6) at +7 and −4, (9) |
| M6: query range not clamped to the calendar | calendar-ends test |
| M7: credit notes queried first | (11) |
| M8: a document in two forms is not conflicting when its terms agree | two-records test only. Through the reader, two forms of one document always differ in kind, so the kind clause catches them as well. |
| M9: group by checksum only, without document IDs (iteration 3's C5 shape) | (12d) |

- After each mutant, the module was restored from `patch.diff` and the worktree diff
  checked equal to it again.
- The mutants ran before the late docstring edit. That edit changes no code, so the
  results stand.

**(b) Does the test drive the production path? Yes.** The tests call the real
`bm.read_and_match_bills` and `bm.match_bills`, imported from the worktree
(`PYTHONPATH=$WT/src`).

- Bills come from #27's real `FakePaperless`, which parses totals with the production
  `parse_total` (`tests/fakes/paperless.py:75`). So `EUR42.9` and `EUR42.90` really
  become 4290 through #27's code; the matcher parses no money.
- `Recording` and `TwoStates` only delegate to fakes.
- `forms_of` (`test :155`) only wraps the fake's bills as `BillForm`s, the same wrapping
  `read_and_match_bills` does at `bill_matcher.py:554`.
- Nothing re-implements matching.

**(c) Does the fixture contain the fault? Yes.** Each fault is in the data, not curated
out:

- copies with the same checksum that disagree on each matched field (12a–c);
- a document seen under two checksums across a two-state read (12d);
- documents retyped between the queries, through a reader that really answers the two
  queries from different states (12e–f);
- a linked copy that disagrees with its twin (12g);
- the greedy chain (9);
- rows at `date.min` and `date.max`;
- skipped totals under both queries;
- an unreachable reader.

## Gates run here (final tree, after the late edit)

All through the project's own wrappers, from the PDCA root with
`PDCA_WORKTREE=/home/eddie/development/autobook/autobook.pdca-wt`.

- **`./engine/nox.sh gate`**, the target's whole gate: `Ran 8 sessions`, all successful.
  The sessions are gate, fmt, lint, types (`mypy --strict`, 58 files), `test-3.14`
  (`708 passed, 1 skipped, 15 deselected`), `licences-3.14`, typos and docs.
- **`./engine/nox.sh fmt lint types docs typos`**: all 5 successful. Earlier in the build,
  `./engine/nox.sh fmt -- --fix` fixed the one line-length issue.
- **C4-verify** (`run-verify.sh`): PASS, as in (a).
- **T2** (`check-threat-model-touch.sh`): `PDCA-EVIDENCE: security-relevant paths touched
  and the threat model updated: src/autobook/pipeline/bill_matcher.py`.
- **The target's commit hooks** (`.pre-commit-config.yaml`):
  - `gitleaks stdin --redact --ignore-gitleaks-allow` over each of the six touched files
    is clean (the two late-edited files re-scanned, exit 0);
  - no machine-local file is in the patch.
- **The patch itself.** `patch.diff` is byte-identical to `git diff HEAD` in the
  worktree and reverse-applies cleanly. The bundle's `test_bill_matcher.py` is
  byte-identical to the worktree's.

**Not run: `C4-testenv-collect`** (Docker is up). It builds and runs the **shared lane
image** (`docker compose -p autobook-pdca-l${PDCA_LANE:-0} build book`), a harness
resource that Check's gate uses, and I did not want to rebuild it from Do.

The test adds no third-party import. It imports only:

- the standard library;
- `pytest`;
- `autobook.contracts`;
- `autobook.pipeline.bill_matcher`, whose own imports are the standard library,
  `autobook.contracts` and `autobook.pipeline.paperless`;
- `autobook.pipeline.paperless`;
- `tests.fakes.paperless` and `tests.fakes.paperless_world`.

So I expect that gate to pass; it is Check's to confirm. Docker and testenv are in the
brief's `External dependencies`, so no NEEDS-HUMAN marker applies.

## Rubric self-review (AGENTS.md)

| Area | Finding |
|---|---|
| Money | Integer cents only, compared for equality. Currency is compared, never assumed. No float, no parsing (#27 parses). |
| Ledger writes | None. The module imports nothing from `autobook.book`, beancount or gnucash, and (10) enforces that with the AST walk. A `BillMatch` carries only the key and the `doc_*` fields. |
| Privacy | Errors name fields and positions only. No logging. Fixtures are synthetic (`BEISPIELMARKT`, `MUSTERENERGIE`, invented IDs and checksums). |
| Failure granularity | No document aborts the batch: bad shape is #27's boundary, dates are clamped, reader errors propagate unchanged. Invalid caller input raises before any I/O. |
| Dependencies and licence | No new dependency; standard library only. |
| Boundary | Depends only on the `PaperlessReader` protocol. Nothing calls the matcher yet. |

## Housekeeping

- Earlier in the build I wrote one gate log, `/tmp/pdca28-gate.log`, outside the
  harness roots by mistake. It holds plain `nox` output, with no secrets and no data.
  Under the no-`rm` rule it is left for the human to remove. The re-runs in the last pass
  wrote no files.
- The worktree index has an intent-to-add entry (`git add -N`) for
  `tests/test_bill_matcher.py`, so `git diff HEAD` includes the new file. Nothing is
  staged or committed, and nothing was pushed. No PR was opened.

## For the human at sign-off

The brief leaves these open (`brief.md:168`):

- whether the exact-match and confirmed-correspondent policy fits downstream use (D3,
  D4);
- whether mutable paperless data is acceptable for D3/D4;
- (F5, `brief.md:175`) whether to allow a one-line note in 0002 itself. Ch.5 states the
  refinement (`05-building-block-view.md:475-478`); 0002 is untouched.

One observation on the brief's **Invariant** (`brief.md:62`). It says "a misread total
… can only *fail to link*". For a misread total, no matcher rule can guarantee that,
because the matcher cannot tell a misread total from a true one. Two coincidences give a
link:

- **The misread value fits another row exactly.** That needs the same currency and
  sign, the window, and a strong fit, with no other candidate on either side.
- **The misread bill leaves its true row.** The row can then be left with one remaining
  candidate, which links.

Exactness makes both rare. That is 0002 §4.2's point, and the base's threat model
already lists the wrong-link case (`threat_model.md:112`, `:243-245`). I wrote the
docstring that way rather than repeat the absolute claim. This is the exact-match policy
question above, not a defect of the patch.

The two residuals are in ch.5 (`:485-493`) and the threat model's *Known gaps*
(`:246-253`). Both are deferred to staging (build step 3) and High once #41 writes links:

- a linked copy missing from a batch's read lets another copy link again;
- a credit note retyped to a bill between the two queries is invisible to the matcher.
