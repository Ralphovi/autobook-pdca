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

Review of #198, the draft v1 contract for how Autobook shows, approves, and records review-file candidates, including unrelated evidence and FX confirmations.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The renderer and parser have one draft contract for the planned six topics, with R4 and R6 `unverified` explicitly reserved for #199 (`docs/design/specs/review-file/v1.md:3`, `docs/design/specs/review-file/v1.md:30`, `docs/design/specs/review-file/v1.md:637`, `docs/design/specs/review-file/v1.md:745`). |
| C2 Reproduction (red pre-fix) | N/A | This is a new spec, not a runtime bug. With the patch stashed, the spec was absent and the design README still said no specification existed (`docs/design/README.md:23`, pre-fix). |
| C3 Change | PASS | The v5 comparison found both index edits unchanged and the spec edits confined to A–D, their dependent prose and cases, and the explicit R5 storage-trigger correction. #199's replay gap stays deferred (`docs/design/specs/review-file/v1.md:705`, `docs/design/specs/review-file/v1.md:1135`, `docs/design/specs/review-file/v1.md:1302`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm `nox -s gate` on a commit tracking both new files in the normal CI environment. Tracked docs passed and both bases resolved all 11 anchors, but the frozen full gate failed only on untracked links and this runner could not install packages for the tracked full run. No behavioral test was run (`gate-logs/C4-ci.log:253–267`, `gate-logs/C4-verify.log:10`, `.github/docs-check/docs_links.py:291`). |
| C5 Causal adequacy | NEEDS-HUMAN | Reconfirm that candidate-only FX entitlement belongs to the qualifying candidate, not the whole row. §7 supports candidate-level confirmation, while §8.2 and §12 can be read at row level. The choice determines whether the parser may accept `m` on an ordinary neighboring candidate (`docs/design/specs/review-file/v1.md:1251`). |
| T1 Structure | PASS | Both indexes lead to a draft that follows the spec template and names who owns the excluded framing and writer work (`docs/design/README.md:23`, `docs/design/specs/README.md:20`, `docs/design/specs/review-file/v1.md:57`, `docs/design/specs/review-file/v1.md:790`). |
| T2 Shape | PASS | The draft keeps approval evidence in exact amounts and in the recorded candidate set, not in edited display fields. The fixtures are synthetic and the path scan found no change requiring a threat-model update (`docs/design/specs/review-file/v1.md:299`, `docs/design/specs/review-file/v1.md:477`, `docs/design/specs/review-file/v1.md:806`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | No runtime or dependency surface changed. The collection gate explicitly did not collect, and the target's renderer is still a stub (`gate-logs/C4-testenv-collect.log:10`, `src/autobook/pipeline/review_file.py:16`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add conformance outcomes for a same-currency candidate held by its own postings and for saving `m` in C107. The current cases can miss a renderer that sets `fx_offered` only for multiple currencies and a parser that incorrectly requires it under `full` (`docs/design/specs/review-file/v1.md:119`, `docs/design/specs/review-file/v1.md:554`, `docs/design/specs/review-file/v1.md:1135`, `docs/design/specs/review-file/v1.md:1139`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether this is sufficient for #32 and #194 to implement the same contract. In particular, accept E2's first-side history and the intentional requirement to clear a prewritten `u` before creating, which affect the reachability of C19 and the user's path to approval (`docs/design/specs/review-file/v1.md:879`, `docs/design/specs/review-file/v1.md:1067`, `docs/design/specs/review-file/v1.md:1143`). |

Evidence and review notes

- **Independent verification.** Stashing the patch removed the spec and restored the old README wording. Popping it restored the expected front matter, seven template sections, six requirements, four inline examples, and 94 numbered case rows. The untracked link scan reproduced exactly the two frozen errors at `docs/design/README.md:23–24`. A disposable commit tracking both new files passed `nox -s docs` with 176 relative links in 44 Markdown files, zero broken, and passed the spelling session. The anchor checker returned 11 fragments and zero unresolved on the folded base and the exact `67232fc` proposal. A deliberately broken fragment exited 1. The target's base README and the pinned main README had identical Git blob hashes. [Pinned main proposal](https://github.com/Ralphovi/autobook/blob/67232fc/docs/design/proposals/draft/0005-beancount-ledger.md)
- **Full-gate limits.** The tracked `nox -s gate` rerun could not install Ruff, mypy, pytest, or the build dependency hatchling. The frozen run did exercise the unchanged code, with 1,969 tests passing, one skipped, and 15 deselected, and only the untracked-docs check failed. The format, lint, type, test, and licence results from that run do not establish an all-green run on the tracked commit (`gate-logs/C4-ci.log:227–240`, `gate-logs/C4-ci.log:253–267`).
- **Conformance gap.** For the candidate-only branch, start from C103 but use a balanced EUR-to-EUR entry from the same source account to an admitted multi-currency account. Leave the row's own proposed expense postings unchanged. §7 holds back the candidate's postings even though the entry moves one currency, so the review should record `fx_confirmation` with `fx_offered: true` on that line and accept its `m`. C107 is the inverse control. Save `m` on its ordinary candidate and expect a chosen match with nothing created, despite `fx_offered: false` (`docs/design/proposals/draft/0005-beancount-ledger.md:1122`, `docs/design/proposals/draft/0005-beancount-ledger.md:1229`, `docs/design/specs/review-file/v1.md:310`).
- **Prior art by path.** The Plan records the rejected draft iterations and the merged-history scan (`brief.md:95`). Independently compared the three affected paths against the changed-file lists for all 62 closed PRs returned at Check. Five merged PRs touched `docs/design/README.md`, including #101, which introduced the superseded wording. None touched either new spec path, and the closed search returned no unmerged PRs. [README introduction](https://github.com/Ralphovi/autobook/commit/e9983e330831169b1a685a51aa1ef9bb1fbdf235)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: review-file spec v1 (#198, iteration 7 build)

I re-ran the evidence. With the patch applied in a scratch clone of `$PDCA_TARGET` (`8897587`, pre-fix base `eb0a431`) and the new files tracked (`git add -N docs/design/specs`):

- `docs_links.py` reported "176 relative links in 44 Markdown files, 0 broken" and exited 0.
- `lint_docs.py` reported OK.
- `check-0005-anchors.py` against `eb0a431`'s 0005 reported "11 fragments, 0 unresolved". I could not run it against `67232fc`'s 0005, because that commit is not in the target.

The C4-ci red (`gate-logs/C4-ci.log:125-126`, `:254-255`) is only the two README links into the untracked `docs/design/specs/`. All other gate sessions passed (`:130-138`). That red is the harness gap the brief accepts, not a defect. C4-verify UNVERIFIABLE (77) is expected for a docs-only patch.

I tried to refute four points and could not:

- **A's per-candidate `m`.** R1 `m` list, `docs/design/specs/review-file/v1.md:310-331`; R3 `fx_offered`, `:554-562`; C103–C106, `:1135-1138`.
- **B's judgement-line replacement.** `:705-717`; C108/C109, `:1140-1141`. It closes the C9+F hole, and the carry-forward's ambiguous "Such a line" is gone.
- **D's pinned abort.** `:699-703`; C111/C112, `:1143-1144`.
- **The settled-point cases.** C58, C67, C69 and C70–C72 are present.

## Findings

- NEEDS-HUMAN [impl] — E2's `c5d6e7` is said to be a no-create row, but nothing in E2 makes it one. `docs/design/specs/review-file/v1.md:875-877` says "A transfer that touches a multi-currency account is `out_of_scope` in v1 ([§7]), so `c5d6e7` is a no-create row, with the offer `no_create_multi`". The spec's own rules make that depend on what proposed the row's destination:
  - Item 5 (`:126-129`) and C107 (`:1139`) apply 0005 §7: "Only a **rule that decides the row** … can put a row out of scope through its postings; a rule that only proposes is treated like a model guess", which is queued as "possible FX leg" (`docs/design/proposals/draft/0005-beancount-ledger.md`, §7, in the passage beginning "Only a **rule that decides the row**").
  - Under the R1 table's multi-currency row (`:174`), such a row gets `full`, not `no_create_multi`.
  - E2's prose (`:865-888`) never says a deciding rule books `c5d6e7` to `Aktiva:Bank:Girokonto`. Every other no-create fixture states it: E3 `:964`, E5 `:996-998` and `:1001`.

  **Failing case:** a #32 implementer builds E2 with `Aktiva:Bank:Girokonto` coming from the kNN. By the spec's own C107 logic, `review-file` then records `full` and writes no no-create comment, so C18 (`:1066`) fails. C110 (`:1142`) still exits 5, but for §7's "`a` … with the account unchanged aborts" rule rather than R6, so it cannot tell the two readings apart.

  **Fix:** one clause in E2, for example "a deciding rule books it to `Aktiva:Bank:Girokonto`". This also makes point C's out-of-scope claim follow from the fixture rather than from a paraphrase of §7.

- NEEDS-HUMAN [human] — The patch takes a decision beyond what the human settled in A. The brief's A says the row half "holds the row itself back. Such a row is an FX-held, no-create row … `fx_confirmation` never covers it", and that the §7-FX ground "moves **out of** item 4's `full`". The patch finds that premise incomplete: a model's guess, or the postings of a rule that only proposes, is only queued. So the patch keeps a "§7 FX confirmation on the row's own ground" inside `full` (`:108-112`, `:126-129`, table `:173`), gives `m` on **every** kind-`m` line, and adds C107 (`:1139`).
  - This is defensible under 0005 §7 ("if either would hold the row back, the match becomes a chosen match that needs `m`"), and OQ 23 records it (`:1268-1272`). That is how the brief says a conflict between source and brief is to be handled.
  - It is still a per-row `m` grant that the human did not settle. It is also the one place where a single-currency candidate becomes choosable because of an FX signal: here the signal is the proposal, not a neighbouring candidate.
  - The human should confirm it at sign-off together with A's per-candidate reading.

- NEEDS-HUMAN [impl] — C112 (`:1144`) cannot catch a wrong implementation of B's rule on `a` rows. The rule at `:705-717` applies to every listed row, so clearing the `u` that `review-file` wrote on the judgement line `6f2e88.e40d6b1f8c357` must also end the judgement: it becomes `null` in this record and in the earlier one. C112's outcome only says "an approved create, as in C21". An implementation that keeps the old judgement on a create, because it replaces judgements only when the row line is `?`, `s` or `x`, passes C112 and C108/C109 alike.

  **Fix:** add "the judgement no longer covers that entry; `unrelated` is `null` in both records" to C112's outcome.

- Note, not a defect of this patch: C107's row is a §7 "possible FX leg", where "`a` on it with the account unchanged aborts the parse (exit 5)". *Conventions* item 4 says `full` "offers `a`" with no caveat. The spec defers to §7's gate checks and does not restate them, so this is consistent with the "reference, never restate" decision. A one-line pointer in C107 would stop #194 from reading `full` as "`a` always accepted" there. Optional.

Within this diff, I found no defects under the rubric's Money, Privacy or Boundary classes:

- Every fixture amount is integer cents or a `units` string.
- Every name is synthetic, and there is no IBAN.
- There is no code.
- Every 0005 citation is by anchor only. The grep for `0005…:NNN` is empty.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — review-file-spec-candidates (issue 198)

**Attacker-reachable inputs this diff touches:** none in code. The patch only changes documentation (`docs/design/README.md`, `docs/design/specs/README.md`, new `docs/design/specs/review-file/v1.md`). No source, test or config changes. Because the draft spec sets the rules for a parser of an untrusted input, I also checked it against the threat model's input **5, "the review file as handed back"**. That file echoes memo text and ledger narration, so its row and candidate structure must come from the parser, not from what the text looks like (`.oss-scanner/threat_model.md:490-492`). I also checked it against **counterparty text** (memo and narration echoed into candidate lines).

**Findings: none.** Nothing in the spec as written would, once built, break a property on the threat model's severity scale (`threat_model.md:880-1016`).

What I checked, and why it holds (line numbers are in the new `v1.md` as the patch creates it):

- **Forging rows or candidates through echoed text.** The description column of a candidate line shows the ledger entry's narration. The spec does not define how that text is escaped. It hands that job to #32/#194/#196 (`v1.md` "Not defined here" table, about line 67) and says so in Open question 5 (about line 1168). Under the rubric's reviewer protocol that counts as a tracked deferral, so it is settled. The spec's structure also stops forgery even without escaping:
  - IDs are parsed by ID.
  - An unknown candidate ID aborts.
  - A duplicate ID aborts (0005 §12, `target/docs/design/proposals/draft/0005-beancount-ledger.md:2640-2643`).
  - A row line missing any of its candidate lines or posting lines aborts.
  - The ID, date, amount, currency and account columns are read-only and compared against the review record (R1, "Read-only fields").

  So a synthetic narration such as `"X\n9de441.m3fa9c2e1b7d0  m  2026-07-16 ..."` either duplicates a real line ID (exit 5) or names an ID the record does not hold (exit 5). The description is not compared, and it is never stored in `reviews.baselines` (R3 `lines` has no narration field). That means no memo or narration reaches staging through this new structure beyond what staging already holds.
- **The offer and `fx_offered` cannot be forged from the file.** The parser takes both from the review record, "never from the file: not from a comment, and not from the account column" (Conventions, Offer; R3 "The match §7 offers"). A user or memo editing the `#` gate-result comment cannot unlock `m` or `a`.
- **Unapproved create or match.** `a` aborts on no-create, evidence-only and orphan offers, whatever the account column says (R3 "A destination typed over"; R5; R6). `m` is re-checked against §8.2 and §18.1 under the writer lock at `decide` (R1 `m` list). Two `m` on one canonical identity in one account and currency aborts. Currency is compared, never assumed (R6). Claims are per account and currency, which follows the double-booking rubric.
- **What the approval binds to.** The approved set is the `shown` the review recorded, never recomputed at `decide`. "Empty is not none" binds an approval to an empty set. If the record breaks "every shown entry is on a line", `decide` aborts (C85/C92). An approval therefore covers only what the user saw.
- **Money.** `amount_cents` is an integer. A non-cent amount is a `units` decimal string, summed exactly, "never computed through a float" (R3, C86). No `value:` floats.
- **Privacy, model and remote.** The spec sends nothing to the model adapter, a log or a pack. The only mention of a model is as a source of proposed postings (C107).
- **Known risk that is already tracked.** The meaning of `a` with or without the trade-match `u` when the same saved file is read again (`decide`, then `apply --from`) has a double-booking flavour. The spec defers it explicitly to R4/#199 (R1 "An automatic trade match"; Open questions). It is settled under the reviewer protocol and does not get worse here, because no code is built on it yet.
- **Test coverage of the hostile path.** This does not apply: the patch is a draft spec with no code or test. The spec's own conformance cases (C65, C81, C94, C95, C97, C103, C104) do cover the hostile shapes: an edited description, a forged `(split)`, a copied line, and `m` on a candidate that was not offered.

Not a security matter (noted only so it is not misread as one): the C4 `docs` gate fails on two broken relative links at `docs/design/README.md:23-24` (`gate-logs/C4-ci.log:125-126`). That is a correctness and conformance issue for the other reviewers. It does not change the security verdict.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm `nox -s gate` on a commit tracking both new files in the normal CI environment. Tracked docs passed and both bases resolved all 11 anchors, but the frozen full gate failed only on untracked links and this runner could not install packages for the tracked full run. No behavioral test was run (`gate-logs/C4-ci.log:253–267`, `gate-logs/C4-verify.log:10`, `.github/docs-check/docs_links.py:291`).
- [x] C5 Causal adequacy — Reconfirm that candidate-only FX entitlement belongs to the qualifying candidate, not the whole row. §7 supports candidate-level confirmation, while §8.2 and §12 can be read at row level. The choice determines whether the parser may accept `m` on an ordinary neighboring candidate (`docs/design/specs/review-file/v1.md:1251`).
- [ ] T5 Judgment — Add conformance outcomes for a same-currency candidate held by its own postings and for saving `m` in C107. The current cases can miss a renderer that sets `fx_offered` only for multiple currencies and a parser that incorrectly requires it under `full` (`docs/design/specs/review-file/v1.md:119`, `docs/design/specs/review-file/v1.md:554`, `docs/design/specs/review-file/v1.md:1135`, `docs/design/specs/review-file/v1.md:1139`).
- [x] Validation — fitness-to-purpose — Decide whether this is sufficient for #32 and #194 to implement the same contract. In particular, accept E2's first-side history and the intentional requirement to clear a prewritten `u` before creating, which affect the reachability of C19 and the user's path to approval (`docs/design/specs/review-file/v1.md:879`, `docs/design/specs/review-file/v1.md:1067`, `docs/design/specs/review-file/v1.md:1143`).
- [ ] E2's `c5d6e7` is said to be a no-create row, but nothing in E2 makes it one. `docs/design/specs/review-file/v1.md:875-877` says "A transfer that touches a multi-currency account is `out_of_scope` in v1 ([§7]), so `c5d6e7` is a no-create row, with the offer `no_create_multi`". The spec's own rules make that depend on what proposed the row's destination:
- [x] The patch takes a decision beyond what the human settled in A. The brief's A says the row half "holds the row itself back. Such a row is an FX-held, no-create row … `fx_confirmation` never covers it", and that the §7-FX ground "moves **out of** item 4's `full`". The patch finds that premise incomplete: a model's guess, or the postings of a rule that only proposes, is only queued. So the patch keeps a "§7 FX confirmation on the row's own ground" inside `full` (`:108-112`, `:126-129`, table `:173`), gives `m` on **every** kind-`m` line, and adds C107 (`:1139`).
- [ ] C112 (`:1144`) cannot catch a wrong implementation of B's rule on `a` rows. The rule at `:705-717` applies to every listed row, so clearing the `u` that `review-file` wrote on the judgement line `6f2e88.e40d6b1f8c357` must also end the judgement: it becomes `null` in this record and in the earlier one. C112's outcome only says "an approved create, as in C21". An implementation that keeps the old judgement on a create, because it replaces judgements only when the row line is `?`, `s` or `x`, passes C112 and C108/C109 alike.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/README.md docs/design/specs/README.md docs/design/specs/review-file/v1.md)
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [ ] **Point A's claim that "0005 offers `m` per candidate" goes beyond what the source says, and the brief then settles the question instead of recording it.**
- [ ] **Point A's new fixture entry is not a valid Beancount transaction as described.**
- [ ] **Criterion (8)'s anchor-check command cannot run as written.**
- [ ] **The re-plan's grounding cannot be checked from the plan inputs.**
- [ ] **The base is a stack that includes #186, but no dependency on it is declared.**
- [ ] **Scope: "plus the edits they force" has no limit a reviewer can check.**
- [ ] **High if built as written (a trade booked twice); design gap, unconfirmed.** `docs/design/specs/review-file/v1.md:258-283` with the record shape at `docs/design/specs/review-file/v1.md:394-398`.
- [ ] **The bundle has no `notes.json`, so I could not check the tracker thread for this child.** The bundle holds only `brief.md` and `sources/` (`issue-32.md`, `issue-33.md`, `0005-beancount-ledger.md`, `AGENTS.md`, `v1-draft-iteration-v3.md`). There is also no `dependency-state.json`. Nothing in the bundle covers #198, #126, #194, #196, #197 or #199. That leaves three brief claims unverified:
- [ ] **Criterion (6) is close to vacuous for the one file that matters, because of the harness gap.** The brief treats the gap as "a red that names only links to `docs/design/specs/`" (`brief.md:26`). The checker's scan is narrower than that: `docs_links.py:306` scans only `md_files = sorted(p for p in tracked if p.endswith(".md"))`, the files `git ls-files` returns (`:291`). An untracked `docs/design/specs/review-file/v1.md` is never scanned. So none of its roughly 18 outgoing relative links, such as `[s181]`, `[ag-hard]` and `[identity]`, gets checked, and a broken one stays green. Criterion (6), "Every relative link resolves", therefore cannot be verified by the gate for `v1.md` until `--intent-to-add` lands. The brief should either require a manual run against a tree where the file is staged, or state that (6) is unverified for `v1.md` rather than environmental.
- [ ] **Criterion (8) is not falsifiable as written: no gate checks anchors.** `docs_links.py:40` lists as a known gap: "`#fragment` anchors are not checked against headings". A grep can show that no line number is cited. It cannot show that the cited anchors exist. v3's anchors are hand-derived slugs, for example `#181-s1-the-cash-side-v1` for `#### 18.1 S1: the cash side (v1)` at `0005-beancount-ledger.md:2911`, and `#82-match_existing` for ``#### 8.2 `match_existing` ``. #186 changes 0005 in the same wave, so a heading rename there would break them silently. The criterion should name a check that compares each fragment with 0005's headings at the merge base, or say that only "no line numbers" is gated.
- [ ] **Settled point 1 contradicts v3's E3 fixture, which the brief tells Do to keep.** Point 1 says that on a no-create row outside a multi-currency source, "`s` or `x` aborts" (`brief.md:91`). 0005 supports that: `0005:137-139` allows "`m`, `s` or `x`" only "on a multi-currency source". But E3's row `3e4f5a` is "an FX-held row the user rejected with `x` in an earlier review" (`v1-draft-iteration-v3.md:679-682`, case C40). It sits on a single-currency path (an FX leg into `Aktiva:Bank:Pfundkonto`). Under point 1 that earlier `x` would have exited 5, so the fixture assumes a state the spec forbids. The brief needs to say how that row got rejected (for example `resolve --reject`, or a disposition change after the `x`), or tell Do to rewrite E3/C40–C43.
- [ ] **"Keep v3, do not rewrite it" conflicts with settled points 1–4, which change normative text the brief does not list.**
- [ ] **No settled point covers settlement-evidence lines in another currency in `reviews.baselines`.** Point 4 shows such an entry "in GBP" on a EUR row. R3's `lines[].amount_cents`/`currency` are defined as the searched account and currency, and R5's `unrelated` multiset binds to what was shown. The brief does not say whether `lines` records the displayed currency or the searched one, or how `(split)` with several non-row currencies is stored. The only case it requires is "shown in GBP … `m` → exit 5", which leaves the stored shape untested. That gap leaves R3 not "settled implementably", which is the sign-off bar at `brief.md:28`.
- [ ] **The brief tells Do to cite a stub tree that AGENTS.md marks as GnuCash-era.** v3 keeps `[identity]: ../../../../src/autobook/book/identity.py` (`v3:898`) as the evidence that the content hash and the review fingerprint "are one value" (`v3:165-170`). `AGENTS.md:15-19` says "the stubs under `src/autobook/book/` … date from the GnuCash design … Do not extend those." The file exists (`src/autobook/book/identity.py:1` documents the content hash as both identity and fingerprint), so the link resolves. But a normative spec that rests R1's ID rule on code flagged for removal will break when the code moves. The brief should either keep this as an Open question (v3's OQ 2 already partly does) or drop the code link.
- [ ] **One part of criterion (2) cannot be met cleanly.** It requires that `docs/design/README.md` "keeps the note that the ledger entry format is specified with the writer". The current paragraph (`docs/design/README.md:23-28`) says "That format gets the **first** specification when the ledger writer is built" and calls the rule-pack format "the second candidate". Both ordinal claims become false, so the paragraph must be reworded, and a grep cannot pass or fail the result. Separately, ADR-0004 still says "autobook has none yet" (`adr/0004-proposal-and-spec-process.md:51`), and the brief bars edits to 0004 (`brief.md:52`). That stale sentence should be accepted explicitly rather than surface as a reviewer finding.
- [ ] **A file that `review-file` itself wrote aborts after the most natural edit.**
- [x] C3 Change — Confirm the iteration-5 carry-forward and the merged/closed/rejected prior-art check for all three changed paths. The applied diff is confined to the planned files, but the iteration-5 reference and the history behind the synthetic base are not in the supplied snapshot (`brief.md:57–80`, `:95`).
- [x] C5 Causal adequacy — Reconfirm that §7 grants `m` per candidate when the candidate supplies the only FX ground. It decides whether a neighboring ordinary candidate can become a chosen match and fixes the contract #32 and #194 will implement (`docs/design/specs/review-file/v1.md:1248–1270`).
- [ ] I could not reproduce the second anchor run, against `67232fc`'s 0005. That commit is not in the target checkout: `git cat-file` reports "Not a valid object name 67232fc". This is a missing environment input, not a refutation. That half of criterion (8) rests on build-notes alone, which I was not given. The verdict on that half is provisional.
- [ ] **Point A is only partly carried out. The spec keeps a row-level `m` ground inside `full`, even though A says that ground moves out of item 4.**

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
- Iteration delta (if iterating): Human accepted the design decisions at sign-off (keep them; do not reopen): (1) when the only currency-exchange (FX) reason comes from one candidate, the `m` approval belongs to that candidate, not the whole row; (2) point A as built is accepted: a §7 FX confirmation on the row's own ground stays inside `full` when the row's postings come from a model guess or a proposing-only rule (OQ 23, C107), and `m` is offered on every kind-`m` line; (3) E2's first-side history and requiring the user to clear a pre-filled `u` before creating are accepted as fit for #32/#194; (4) the iteration-5 carry-forward and the prior-art check are confirmed. Rebuild = the patch as it stands plus ONLY these three small spec fixes; every other line stays byte-identical: - T5: add conformance cases for (a) a same-currency candidate held back by its own postings: start from C103, use a balanced EUR→EUR entry into an admitted multi-currency account, expect `fx_confirmation` with `fx_offered: true` on that line and `m` accepted; and (b) saving `m` in C107: expect a chosen match with nothing created despite `fx_offered: false`. - E2 (v1.md ~:875-877): add the clause that a deciding rule books `c5d6e7` to `Aktiva:Bank:Girokonto`, so the no-create (`no_create_multi`) status follows from the fixture. - C112 (~:1144): add to the outcome "the judgement no longer covers that entry; `unrelated` is `null` in both records". Optional: a one-line pointer in C107 to §7's "`a` with account unchanged aborts" gate. The docs-gate red (two README links to the new, untracked spec files) is the known harness gap, not a defect.
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
