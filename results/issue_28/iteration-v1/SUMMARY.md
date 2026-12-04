# Result — issue 28 / bill-matcher

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: This is missing functionality, not a regression. `src/autobook/pipeline/bill_matcher.py:13-18` is the skeleton stub (`__all__ = ["match_bills"]`; `match_bills()` raises `NotImplementedError`). Nothing pairs a bill with a bank row. Proposal 0002 §4.2–§4.3, ch.5 *Bill matcher* (`docs/design/architecture/05-building-block-view.md:401-418`) and ch.6 §6.4 (`06-runtime-view.md:199-225`) specify the matcher: exact amount, a date window, a correspondent constraint, one-to-one across the batch, order-independent, duplicates dropped by `original_checksum`, and `doc_match = weak` for a bill without a confirmed correspondent. #27 (wave 1 of this run) supplies the bill source: the `PaperlessReader` protocol, the `Bill` record and the in-memory fake `tests.fakes.paperless`.
- Success criterion: A new gate-run test module, `tests/test_bill_matcher.py`, passes with the patch applied. Its batches are synthetic, and its bills come from #27's in-memory fake. Every name this patch adds to `autobook.pipeline.bill_matcher` is reached **inside the test function bodies**, by attribute access or a local import; none is imported at module level or in a fixture (see Falsifiability). Importing the module itself, `tests.fakes.paperless` and `autobook.pipeline.paperless` at module level is fine, because all three exist on the **wave-folded** base. The flow builds this bundle only after #27 is accepted and folded into `$PDCA_VERIFY_BASE` (`Depends on: 27`). **Start condition for Do:** if `src/autobook/pipeline/paperless.py` or `tests/fakes/paperless.py` is missing from the base Do gets, stop and report it; do not build #27's pieces here. The bills come from #27's API **as #27's brief pins it**, and nothing else is assumed:
  - `Bill` carries the document id, the total as integer cents plus currency (#27 parses `EUR42.90` → 4290 `EUR`, so **this matcher parses no money string**), `created` as a `datetime.date`, the correspondent id or `None`, the document-type id, tag ids and `original_checksum`;
  - the reader's bill query takes document-type **names**, an inclusive created range and the monetary field name, and returns the records plus skip counts by reason;
  - the fake is built from a list of synthetic documents.
  The test records the reader's calls with **its own** recording wrapper around the fake, a `PaperlessReader` that delegates. It does not rely on the fake recording anything. The asserted per-row result is `(doc_match, doc_id, doc_candidates)`. The tests assert:
  **(1) Linked.** One `out` row, 4290 EUR, merchant token `BEISPIELMARKT`, posted 2026-01-05. One bill (a bill type), `EUR42.90`, `created` 2026-01-02, whose correspondent's confirmed association contains `BEISPIELMARKT`. With window `before=5, after=10`, the row gets `("linked", <that doc id>, 1)`.
  **(2) Ambiguity stays unlinked.** Two equal bills in the window for one row gives `("ambiguous", None, 2)`. Two equal rows and one bill gives `("ambiguous", None, 1)` for **both** rows. A row with one association-compatible candidate and one *weak* candidate (no correspondent) gives `("ambiguous", None, 2)`, because weak candidates count toward ambiguity.
  **(3) Duplicates by checksum.** Two documents with one `original_checksum`, against one matching row, give `("linked", <the lower doc id>, 1)`.
  **(4) Weak.** A bill without a correspondent gives `("weak", <doc id>, 1)`. So does a bill whose correspondent has **no** confirmed association.
  **(5) Associated elsewhere.** A bill whose correspondent's confirmed association holds only *other* tokens is **not a candidate**: `("none", None, 0)`.
  **(6) The window is inclusive and asymmetric.** With `before=3, after=7`, a row posted at `created − 3` days and one at `created + 7` days each link in their own batch. One posted at `created − 4` and one at `created + 8` get `none`.
  **(7) Exactness.** A 1-cent difference, a currency other than the row's, a bill type against an `in` row, and a credit-note type against an `out` row each give `none`. A credit note against an `in` row links.
  **(8) Earlier links.** A bill whose id is passed as already linked is not a candidate. **And no copy of it is either:** documents 10 and 11 share one `original_checksum`, 11 is passed as already linked, and a matching row gets `("none", None, 0)`. Deduplication would otherwise keep 10, and the invoice would be linked a second time.
  **(9) Order-independence.** One mixed batch combines the rows and bills of cases (1), both sub-cases of (2), (3), (4) (both kinds of weak), (5) and (7). Each case uses its **own amount**, so the cases cannot interact. The whole batch uses window `before=5, after=10`. It also holds a **chain** where a greedy, order-dependent matcher would link: two `out` rows of 1234 EUR, A posted 2026-01-10 and B posted 2026-01-21, and two weak bills of `EUR12.34`, b1 created 2026-01-12 (a candidate for A and B) and b2 created 2026-01-25 (a candidate for B only). The rules give A `("ambiguous", None, 1)` and B `("ambiguous", None, 2)`: A's only candidate is a candidate for two rows, and B has two. The test first asserts the unshuffled result mapping, row by row, against **literal expected values** (every case's own expected result plus the chain's). Then at least 20 seeded random permutations of the rows **and** of the list the fake is built from must each give exactly that mapping. Cases (6) and (8) and the reader composition (11) stay in their own tests.
  **(10) A link changes nothing else.** The input rows compare equal before and after, and are frozen. A result carries only the row's key and the three doc fields: no amount, date or account field and no posting. `bill_matcher` imports nothing from `autobook.book`, which the test asserts on the module's syntax tree, as `tests/test_import_boundary.py` reads modules.
  **(11) Reading bills for a batch.** The function that takes a `PaperlessReader` calls the reader's bill query **exactly twice** per batch: once with the configured bill type names and once with the credit-note type names. Each call passes the monetary field name and the created range `[min(post_date) − after, max(post_date) + before]`, and the test's recording wrapper captures both calls. A bill's kind (bill or credit note) is the query that returned it. #27's `Bill` carries the document-type **id**, not the name, so the kind is not read from the record. The function returns the per-row results together with four things: the reader's skip counts (summed over both calls), the number of checksum duplicates dropped, and the deduplicated bills it matched against (#29 reads `created` and the correspondent id of a paired bill from them). An empty batch makes no reader call.
  With the production change reverted, every one of these tests fails; with it applied, all pass.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Replace the stub with the bill matcher's real API, in `src/autobook/pipeline/bill_matcher.py`. Use #27's `Bill` record and `PaperlessReader` protocol; do not define a second bill type.
  **Inputs.**
  - *A bank row:* a frozen record holding an opaque hashable key, `amount_cents` (> 0), `sign` (`"out"`/`"in"`, as `autobook.contracts.Sign`), `currency`, `post_date` (`datetime.date`) and the normalised merchant `token`. Staging and admission do not exist yet (build step 3), so this record is the matcher's own.
  - *Configuration*, all required with **no defaults**:
    - `before_days` and `after_days`, non-negative integers. Proposal 0002 §4.2: "Defaults are set from D2's measurements, not chosen here."
    - The bill type names and the credit-note type names. They must be disjoint; overlap is a configuration error.
    - The monetary field name.
    - The **confirmed associations**: a mapping from paperless **correspondent id** to the set of merchant tokens confirmed for it. They are keyed by id, not name, so names never enter the matcher (ch.8 §8.5). How associations are derived, confirmed and stored is out of scope (proposal 0002 §4.4, the rules file, R2).
  - *The ids of bills already linked* by earlier batches (ch.6 §6.4 step 3). Their checksum groups are excluded (rule 1).
  **Semantics.** Exactly these rules; document them in ch.5:
  1. Deduplicate bills by `original_checksum` first, keeping the **lowest document id**. That keeps the choice deterministic. A checksum group with **any** member among the already-linked ids is dropped whole (criterion 8): the invoice is already consumed, whichever copy carried the link. Residual risk, recorded in ch.5: if the linked copy is absent from this batch's query result (deleted in paperless, or `created` moved out of range), the matcher cannot see its checksum. Storing linked checksums belongs to staging (build step 3).
  2. A bill is a **candidate** for a row when all of these hold:
     - the currency is equal;
     - the amount in cents is exactly equal;
     - the kind matches the sign (bill ↔ `out`, credit note ↔ `in`);
     - `created − before ≤ post_date ≤ created + after`, inclusive;
     - the bill is not already linked;
     - its correspondent is **compatible**: it has confirmed associations that include the row's token (a *strong* candidate), or it has no correspondent or no confirmed association at all (a *weak* candidate).
     A correspondent whose confirmed associations exclude the token is not a candidate.
  3. A row and a bill **pair** when the row has exactly one candidate (strong or weak) and that bill is a candidate for exactly one row of the batch. A strong pair is `linked`; a weak pair is `weak`.
  4. A row with candidates but no pair is `ambiguous`. A row with no candidates is `none`.
  5. `doc_candidates` counts the row's candidates after deduplication.
  6. `doc_id` is set for `linked` and for `weak` (the review-file hint names the document, proposal 0002 §7), and is `None` otherwise.
  **API shape.** One pure function over (rows, bills with their kind, configuration, already linked) → per-row results, with no I/O. A second function reads the batch's bills through a `PaperlessReader` (criterion 11: one query per kind) and calls the first. It returns the per-row results together with the reader's skip counts, the dropped-duplicate count and the deduplicated bills, because #29 reports the counts and reads lag and correspondent from the bills. Use #27's protocol exactly as briefed (the bill query by type names, created range and field name). If what #27 shipped differs, stop and name the difference in build-notes instead of reshaping #27's API here. Errors from the reader propagate unchanged: proposal 0002 *Risks* says an unreachable paperless is an explicit batch deferral, and this slice does not decide what happens then. Remove `match_bills` or make it the real entry point; `__all__` lists the real API. Add `autobook.pipeline.bill_matcher` to `IMPLEMENTED` in `tests/test_skeleton.py:22`.
  **Docs currency (same PR).** In ch.5 *Bill matcher* (`05-building-block-view.md:401-418`), document the API, the inputs and the six semantic rules above. Say plainly that weak candidates count toward ambiguity, that deduplication keeps the lowest id and drops a group with an already-linked member (with the residual risk of rule 1), that `doc_id` is set on `weak`, and that associations are keyed by correspondent id. In ch.6 §6.4 (`06-runtime-view.md:199-225`), align steps 2–5 with the same wording: step 3 lists "a confirmed correspondent association" as a candidate condition, which contradicts the weak rule of step 5 and of proposal 0002 §4.2. Proposal 0002 is a draft (ADR-0004: "edit freely") but is out of scope here.
  **Out of scope:**
  - writing to staging (step 3), the review file and its hint line (step 6);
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (49 of 54 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/bill_matcher.py — decide at sign-of
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of issue #28, which adds batch-wide matching of bank rows to Paperless bills and credit notes for document evidence.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines when exact cents, currency, direction, dates and correspondent evidence permit a unique match, and identifies the folded #27 reader contract the tests require. `brief.md:10`, `brief.md:50`, `src/autobook/pipeline/paperless.py:172` |
| C2 Reproduction (red pre-fix) | PASS | Stashing the matcher restored the stub and all 49 matcher cases failed inside their test bodies. The frozen bundle run also records zero setup or collection errors. `tests/test_bill_matcher.py:78`, `gate-logs/C4-verify.log:1935` |
| C3 Change | PASS | The patch stays within issue #28's matcher, tests and matching documentation. The result carries only a row key and evidence fields, keeping booking decisions and ledger writes outside this API. `src/autobook/pipeline/bill_matcher.py:172`, `tests/test_skeleton.py:25`, `docs/design/architecture/06-runtime-view.md:220` |
| C4 Verification (red→green) | PASS | Restoring the patch took the 49 matcher cases from failing to passing locally. The frozen runs show all 54 bundle tests passing with the fix, the full nox gate succeeding, and 751 tests collecting in Docker. `gate-logs/C4-verify.log:12`, `gate-logs/C4-ci.log:101`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep the composed matcher usable across the accepted date and window domain — its query bounds can overflow and abort the batch before reading any bills even when the pure matcher returns a valid pair. `src/autobook/pipeline/bill_matcher.py:148`, `src/autobook/pipeline/bill_matcher.py:320` |
| T1 Structure | PASS | The matcher delegates to #27's reader and keeps candidate selection pure. The boundary test checks frozen rows, the result fields and the absence of ledger imports. `src/autobook/pipeline/bill_matcher.py:270`, `tests/test_bill_matcher.py:448` |
| T2 Shape | NEEDS-HUMAN | Decide at sign-off whether to update the threat model to spell out that a weak result can carry a document ID only as a review hint — downstream consumers must use the match status before treating an ID as rule evidence. `.oss-scanner/threat_model.md:61`, `docs/design/architecture/05-building-block-view.md:473`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The reader tests confirm two bounded queries for a populated batch, zero queries for an empty batch, and propagation of a reader configuration error so the caller can defer. `tests/test_bill_matcher.py:515`, `tests/test_bill_matcher.py:538`, `tests/test_bill_matcher.py:549` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate recorded the deferral and will audit them at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the upstream path-history and closed or rejected work check — the brief records the matcher and test path search and reports no closed-unmerged PRs, but the one-commit target has no remote or PR history to corroborate it. `brief.md:85` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that weak candidates should prevent a unique strong link when both are eligible, and that a duplicate whose earlier-linked copy is absent from the queried batch is an acceptable residual risk until staging stores checksums. `docs/design/architecture/05-building-block-view.md:466`, `docs/design/architecture/05-building-block-view.md:480` |

### Evidence and host caveats

- The date-window reproduction used a synthetic bill for 4290 EUR with the same date as the bank row and a confirmed correspondent. With the ordinary 5-day-before and 10-day-after window, both `date.min` and `date.max` returned `("linked", 3, 1)` from the pure matcher but raised `OverflowError` in the reader-backed matcher. A normal posting date with a configured after window of 1,000,000,000 days gave the same disagreement. The current window test exercises ordinary inclusive endpoints. `src/autobook/pipeline/bill_matcher.py:320`, `src/autobook/pipeline/bill_matcher.py:321`, `tests/test_bill_matcher.py:259`
- The local nox rerun passed spelling and documentation checks. Tool and build dependencies could not be installed for its other sessions, and the combined host rerun hit an existing skeleton import that requires scikit-learn. The focused matcher rerun and all 19 import-boundary tests passed. The frozen nox log records 731 passing tests and successful format, lint, type, licence, spelling and documentation checks. `src/autobook/pipeline/classifier.py:30`, `gate-logs/C4-ci.log:71`, `gate-logs/C4-ci.log:101`
- The review sandbox denied access to the Docker socket and blocked local loopback sockets. The frozen Docker log supplies collection evidence for the declared `testenv` dependency. The binding matcher assertions used #27's in-memory reader, as specified in the brief. `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:42`, `brief.md:77`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 28 / bill-matcher

## The evidence

- **The red→green proof holds.** The verify log (`gate-logs/C4-verify.log`) shows 49 of 54 failed on the red leg. The 5 that passed are the `tests/test_skeleton.py` tests. **All 49** `tests/test_bill_matcher.py` items failed with `AttributeError` raised *inside the test body*, for example `tests/test_bill_matcher.py:78` (`bill_matcher.BankRow`).
  - There are no collection errors and no setup errors. Nothing new is imported at module level or in a fixture: lines 24–32 import only the module, #27's `paperless` and the fakes.
  - The tests drive the production `match_batch`/`match_bills` through #27's `FakePaperless`. They don't use a parallel re-implementation.
  - I re-ran the bundle locally and got 53 passed. The one failure (`test_skeleton.py::test_building_blocks_and_contracts_do_not_import_gnucash`) is my sandbox's missing `numpy` (`classifier.py:30`). That's an environment gap, not a finding.
- **I tried to break the tests and couldn't.**
  - (9) defeats a greedy matcher: the chain at `tests/test_bill_matcher.py:373-374,391-392` is asserted against literal values. It also shuffles both what the fake is built from and what each query returns (`:418-423`). The second shuffle matters because the fake returns bills ordered by id.
  - (11) uses asymmetric `before=3, after=7` (`:516-519`), so swapping `before` and `after` in the range at `src/autobook/pipeline/bill_matcher.py:320-321` would go red.
  - (8) covers both copies, 10 and 11, as the already-linked id (`:327`).
  - A matcher that ignores the bill→rows direction fails at `:179-188`.

## The fix

- NEEDS-HUMAN [impl] — **One retyped document aborts the whole batch.** `src/autobook/pipeline/bill_matcher.py:328-339` runs two separate reader queries. `_deduplicate` (`:217-219`) then raises `BillMatcherError` if one document id comes back with two different records or kinds.
  - **The failing case:** the user retypes document 3 in paperless from `Rechnung` to `Gutschrift` between the bill query and the credit-note query (both a person and a paperless workflow can do this). Document 3 then comes back from both queries with different `document_type_id`s.
  - I reproduced this with a delegating reader (`race_probe.py` in this sandbox). `match_batch` raised `BillMatcherError: bills: one document is given with two different records or kinds`, and the unrelated row `other` (999 cents) got no result.
  - **Why it matters:**
    - Proposal 0002 says "A missing or ambiguous document must never block or degrade a booking" (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:337`).
    - The rubric's *Failure granularity* class forbids "a per-row problem that halts the batch".
    - `BillMatcherError` is a `ValueError`, not a `PaperlessError` (`src/autobook/pipeline/paperless.py:101`). So a caller in #29 that treats `PaperlessError` as "defer the batch" will crash on it instead.
  - Refusing this input in the pure `match_bills` is fine (`tests/test_bill_matcher.py:636-640`), because there it's caller misuse. On the `match_batch` path it's a live race.
  - **Fix options:** in `match_batch`, drop the conflicting document's checksum group as a non-candidate and count it, which fails safe. Or raise a `PaperlessError` subclass so the batch deferral is explicit. Either way, add a test that uses a reader which retypes a document between the two calls.
- I tried to break these and couldn't:
  - **Window arithmetic** (`:251`, `:320-321`): both ends inclusive, asymmetric, verified by hand.
  - **`bool` posing as `int`**, in days, association keys and already-linked ids: refused by the `type(...) is int` checks at `:149`, `:164`, `:234`.
  - **Mutating the caller's associations dict after construction**: the dict is copied at `:145`.
  - **Two configured type names resolving to one paperless type**: `_named` matches by casefold, and config already refuses names that are equal under casefold (`:139-141`).
  - **Output order of `bills`**: deterministic, because groups are built in sorted-id order (`:221-227`).
  - **Leaking a merchant token or correspondent name in errors**: none found. Every `_fail` names only the field.
- Not a defect, just recorded. Deduplication runs before the window check (`:288-291`), as rule 1 says. So if copies of one invoice have different `created` or totals, the lowest id can stand for the group even when only a higher copy would match. That can only turn a link into `none`/`weak`, and it depends on the batch as a set, not on order. It fails safe and matches the brief.

## The verdict

- I found no claim in `check-gates.json` that the evidence doesn't support. C4-verify, C4-ci (fmt, lint, types, tests and licences all ran; the one skip is the GnuCash-era `test_testenv_book.py`) and C4-testenv-collect (751 collected) are backed by their logs.
- The brief's "Invariant to restore" says a duplicate document or a second candidate "can only *fail to link*". The retype race above is the one input where a document problem doesn't just fail to link: it aborts the batch.
- T2-threat-model is UNVERIFIABLE. I see no new trust boundary: the matcher only consumes `Bill` records that #27's reader has already parsed and validated, and opens nothing itself. The harness already lifts this to sign-off, so I'm not adding a separate item.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 28 / bill-matcher

**Attacker-reachable inputs this diff touches:** paperless-ngx metadata (threat model, *Where untrusted input enters* item 7: totals, `created`, correspondent id, `original_checksum`, and the document list itself, all under the **document author**'s control or simply wrong), arriving as #27's `Bill` records through `PaperlessReader.bills`; and the row's merchant `token`, which is derived from statement memo text (item 1, **counterparty**). Nothing in this diff writes to the book, staging, the review file, paperless or a model, and nothing calls it yet.

Rubric: `.oss-scanner/threat_model.md` (severity scale as written there); `AGENTS.md` reviewer protocol applied.

## Findings

- **Low** — `src/autobook/pipeline/bill_matcher.py` (patch lines 356-361, `_deduplicate`): **input:** the paperless document list (document author / paperless state). **What goes wrong:** if one document id comes back from both queries, or twice with different fields, `match_batch` raises `BillMatcherError` and the whole batch gets no links, when that one document could simply be dropped. This can happen if the document's type changes between the bill query and the credit-note query (a model-applied type, or a user editing in paperless during the run). Proposal 0002 §4.3 says a document problem must never block a booking. Today this is fail-closed: no link is made, and `match_batch` already lets reader errors from mid-walk list changes through unchanged (`src/autobook/pipeline/paperless.py:532-562`). So this is not a wrong link. It is a batch-level failure caused by one document. **Reproducer:** a recording reader whose second `bills()` call returns `Bill(document_id=10, …)` again, already returned by the first call. `match_batch` raises instead of returning results. The test at `tests/test_bill_matcher.py` (`test_input_that_would_make_order_decide_is_refused`) pins the raise as intended behaviour. I record this for #29/#41, the callers that will decide whether a matcher error defers the batch. Not tagged, because it is a deliberate fail-closed choice and nothing calls the matcher yet.
- NEEDS-HUMAN [impl] — `.oss-scanner/threat_model.md:52-55` (the *Bill matcher* component bullet) and `:184-186` (*Known gaps*): the T2 gate reports UNVERIFIABLE because `src/autobook/pipeline/bill_matcher.py` changed and the threat model did not (`gate-logs/T2-threat-model.log`). The threat model says it "should describe what the code does today". The matcher is now built, but its bullet does not say "(built; nothing calls it yet)" the way the paperless-client bullet at `:41` does. The residual risk this patch records in ch.5 is also missing from the threat model. That risk is rule 1's blind spot: an already-linked copy that is missing from this batch's query result lets another copy of the same invoice link again, and once #41 writes links that is a High "wrong document link". **Fix:** mark the matcher built and add that residual, deferred to staging (build step 3), under *Known gaps*. Then a later reviewer of #41 does not have to rediscover it. Documentation only; no code change.

## Checked, no finding

- **Exactness / misread totals:** a candidate needs the currency to be equal (case-sensitive), `total_cents == amount_cents` as integers, and the kind to match the sign (`bill_matcher.py` patch 387-396). No money string is parsed and no float is used. A misread total can only fail to link.
- **Ambiguity both directions:** `_row_match` links only when the row has exactly one candidate **and** `claims[doc_id] == 1`. Weak candidates count toward both. The chain case in test (9) defeats a greedy matcher. I found no input order that changes the result: `documents` is keyed by id, groups are built from `sorted(documents)`, and candidate selection reads only set membership. A conflicting duplicate id raises rather than picking one.
- **Correspondent constraint:** a correspondent whose confirmed set excludes the token gives no candidate. "Linked" requires a non-empty confirmed set that contains the token. An empty row token can never be strong, because association tokens must be non-empty. Associations are keyed by integer id, so no correspondent name enters the matcher. `MatcherConfig` copies the mapping into a `MappingProxyType` of frozensets, so a later mutation by the caller changes nothing.
- **Deduplication:** this needs a non-empty checksum, which the reader enforces (`paperless.py:244-247, 522-525`). The lowest id represents the group, and a group with any already-linked member is dropped whole. `already_linked` entries must be exactly `int`, so `"10"` or `True` cannot slip past. The out-of-batch residual is documented (see the bullet above).
- **A link changes nothing else:** `RowMatch` holds only key, `doc_match`, `doc_id` and `doc_candidates`. `BankRow` is frozen and checked with exact types. Test (10) asserts that nothing is imported from `autobook.book`. `weak` carries a `doc_id`, and ch.5/ch.6 say plainly that only `doc_match` decides linkage. Keeping a weak row away from rules is #43's job, not this diff's.
- **Privacy:** error messages name fields only, never a token, amount or id value. The module logs nothing and does no I/O except through the reader. `BatchMatch.bills` returns #27's `Bill` records, which hold only ids, cents, currency, date, tag ids and checksum. Fixtures use the testenv's invented names (`Beispielmarkt GmbH`/`BEISPIELMARKT`); I found no IBAN or real data.
- **Query range / resource use:** `[min(post) − after, max(post) + before]` is the correct inversion of the window. The work is rows × bills, bounded by that range. An empty batch makes no query.
- **Test coverage of attacker-reachable cases:** duplicate checksums, the already-linked copy, two-way ambiguity, weak-counts-toward-ambiguity, associated-elsewhere, off-by-one window edges, a 1-cent difference and permutation invariance all have tests. I found no friendly-path-only gap.
- **Gates:** C4-ci, C4-verify (49/54 red pre-fix, green post-fix) and C4-testenv-collect all pass according to the frozen logs.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Keep the composed matcher usable across the accepted date and window domain — its query bounds can overflow and abort the batch before reading any bills even when the pure matcher returns a valid pair. `src/autobook/pipeline/bill_matcher.py:148`, `src/autobook/pipeline/bill_matcher.py:320`
- [ ] T2 Shape — Decide at sign-off whether to update the threat model to spell out that a weak result can carry a document ID only as a review hint — downstream consumers must use the match status before treating an ID as rule evidence. `.oss-scanner/threat_model.md:61`, `docs/design/architecture/05-building-block-view.md:473`, `gate-logs/T2-threat-model.log:10`
- [ ] T5 Judgment — Confirm the upstream path-history and closed or rejected work check — the brief records the matcher and test path search and reports no closed-unmerged PRs, but the one-commit target has no remote or PR history to corroborate it. `brief.md:85`
- [ ] Validation — fitness-to-purpose — Confirm that weak candidates should prevent a unique strong link when both are eligible, and that a duplicate whose earlier-linked copy is absent from the queried batch is an acceptable residual risk until staging stores checksums. `docs/design/architecture/05-building-block-view.md:466`, `docs/design/architecture/05-building-block-view.md:480`
- [ ] **One retyped document aborts the whole batch.** `src/autobook/pipeline/bill_matcher.py:328-339` runs two separate reader queries. `_deduplicate` (`:217-219`) then raises `BillMatcherError` if one document id comes back with two different records or kinds.
- [ ] `.oss-scanner/threat_model.md:52-55` (the *Bill matcher* component bullet) and `:184-186` (*Known gaps*): the T2 gate reports UNVERIFIABLE because `src/autobook/pipeline/bill_matcher.py` changed and the threat model did not (`gate-logs/T2-threat-model.log`). The threat model says it "should describe what the code does today". The matcher is now built, but its bullet does not say "(built; nothing calls it yet)" the way the paperless-client bullet at `:41` does. The residual risk this patch records in ch.5 is also missing from the threat model. That risk is rule 1's blind spot: an already-linked copy that is missing from this batch's query result lets another copy of the same invoice link again, and once #41 writes links that is a High "wrong document link". **Fix:** mark the matcher built and add that residual, deferred to staging (build step 3), under *Known gaps*. Then a later reviewer of #41 does not have to rediscover it. Documentation only; no code change.
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/bill_matcher.py — decide at sign-of
- [ ] **The prerequisite has not been accepted, but the brief treats it as done.** `dependency-state.json` lists `"27": {"exists": true, "state": "PLANNED"}`. The brief says the opposite twice: Falsifiability says the base "carries #27's accepted patch via `$PDCA_VERIFY_BASE`", and the Success criterion says importing `tests.fakes.paperless` and `autobook.pipeline.paperless` at module level "is fine: all three exist on the base". On the target base neither exists: Glob finds no `src/autobook/pipeline/paperless.py` and no `tests/fakes/`. If Do starts before #27 is accepted and folded in, the module-level imports turn the red leg into a collection error, which the gate reports as UNVERIFIABLE. The brief should make "#27 accepted and folded into the verify base" an explicit start condition, not state it as a fact.
- [ ] **The criterion fixes the API of #27, which is not built yet, while the scope says #27's code must not change.** Criterion (11) expects four things from #27's code: a single bill query that takes "the configured bill and credit-note type names, the monetary field name, and the created range"; a fake that "records" that call; a reader that returns "skip counts"; and support for shuffling "the fake's documents" (criterion 9). Criteria (1) and (4)–(7) also need `Bill` to carry the correspondent **id**, `created`, `original_checksum`, the document type name and a money value. Scope then rules out "any change to `autobook.pipeline.paperless` or the fake, beyond what a defect … forces". #27 is only PLANNED, so none of these signatures has been checked against what it will actually ship. If #27 ships something different, #28 either fails (11) or changes #27's API and calls it a "defect", which is a hidden second change. The brief also doesn't say who turns `EUR42.90` into integer cents plus a currency. If the matcher has to parse that string, it is new money-parsing code, a MUST-check area under the AGENTS.md *Money* rules, and the brief does not plan for it. Fix: pin the brief to #27's accepted brief or criterion text, or write (11) only in terms of what #27 guarantees.
- [ ] **Criterion (9) cannot be met as written, and it checks almost nothing.** It requires "a mixed batch containing every case above". But case (6) is defined as rows that "each link in their own batch". Case (8) needs a different already-linked set, and case (11) is about the reader composition, not the pure function. Putting cases (1)–(7) in one batch also changes their results, because equal amounts in overlapping windows interact. The test only compares shuffled output with unshuffled output, so even a matcher that returns `none` for every row passes it. Fix: name which cases go into the mixed batch, and also assert the expected mapping for the unshuffled order.
- [ ] **Duplicates and "already linked" interact, and no test covers it.** Rule 1 removes duplicates by `original_checksum` and keeps the lowest id. Rule 2 then excludes bills that are already linked, **by id** (criterion 8). If an earlier batch linked one copy of an invoice, and the copy kept now is a different id (lowest copy deleted in paperless, `created` edited on one copy, or a copy outside the earlier batch's created range), that same invoice becomes a fresh candidate and can be linked a second time. Proposal 0002 §4.3 (lines 326-329) says deduplication exists to stop "one invoice consumed twice". The invariant section claims "a duplicate document … can only fail to link", but no test covers this case. Fix: either match already-linked by checksum as well, or add a case under (8): "a checksum-duplicate of an already-linked bill is not a candidate". Alternatively, record it as accepted residual risk.
- [ ] **The success criterion doesn't fully cover the issue's "done when".** Issue #28 says "Planted ambiguous pairs stay unlinked; a correspondent-less bill is weak; shuffling input order gives the same links." The brief covers the first two well, in (2) and (4). The third depends on (9), which, as described above, does not check that the right links are made. Fixing (9) fixes this too.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Keep the composed matcher usable across the accepted date and window domain — its query bounds can overflow and abort the batch before reading any bills even when the pure matcher returns a valid pair. `src/autobook/pipeline/bill_matcher.py:148`, `src/autobook/pipeline/bill_matcher.py:320`; T2 Shape — Decide at sign-off whether to update the threat model to spell out that a weak result can carry a document ID only as a review hint — downstream consumers must use the match status before treating an ID as rule evidence. `.oss-scanner/threat_model.md:61`, `docs/design/architecture/05-building-block-view.md:473`, `gate-logs/T2-threat-model.log:10`; **One retyped document aborts the whole batch.** `src/autobook/pipeline/bill_matcher.py:328-339` runs two separate reader queries. `_deduplicate` (`:217-219`) then raises `BillMatcherError` if one document id comes back with two different records or kinds.; `.oss-scanner/threat_model.md:52-55` (the *Bill matcher* component bullet) and `:184-186` (*Known gaps*): the T2 gate reports UNVERIFIABLE because `src/autobook/pipeline/bill_matcher.py` changed and the threat model did not (`gate-logs/T2-threat-model.log`). The threat model says it "should describe what the code does today". The matcher is now built, but its bullet does not say "(built; nothing calls it yet)" the way the paperless-client bullet at `:41` does. The residual risk this patch records in ch.5 is also missing from the threat model. That risk is rule 1's blind spot: an already-linked copy that is missing from this batch's query result lets another copy of the same invoice link again, and once #41 writes links that is a High "wrong document link". **Fix:** mark the matcher built and add that residual, deferred to staging (build step 3), under *Known gaps*. Then a later reviewer of #41 does not have to rediscover it. Documentation only; no code change.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
