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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (53 of 58 failed), green with it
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

Issue #28 adds batch-wide, one-to-one matching of bank rows to Paperless bills and credit notes while keeping document links separate from booking decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable #27-based contract for exact matches, abstention, and the booking boundary. The folded target supplies both the reader protocol and its fake. `brief.md:10`, `brief.md:50`, `src/autobook/pipeline/paperless.py:172`, `tests/fakes/paperless.py:55` |
| C2 Reproduction (red pre-fix) | PASS | With the matcher stashed, the stub raised `NotImplementedError` and all 53 matcher cases failed in their test bodies with zero setup or collection errors. `brief.md:27`, `tests/test_bill_matcher.py:155`, `gate-logs/C4-verify.log:2136` |
| C3 Change | PASS | The diff stays within the matcher, its tests, and current design and threat documentation. The adapter dependency and booking boundary are preserved. `brief.md:41`, `src/autobook/pipeline/bill_matcher.py:29`, `tests/test_bill_matcher.py:448` |
| C4 Verification (red→green) | PASS | All 53 matcher cases passed after stash pop. The frozen logs show all 58 bundle cases green, all eight nox sessions successful, and 755 cases collected in Docker. The local host caveats are recorded below. `gate-logs/C4-verify.log:12`, `gate-logs/C4-ci.log:101`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve abstention when an observed conflict hides a plausible candidate. In the replay, dropping a retyped document promoted two strong links, though each stable snapshot left one of those rows ambiguous. `src/autobook/pipeline/bill_matcher.py:234`, `src/autobook/pipeline/bill_matcher.py:310`, `tests/test_bill_matcher.py:599` |
| T1 Structure | PASS | The pure pairing API and reader composition can be tested independently. The batch permutation test checks literal outcomes, including a chain where greedy matching would link. `src/autobook/pipeline/bill_matcher.py:291`, `src/autobook/pipeline/bill_matcher.py:330`, `tests/test_bill_matcher.py:394` |
| T2 Shape | PASS | Frozen rows and metadata-only results preserve the ledger boundary. Both the local diff and the gate confirm the threat model update, which makes the weak-ID restriction explicit for consumers. `tests/test_bill_matcher.py:448`, `.oss-scanner/threat_model.md:61`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The batch tests confirm exactly two filtered reads, zero reads for empty input, and valid query bounds at both date extremes. Reader errors propagate to the caller. `tests/test_bill_matcher.py:493`, `tests/test_bill_matcher.py:539`, `tests/test_bill_matcher.py:558`, `tests/test_bill_matcher.py:635` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate recorded the expected absence and the substantive audit reruns at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the affected paths and decide whether mutable Paperless data is acceptable for D3/D4. The supplied tree has one synthetic commit, and the reverse-retyping replay produced both strong links with zero reported conflicts. `brief.md:85`, `src/autobook/pipeline/bill_matcher.py:355` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the exact cents and currency, asymmetric date window, one-to-one abstention, and hint-only weak match as the evidence policy for D3/D4. These conditions determine when downstream consumers may use a document as rule evidence or persist its link. `brief.md:40`, `docs/design/architecture/05-building-block-view.md:463`, `docs/design/architecture/05-building-block-view.md:477` |

### Retyping replay

I exercised `match_batch` on the applied target with the test module's `RetypingReader` and the #27 fake. Document 3 and two stable documents shared the amount, currency, dates and confirmed correspondent. Document 7 stayed a bill and document 8 stayed a credit note. Each had a corresponding bank row.

- With document 3 stably a bill, the outgoing row was ambiguous with two candidates and the incoming row linked to 8. With 3 stably a credit note, the outgoing row linked to 7 and the incoming row was ambiguous with two candidates.
- Retyping 3 from bill to credit note during the read linked both rows to 7 and 8 and reported one conflict. The existing retyping test gives the surviving document a different amount, so it misses the ambiguity lost when the conflict is discarded. The threat model says a changed document can only prevent a link. `tests/test_bill_matcher.py:599`, `src/autobook/pipeline/bill_matcher.py:244`, `.oss-scanner/threat_model.md:72`
- Retyping 3 from credit note to bill during the read also linked both rows and reported zero conflicts. The first query sees 3 as a credit note and the second sees it as a bill, so neither includes it. Sign-off must decide whether to require a consistent read before this matcher supplies rule evidence or persisted links. The replay exercised two synthetic snapshots through the reader protocol. `src/autobook/pipeline/bill_matcher.py:355`, `src/autobook/pipeline/paperless.py:443`

### Verification and prior-art limits

- The target matched the applied patch and contained the folded #27 prerequisite. The same skeleton import case failed on both local legs because this host lacks `scikit-learn`. The matcher and import-boundary suite passed 72 cases. `src/autobook/pipeline/classifier.py:30`, `gate-logs/C4-verify.log:10`
- Local nox ran the spelling and docs sessions and the 52 licence-checker unit tests. Dependency installs were blocked by PyPI DNS, and the Docker daemon socket denied access. The frozen logs show the full nox suite ran, including the installed-dependency licence scan, and the actual Docker book image collected the suite. Docker evidence covers collection. `gate-logs/C4-ci.log:13`, `gate-logs/C4-ci.log:73`, `gate-logs/C4-testenv-collect.log:10`
- The brief records path-specific history for `src/autobook/pipeline/bill_matcher.py` and `tests/test_bill_matcher.py`, names the merged design work, and reports zero closed-unmerged PRs. Local path history across all six affected files returned only the synthetic base commit. The brief is the available evidence for the upstream history and closed-PR search. `brief.md:85`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 28 / bill-matcher (iteration 2)

**Result:** I could not refute the fix. I tried to break the evidence, the fix and the verdict. One finding needs a human decision about the design; I found no implementation defect.

## Evidence (red→green)

- `gate-logs/C4-verify.log:2081-2137`: all 53 tests in `tests/test_bill_matcher.py` fail on the reverted tree. Each fails inside the test body with `AttributeError` (e.g. `bill_matcher.BankRow` at `tests/test_bill_matcher.py:78`), with no setup or collection errors. The 5 tests that pass in the red leg are all in `tests/test_skeleton.py`. So the "53 of 58" figure is a real red and not a partial one.
- The tests use the production code: they call `bill_matcher.match_batch` against #27's `FakePaperless`, through a delegating `RecordingReader` (`tests/test_bill_matcher.py:99-136`). I found no copy of the logic in the tests.
- The mixed-batch test asserts literal values first (`tests/test_bill_matcher.py:394-414`). It then shuffles three things over 25 seeds: the rows, the list the fake is built from, and each query's answer through the wrapper (`:418-424`). Shuffling the answer matters because the fake returns bills in id order. The chain case (`:373-374`, `:410-411`) would fail a greedy matcher.
- Two assertions could have passed for the wrong reason; neither does. The query-range assertion uses an asymmetric window (`before=3, after=7`), rows out of date order, and boundary documents one day inside and one day outside the range (`tests/test_bill_matcher.py:494-523`). So swapping `before` and `after` in `bill_matcher.py:353-354` would turn it red.

## Fix

These attempts did not break it:
- **Window bounds near the date limits.** `_shifted` (`src/autobook/pipeline/bill_matcher.py:320-327`) holds them within `date.min` and `date.max`. This closes the overflow finding from iteration 1.
- **A document retyped between the two queries.** Both forms and their checksum group are dropped (`:234-249`), which only fails to link. This closes the iteration-1 finding that one retyped document aborted the whole batch.
- **Already-linked ids.** A copy of a linked document is dropped with its group (`:247`). An id that is not an `int` is refused (`:252-257`).
- **Key collisions.** Two rows with the same key are refused (`:307`). Keys `1` and `True` count as the same key, which is harmless.
- **Currency case.** `eur` against `EUR` gives `none`, which only fails to link.
- **Correspondent with an empty association set.** This gives `weak`, as the brief requires.
- **Personal data in errors.** Error messages name the field and never a merchant token (`:58-59`).

The one finding:

- NEEDS-HUMAN [human] — **Copies of one invoice that disagree are still resolved by taking the lowest id.** `src/autobook/pipeline/bill_matcher.py:241-248` keeps the lowest document id in a checksum group without checking that the copies agree on kind, total or currency. Concrete case, which I ran against the target: doc 7 (typed as a bill) and doc 8 (the same `original_checksum`, typed as a credit note), with an `out` row and an `in` row of 40.00 EUR each. The result is `out → ("linked", 7, 1)`, `in → ("none", None, 0)`.
  - The same happens with totals. Doc 9 (4100, a misread total) and doc 10 (4000, the same checksum) let a 41.00 EUR row link the misread copy, while the corrected copy is silently dropped.
  - The patch's own reasoning for a single document returned differently by the two queries (`:232-233`: "Keeping either form would let order decide … Dropping its checksum groups can only fail to link") applies here too. The difference is that the lowest id decides rather than the order.
  - `tests/test_bill_matcher.py:497-498,524` deliberately locks in that a lower-id credit note wins over a higher-id bill copy.
  - This follows brief rule 1 to the letter ("keeping the lowest document id"), so it is not a builder slip. The question for a human is whether rule 1 should also drop a checksum group whose members disagree on kind, total or currency. That would match the invariant that a duplicate document "can only fail to link". Deferring it to #43 or to staging is also acceptable.

## Verdict

- The gates are green, and I checked them against their logs. The T2 claim "security-relevant paths touched and the threat model updated" (`gate-logs/T2-threat-model.log`) holds up. `.oss-scanner/threat_model.md` now marks the matcher as built and lists rule 1's out-of-batch residual under *Known gaps*, deferred to staging. That closes the iteration-1 T2 finding.
- I found no claim in `check-gates.json` that the evidence does not support. Against the rubric:
  - **Documents:** no amount, date or account is changed by a link, and `RowMatch` carries only the key and the three doc fields (`:172-183`).
  - **Abstention:** a weak candidate counts toward ambiguity.
  - **Money:** amounts are integer cents only.
  - **Boundary:** no `beancount` or `autobook.book` import.

  I raise nothing under any of these.
- Minor, not filed: `match_batch` checks for duplicate row keys only after both reader queries, because the check lives in `match_bills` (`:307`, `:372`). Bad input is still refused, just after the I/O, and no ledger is touched.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue 28, bill-matcher

**Attacker-reachable inputs this diff touches:** paperless-ngx metadata (threat model "Where untrusted input enters" item 7: totals, `created`, correspondent ids, document types and `original_checksum`, along with the document list and its duplicates), which reaches the matcher as `Bill` records from `PaperlessReader.bills`. Statement-derived values reach it as `BankRow` (item 1: amount, currency, date and the normalised token). No ledger write, model-adapter, staging, log or review-file path is touched, and nothing calls the matcher yet.

## Findings

No finding at any severity. Below is what I checked against the threat model's "What must hold" and the rubric's *Documents*, *Money*, *Privacy* and *Failure granularity* classes.

- **A link changes nothing else.** `RowMatch` (`src/autobook/pipeline/bill_matcher.py:173-185`) carries only `key`, `doc_match`, `doc_id` and `doc_candidates`. `BankRow` is frozen, and the module imports nothing from `autobook.book`. No amount, date, account or posting can flow out. The test covers this at `tests/test_bill_matcher.py:448`.
- **A hostile or wrong document can only fail to link, within a batch.** I traced these document-author inputs through `_deduplicate` / `_is_candidate` / `_row_match` (`bill_matcher.py:217-288`):
  - A planted equal-amount bill with no correspondent becomes a *weak* candidate. Weak candidates count toward ambiguity, so the real strong pair becomes `ambiguous` and does not link to the planted one (`:276-288`). Test: `:191`.
  - A planted copy with the same `original_checksum` and a lower id is the only document a checksum dedup can pick. It is still the same original file, so the link points to the same invoice. Test: `:206`.
  - A document retyped between the two queries is dropped together with its whole checksum group, whatever the order, and the batch is not stopped (`:217-249`). Tests: `:599`, `:703-731`.
  - A copy of an already-linked document is dropped whole (`:247`). Tests: `:319`, `:328`.
  - A correspondent confirmed for other tokens is no candidate (`:266-274`). Test: `:247`.
  - A wrong bill can still be linked through a forged correspondent id plus an exact amount and date. The threat model's Known gaps already cover that: no booking changes, and document-keyed rules are gated by shadow mode.
- **Order independence.** Candidates are computed for the whole batch first, and pairing needs a `Counter` claim count of 1 on both sides (`:313`, `_row_match`). Dedup sorts by document id (`:242`), and a set only reaches `next(iter(...))` when it has exactly one element (`:234-240`). The mixed-batch permutation test (`:346`) includes the greedy-defeating chain.
- **Weak results carry a `doc_id`.** The patch adds this to the threat model's *Bill matcher* bullet (`.oss-scanner/threat_model.md:69-72`), which says only `linked` is a link. That puts misuse by #41/#43 consumers in scope there, and nothing here acts on it.
- **Residual: a linked copy is missing from a later batch.** The patch adds this under Known gaps, deferred to staging (build step 3) (`threat_model.md:247-253`). I do not raise it again.
- **Money.** The comparison is integer `total_cents == amount_cents` plus a currency match (`bill_matcher.py:266-274`). No float appears, and no money string is parsed. `BankRow` requires `type(...) is int`, so a bool or str is refused (`:102`). Bill totals arrive as ints from #27's client (`src/autobook/pipeline/paperless.py:286-287` and the parse path). An int-typed `Bill` is not re-checked here, but untrusted input cannot reach that.
- **Crash and exhaustion from untrusted input.** Query bounds are clamped to `date.min`/`date.max` (`_shifted`, `bill_matcher.py:320-328`; test `:553-558`), so a far-off `post_date` cannot overflow and abort the batch. `(row.post_date - bill.created).days` is plain date arithmetic, because #27 builds `created` with `date.fromisoformat` (`paperless.py:286`). The candidate scan is O(rows × bills), and bills are bounded by the query range. Window size is user configuration, so at most Low.
- **Privacy.** Every `_fail` message names a field and never a token, correspondent or document value (`bill_matcher.py:58-59` and its callers). The module logs nothing. Associations are keyed by correspondent **id** (`:160-170`), so names never enter. Fixtures use the testenv's invented world (`Beispielmarkt GmbH` / `BEISPIELMARKT`, `EUR42.90`), with no real memo, IBAN or document.
- **Reader composition.** There is exactly one `GET`-only reader query per kind (`:360-368`), and the module does no I/O of its own. Reader errors propagate unchanged (test `:635`), which matches the brief's "explicit batch deferral" stance.
- **Test coverage of the attacker-reachable cases.** Covered: duplicates, conflicting records across queries, an already-linked copy, weak-vs-strong ambiguity, an id of the wrong type in `already_linked` (`:732-735`) and malformed rows. I found no case that is tested only on the friendly path.

Gates: C4-ci, C4-verify (red 53/58 → green) and C4-testenv-collect pass. T2 passes because the threat model is updated alongside `bill_matcher.py` (`gate-logs/T2-threat-model.log`).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Preserve abstention when an observed conflict hides a plausible candidate. In the replay, dropping a retyped document promoted two strong links, though each stable snapshot left one of those rows ambiguous. `src/autobook/pipeline/bill_matcher.py:234`, `src/autobook/pipeline/bill_matcher.py:310`, `tests/test_bill_matcher.py:599`
- [ ] T5 Judgment — Confirm prior-art coverage for the affected paths and decide whether mutable Paperless data is acceptable for D3/D4. The supplied tree has one synthetic commit, and the reverse-retyping replay produced both strong links with zero reported conflicts. `brief.md:85`, `src/autobook/pipeline/bill_matcher.py:355`
- [ ] Validation — fitness-to-purpose — Approve the exact cents and currency, asymmetric date window, one-to-one abstention, and hint-only weak match as the evidence policy for D3/D4. These conditions determine when downstream consumers may use a document as rule evidence or persist its link. `brief.md:40`, `docs/design/architecture/05-building-block-view.md:463`, `docs/design/architecture/05-building-block-view.md:477`
- [ ] **Copies of one invoice that disagree are still resolved by taking the lowest id.** `src/autobook/pipeline/bill_matcher.py:241-248` keeps the lowest document id in a checksum group without checking that the copies agree on kind, total or currency. Concrete case, which I ran against the target: doc 7 (typed as a bill) and doc 8 (the same `original_checksum`, typed as a credit note), with an `out` row and an `in` row of 40.00 EUR each. The result is `out → ("linked", 7, 1)`, `in → ("none", None, 0)`.
- [ ] **The prerequisite has not been accepted, but the brief treats it as done.** `dependency-state.json` lists `"27": {"exists": true, "state": "PLANNED"}`. The brief says the opposite twice: Falsifiability says the base "carries #27's accepted patch via `$PDCA_VERIFY_BASE`", and the Success criterion says importing `tests.fakes.paperless` and `autobook.pipeline.paperless` at module level "is fine: all three exist on the base". On the target base neither exists: Glob finds no `src/autobook/pipeline/paperless.py` and no `tests/fakes/`. If Do starts before #27 is accepted and folded in, the module-level imports turn the red leg into a collection error, which the gate reports as UNVERIFIABLE. The brief should make "#27 accepted and folded into the verify base" an explicit start condition, not state it as a fact.
- [ ] **The criterion fixes the API of #27, which is not built yet, while the scope says #27's code must not change.** Criterion (11) expects four things from #27's code: a single bill query that takes "the configured bill and credit-note type names, the monetary field name, and the created range"; a fake that "records" that call; a reader that returns "skip counts"; and support for shuffling "the fake's documents" (criterion 9). Criteria (1) and (4)–(7) also need `Bill` to carry the correspondent **id**, `created`, `original_checksum`, the document type name and a money value. Scope then rules out "any change to `autobook.pipeline.paperless` or the fake, beyond what a defect … forces". #27 is only PLANNED, so none of these signatures has been checked against what it will actually ship. If #27 ships something different, #28 either fails (11) or changes #27's API and calls it a "defect", which is a hidden second change. The brief also doesn't say who turns `EUR42.90` into integer cents plus a currency. If the matcher has to parse that string, it is new money-parsing code, a MUST-check area under the AGENTS.md *Money* rules, and the brief does not plan for it. Fix: pin the brief to #27's accepted brief or criterion text, or write (11) only in terms of what #27 guarantees.
- [ ] **Criterion (9) cannot be met as written, and it checks almost nothing.** It requires "a mixed batch containing every case above". But case (6) is defined as rows that "each link in their own batch". Case (8) needs a different already-linked set, and case (11) is about the reader composition, not the pure function. Putting cases (1)–(7) in one batch also changes their results, because equal amounts in overlapping windows interact. The test only compares shuffled output with unshuffled output, so even a matcher that returns `none` for every row passes it. Fix: name which cases go into the mixed batch, and also assert the expected mapping for the unshuffled order.
- [ ] **Duplicates and "already linked" interact, and no test covers it.** Rule 1 removes duplicates by `original_checksum` and keeps the lowest id. Rule 2 then excludes bills that are already linked, **by id** (criterion 8). If an earlier batch linked one copy of an invoice, and the copy kept now is a different id (lowest copy deleted in paperless, `created` edited on one copy, or a copy outside the earlier batch's created range), that same invoice becomes a fresh candidate and can be linked a second time. Proposal 0002 §4.3 (lines 326-329) says deduplication exists to stop "one invoice consumed twice". The invariant section claims "a duplicate document … can only fail to link", but no test covers this case. Fix: either match already-linked by checksum as well, or add a case under (8): "a checksum-duplicate of an already-linked bill is not a candidate". Alternatively, record it as accepted residual risk.
- [ ] **The success criterion doesn't fully cover the issue's "done when".** Issue #28 says "Planted ambiguous pairs stay unlinked; a correspondent-less bill is weak; shuffling input order gives the same links." The brief covers the first two well, in (2) and (4). The third depends on (9), which, as described above, does not check that the right links are made. Fixing (9) fixes this too.
- [ ] T5 Judgment — Confirm the upstream path-history and closed or rejected work check — the brief records the matcher and test path search and reports no closed-unmerged PRs, but the one-commit target has no remote or PR history to corroborate it. `brief.md:85`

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve abstention when an observed conflict hides a plausible candidate. In the replay, dropping a retyped document promoted two strong links, though each stable snapshot left one of those rows ambiguous. `src/autobook/pipeline/bill_matcher.py:234`, `src/autobook/pipeline/bill_matcher.py:310`, `tests/test_bill_matcher.py:599`. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-03

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
