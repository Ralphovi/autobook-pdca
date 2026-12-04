# Result — issue 28 / bill-matcher

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: This is missing functionality, not a regression. On the folded base, `src/autobook/pipeline/bill_matcher.py:13-18` is the skeleton stub (`__all__ = ["match_bills"]`; `match_bills()` raises `NotImplementedError`). Nothing pairs a bill with a bank row. Proposal 0002 §4.2–§4.3, ch.5 *Bill matcher* (`docs/design/architecture/05-building-block-view.md:402-425`) and ch.6 §6.4 (`06-runtime-view.md:199-222`) specify the matcher: exact amount, a date window, a correspondent constraint, one-to-one across the batch, order-independent, duplicates handled by `original_checksum`, and `doc_match = weak` for a bill without a confirmed correspondent. #27 (wave 1 of this run, draft PR #147) supplies the bill source: the `PaperlessReader` protocol, the `Bill` record and the in-memory fake `tests.fakes.paperless`. This is the **fourth** attempt. Iterations 1–3 each showed that a duplicate or a changed document could **create** a link; rule 1 below is rewritten so that it cannot (see *Re-plan note*).
- Success criterion: A new gate-run test module, `tests/test_bill_matcher.py`, passes with the patch applied. Its batches are synthetic, and its bills come from #27's in-memory fake. Every name this patch adds to `autobook.pipeline.bill_matcher` is reached **inside the test function bodies**, by attribute access or a local import; none is imported at module level or in a fixture (see Falsifiability). Importing the module itself, `tests.fakes.paperless` and `autobook.pipeline.paperless` at module level is fine, because all three exist on the **wave-folded** base. The flow builds this bundle only after #27 is accepted and folded into `$PDCA_VERIFY_BASE` (`Depends on: 27`). **Start condition for Do:** if `src/autobook/pipeline/paperless.py` or `tests/fakes/paperless.py` is missing from the base Do gets, stop and report it; do not build #27's pieces here. The bills come from #27's API **as it is on the folded base**, and nothing else is assumed:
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
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Replace the stub with the bill matcher's real API, in `src/autobook/pipeline/bill_matcher.py`. Use #27's `Bill` record and `PaperlessReader` protocol; do not define a second bill type.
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

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (26 of 31 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/bill_matcher.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of issue #28, which adds batch-wide matching of bank rows to Paperless bills and credit notes and prevents conflicting invoices from pairing.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide whether malformed Paperless metadata should defer the batch or skip the individual document. The brief promises both unchanged reader-error propagation and that no malformed document aborts a batch. The replay confirmed that a missing checksum raises through the matcher. Close the prior-art evidence gap below at sign-off. (`brief.md:113`, `src/autobook/pipeline/paperless.py:474`, `src/autobook/pipeline/paperless.py:522`, `src/autobook/pipeline/bill_matcher.py:553`) |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed and the new test retained, the folded stub raised `NotImplementedError` on direct invocation and all 26 matcher cases failed inside their test bodies. (`src/autobook/pipeline/bill_matcher.py:18` at target HEAD, `tests/test_bill_matcher.py:608`, `gate-logs/C4-verify.log:916`) |
| C3 Change | PASS | The patch stays within the standalone matcher, its tests and the specified documentation. The folded #27 reader and fake remain intact, and downstream code has no new call site. (`src/autobook/pipeline/bill_matcher.py:491`, `src/autobook/pipeline/bill_matcher.py:527`, `tests/test_skeleton.py:25`) |
| C4 Verification (red→green) | PASS | The restored patch passed all 26 matcher cases locally. Frozen evidence records 31 green tests, the full Nox gate with 708 tests passed, and 728 tests collected in Docker. The local host limits are detailed below. (`gate-logs/C4-verify.log:12`, `gate-logs/C4-ci.log:70`, `gate-logs/C4-testenv-collect.log:41`) |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether discovering an already-linked copy may enable a link to a different invoice. Adding copy 11 of invoice 10 with 11 already linked changed the same row from `ambiguous` with two candidates to `linked` to invoice 12. The consumed-invoice rule requires this outcome, and the blanket duplicate guarantee forbids it. (`src/autobook/pipeline/bill_matcher.py:12`, `src/autobook/pipeline/bill_matcher.py:385`, `docs/design/architecture/05-building-block-view.md:451`) |
| T1 Structure | PASS | The pure matcher and reader entry point can be exercised separately, and the ledger-boundary assertion runs inside a functional test that fails on the stub. (`src/autobook/pipeline/bill_matcher.py:491`, `src/autobook/pipeline/bill_matcher.py:527`, `tests/test_bill_matcher.py:608`) |
| T2 Shape | PASS | Results carry only the row key and document fields, preserving integer-cent and ledger boundaries. The threat-model touch was confirmed locally, and the model records the incomplete-read and retyping risks for #41. (`src/autobook/pipeline/bill_matcher.py:234`, `tests/test_bill_matcher.py:632`, `.oss-scanner/threat_model.md:248`, `gate-logs/T2-threat-model.log:10`) |
| T3 Runtime | PASS | The focused tests exercised both calendar extremes and confirmed that an empty batch makes zero reader calls. The production call sequence stays at two queries for a successful nonempty batch. (`tests/test_bill_matcher.py:687`, `tests/test_bill_matcher.py:704`, `tests/test_bill_matcher.py:712`) |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish. (`gate-logs/T4-contribution.log:10`) |
| T5 Judgment | NEEDS-HUMAN [impl] | Exercise the conflicting two-checksum invoice with genuinely varied form order. All 20 seeded mixed reads delivered the same sequence of forms because the fake sorts by ID. An order-sensitive regression in transitive grouping can therefore pass this replay. (`tests/test_bill_matcher.py:780`, `tests/test_bill_matcher.py:797`, `tests/fakes/paperless.py:69`) |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether exact cents, currency, dates and confirmed associations provide sufficient evidence for D3 link writes and D4 rule use under mutable Paperless data. A misread total can still fit a different row, and separate queries can hide a competing document. (`src/autobook/pipeline/bill_matcher.py:16`, `docs/design/architecture/05-building-block-view.md:487`, `.oss-scanner/threat_model.md:248`) |

- The disposable target matched the supplied patch and identified the folded base as `74d265b`. The patch was restored after the replay. A separate comparison with a direct implementation of the six rules agreed on 1,000 seeded synthetic batches. The carry-forward alias example was detected, and the previously linked copy with a missing total reproduced the documented skip residual. (`tests/test_bill_matcher.py:635`, `docs/design/architecture/05-building-block-view.md:493`)
- Local docs checks, spelling and the licence checker's 52 unit tests passed. Local Nox could not install its pinned tool and dependency packages, an ancillary skeleton test lacked scikit-learn, and the sandbox denied loopback sockets and Docker daemon access. The frozen Nox and Docker logs supply the corresponding CI and container-collection evidence. The Docker log records collection, with live Paperless behavior outside that check. (`gate-logs/C4-ci.log:13`, `gate-logs/C4-ci.log:68`, `gate-logs/C4-testenv-collect.log:10`)
- The prior-art entry reports the merged-history search for `src/autobook/pipeline/bill_matcher.py` and `tests/test_bill_matcher.py`, names the related merged work and reports zero closed-unmerged PRs. The supplied Git copy contains one synthetic base commit and no remote history or PR listing, so the remote results could only be checked against the brief's account. (`brief.md:158`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 28 / bill-matcher (iteration 5)

**Verdict: I tried to refute the fix and could not.** None of the findings below is a production defect. I tagged no NEEDS-HUMAN `[impl]` item, because a rebuild would not change any behaviour. The residual risks in the threat model and ch.5 were already deferred to the human at sign-off, so I have not raised them again.

## What I attacked

- **The red→green evidence: it holds.**
  - I re-ran the green leg on `$PDCA_TARGET`: `tests/test_bill_matcher.py` gave 26 passed.
  - The frozen red leg (`gate-logs/C4-verify.log:916-918`) shows 26 of 26 matcher tests failing inside their bodies. Each fails with `AttributeError` at the first new name it touches, for example `tests/test_bill_matcher.py:96` `bm.BankRow`. There were no collection or setup errors. The 5 passing tests are `tests/test_skeleton.py`, as the brief predicted.
  - The tests call the production module, not a copy of it. The `Recording` and `TwoStates` wrappers (`tests/test_bill_matcher.py:202-260`) only choose which fake answers. They re-implement nothing.
  - The red leg is shallow by design: it is "the API is missing", not "the semantics are wrong". Whether the semantics are right rests on the literal per-row expectations, which I checked next.
- **The literals can catch a wrong rule.**
  - (11) asserts the query range `(2025-12-26, 2026-01-25)` at `tests/test_bill_matcher.py:690`. That range is asymmetric, so an implementation that swapped `before` and `after` would give `(12-31, 01-30)` and fail.
  - The (12a)–(12g) literals differ from the old lowest-id-per-checksum rule wherever the brief says they should.
- **Differential fuzz of the production code.**
  - I wrote my own reference of brief rules 1–6: a union-find over document ID and checksum, conflicts by form and by the five terms, the consumed-consistent/consumed-conflicting split, candidates on any form, and one-to-one pairing in both directions.
  - I ran it against `bm.match_bills` (`src/autobook/pipeline/bill_matcher.py:491-524`) on 60,000 random small worlds: duplicate document IDs, shared checksums, mixed kinds, weak/strong/elsewhere correspondents, and an already-linked ID.
  - **Results:**
    - production and reference never disagreed;
    - shuffling rows and forms never changed a result;
    - adding a copy of an existing bill never turned an unlinked row into `linked` or `weak`. The copy shared the original's checksum and disagreed on total, correspondent or kind, or agreed with it.
  - This confirms by experiment the invariant at `src/autobook/pipeline/bill_matcher.py:12-15`.
- **Edges I tried that hold:**
  - **Calendar overflow:** `_in_window` and `_created_range` work on ordinals and clamp (`src/autobook/pipeline/bill_matcher.py:367-370`, `:474-488`).
  - **Iteration order:** the order of `fits[position]` for a conflicting invoice depends on string-hash randomisation (`:394-401`). It cannot change a result, because a conflicting invoice never pairs and `doc_candidates` counts positions.
  - **Disjoint type names:** the configuration check ignores case, as paperless does (`:206-212`).
  - **Extra bills from the batch range:** a wider range can only add disagreeing copies. Any candidate bill's `created` already lies inside the range. So the dependence on the batch's other rows works only in the fail-to-link direction, and ch.5 now names it.
- **Rubric surfaces:**
  - **Money:** amounts are integer cents only, checked by exact type (`:87-91`, `:163`), and no money string is parsed.
  - **Boundary:** `bill_matcher` imports only `autobook.contracts` and `autobook.pipeline.paperless`, and neither imports `autobook.book`.
  - **Privacy:** error messages name fields and types only, never a token, a key or a configured name (`:78-79`).
  - **Documents:** `BillMatch` holds only the key and the three `doc_*` fields (`:234-247`).

## Notes (advisory only, no rebuild requested)

- `tests/test_bill_matcher.py:797-803`: the (12d) "20 seeded permutations" test proves nothing. `FakePaperless.bills` sorts by document ID (`tests/fakes/paperless.py:69`), so shuffling the fakes' build lists cannot change what the matcher receives.
  - The (9) test notices this and also shuffles the forms it gives to `match_bills` (`tests/test_bill_matcher.py:522-529`). The (12d) test does not, so its permutation check cannot fail.
  - My fuzz shows the production code does not depend on order, including across a document returned with two checksums. This is a gap in the test's strength, not a defect.
  - The test does what the brief literally asks for. The brief's own instruction ("permutations of both fakes' build lists") cannot fail against this fake. If the test is touched again, add a pure-function shuffle of the mixed forms to (12d).
- `tests/test_bill_matcher.py:187-194`, used at `:796`, `:817` and `:833`: `assert_mixed_pairs_are_stable` checks nothing in all three two-state cases.
  - The check only looks at mixed-read rows that are `linked` or `weak`. Every mixed read in (12d)–(12f) is `ambiguous`, by the brief's own literals, so it never asserts anything.
  - The literal assertions on the same lines carry the proof, so nothing is lost now. But the "generic stability" claim adds no evidence at present.
- The gate rows I could not re-run (C4-ci, C4-testenv-collect, T2) I judged from their frozen logs. All three are genuine passes: `708 passed` and all 8 nox sessions green; `728 tests collected`; T2 shows `bill_matcher.py` matched together with a threat-model edit. None looks like an environment fault.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 28 / bill-matcher

**Untrusted inputs this diff touches:** paperless-ngx metadata (threat model *Where untrusted input enters* #7): the `Bill` records (total, currency, `created`, correspondent ID, type, checksum) and the document list that `PaperlessReader.bills()` returns, read in `read_and_match_bills` (`src/autobook/pipeline/bill_matcher.py:527-568`). Statement-derived fields (#1/#2) reach the matcher only as a typed `BankRow` (amount in cents, sign, currency, date, normalised token). No caller passes rows yet (`bill_matcher.py:25`). The output is a `BillMatch` hint and not a ledger write, so no review-file, ledger or model-adapter surface is touched.

## Findings

- NEEDS-HUMAN [human] — **No severity today; High once #41 writes links (the threat model rates "a wrong document link is written" as High).** `src/autobook/pipeline/bill_matcher.py:553-560` and `.oss-scanner/threat_model.md:251-270`.
  - **Input and who controls it:** a document author, or paperless's model-assigned metadata, controls whether a competing bill reaches the matcher at all. Clearing or garbling its total field makes the reader skip it, and so does retyping it to an unconfigured type or giving both copies a new checksum between the two queries.
  - **What goes wrong:** the matcher only adds skipped documents to a count, by reason (`:560`). So removing one competitor turns an `ambiguous` row into `linked`. The brief's invariant says a misread total "can only fail to link", and this breaks it. The patch records this case, and two others in the same class (a disagreeing copy missing from the read, and both copies re-checksummed between the queries), as new *Known gaps* (`threat_model.md:261-270`). It says "where that goes is not decided yet" and names no tracking issue. Entries under Known gaps are not reported again by later reviewers, so without an issue nothing makes sure they are closed before #41 starts writing links.
  - **Concrete input (synthetic):** documents 3 and 4, both bills of `EUR42.90` created 2026-01-02, with distinct checksums and the same confirmed correspondent for `BEISPIELMARKT`. One `out` row of 4290 EUR posted 2026-01-05 gives `("ambiguous", None, 2)`. Empty document 4's total field, so the reader returns it as `skipped["missing_total"]`, and the same row gives `("linked", 3, 1)`.
  - **Why `[human]`:** closing this needs more from #27's `PaperlessReader` API (skipped IDs, or one consistent read), which the brief puts out of scope. A human has to decide whether to accept the gap with a tracking issue that blocks #41, or to change #27's API.

## Checked, no finding

- **Privacy:** error messages name only fields and positions, never a token, key or type name (`bill_matcher.py:78-122, 198-213, 440-471`). The module does no logging or printing and no I/O beyond `reader.bills()`. Correspondents appear only as integer IDs, never names (`:191`, `:360`). The test fixtures are synthetic (`Beispielmarkt GmbH` / `BEISPIELMARKT`, invented IDs, no IBANs).
- **Money:** amounts are compared as exact integer cents together with the currency (`:389-395`). No float appears and nothing is parsed from a money string.
- **A link changes nothing else:** `BillMatch` carries only the key and the three `doc_*` fields (`:234-247`). The module does not import `autobook.book`, and the test checks this with its own full-dotted-name syntax walk.
- **Order independence and ambiguity:** candidates and claims are computed for the whole batch (`:406-434`). A conflicting invoice never pairs (`:416`), and a consumed conflicting invoice is kept (`:386`). Weak candidates count toward ambiguity. The tests cover disagreeing copies, documents changed between the queries, and seeded permutations, so these attacker-reachable cases are tested and not only the friendly path.
- **Crash and exhaustion from paperless data:** the query range is computed on ordinals and clamped (`:474-488`), so a date near the ends of the calendar cannot abort the batch. Grouping is roughly quadratic in the number of copies that share one checksum. I timed it in this sandbox: 16,000 identical-checksum documents took 0.48 s, which is proportionate.
- **Weak `doc_id` used as rule input:** only documentation enforces this today (`:238-241`). It is harmless while nothing calls the matcher, and it is for #41 and #43 to honour.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Decide whether malformed Paperless metadata should defer the batch or skip the individual document. The brief promises both unchanged reader-error propagation and that no malformed document aborts a batch. The replay confirmed that a missing checksum raises through the matcher. Close the prior-art evidence gap below at sign-off. (`brief.md:113`, `src/autobook/pipeline/paperless.py:474`, `src/autobook/pipeline/paperless.py:522`, `src/autobook/pipeline/bill_matcher.py:553`)
- [x] C5 Causal adequacy — Decide whether discovering an already-linked copy may enable a link to a different invoice. Adding copy 11 of invoice 10 with 11 already linked changed the same row from `ambiguous` with two candidates to `linked` to invoice 12. The consumed-invoice rule requires this outcome, and the blanket duplicate guarantee forbids it. (`src/autobook/pipeline/bill_matcher.py:12`, `src/autobook/pipeline/bill_matcher.py:385`, `docs/design/architecture/05-building-block-view.md:451`)
- [x] T5 Judgment — Exercise the conflicting two-checksum invoice with genuinely varied form order. All 20 seeded mixed reads delivered the same sequence of forms because the fake sorts by ID. An order-sensitive regression in transitive grouping can therefore pass this replay. (`tests/test_bill_matcher.py:780`, `tests/test_bill_matcher.py:797`, `tests/fakes/paperless.py:69`)
- [x] Validation — fitness-to-purpose — Decide whether exact cents, currency, dates and confirmed associations provide sufficient evidence for D3 link writes and D4 rule use under mutable Paperless data. A misread total can still fit a different row, and separate queries can hide a competing document. (`src/autobook/pipeline/bill_matcher.py:16`, `docs/design/architecture/05-building-block-view.md:487`, `.oss-scanner/threat_model.md:248`)
- [x] **No severity today; High once #41 writes links (the threat model rates "a wrong document link is written" as High).** `src/autobook/pipeline/bill_matcher.py:553-560` and `.oss-scanner/threat_model.md:251-270`.
- [x] **Criterion (10)'s import check cannot work with the cited callsite as written.** The brief says the test asserts "`bill_matcher` imports nothing from `autobook.book`… on the module's syntax tree, as `tests/test_import_boundary.py` reads modules". It cites `imported_modules` at `tests/test_import_boundary.py:23-25,:35` as the peer to mirror. But `tools/licences/check_licences.py:529-545` returns only the **top-level** module (`a.name.split(".")[0]`, `node.module.split(".")[0]`), and it skips relative imports (`node.level == 0` only). So `from autobook.book import x` reports as `"autobook"`. That is the same top level the matcher must import for `autobook.pipeline.paperless`/`autobook.contracts`. `from ..book import x` is not reported at all. A test that mirrors the peer is therefore either always failing or vacuous. The brief should name the check that's actually needed: walk `ast.Import`/`ast.ImportFrom` itself, compare full dotted names, and resolve or refuse relative imports.
- [x] **"With the production change reverted, every one of these tests fails" is false for the AST sub-assertion.** The reverted stub (`bill_matcher.py:11-18`) imports nothing, so a "no `autobook.book` import" assertion passes on the red leg. It only stays red if the same test body first touches a new name. The Falsifiability section makes the same promise ("each test runs and fails"). The brief should require (10)'s AST check to share a body with an assertion on new names, or drop the "every test fails" claim. Otherwise C4's red count and the stated criterion disagree.
- [x] **The mutation check against iteration 3 is weak and may not be reachable.** Re-plan note: "(12a)–(12d), (12f) and (12g) must fail against iteration 3's `bill_matcher.py`… on assertion values". Every (12) case asserts `conflicts == 1`, and `conflicts` is new in this iteration (Re-plan (b)). So iteration 3's matcher fails all of them on the missing field, not on the link values. The check proves nothing about rule 1. Also, Do "reads ONLY this file" (brief line 3), and the brief gives no path or commit from which Do can get iteration 3's module (`results/issue_28/iteration-v3/` is a harness path, not on the target). Either drop the check, or specify it on the per-row tuples only, with a concrete location for the iteration-3 file.
- [x] **Expected values for (11)'s counts are not literal for (12a)–(12g).** The brief says "The test asserts all four on… each of (12a)–(12g)". It gives literal values only for `conflicts` (1) and partially for `bills` ("no conflicting invoice appears"). `duplicates_dropped` and `skipped` are left for Do to derive, and Do will derive them from its own implementation, so those assertions confirm themselves. For example, the (12d) mixed read should be `duplicates_dropped == 2` (ids {3,4,5,7}, invoices {3,4,5},{7}), and (12e) mixed `== 0`. Pin these in the brief like the per-row tuples.
- [x] **The rule change leaves the docs disagreeing with proposal 0002.** Rule 1 replaces 0002 §4.3's "deduplicated by `original_checksum`" (sources/0002…md:326-329) with grouping by checksum *or* id plus never-pair on conflict. The reasoning is sound. But the brief puts 0002 out of scope ("Proposal 0002… is out of scope here"), so ch.5/ch.6 will state rules the proposal they cite does not contain. AGENTS.md says architecture describes the system, and here the design and the architecture would disagree. The human should confirm that this is acceptable, or allow a one-line 0002 note (it is a draft, "edit freely").
- [x] **Scope is large for one bundle; this is the risk most likely to strand a fourth attempt.** One logical change, but the patch is ~16 KB of production code, two API functions, about 30 distinct test scenarios, five two-state cases, ch.5, ch.6 and threat-model text. Sign-off already decided "no split", so this is not a new fault. I note it only because the Difficulty line says "medium", which understates the review surface Do/Check will spend.
- [x] T5 Judgment — Confirm the upstream path-history and closed or rejected work check — the brief records the matcher and test path search and reports no closed-unmerged PRs, but the one-commit target has no remote or PR history to corroborate it. `brief.md:85`
- [x] T5 Judgment — Confirm prior-art coverage for the affected paths and decide whether mutable Paperless data is acceptable for D3/D4. The supplied tree has one synthetic commit, and the reverse-retyping replay produced both strong links with zero reported conflicts. `brief.md:85`, `src/autobook/pipeline/bill_matcher.py:355`
- [x] **Copies of one invoice that disagree are still resolved by taking the lowest id.** `src/autobook/pipeline/bill_matcher.py:241-248` keeps the lowest document id in a checksum group without checking that the copies agree on kind, total or currency. Concrete case, which I ran against the target: doc 7 (typed as a bill) and doc 8 (the same `original_checksum`, typed as a credit note), with an `out` row and an `in` row of 40.00 EUR each. The result is `out → ("linked", 7, 1)`, `in → ("none", None, 0)`.
- [x] C1 Spec — Confirm prior art for the changed architecture, threat-model and skeleton paths. The brief records merged history by path for the matcher and its tests and reports zero closed-unmerged PRs. The target's single folded snapshot cannot corroborate the remaining path history (`brief.md:158`, `tests/test_skeleton.py:25`).
- [x] C5 Causal adequacy — Decide whether to reopen scope for a consistent Paperless read or accept the additional residual — a checksum change across the two reads can create links that neither stable state permits, even without retyping or a previously linked copy (`src/autobook/pipeline/bill_matcher.py:303`, `src/autobook/pipeline/bill_matcher.py:547`, `brief.md:140`).
- [x] The brief's invariant ("A link exists only when … **the invoice reads the same in every copy**", brief.md:62) cannot be fully delivered on #27's reader API. `PaperlessReader.bills` (`src/autobook/pipeline/paperless.py:172-187`) returns skipped documents only as counts, with no checksums, and has no lookup by checksum. So P1, P2 and the double link above cannot be closed inside this slice. Options for the human:

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_28 follow-up: malformed paperless metadata (e.g. a missing original_checksum) must skip that document, not abort the batch — today #27's reader raises (paperless.py:474/522) and the error propagates through read_and_match_bills.
- issue_28 follow-up: the (12d) seeded-permutation test is vacuous (FakePaperless.bills sorts by id) — add a pure-function shuffle of the mixed forms; assert_mixed_pairs_are_stable also asserts nothing in (12d)–(12f).
- issue_28 follow-up (BLOCKS #41): close the bill matcher's five threat-model Known gaps before links are written — reader names skipped documents or gives one consistent read (skipped competitor, missing disagreeing copy, credit-note→bill retype, checksum change between queries); staging stores linked checksums (missing/re-checksummed linked copy).
