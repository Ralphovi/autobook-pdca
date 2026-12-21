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
    - it drops the ordinals the new spec makes false: "gets the first specification" and "the second candidate".

    v5 already meets (2) and the README edit stays as built. ADR-0004 still says "autobook has none yet" (`adr/0004-proposal-and-spec-process.md:51`). This patch makes no edit to 0004, so that stale sentence is **accepted**. A reviewer finding on it is not a defect of this patch.
  - **(3)** Requirements has six numbered subsections, R1–R6. R1, R2, R3, R5 and R6's FX-held / no-create / multi-currency part are normative. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
    - R4 is a headed subsection that says only "specified in the next revision (#199)" and holds no normative text.
    - R6 has an `unverified` sub-part with the same placeholder.
  - **(4)** Conformance gives E1–E3 and E5 inline as synthetic example files, then a case table that maps every case to an R-number. The table includes **every** case named under *Design → Settled at re-plan* and *Design → Settled points*, and every A-side item under *Design → Kept*. A case named there and missing from the table fails this criterion. v5's cases C1–C102 stay; new cases take the next free numbers.
  - **(5)** Scope lists all six topics. It names each part of the file the spec does not define, with that part's owner. No Requirements subsection restates the row format, split lines, statuses in general, the header or the stale-review refusal. The framing / encoding / row-ID-form / escaping row names **#32, #194 and #196** and does **not** link architecture chapter 5.
  - **(6)** `nox -s gate` passes, including `nox -s docs` (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`). Every relative link resolves. Links stay links: no relative link is turned into inline code to get past the checker.
    - **While the harness gap is open, the gate never scans `v1.md`'s own links.** `docs_links.py` scans only tracked `.md` files (`eb0a431:.github/docs-check/docs_links.py:291`, `:306`), so an untracked `v1.md` is never checked (see *Falsifiability*).
    - Do runs `docs_links.py` in its own scratch checkout, with the patch applied and the new files staged (`git apply`, then `git add -N docs/design/specs`). Do pastes the output into `build-notes.md`. It must list `v1.md` among the files checked and report zero broken links.
    - At Check, (6) for `v1.md` is a §6 NEEDS-HUMAN item unless C4-ci ran with the files tracked.
  - **(7)** Every fixture is visibly synthetic (`MUSTERMARKT`, `ZETA MARKT`, `Ausgaben:Lebensmittel`, …). No real memo, IBAN, creditor ID, counterparty, employer or bank name appears.
  - **(8)** The spec cites proposal 0005 by **section anchor only**, never by line number. Two checks:
    - **Grep-checked:** no `0005…:NNN` line citation appears.
    - **Anchor check:** `python3 -I /home/eddie/development/autobook/autobook-pdca/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <0005>` exits 0. Run it from the root of Do's patched target checkout; the script is an absolute path into the autobook-pdca bundle, never into the target. It computes GitHub heading slugs. It runs **twice**, with `<0005>` taken from each base: `git show eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md` (the folded base, with #186) and `git show 67232fc:…` (`main`, without #186), each written to a scratch file. Both runs must exit 0, so the anchors hold whether or not #186's 0005 edit lands first. On v5's `v1.md` both report "11 fragments, 0 unresolved" (re-run against both at this Plan). Do pastes both outputs into build-notes.
  - **(9)** Each point under *Design → Settled at re-plan* (A–E) holds in the spec text as that point states it, with its named cases in the table.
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

Review #198’s draft review-file contract for candidate lines, approved candidate sets, unrelated decisions and FX offers, with replacement and unverified decisions reserved for #199.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The renderer and parser have a shared draft contract for the six planned topics, with framing assigned to #32/#194/#196 and R4 and unverified decisions reserved for #199 (`docs/design/specs/review-file/v1.md:3`, `:30`, `:61`, `:637`, `:747`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the missing contract: there was no v1 spec and the design index still said there was none. This is a documentation gap, not an executable regression (`docs/design/README.md:23`, `gate-logs/C4-verify.log:10`). |
| C3 Change | NEEDS-HUMAN | Confirm the iteration-7 byte-for-byte carry-forward outside the three authorized edits and optional C107 note. All requested edits are present in the three allowed docs, but the prior patch is absent from this review bundle, so unchanged text cannot be certified (`docs/design/specs/review-file/v1.md:875`, `:1141`, `:1146`–`:1149`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the full gate on the tracked PR tree and repeat the fragment check on main. The spec probe went red→green, tracked docs passed, and all 11 fragments resolved on the folded base. This sandbox could not install the full gate’s dependencies and does not have `67232fc`. The frozen CI red is the reproduced untracked-file gap, not a patch defect (`gate-logs/C4-ci.log:253`–`:267`, `docs/design/specs/review-file/v1.md:1313`–`:1323`). |
| C5 Causal adequacy | PASS | The draft resolves the contract mismatch at the point of decision: an FX candidate does not grant `m` to an ordinary neighbor, and saving an uneditable judgement line does not erase its coverage. Neither rule depends on a runtime capability guard (`docs/design/specs/review-file/v1.md:108`–`:140`, `:705`–`:717`, `:1137`–`:1143`). |
| T1 Structure | PASS | Both indexes make the draft discoverable, and its normative sections and mapped cases give #32 and #194 concrete acceptance criteria without moving ownership of framing or writer behavior (`docs/design/README.md:23`, `docs/design/specs/README.md:20`, `docs/design/specs/review-file/v1.md:44`–`:66`, `:801`–`:811`). |
| T2 Shape | PASS | The parser can distinguish a candidate-only FX offer from a row-wide offer using stored evidence, with the same boolean field on every line and exact amounts rather than floats. The patch changes no runtime security surface (`docs/design/specs/review-file/v1.md:532`–`:560`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | No executable, dependency, test module or test environment changed. The collection gate reported that there was nothing to check, not that it ran pytest (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The substantive T4 audit is required at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | C113–C115 distinguish same-currency candidate FX from row-wide FX by the saved match outcome, E2 supplies the deciding-rule premise, and C112 checks that clearing the prefilled mark removes coverage from both records (`docs/design/specs/review-file/v1.md:875`–`:889`, `:1146`–`:1149`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the draft gives #32 and #194 a usable shared contract once #199 supplies the deferred rules. The conformance cases specify those interfaces, but this patch does not implement or exercise a renderer-to-parser round trip (`docs/design/specs/review-file/v1.md:801`–`:811`, `:1137`–`:1149`, `:1300`–`:1311`). |

Verification detail. The untracked scan reproduced exactly the two broken index links in the frozen log. With both new files tracked in a scratch copy of the supplied base, `nox -s docs` passed, with 176 relative links across 44 Markdown files, zero broken, and 14 links scanned in v1 itself. The frozen runs passed formatting, lint, types, 1,969 tests, licences and spelling. The local full-gate rerun passed spelling and docs but pip could not obtain the tools and build dependencies for the other sessions. C4-verify exited 77 because the patch ships no behavioral test (`.github/docs-check/docs_links.py:288`–`:328`, `gate-logs/C4-ci.log:228`–`:267`, `gate-logs/C4-verify.log:7`–`:10`).

Prior art. The Plan record documents a path-based history and PR check for the spec directory and design index, including merged work and rejected drafts, and the carry-forward records that the human accepted it. The supplied target has only the synthetic folded-base commit and no prior spec files, so it corroborates their absence but cannot independently replay upstream history or closed PRs (`brief.md:95`, `:201`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #198 (review-file spec, iteration 8)

Scope I attacked: the patch as it stands plus the three fixes the iteration-7 sign-off asked for (new cases for a same-currency candidate the gate holds back and for `m` on C107; the E2 `c5d6e7` deciding-rule clause; the C112 outcome). The patch is docs only, so there is no red→green to re-run. C4-verify's UNVERIFIABLE (`gate-logs/C4-verify.log:10`) is expected under the brief's *Falsifiability*. Instead, I re-ran the deterministic checks the brief names and tried to break the new cases against the spec text and 0005 §7.

- **C4-ci red is the known harness gap, not a defect. I could not refute the docs gate.** The frozen log fails only on `docs/design/README.md:23` and `:24` (links into the untracked `docs/design/specs/`; `gate-logs/C4-ci.log:254-256`). Every other session passed, `typos` included (`:259-267`). I applied `patch.diff` to a scratch clone of `$PDCA_TARGET` and ran `git add -N docs/design/specs`. Then `python3 -I .github/docs-check/docs_links.py` reported `176 relative links in 44 Markdown files, 0 broken` (exit 0), and `lint_docs: OK`. `v1.md`'s own links (`docs/design/specs/review-file/v1.md:1313-1333`) all resolve, and none of them is inline code.
- **I could not refute criterion (8) against `eb0a431`. The `67232fc` half is unchecked here.** I computed GitHub slugs for every heading of `docs/design/proposals/draft/0005-beancount-ledger.md` in the target. All 11 fragments the spec uses resolve (`v1.md:1313-1323`), and no `0005…:NNN` line citation appears. The target clone has a single commit, so `67232fc`'s 0005 is not available to me.
  - NEEDS-HUMAN [human] — I could not run the anchor check against `main`'s 0005 (`67232fc` is not in `$PDCA_TARGET`). That half of criterion (8) depends on Do's pasted output in build-notes, which I do not have. My verdict on it is provisional. This is an environment limit, not evidence of a broken anchor.
- **I tried to break C113/C114 (same-currency candidate held back by its own postings; `v1.md:1147-1148`) and could not.**
  - C113's entry is `Haushaltskonto -12,00 EUR / Waehrungskonto 12,00 EUR`. It touches E1's multi-currency source, which E1 makes multi-currency by carrying both `8c01d2` (EUR) and `e93f05` (GBP) (`v1.md:822-831`). So 0005 §7's "a transfer that touches an account whose statements carry more than one currency … is `out_of_scope`" holds it back on the candidate's ground (`0005-beancount-ledger.md:1128-1136`, `:1229-1240`).
  - The row's proposed postings (`Ausgaben:Lebensmittel`) are unchanged. That rules out the row's own ground and the `full` precedence (Conventions item 4, `v1.md:108-113`), so `fx_confirmation` is right.
  - `fx_offered` `true` matches R3's definition, "or whose own postings the FX-leg gate would hold back" (`v1.md:554-557`).
  - Showing the other account with no posting lines and `postings` `null` matches `v1.md:240` and `:535` for a two-posting, single-currency entry.
  - The new ID `m1b3d5f7a9c26` is 12 hex digits, unique in the file, and there are no duplicate case numbers.
- **I tried to break C115 (`m` on C107's line; `v1.md:1149`) and could not.** Under `full`, R1 allows `m` on any kind-`m` line (`v1.md:315-318`). R3 says `fx_offered` decides only under `fx_confirmation` (`v1.md:558-560`), so `fx_offered: false` with `m` accepted is consistent. C107 keeps 0005's "`a` … with the account unchanged aborts" (`v1.md:1141`; `0005…:1209-1213`). I did not re-raise the `full`-on-the-row's-own-ground reading, because the human accepted it at the iteration-7 sign-off.
- **I tried to break C112 (`v1.md:1146`) against R5's replacement rule and could not.** `6f2e88.e40d6b1f8c357` is a settlement-evidence line under `full` (`v1.md:908`), which makes it a judgement line. Cleared, it covers nothing, so the judgement is recorded `null` in the header's record and set `null` in every other record. That matches R5 *Keeping and replacing it* (`v1.md:687-697`) and C108's pattern (`v1.md:1142`). The approved create matches C21 (`v1.md:1071`).
- **I tried to break E2's `c5d6e7` clause (`v1.md:873-887`) and could not.** In it, a deciding rule books the row into `Aktiva:Bank:Girokonto` and the gate holds that back. That is exactly *Conventions*' definition of **rule-excluded**, "the FX-leg gate holding back the postings of a rule that decides the row" (`v1.md:83-85`). Item 3 then gives `no_create_multi` because the source is multi-currency (`v1.md:104-106`). That agrees with 0005's "a line on a multi-currency source is always in the review … `m`, `s` and `x` stay available" (`0005…:1259-1262`).
- **Not refuted: the claim that every other line is byte-identical to iteration 7.** My inputs include no iteration-7 `v1.md`, so I cannot diff against it. The reviewer's scope check owns that claim. Nothing I read looked like a drive-by edit.
- **Not a defect: cross-references.** The cross-references for the candidate's-ground example ("a EUR transfer into a multi-currency account the user booked by hand", `v1.md:122-123`) and R1's `fx_confirmation` abort bullet (`v1.md:329-331`) still cite only C97/C103/C104, not the new C113/C114. Adding the citations would break the byte-identical rule, and the case table maps C113/C114 to R1, which meets criterion (4).

**Summary:** I attempted to refute the docs gate (with the files tracked), the 0005 anchors (`eb0a431`), C113/C114/C115, the C112 outcome and the E2 `c5d6e7` clause, and could not. The one open item is the `67232fc` anchor run, which I could not perform. It is marked `[human]` and provisional.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): review-file spec v1, candidates (#198)

**Untrusted inputs this diff touches: none at runtime.** The patch is documentation only (`docs/design/README.md`, `docs/design/specs/README.md`, and a new `docs/design/specs/review-file/v1.md`). It changes no code under `src/`, so no attacker-reachable path runs differently. Gate T2-threat-model agrees: "no security-relevant path touched". The spec does set rules for threat-model input #5, *the review file as handed back* (`.oss-scanner/threat_model.md:490-492`). So I read it as a design against that surface and against the Critical bar "an entry differs from what they approved" (`threat_model.md:885-887`).

What I checked, and the result:

- **Memo or narration text forging a candidate line or a mark** (counterparty text → narration of an entry Autobook created → the candidate line's `description` column, `v1.md:242`). How echoed text is escaped is explicitly out of scope and belongs to #32/#194/#196 (`v1.md:62`, open question 5 at `v1.md:1168`). The spec does not let that gap reach a booking:
  - the parser takes structure only from IDs and the review record, never from the displayed text or the no-create comment (`v1.md:137-147`, `v1.md:192`, open question 8);
  - an unknown candidate ID aborts (`v1.md:305`, C4);
  - a duplicated candidate or posting ID aborts (C94, C95);
  - a 12-hex prefix collision aborts as a duplicate rather than resolving by position (`v1.md:1298-1300`);
  - every column except `description` is read-only and compared against the record (`v1.md:300-304`).

  A memo such as `X\n4b7a10.m3fa9c2e1b7d0  m  …` would either repeat a real ID (abort, exit 5) or name an unknown one (abort, exit 5). It cannot approve anything. No finding.
- **Approvals bound to something other than what was shown.** Matches and "unrelated" judgements are recorded with the identity, fingerprint and count the review showed (`v1.md:587-588`, `v1.md:688`). The offer comes from the review record, not the file (`v1.md:767`). No finding.
- **Known ambiguity: the proposed automatic trade match is not recorded.** `v1.md:1302-1310` says that when the same saved file is read again (`decide`, then `apply --from`), `a` plus `u` could be read as a create where the user meant the match. That is the Critical class at `threat_model.md:885-887`. The spec states it openly, and the brief sends it, with R4, to the next revision #199. Under the reviewer protocol, a tracked deferral counts as settled, so I am not raising it as a finding. #199 has to close it before the parser (#194) treats a re-read file as authoritative.
- **Privacy of examples and fixtures.** The spec's examples use synthetic ULIDs, made-up payees (`Zeta Markt`, `UEBERTRAG`) and generic German account names. They contain no IBAN, credential or token. No finding.
- **Money.** Amounts are shown as decimal-comma strings and compared against the record. Nothing introduces a float or a rules-file `value:`. No finding.

Not in this review's scope: the C4 `docs` gate fails on two broken links, `docs/design/README.md:23-24` → `specs/README.md` and `specs/review-file/v1.md` (`gate-logs/C4-ci.log:124-126`). That is a correctness and gate matter for the builder and has no security impact.

**No security findings.** This advisory raises no NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C3 Change — Confirm the iteration-7 byte-for-byte carry-forward outside the three authorized edits and optional C107 note. All requested edits are present in the three allowed docs, but the prior patch is absent from this review bundle, so unchanged text cannot be certified (`docs/design/specs/review-file/v1.md:875`, `:1141`, `:1146`–`:1149`).
- [x] C4 Verification (red→green) — Confirm the full gate on the tracked PR tree and repeat the fragment check on main. The spec probe went red→green, tracked docs passed, and all 11 fragments resolved on the folded base. This sandbox could not install the full gate’s dependencies and does not have `67232fc`. The frozen CI red is the reproduced untracked-file gap, not a patch defect (`gate-logs/C4-ci.log:253`–`:267`, `docs/design/specs/review-file/v1.md:1313`–`:1323`).
- [x] Validation — fitness-to-purpose — Decide whether the draft gives #32 and #194 a usable shared contract once #199 supplies the deferred rules. The conformance cases specify those interfaces, but this patch does not implement or exercise a renderer-to-parser round trip (`docs/design/specs/review-file/v1.md:801`–`:811`, `:1137`–`:1149`, `:1300`–`:1311`).
- [x] I could not run the anchor check against `main`'s 0005 (`67232fc` is not in `$PDCA_TARGET`). That half of criterion (8) depends on Do's pasted output in build-notes, which I do not have. My verdict on it is provisional. This is an environment limit, not evidence of a broken anchor.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/README.md docs/design/specs/README.md docs/design/specs/review-file/v1.md)
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [x] **Point A's claim that "0005 offers `m` per candidate" goes beyond what the source says, and the brief then settles the question instead of recording it.**
- [x] **Point A's new fixture entry is not a valid Beancount transaction as described.**
- [x] **Criterion (8)'s anchor-check command cannot run as written.**
- [x] **The re-plan's grounding cannot be checked from the plan inputs.**
- [x] **The base is a stack that includes #186, but no dependency on it is declared.**
- [x] **Scope: "plus the edits they force" has no limit a reviewer can check.**
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] **High if built as written (a trade booked twice); design gap, unconfirmed.** `docs/design/specs/review-file/v1.md:258-283` with the record shape at `docs/design/specs/review-file/v1.md:394-398`.
- [x] **The bundle has no `notes.json`, so I could not check the tracker thread for this child.** The bundle holds only `brief.md` and `sources/` (`issue-32.md`, `issue-33.md`, `0005-beancount-ledger.md`, `AGENTS.md`, `v1-draft-iteration-v3.md`). There is also no `dependency-state.json`. Nothing in the bundle covers #198, #126, #194, #196, #197 or #199. That leaves three brief claims unverified:
- [x] **Criterion (6) is close to vacuous for the one file that matters, because of the harness gap.** The brief treats the gap as "a red that names only links to `docs/design/specs/`" (`brief.md:26`). The checker's scan is narrower than that: `docs_links.py:306` scans only `md_files = sorted(p for p in tracked if p.endswith(".md"))`, the files `git ls-files` returns (`:291`). An untracked `docs/design/specs/review-file/v1.md` is never scanned. So none of its roughly 18 outgoing relative links, such as `[s181]`, `[ag-hard]` and `[identity]`, gets checked, and a broken one stays green. Criterion (6), "Every relative link resolves", therefore cannot be verified by the gate for `v1.md` until `--intent-to-add` lands. The brief should either require a manual run against a tree where the file is staged, or state that (6) is unverified for `v1.md` rather than environmental.
- [x] **Criterion (8) is not falsifiable as written: no gate checks anchors.** `docs_links.py:40` lists as a known gap: "`#fragment` anchors are not checked against headings". A grep can show that no line number is cited. It cannot show that the cited anchors exist. v3's anchors are hand-derived slugs, for example `#181-s1-the-cash-side-v1` for `#### 18.1 S1: the cash side (v1)` at `0005-beancount-ledger.md:2911`, and `#82-match_existing` for ``#### 8.2 `match_existing` ``. #186 changes 0005 in the same wave, so a heading rename there would break them silently. The criterion should name a check that compares each fragment with 0005's headings at the merge base, or say that only "no line numbers" is gated.
- [x] **Settled point 1 contradicts v3's E3 fixture, which the brief tells Do to keep.** Point 1 says that on a no-create row outside a multi-currency source, "`s` or `x` aborts" (`brief.md:91`). 0005 supports that: `0005:137-139` allows "`m`, `s` or `x`" only "on a multi-currency source". But E3's row `3e4f5a` is "an FX-held row the user rejected with `x` in an earlier review" (`v1-draft-iteration-v3.md:679-682`, case C40). It sits on a single-currency path (an FX leg into `Aktiva:Bank:Pfundkonto`). Under point 1 that earlier `x` would have exited 5, so the fixture assumes a state the spec forbids. The brief needs to say how that row got rejected (for example `resolve --reject`, or a disposition change after the `x`), or tell Do to rewrite E3/C40–C43.
- [x] **"Keep v3, do not rewrite it" conflicts with settled points 1–4, which change normative text the brief does not list.**
- [x] **No settled point covers settlement-evidence lines in another currency in `reviews.baselines`.** Point 4 shows such an entry "in GBP" on a EUR row. R3's `lines[].amount_cents`/`currency` are defined as the searched account and currency, and R5's `unrelated` multiset binds to what was shown. The brief does not say whether `lines` records the displayed currency or the searched one, or how `(split)` with several non-row currencies is stored. The only case it requires is "shown in GBP … `m` → exit 5", which leaves the stored shape untested. That gap leaves R3 not "settled implementably", which is the sign-off bar at `brief.md:28`.
- [x] **The brief tells Do to cite a stub tree that AGENTS.md marks as GnuCash-era.** v3 keeps `[identity]: ../../../../src/autobook/book/identity.py` (`v3:898`) as the evidence that the content hash and the review fingerprint "are one value" (`v3:165-170`). `AGENTS.md:15-19` says "the stubs under `src/autobook/book/` … date from the GnuCash design … Do not extend those." The file exists (`src/autobook/book/identity.py:1` documents the content hash as both identity and fingerprint), so the link resolves. But a normative spec that rests R1's ID rule on code flagged for removal will break when the code moves. The brief should either keep this as an Open question (v3's OQ 2 already partly does) or drop the code link.
- [x] **One part of criterion (2) cannot be met cleanly.** It requires that `docs/design/README.md` "keeps the note that the ledger entry format is specified with the writer". The current paragraph (`docs/design/README.md:23-28`) says "That format gets the **first** specification when the ledger writer is built" and calls the rule-pack format "the second candidate". Both ordinal claims become false, so the paragraph must be reworded, and a grep cannot pass or fail the result. Separately, ADR-0004 still says "autobook has none yet" (`adr/0004-proposal-and-spec-process.md:51`), and the brief bars edits to 0004 (`brief.md:52`). That stale sentence should be accepted explicitly rather than surface as a reviewer finding.
- [x] **A file that `review-file` itself wrote aborts after the most natural edit.**
- [x] I could not reproduce the second anchor run, against `67232fc`'s 0005. That commit is not in the target checkout: `git cat-file` reports "Not a valid object name 67232fc". This is a missing environment input, not a refutation. That half of criterion (8) rests on build-notes alone, which I was not given. The verdict on that half is provisional.
- [x] **Point A is only partly carried out. The spec keeps a row-level `m` ground inside `full`, even though A says that ground moves out of item 4.**

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail (stub oracles).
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
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
