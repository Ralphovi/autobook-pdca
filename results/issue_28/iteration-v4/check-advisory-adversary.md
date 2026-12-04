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
