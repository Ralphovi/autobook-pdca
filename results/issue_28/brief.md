# Brief — issue 28 / bill-matcher

> The Plan artifact (docs 02 §PLAN). Human-authored. Do reads ONLY this file.
> The field labels below are parsed by the driver — keep the `- **Label:** value`
> shape. The success criterion is the load-bearing field: it is the sentence
> Check tests "did this work" against.

- **Slug:** bill-matcher
- **Defect:** This is missing functionality, not a regression. On the folded base, `src/autobook/pipeline/bill_matcher.py:13-18` is the skeleton stub (`__all__ = ["match_bills"]`; `match_bills()` raises `NotImplementedError`). Nothing pairs a bill with a bank row. Proposal 0002 §4.2–§4.3, ch.5 *Bill matcher* (`docs/design/architecture/05-building-block-view.md:402-425`) and ch.6 §6.4 (`06-runtime-view.md:199-222`) specify the matcher: exact amount, a date window, a correspondent constraint, one-to-one across the batch, order-independent, duplicates handled by `original_checksum`, and `doc_match = weak` for a bill without a confirmed correspondent. #27 (wave 1 of this run, draft PR #147) supplies the bill source: the `PaperlessReader` protocol, the `Bill` record and the in-memory fake `tests.fakes.paperless`. This is the **fourth** attempt. Iterations 1–3 each showed that a duplicate or a changed document could **create** a link; rule 1 below is rewritten so that it cannot (see *Re-plan note*).
- **Success criterion:** A new gate-run test module, `tests/test_bill_matcher.py`, passes with the patch applied. Its batches are synthetic, and its bills come from #27's in-memory fake. Every name this patch adds to `autobook.pipeline.bill_matcher` is reached **inside the test function bodies**, by attribute access or a local import; none is imported at module level or in a fixture (see Falsifiability). Importing the module itself, `tests.fakes.paperless` and `autobook.pipeline.paperless` at module level is fine, because all three exist on the **wave-folded** base. The flow builds this bundle only after #27 is accepted and folded into `$PDCA_VERIFY_BASE` (`Depends on: 27`). **Start condition for Do:** if `src/autobook/pipeline/paperless.py` or `tests/fakes/paperless.py` is missing from the base Do gets, stop and report it; do not build #27's pieces here. The bills come from #27's API **as it is on the folded base**, and nothing else is assumed:
  - `Bill` (`paperless.py:143-153`) carries `document_id`, `total_cents` and `currency` (#27 parses `EUR42.90` → 4290 `EUR`, so **this matcher parses no money string**), `created` (`datetime.date`), `correspondent_id` (or `None`), `document_type_id`, `tag_ids` and `original_checksum`;
  - `PaperlessReader.bills(*, document_types, created_from, created_to, total_field)` (`paperless.py:172-187`) returns a `BillQueryResult` with `bills` and `skipped` counts by reason;
  - `FakePaperless(documents, *, document_types=…, …)` (`tests/fakes/paperless.py:40-53`) is built from a list of `SyntheticDocument`s (`tests/fakes/paperless_world.py:28-44`), which take an `original_checksum`.

  The test records the reader's calls with **its own** recording wrapper around the fake, a `PaperlessReader` that delegates. For the two-state cases in (12) it uses **its own** two-state reader, which answers the bill query from one fake and the credit-note query from another. Both wrappers only choose which fake answers; they re-implement nothing. The asserted per-row result is `(doc_match, doc_id, doc_candidates)`. Unless a case says otherwise, a bill is **strong** (its correspondent's confirmed associations contain the row's token), it is in the window, and the window is `before=5, after=10`. The tests assert:
  **(1) Linked.** One `out` row, 4290 EUR, merchant token `BEISPIELMARKT`, posted 2026-01-05. One bill (a bill type), `EUR42.90`, `created` 2026-01-02, whose correspondent's confirmed association contains `BEISPIELMARKT`. The row gets `("linked", <that doc id>, 1)`.
  **(2) Ambiguity stays unlinked.** Two equal bills in the window for one row give `("ambiguous", None, 2)`. Two equal rows and one bill give `("ambiguous", None, 1)` for **both** rows. A row with one strong candidate and one *weak* candidate (no correspondent) gives `("ambiguous", None, 2)`, because weak candidates count toward ambiguity.
  **(3) Identical copies are one invoice.** Two documents with one `original_checksum` that agree on total, currency, created, correspondent and kind, matched against one row, give `("linked", <the lower doc id>, 1)`. The same holds when the two copies differ **only** in `tag_ids` and in `document_type_id`, where both type names are configured bill types.
  **(4) Weak.** A bill without a correspondent gives `("weak", <doc id>, 1)`. So does a bill whose correspondent has **no** confirmed association.
  **(5) Associated elsewhere.** A bill whose correspondent's confirmed association holds only *other* tokens is **not a candidate**: `("none", None, 0)`.
  **(6) The window is inclusive and asymmetric.** With `before=3, after=7`, a row posted at `created − 3` days and one at `created + 7` days each link in their own batch. One posted at `created − 4` and one at `created + 8` get `none`.
  **(7) Exactness.** A 1-cent difference, a currency other than the row's, a bill type against an `in` row, and a credit-note type against an `out` row each give `none`. A credit note against an `in` row links.
  **(8) Earlier links.** A bill whose id is passed as already linked is not a candidate. **Neither is an identical copy of it:** documents 10 and 11 share one `original_checksum` and agree on all five fields, 11 is passed as already linked, and a matching row gets `("none", None, 0)`.
  **(9) Order-independence.** One mixed batch combines the rows and bills of cases (1), both sub-cases of (2), (3), (4) (both kinds of weak), (5), (7), (12a) and (12b). Each case uses **its own amounts**, distinct from every other case's, so the cases cannot interact. Inside (9) the test re-chooses amounts where two cases' stated amounts collide (e.g. (1) and (12a) both use 4290), keeping each case's expected result. It also holds a **chain** where a greedy, order-dependent matcher would link: two `out` rows of 1234 EUR, A posted 2026-01-10 and B posted 2026-01-21, and two weak bills of `EUR12.34`, b1 created 2026-01-12 (a candidate for A and B) and b2 created 2026-01-25 (a candidate for B only). The rules give A `("ambiguous", None, 1)` and B `("ambiguous", None, 2)`. The test first asserts the unshuffled result mapping, row by row, against **literal expected values** (every case's own expected result plus the chain's). Then at least 20 seeded random permutations of the rows **and** of the list the fake is built from must each give exactly that mapping. Cases (6), (8), (11) and (12c)–(12g) stay in their own tests.
  **(10) A link changes nothing else.** The input rows compare equal before and after, and are frozen. A result carries only the row's key and the three doc fields: no amount, date or account field and no posting. `bill_matcher` imports nothing from `autobook.book`. The test checks this on the module's syntax tree with **its own** walk, not with `imported_modules`. That helper reduces every name to its top level (`from autobook.book import x` reports as `autobook`) and skips relative imports (`tools/licences/check_licences.py:529-545`), so a test built on it would always fail or never fail. The walk visits every `ast.Import` and `ast.ImportFrom` anywhere in the module and resolves each one to **full dotted names**. It resolves a relative `ImportFrom` against the package `autobook.pipeline` by its `level`, and it counts `from M import n` as both `M` and `M.n`. It fails if any resolved name is `autobook.book` or starts with `autobook.book.`. It also fails on any `importlib.import_module`/`__import__` call, which the module does not need. Self-test the walk in the same test on literal sources (`from autobook.book import x`, `from ..book import x`, `from .. import book`, `import autobook.book.ledger`), each caught, and `from autobook.pipeline.paperless import Bill`, which passes. **Red leg:** the AST assertion and its self-test sit in the **same test function** as the frozen-row and result-shape assertions, and those come **first**. They call the new API, so the test fails on the reverted stub before the AST part runs. The AST check alone would pass against the stub, which imports nothing.
  **(11) Reading bills for a batch.** The function that takes a `PaperlessReader` calls `bills()` **exactly twice** per batch, in this order: **first** with the configured bill type names, **then** with the credit-note type names. Each call passes the monetary field name and the created range `[min(post_date) − after, max(post_date) + before]`. The test's recording wrapper captures both calls and their order. A bill's kind (bill or credit note) is the query that returned it; `Bill` carries the type **id**, not the name. The function returns the per-row results together with:
  - `skipped`: the reader's skip counts, summed over both calls;
  - `duplicates_dropped`: the number of distinct document ids read, minus the number of invoices (rule 1);
  - `conflicts`: the number of **conflicting invoices** (rule 1), consumed ones included;
  - `bills`: the lowest-id `Bill` of every **consistent**, unconsumed invoice, sorted by document id. #29 reads `created` and the correspondent id of a paired bill from them.

  The test asserts all four, as **literal values**, on the cases below. For (12d)–(12f) the values are for the mixed read. All documents in these cases are valid, so `skipped` has no non-zero count (the fake returns `{}` for each call, `tests/fakes/paperless.py:68-91`). `bills` is given as the list of its document ids.
  | case | `duplicates_dropped` | `conflicts` | `bills` ids |
  |---|---|---|---|
  | (1) | 0 | 0 | the one bill's id |
  | (3) | 1 | 0 | the lower id |
  | (12a) | 1 (ids {3,9,5}, invoices {3,9},{5}) | 1 | `[5]` |
  | (12b) | 1 (ids {7,8}, one invoice) | 1 | `[]` |
  | (12c), each variant | 1 (ids {20,21}, one invoice) | 1 | `[]` |
  | (12d) mixed | 2 (ids {3,4,5,7}, invoices {3,4,5},{7}) | 1 | `[7]` |
  | (12e) mixed | 0 (ids {3,7,8}, invoices {3},{7},{8}) | 1 | `[7, 8]` |
  | (12f) mixed | 1 (ids {4,6}, one invoice) | 1 | `[]` |
  | (12g) | 1 (ids {30,31}, one consumed invoice) | 1 | `[]` |

  An empty batch makes no reader call and returns empty results and zero counts.
  **(12) Copies that disagree, and documents that change between the two queries, only fail to link.** Every case runs through the reader function. It gives the literal results below and `conflicts == 1`, and no conflicting invoice appears in `bills`; for a two-state case this holds for the mixed read, while its stable reads are asserted only as stated.
  - **(12a) Copies disagree on the total.** `out` rows r1 (4290) and r2 (1000). Documents 3 (`EUR42.90`) and 9 (`EUR10.00`) share one checksum; document 5 (`EUR10.00`) has its own. Expect r1 `("ambiguous", None, 1)` and r2 `("ambiguous", None, 2)`. (Iteration 3 gave `linked 3` and `linked 5`.)
  - **(12b) Copies disagree on the kind.** Document 7 has a bill type and document 8 a credit-note type, with one checksum, both `EUR40.00`. An `out` row and an `in` row of 4000 each give `("ambiguous", None, 1)`. (Iteration 3 gave `out → linked 7` and `in → none`.)
  - **(12c) One field at a time.** Documents 20 and 21 share a checksum, and one `out` row fits 20. 21 differs from 20 in **exactly one** of: total (+1 cent), currency, `created` (+1 day), correspondent, kind (a credit-note type). Each of the five variants gives `("ambiguous", None, 1)`. In the correspondent variant, 20 has **no** correspondent (a weak fit) and 21 has one whose associations hold only other tokens; iteration 3 gave `weak 20` here.
  - **(12d) A document seen under two checksums** (the iteration-3 C5 replay), through the two-state reader. One `out` row of 4290. State S1: document 3 is a bill, `EUR99.99`, checksum A; document 4 is a bill `EUR42.90` with checksum A; document 5 is a bill `EUR42.90` with checksum B; document 7 is a bill `EUR42.90` with checksum C. State S2 is the same, except that document 3 is a **credit note** with checksum **B**. The test asserts, as literal values: both queries answered from S1 give `("ambiguous", None, 3)`, and both from S2 give `("ambiguous", None, 3)`. The mixed read (the bill query from S1, the credit-note query from S2) gives `("ambiguous", None, 2)`: one invoice {3, 4, 5} plus document 7. (Iteration 3 gave `linked 7`.) The mixed read also gives the same result over at least 20 seeded permutations of both fakes' build lists.
  - **(12e) A document retyped between the queries.** `out` and `in` rows of 4290. S1: document 3 is a bill; S2: document 3 is a credit note. In both states, document 7 is a bill and document 8 is a credit note. Documents 3, 7 and 8 each have their own checksum and are all `EUR42.90`. As literal values: S1 gives `out ("ambiguous", None, 2)` and `in ("linked", 8, 1)`; S2 gives `out ("linked", 7, 1)` and `in ("ambiguous", None, 2)`. The mixed read gives `("ambiguous", None, 2)` for both rows.
  - **(12f) A copy retyped between the queries.** Documents 4 and 6 share a checksum, both `EUR42.90`, against one `out` row. S1: both are bills; S2: 6 is a credit note. S1 gives `("linked", 4, 1)`, S2 gives `("ambiguous", None, 1)`, and the mixed read gives `("ambiguous", None, 1)`. (Iteration 3 gave `linked 4`.)
  - **(12g) A used-up invoice whose copies disagree is not dropped.** Documents 30 (`EUR42.90`) and 31 (`EUR42.91`) share a checksum, 31 is passed as already linked, and an `out` row of 4290 fits 30. Expect `("ambiguous", None, 1)`, not `none`.

  In every two-state case, the test also asserts generically that each `linked` or `weak` pair in the mixed read is the same pair in **both** stable reads.
  With the production change reverted, every one of these tests fails; with it applied, all pass. To keep that true, **no test function** may hold only assertions that the stub also satisfies. Each one calls a new name before its first such assertion, as (10) does for its AST check.
- **Falsifiability:** RED comes from the C4-verify gate: `engine/scripts/run-verify.sh` runs host pytest with `PYTHONPATH=$WT/src` on the **wave-folded base**, which carries #27's accepted patch via `$PDCA_VERIFY_BASE`.
  - The gate reverts this patch's non-`tests/` hunks, which puts the `bill_matcher` stub back, and keeps `tests/test_bill_matcher.py`. On that tree the module still imports, but the names the tests use are gone, so each test **runs and fails** with `AttributeError`/`ImportError` *inside its body*. That is a genuine red. Iteration 3's identical structure produced it: `C4 PASS — red without the fix (55 of 60 failed)`, with the 5 passes from `tests/test_skeleton.py`.
  - Two things would break it. A module-level `from autobook.pipeline.bill_matcher import <new name>` makes the red leg a collection error, reported UNVERIFIABLE. Reaching new names from a **fixture** makes it a setup error, which `engine/scripts/lib/junit_count.py` does not count as a failure, so the gate reports C4 FAIL.

  Nothing beyond the host venv is needed. RED can be produced on the environment Do gets.
- **Invariant to restore:** A bill link is evidence and never a booking decision. It changes no amount, date, account or posting of a row. Whether a row is linked depends only on the batch **as a set** of rows and of bills, never on their order. A link exists only when the remaining pairing is one-to-one **and the invoice reads the same in every copy and in both queries**. So a misread total, a duplicate document, a copy edited apart from its twin, a document changed between the two queries, a missing correspondent or a second candidate can only *fail to link*. None of them can make the matcher pick a bill, or turn an otherwise ambiguous row into a linked one. Sources:
  - proposal 0002 §4.2: exact amount "is what makes extraction errors harmless";
  - proposal 0002 §4.3: "computed for the whole batch at once … so that order cannot decide"; duplicates are deduplicated "otherwise one invoice consumed twice would look like two candidates"; and "A missing or ambiguous document must never block or degrade a booking";
  - proposal 0002 §5.3: what a match never does;
  - ch.5 *Bill matcher*: "It changes no amount, date or account";
  - ch.6 §6.4.
  Self-test: a guard in one place cannot satisfy this. It constrains invoice grouping, conflict detection, consumed-invoice handling, candidate selection, ambiguity in both directions (row→bills and bill→rows), the result type and the reader composition together.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 27
- **Conflicts with:** none
- **Ordering note:** Second wave of the chain #27 → #28 → #29. It depends on #27 for `PaperlessReader`, `Bill` and `tests.fakes.paperless`. #27 is published as draft PR #147, which is not merged, so the wave fold supplies it. The issue's other prerequisite, #22, is merged (PR #49). #29 depends on this one, and its brief reads `skipped`, `duplicates_dropped` and `bills` from criterion (11); `conflicts` is additive for it. #27 and #28 both edit `tests/test_skeleton.py` (`IMPLEMENTED`), ch.5 and the threat model, and the chain keeps them in separate waves. The PR targets `main` (INTEGRATION §2). Its branch is cut from the folded line, so until #147 merges it shows #27's diff too. Merge bottom-up.
- **Surfaces:** data
- **Difficulty:** medium. One stub module is made real (`src/autobook/pipeline/bill_matcher.py`). The patch also adds one new test module, a one-line `tests/test_skeleton.py` change, and doc and threat-model text in ch.5, ch.6 §6.4 and `.oss-scanner/threat_model.md`. Nothing calls the matcher yet. It is rated medium rather than low because the bill-match conditions are a NEEDS-HUMAN category (INTEGRATION §4), and D3 and D4 rest on them.
- **Scope:** Replace the stub with the bill matcher's real API, in `src/autobook/pipeline/bill_matcher.py`. Use #27's `Bill` record and `PaperlessReader` protocol; do not define a second bill type.
  **Inputs.**
  - *A bank row:* a frozen record holding an opaque hashable key (unique within the batch), `amount_cents` (> 0), `sign` (`"out"`/`"in"`, as `autobook.contracts.Sign`), `currency`, `post_date` (`datetime.date`) and the normalised merchant `token`. Staging and admission do not exist yet (build step 3), so this record is the matcher's own.
  - *Configuration*, all required with **no defaults**:
    - `before_days` and `after_days`, non-negative integers. Proposal 0002 §4.2: "Defaults are set from D2's measurements, not chosen here."
    - The bill type names and the credit-note type names. They must be disjoint; overlap is a configuration error.
    - The monetary field name.
    - The **confirmed associations**: a mapping from paperless **correspondent id** to the set of merchant tokens confirmed for it. They are keyed by id, not name, so names never enter the matcher (ch.8 §8.5). How associations are derived, confirmed and stored is out of scope (proposal 0002 §4.4, the rules file, R2).
  - *The ids of bills already linked* by earlier batches (ch.6 §6.4 step 3).

  **Semantics.** Exactly these rules; document them in ch.5:
  1. **Invoices.** Paperless keeps duplicate uploads, so the matcher first groups the bills it was given into **invoices**:
     - **(a) Grouping.** Two records belong to one invoice when they share an `original_checksum` **or** a `document_id`, transitively. A document returned with two checksums therefore joins both checksum groups into one invoice.
     - **(b) Conflicts.** An invoice is **conflicting** when one of its document ids was given in more than one form, or when two of its documents disagree on any of: `total_cents`, `currency`, `created`, `correspondent_id`, kind.
       - A form is the full `Bill` record plus its kind. A document returned by both queries, or returned with two different records (any field, the checksum included), has more than one form.
       - Copies that differ only in `tag_ids` or `document_type_id`, with the same kind, are **not** conflicting.
       - Every other invoice is **consistent**. A consistent invoice is represented by its **lowest document id**, which keeps the choice deterministic.
     - **(c) Used-up invoices.** An invoice with **any** document among the already-linked ids is **consumed**. A consumed *consistent* invoice is dropped: the invoice was already used, whichever copy carried the link (criterion 8). A consumed *conflicting* invoice is **kept** under rule 3's never-pair treatment (criterion 12g), because dropping a candidate can turn an ambiguous row into a linked one.
     - **Residual risk, recorded in ch.5 and the threat model.** If the linked copy is absent from this batch's read (deleted in paperless, or `created` moved out of range), the matcher cannot see it, so another copy can link again. Storing linked checksums belongs to staging (build step 3).
  2. An invoice is a **candidate** for a row when **any one of its forms** meets all of these:
     - the currency is equal;
     - the amount in cents is exactly equal;
     - the kind matches the sign (bill ↔ `out`, credit note ↔ `in`);
     - `created − before ≤ post_date ≤ created + after`, inclusive;
     - its correspondent is **compatible**. A *strong* fit has confirmed associations that include the row's token. A *weak* fit has no correspondent, or a correspondent with no confirmed association (an empty set counts as none). A correspondent whose confirmed associations exclude the token is not a fit.
  3. A row and an invoice **pair** when all of these hold:
     - the row has exactly one candidate (strong or weak);
     - that invoice is a candidate for exactly one row of the batch;
     - the invoice is **consistent**.
     A conflicting invoice is never paired. A strong pair is `linked`; a weak pair is `weak`.
  4. A row with candidates but no pair is `ambiguous`. A row with no candidates is `none`.
  5. `doc_candidates` counts the row's candidate **invoices**.
  6. `doc_id` is the invoice's lowest document id for `linked` and for `weak` (the review-file hint names the document, proposal 0002 §7), and is `None` otherwise. Only `linked` is a link; a `weak` `doc_id` is a review hint and never rule input.

  **API shape.**
  - One pure function over (rows, bills each with their kind, configuration, already linked) gives the per-row results, in the order of the rows, with no I/O.
  - A second function reads the batch's bills through a `PaperlessReader` (criterion 11: two queries, bills first) and calls the first. It returns the per-row results together with `skipped`, `duplicates_dropped`, `conflicts` and `bills`, as criterion (11) defines them.
  - Use #27's protocol exactly as it is on the base. If what #27 shipped differs from the Success criterion's description of it, stop and name the difference in build-notes instead of reshaping #27's API here.
  - Errors from the reader propagate unchanged. Proposal 0002 *Risks* says an unreachable paperless is an explicit batch deferral, and this slice does not decide what happens then. No document, however malformed or changed, aborts the batch.
  - Dates near the ends of the `datetime.date` range must not make the query range overflow and abort the batch.
  - Remove `match_bills` or make it the real entry point; `__all__` lists the real API.
  - Add `autobook.pipeline.bill_matcher` to `IMPLEMENTED` in `tests/test_skeleton.py:22-29`.

  **Docs and threat model (same PR).**
  - **ch.5 *Bill matcher*** (`05-building-block-view.md:402-425`): document the API, the inputs and the six semantic rules above. Say plainly:
    - weak candidates count toward ambiguity;
    - an invoice groups copies by checksum and by document id;
    - copies that disagree, or a document that changed between the queries, make a conflicting invoice, which can only make a row ambiguous;
    - a consistent invoice is represented by its lowest id;
    - a consumed consistent invoice is dropped and a consumed conflicting one is kept (with rule 1's residual);
    - `doc_id` is set on `weak`, but only `linked` is a link;
    - associations are keyed by correspondent id.

    Also state the **retyping residual** exactly. Bills are read first, so a bill retyped to a credit note between the two queries is returned by **both** queries and becomes a conflict. A credit note retyped to a bill between them is returned by **neither**, so the matcher never sees it. Do not write "or the reverse". Also update the sentence "the matcher itself is still a stub" in *The paperless client* (`:429`).
  - **ch.6 §6.4** (`06-runtime-view.md:199-222`): align steps 1–5 with the same wording. Step 1 states the query order. Step 2 says "group into invoices" instead of "drop duplicate documents". Step 3's "a confirmed correspondent association" contradicts the weak rule of step 5 and of proposal 0002 §4.2.
  - **Threat model** (`.oss-scanner/threat_model.md`). The T2 gate expects it to change with `bill_matcher.py`. The matcher bullet at `:61-64` should say:
    - the matcher is built, but nothing calls it yet;
    - only `linked` is a link, and a weak `doc_id` is a review hint;
    - a duplicate, a disagreeing copy or a document changed between the queries only fails to link.

    Under *Known gaps* (`:223`), record rule 1's residual (the linked copy absent from the read) and the retyping residual above, both deferred to staging (build step 3) and both High once #41 writes links.

  Proposal 0002 is a draft (ADR-0004: "edit freely") but is out of scope here. Rule 1 is stricter than 0002 §4.3's "deduplicated by `original_checksum`", and keeps its intent. So ch.5 *Bill matcher* must say in one sentence that it **refines** 0002 §4.3: copies are grouped by checksum or document id, and a conflicting invoice never pairs. The difference is then named where it is made, not left silent.
  **Out of scope:**
  - writing to staging (step 3), the review file and its hint line (step 6);
  - closing the retyping residual (a third query, a snapshot or a version check in the reader); it would change #27's API;
  - rules and document-keyed conditions (#43);
  - deriving, confirming or storing associations;
  - default window values;
  - trade lines (proposal 0005 §18.1; no trade recognition exists yet);
  - the D3 writer and `autobook-doc` (#41);
  - the linkage report (#29);
  - any change to `autobook.pipeline.paperless` or the fake, beyond what a defect found while using them forces. Any such change must be named in build-notes;
  - any real name, amount or document in a fixture.
- **Repro instruction:** On the folded base (`74d265b`: `main` `7f84b1d` plus #27), `python -c "from autobook.pipeline import bill_matcher; bill_matcher.match_bills()"` raises `NotImplementedError`. Build the batches in the test with #27's fake (`tests/fakes/paperless.py`, `SyntheticDocument` from `tests/fakes/paperless_world.py`). Reuse the invented names of `testenv/seed/seed_paperless.py` (`PLAN`), e.g. `Beispielmarkt GmbH` → `BEISPIELMARKT`, `EUR42.90`, created 2026-01-02, so that the fake world, the testenv and these tests describe one world. For the two-state cases (12d)–(12f), build one fake per state and let the test's two-state reader answer the bill query from the first and the credit-note query from the second.
- **External dependencies:** `docker` and `testenv` (not needed for the binding host red→green. The gating `C4-testenv-collect` row fires because the patch adds a test module, and without Docker it reports UNVERIFIABLE to §6)
- **Test file:** tests/test_bill_matcher.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites to mirror:
  - **`Sign` and the `"out"`/`"in"` convention:** `src/autobook/contracts.py:69-73`.
  - **Frozen, self-checking records:** `src/autobook/contracts.py:106-128` (`CorpusRow.__post_init__`) and `src/autobook/pipeline/classifier.py:107-133` (`IndexRow`, with the check as a module function so a subclass cannot bypass it).
  - **An AST check of a module's imports:** `tests/test_import_boundary.py:32-43` shows the shape: parse the source and report every violation with its line. Do **not** reuse its `imported_modules` (`tools/licences/check_licences.py:529-545`), which gives top-level names only and skips relative imports. Criterion (10) defines the walk this test needs.
  - **The skeleton entry:** `tests/test_skeleton.py:22-29`.
  - **The reader protocol, `Bill` and the fake:** `src/autobook/pipeline/paperless.py:143-187`, `tests/fakes/paperless.py:32-60`, `tests/fakes/paperless_world.py:28-44`.
- **Prior-art check (triage cycles):** By path: `src/autobook/pipeline/bill_matcher.py` has only the skeleton commit (`23ce73f`, PR #49) on `origin/main` and on the folded line. `tests/test_bill_matcher.py` appears in no history. PRs, checked live with `gh pr list -R Ralphovi/autobook --state all` on 2026-12-04: 42 in total, **none closed unmerged**, and one open, #147 (#27, draft), which does not touch `bill_matcher.py`. This corroborates the C1/T5 prior-art item left open at iteration 3. Merged design work: #17 (proposal 0002) and #144 (settles #103: Autobook keeps reading bills). Related open issues: #41 (D3, consumes this matcher's links) and #43 (8b, document-keyed rule conditions). Own prior attempts: `results/issue_28/iteration-v1..v3/` (see *Re-plan note*).
- **Disposition hint:** likely-fix

- **Re-plan note:** Re-planned from iteration 3 (sign-off 2026-12-03: iterate-to-Plan, **no split**; the production code is about 16 KB). The changes from the iteration-3 brief:
  - (a) **Rule 1 is rewritten.** "Keep the lowest id" made the lowest copy's metadata decide for the whole group. That created links in three ways: a disagreeing copy dropped (12a, 12c); a bill and credit-note pair linking `out` and leaving `in` as `none` (12b); and a document seen under two checksums hiding both groups' copies (12d, the iteration-3 C5 finding). Invoices now group by checksum **or** document id, a conflicting invoice never pairs, and a consumed conflicting invoice is kept (12g).
  - (b) **`conflicts` is now part of the result,** counted per invoice (human decision).
  - (c) **The query order is pinned** (bills first), and the ch.5 retyping residual names only the credit-note → bill direction (the iteration-3 T2 FAIL).
  - (d) **The threat model is named in scope.**
  - (e) **Base line numbers are corrected** for the folded line.

  Iteration 3's code is a sound starting point for everything else: the overflow-safe query range, the two queries, the type checks and the records. Do NOT re-ship iteration 3's per-checksum lowest-id grouping. The "(Iteration 3 gave …)" notes in (12) record the per-row tuples iteration 3 produced. Each differs from the literal expectation, so the per-row assertions alone tell the two rules apart. No separate mutation run is asked of Do, because iteration 3's module is not on the target and it lacks `conflicts`, so the run would fail on the missing field rather than on rule 1. Still open for the human at sign-off, and not Do's: validating the exact-match and confirmed-correspondent policy for downstream use, and whether mutable paperless data is acceptable for D3/D4.

- **Plan-review response:** Revision pass, after plan review 4.
  - (F1) Done. (10)'s AST check is now the test's own full-dotted-name walk. It resolves relative imports and self-tests on literal sources. The `imported_modules` peer is withdrawn, after checking `check_licences.py:529-545`.
  - (F2) Done. The AST check shares a body with assertions on new names and runs after them, and every test must call a new name first.
  - (F3) Done. The mutation run against iteration 3 is dropped, and the (12) per-row literals carry the distinction.
  - (F4) Done. `duplicates_dropped`, `conflicts`, `bills` ids and `skipped` are pinned as literals for (1), (3) and (12a)–(12g).
  - (F5) Stands, but narrowed. Ch.5 now has to name its refinement of 0002 §4.3, so the docs do not disagree silently. Editing 0002 itself stays out of scope. Allowing a one-line 0002 note instead is the human's call at sign-off.
  - (F6) Stands. `Difficulty` measures blast radius and cross-file reach only, not review surface or edge-case density, which the gates handle. Nothing calls the matcher, and the patch touches one module, its test, one skeleton line and docs. Sign-off already ruled out a split.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — T5 Judgment — Make the boundary test detect renamed dynamic imports. The syntax walk returns no findings when `import_module` is imported as `load` and called, so the test can pass with a prohibited ledger import (`tests/test_bill_matcher.py:549`, `tests/test_bill_matcher.py:570`, `tests/test_bill_matcher.py:611`).; The consumed-invoice residual at `docs/design/architecture/05-building-block-view.md:487-490` and `.oss-scanner/threat_model.md:248-250` names only two ways the linked copy can go missing: "deleted in paperless, or its `created` date moved out of the range". It leaves out a reader **skip**. Failing case: documents 10 (`EUR42.90`) and 11 (total field empty) share a checksum, and 11 is passed as already linked. The reader skips 11 (`missing_total`), so the matcher returns `{'r': ('linked', 10, 1)}` and the invoice is linked a second time. The same thing happens when 11 is retyped to a type outside the configured lists. Fix: reword both residuals to "missing from the read for any reason, e.g. deleted, retyped to an unconfigured type, its total no longer readable, or `created` moved out of range". This is a documentation fix only. The code behaviour is the residual the brief already accepts.; `docs/design/architecture/05-building-block-view.md:472-474` says, with no qualification, that "copies that disagree … make a conflicting invoice, which can only make a row ambiguous". The threat model says the same at `.oss-scanner/threat_model.md:140` ("copies that disagree never link"), and so does the module docstring at `src/autobook/pipeline/bill_matcher.py:10-13`. All three are false whenever the disagreeing copy is not in the read. Two failing cases:. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
