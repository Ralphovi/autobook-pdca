# Result — issue 182 / record-d0-d2-and-the-d3-d4-decision

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: #182 is build-order order 4 (D0 + D2), the decision point for D3 and D4. Its *Done when*: "The D0 answers and the linkage report (counts only) are recorded, and the D3/D4 decision is written into proposal 0002 and ch.9." The human-run half is done.
  - On 2026-12-10 the human answered the D0 bill checks against their paperless instance.
  - The same day they ran `python -m autobook.pipeline.trial linkage` on their own corpus and bills, on `main` at `c63d642`, with window −30/+60 days and kNN gates 0.4/0.9 (the #181 decision).
  - They decided: **keep D3, defer D4** until there is meaningful demand for it.

  Nothing records this yet:
  - **Proposal 0002** (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`) has no result section. *Graduation criteria* 2 (`:654-655`) requires "the decision taken on it recorded in this proposal".
  - Its *Open questions* still say D0 will confirm tag provenance (`:717-719`) and that permissions are open until D0 checks them (`:722-725`).
  - **Ch.9's order-4 row** (`docs/design/architecture/09-build-order-and-roadmap.md:47`) ends its status cell with "Open, both the human's: the D0 checks on bills, and the report on real data; no such report is recorded, so the decision is open". The order-12 row (`:55`, "7 + D4") is still plain `planned`.

  This slice writes the recorded answers, counts and decision into those places. The figures below are the human's, **counts only**: #182's privacy rule allows no document content, correspondent name, amount or token in the repository. Do copies them verbatim, and never recomputes them, rounds them differently or adds to them.
- Success criterion: With the patch applied on `main`, each point below holds. Check verifies by the greps named and by reading the two files.
  1. **0002 gains the result section.**
     - `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md` has exactly one heading line `## D2 result`, placed immediately before `## Graduation criteria` (`:650`), after *Alternatives considered*.
     - Its content is the **Text to insert (0002, result)** block under *Scope*. Every number, percentage, date and decision word is carried over verbatim; Do may re-wrap prose lines to the file's width.
     - The table's header, separator and six data rows are copied **byte-for-byte**, with no re-alignment or padding.
     - The paragraph opening `**Decision: keep D3; defer D4.**` stays at the start of its line.
     - Check runs `git grep -nF -e '<line>'` on 0002 for each of those eight table lines and for `**Decision: keep D3; defer D4.**`. Each must have exactly one hit: 9 checks, all 0 on `main` today.
  2. **0002's D4 milestone and Open questions agree with the result.**
     - In §8 *D4* (`:591-600`), the bullet from the **Text to insert (0002, D4)** block is added after `- **Stopping point:** yes — the proposal graduates here.` (`:600`). `git grep -nF "**Status:** deferred until there is meaningful demand"` gives exactly one hit, in 0002.
     - In *Open questions*, three bullets are replaced by the **Replacement bullets (0002, Open questions)** block: *Tag provenance — answered* (`:717-719`), *[OPEN] Date window* (`:720-721`) and *[OPEN] Paperless permissions* (`:722-725`). The bullets before and after them are unchanged.
     - `git grep -n "Tag provenance — answered"` and `git grep -n "D0 checks this; open until it does"` return nothing in 0002.
     - `git grep -nF "**[OPEN] Tag provenance.**"` and `git grep -nF "**Paperless permissions — answered.**"` each return exactly one hit in 0002.
  3. **Ch.9 records the result and the decision.**
     - **Order-4 row (`:47`).** The status cell's leading `partly done.` becomes `done.`. The sentence `Open, both the human's: the D0 checks on bills, and the report on real data; no such report is recorded, so the decision is open` is replaced by the **Text to insert (ch.9, order 4)** block. The *Built, with tests on synthetic data: …* sentence between them is unchanged.
     - **Order-12 row (`:55`).** The status cell `planned` becomes the **Text to insert (ch.9, order 12)** block.
     - Both rows stay one table line each, with no `|` added inside a cell.
     - `git grep -n "no such report is recorded, so the decision is open" -- docs/design/architecture/09-build-order-and-roadmap.md` returns nothing.
     - `git grep -n "Decision: keep D3; defer D4"` on ch.9 returns exactly line 47.
     - `git grep -nF "D4 is deferred until there is meaningful demand"` on ch.9 returns exactly line 55.
  4. **The links resolve to the heading.**
     - Both ch.9 blocks link to `../proposals/draft/0002-document-driven-booking-via-paperless.md#d2-result`. The fragment `d2-result` is the GitHub slug of `## D2 result`.
     - The link checker does not check fragments (`.github/docs-check/docs_links.py`, docstring: "`#fragment` anchors are not checked against headings"). So Check confirms them with `git grep -n "^## D2 result$"`, which must give exactly one hit in 0002, plus a read of both links.
  5. **Nothing else changes.**
     - The patch touches only those two files.
     - 0002's front matter stays `status: draft`, and the file stays in `draft/`.
     - 0002's *Graduation criteria* (`:650-663`), §8's milestone order line (`:533`), *Changes to proposal 0001* (`:67-82`), §5.2 and §9 are unchanged.
     - Ch.9's other rows, *Why this order*, *Stopping points* and *Deferred, with seats reserved* are unchanged. `docs/design/proposals/README.md` is untouched.
  6. **Counts only.**
     - The added text names no correspondent, payee, merchant, account, bank, institution or paperless user name. It names no amount of any bill or row, and no product or service used outside paperless.
     - It contains no path or file name from the author's machine or data. The only paths allowed are the required repository-relative links in the ch.9 blocks.
     - It has no per-row, per-month or per-account value; the per-period rows of the table are the only breakdown. The only figures are those in the blocks below.
  7. **`nox -s gate` is green (C4-ci).** That covers `docs/tools/lint_docs.py` front matter and links, the docs-check checkers, and typos.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Record the D0 answers, the D2 linkage counts and the human's decision (keep D3, defer D4 until there is meaningful demand) in proposal 0002 and in ch.9. Use the blocks below exactly.

  **Text to insert (0002, result)**, a new section immediately before `## Graduation criteria`:

  ```markdown
  ## D2 result

  Recorded 2026-12-10 for #182, on the author's paperless instance and corpus, with the
  restricted Autobook user, read-only. Counts only.

  **D0, the checks on bills.**

  - **Original download and checksum:** the restricted user downloads a bill's
    original, and its SHA-256 matches the checksum the API reports. Downloading a
    named version works too, but every bill has a single version, so whether a version
    request selects an older file is unproven.
  - **Custom-field query by type and date range:** not needed. Bills carry no date
    field; the date the match uses is paperless's `created`. The total is a monetary
    custom field, which the read-only client reads by document type.
  - **Audit log and actors:** `PAPERLESS_AUDIT_LOG_ENABLED` is on, but the history
    endpoint refuses the restricted user (HTTP 403), because it serves only a document's
    owner, unowned documents, or a superuser (#146). The AI filing on this instance runs
    outside paperless and writes through the API with a user's token, so its changes
    carry that user as the actor, not `System`. §5.2's actor test therefore cannot tell
    a machine-set tag from a human-set one here.
  - **Ownership:** every document has an owner. The 2,319 documents that had none were
    given one before the run, keeping their permissions, and new documents get one when
    they are consumed. The restricted user sees the 762 bills and 0 other documents.

  **D2, the linkage report.** `python -m autobook.pipeline.trial linkage` over the corpus
  months 2011-01 to 2026-11 (21,328 rows), window 30 days before and 60 after the bill's
  `created` date, kNN gates 0.4/0.9 (the R1 decision). 716 of the 762 bills carry a
  total; 46 have none and are skipped, and no duplicates were dropped. The totals were
  extracted by a model from paperless's text and written only where the figure is
  printed in the text.

  - **Matching:** 253 rows pair with exactly one bill (1.2 %), 408 are ambiguous
    (1.9 %), 20,667 have no candidate (96.9 %).
  - **Lag** (post date minus `created`, 253 pairs): median 3 days, quartiles 2 and 7,
    5th and 95th percentiles −22 and 34; 192 pairs (75.9 %) at 1 to 7 days, 7 (2.8 %)
    within 2 days of the window's edges.
  - **Associations** (upper bound, all months): of 44 correspondents with pairs, 28
    agree with one merchant token at 90 % or more, but they hold 31 of the 253 pairs; 6
    agree below 50 % and hold 115.
  - **The residual** (the kNN's abstentions, a proxy for the cascade's): 163 of the
    13,438 abstained rows gain a linked bill (1.2 %). Judged on earlier months only, the
    bill's correspondent agrees with the row's token on 30, disagrees on 94, and has no
    earlier pair on 39.

  The share is bounded by how many payments have a bill, and in this private book most
  never will. The split by period below was counted on a second, identical run (same
  totals):

  | Period | Rows | Bills with a total | Abstained | With a linked bill | Share | Agrees | Disagrees | No earlier pair |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | 2011–2015 | 4,546 | 0 | 3,299 | 0 | 0.0 % | 0 | 0 | 0 |
  | 2016–2023 | 10,260 | 183 | 6,170 | 37 | 0.6 % | 17 | 11 | 9 |
  | 2024 | 2,194 | 130 | 1,446 | 34 | 2.4 % | 7 | 20 | 7 |
  | 2025 | 2,447 | 189 | 1,425 | 66 | 4.6 % | 4 | 50 | 12 |
  | 2026 (rows to November) | 1,881 | 214 | 1,098 | 26 | 2.4 % | 2 | 13 | 11 |
  | 2024 to 2026 | 6,522 | 533 | 3,969 | 126 | 3.2 % | 13 | 83 | 30 |

  - **Coverage limits the share.** Even in 2025, the best year, there are about 8 bills
    per 100 rows, and 4.6 % of the residual gains a bill.
  - **Agreement does not grow with coverage.** Where the correspondent was paired before,
    its bank token usually differs (83 against 13 since 2024). Few associations would be
    confirmed (§4.4), and without one a bill feeds no rule. The cause is not established.
  - **Exact amounts leave some bills unpaired.** On a sample of 133 bills, 85 of the
    122 in euros had a debit of exactly their total in the window. Four independent
    readings of the 37 without one gave the same total for 36 of them, so the gap is on
    the payment side (other channels, fees, discounts), not in the reading.
  - **A business book is untested.** There almost every payment has a receipt and payments
    often carry the invoice number, so both limits may be far smaller. This data cannot show
    it.
  - **Residual proxy.** The report's residual is the kNN's abstentions, not the full
    cascade's; re-measure on the cascade's residual when D4 is reconsidered.

  **Decision: keep D3; defer D4.** The share is small, so by §8 D2's rule this proposal
  is revised rather than built as planned. D1 has already left the build order
  (architecture ch.9), so the revision is the one recorded here. D3 is kept: a link from
  a booking to its bill is useful without changing any classification. Its reach is
  bounded too, because a match counts as `linked` only with a confirmed correspondent
  association (§4.2, §4.4), and this data suggests few would be confirmed. D4 is deferred
  until there is meaningful demand for document-keyed rules: in a private book they
  would reach a few percent of the residual at most, and their tag-provenance check
  (§5.2) is not available on this instance. Accepting this proposal, and settling what
  graduation means without D1 and D4, is a separate step.
  ```

  **Text to insert (0002, D4)**, a new last bullet of §8 *D4*, after `- **Stopping point:** yes — the proposal graduates here.` (`:600`):

  ```markdown
  - **Status:** deferred until there is meaningful demand for document-keyed rules
    (*D2 result*, #182). This stopping point and graduation criterion 4 are settled
    when the proposal is accepted.
  ```

  **Replacement bullets (0002, Open questions)**, replacing the three bullets at `:717-725` (*Tag provenance — answered*, *[OPEN] Date window*, *[OPEN] Paperless permissions*), in this order:

  ```markdown
  - **[OPEN] Tag provenance.** D0 found that the history endpoint refuses the
    restricted Autobook user (#146), and that an AI filing that writes through the API
    with a user's token is recorded as that user, not `System` (*D2 result*). §5.2's
    actor test does not work on this instance. It matters only to D4, which is
    deferred; §5.2 is revisited with D4.
  - **[OPEN] Date window.** D2's lag distribution supports the default of 30 days
    before and 60 after the bill's `created` date (*D2 result*). Per document type or
    global?
  - **Paperless permissions — answered.** A dedicated Autobook user with view
    permission on the bill types only works: D0 found every document owned, and the
    restricted user sees the bills and nothing else (*D2 result*).
  ```

  **Text to insert (ch.9, order 4)**, replacing `Open, both the human's: the D0 checks on bills, and the report on real data; no such report is recorded, so the decision is open` at the end of the order-4 status cell (`:47`). The cell's leading `partly done.` becomes `done.`. The preceding sentence ends "not yet the full cascade's.", so this block follows it after one space:

  ```markdown
  The D0 checks and the report on real data are recorded in [proposal 0002, *D2 result*](../proposals/draft/0002-document-driven-booking-via-paperless.md#d2-result) (#182): 163 of the 13,438 rows the kNN abstains on gain a linked bill (1.2 %; 3.2 % from 2024, where bills are densest), a share bounded by how many payments in a private book have a bill. The share is small, so proposal 0002 is revised on it: **Decision: keep D3; defer D4** until there is meaningful demand for document-keyed rules. Accepting proposal 0002 is a separate step
  ```

  **Text to insert (ch.9, order 12)**, replacing the status cell `planned` of the order-12 row (`:55`):

  ```markdown
  planned; D4 is deferred until there is meaningful demand ([proposal 0002, *D2 result*](../proposals/draft/0002-document-driven-booking-via-paperless.md#d2-result), #182)
  ```

  / out of scope:
  - **Accepting proposal 0002.** No move from `draft/` to `accepted/`, no `status:` change, no README table change. Ch.9 order 4 says 0002 "is accepted or revised on this report". The decision is recorded here, but acceptance is the human's separate step (as #92 was for 0004), and it must settle what *Graduation criteria* 1 (D1, dropped from the order) and 4 (D4, now deferred) mean for graduation.
  - **Moving D4 out of the order.** §8's order line (`:533`), *Changes to proposal 0001* (`:76`), ch.9's *Why this order* (`:117`), *Stopping points* (`:135`) and *Deferred, with seats reserved* stay as they are. The deferral is recorded on D4 itself and on the order-12 row. Taking D4 out of the order is a later edit if the deferral becomes permanent.
  - **§5.2 and *Risks* stay as they are.** §5.2 (`:431-436`, "AI-suggestion workflows are recorded as `System`") and *Risks* (`:677-678`, "audit-log provenance adds a structural one") describe paperless's own behaviour and D4's design. D0 found that this instance's AI filing writes through the API as a user. That is recorded in *D2 result* and in the *[OPEN] Tag provenance* bullet, which says §5.2 is revisited with D4. Rewriting §5.2 for a deferred milestone is left to that revisit.
  - **Opening an issue for accepting 0002.** The ch.9 and 0002 blocks call acceptance "a separate step" and give it no number. If the human opens one at sign-off, its number may be added to both sentences in the same form as order 3's "tracked in #92". The human decides that, not Do.
  - **Re-running the linkage on the full cascade's residual**, any change to the linkage tool or report format, and any code.
  - **Proposal 0005**, including its copy of the order table (`0005-beancount-ledger.md:2740`, "7 + D4"). Check and sign-off should not raise it against this bundle.
  - **Any figure not in the blocks above**, and any per-row, per-month, per-account or per-correspondent output.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/09-build-order-and-roadmap.md docs/design/proposals/draft/0002-do
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #182, which records the D0 bill checks, the counts-only D2 linkage results, and the decision to keep D3 and defer D4 in proposal 0002 and roadmap chapter 9.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines an observable counts-only record in both documents and separates closing order 4 from accepting the proposal or building D3/D4 (`brief.md:20`, `brief.md:205`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the D2 heading, eight table lines and decision opener each had zero hits, while the stale order-4 and D0 statements were still present (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `brief.md:213`). |
| C3 Change | PASS | The restored patch matches all five brief blocks exactly, changes only the two named documents, and leaves proposal 0002 in draft and D3 planned (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:4`, `docs/design/architecture/09-build-order-and-roadmap.md:52`). |
| C4 Verification (red→green) | PASS | The documentation oracle flipped as expected on all 19 before/after grep checks, both anchors resolve, and local docs and typos passed. Frozen CI passed with 1,830 tests, while the pytest patch verifier had no test to run (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:653`, `gate-logs/C4-ci.log:90`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether to clarify the prescribed wording before it guides D3/D4 — the 163 are weak historical pairs, not confirmed links, and agreement across four readings does not establish why the exact debit is absent (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:692`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:715`, `src/autobook/pipeline/trial.py:649`). |
| T1 Structure | PASS | The result follows the established R1 precedent just before graduation criteria, so the evidence and decision are findable without changing the route to acceptance (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:653`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:736`, `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236`). |
| T2 Shape | PASS | Both roadmap rows retain their table shape and link to the unique result heading. The additions disclose aggregate counts and setup details, not document content, amounts, names or credential values, and no security-relevant path changed (`docs/design/architecture/09-build-order-and-roadmap.md:47`, `docs/design/architecture/09-build-order-and-roadmap.md:55`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | No executable, dependency, test or test-environment input changed, so there is no runtime delta or collection change to assess (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check, and the substantive audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm closed or rejected work was checked for both edited paths — the brief lists merged history by path but reports the closed PR check only for #182, and the disposable target has just the synthetic base commit and no remote refs (`brief.md:229`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the private D0/D2 evidence, approve the setup details and exact-amount sample for publication, and confirm the D3 rationale and D4 deferral under the stopping rule — Check established transcription and arithmetic, not the live results or the decision on the author's corpus (`brief.md:60`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:725`). |

The local full Nox run could not install its pinned dependencies offline. Its docs and typos sessions passed, including six docs-check tests and 157 relative links with none broken. The frozen full-gate log also shows format, lint, types and licence checks passing. It does not show a live paperless run (`gate-logs/C4-ci.log:35`, `gate-logs/C4-ci.log:120`).

The 26 matcher tests passed locally. In a separate synthetic check, the same exact amount/date pair returned `weak` without a confirmed association and `linked` with one. Both yielded a document ID, which is what the historical report counts as paired (`src/autobook/pipeline/bill_matcher.py:424`, `src/autobook/pipeline/trial.py:762`). The 30 earlier-month token agreements are not confirmations. The counts and percentages reconcile, but they do not measure production D3 links or full-cascade D4 coverage.

For sign-off, compare the D0 section with the private bill checks, the D2 figures and period table with the two private linkage reports, and the ownership count and exact-amount sample with their separate records. The older-version download case remains untested because the sampled bills had only one version (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:660`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 182 / record-d0-d2-and-the-d3-d4-decision

Scope: a docs-only record slice, two files. C4-verify exits UNVERIFIABLE (77) by design (`gate-logs/C4-verify.log`). That is the docs-only posture the brief planned for, not a refutation. I attacked the brief's substitute red→green (the greps), the transcription, the arithmetic and the invariant.

## Refutation attempts that landed

- NEEDS-HUMAN [human] — **The invariant is still broken elsewhere in the repo. The patch makes the contradiction sharper.** The brief's *Invariant* says that no place stating D0's outcome may say "open" or "answered" against what D0 found, and its self-test says it "binds every place that states order 4's outcome". After this patch, two other documents state the opposite of what 0002 now records:
  - `docs/design/architecture/14-threat-model.md:149-151` (§14.5 *Gaps*) still says "Tag provenance through the paperless audit log: answered … which D0 confirms". But 0002 now reopens it as `**[OPEN] Tag provenance.**`, and its *D2 result* says §5.2's actor test "cannot tell a machine-set tag from a human-set one here".
  - `14-threat-model.md:152-153` and `:108` still carry "**[OPEN]** Paperless permissions … checked in D0". 0002 now says `**Paperless permissions — answered.**`.
  - `docs/design/architecture/07-deployment-view.md:81-84` still says "**[OPEN]** until D0 … D0 checks this as a setup step".

  Criterion 5 ("the patch touches only those two files") stops Do from fixing these, so this is a brief-scope gap, not a builder defect. It matters most in the threat model: the security-gap register now says a provenance control is "answered" that the project's own record says does not work on the instance. T2 passed only because no security-relevant *path* was touched (`gate-logs/T2-threat-model.log`). The human either widens scope to ch.7/ch.14 or opens a follow-up issue before sign-off.
- NEEDS-HUMAN [human] — **The table contradicts the "Coverage limits the share" bullet** (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`, `:710-711`).
  - The bullet says "Even in 2025, the best year, there are about 8 bills per 100 rows". That reads as though 2025 had the densest bill coverage.
  - The table says otherwise. 2026 has 214 bills over 1,881 rows (≈ 11.4 per 100), against 2025's 189 / 2,447 (≈ 7.7). Yet 2026's share is 2.4 %, not 4.6 %.
  - So higher coverage did *not* raise the share in 2026. One possible cause: bills dated after the corpus cut-off at November, with no rows to pair against.
  - The text is the human's, copied verbatim (the brief forbids Do to edit it), so only the human can qualify it (sign-off item (b)/(d)). Either "best year" means best *share*, or 2026's bills need a caveat.
- NEEDS-HUMAN [human] — **Ch.9 order 4 says "done." (`docs/design/architecture/09-build-order-and-roadmap.md:47`), but D0 is not fully answered.**
  - 0002's D0 *Done when* (`0002…:541-547`) lists "original download (by version)". The *D2 result* (`:661-663`) records that version selection is "unproven".
  - The same *Done when* asks for "the Python bindings' call for setting a transaction's document link" and the statement form. The result answers neither.
  - "done." holds only if order 4 is read as ch.9's narrower "Paperless spikes for bills". The human should confirm that reading. Otherwise give D0's leftover items a home, e.g. D1/D3.
  - Related, already on the brief's sign-off list as item (d): §8 D2's rule (`0002…:575-576`) says a small share means "this proposal stops at D1". Keeping D3 goes past that stop, and only the "revised" framing covers it.

## Refutation attempts that failed (evidence holds)

- **Red→green greps.** I ran them on `HEAD` (the pre-fix base `c63d642`) and on the patched worktree at `$PDCA_TARGET`.
  - The eight table lines, `**Decision: keep D3; defer D4.**`, `**Status:** deferred until there is meaningful demand`, `**[OPEN] Tag provenance.**` and `**Paperless permissions — answered.**` each go from 0 to 1 hit.
  - "Tag provenance — answered" and "D0 checks this; open until it does" go from 1 to 0.
  - `^## D2 result$` gives exactly one hit, at `0002…:653`, immediately before `## Graduation criteria`.
  - In ch.9, "no such report is recorded, so the decision is open" goes to 0. "Decision: keep D3; defer D4" hits only `:47`, and "D4 is deferred until there is meaningful demand" hits only `:55`.
- **Transcription.** Each of the 5 brief blocks matches the inserted text token for token (whitespace-normalised), so there is no figure drift. The table lines match byte for byte.
- **Internal arithmetic.**
  - The period rows add up to every total: 21,328 rows, 716 bills, 13,438 abstained, 163 linked, 30/94/39. The 2024–2026 row adds up from its three years.
  - 253 + 408 + 20,667 = 21,328, and the percentages are correct to 0.1 %.
  - 716 + 46 = 762, 192/253 = 75.9 %, 7/253 = 2.8 %, 122 − 85 = 37.
- **Table structure.** Ch.9 rows `:47` and `:55` keep 7 `|` separators before and after, so no `|` was added inside a cell.
- **Front matter and links.** 0002 stays `status: draft` in `draft/`. The `#d2-result` fragment matches the only `## D2 result` heading.
- **Gate and privacy.** `nox -s gate` is green, docs and typos included (`gate-logs/C4-ci.log:120-128`). A scan of the added lines found no local paths, file names, currency amounts or names.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review — issue 182 (record D0/D2 and the D3/D4 decision)

Attacker-reachable inputs this diff touches: **none**. The patch changes two Markdown design documents (`docs/design/architecture/09-build-order-and-roadmap.md` and `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`). It changes no code, config, test or fixture, so none of the threat model's untrusted inputs reach anything it changed (OFX contents, producer string and checksum, FITID, the ledger's other writers, the review file, paperless metadata, model output, rule packs). T2-threat-model agrees: "no security-relevant path touched". C4-ci passed; see `gate-logs/C4-ci.log`.

What I checked:

- **Privacy of the added text** (rubric *Privacy* and *Documents*; threat model "personal data reaches … a committed fixture", High). I read all 89 added lines in 0002 and both ch.9 cells. They contain:
  - no correspondent, payee, merchant, account, bank or user name;
  - no bill or row amount;
  - no IBAN, token or host;
  - no path from the author's machine. The only paths are the two repository-relative `#d2-result` links.

  All figures are aggregate counts or percentages, and the only breakdown is the per-period table. **No finding.**
- **Security posture of the author's instance made public.** 0002 `:668-673` states that the audit log is on, that the history endpoint returns 403 to the restricted user, and that the instance's AI filing "writes through the API with a user's token". This names no host, user or token. The brief already puts the setup wording in front of the human at sign-off (item (c)). It is not a finding under the threat model's scale, and I note it only so the human sees it at that step.
- **The claims the patch changes about the paperless trust boundary.** The patch moves *Tag provenance* from "answered" to **[OPEN]** and *Paperless permissions* from **[OPEN]** to "answered" (0002 `:803-813`). Both match what the added *D2 result* records. The code does not rely on either claim:
  - the client is `GET`-only;
  - bill matching reads no history (threat model `:82`);
  - the linkage report still counts visible documents outside the bill types (`src/autobook/pipeline/trial.py:739`).

  The patch does leave the design-level threat model saying the opposite. That is the one finding below.

## Findings

- NEEDS-HUMAN [human] — **Unrated (docs-only, no runtime effect). `docs/design/architecture/14-threat-model.md:149-153` and `:108` (and `.oss-scanner/threat_model.md:858`) now contradict the D0 result this patch records.**
  - Ch.14 §14.5 still says "Tag provenance through the paperless audit log: **answered** … which D0 confirms".
  - It also says "**[OPEN]** Paperless permissions … checked in D0", and its mitigation table row `:108` still says "**[OPEN]** until D0".
  - The patch's *D2 result* records the reverse. The history endpoint refuses the restricted user, and AI filing is recorded as a user, not `System`, so §5.2's actor test "does not work on this instance". Document ownership was checked and holds.

  **Who controls the input, and what goes wrong:** no attacker is involved. A future D4 author or reviewer who reads ch.14 (the design-level threat model) would take the audit-log actor test as a confirmed mitigation against a model-applied tag steering a document-keyed rule. That is the *Document author* threat row and the *Abstention erosion* class. D0 found that this mitigation does not hold here.

  This breaks the brief's own *Invariant to restore*: "No place that … names D0 as still to come, says 'open' or 'answered' against what D0 found". Ch.14 `:151` and `:153` both name D0 as still to come. Yet the brief lists only ch.9 and 0002 as bound sites, and criterion 5 requires "the patch touches only those two files". So the builder cannot fix this inside the brief. Tagged `[human]` because it is a scope decision. Either widen this bundle to include ch.14 §14.5 and `:108` (and the threat model's *Known gaps* paperless-permissions entry), or open a follow-up issue and record it as a deferral.

  **Reproducer:** on the patched tree, `git grep -n "which D0 confirms\|checked in D0\|until D0" -- docs/design/architecture/14-threat-model.md` returns `:108`, `:151` and `:153`. Compare them with 0002's new *[OPEN] Tag provenance* bullet.

No other findings. The patch's lack of a test is expected for a docs-only record; the brief's *Falsifiability* section covers it, and C4-verify is UNVERIFIABLE by design. It is not a security finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Decide whether to clarify the prescribed wording before it guides D3/D4 — the 163 are weak historical pairs, not confirmed links, and agreement across four readings does not establish why the exact debit is absent (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:692`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:715`, `src/autobook/pipeline/trial.py:649`).
- [x] T5 Judgment — Confirm closed or rejected work was checked for both edited paths — the brief lists merged history by path but reports the closed PR check only for #182, and the disposable target has just the synthetic base commit and no remote refs (`brief.md:229`).
- [x] Validation — fitness-to-purpose — Confirm the private D0/D2 evidence, approve the setup details and exact-amount sample for publication, and confirm the D3 rationale and D4 deferral under the stopping rule — Check established transcription and arithmetic, not the live results or the decision on the author's corpus (`brief.md:60`, `docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:725`).
- [x] **The invariant is still broken elsewhere in the repo. The patch makes the contradiction sharper.** The brief's *Invariant* says that no place stating D0's outcome may say "open" or "answered" against what D0 found, and its self-test says it "binds every place that states order 4's outcome". After this patch, two other documents state the opposite of what 0002 now records:
- [x] **The table contradicts the "Coverage limits the share" bullet** (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`, `:710-711`).
- [x] **Ch.9 order 4 says "done." (`docs/design/architecture/09-build-order-and-roadmap.md:47`), but D0 is not fully answered.**
- [x] **Unrated (docs-only, no runtime effect). `docs/design/architecture/14-threat-model.md:149-153` and `:108` (and `.oss-scanner/threat_model.md:858`) now contradict the D0 result this patch records.**
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/09-build-order-and-roadmap.md docs/design/proposals/draft/0002-do
- [x] **The tracker has no record of the decision or the figures; the brief is the only source for them.** `notes.json` has `"comments":[]`. The issue body asks for one of "build D3 and D4 as planned, revise, or drop" and contains no figures. Everything in the blocks rests on the brief's own claims:
- [x] **The decision contradicts 0002's own pre-registered stopping rule, and the recorded text does not say so.** 0002 `:575-576`: "If that last share is small, this proposal stops at D1 and is revised." The result block shows the share is small: 1.2 % overall, 4.6 % at best. It also says D4 would "reach a few percent of the residual at most". Yet the block says "keep D3". D1 has been dropped (ch.9 `:65`), so "stops at D1" no longer means anything, and keeping D3 is a real departure from the rule. The *Decision* paragraph and the ch.9 order-4 text should say so in one clause, e.g. "the share is small, so per §8 D2 the proposal is revised: D3 is kept because…". Otherwise a reader holding `:575-576` next to the new section sees two statements that disagree. That breaks the brief's own *Invariant* ("they do not disagree"), and the brief even lists `:575-577` among that invariant's sources.
- [x] **Order 4 is marked `done.`, but its stated outcome has not happened.** The order-4 *Proves* cell (ch.9 `:47`) says "**proposal 0002 is accepted or revised on this report.**" The order-3 row the brief takes as its model (`:46`) closes with "**Decision: proceed**; proposal 0004 is accepted." This bundle sets order 4 to `done.` but explicitly does neither:
- [x] **A deferred D4 leaves 0002 with no way to graduate, and the patch adds that contradiction itself.** The new D4 bullet "**Status:** deferred until there is meaningful demand" (criterion 2) sits directly under `:600` "Stopping point: yes — the proposal graduates here". Graduation criterion 4 (`:659-661`) still requires D4's shadow-mode precision. Criterion 5 freezes `:650-663`. So after this patch, 0002 contradicts itself in two adjacent lines: it graduates at a milestone that is deferred with no end date. The brief defers this to "acceptance is the human's separate step". That is defensible only if the step exists, which ties back to the previous finding. At minimum, the D4 status bullet could add "graduation is settled when 0002 is accepted or revised".
- [x] **The stale-text sweep stops at *Open questions*, but §5.2 and *Risks* make the same claim D0 just refuted.** The new *[OPEN] Tag provenance* bullet says "§5.2's actor test does not work as written". But §5.2 `:431-436` ("AI-suggestion workflows are recorded as `System`") and *Risks* `:677-678` ("audit-log provenance adds a structural one") still state it as fact, and criterion 5 freezes §5.2. That is defensible as "D4 deferred, revisit then", but the *Invariant* says neither document may "still say 'open' or 'answered' against what D0 found". §5.2 now does exactly that. Either narrow the invariant to the sites the brief touches, or accept that §5.2 and Risks are left stale on purpose and say so in *out of scope*.
- [x] **Some figures have no stated source.** *Falsifiability* says "Every figure in the blocks was re-derived at Plan from the two local linkage reports … and the D0 answers file." These two figures do not plausibly come from either:
- [x] **(minor) "Keep D3, links wherever one exists" sits uneasily with §4.2/§4.4.** Under §4.2 (`:309-317`), a bill whose correspondent has no *confirmed* association is only a `weak` match ("a hint only"). The new block itself reports that agreement is poor ("83 against 13 since 2024 … Few associations would be confirmed"). So the case for D3 ("links a booking to its bill wherever one exists") needs §4.2/§4.4 to allow writing document links for weak matches. Otherwise D3's reach is just as limited as D4's. This is worth one sentence in the *Decision* paragraph, or a human check, before it becomes the recorded rationale.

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
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (#182): align ch.14 §14.5 + :108 and ch.7 :81-84 with D0's result (tag provenance now [OPEN], permissions answered).
- Follow-up (#182, for D3): D0 leftovers — older-version download unproven; Python bindings' call for setting a transaction's document link.
