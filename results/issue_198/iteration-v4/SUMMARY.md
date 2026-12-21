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

Review #198 adds Autobook's first draft review-file contract so the renderer and parser agree on candidate lines, approval baselines, and unrelated evidence.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the recorded path-based prior-art check and required v3 carry-forward are still sound — the brief records merged and rejected work, but the supplied target has one synthetic commit and the v3 source is not in the bundle (`brief.md:67`, `brief.md:105`). |
| C2 Reproduction (red pre-fix) | N/A | This is a new spec, not a runtime fix. The stash rerun confirmed the file was absent and the design index said “no specification yet.” Restoring the patch satisfied both presence checks (`brief.md:52`, `docs/design/README.md:23`). |
| C3 Change | PASS | The patch stays within the draft and its two indexes, preserves the ledger-writer milestone, and leaves replacement and unverified decisions to #199 (`docs/design/README.md:17`, `docs/design/README.md:23`, `docs/design/specs/README.md:20`, `docs/design/specs/review-file/v1.md:575`, `docs/design/specs/review-file/v1.md:648`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Record acceptance of the known C4-ci index gap and confirm the anchors on the #186 fold — both frozen attempts failed only on unindexed links, while indexed docs and spelling passed independently with 176 links in 44 files and zero broken. The behavioral verifier ran no test (`gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`, `brief.md:38`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the edited-destination rule compare the searches affected by the edit, not just which accounts are named — swapping E2’s two destination accounts preserves the account set but removes both exact hits, so the draft can carry forward an approval over the wrong candidates (`docs/design/specs/review-file/v1.md:547`, `docs/design/specs/review-file/v1.md:811`, `docs/design/proposals/draft/0005-beancount-ledger.md:1775`, `docs/design/proposals/draft/0005-beancount-ledger.md:3355`). |
| T1 Structure | PASS | The draft follows the template and provides requirements, worked examples, an R-numbered conformance matrix, and open questions for the downstream owners (`docs/design/templates/spec.md:27`, `docs/design/specs/review-file/v1.md:124`, `docs/design/specs/review-file/v1.md:702`, `docs/design/specs/review-file/v1.md:966`). |
| T2 Shape | PASS | The draft metadata and JSON example validate, the examples are visibly synthetic, and the financial record distinguishes exact amounts, decimal units, and empty versus absent baselines (`docs/design/specs/review-file/v1.md:3`, `docs/design/specs/review-file/v1.md:441`, `docs/design/specs/review-file/v1.md:503`, `docs/design/specs/review-file/v1.md:561`, `docs/design/specs/review-file/v1.md:707`). |
| T3 Runtime | N/A | No executable, test, test-environment, or dependency changes. The collection gate explicitly skipped work rather than collecting tests (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check by design, and the substantive audit re-runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Specify and test what happens to a saved unrelated judgement when a row's offer stops allowing `u` — as written, the renderer can replay a covered mark that the parser refuses, aborting even the file’s other decisions (`docs/design/specs/review-file/v1.md:590`, `docs/design/specs/review-file/v1.md:598`, `docs/design/specs/review-file/v1.md:631`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the review contract is sufficient for #32 and #194, especially whether E3’s rejected row can later become FX-held while staying rejected and whether the shown-currency/split storage is the intended agreement — both affect what the parser can safely preserve from the renderer (`docs/design/specs/review-file/v1.md:503`, `docs/design/specs/review-file/v1.md:829`, `brief.md:128`, `brief.md:143`). |

Evidence and conformance counterexamples

- **C4.** On the supplied disposable target, the spec-presence check went red before the patch and green after it. The base link scanner passed with 157 links in 42 Markdown files. The restored patch without indexing reproduced the two frozen broken links because the scanner both enumerates and resolves from `git ls-files`. With intent-to-add, `nox -s docs typos` passed. A local full-gate run repeated that docs/spelling green but could not install Ruff, mypy, pytest in its virtual environment, or Hatchling. The frozen runs did execute those unchanged gate surfaces, including 1,969 passing tests on each attempt. The threat-model gate found no relevant path. An independent heading-slug check resolved all 11 proposal and two AGENTS fragments on the supplied tree and rejected a mangled fragment. The snapshot does not independently establish the #186 fold. The index and patch state were restored (`.github/docs-check/docs_links.py:291`, `.github/docs-check/docs_links.py:306`, `gate-logs/C4-ci.log:99`, `gate-logs/C4-ci.log:228`, `gate-logs/T2-threat-model.log:10`, `docs/design/specs/review-file/v1.md:1085`).
- **C5.** Save E2 row `e7f8a9` with `a` and exchange the account names on its +60 EUR and +40 EUR destination postings, leaving amounts and candidate lines untouched. Recomputing the exact destination predicates from the fixture gives two hits before the swap and zero after it, with identical searched account/currency keys. The proposal requires the edit to survive with the row queued and no approval carried forward. The present C91 only changes the set of account names, so it cannot detect this mismatch (`docs/design/specs/review-file/v1.md:811`, `docs/design/specs/review-file/v1.md:960`, `docs/design/proposals/draft/0005-beancount-ledger.md:3355`).
- **T5.** Use an E5-style rule-excluded row on a single-currency, non-settlement source with two distinct ordinary exact candidates. Save `?` and mark one candidate `u`. Correct the deciding rule without changing the memo or either entry, so the next review shows an ordinary ambiguous row with `no_chosen_match`. If the judgement is still in force, R5 requires the renderer to emit `u` and the parser to refuse it. Define whether that judgement remains stored without being rendered or expires, and require the fresh unedited review to parse without reviving an illegal mark (`docs/design/proposals/draft/0005-beancount-ledger.md:1273`, `docs/design/specs/review-file/v1.md:112`, `docs/design/specs/review-file/v1.md:598`, `docs/design/specs/review-file/v1.md:631`).
- **Prior art and settled deferrals.** The brief records the check by affected path and names its merged and rejected work. Local history confirms that the two added spec paths are absent from the pre-fix snapshot, but has no remote or closed-work history to corroborate that inventory. The same-file automatic-trade-match re-read is explicitly assigned to #199 and is not a new finding (`brief.md:105`, `docs/design/specs/review-file/v1.md:1072`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 198, review-file spec v1 (iteration 4)

Scope: `patch.diff` against the target at `$PDCA_TARGET`. This is a docs-only patch, so there is no red→green to re-run (`gate-logs/C4-verify.log:10`, UNVERIFIABLE 77). I attacked the spec text, its examples and the gate evidence.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **The new `no_chosen_match` boundary rests on "a §7 FX confirmation", which the spec never defines, and no case covers its `full` branch.** `docs/design/specs/review-file/v1.md:108-113` and `:146` give `full` ("else `full`") to a §7 FX confirmation the gate does not hold back. Every other row gets `no_chosen_match`, which aborts `m` (`:295-298`, C88). 0005 §7 makes a row an FX confirmation when **any candidate moves more than one currency**, even if the gate passes the row (`0005-beancount-ledger.md#7-correlation`, "so is any candidate with movements in more than one currency … never matched automatically … the user confirms it with `m`"; §8.2 lists it among the chosen-match classes). v1 never says that this is what makes a row an FX confirmation. All of its FX-confirmation examples sit on a multi-currency source (E1 `8c01d2`/`e93f05`) or are gate-held (E5 `2c3d4e`), and those rows qualify for their offer through a different class. **Concrete failing case:** a row on `Aktiva:Bank:Girokonto` (single-currency, not a settlement account, not held by the gate), −80,00 EUR. Its sole exact candidate is a hand-booked entry: −80,00 EUR on Girokonto and +68,40 GBP on `Aktiva:Bank:Pfundkonto`. 0005 requires offer `full` and `m` → chosen match. A #32 renderer that reads v1 as written can record `no_chosen_match`, and every case still passes. The user's `m` then exits 5 and only `a` remains, which creates a second copy of the conversion the user already booked. **Fix:** in *Conventions* item 4, say what makes a row a §7 FX confirmation (any candidate with movements in more than one currency, or a gate-held row that resolves against an existing entry). Add a case with the row above: offer `full`, and `m` is recorded with `match_source` `chosen`.
- NEEDS-HUMAN [impl] — **E3's `3e4f5a` backstory now names an offer the new taxonomy rarely gives.** `v1.md:829-831` says the row was rejected "while it was shown with the offer `full`, before the FX-leg gate held it back". This round added `no_chosen_match` (`:112-113`), so `full` is now limited to trade-screen, FX-confirmation and multi-currency-source rows. E3 never names `3e4f5a`'s source account (only `77b3c5`'s, `:826-828`). On a single-currency, non-settlement source like E3's other rows, the earlier offer would have been `no_chosen_match` (which also allows `x`), not `full`. So the history the human is asked to confirm at sign-off (brief, point 1) can't be checked as written. **Fix:** name `3e4f5a`'s source account so that `full` holds, for example a settlement account. The file lines and C40–C43 stay unchanged. The other option is "with an offer that allowed `x`", but that departs from the brief's wording and needs the human's assent.
- NEEDS-HUMAN [impl] — **R3's typed-over rule says "the file is not refused", with no scope. R6 aborts the same input.** `v1.md:547-556` says that for `a` with a typed-over destination that changes candidates, `decide` leaves `approved` `null` and "The file is not refused". `v1.md:658-660` says to abort on `a` under a no-create offer "whatever the account column says, typed over or not". C51 (`:920`, `2c3d4e`: Pfundkonto → `Ausgaben:Freizeit`, a destination whose search the review ran) and C52 (`:921`) fall under both rules. The cases pin exit 5, so the table resolves the conflict, but the prose reads both ways. **Fix:** scope R3's paragraph to rows whose offer allows `a` (`full`, `no_chosen_match`).
- NEEDS-HUMAN [human] — **Criterion (6) for `v1.md` is still the accepted harness gap.** C4-ci is red only on `docs/design/README.md:23-24` → `specs/README.md` and `specs/review-file/v1.md` (`gate-logs/C4-ci.log:125-127`, `:254-256`). All other sessions pass (`:130-137`). In a scratch copy with the patch staged (`git add -N docs/design/specs`), `docs_links.py` reports "176 relative links in 44 Markdown files, 0 broken" (that is 42 + 2, so `v1.md` and the index are scanned), and `lint_docs.py` is OK. The gate's green is therefore environmental, not a defect. The anchor check also needs a human: I recomputed GitHub slugs for v1's 11 fragments (`v1.md:1085-1095`) and all resolve on this tree. Criterion (8) still requires a re-run on the tree folded with #186, which I could not do.

## Attempted and could not refute

- **Example consistency (iteration-2/3 findings).** I recomputed every ±5-day window in E2 (`v1.md:794-820`): `6f2e88` (07-30), `b1c2d3` (08-12), `c5d6e7` (08-20) and `e7f8a9` (09-10). No row's exact, destination or settlement screen reaches another row's entry, including the settlement one-hop rule. E5 (`:867-880`) and E1's third file (`:752-757`) are consistent too.
- **The five iteration-3 sign-off items:**
  - C88 (`:957`) gives the negative case;
  - C89/C90 (`:958-959`) cover two destination legs;
  - C91 (`:960`) cites §18.1 *One decision per row*, and that text matches `0005-beancount-ledger.md` (*One decision per row*);
  - C92/C93 (`:961-962`) cover the hidden occurrence with its positive control;
  - C94/C95 (`:963-964`) cover duplicate IDs;
  - the Open-questions entry for the proposed automatic trade match (`:1072-1083`) and its R1 pointer (`:323-327`) are present and cite anchors only.
- **Brief criteria (1), (2), (5), (7) and (8)-grep:**
  - front matter and banner: `:1-16`;
  - `docs/design/README.md:23-31` no longer says "no specification yet", links the index, keeps "specified when the ledger writer is built" and drops both ordinals;
  - the Scope owner row names #32/#194/#196 with no chapter-5 link (`:61`);
  - no `0005…:NNN` citation;
  - no real IBAN or bank name.
- Every settled point (1–4) and every *Kept from v3* item has at least one case in the table.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — review-file-spec-candidates (#126 / issue_198)

**Attacker-reachable inputs this diff touches:** none in code. The patch only changes documentation (`docs/design/README.md`, `docs/design/specs/README.md`, new `docs/design/specs/review-file/v1.md`). No runtime path changes. The new spec does set *normative* rules for surface 5 of the threat model ("the review file as handed back", `.oss-scanner/threat_model.md:490-492`), and it echoes counterparty text (surface 1, via ledger narrations). So I reviewed the spec as a contract for the future parser and renderer.

## What I checked (no finding)

- **Memo or narration forging a row** (threat model `:439`, `:490-492`). The candidate line's description column is the entry's narration (`docs/design/specs/review-file/v1.md:213`), which can carry bank memo text. The spec does not define escaping. It lists that work explicitly as owned by #32, #194 and #196 (`v1.md:61`), and records the consequence as a settled decision: the description is not compared because escaping is undefined (`v1.md:982`). Under the rubric's reviewer protocol this is a tracked deferral, so I do not raise it. The structural defences the spec *does* define all key on IDs and on fields compared against the review record, not on how the text looks:
  - abort on an unknown candidate ID for the row (`v1.md:268`);
  - abort on a mark other than `-`, `m` or `u`;
  - abort on a row line missing candidate or posting lines (`v1.md:270-271`);
  - abort on duplicate candidate or posting IDs (C94/C95, `v1.md:963-964`);
  - read-only ID, date, amount, currency and account columns compared against the record (`v1.md:261-266`).

  These match the threat model's requirement that structure comes from the parser.
- **Double-booking / match safety.** `m` is allowed only on kind-`m` lines and under offers that permit it. It aborts under `no_chosen_match`, where the spec cites "Ambiguous or absent → queue. Never guess" (C88). It aborts when two `m` claim one entry in the same account and currency. `decide` re-checks the chosen-match conditions under the writer lock (`v1.md:278-306`). Candidates are searched in the row's source account **and currency** (`v1.md:189-191`, `:216-222`), so the spec has no amount-without-currency match.
- **Approval binding / a create without approval.** The create over an automatic trade match needs `a` plus exactly one `u` on the proposed line. Any other `u` aborts, `review-file` never pre-writes `u` there, and so "a `u` the user sees on that line is always one the user typed" (`v1.md:315-346`). This closes the obvious pre-marked-create route. R5 `u` never changes status, claim or `matched_entry` (`v1.md:616-619`), and a rejected row can never become a match (C41, C69).
- **Money.** Amounts are shown as the net movement per account and currency. The multi-currency case uses `(split)` with every posting listed, and a `null` amount versus a shown amount aborts (C81, `v1.md:249-254`). The spec introduces no float or rounding.
- **Privacy.** The spec adds no model, log or remote-backend crossing. Candidate lines show narrations of the user's own ledger entries in the user's local review file, which is already covered by the privacy and permission check it references (`v1.md:56`). Its examples use synthetic memos (`MUSTER ENTGELT`, `UEBERTRAG`) and synthetic account names. I saw no real IBAN, memo or correspondent.
- **Test coverage.** As a spec, its conformance table includes the abuse cases for this surface: unknown, duplicate or missing lines, `m` on the wrong kind or offer, stray `u` with `a`, and `(split)` mismatch. It does not cover only the friendly path.

## Findings

None. This is a docs-only patch. It neither weakens a threat-model property nor reaches past a known gap. The one security-relevant omission (escaping of echoed text) is explicitly deferred to #32, #194 and #196.

(The failing `C4-ci` gate is the `docs` nox session. It is a docs build or lint failure, not a security matter, so it is outside this lens.)

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the recorded path-based prior-art check and required v3 carry-forward are still sound — the brief records merged and rejected work, but the supplied target has one synthetic commit and the v3 source is not in the bundle (`brief.md:67`, `brief.md:105`).
- [ ] C4 Verification (red→green) — Record acceptance of the known C4-ci index gap and confirm the anchors on the #186 fold — both frozen attempts failed only on unindexed links, while indexed docs and spelling passed independently with 176 links in 44 files and zero broken. The behavioral verifier ran no test (`gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`, `brief.md:38`).
- [ ] C5 Causal adequacy — Make the edited-destination rule compare the searches affected by the edit, not just which accounts are named — swapping E2’s two destination accounts preserves the account set but removes both exact hits, so the draft can carry forward an approval over the wrong candidates (`docs/design/specs/review-file/v1.md:547`, `docs/design/specs/review-file/v1.md:811`, `docs/design/proposals/draft/0005-beancount-ledger.md:1775`, `docs/design/proposals/draft/0005-beancount-ledger.md:3355`).
- [ ] T5 Judgment — Specify and test what happens to a saved unrelated judgement when a row's offer stops allowing `u` — as written, the renderer can replay a covered mark that the parser refuses, aborting even the file’s other decisions (`docs/design/specs/review-file/v1.md:590`, `docs/design/specs/review-file/v1.md:598`, `docs/design/specs/review-file/v1.md:631`).
- [ ] Validation — fitness-to-purpose — Confirm the review contract is sufficient for #32 and #194, especially whether E3’s rejected row can later become FX-held while staying rejected and whether the shown-currency/split storage is the intended agreement — both affect what the parser can safely preserve from the renderer (`docs/design/specs/review-file/v1.md:503`, `docs/design/specs/review-file/v1.md:829`, `brief.md:128`, `brief.md:143`).
- [ ] **The new `no_chosen_match` boundary rests on "a §7 FX confirmation", which the spec never defines, and no case covers its `full` branch.** `docs/design/specs/review-file/v1.md:108-113` and `:146` give `full` ("else `full`") to a §7 FX confirmation the gate does not hold back. Every other row gets `no_chosen_match`, which aborts `m` (`:295-298`, C88). 0005 §7 makes a row an FX confirmation when **any candidate moves more than one currency**, even if the gate passes the row (`0005-beancount-ledger.md#7-correlation`, "so is any candidate with movements in more than one currency … never matched automatically … the user confirms it with `m`"; §8.2 lists it among the chosen-match classes). v1 never says that this is what makes a row an FX confirmation. All of its FX-confirmation examples sit on a multi-currency source (E1 `8c01d2`/`e93f05`) or are gate-held (E5 `2c3d4e`), and those rows qualify for their offer through a different class. **Concrete failing case:** a row on `Aktiva:Bank:Girokonto` (single-currency, not a settlement account, not held by the gate), −80,00 EUR. Its sole exact candidate is a hand-booked entry: −80,00 EUR on Girokonto and +68,40 GBP on `Aktiva:Bank:Pfundkonto`. 0005 requires offer `full` and `m` → chosen match. A #32 renderer that reads v1 as written can record `no_chosen_match`, and every case still passes. The user's `m` then exits 5 and only `a` remains, which creates a second copy of the conversion the user already booked. **Fix:** in *Conventions* item 4, say what makes a row a §7 FX confirmation (any candidate with movements in more than one currency, or a gate-held row that resolves against an existing entry). Add a case with the row above: offer `full`, and `m` is recorded with `match_source` `chosen`.
- [ ] **E3's `3e4f5a` backstory now names an offer the new taxonomy rarely gives.** `v1.md:829-831` says the row was rejected "while it was shown with the offer `full`, before the FX-leg gate held it back". This round added `no_chosen_match` (`:112-113`), so `full` is now limited to trade-screen, FX-confirmation and multi-currency-source rows. E3 never names `3e4f5a`'s source account (only `77b3c5`'s, `:826-828`). On a single-currency, non-settlement source like E3's other rows, the earlier offer would have been `no_chosen_match` (which also allows `x`), not `full`. So the history the human is asked to confirm at sign-off (brief, point 1) can't be checked as written. **Fix:** name `3e4f5a`'s source account so that `full` holds, for example a settlement account. The file lines and C40–C43 stay unchanged. The other option is "with an offer that allowed `x`", but that departs from the brief's wording and needs the human's assent.
- [ ] **R3's typed-over rule says "the file is not refused", with no scope. R6 aborts the same input.** `v1.md:547-556` says that for `a` with a typed-over destination that changes candidates, `decide` leaves `approved` `null` and "The file is not refused". `v1.md:658-660` says to abort on `a` under a no-create offer "whatever the account column says, typed over or not". C51 (`:920`, `2c3d4e`: Pfundkonto → `Ausgaben:Freizeit`, a destination whose search the review ran) and C52 (`:921`) fall under both rules. The cases pin exit 5, so the table resolves the conflict, but the prose reads both ways. **Fix:** scope R3's paragraph to rows whose offer allows `a` (`full`, `no_chosen_match`).
- [ ] **Criterion (6) for `v1.md` is still the accepted harness gap.** C4-ci is red only on `docs/design/README.md:23-24` → `specs/README.md` and `specs/review-file/v1.md` (`gate-logs/C4-ci.log:125-127`, `:254-256`). All other sessions pass (`:130-137`). In a scratch copy with the patch staged (`git add -N docs/design/specs`), `docs_links.py` reports "176 relative links in 44 Markdown files, 0 broken" (that is 42 + 2, so `v1.md` and the index are scanned), and `lint_docs.py` is OK. The gate's green is therefore environmental, not a defect. The anchor check also needs a human: I recomputed GitHub slugs for v1's 11 fragments (`v1.md:1085-1095`) and all resolve on this tree. Criterion (8) still requires a re-run on the tree folded with #186, which I could not do.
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
- [ ] size backstop — this slice is behaving oversized: 3 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] **High if built as written (a trade booked twice); design gap, unconfirmed.** `docs/design/specs/review-file/v1.md:258-283` with the record shape at `docs/design/specs/review-file/v1.md:394-398`.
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
- Iteration delta (if iterating): Fix the five spec findings from round 4; keep everything else as built (earlier rounds' fixes hold). Human chose iterate-do over the size-backstop's iterate-plan. - C5 / R3 edited destination: compare the searches the edit affects (account+currency exact-hit predicates), not just the set of named accounts. Swapping E2 row e7f8a9's +60/+40 EUR destination accounts must queue the row with no approval carried forward; add a case. - T5 / R5 unrelated judgement: specify what happens to a saved `u` when the row's offer stops allowing `u` (e.g. rule fix turns an E5-style row into ordinary no_chosen_match): stored-but-not-rendered or expired. A fresh unedited review must parse; add a case. - Define "§7 FX confirmation" in Conventions item 4: any candidate with movements in more than one currency, or a gate-held row resolving against an existing entry. Add a case: single-currency Girokonto row −80,00 EUR whose sole candidate is −80,00 EUR Girokonto / +68,40 GBP Pfundkonto → offer `full`, `m` recorded with match_source `chosen`. - E3 row 3e4f5a backstory: name its source account so that offer `full` actually holds (e.g. a settlement account); file lines and C40–C43 unchanged. - R3 typed-over "the file is not refused": scope it to rows whose offer allows `a` (full, no_chosen_match), so it no longer reads against R6's no-create abort (C51/C52).
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
