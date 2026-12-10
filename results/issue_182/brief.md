# Brief — issue 182 / record-d0-d2-and-the-d3-d4-decision

> The Plan artifact (docs 02 §PLAN). Human-authored. Do reads ONLY this file.
> The field labels below are parsed by the driver — keep the `- **Label:** value`
> shape. The success criterion is the load-bearing field: it is the sentence
> Check tests "did this work" against.

- **Slug:** record-d0-d2-and-the-d3-d4-decision
- **Defect:** #182 is build-order order 4 (D0 + D2), the decision point for D3 and D4. Its *Done when*: "The D0 answers and the linkage report (counts only) are recorded, and the D3/D4 decision is written into proposal 0002 and ch.9." The human-run half is done.
  - On 2026-12-10 the human answered the D0 bill checks against their paperless instance.
  - The same day they ran `python -m autobook.pipeline.trial linkage` on their own corpus and bills, on `main` at `c63d642`, with window −30/+60 days and kNN gates 0.4/0.9 (the #181 decision).
  - They decided: **keep D3, defer D4** until there is meaningful demand for it.

  Nothing records this yet:
  - **Proposal 0002** (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`) has no result section. *Graduation criteria* 2 (`:654-655`) requires "the decision taken on it recorded in this proposal".
  - Its *Open questions* still say D0 will confirm tag provenance (`:717-719`) and that permissions are open until D0 checks them (`:722-725`).
  - **Ch.9's order-4 row** (`docs/design/architecture/09-build-order-and-roadmap.md:47`) ends its status cell with "Open, both the human's: the D0 checks on bills, and the report on real data; no such report is recorded, so the decision is open". The order-12 row (`:55`, "7 + D4") is still plain `planned`.

  This slice writes the recorded answers, counts and decision into those places. The figures below are the human's, **counts only**: #182's privacy rule allows no document content, correspondent name, amount or token in the repository. Do copies them verbatim, and never recomputes them, rounds them differently or adds to them.
- **Success criterion:** With the patch applied on `main`, each point below holds. Check verifies by the greps named and by reading the two files.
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
- **Falsifiability:** C4-verify **cannot** produce red→green for this bundle, by design. `engine/scripts/run-verify.sh:149` classifies `docs/*` and `*.md` as non-behavioural, and a patch with no test exits UNVERIFIABLE (77, `:156`/`:159`) into SUMMARY §6, where the human clears it at sign-off. This follows #145 and #181, the earlier docs-only record slices. The deterministic red→green is the greps of criteria 1–4:
  - **RED on `main` at `c63d642` today** (checked at Plan):
    - `^## D2 result$` has 0 hits in 0002;
    - "no such report is recorded, so the decision is open" hits ch.9 `:47`;
    - "Tag provenance — answered" hits 0002 `:717`;
    - "D0 checks this; open until it does" hits 0002 `:725`.
  - **GREEN** only when all edits land.
  - **C4-ci** goes red on a broken relative link path, a front-matter break or a typo the patch introduces.
  - **Transcription** of the fixed strings is checked mechanically: the eight table lines and the decision paragraph go 0 → 1 hit each (criterion 1). The re-wrappable prose figures are a reading check against this brief. The human's report and the per-period counts stay on their machine, and are not an input to Do or Check.
  - **Provenance.** The linkage figures were re-derived at Plan from the two local linkage reports: the run, and an identical instrumented re-run that also counted per month (both have the same totals). The D0 answers come from the D0 answers file. Two figures come from neither linkage report: the exact-amount sample (133 / 122 / 85 / 37 / 36) and the ownership count (2,319). They are the human's own checks.
  - **Human confirmation at sign-off (SUMMARY §6).** The tracker thread of #182 has no comments, so this brief is the only written record of the decision. Check can match the patch to the brief, but not the brief to the human's data. Before accepting, the human confirms four things:
    - (a) the decision "keep D3; defer D4" is theirs;
    - (b) every figure matches their local reports and checks, the two above included;
    - (c) they want the exact-amount sample and the setup details ("in euros", "runs outside paperless") on record; if not, they drop that bullet or those words and Do rebuilds;
    - (d) the D3 rationale and the "revised under §8 D2's rule" framing in the *Decision* paragraph.

    They may also post a counts-only comment on #182 stating the decision, so the tracker carries it too. That is optional and their call.

  This is the honest posture for a docs-only record, not a Plan-blocking gap: no test can assert that prose matches a report kept off-repo.
- **Invariant to restore:** The design record states each decision point's status as it is. Once the order-4 premise report exists and the human has decided on it, both documents carry the result and the decision, and they do not disagree. No place that states order 4's outcome, or that names D0 as still to come, says "open" or "answered" against what D0 found. That includes §8 D2's own rule (`:575-576`, "if that last share is small, this proposal stops at D1 and is revised"), which the decision must state it follows. Design text that describes paperless's general behaviour rather than D0's outcome (§5.2, *Risks*) is outside this invariant; see *out of scope*. The sites it binds:
  - ch.9, the "single governing execution order" (`09-build-order-and-roadmap.md:12`), in the order-4 row and in the row that schedules D4;
  - the proposal whose graduation it gates: 0002 *Graduation criteria* 2 (`:654-655`), its D4 milestone, and its *Open questions* that name D0.

  Sources: #182 *Done when*; ch.9 `:47`, `:59-61`; 0002 §8 D2 *Stopping point* (`:575-577`). Self-test: editing one file, or one site, cannot satisfy this. It binds every place that states order 4's outcome to the same answers and decision.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** No scheduling fields: a single bundle. #181 (PR merged as `3030984`) and #92 (`efb7111`, 0004 accepted) are merged, and no open PR touches either file (checked at Plan). Accepting proposal 0002 is not this bundle's: no issue tracks it yet (see *out of scope*).
- **Surfaces:** data
- **Difficulty:** low. Two documentation files and six localized edits, all plain text. No code, contract or test is touched, and nothing downstream reads these lines mechanically. The reviewer must hold the six sites against one decision, so the review reads both files whole.
- **Scope:** Record the D0 answers, the D2 linkage counts and the human's decision (keep D3, defer D4 until there is meaningful demand) in proposal 0002 and in ch.9. Use the blocks below exactly.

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
- **Repro instruction:** On `main` at `c63d642`:
  - `git grep -n "^## D2 result$" -- docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md` returns nothing.
  - `git grep -n "no such report is recorded, so the decision is open" -- docs/design/architecture/09-build-order-and-roadmap.md` returns `:47`.
  - In 0002:
    - `:650` is `## Graduation criteria`, preceded by *Alternatives considered* (`:615-648`);
    - `:600` is D4's *Stopping point* bullet;
    - `:717` is `- **Tag provenance — answered.** …`.
  - Ch.9 `:55` is the order-12 row, ending `| planned |`.
- **External dependencies:** none
- **Test file:** none: a docs-only patch. C4-verify reports it UNVERIFIABLE to §6 (`engine/scripts/run-verify.sh:149`, `:156`), and the greps of criteria 1–4 are the deterministic check.
- **Citations expected:** Do cites `path:line` on `main` for each edit site: 0002 `:648-650`, `:600`, `:717-725`; ch.9 `:47`, `:55`. Peers to mirror:
  - The result section's place and shape (before *Graduation criteria*, a decision paragraph at the end) mirror `## R1 result` in `docs/design/proposals/accepted/0004-rules-first-mined-from-history.md:236`.
  - The ch.9 clause mirrors the order-3 row's recorded result (`09-build-order-and-roadmap.md:46`, "The report on real history is recorded in [proposal 0004, *R1 result*](…) (#181): …").
  - Percent with a space (`1.2 %`) is the style of both.

  The PR body says `Fixes #182`, states that the figures are the human's counts-only report, and notes that #41 (D3) stays planned and #10 (D4) is deferred.
- **Prior-art check (triage cycles):** By path.
  - Ch.9 was last changed by `efb7111` (#92, 0004 accepted), `3030984` (#181, R1 result) and `7acaca0` (#187). 0002 was last changed by `a9f48e5` (#152, institution-neutral), and before that by `0a135e3` (design-review fixes) and `510b1db` (added). The linkage backtest (#149, `6b337cd`) changed ch.9 only and left D2 open for this issue.
  - No open PR touches either file. No PR, open or closed, references #182.
- **Disposition hint:** likely-fix

Plan-review response: the brief was revised for all seven findings of `plan-advisory-plan-reviewer.md`.
- (1) *No tracker record.* Sign-off is now the stated place where the human confirms the decision and figures (*Falsifiability*, "Human confirmation at sign-off"). A counts-only #182 comment is offered as optional. Plan does not post to the tracker for the human.
- (2) *§8 D2 stopping rule.* The 0002 *Decision* paragraph and the ch.9 order-4 block now say the share is small and 0002 is revised under that rule. The *Invariant* names `:575-576`.
- (3) *`done.` without acceptance.* Both blocks now say that accepting 0002 is a separate step, as order 3 did with "tracked in #92". Order 4's own work (D0, D2, the decision) is done, so `done.` stands. Opening an acceptance issue is left to the human (*out of scope*).
- (4) *Graduation contradiction.* The D4 *Status* bullet now says this stopping point and graduation criterion 4 are settled when the proposal is accepted.
- (5) *§5.2 / Risks.* The *Invariant* is narrowed to sites that state D0's or order 4's outcome. §5.2 and *Risks* are left as they are on purpose (*out of scope*), and the Open-questions bullet now says "on this instance" and "revisited with D4".
- (6) *Unsourced figures.* The provenance claim is corrected: the exact-amount sample and the 2,319 count are named as the human's own checks, outside the linkage reports. They and the setup wording are explicit items for the human to confirm or drop at sign-off.
- (7) *D3 versus weak matches.* The D3 rationale no longer says "wherever one exists". It now says D3's reach is bounded by confirmed associations (§4.2, §4.4), and the human confirms that rationale at sign-off.

All mechanical greps in criteria 1–4 are unchanged and still hold for the revised blocks.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
