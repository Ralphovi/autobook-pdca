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

Issue #28 implements batch-wide Paperless bill and credit-note matching, with document links and review hints kept separate from booking data.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art for the changed architecture, threat-model and skeleton paths. The brief records merged history by path for the matcher and its tests and reports zero closed-unmerged PRs. The target's single folded snapshot cannot corroborate the remaining path history (`brief.md:158`, `tests/test_skeleton.py:25`). |
| C2 Reproduction (red pre-fix) | PASS | Restoring the folded stub let all 26 matcher tests collect and fail in their bodies on missing API names, so this is a genuine missing-functionality reproduction (`tests/test_bill_matcher.py:96`, `gate-logs/C4-verify.log:917`). |
| C3 Change | PASS | The batch matcher stays within the bill-linking scope and preserves the bank-row boundary. Its per-row output carries only a key and the three document fields, and #27's reader and fake are untouched (`src/autobook/pipeline/bill_matcher.py:229`, `src/autobook/pipeline/bill_matcher.py:522`). |
| C4 Verification (red→green) | PASS | Independent matcher rerun went from 26 failures to 26 passes. Frozen logs show the full bundle went from 26 failures and five passes to 31 passes, CI passed, and the Docker test environment collected 728 tests (`gate-logs/C4-verify.log:918`, `gate-logs/C4-ci.log:100`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether to reopen scope for a consistent Paperless read or accept the additional residual — a checksum change across the two reads can create links that neither stable state permits, even without retyping or a previously linked copy (`src/autobook/pipeline/bill_matcher.py:303`, `src/autobook/pipeline/bill_matcher.py:547`, `brief.md:140`). |
| T1 Structure | PASS | The pure matcher and reader-backed entry point are separable, and frozen row and result records let callers carry evidence without mutating bank data (`src/autobook/pipeline/bill_matcher.py:123`, `src/autobook/pipeline/bill_matcher.py:486`, `tests/test_bill_matcher.py:586`). |
| T2 Shape | FAIL | The threat-model touch check passes, but the model limits mutable-read exposure to two named cases. Its assurance needs to cover the checksum split demonstrated below (`.oss-scanner/threat_model.md:67`, `.oss-scanner/threat_model.md:246`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The focused tests exercised ordered reads, no queries for an empty batch, both calendar endpoints and unchanged reader exceptions. The new path uses the existing Paperless reader and adds no ledger I/O (`tests/test_bill_matcher.py:634`, `tests/test_bill_matcher.py:673`, `tests/test_bill_matcher.py:687`). |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate audits the PR description and commit message at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the boundary test detect renamed dynamic imports. The syntax walk returns no findings when `import_module` is imported as `load` and called, so the test can pass with a prohibited ledger import (`tests/test_bill_matcher.py:549`, `tests/test_bill_matcher.py:570`, `tests/test_bill_matcher.py:611`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the exact-match and confirmed-correspondent policy and decide what Paperless read guarantees D3/D4 require before persisting links or using them for document-keyed rules (`docs/design/architecture/05-building-block-view.md:404`, `docs/design/architecture/05-building-block-view.md:455`). |

### Independent probes

- Using the existing two-state fake, I matched an outgoing and an incoming row for 4290 EUR against bill 3 and credit note 7. Both documents shared checksum A in the first state and checksum B in the second, with their kinds and all other fields held fixed. Each stable read returned `out = (ambiguous, None, 1)`, `in = (ambiguous, None, 1)`, and `conflicts = 1`. Reading bills from the first state and credit notes from the second returned `out = (linked, 3, 1)`, `in = (linked, 7, 1)`, and `conflicts = 0`. The two returned records share neither ID nor checksum, so the matcher cannot recover the conflict from the observed data. The brief excludes adding a snapshot or version check in this slice. (`tests/test_bill_matcher.py:143`, `src/autobook/pipeline/bill_matcher.py:297`, `brief.md:140`)
- For one outgoing row, two separate valid exact-total bills gave `(ambiguous, None, 2)`. Changing the first total from `EUR42.90` to `EUR42.900` produced `(linked, 7, 1)` and one `too_many_decimals` skip. The reader reports the skip count without document identity, so sign-off also needs to settle whether links remain acceptable when a skipped document could have competed for the row. (`src/autobook/pipeline/paperless.py:461`, `src/autobook/pipeline/bill_matcher.py:554`, `brief.md:62`)
- The C5 guard check found no probe that hides an eager dependency. The `try` around `hash` validates the row's opaque key, and the other exception handlers identify invalid inputs by position. (`src/autobook/pipeline/bill_matcher.py:144`, `src/autobook/pipeline/bill_matcher.py:435`, `src/autobook/pipeline/bill_matcher.py:449`)

### Gate evidence and host limits

- The local `nox -s gate` ran spelling and docs successfully, and the licence scanner's 52 unit tests passed. Package installation was blocked by PyPI DNS, the bundle's skeleton import needed missing `scikit-learn`, and the local Paperless HTTP harness could not open loopback sockets. The frozen CI log records successful formatting, lint, types, 708 tests, a runtime licence scan with zero problems, spelling and docs. (`gate-logs/C4-ci.log:13`, `gate-logs/C4-ci.log:70`, `gate-logs/C4-ci.log:80`, `gate-logs/C4-ci.log:100`)
- The reviewer host could not access the Docker daemon. The frozen testenv log records the book-image build step and successful collection of 728 tests. The checksum and skipped-total probes used the in-memory fake. (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`)
- The patch reverse-check and whitespace check passed after restoring the target. The two paths named by the threat-model gate were independently confirmed in the diff. (`gate-logs/T2-threat-model.log:10`)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 28 / bill-matcher

I tried to refute the evidence, the fix and the verdict.

**Evidence, re-run at `$PDCA_TARGET`. I could not refute it.**
- Green: with the patch, all 26 tests in `tests/test_bill_matcher.py` pass. In my sandbox, one `tests/test_skeleton.py` test fails because `sklearn` is missing from the system Python, which `src/autobook/pipeline/classifier.py:30` imports. That is an environment fault, not a finding, and `gate-logs/C4-verify.log` shows 31/31 in the harness venv.
- Red: I put the base stub back (`git show HEAD:src/autobook/pipeline/bill_matcher.py`) in a scratch copy. All 26 tests then run and fail with `AttributeError` inside their bodies. There is no collection or setup error, which matches "26 of 31 failed".
- The tests drive the production `read_and_match_bills` and `match_bills` through #27's real `FakePaperless`. The two reader wrappers (`tests/test_bill_matcher.py:202-260`) only pick which fake answers.
- Every literal in criteria (1)–(12g), and every count in the (11) table, is asserted: `tests/test_bill_matcher.py:297-817`.
- The AST walk (`:539-583`) resolves relative imports and self-tests the brief's literal sources. It runs after assertions that call the new API (`:586-628`), so it does not pass against the stub.

**Fix: rules 1–6 against `src/autobook/pipeline/bill_matcher.py`. I could not refute them for inputs the matcher can see.**
- Grouping is transitive over checksum and document ID (`:297-322`).
- A conflict is either more than one form of one document or terms that differ (`:331-333`).
- A consumed invoice is dropped if consistent and kept if conflicting (`:381-382`).
- In `_candidates`, the fit is overwritten form by form (`:396`). For a consistent invoice every form has the same five terms, so the order of forms cannot change the result. For a conflicting invoice the fit is never used.
- The window and the query range are both computed on ordinals and clamped (`:362-365`, `:469-483`).
- I found nothing against the rubric: no float, no `autobook.book` or `beancount` import, and no token, key or name in an error message.

All three findings below come from one blind spot. The matcher can only group and compare the copies that the reader **returns**. A copy the reader skips (bad total) or never fetches (outside the queried range) is invisible to it. I ran each case through the test module's own `read()` helper.

- NEEDS-HUMAN [impl] — The consumed-invoice residual at `docs/design/architecture/05-building-block-view.md:487-490` and `.oss-scanner/threat_model.md:248-250` names only two ways the linked copy can go missing: "deleted in paperless, or its `created` date moved out of the range". It leaves out a reader **skip**. Failing case: documents 10 (`EUR42.90`) and 11 (total field empty) share a checksum, and 11 is passed as already linked. The reader skips 11 (`missing_total`), so the matcher returns `{'r': ('linked', 10, 1)}` and the invoice is linked a second time. The same thing happens when 11 is retyped to a type outside the configured lists. Fix: reword both residuals to "missing from the read for any reason, e.g. deleted, retyped to an unconfigured type, its total no longer readable, or `created` moved out of range". This is a documentation fix only. The code behaviour is the residual the brief already accepts.
- NEEDS-HUMAN [impl] — `docs/design/architecture/05-building-block-view.md:472-474` says, with no qualification, that "copies that disagree … make a conflicting invoice, which can only make a row ambiguous". The threat model says the same at `.oss-scanner/threat_model.md:140` ("copies that disagree never link"), and so does the module docstring at `src/autobook/pipeline/bill_matcher.py:10-13`. All three are false whenever the disagreeing copy is not in the read. Two failing cases:
  - (P1) Documents 20 (`EUR42.90`) and 21 (`42.91`, no currency) share a checksum. The reader skips 21 (`no_currency`), the invoice looks consistent, and the row gets `('linked', 20, 1)` with `conflicts == 0`. If 21's total is parseable (`EUR42.91`), the same pair gives `('ambiguous', None, 1)`.
  - (P2) Document 21 is `EUR42.91`, but its `created` is 200 days earlier, outside the queried range. The row gets `('linked', 20, 1)`. Adding one unrelated row posted on that earlier date widens the range enough to fetch 21, and the same row becomes `('ambiguous', None, 1)`. So a row's link depends on unrelated rows in the batch. That still satisfies "depends only on the batch as a set", but nothing in the docs mentions it.

  Fix: qualify the claim to "copies that disagree **among those read** …", and add "a disagreeing copy the reader skips or does not fetch is invisible" to the residuals.
- NEEDS-HUMAN [human] — The brief's invariant ("A link exists only when … **the invoice reads the same in every copy**", brief.md:62) cannot be fully delivered on #27's reader API. `PaperlessReader.bills` (`src/autobook/pipeline/paperless.py:172-187`) returns skipped documents only as counts, with no checksums, and has no lookup by checksum. So P1, P2 and the double link above cannot be closed inside this slice. Options for the human:
  - accept them as staging-era residuals, together with the retyping residual;
  - widen #27's `BillQueryResult` so it names the checksums of skipped documents (that edits #27's API, which the brief puts out of scope);
  - have #29 or #41 treat any non-zero `skipped` count in the batch as a reason to downgrade `linked`.

  The reviewer's "invariant restored" verdict should be read with this limit in mind.

To sum up: the red→green proof is genuine and the fix follows rules 1–6 for everything the reader returns. The refutations are limited to copies the reader does not return. Two of them are wording fixes in the docs and threat model, and one needs a scope decision from a human.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 28 / bill-matcher

**Attacker-reachable inputs this diff touches:** paperless-ngx metadata (threat model *Where untrusted input enters* #7). That covers the bill list itself, duplicate uploads, `total_cents`/`currency`/`created`/`correspondent_id`/type/tags, and `original_checksum`, all of which a **document author** or paperless's own model can set, and which can change between the matcher's two queries. Through the reader that data reaches `src/autobook/pipeline/bill_matcher.py:297-429` (invoice grouping, candidates, pairing) and `:522-563` (the two queries). The bank-row fields (`amount_cents`, `currency`, `post_date`, `token`) are statement-derived. In this diff they are only compared for equality and are never parsed or echoed. Nothing calls the matcher yet (`bill_matcher.py:20`).

## Findings

None at any severity on the threat model's scale. Here is what I checked:

- **A document cannot create a link** (*What must hold*: "A document link changes nothing else"; High: "a wrong document link is written").
  - Copies are grouped by checksum **or** document ID, transitively (`bill_matcher.py:303-321`).
  - An invoice is conflicting if any document has more than one form, or if any two forms differ on total, currency, created, correspondent or kind (`:331-333`). A conflicting invoice is never paired (`:411`).
  - A consumed conflicting invoice stays a candidate (`:381`). So a disagreeing copy, a retyped document or a document seen under two checksums can only add candidates or block a pair. None of them can pick a bill.
  - Within a consistent invoice every form has the same five terms, so the fit and the window are the same whichever form is used (`:389-396`). The result does not depend on the order of forms.
  - Invoices are ordered by lowest document ID (`:310`), and `claims` is a `Counter` over sets of positions (`:405`). Nothing depends on input order.
  - The tests cover the hostile cases, not just the friendly one: `tests/test_bill_matcher.py:700-821` (12a–12g plus two records for one document) and `:477` (≥20 seeded permutations including the greedy chain).
- **A weak or correspondent-less bill cannot feed a rule.** A weak fit only ever yields `doc_match="weak"`, never `"linked"` (`:415`). Weak candidates count toward ambiguity (`:408`), so a forged correspondent-less equal-amount bill can only make a row *fail* to link. The invariant allows that ("can only fail to link"). A strong fit needs a confirmed association keyed by correspondent ID (`:355-359`). A forged bill that paperless assigns to a confirmed correspondent is the existing *Known gap* "A wrong bill can be linked", and this diff does not widen it.
- **A link changes nothing else.** `BillMatch` carries only `key`, `doc_match`, `doc_id` and `doc_candidates` (`:229-242`), so there is no amount, date, account or posting. `BankRow` is frozen and re-checked (`:123-164`). The module imports nothing from `autobook.book` (`:28-38`), and the test checks this with a full-dotted-name AST walk (`tests/test_bill_matcher.py:586`).
- **No personal data in errors or results.** Every `_fail` message names a field, a position or a type name, never a token, row key, type name or correspondent (`:73-117`, `:193-209`, `:435-466`). Associations are keyed by correspondent **ID** (`:108-117`), so no correspondent name enters the matcher. `BillMatchReport.bills` carries `Bill` records (IDs, checksum, amounts, dates, tag IDs), which matches the threat model's "IDs, checksums, amounts and dates only". The test fixtures use the invented testenv world (`Beispielmarkt GmbH`, `BEISPIELMARKT`). There is no real memo, IBAN or document.
- **Money is exact.** Amounts are compared as `int` cents with `currency` (`:384`, `:390`). There is no float or money-string parsing; that stays in #27.
- **No crash or hang from documents.**
  - Window arithmetic uses ordinals (`:362-365`), and the query range is clamped to the calendar (`:469-483`). This is tested at `date.min`/`date.max` (`tests/test_bill_matcher.py:673`).
  - `Bill` is a frozen dataclass whose fields are all hashable (`paperless.py:143-153`, `tag_ids` is a tuple), so building the `frozenset`/`set` of forms cannot raise.
  - Grouping is roughly quadratic in the number of copies that share one checksum. I measured it with synthetic data on the patched tree: 8,000 same-checksum documents take 0.18 s. That is in proportion to the input, so it is not a finding.
- **Reader errors propagate unchanged** (`:548-555`, tested at `tests/test_bill_matcher.py:687`). The matcher adds no `__context__` that could carry a response.
- **Stamp, token, writes and model adapter:** none of these is touched. The matcher does no I/O beyond `reader.bills(...)`, writes nothing to paperless or the ledger, and sends nothing to the model.
- **Residuals.** The two cases where a link can still be created are: the linked copy missing from the read, and a credit note retyped to a bill between the queries. Both are recorded as *Known gaps* in the threat model and deferred to staging (build step 3), to be rated High once #41 writes links. They are settled for this review. This diff does not reach past them, because nothing calls the matcher.

The gate evidence agrees. `C4-verify`: red without the fix (26 of 31 failed), green with it. `T2-threat-model`: the threat model was updated alongside `bill_matcher.py`.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art for the changed architecture, threat-model and skeleton paths. The brief records merged history by path for the matcher and its tests and reports zero closed-unmerged PRs. The target's single folded snapshot cannot corroborate the remaining path history (`brief.md:158`, `tests/test_skeleton.py:25`).
- [ ] C5 Causal adequacy — Decide whether to reopen scope for a consistent Paperless read or accept the additional residual — a checksum change across the two reads can create links that neither stable state permits, even without retyping or a previously linked copy (`src/autobook/pipeline/bill_matcher.py:303`, `src/autobook/pipeline/bill_matcher.py:547`, `brief.md:140`).
- [ ] T5 Judgment — Make the boundary test detect renamed dynamic imports. The syntax walk returns no findings when `import_module` is imported as `load` and called, so the test can pass with a prohibited ledger import (`tests/test_bill_matcher.py:549`, `tests/test_bill_matcher.py:570`, `tests/test_bill_matcher.py:611`).
- [ ] Validation — fitness-to-purpose — Approve the exact-match and confirmed-correspondent policy and decide what Paperless read guarantees D3/D4 require before persisting links or using them for document-keyed rules (`docs/design/architecture/05-building-block-view.md:404`, `docs/design/architecture/05-building-block-view.md:455`).
- [ ] The consumed-invoice residual at `docs/design/architecture/05-building-block-view.md:487-490` and `.oss-scanner/threat_model.md:248-250` names only two ways the linked copy can go missing: "deleted in paperless, or its `created` date moved out of the range". It leaves out a reader **skip**. Failing case: documents 10 (`EUR42.90`) and 11 (total field empty) share a checksum, and 11 is passed as already linked. The reader skips 11 (`missing_total`), so the matcher returns `{'r': ('linked', 10, 1)}` and the invoice is linked a second time. The same thing happens when 11 is retyped to a type outside the configured lists. Fix: reword both residuals to "missing from the read for any reason, e.g. deleted, retyped to an unconfigured type, its total no longer readable, or `created` moved out of range". This is a documentation fix only. The code behaviour is the residual the brief already accepts.
- [ ] `docs/design/architecture/05-building-block-view.md:472-474` says, with no qualification, that "copies that disagree … make a conflicting invoice, which can only make a row ambiguous". The threat model says the same at `.oss-scanner/threat_model.md:140` ("copies that disagree never link"), and so does the module docstring at `src/autobook/pipeline/bill_matcher.py:10-13`. All three are false whenever the disagreeing copy is not in the read. Two failing cases:
- [ ] The brief's invariant ("A link exists only when … **the invoice reads the same in every copy**", brief.md:62) cannot be fully delivered on #27's reader API. `PaperlessReader.bills` (`src/autobook/pipeline/paperless.py:172-187`) returns skipped documents only as counts, with no checksums, and has no lookup by checksum. So P1, P2 and the double link above cannot be closed inside this slice. Options for the human:
- [ ] **Criterion (10)'s import check cannot work with the cited callsite as written.** The brief says the test asserts "`bill_matcher` imports nothing from `autobook.book`… on the module's syntax tree, as `tests/test_import_boundary.py` reads modules". It cites `imported_modules` at `tests/test_import_boundary.py:23-25,:35` as the peer to mirror. But `tools/licences/check_licences.py:529-545` returns only the **top-level** module (`a.name.split(".")[0]`, `node.module.split(".")[0]`), and it skips relative imports (`node.level == 0` only). So `from autobook.book import x` reports as `"autobook"`. That is the same top level the matcher must import for `autobook.pipeline.paperless`/`autobook.contracts`. `from ..book import x` is not reported at all. A test that mirrors the peer is therefore either always failing or vacuous. The brief should name the check that's actually needed: walk `ast.Import`/`ast.ImportFrom` itself, compare full dotted names, and resolve or refuse relative imports.
- [ ] **"With the production change reverted, every one of these tests fails" is false for the AST sub-assertion.** The reverted stub (`bill_matcher.py:11-18`) imports nothing, so a "no `autobook.book` import" assertion passes on the red leg. It only stays red if the same test body first touches a new name. The Falsifiability section makes the same promise ("each test runs and fails"). The brief should require (10)'s AST check to share a body with an assertion on new names, or drop the "every test fails" claim. Otherwise C4's red count and the stated criterion disagree.
- [ ] **The mutation check against iteration 3 is weak and may not be reachable.** Re-plan note: "(12a)–(12d), (12f) and (12g) must fail against iteration 3's `bill_matcher.py`… on assertion values". Every (12) case asserts `conflicts == 1`, and `conflicts` is new in this iteration (Re-plan (b)). So iteration 3's matcher fails all of them on the missing field, not on the link values. The check proves nothing about rule 1. Also, Do "reads ONLY this file" (brief line 3), and the brief gives no path or commit from which Do can get iteration 3's module (`results/issue_28/iteration-v3/` is a harness path, not on the target). Either drop the check, or specify it on the per-row tuples only, with a concrete location for the iteration-3 file.
- [ ] **Expected values for (11)'s counts are not literal for (12a)–(12g).** The brief says "The test asserts all four on… each of (12a)–(12g)". It gives literal values only for `conflicts` (1) and partially for `bills` ("no conflicting invoice appears"). `duplicates_dropped` and `skipped` are left for Do to derive, and Do will derive them from its own implementation, so those assertions confirm themselves. For example, the (12d) mixed read should be `duplicates_dropped == 2` (ids {3,4,5,7}, invoices {3,4,5},{7}), and (12e) mixed `== 0`. Pin these in the brief like the per-row tuples.
- [ ] **The rule change leaves the docs disagreeing with proposal 0002.** Rule 1 replaces 0002 §4.3's "deduplicated by `original_checksum`" (sources/0002…md:326-329) with grouping by checksum *or* id plus never-pair on conflict. The reasoning is sound. But the brief puts 0002 out of scope ("Proposal 0002… is out of scope here"), so ch.5/ch.6 will state rules the proposal they cite does not contain. AGENTS.md says architecture describes the system, and here the design and the architecture would disagree. The human should confirm that this is acceptable, or allow a one-line 0002 note (it is a draft, "edit freely").
- [ ] **Scope is large for one bundle; this is the risk most likely to strand a fourth attempt.** One logical change, but the patch is ~16 KB of production code, two API functions, about 30 distinct test scenarios, five two-state cases, ch.5, ch.6 and threat-model text. Sign-off already decided "no split", so this is not a new fault. I note it only because the Difficulty line says "medium", which understates the review surface Do/Check will spend.
- [ ] T5 Judgment — Confirm the upstream path-history and closed or rejected work check — the brief records the matcher and test path search and reports no closed-unmerged PRs, but the one-commit target has no remote or PR history to corroborate it. `brief.md:85`
- [ ] T5 Judgment — Confirm prior-art coverage for the affected paths and decide whether mutable Paperless data is acceptable for D3/D4. The supplied tree has one synthetic commit, and the reverse-retyping replay produced both strong links with zero reported conflicts. `brief.md:85`, `src/autobook/pipeline/bill_matcher.py:355`
- [ ] **Copies of one invoice that disagree are still resolved by taking the lowest id.** `src/autobook/pipeline/bill_matcher.py:241-248` keeps the lowest document id in a checksum group without checking that the copies agree on kind, total or currency. Concrete case, which I ran against the target: doc 7 (typed as a bill) and doc 8 (the same `original_checksum`, typed as a credit note), with an `out` row and an `in` row of 40.00 EUR each. The result is `out → ("linked", 7, 1)`, `in → ("none", None, 0)`.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — T5 Judgment — Make the boundary test detect renamed dynamic imports. The syntax walk returns no findings when `import_module` is imported as `load` and called, so the test can pass with a prohibited ledger import (`tests/test_bill_matcher.py:549`, `tests/test_bill_matcher.py:570`, `tests/test_bill_matcher.py:611`).; The consumed-invoice residual at `docs/design/architecture/05-building-block-view.md:487-490` and `.oss-scanner/threat_model.md:248-250` names only two ways the linked copy can go missing: "deleted in paperless, or its `created` date moved out of the range". It leaves out a reader **skip**. Failing case: documents 10 (`EUR42.90`) and 11 (total field empty) share a checksum, and 11 is passed as already linked. The reader skips 11 (`missing_total`), so the matcher returns `{'r': ('linked', 10, 1)}` and the invoice is linked a second time. The same thing happens when 11 is retyped to a type outside the configured lists. Fix: reword both residuals to "missing from the read for any reason, e.g. deleted, retyped to an unconfigured type, its total no longer readable, or `created` moved out of range". This is a documentation fix only. The code behaviour is the residual the brief already accepts.; `docs/design/architecture/05-building-block-view.md:472-474` says, with no qualification, that "copies that disagree … make a conflicting invoice, which can only make a row ambiguous". The threat model says the same at `.oss-scanner/threat_model.md:140` ("copies that disagree never link"), and so does the module docstring at `src/autobook/pipeline/bill_matcher.py:10-13`. All three are false whenever the disagreeing copy is not in the read. Two failing cases:. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
