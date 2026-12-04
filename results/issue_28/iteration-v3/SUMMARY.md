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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (55 of 60 failed), green with it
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

Issue #28 adds batch-wide matching of Paperless bills and credit notes to bank rows as evidence for review and downstream rules.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the changed paths before sign-off. The brief records a history search by matcher and test path and a closed-PR sweep. The supplied one-commit checkout has no remote or PR metadata to corroborate it. `brief.md:85` |
| C2 Reproduction (red pre-fix) | PASS | With the matcher stashed, the stub raised `NotImplementedError` and all 55 matcher cases failed inside their test bodies because the feature API was absent. `tests/test_bill_matcher.py:80`, `gate-logs/C4-verify.log:2221` |
| C3 Change | PASS | A row can receive document evidence without changing its amount, date, account or postings. The reviewed diff uses #27's reader and keeps the matcher independent of staging and ledger code. `src/autobook/pipeline/bill_matcher.py:30`, `src/autobook/pipeline/bill_matcher.py:180`, `tests/test_bill_matcher.py:450` |
| C4 Verification (red→green) | PASS | Independently observed 55 matcher failures before the fix and 55 passes after restoration. The frozen logs show all 60 bundle tests green, 737 CI tests passed and 757 Docker test-environment tests collected. `gate-logs/C4-verify.log:12`, `gate-logs/C4-ci.log:71`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve ambiguity when a document is observed under two checksums — both stable reads had two candidates, but replaying the change hid both alternate copies and produced a strong link. `src/autobook/pipeline/bill_matcher.py:247`, `src/autobook/pipeline/bill_matcher.py:298`, `tests/test_bill_matcher.py:643` |
| T1 Structure | PASS | The pure matcher and the reader entry point can be exercised independently, and both use the same batch-wide pairing rules. The skeleton now treats the matcher as implemented. `src/autobook/pipeline/bill_matcher.py:306`, `src/autobook/pipeline/bill_matcher.py:384`, `tests/test_skeleton.py:25` |
| T2 Shape | FAIL | Correct the documented retyping direction. With bills read first, a bill changed to a credit note appeared in both queries in the replay. A credit note changed to a bill appeared in neither. `docs/design/architecture/05-building-block-view.md:495`, `src/autobook/pipeline/bill_matcher.py:369` |
| T3 Runtime | PASS | The exercised batch entry point made two reads with the configured date bounds, skipped reads for an empty batch and propagated reader errors. The evidence for these matcher behaviors comes from the recording fake required by the brief. `tests/test_bill_matcher.py:495`, `tests/test_bill_matcher.py:541`, `tests/test_bill_matcher.py:560`, `tests/test_bill_matcher.py:701` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Decide whether to make the extra `conflicts` count part of #29's public input — the brief requires skip and duplicate counts, and consumers could come to depend on the added field and how it is counted. `brief.md:64`, `src/autobook/pipeline/bill_matcher.py:199` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the exact-match and confirmed-correspondent policy for downstream use — #29 will use the matcher to measure linkage, and later consumers must distinguish evidence eligible for rules or `autobook-doc` from weak hints. `docs/design/architecture/05-building-block-view.md:467`, `docs/design/architecture/05-building-block-view.md:481` |

### Reproduced conflict

I used the existing two-read fake with a EUR 42.90 outflow and compatible same-window bills. Document 3 had a EUR 99.99 total. It appeared as a bill with checksum A in the first read and as a credit note with checksum B in the second. Documents 4 and 5 were EUR 42.90 bills with checksums A and B respectively, and document 7 was a EUR 42.90 bill with a separate checksum.

| Reader state | Candidates for the outflow | Observed result |
|--------------|----------------------------|-----------------|
| Stable before the change | 5 and 7 | `("ambiguous", None, 2)` |
| Stable after the change | 4 and 7 | `("ambiguous", None, 2)` |
| Bill read before the change, credit-note read after it | 7 | `("linked", 7, 1)` |

The combined reads made document 3 the lowest ID for both checksums at once. That removed both alternate copies, even though document 3 never fit the row. The public matcher already accepts an ID observed with two checksums, and the live reader obtains the checksum of the current original version. The replay exercised the matcher with synthetic responses. `src/autobook/pipeline/bill_matcher.py:247`, `src/autobook/pipeline/paperless.py:522`, `tests/test_bill_matcher.py:576`, `tests/test_bill_matcher.py:799`

### Gate and host evidence

- The target includes #27's reader and fake. After the stash was popped, the reverse-apply check confirmed the supplied patch was restored. The matcher, import-boundary and contract suites passed 243 tests. The docs checks, spelling check and 52 licence-checker tests also passed locally. `src/autobook/pipeline/paperless.py:172`, `tests/fakes/paperless.py:55`, `noxfile.py:96`
- The local skeleton smoke test was blocked by missing scikit-learn, and local `nox -s gate` could not install its pinned tool and test dependencies. Loopback sockets and the Docker socket were denied in the review sandbox. The frozen CI log records format, lint, types, host tests, licences, spelling and docs passing. The frozen Docker log records successful collection only. The replay of an edit between the two reads used synthetic responses. `tests/test_skeleton.py:70`, `tests/test_paperless.py:115`, `gate-logs/C4-ci.log:101`, `gate-logs/C4-testenv-collect.log:10`
- The threat-model touch check agrees with the frozen log. The diff marks the matcher built, limits weak matches to review hints and documents the known duplicate-link risk deferred to staging. `.oss-scanner/threat_model.md:61`, `.oss-scanner/threat_model.md:248`, `gate-logs/T2-threat-model.log:10`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 28 / bill-matcher (iteration 3)

I found one refutation: a duplicate can create a link, which contradicts the patch's
own invariant claim. I could not refute anything else.

## Refutation

- NEEDS-HUMAN [human] — **When two copies of one invoice disagree, dropping one can create a link on another row.** This contradicts the claim at `.oss-scanner/threat_model.md:72-74` that "a duplicate … only fails to link". It also undercuts the reasoning the patch gives for conflicts at `docs/design/architecture/05-building-block-view.md:463-465`, that "dropping it would link rows it should have kept ambiguous". `_deduplicate` (`src/autobook/pipeline/bill_matcher.py:247-257`) keeps only the lowest id of a checksum group. The other copies' metadata is thrown away, even though paperless lets the user edit each copy's total, `created`, correspondent and type separately. I reproduced it with `match_bills` (probe in this sandbox, `probe_dup.py`). Setup: one `out` row `r1` at 4290 and one `r2` at 1000. Documents 3 (4290) and 9 (1000) share one checksum, and document 5 (1000) is unrelated. All are strong and in the window.
  - Result: `r1` gets `linked 3` and `r2` gets `linked 5`.
  - If 9 is treated as its own document, `r2` gets `ambiguous, 2`.
  - If the same disagreement is two forms of one id, both rows are `ambiguous`.

  So a copy that disagrees with the lowest id is handled less carefully than a document that changed between the queries. Brief rule 1 requires keeping the lowest id "with its metadata", so the builder followed the brief. Changing this is a scope decision: should copies whose `(total, currency, created, correspondent, kind)` disagree be grouped as one invoice in every form, the way `_Invoice.forms` already handles conflicts? If the rule stays, the threat-model bullet at `:72-74` needs rewording, because the invariant holds only when the copies agree.

## Attempted, could not refute

- **Red→green evidence** (`gate-logs/C4-verify.log`): the red leg fails 55 of 60 tests. Every `test_bill_matcher.py` failure is an `AttributeError` raised inside the test body, from `bill_matcher.BankRow`/`MatcherConfig` (e.g. `tests/test_bill_matcher.py:80`). It is not a collection or setup error. Module-level imports cover only modules that exist on the base (`tests/test_bill_matcher.py:25-34`). The 5 tests that pass are the skeleton tests. The tests call the production `match_batch`/`match_bills` through #27's `FakePaperless`, not a copy of the logic.
- **Order independence** (`tests/test_bill_matcher.py:348-426`):
  - The test asserts literal expected values first, including the greedy-defeating chain (`chain-a` `ambiguous,1`, `chain-b` `ambiguous,2`).
  - It then runs 25 seeds that shuffle the rows, the fake's build list and each query's result.
  - In production, `kept` is sorted (`bill_matcher.py:257`) and the claims are a `Counter` over sets, so there is no dependence on iteration order.
- **The change-between-queries fix (iteration 2)**: an invoice in two forms is never paired (`bill_matcher.py:298`) and only adds candidates and claims. Adding candidates cannot create a pair, because a pair needs exactly one candidate and a claim count of 1. So every pair in the union is also a pair in each stable snapshot. `tests/test_bill_matcher.py:643-676` checks this against both snapshots. A document retyped so that *neither* query returns it remains a risk; it is documented at `threat_model.md` Known gaps (`:255-259`) and ch.5. That is acceptable given the brief's two-query design.
- **Window and query range**:
  - `-before ≤ post−created ≤ after` (`bill_matcher.py:282`) matches the brief's inclusive, asymmetric rule.
  - The query range `[min−after, max+before]` (`:367-368`) is clamped by `_shifted` (`:336-343`), so the iteration-1 overflow is gone. `tests/test_bill_matcher.py:552-573` covers `date.min`, `date.max` and `10**9`.
- **Already linked**: a whole group is dropped if any member is linked (`bill_matcher.py:254-256`), tested for both 10 and 11 (`tests/test_bill_matcher.py:329`). `bool` and other non-`int` ids are refused (`:262-267`), so a bad id type cannot silently link a document again. The out-of-batch residual is recorded in the threat model and ch.5.
- **A link changes nothing**: `RowMatch` has exactly the four fields (`bill_matcher.py:172-183`). The module imports nothing from `autobook.book` (`:29-30`), and nothing outside the stdlib, `contracts` and `paperless`. Weak results carry `doc_id` with an explicit consumer caveat (ch.5 rule 6, `threat_model.md:68-71`). No float, ledger write or new dependency touches the money, ledger or licence rubric classes.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 28 / bill-matcher

**Attacker-reachable inputs this diff touches:** paperless-ngx metadata (entry 7 in `.oss-scanner/threat_model.md:140`): each `Bill`'s total, currency, `created`, correspondent id, `original_checksum`, and the document list itself, including duplicates and documents that change between the two queries. Statement-derived rows (`BankRow`: amount, sign, currency, post date, merchant token) also come in, but only as already-normalised values. Nothing calls the module yet.

Rubric: `.oss-scanner/threat_model.md` and the `AGENTS.md` review rubric. The current threat model's Known gaps already cover the out-of-batch second-link residual (`.oss-scanner/threat_model.md:248`) and the retype-between-queries miss (`:255`), so I did not raise either again.

## Findings

None. What I checked:

- **A link changes nothing else / Boundary.** `RowMatch` (`src/autobook/pipeline/bill_matcher.py:172-183`) holds only the key and the three doc fields. `BankRow` is frozen and checked again inside `match_bills` (`:320-322`). The only imports are `autobook.contracts` and `autobook.pipeline.paperless` (`:29-30`). No `beancount`, `gnucash` or `autobook.book`, and no I/O.
- **Money.** Totals are compared as integer cents with exact `==` (`:280`). `_check_row` refuses a non-`int` or `bool` amount (`:101-103`). The matcher parses no money string. Currency is compared exactly, so a mismatch fails to link (`:279`).
- **Wrong bill picked by chance / order deciding.** A pair needs exactly one candidate on the row side, exactly one claim on the bill side, and an invoice seen in one form only (`:298`). Weak candidates count toward ambiguity. Dedup keeps the lowest id over a `sorted` set (`:253-257`), and the single form is unpacked from a frozenset of size 1 (`:299`). I found no path where iteration order changes a result. The test's seeded permutations and greedy-defeating chain cover this (`tests/test_bill_matcher.py:348`).
- **Second link through a copy the matcher does see.** A checksum group with any already-linked member is dropped whole (`:254-256`). `already_linked` is type-checked so an id of another type cannot silently equal nothing (`:262-267`). Tested at `tests/test_bill_matcher.py:321`, `:330`.
- **Documents that change between the two queries.** A document returned in two forms stays a candidate in every form but is never paired (`:242-246`, `:289`, `:298`). It is also left out of `BatchMatch.bills` (`:390-395`). The batch is not aborted, which fixes the round-1 finding, and no new link is promoted, which fixes the round-2 finding. Tested at `tests/test_bill_matcher.py:608`, `:643`, `:679`. That covers the attacker-reachable cases, not only the friendly path.
- **Correspondent rule.** A bill whose correspondent's associations exclude the token is no candidate (`:284`). Only a bill with a non-empty confirmed set containing the token can be `linked` (`:301`). An empty association set is treated as unconfirmed, so the result is `weak`, never `linked` (tested `tests/test_bill_matcher.py:237`). Association tokens must be non-empty (`:168-169`), so an empty row token cannot reach `linked`.
- **Crash or hang from input.** The query bounds are clamped to `date.min..date.max` (`:336-343`, tested `tests/test_bill_matcher.py:560`). This fixes the round-1 overflow. Matching is O(rows × bills), in proportion to the batch. `Bill` is a frozen dataclass with a tuple `tag_ids` (`src/autobook/pipeline/paperless.py:143-153`), so the frozenset of forms cannot raise on hashing.
- **Privacy.** The reader receives only type names, the date range and the field name (`:376-381`). No token, correspondent name or document content reaches it. Error messages name the field and never the key or token (`:58-59`, `:100`, `:324`). Fixtures use the testenv's invented names (`Beispielmarkt GmbH`, `EUR42.90`) and contain no IBANs.
- **Weak results carry a `doc_id`.** This is by design (brief rule 6). The threat model now says only `linked` is a link, and that a consumer taking `doc_id` alone is in scope (`.oss-scanner/threat_model.md:61`). That is a future concern for #41, not this diff.

## Observation for the record (not a finding)

When copies with one checksum carry different metadata, only the lowest-id copy's metadata decides (brief rule 1). For example: copy 10 has no correspondent and copy 11 has a correspondent confirmed only for other tokens. The row then gets `weak` with doc 10, where copy 11 alone would give `none`. Both copies are the same original file, the result is only `weak`, and the brief specifies this behaviour, so it is not a defect.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art coverage for the changed paths before sign-off. The brief records a history search by matcher and test path and a closed-PR sweep. The supplied one-commit checkout has no remote or PR metadata to corroborate it. `brief.md:85`
- [ ] C5 Causal adequacy — Preserve ambiguity when a document is observed under two checksums — both stable reads had two candidates, but replaying the change hid both alternate copies and produced a strong link. `src/autobook/pipeline/bill_matcher.py:247`, `src/autobook/pipeline/bill_matcher.py:298`, `tests/test_bill_matcher.py:643`
- [ ] T5 Judgment — Decide whether to make the extra `conflicts` count part of #29's public input — the brief requires skip and duplicate counts, and consumers could come to depend on the added field and how it is counted. `brief.md:64`, `src/autobook/pipeline/bill_matcher.py:199`
- [ ] Validation — fitness-to-purpose — Approve the exact-match and confirmed-correspondent policy for downstream use — #29 will use the matcher to measure linkage, and later consumers must distinguish evidence eligible for rules or `autobook-doc` from weak hints. `docs/design/architecture/05-building-block-view.md:467`, `docs/design/architecture/05-building-block-view.md:481`
- [ ] **When two copies of one invoice disagree, dropping one can create a link on another row.** This contradicts the claim at `.oss-scanner/threat_model.md:72-74` that "a duplicate … only fails to link". It also undercuts the reasoning the patch gives for conflicts at `docs/design/architecture/05-building-block-view.md:463-465`, that "dropping it would link rows it should have kept ambiguous". `_deduplicate` (`src/autobook/pipeline/bill_matcher.py:247-257`) keeps only the lowest id of a checksum group. The other copies' metadata is thrown away, even though paperless lets the user edit each copy's total, `created`, correspondent and type separately. I reproduced it with `match_bills` (probe in this sandbox, `probe_dup.py`). Setup: one `out` row `r1` at 4290 and one `r2` at 1000. Documents 3 (4290) and 9 (1000) share one checksum, and document 5 (1000) is unrelated. All are strong and in the window.
- [x] **The prerequisite has not been accepted, but the brief treats it as done.** `dependency-state.json` lists `"27": {"exists": true, "state": "PLANNED"}`. The brief says the opposite twice: Falsifiability says the base "carries #27's accepted patch via `$PDCA_VERIFY_BASE`", and the Success criterion says importing `tests.fakes.paperless` and `autobook.pipeline.paperless` at module level "is fine: all three exist on the base". On the target base neither exists: Glob finds no `src/autobook/pipeline/paperless.py` and no `tests/fakes/`. If Do starts before #27 is accepted and folded in, the module-level imports turn the red leg into a collection error, which the gate reports as UNVERIFIABLE. The brief should make "#27 accepted and folded into the verify base" an explicit start condition, not state it as a fact.
- [x] **The criterion fixes the API of #27, which is not built yet, while the scope says #27's code must not change.** Criterion (11) expects four things from #27's code: a single bill query that takes "the configured bill and credit-note type names, the monetary field name, and the created range"; a fake that "records" that call; a reader that returns "skip counts"; and support for shuffling "the fake's documents" (criterion 9). Criteria (1) and (4)–(7) also need `Bill` to carry the correspondent **id**, `created`, `original_checksum`, the document type name and a money value. Scope then rules out "any change to `autobook.pipeline.paperless` or the fake, beyond what a defect … forces". #27 is only PLANNED, so none of these signatures has been checked against what it will actually ship. If #27 ships something different, #28 either fails (11) or changes #27's API and calls it a "defect", which is a hidden second change. The brief also doesn't say who turns `EUR42.90` into integer cents plus a currency. If the matcher has to parse that string, it is new money-parsing code, a MUST-check area under the AGENTS.md *Money* rules, and the brief does not plan for it. Fix: pin the brief to #27's accepted brief or criterion text, or write (11) only in terms of what #27 guarantees.
- [x] **Criterion (9) cannot be met as written, and it checks almost nothing.** It requires "a mixed batch containing every case above". But case (6) is defined as rows that "each link in their own batch". Case (8) needs a different already-linked set, and case (11) is about the reader composition, not the pure function. Putting cases (1)–(7) in one batch also changes their results, because equal amounts in overlapping windows interact. The test only compares shuffled output with unshuffled output, so even a matcher that returns `none` for every row passes it. Fix: name which cases go into the mixed batch, and also assert the expected mapping for the unshuffled order.
- [x] **Duplicates and "already linked" interact, and no test covers it.** Rule 1 removes duplicates by `original_checksum` and keeps the lowest id. Rule 2 then excludes bills that are already linked, **by id** (criterion 8). If an earlier batch linked one copy of an invoice, and the copy kept now is a different id (lowest copy deleted in paperless, `created` edited on one copy, or a copy outside the earlier batch's created range), that same invoice becomes a fresh candidate and can be linked a second time. Proposal 0002 §4.3 (lines 326-329) says deduplication exists to stop "one invoice consumed twice". The invariant section claims "a duplicate document … can only fail to link", but no test covers this case. Fix: either match already-linked by checksum as well, or add a case under (8): "a checksum-duplicate of an already-linked bill is not a candidate". Alternatively, record it as accepted residual risk.
- [x] **The success criterion doesn't fully cover the issue's "done when".** Issue #28 says "Planted ambiguous pairs stay unlinked; a correspondent-less bill is weak; shuffling input order gives the same links." The brief covers the first two well, in (2) and (4). The third depends on (9), which, as described above, does not check that the right links are made. Fixing (9) fixes this too.
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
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
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): No split: production code is ~16 KB (bill_matcher.py), below the human's 150K split threshold; re-plan as ONE slice. The size backstop fired on round count, not size. Change brief rule 1: checksum copies whose metadata disagree (total, currency, created, correspondent, kind) must stand as one invoice in EVERY form and never pair — the same treatment the patch already gives a document returned in two forms between the two queries. This fixes both the C5 finding (a document seen under two checksums hid both alternate copies and produced a strong link) and the adversary/plan findings (a disagreeing copy dropped by lowest-id dedup creates a link on another row; bill+credit-note copies link the out row and leave the in row none). With it, the threat-model claim "a duplicate only fails to link" holds. Add test cases for these. Decide in the brief whether BatchMatch exposes the extra `conflicts` count (not in the current brief; #29 may come to depend on it). Fix ch.5 wording (T2 FAIL): with bills queried first, only a credit note retyped to a bill after the bill query is missed by both reads; drop "or the reverse" (a bill retyped to a credit note appears in both). Still open for the human at the next sign-off: C1/T5 prior-art confirmation, Validation of the exact-match/confirmed-correspondent policy, mutable paperless data for D3/D4.
- By / date: Eduard Ralph / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
