# Result — issue 198 / review-file-spec-candidates

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In the patched tree:
  - **(1)** `v1.md` exists with the front matter above, the template's sections (Motivation, Scope, Conventions, Requirements, Versioning and compatibility, Conformance, Open questions) and the DRAFT banner with the RFC 2119 keywords.
  - **(2)** `docs/design/specs/README.md` indexes the spec with its status. In `docs/design/README.md`, the paragraph at `:23-28` is reworded. Keep the class table. Grep-checked:
    - it no longer contains "no specification yet";
    - it links `specs/README.md` and names the review-file spec as the first spec.

    Reviewer-checked:
    - it still says the ledger entry format is specified when the ledger writer is built;
    - it drops the ordinals the new spec makes false: "gets the **first** specification" and "the second candidate". The rule-pack format may stay as a later candidate.

    ADR-0004 still says "autobook has none yet" (`adr/0004-proposal-and-spec-process.md:51`). It is an ADR, it is out of scope (no edit to 0004), and the stale sentence is **accepted**. A reviewer finding on it is not a defect of this patch.
  - **(3)** Requirements has six numbered subsections, R1–R6. R1, R2, R3, R5 and R6's FX-held / no-create / multi-currency part are normative. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
    - R4 is a headed subsection that says only "specified in the next revision (#199)" and holds no normative text.
    - R6 has an `unverified` sub-part with the same placeholder.
  - **(4)** Conformance gives E1–E3 and E5 inline as synthetic example files, then a case table that maps every case to an R-number. The table includes **every** case named under *Design → Settled points* below and every A-side item under *Design → Kept from v3*. A case named there and missing from the table fails this criterion.
  - **(5)** Scope lists all six topics. It names each part of the file the spec does not define, with that part's owner. No Requirements subsection restates the row format, split lines, statuses in general, the header or the stale-review refusal. The framing / encoding / row-ID-form / escaping row names **#32, #194 and #196** and does **not** link architecture chapter 5.
  - **(6)** `nox -s gate` passes, including `nox -s docs` (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`). Every relative link resolves. Links stay links: no relative link is turned into inline code to get past the checker.
    - **The gate does not see `v1.md`'s own links while the harness gap is open.** `docs_links.py` scans only tracked `.md` files (`:291`, `:306`), so an untracked `v1.md` is never scanned (see *Falsifiability*).
    - Until the harness fix lands, Do runs `docs_links.py` in its own scratch checkout, with the patch applied and the new files staged (`git apply` then `git add -N docs/design/specs`). Do pastes the output into `build-notes.md`. That output must list `v1.md` among the files checked and report zero broken links.
    - At Check, (6) for `v1.md` is a §6 NEEDS-HUMAN item unless C4-ci ran with the files tracked.
  - **(7)** Every fixture is visibly synthetic (`MUSTERMARKT`, `ZETA MARKT`, `Ausgaben:Lebensmittel`, …). No real memo, IBAN, creditor ID, counterparty, employer or bank name appears.
  - **(8)** The spec cites proposal 0005 by **section anchor only**, never by line number. #186 moves 0005's line numbers in the same wave. Two checks:
    - **Grep-checked:** no `0005…:NNN` line citation appears.
    - **Anchor check:** every anchor must resolve. `docs_links.py` does not check fragments (`:40`), so this bundle ships the check: `python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md docs/design/proposals/draft/0005-beancount-ledger.md` (run from the target root; the script path is in autobook-pdca). It must exit 0. It computes GitHub heading slugs. It passes on v3's 11 fragments at `67232fc` and fails on a mangled one.

      Do runs it and pastes the output into build-notes. Check re-runs it on the **folded** tree after #186, because #186 edits 0005 in the same wave.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): fail — nox > * docs: failed, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/README.md docs/design/specs/README.md docs/design/specs/review-file/v1.md)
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

Review #198’s draft v1 contract for how Autobook renders candidate entries and records approvals, unrelated evidence, and no-create decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The renderer and parser have a bounded, testable target. R1–R3, R5 and the FX part of R6 are in scope, with decision withdrawal and unverified rows reserved for #199 (`brief.md:24`, `brief.md:56`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the stated documentation gap. The draft-and-index assertion failed and the design map still said there was no spec. This is a new spec, not a runtime regression (`docs/design/README.md:23`, base). |
| C3 Change | NEEDS-HUMAN | Confirm the brief’s affected-path prior-art search against merged and closed or rejected work, and confirm the draft preserves the agreed v3 text outside the named amendments. The patch stays within the three planned docs paths, but the supplied single-commit snapshot has no remote history or v3 source for those checks (`brief.md:3`, `brief.md:104`, `docs/design/specs/README.md:20`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Require an indexed C4-ci run and recheck anchors on the #186 fold. The documentation assertion went red→green and the independent indexed docs and spelling run passed, but both frozen attempts failed only on the two unindexed link targets, and the behavioral verifier ran no test (`gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`, `brief.md:38`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Define a single display for an entry hit by two destination legs and make chosen-match eligibility explicit. Otherwise the renderer and parser can disagree on the same entry or accept `m` on an ordinary row that 0005 says to refuse (`docs/design/specs/review-file/v1.md:163`, `docs/design/specs/review-file/v1.md:267`, `docs/design/proposals/draft/0005-beancount-ledger.md:1454`, `docs/design/proposals/draft/0005-beancount-ledger.md:1775`). |
| T1 Structure | PASS | The draft follows the template and is indexed without moving the ledger-format milestone. The deferred requirements remain explicit placeholders (`docs/design/README.md:23`, `docs/design/specs/README.md:18`, `docs/design/specs/review-file/v1.md:508`, `docs/design/specs/review-file/v1.md:579`). |
| T2 Shape | PASS | The review shape distinguishes an empty search from an inapplicable search and specifies integer cents or exact decimal strings. The fixtures are synthetic and the threat-model gate found no security-relevant path change (`docs/design/specs/review-file/v1.md:394`, `docs/design/specs/review-file/v1.md:494`, `docs/design/specs/review-file/v1.md:638`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This draft does not change application code, dependencies, tests, or the test environment. The collection gate was a no-op, not a test execution (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | Deferred by design. The PR description is drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Extend C85 to reject an approval with one visible candidate and one additional hidden occurrence. The empty-line fixture can pass with a coarse nonempty check, allowing an approval to bind to evidence the user never saw (`docs/design/specs/review-file/v1.md:472`, `docs/design/specs/review-file/v1.md:852`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the displayed-currency and split baseline are sufficient for informed approval, and that E3 can move from rejected under `full` to FX-held evidence-only without clearing the rejection. These are sign-off decisions for #32 and #194, not outcomes established by document checks (`docs/design/specs/review-file/v1.md:455`, `docs/design/specs/review-file/v1.md:727`, `docs/design/proposals/draft/0005-beancount-ledger.md:1149`, `docs/design/proposals/draft/0005-beancount-ledger.md:3076`). |

### Verification notes

- The base link check was green, as expected for a tree without the new index references (157 relative links in 42 files). After restoring the patch, the unindexed scan reproduced the exact two broken links in the frozen log. With both new files verified in `git ls-files`, `nox -s docs typos` passed (176 links in 44 Markdown files, zero broken, and all six docs-check unit tests passed). The index-only setup was reverted and the supplied patch still reverse-checks cleanly. The link scanner reads and resolves tracked paths only (`.github/docs-check/docs_links.py:291`, `.github/docs-check/docs_links.py:306`).
- The offline sandbox could not install the pinned dependencies for a complete local `nox -s gate`. Its docs and spelling sessions did pass with the new files indexed. The frozen log shows formatting, lint, types, licences and spelling passing and 1,969 tests passing on each attempt. The only frozen failure was the index-related docs failure. This is a host/harness caveat, not a patch defect (`gate-logs/C4-ci.log:99`, `gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:228`, `gate-logs/C4-ci.log:253`).
- An independent heading-slug check passed all 11 proposal fragments and both AGENTS fragments on the supplied target, and rejected deliberately mangled fragments. No proposal line-number citation remained. The brief’s helper and an identifiable #186 fold were not supplied, so this does not establish the folded result. Run the same fragment check on the folded tree before sign-off (`docs/design/specs/review-file/v1.md:948`, `brief.md:34`).
- The path-limited local history check found only the synthetic base commit for the design map, neither new spec file in its tree, and no remote or other refs supplying history. The brief records checking `docs/design/specs/` and `docs/design/README.md`, adjacent merges, and the rejected #126 iterations. The artifact does not let Check corroborate the closed-PR search (`brief.md:105`).

### Case traces

- **Destination overlap.** I checked a same-day EUR proposal with a −100 source posting and +60 and +40 to two of the user’s other EUR accounts. A balanced entry funded from a different account with those same credits hits both destination searches and never hits the source. 0005 makes both legs searchable. R1 requires one line, but either +60 or +40 and either destination comment currently fits R1/R2. Specify which account and movement the shared line shows, keep the entry in both destination baselines, and add a recording and parser round-trip case (`docs/design/proposals/draft/0005-beancount-ledger.md:1775`, `docs/design/specs/review-file/v1.md:163`, `docs/design/specs/review-file/v1.md:348`).
- **Chosen-match eligibility.** An ordinary single-currency, non-settlement bank debit with two same-currency exact candidates is queued rather than matched automatically. Neither candidate need be trade or FX evidence. R1’s catch-all displays them, its kind rule can make them `m`, and its mark rule has no explicit row-level refusal. 0005 permits `m` only for the listed confirmation and rebind classes. Make that eligibility explicit in the offer/line contract and test that this ordinary row cannot record a chosen match (`docs/design/proposals/draft/0005-beancount-ledger.md:1366`, `docs/design/proposals/draft/0005-beancount-ledger.md:1454`, `docs/design/specs/review-file/v1.md:147`, `docs/design/specs/review-file/v1.md:177`, `docs/design/specs/review-file/v1.md:267`).
- **Hidden occurrence.** Use a review whose visible line represents one occurrence of an identity/fingerprint pair and whose single screen claims two. Submit `a` with that real line intact. Expect exit 5 and no approval, then repeat with the screen count reduced to one as a positive control. That distinguishes membership by pair from the required coverage of occurrences, without summing counts across screens (`docs/design/specs/review-file/v1.md:469`, `docs/design/specs/review-file/v1.md:472`, `docs/design/proposals/draft/0005-beancount-ledger.md:3277`).
- **Earlier overlap fixes.** E2’s potentially competing destination-leg rows are 13, 21, and 8 days apart, all outside ±5. R1 now gives no-create offers precedence, and R2/R5 agree on the source movement and the scope of `u` when settlement and destination screens share an entry. No runtime capability probe was added (`docs/design/specs/review-file/v1.md:129`, `docs/design/specs/review-file/v1.md:364`, `docs/design/specs/review-file/v1.md:706`, `docs/design/specs/review-file/v1.md:710`, `docs/design/specs/review-file/v1.md:715`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 198 (review-file spec, review part)

Scope: `docs/design/specs/review-file/v1.md`, `docs/design/specs/README.md` and `docs/design/README.md:23-31`, checked against the target tree at `$PDCA_TARGET`. This is a docs-only patch, so no test can go red→green (`gate-logs/C4-verify.log:10`, UNVERIFIABLE 77, as the brief expects).

## Attacks on the evidence

- **The C4-ci red is environmental, not a defect. I could not refute the docs gate.** Both frozen attempts fail only on `docs/design/README.md:23` → `specs/README.md` and `:24` → `specs/review-file/v1.md` (`gate-logs/C4-ci.log:125-126`, `:254-255`). Those are links to the two new, untracked files. I re-ran the gate in a scratch copy of the target with the new files staged (`git add -N docs/design/specs`):
  - `docs_links.py` reported `176 relative links in 44 Markdown files, 0 broken`, exit 0. This time it scanned `v1.md`'s own links too.
  - `lint_docs.py` passed.
  - `typos` was clean.
- **The criterion (8) anchors hold. I could not refute them.**
  - No `0005…:NNN` line citation appears in `v1.md`.
  - I computed the GitHub slugs of 0005's headings by hand: `#1-scope`, `#43-exit-codes`, `#44-contracts-…`, `#7-correlation`, `#81-queue`, `#82-match_existing`, `#103-apply`, `#11-staging`, `#12-review-file`, `#16-build-order` and `#181-s1-the-cash-side-v1`. Each matches a heading in `docs/design/proposals/draft/0005-beancount-ledger.md` (lines 94, 270, 285, 1051, 1336, 1352, 1610, 2424, 2592, 2837, 3026).
  - The two AGENTS.md fragments also resolve (`v1.md:959-960`).
  - I did **not** run the shipped `check-0005-anchors.py`, because it lives in autobook-pdca and not in this sandbox.
- NEEDS-HUMAN [human] — Criterion (6) for `v1.md`'s own links is, by the brief's rule, a §6 item. The reason is that C4-ci did not run with the files tracked (`brief.md:32`; `.github/docs-check/docs_links.py:291`, `:306`). My staged re-run above came out green, so the evidence supports accepting it. Still, the harness gap (a plain `git apply` in the worktree) is the human's to close. The criterion (8) anchor re-check on the tree after the #186 fold also still has to happen: the 0005 in this target may be from before #186.

## Attacks on the fix (the spec's content)

- NEEDS-HUMAN [impl] — **v1 makes `m` legal on rows where 0005 says `m` aborts, and it does not record the conflict.**
  - **What 0005 says.** 0005 §12 (`0005-beancount-ledger.md:2626-2630`) and §8.2 (`:1454-1464`) allow `m` only in four cases:
    - under an orphaned row;
    - under a row the trade screens queued;
    - on a §7 FX confirmation;
    - on a line of a multi-currency source.
  - §8.2 says "An `m` under a row that is not orphaned aborts the parse — except …" those cases.
  - **What v1 says.** The catch-all row of v1's R1 table (`v1.md:147`, "Any other row whose screens found an entry: an exact candidate …", added for open question 16) now lists *every* queued row that has candidates. R1's `m` rule (`v1.md:267-270`) accepts `m` on any kind-`m` line. Nowhere does it limit `m` to 0005's four row classes.
  - **Concrete failing case:** a row on `Aktiva:Bank:Girokonto` (single-currency, not a settlement account, no FX), `-18,50 EUR`. Two distinct hand-written `-18,50 EUR` entries lie within ±5 days, so the row is queued as "ambiguous match" (§8.2 "Ambiguous or absent → queue. Never guess", `:1366`).
    - Under v1, `review-file` writes two kind-`m` lines with the offer `full`.
    - `m` on one of them is accepted and recorded as `match_source` `chosen`.
    - Under 0005 §12/§8.2 the same file must exit 5.
  - **Why this matters:** the #32 renderer and the #194 parser, each following one of the two documents, would disagree on whether this file parses. Preventing that disagreement is the spec's stated purpose (`v1.md:24-26`).
  - **Why it breaks the brief:** the brief's rule is "the source wins and the spec records the conflict as an open question" (`brief.md:10`). The spec does neither. Its "Left open" list (`v1.md:928-946`) does not mention this conflict.
  - **Fix (the builder can do it):** in R1, make `m` abort on a row outside 0005's four classes, and add a conformance case for the ambiguous ordinary row. Or, if the human wants to widen `m`, record this as an open question instead.
- **Lower severity, not a §6 item: the same catch-all row lists a no-create row that can take no decision at all.**
  - **The case:** a rule-excluded row on a single-currency source, whose only screen hit is a destination-search or §7 amount-independent-transfer entry (kind `e`). It falls through table rows 5 and 6 (`v1.md:143-144`, which need "a match candidate or deferring evidence") into the catch-all (`:147`) with the offer `no_create`.
  - **What the user can do:** only `?`.
    - `m` aborts on kind `e` (`:273`).
    - `u` aborts on a destination-only line (`:357`), and it is not settlement evidence or an exact candidate either (R5, `:514-521`).
    - `a` aborts under R6 (`:589`).
    - `s` and `x` abort under `no_create` (`:597`).
  - **Why it conflicts:** *Conventions* quotes §7: such a row is shown "only for `m` … or for an evidence-only decision" (`v1.md:86-87`). Showing it is harmless, but it contradicts that sentence. This could be folded into the fix above: exclude, from the catch-all, no-create rows that have no decision to offer.

## Attempted and not refuted

- **Settled point 1** (`s`/`x` on no-create rows) is consistent across the documents: *Conventions* `v1.md:105-107`, R5 `:528-531` and R6 `:595-602` agree, the offer comes from the record, and cases C56–C60 cover it. The FX-held + rejected → `evidence_only` precedence holds (C40). Rule-excluded rows with deferring evidence → `no_create` holds (C77, C78).
- **Settled points 2–4** each have their case:
  - point 2: C67;
  - point 3: C69;
  - point 4: C70–C72, with C73 and C81 pinning the `(split)` amount-column form and its compare.
- **The E2 date geometry:** I recomputed the ±5-day windows for the destination search and the settlement screen, including §18.1's one-hop trade-evidence rule (`0005:3200-3215`), for `a07c31` (07-22), `6f2e88` (07-30), `b1c2d3` (08-12) and `c5d6e7` (08-20). No row's screens reach another row's entries, so the iteration-2 T5 inconsistency is gone.
- **The iteration-2 R2/R5 conflict** (an entry found both by the destination search and by the settlement screen) is now settled one way, in R2 at `v1.md:364-380` with C82 and C83.
- **R5 `units` example** (`v1.md:465`): 0.125 + 0.0010 = 0.1260, correct. No float appears in the JSON shape (`:403-445`).
- **Brief criteria (2), (5) and (7):**
  - (2): the README drops "no specification yet", "first specification" and "second candidate", and keeps the sentence that the ledger format is specified when the ledger writer is built.
  - (5): the framing row names #32, #194 and #196 and does not link architecture chapter 5 (`v1.md:61`; no "architecture" in the file).
  - (7): the fixtures are synthetic.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): review-file-spec-candidates (#198)

**Attacker-reachable inputs this diff touches:** no code path. The patch is documentation only. It is, however, the normative draft for the review-file parser (threat model, *Components that matter most*, item 2), so it was reviewed as design against two untrusted inputs: the review file as handed back (*Where untrusted input enters*, item 5), and counterparty memo text echoed into it, now also through the narration of entries Autobook created (`docs/design/specs/review-file/v1.md:198`; OFX line breaks in `NAME`/`MEMO` are kept verbatim, `docs/design/proposals/draft/0005-beancount-ledger.md:340-341`).

Rated on the scale of `.oss-scanner/threat_model.md` (*How we rate severity*). Nothing here was run: the patch ships no code and no test (`gate-logs/C4-verify.log:10`), so each finding is a reading of the text with a concrete input.

## Findings

- NEEDS-HUMAN [impl] — **High if it reaches code (a transfer booked from both statements); as text, a missing rule and case.** `docs/design/specs/review-file/v1.md:483-492` (R3, *What `decide` stores*).
  - **Input, and who controls it:** the account column of a row line that has candidate lines. The user may type over it (`0005-beancount-ledger.md:2631`).
  - **What goes wrong:** R3 records `approved` as a create for any `a` on a row in the object, and calls the record's `shown` "the set `apply` later checks against". `shown` holds only the accounts the review searched. A destination typed over to another of the user's own accounts was never searched or shown, yet the approval is recorded as bound to the old destination's set. Proposal 0005 says the opposite: such an edit queues the row and "the approval is not carried forward" (`0005-beancount-ledger.md:3355-3358`, `:1160-1164`). The spec neither points there nor lists the conflict under *Open questions*. A parser built from the case table alone records the approval. Only the apply-side search of the new destination then stops a second booking (`0005-beancount-ledger.md:1765-1772`), and that belongs to the writer part, #129.
  - **Concrete input:** E2, row `6f2e88` (`v1.md:706`). Save it with `a`, with its account typed over from `Aktiva:Bank:Girokonto` to `Aktiva:Bank:Tagesgeld`, candidate lines `-`. Add a ledger entry dated 2026-07-30 that posts +200,00 EUR to `Aktiva:Bank:Tagesgeld` from `Aktiva:Bargeld`: the twin, in the other account, of E2's destination-only candidate (`v1.md:708-709`). It does not move the source account, so no screen of the review found it, and `shown.exact` holds only `Aktiva:Broker:Verrechnung` and `Aktiva:Bank:Girokonto`. C21 (`v1.md:804`) is the nearest case and says "approved create". No case covers the typed-over row: the only typed-over cases are C51 and C52 (`v1.md:818-819`), both on no-create rows.
  - **Fix:** one sentence in R3 that points to 0005 §18.1, *One decision per row*: `approved` stays `null` and the row is queued with the edit kept. Add a conformance case for the input above.

- NEEDS-HUMAN [impl] — **Low as text (the rule exists by reference); the conformance table covers only half of the forgery defence.** `docs/design/specs/review-file/v1.md:262`, `:789` (C4).
  - **Input, and who controls it:** a candidate ID that occurs twice in the file. The route is counterparty text: a memo, or the narration of an entry Autobook created from one (`v1.md:198`), that holds a line break followed by a copy of a real candidate line with another mark. Escaping of echoed text is deferred to #32/#196 (`v1.md:61`) and that deferral is not re-raised here. Until it lands, the by-ID parse is the only defence.
  - **What goes wrong:** R1 restates the unknown-ID abort and pins it with C4. The duplicate-ID abort is left to 0005 §12 (`v1.md:52`), whose wording covers "a copied row or posting line" and gives the reason "staging holds one decision per row" (`0005-beancount-ledger.md:2640-2643`). Candidate lines are a new line class with their own marks. R1's own rules do not catch a copy marked `-` beside one marked `u`, or one `-` beside one `m`: that is still exactly one `m`. A parser that keeps the first or the last copy would record a `u` or an `m` the user never typed. A forged `m` leaves a statement line unbooked; a forged `u` ends a closing-balance deferral.
  - **Concrete input:** E3 with a second copy of `77b3c5.mc8d21a6f40e9`, one marked `u` and one `-`, must exit 5. E1's first file with the posting line `8c01d2.m5e0b77c4a912.1` twice must exit 5.
  - **Relation to the known gap:** abuse-case tests for the review-file parser are an open item (`.oss-scanner/threat_model.md:857-860`). This is raised only because the patch defines the case list for the new line class and pins the unknown-ID half.
  - **Fix:** two rows in the case table.

- **Low, design observation; no action asked in this patch.** `docs/design/specs/review-file/v1.md:191-198`. A candidate line shows date, amount, other account and narration. The fingerprint that an `m` binds to also covers payee, flag, tags and links (`0005-beancount-ledger.md:3144-3149`).
  - **Concrete input:** two hand-written trades on 2026-07-22, each −250,00 EUR from `Aktiva:Broker:Verrechnung` to `Aktiva:Broker:Clearing`, with payees `MUSTER ETF A` and `MUSTER ETF B` and the same narration `Kauf`. Their fingerprints differ, so R2's guard against indistinguishable candidates does not apply. The file shows two lines that differ only in 12 hex digits, and `m` on either is accepted.
  - **Why it matters:** this is the case 0005 names as the reason the user confirms a trade match (`0005-beancount-ledger.md:3141-3143`). Nothing is written by a match, so the harm is a claim on the wrong entry.
  - **Origin:** the four shown fields come from 0005 §8.2 (`0005-beancount-ledger.md:1428-1431`); v1 extends them to every candidate class. Showing the payee would be a change against the source and belongs to #32 or the next revision.

## Checked, no finding

- **Forged or shifted candidate lines.** A forged line needs an ID the review record holds for that row; any other ID aborts (`v1.md:262`, C4). Read-only fields are compared with the record (`v1.md:256-260`; C5, C66, C81). A missing candidate or posting line aborts (`v1.md:264-265`). The `#` comments carry no meaning for the parser (C60).
- **The offer comes from the review record, never from the file** (`v1.md:110-113`; C51, C52, C60). A typed-over account or a deleted comment cannot turn a no-create row into a create. A gate result that changes after the review gives the row a new revision (`0005-beancount-ledger.md:1149-1150`), so the recorded offer is not a stale grant.
- **An approval binds only to entries the file showed** (`v1.md:472-477`; C84, C85). This closes the iteration-2 finding. The one path left is the first finding above.
- **Create or match on an automatic trade match** (`v1.md:292-323`). `review-file` never writes `u` on the proposed match's line, so the `u` that turns `a` into a create is always one the user typed (C9). `a` with any other `u` aborts (C67, C68). A pre-written `u` cannot turn a confirmation into a create.
- **The "unrelated" judgement** (`v1.md:547-571`). It is bound to identity, fingerprint and count, creates nothing, and leaves the entry in duplicate screening. Where it is lost or not covered, the assertion is deferred again, which is the safe direction (C39).
- **Money.** Integer `amount_cents`, `units` as a decimal string, no float (`v1.md:394-401`, `:455-467`; C76, C86).
- **Privacy.** Every fixture is synthetic: no real memo, IBAN, creditor ID or counterparty. `reviews.baselines` holds accounts, dates, amounts, hashes and counts, and no memo or narration. An abort reports a line number, not the line.
- **Fingerprint-prefix collision** (`v1.md:944-946`). The spec lists it as open. It fails closed: `review-file` writes a duplicate ID and the parse aborts. Reaching it needs control of the full content of two ledger entries under one row. Not raised.
- **Replay of an older saved file** over a newer judgement or approval is R4's subject (#199, `v1.md:508-510`), a placeholder in this revision by the brief. Not raised.
- **Gate evidence.** C4-ci is red only on the two links to the new, untracked files (`gate-logs/C4-ci.log:125-126`), which the brief records as the harness gap. T2 passed because no code path is touched (`gate-logs/T2-threat-model.log:10`). Neither bears on security.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C3 Change — Confirm the brief’s affected-path prior-art search against merged and closed or rejected work, and confirm the draft preserves the agreed v3 text outside the named amendments. The patch stays within the three planned docs paths, but the supplied single-commit snapshot has no remote history or v3 source for those checks (`brief.md:3`, `brief.md:104`, `docs/design/specs/README.md:20`).
- [x] C4 Verification (red→green) — Require an indexed C4-ci run and recheck anchors on the #186 fold. The documentation assertion went red→green and the independent indexed docs and spelling run passed, but both frozen attempts failed only on the two unindexed link targets, and the behavioral verifier ran no test (`gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`, `brief.md:38`).
- [ ] C5 Causal adequacy — Define a single display for an entry hit by two destination legs and make chosen-match eligibility explicit. Otherwise the renderer and parser can disagree on the same entry or accept `m` on an ordinary row that 0005 says to refuse (`docs/design/specs/review-file/v1.md:163`, `docs/design/specs/review-file/v1.md:267`, `docs/design/proposals/draft/0005-beancount-ledger.md:1454`, `docs/design/proposals/draft/0005-beancount-ledger.md:1775`).
- [ ] T5 Judgment — Extend C85 to reject an approval with one visible candidate and one additional hidden occurrence. The empty-line fixture can pass with a coarse nonempty check, allowing an approval to bind to evidence the user never saw (`docs/design/specs/review-file/v1.md:472`, `docs/design/specs/review-file/v1.md:852`).
- [x] Validation — fitness-to-purpose — Confirm the displayed-currency and split baseline are sufficient for informed approval, and that E3 can move from rejected under `full` to FX-held evidence-only without clearing the rejection. These are sign-off decisions for #32 and #194, not outcomes established by document checks (`docs/design/specs/review-file/v1.md:455`, `docs/design/specs/review-file/v1.md:727`, `docs/design/proposals/draft/0005-beancount-ledger.md:1149`, `docs/design/proposals/draft/0005-beancount-ledger.md:3076`).
- [x] Criterion (6) for `v1.md`'s own links is, by the brief's rule, a §6 item. The reason is that C4-ci did not run with the files tracked (`brief.md:32`; `.github/docs-check/docs_links.py:291`, `:306`). My staged re-run above came out green, so the evidence supports accepting it. Still, the harness gap (a plain `git apply` in the worktree) is the human's to close. The criterion (8) anchor re-check on the tree after the #186 fold also still has to happen: the 0005 in this target may be from before #186.
- [ ] **v1 makes `m` legal on rows where 0005 says `m` aborts, and it does not record the conflict.**
- [ ] **High if it reaches code (a transfer booked from both statements); as text, a missing rule and case.** `docs/design/specs/review-file/v1.md:483-492` (R3, *What `decide` stores*).
- [ ] **Low as text (the rule exists by reference); the conformance table covers only half of the forgery defence.** `docs/design/specs/review-file/v1.md:262`, `:789` (C4).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/README.md docs/design/specs/README.md docs/design/specs/review-file/v1.md)
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [ ] **The bundle has no `notes.json`, so I could not check the tracker thread for this child.** The bundle holds only `brief.md` and `sources/` (`issue-32.md`, `issue-33.md`, `0005-beancount-ledger.md`, `AGENTS.md`, `v1-draft-iteration-v3.md`). There is also no `dependency-state.json`. Nothing in the bundle covers #198, #126, #194, #196, #197 or #199. That leaves three brief claims unverified:
- [ ] **Criterion (6) is close to vacuous for the one file that matters, because of the harness gap.** The brief treats the gap as "a red that names only links to `docs/design/specs/`" (`brief.md:26`). The checker's scan is narrower than that: `docs_links.py:306` scans only `md_files = sorted(p for p in tracked if p.endswith(".md"))`, the files `git ls-files` returns (`:291`). An untracked `docs/design/specs/review-file/v1.md` is never scanned. So none of its roughly 18 outgoing relative links, such as `[s181]`, `[ag-hard]` and `[identity]`, gets checked, and a broken one stays green. Criterion (6), "Every relative link resolves", therefore cannot be verified by the gate for `v1.md` until `--intent-to-add` lands. The brief should either require a manual run against a tree where the file is staged, or state that (6) is unverified for `v1.md` rather than environmental.
- [ ] **Criterion (8) is not falsifiable as written: no gate checks anchors.** `docs_links.py:40` lists as a known gap: "`#fragment` anchors are not checked against headings". A grep can show that no line number is cited. It cannot show that the cited anchors exist. v3's anchors are hand-derived slugs, for example `#181-s1-the-cash-side-v1` for `#### 18.1 S1: the cash side (v1)` at `0005-beancount-ledger.md:2911`, and `#82-match_existing` for ``#### 8.2 `match_existing` ``. #186 changes 0005 in the same wave, so a heading rename there would break them silently. The criterion should name a check that compares each fragment with 0005's headings at the merge base, or say that only "no line numbers" is gated.
- [ ] **Settled point 1 contradicts v3's E3 fixture, which the brief tells Do to keep.** Point 1 says that on a no-create row outside a multi-currency source, "`s` or `x` aborts" (`brief.md:91`). 0005 supports that: `0005:137-139` allows "`m`, `s` or `x`" only "on a multi-currency source". But E3's row `3e4f5a` is "an FX-held row the user rejected with `x` in an earlier review" (`v1-draft-iteration-v3.md:679-682`, case C40). It sits on a single-currency path (an FX leg into `Aktiva:Bank:Pfundkonto`). Under point 1 that earlier `x` would have exited 5, so the fixture assumes a state the spec forbids. The brief needs to say how that row got rejected (for example `resolve --reject`, or a disposition change after the `x`), or tell Do to rewrite E3/C40–C43.
- [ ] **"Keep v3, do not rewrite it" conflicts with settled points 1–4, which change normative text the brief does not list.**
- [ ] **No settled point covers settlement-evidence lines in another currency in `reviews.baselines`.** Point 4 shows such an entry "in GBP" on a EUR row. R3's `lines[].amount_cents`/`currency` are defined as the searched account and currency, and R5's `unrelated` multiset binds to what was shown. The brief does not say whether `lines` records the displayed currency or the searched one, or how `(split)` with several non-row currencies is stored. The only case it requires is "shown in GBP … `m` → exit 5", which leaves the stored shape untested. That gap leaves R3 not "settled implementably", which is the sign-off bar at `brief.md:28`.
- [ ] **The brief tells Do to cite a stub tree that AGENTS.md marks as GnuCash-era.** v3 keeps `[identity]: ../../../../src/autobook/book/identity.py` (`v3:898`) as the evidence that the content hash and the review fingerprint "are one value" (`v3:165-170`). `AGENTS.md:15-19` says "the stubs under `src/autobook/book/` … date from the GnuCash design … Do not extend those." The file exists (`src/autobook/book/identity.py:1` documents the content hash as both identity and fingerprint), so the link resolves. But a normative spec that rests R1's ID rule on code flagged for removal will break when the code moves. The brief should either keep this as an Open question (v3's OQ 2 already partly does) or drop the code link.
- [ ] **One part of criterion (2) cannot be met cleanly.** It requires that `docs/design/README.md` "keeps the note that the ledger entry format is specified with the writer". The current paragraph (`docs/design/README.md:23-28`) says "That format gets the **first** specification when the ledger writer is built" and calls the rule-pack format "the second candidate". Both ordinal claims become false, so the paragraph must be reworded, and a grep cannot pass or fail the result. Separately, ADR-0004 still says "autobook has none yet" (`adr/0004-proposal-and-spec-process.md:51`), and the brief bars edits to 0004 (`brief.md:52`). That stale sentence should be accepted explicitly rather than surface as a reviewer finding.
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] T5 Judgment — Confirm the merged and closed/rejected prior-art search by each affected path before adopting the draft — the brief records the search, but the one-commit target has no remote or historical refs to corroborate it (`brief.md:105`, `patch.diff:1`, `patch.diff:27`, `patch.diff:53`).
- [x] The gate row C4-ci is red only because the harness applies new files untracked. Clearing it needs a gate re-run with the files tracked, or a human override at sign-off. I confirmed the green in a scratch copy, but that run is not the gate.
- [x] Nothing in the target tells me whether #186's edits to 0005 are folded in. The brief requires the anchor check to be re-run on the folded tree after #186, and that re-run is still open.
- [ ] **High if built as written (a trade booked twice); design gap, unconfirmed.** `docs/design/specs/review-file/v1.md:258-283` with the record shape at `docs/design/specs/review-file/v1.md:394-398`.
- [x] C1 Spec — Confirm the reported merged and closed/rejected prior-art search for both new spec paths and the design index — the supplied one-commit target has no remote history, so it establishes the starting state but cannot corroborate the brief’s history claims (`brief.md:105`, `docs/design/README.md:23`, `docs/design/specs/README.md:20`).
- [x] **C4-ci (`gate-logs/C4-ci.log:125-129`) and C4-verify (`gate-logs/C4-verify.log:10`, exit 77) can't sign off this patch.** C4-ci never ran with the new files tracked, and C4-verify cannot run on a docs-only patch. My scratch rerun shows 0 broken links in 44 files, but that is advisory, not a gate. The human accepts criterion (6) on this evidence or on a harness rerun with the files tracked.
- [ ] **A file that `review-file` itself wrote aborts after the most natural edit.**

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Fix the five spec findings below; keep everything else as built (the earlier rounds' fixes hold). - Chosen-match eligibility (R1): `m` must abort on a row outside the four row classes proposal 0005 §12 / §8.2 allow it on (orphaned row, a row the trade screens queued, a §7 FX confirmation, a line of a multi-currency source). Add a conformance case: an ordinary single-currency row queued with two exact candidates, `m` on one of them → exit 5, nothing recorded. - One entry hit by two destination legs (R1/R2): say which account and movement its single line shows, keep the entry in both destination baselines, and add a recording case and a parser round-trip case. - Destination typed over, then `a` (R3): add the rule from 0005 §18.1 *One decision per row* by section anchor — `approved` stays `null` and the row is queued with the edit kept, the approval is not carried forward. Add a conformance case (E2 row `6f2e88` saved with `a` and its account typed over). - Hidden occurrence (C85): add a case where the visible line stands for one occurrence and the screen claims two, `a` → exit 5, with the count reduced to one as the positive control. - Duplicate candidate ID: add two case rows — the same candidate ID twice with different marks → exit 5, and the same posting line twice → exit 5. - Proposed automatic trade match not in the record (R1/R3, the round-1 "trade booked twice" finding): whether `a` means "confirm the match" or (with `u`) "create" depends on which line was the proposed match, but the review record does not store it and recording the create clears it from staging, so re-reading the same saved file (`decide`, then `apply --from`) can refuse the create or read a create where the user meant the match. Do not change the `reviews.baselines` shape. Instead add an Open questions entry stating the gap (the record must say which line was the proposed match; what a changed answer means on re-read) and hand both halves to #199, and add one sentence at R1's automatic-trade-match rule pointing to R4 (#199), as the spec already does for `m` seen again. Cite 0005 by section anchor only. - The C4-ci docs red on the two links into the new `docs/design/specs/` is the harness gap (new files are applied untracked); it is accepted at sign-off. Do not work around it, and keep pasting the staged link run and the anchor check into build-notes.
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
