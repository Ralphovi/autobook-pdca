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

Review #198 adds Autobook’s draft contract for review-file candidate lines, approved candidate sets and unrelated evidence, leaving replacement, withdrawal and unverified rows to #199.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which decisions are normative now, gives observable acceptance and refusal criteria, and reserves replacement, withdrawal and unverified semantics for the next revision (`brief.md:13`, `brief.md:24`). |
| C2 Reproduction (red pre-fix) | N/A | No prior parser behavior is being fixed. With the patch stashed, the structural check exited 1 because both spec files were absent and the design index said “no specification yet” (`docs/design/README.md:23`, pre-fix). |
| C3 Change | PASS | The patch stays within the three planned documentation paths, retains the ledger-writer milestone, and leaves the #199 requirements as placeholders (`docs/design/README.md:23`, `docs/design/specs/review-file/v1.md:441`, `docs/design/specs/review-file/v1.md:507`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm C4-ci goes green with the new files indexed — both frozen attempts failed only on the two untracked link targets, while the independent indexed docs/typos run passed with 176 links in 44 files and zero broken. The behavioral verifier did not run a test (`gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the R1 offer table agree with R6 when an FX-held or rule-excluded row also has deferring settlement evidence, and add an overlap case — the renderer can otherwise record `full` where the parser needs a no-create offer to refuse `a` (`docs/design/specs/review-file/v1.md:138`, `docs/design/specs/review-file/v1.md:140`, `docs/design/specs/review-file/v1.md:509`). |
| T1 Structure | PASS | The versioned draft and index follow the template, retain all six numbered headings, and give the renderer and parser synthetic conformance vectors (`docs/design/templates/spec.md:15`, `docs/design/specs/README.md:20`, `docs/design/specs/review-file/v1.md:560`). |
| T2 Shape | PASS | The record distinguishes an empty baseline from no baseline, preserves identity, fingerprint and count, and represents amounts without floats. No security-sensitive implementation path changed (`docs/design/specs/review-file/v1.md:339`, `docs/design/specs/review-file/v1.md:409`, `docs/design/specs/review-file/v1.md:427`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | No runtime, dependency, test module or test environment changed. The collection gate reported no applicable work rather than a collection run (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The gate defers the substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the merged and closed/rejected prior-art search by each affected path before adopting the draft — the brief records the search, but the one-commit target has no remote or historical refs to corroborate it (`brief.md:105`, `patch.diff:1`, `patch.diff:27`, `patch.diff:53`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the saved cross-currency amount shape and E3’s retained rejection after a later FX hold give #32 and #194 a contract they can implement consistently — those choices affect both what the reviewer sees and what an unrelated judgment binds to (`docs/design/specs/review-file/v1.md:400`, `docs/design/specs/review-file/v1.md:632`, `docs/design/specs/review-file/v1.md:738`). |

The C5 overlap is reachable. Take an ordinary EUR settlement-account row whose deciding rule sends it to a GBP-only destination, and put an unrelated EUR settlement entry in its match window before the closing date. Proposal 0005 makes the row out of scope and lets the evidence defer the assertion. R6 therefore requires `no_create` on a single-currency source, but R1’s settlement-evidence row says `full` without that exception. A conformance case should check the stored offer, exit 5 with no writes for `a`, and acceptance of a legal evidence-only `u` (`docs/design/proposals/draft/0005-beancount-ledger.md:1122`, `docs/design/proposals/draft/0005-beancount-ledger.md:1204`, `docs/design/proposals/draft/0005-beancount-ledger.md:3360`). No capability probe or fallback was added.

Independent verification used the disposable target. Stashing and restoring the patch flipped the structural check from exit 1 to 0. With the patch restored, the regular index reproduced the exact two-link failure. Indexing both new files made `nox -s docs typos` pass. Local full-gate setup could not install its Python dependencies, so the frozen log is the evidence for the other sessions, including 1,969 tests passed on each attempt. The target patch and original index state were restored (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:99`, `gate-logs/C4-ci.log:228`).

An independent heading-slug check found all 11 proposal anchors and both AGENTS anchors on the supplied tree, and rejected a deliberately mangled fragment. The snapshot does not independently establish #186’s merge provenance, so repeat the anchor check after the fold if that fold is not represented. The original v3 text is not in the supplied bundle, so this review cannot confirm exact preservation of unchanged v3 passages (`docs/design/specs/review-file/v1.md:827`, `brief.md:36`, `brief.md:67`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 198, review-file spec v1 (review part)

This is a docs-only patch, so there is no red→green test to re-run. C4-verify returned UNVERIFIABLE (exit 77, `gate-logs/C4-verify.log`). I tried to break the deterministic checks and the spec text itself. All `path:line` citations refer to the patched tree at `$PDCA_TARGET`.

## Evidence

- **C4-ci red (`gate-logs/C4-ci.log:125-127`) is environmental. It is not a refutation.** The log has only two broken links: `docs/design/README.md:23-24` → `specs/README.md` and `specs/review-file/v1.md`. It scanned 42 files, so `v1.md` was never checked (the harness gap the brief names). I copied the target into my scratch directory, ran `git add -N docs/design/specs` and re-ran both checks. `docs_links.py` reported "176 relative links in 44 Markdown files, 0 broken" (exit 0), and `lint_docs.py` returned OK. So criterion (6) holds for `v1.md`'s own links, and no link was turned into inline code: `v1.md:827-846` are all real reference links. The `check-gates.json` row is still `fail` with `overall: fail`.
- NEEDS-HUMAN [human] — The gate row C4-ci is red only because the harness applies new files untracked. Clearing it needs a gate re-run with the files tracked, or a human override at sign-off. I confirmed the green in a scratch copy, but that run is not the gate.
- **Criterion (8), anchors.** I could not use the bundle's `check-0005-anchors.py` because it lives in autobook-pdca, so I recomputed the GitHub slugs myself. All 11 0005 fragments at `docs/design/specs/review-file/v1.md:827-837` and the 2 AGENTS.md fragments at `:838-839` resolve against this tree. `grep '0005…:NNN'` finds no line citations.
- NEEDS-HUMAN [human] — Nothing in the target tells me whether #186's edits to 0005 are folded in. The brief requires the anchor check to be re-run on the folded tree after #186, and that re-run is still open.
- **Criteria (1) and (2) hold.** The front matter and all seven template sections are present (`v1.md:1-16`, `:18`, `:28`, `:68`, `:119`, `:549`, `:560`, `:746`). `docs/design/README.md:23-31` drops "no specification yet", "first specification" and "the second candidate", links `specs/README.md` and the spec, and keeps "specified when the ledger writer is built".
- **Criteria (4) and (7) hold.** Every case the settled points require is in the table: point 1 → C56, C57, C58 (plus C59, C60); point 2 → C67; point 3 → C69; point 4 → C70, C71, C72. I also checked each "Kept from v3" item against a case: C4, C5, C10, C11, C16, C18, C19, C22, C23, C40, C49, C51, C60, C63-C66, C74, C76. None is missing. The fixtures use synthetic names only.
- **The `identity.py` drop holds.** `v1.md:171-174` now rests only on §8.2. 0005 §8.2 (`0005-beancount-ledger.md:1372-1374`, "the same fields as the review fingerprint") supports "built from the same fields".

## Spec text (attempts to break the contract)

- NEEDS-HUMAN [impl] — **`s`/`x` together with `u` on a `full` row is now undetermined.** `docs/design/specs/review-file/v1.md:461-462` says the row line of a row carrying `u` "may be `?`, or `s` or `x` where R6 allows them". R6 (`:505-547`) only grants `s`/`x` on no-create rows; it says nothing about a `full` row. Read literally, this makes `s`/`x` + `u` on any `full` row an abort. That contradicts 0005 §18.1 (`0005-beancount-ledger.md:3372`, "`s` and `x` keep their meanings … and do not end it"), and it contradicts the implication of R1 `:277-278` and C8 that only the proposed-match line is special. **Concrete case:** take E2, row `6f2e88` (offer `full`, with deferring settlement evidence `6f2e88.e40d6b1f8c357`). Save it with `x` on the row line and `u` on `6f2e88.e40d6b1f8c357`. Under v1 this could be either accepted or exit 5, and no case in the table pins it. The point-1 rewording was aimed only at no-create rows. **Fix:** say "where the row's offer allows them (R5 *Evidence-only rows*, R6)" and add an accept case for `x` + `u` on a `full` settlement-evidence row.
- NEEDS-HUMAN [impl] — **`(split)` in the amount column has no defined line form.** `v1.md:207-208` (settled point 4, third bullet) and C73 (`:741`) put `(split)` in the **amount** column. 0005 §12's row format (`0005-beancount-ledger.md:2597-2604`) only shows `(split)` in the **account** column, after an `amount currency` pair. v1 says it does not define the row format (`:48`), yet it introduces a new amount-column token without an example line. It also does not say what the read-only compare (`:222-226`) checks when the stored `amount_cents`/`currency` are `null` (`:403-405`). The #32 renderer and the #194 parser would each have to invent the layout. For example, is it `(split)  (split)  desc`, and is the currency column empty? That is the divergence this spec exists to prevent (Motivation, `:24-26`). **Fix:** add the C73 line as an inline example and one sentence on how `(split)` is compared on the amount column.
- **The R1 and R5 cases rely on the R4 placeholder (informational, inherited from v3).** E1's main fixture rows `4b7a10`, `1a2b3c` and `4d5e6f` are orphaned (`:577`, `:594-597`). Yet R1 `:150-151` gives "the decisions on a row whose review record holds the offer `orphan`" to R4, which is empty (`:441-443`). R1 `:249-250` also requires an abort on "an `m` that R4 does not allow". So C1, C2, C3, C15 and C65 cannot be fully conformance-tested against this revision alone, until #199 lands. This is within the brief's split and the v3 text the brief says to keep, so I am not raising it as a defect. #194 should not treat v1 alone as enough to cover orphan rows.

## Attempted and not refuted

I tried to break the following and could not:

- offer precedence: C40, C61, C62, and `:101-113` against the R1 table at `:132-141`;
- the point-1 legality split: R6 `:522-529` against Conventions `:86-87` and the R1 table rows `:136-139`;
- the E3 `3e4f5a` reword (`:635-639`): only the backstory changed, and its lines and C40-C43 are unchanged;
- the point-4 stored shape (`:395`, `:400-407`) against C72 and C73;
- the exactly-one-`u` create: `:266-269` with C67 and C68;
- the evidence-only `u` on the formerly proposed line: `:285-289` with C69;
- the owner row for framing and encoding (`:61`): it names #32, #194 and #196 and does not link architecture chapter 5;
- money: `amount_cents` is an integer and `units` is a string (`:342-346`, C76), so no float can appear.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue 198, review-file spec v1 (candidates)

**Attacker-reachable inputs this diff touches: none in code.** The patch is three Markdown files and no parser, renderer or staging code (`src/autobook/pipeline/review_file.py:16-18` is still a stub). It does write the normative contract for threat-model entry point 5, the review file as handed back (`.oss-scanner/threat_model.md:490-492`), so I read the spec as a design for that input. Findings below are against the design, as *Known gaps* allows (`.oss-scanner/threat_model.md:786-788`). Nothing could be run, so no finding is confirmed by a reproducer; each one gives the test that would show it.

## Findings

- NEEDS-HUMAN [human] — **High if built as written (a trade booked twice); design gap, unconfirmed.** `docs/design/specs/review-file/v1.md:258-283` with the record shape at `docs/design/specs/review-file/v1.md:394-398`.
  - **Input and who controls it:** the status marks `a` and `u` in the saved review file (the user), parsed twice in the normal flow: once by `decide`, again by `apply --from FILE` (`AGENTS.md:591`; `docs/design/proposals/draft/0005-beancount-ledger.md:2700-2701`).
  - **What goes wrong:** on a row whose proposal is an automatic trade match, `a` alone confirms the match and writes nothing, while `a` plus `u` on the proposed match's line is a create and writes an entry. The parser therefore has to know that the row was proposed as an automatic match, and which candidate line was the proposed one. The review record does not hold either: `baselines` has `offer`, `lines`, `shown`, `approved` and `unrelated` only, and the offer is `full` for an automatic match and for an ordinary queued row alike (`v1.md:135`). The only other place is `proposals.matched_entry`, and the create itself clears it (`v1.md:262`; 0005 `:3250-3251`). The spec binds the *offer* to the record and not to the row's state at parse time (`v1.md:111`), but says nothing of the kind for the proposed match.
  - **Consequence:** the same saved bytes change meaning once a `decide` has run. After a `decide` recorded the create, the row looks like an ordinary queued row with one candidate, where `a` with every line `-` is a create over the shown candidates, not the match C6 promises. That breaks 0005's "a saved review always says which one the user approved" (`:3276`) and can book the trade beside the entry the user meant to confirm.
  - **Tests that show it (synthetic):** take C7's file for a trade row with one proposed candidate.
    1. Save it `a` with `u` on the proposed line, run `decide`, then hand the same bytes to `apply --from`. Expected: the same create. A parser reading live staging finds no proposed match, so that `u` is illegal with `a` and the file exits 5: the create can never be applied.
    2. After step 1's `decide`, change the line back to `-`, keep `a`, and run `decide` again. Expected: the match of C6, or an abort under R4. A parser reading live staging records a second create decision instead.
  - **Why this needs a human:** the fix changes the stored shape (a member naming the proposed line, or a further offer value), which the brief lists under *Kept from v3* and binds at Plan. The alternative is to record it under *Open questions* and hand it to #199 with R4. Neither case is in the conformance table today.

- **Low; already declared by the spec, no action asked.** `docs/design/specs/review-file/v1.md:823-825`.
  - **Input and who controls it:** two ledger entries under one row whose review fingerprints share their first 12 hex digits. The fingerprint covers the narration, which for an entry Autobook created is statement text a counterparty wrote (0005 §10.2).
  - **What goes wrong:** `review-file` writes two lines with one ID, and the parse aborts under §12. It fails closed, but for the whole file, and every new review of that row repeats it until the ledger changes: a per-row problem that halts the batch (AGENTS.md rubric, *Failure granularity*). Reaching it on purpose needs both entries to be candidates of one row and the attacker to know every hashed field, the user's account names included.
  - **Test:** two synthetic candidates under one row with fingerprints `aaaaaaaaaaaa0…` and `aaaaaaaaaaaa1…`; the file as written exits 5 with every other row left `?`.

## Checked, no finding

- **Echoed text forging structure** (`.oss-scanner/threat_model.md:439`, `:490-492`). The spec adds a second echo path: a candidate line's description is the ledger entry's narration (`v1.md:184`), which is counterparty text for created entries, and it is the one column not compared (`v1.md:226`). The spec's own rules still fail closed on a forged line: an unknown candidate ID aborts (`v1.md:228`, case C4), a repeated ID aborts under §12, and a row without all its candidate lines aborts (`v1.md:230-231`). Escaping is deferred with named owners #32, #194 and #196 (`v1.md:61`), which the reviewer protocol treats as settled. One note for #196: the new comment lines carry safety information (no create, the count of identical entries, the destination account), so echoed text that imitates one can mislead the user, though never the parser.
- **Decisions read from display text.** The parser takes the offer from the review record, never from the comment or the account column (`v1.md:111-113`, `:147`), and the attacker case is tested, not only the friendly one (C60 deletes the comment; C51 and C52 type over the account).
- **Offer going stale between review and parse.** 0005 already re-proposes a row with a new revision when the FX-leg gate's result changes and runs the gate again at `decide` and `apply`, so a create on a row that has since become a no-create row is not accepted through an old review.
- **Money.** `amount_cents` is an integer, `units` a decimal string, and "No amount is ever a float" (`v1.md:345`), with case C76. Read-only amount and currency are compared and abort on a difference (C5, C66), and a candidate is kind `m` only on the amount in the row's currency (C71).
- **Matching and double-booking.** `m` on an indistinguishable line aborts even with distinct identities (C17, C19); a destination-only candidate is never the match (C20); two `m` on one entry in one account and currency abort (C2) while different currencies pass (C55), which matches the per-account-and-currency claim rule (`.oss-scanner/threat_model.md:655-657`). The approved set is what the review showed, never recomputed at `decide` (`v1.md:422`).
- **`u` written by `review-file`.** It never writes `u` on a proposed match's line under `full` (C9), so a pre-written mark cannot turn a typed `a` into a create. A row proposed as an automatic match is never pre-marked `a` (0005 `:3140`), so the create always needs two typed marks.
- **Privacy.** The record stores IDs, fingerprints, dates, amounts and account paths in private staging; no narration is stored, and an abort reports a line number, not the line. Every fixture is synthetic: no IBAN, creditor ID, real counterparty or real bank name; the ULIDs and hashes are patterned.
- **Links.** All 14 reference targets in `v1.md` resolve, including the 11 fragments into 0005 and the two into `AGENTS.md`; there is no `0005…:NNN` line citation.

## Gates

- C4-ci is red only on the two links from `docs/design/README.md:23-24` into `docs/design/specs/`, which the brief names as environmental (the gate worktree leaves the new files untracked). That is not a security matter.
- T2 passed with "no security-relevant path touched". I agree for this patch: the threat model changes when code lands, and its review-file bullet still describes a stub.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm C4-ci goes green with the new files indexed — both frozen attempts failed only on the two untracked link targets, while the independent indexed docs/typos run passed with 176 links in 44 files and zero broken. The behavioral verifier did not run a test (`gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Make the R1 offer table agree with R6 when an FX-held or rule-excluded row also has deferring settlement evidence, and add an overlap case — the renderer can otherwise record `full` where the parser needs a no-create offer to refuse `a` (`docs/design/specs/review-file/v1.md:138`, `docs/design/specs/review-file/v1.md:140`, `docs/design/specs/review-file/v1.md:509`).
- [ ] T5 Judgment — Confirm the merged and closed/rejected prior-art search by each affected path before adopting the draft — the brief records the search, but the one-commit target has no remote or historical refs to corroborate it (`brief.md:105`, `patch.diff:1`, `patch.diff:27`, `patch.diff:53`).
- [ ] Validation — fitness-to-purpose — Decide whether the saved cross-currency amount shape and E3’s retained rejection after a later FX hold give #32 and #194 a contract they can implement consistently — those choices affect both what the reviewer sees and what an unrelated judgment binds to (`docs/design/specs/review-file/v1.md:400`, `docs/design/specs/review-file/v1.md:632`, `docs/design/specs/review-file/v1.md:738`).
- [ ] The gate row C4-ci is red only because the harness applies new files untracked. Clearing it needs a gate re-run with the files tracked, or a human override at sign-off. I confirmed the green in a scratch copy, but that run is not the gate.
- [ ] Nothing in the target tells me whether #186's edits to 0005 are folded in. The brief requires the anchor check to be re-run on the folded tree after #186, and that re-run is still open.
- [ ] **`s`/`x` together with `u` on a `full` row is now undetermined.** `docs/design/specs/review-file/v1.md:461-462` says the row line of a row carrying `u` "may be `?`, or `s` or `x` where R6 allows them". R6 (`:505-547`) only grants `s`/`x` on no-create rows; it says nothing about a `full` row. Read literally, this makes `s`/`x` + `u` on any `full` row an abort. That contradicts 0005 §18.1 (`0005-beancount-ledger.md:3372`, "`s` and `x` keep their meanings … and do not end it"), and it contradicts the implication of R1 `:277-278` and C8 that only the proposed-match line is special. **Concrete case:** take E2, row `6f2e88` (offer `full`, with deferring settlement evidence `6f2e88.e40d6b1f8c357`). Save it with `x` on the row line and `u` on `6f2e88.e40d6b1f8c357`. Under v1 this could be either accepted or exit 5, and no case in the table pins it. The point-1 rewording was aimed only at no-create rows. **Fix:** say "where the row's offer allows them (R5 *Evidence-only rows*, R6)" and add an accept case for `x` + `u` on a `full` settlement-evidence row.
- [ ] **`(split)` in the amount column has no defined line form.** `v1.md:207-208` (settled point 4, third bullet) and C73 (`:741`) put `(split)` in the **amount** column. 0005 §12's row format (`0005-beancount-ledger.md:2597-2604`) only shows `(split)` in the **account** column, after an `amount currency` pair. v1 says it does not define the row format (`:48`), yet it introduces a new amount-column token without an example line. It also does not say what the read-only compare (`:222-226`) checks when the stored `amount_cents`/`currency` are `null` (`:403-405`). The #32 renderer and the #194 parser would each have to invent the layout. For example, is it `(split)  (split)  desc`, and is the currency column empty? That is the divergence this spec exists to prevent (Motivation, `:24-26`). **Fix:** add the C73 line as an inline example and one sentence on how `(split)` is compared on the amount column.
- [ ] **High if built as written (a trade booked twice); design gap, unconfirmed.** `docs/design/specs/review-file/v1.md:258-283` with the record shape at `docs/design/specs/review-file/v1.md:394-398`.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/README.md docs/design/specs/README.md docs/design/specs/review-file/v1.md)
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [ ] **The bundle has no `notes.json`, so I could not check the tracker thread for this child.** The bundle holds only `brief.md` and `sources/` (`issue-32.md`, `issue-33.md`, `0005-beancount-ledger.md`, `AGENTS.md`, `v1-draft-iteration-v3.md`). There is also no `dependency-state.json`. Nothing in the bundle covers #198, #126, #194, #196, #197 or #199. That leaves three brief claims unverified:
- [ ] **Criterion (6) is close to vacuous for the one file that matters, because of the harness gap.** The brief treats the gap as "a red that names only links to `docs/design/specs/`" (`brief.md:26`). The checker's scan is narrower than that: `docs_links.py:306` scans only `md_files = sorted(p for p in tracked if p.endswith(".md"))`, the files `git ls-files` returns (`:291`). An untracked `docs/design/specs/review-file/v1.md` is never scanned. So none of its roughly 18 outgoing relative links, such as `[s181]`, `[ag-hard]` and `[identity]`, gets checked, and a broken one stays green. Criterion (6), "Every relative link resolves", therefore cannot be verified by the gate for `v1.md` until `--intent-to-add` lands. The brief should either require a manual run against a tree where the file is staged, or state that (6) is unverified for `v1.md` rather than environmental.
- [ ] **Criterion (8) is not falsifiable as written: no gate checks anchors.** `docs_links.py:40` lists as a known gap: "`#fragment` anchors are not checked against headings". A grep can show that no line number is cited. It cannot show that the cited anchors exist. v3's anchors are hand-derived slugs, for example `#181-s1-the-cash-side-v1` for `#### 18.1 S1: the cash side (v1)` at `0005-beancount-ledger.md:2911`, and `#82-match_existing` for ``#### 8.2 `match_existing` ``. #186 changes 0005 in the same wave, so a heading rename there would break them silently. The criterion should name a check that compares each fragment with 0005's headings at the merge base, or say that only "no line numbers" is gated.
- [ ] **Settled point 1 contradicts v3's E3 fixture, which the brief tells Do to keep.** Point 1 says that on a no-create row outside a multi-currency source, "`s` or `x` aborts" (`brief.md:91`). 0005 supports that: `0005:137-139` allows "`m`, `s` or `x`" only "on a multi-currency source". But E3's row `3e4f5a` is "an FX-held row the user rejected with `x` in an earlier review" (`v1-draft-iteration-v3.md:679-682`, case C40). It sits on a single-currency path (an FX leg into `Aktiva:Bank:Pfundkonto`). Under point 1 that earlier `x` would have exited 5, so the fixture assumes a state the spec forbids. The brief needs to say how that row got rejected (for example `resolve --reject`, or a disposition change after the `x`), or tell Do to rewrite E3/C40–C43.
- [ ] **"Keep v3, do not rewrite it" conflicts with settled points 1–4, which change normative text the brief does not list.**
- [ ] **No settled point covers settlement-evidence lines in another currency in `reviews.baselines`.** Point 4 shows such an entry "in GBP" on a EUR row. R3's `lines[].amount_cents`/`currency` are defined as the searched account and currency, and R5's `unrelated` multiset binds to what was shown. The brief does not say whether `lines` records the displayed currency or the searched one, or how `(split)` with several non-row currencies is stored. The only case it requires is "shown in GBP … `m` → exit 5", which leaves the stored shape untested. That gap leaves R3 not "settled implementably", which is the sign-off bar at `brief.md:28`.
- [ ] **The brief tells Do to cite a stub tree that AGENTS.md marks as GnuCash-era.** v3 keeps `[identity]: ../../../../src/autobook/book/identity.py` (`v3:898`) as the evidence that the content hash and the review fingerprint "are one value" (`v3:165-170`). `AGENTS.md:15-19` says "the stubs under `src/autobook/book/` … date from the GnuCash design … Do not extend those." The file exists (`src/autobook/book/identity.py:1` documents the content hash as both identity and fingerprint), so the link resolves. But a normative spec that rests R1's ID rule on code flagged for removal will break when the code moves. The brief should either keep this as an Open question (v3's OQ 2 already partly does) or drop the code link.
- [ ] **One part of criterion (2) cannot be met cleanly.** It requires that `docs/design/README.md` "keeps the note that the ledger entry format is specified with the writer". The current paragraph (`docs/design/README.md:23-28`) says "That format gets the **first** specification when the ledger writer is built" and calls the rule-pack format "the second candidate". Both ordinal claims become false, so the paragraph must be reworded, and a grep cannot pass or fail the result. Separately, ADR-0004 still says "autobook has none yet" (`adr/0004-proposal-and-spec-process.md:51`), and the brief bars edits to 0004 (`brief.md:52`). That stale sentence should be accepted explicitly rather than surface as a reviewer finding.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm C4-ci goes green with the new files indexed — both frozen attempts failed only on the two untracked link targets, while the independent indexed docs/typos run passed with 176 links in 44 files and zero broken. The behavioral verifier did not run a test (`gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Make the R1 offer table agree with R6 when an FX-held or rule-excluded row also has deferring settlement evidence, and add an overlap case — the renderer can otherwise record `full` where the parser needs a no-create offer to refuse `a` (`docs/design/specs/review-file/v1.md:138`, `docs/design/specs/review-file/v1.md:140`, `docs/design/specs/review-file/v1.md:509`).; **`s`/`x` together with `u` on a `full` row is now undetermined.** `docs/design/specs/review-file/v1.md:461-462` says the row line of a row carrying `u` "may be `?`, or `s` or `x` where R6 allows them". R6 (`:505-547`) only grants `s`/`x` on no-create rows; it says nothing about a `full` row. Read literally, this makes `s`/`x` + `u` on any `full` row an abort. That contradicts 0005 §18.1 (`0005-beancount-ledger.md:3372`, "`s` and `x` keep their meanings … and do not end it"), and it contradicts the implication of R1 `:277-278` and C8 that only the proposed-match line is special. **Concrete case:** take E2, row `6f2e88` (offer `full`, with deferring settlement evidence `6f2e88.e40d6b1f8c357`). Save it with `x` on the row line and `u` on `6f2e88.e40d6b1f8c357`. Under v1 this could be either accepted or exit 5, and no case in the table pins it. The point-1 rewording was aimed only at no-create rows. **Fix:** say "where the row's offer allows them (R5 *Evidence-only rows*, R6)" and add an accept case for `x` + `u` on a `full` settlement-evidence row.; **`(split)` in the amount column has no defined line form.** `v1.md:207-208` (settled point 4, third bullet) and C73 (`:741`) put `(split)` in the **amount** column. 0005 §12's row format (`0005-beancount-ledger.md:2597-2604`) only shows `(split)` in the **account** column, after an `amount currency` pair. v1 says it does not define the row format (`:48`), yet it introduces a new amount-column token without an example line. It also does not say what the read-only compare (`:222-226`) checks when the stored `amount_cents`/`currency` are `null` (`:403-405`). The #32 renderer and the #194 parser would each have to invent the layout. For example, is it `(split) (split) desc`, and is the currency column empty? That is the divergence this spec exists to prevent (Motivation, `:24-26`). **Fix:** add the C73 line as an inline example and one sentence on how `(split)` is compared on the amount column.; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
