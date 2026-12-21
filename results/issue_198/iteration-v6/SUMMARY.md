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

Review Autobook’s draft v1 contract for rendering, deciding and recording review-file candidates, including FX confirmations and unrelated evidence.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The renderer and parser have a bounded review-side contract with observable outcomes, explicit owners for excluded work, and R4 and R6-unverified reserved for #199 (`docs/design/specs/review-file/v1.md:28–66`, `:637–639`, `:741–743`, `:1041–1140`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, both spec files were absent and the design index still said “no specification yet.” That independently reproduces the documentation gap, not an application failure (`docs/design/README.md:23–25` after restore). |
| C3 Change | NEEDS-HUMAN | Confirm the iteration-5 carry-forward and the merged/closed/rejected prior-art check for all three changed paths. The applied diff is confined to the planned files, but the iteration-5 reference and the history behind the synthetic base are not in the supplied snapshot (`brief.md:57–80`, `:95`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the full gate on a commit tracking both new files and the 0005 fragments against main. The documentation probes went red→green, the tracked-docs scan passed, and the frozen CI red reproduced only with the files untracked. No behavioral test ran for this docs-only change (`gate-logs/C4-ci.log:253–267`, `gate-logs/C4-verify.log:7–10`, `docs/design/specs/review-file/v1.md:1304–1314`). |
| C5 Causal adequacy | NEEDS-HUMAN | Reconfirm that §7 grants `m` per candidate when the candidate supplies the only FX ground. It decides whether a neighboring ordinary candidate can become a chosen match and fixes the contract #32 and #194 will implement (`docs/design/specs/review-file/v1.md:1248–1270`). |
| T1 Structure | PASS | The first spec is discoverable as a draft, follows the template and gives both implementers a single numbered conformance matrix with the planned gaps (`docs/design/README.md:17–31`, `docs/design/specs/README.md:18–20`, `docs/design/specs/review-file/v1.md:797–807`, `:1045–1140`). |
| T2 Shape | PASS | The example record parses with integer cents and a Boolean flag, and the parser’s authority comes from the stored record rather than editable text. Only synthetic fixture data is shown and the threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:477–505`, `:554–562`, `:799–804`, `gate-logs/T2-threat-model.log:7–10`). |
| T3 Runtime | N/A | This is a specification-only change with no executable behavior or test-environment input changed (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution gate found `pr-description.md` absent by design at Check. The contribution artifacts receive their substantive audit at publish (`gate-logs/T4-contribution.log:7–10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the R5 storage trigger unambiguous. “Such a line” can refer to the just-mentioned automatic-trade line that cannot carry a judgement, which would leave an ordinary valid `u` like C99 without a persistence rule (`docs/design/specs/review-file/v1.md:705–715`, `:1127`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether this draft gives #32 and #194 enough to agree on the same saved-file decisions, and confirm E2’s first side could have been applied before the second currency was admitted so C19 tests indistinguishability, not an unreachable state (`docs/design/specs/review-file/v1.md:868–884`, `:1062–1063`, `:1131–1140`). |

### Evidence and follow-through

- I stashed the patch including the new files, observed the pre-fix failure of the spec-presence and index-link probes, then popped it and observed both pass. The original patch state was restored and passed the reverse-apply check. The link scanner was green on base, failed on exactly the two new index links with the patch untracked, and passed with both new Markdown files in the index. The staged `nox -s docs` run checked 176 relative links in 44 Markdown files with zero broken, passed all six checker tests, and passed the ADR checks. The index-based scanner explains the frozen CI failure (`.github/docs-check/docs_links.py:288–321`, `gate-logs/C4-ci.log:124–138`, `:244–267`).
- The local full-gate attempt passed docs and typos but could not provision Ruff, mypy, pytest or hatchling in the offline environment. The frozen run did provision the tools and passed its non-docs sessions, including 1,969 tests with one skip and 15 deselections. Neither run was a full green on a tracked commit. The frozen behavior and test-environment checks reported no test to run, not a feature execution (`gate-logs/C4-ci.log:226–267`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`).
- An independent heading-slug check found all 11 referenced 0005 fragments on the supplied folded-base tree, with no line-number references to 0005. The copy has a single synthetic commit and does not contain the separate main object `67232fc`, so the second anchor run and history check could not be reproduced here. The path-scoped Git query returned only the synthetic base for `docs/design/README.md` and no history for either spec path. There is no closed/rejected PR evidence beyond the Plan’s record (`brief.md:39`, `:85`, `:95`).
- The source supports E2’s sequence on paper. The gate bars **new** transfers once either account carries multiple currencies but expressly allows resolving against an entry created for the first side, and A’s claim does not exclude it from B’s search. For the sign-off fixture, apply the first side while both accounts carry EUR only, admit a second currency for the other account, then review its EUR line against the original entry and the hand-written copy. Expect `no_create_multi`, one candidate line with count two, and an R2 refusal on `m` (`docs/design/proposals/draft/0005-beancount-ledger.md:1122–1136`, `:1396–1414`). The renderer and parser are not in this slice, so this is a source check, not a runtime observation.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — review-file spec v1 (#198, iteration 6)

I tried to refute the evidence and settled points A–D. The patch is docs-only, so there is no red→green to re-run. C4-verify is UNVERIFIABLE (exit 77, `gate-logs/C4-verify.log`), and that is expected for a `docs/*` patch. I re-ran the deterministic checks myself. One substantive finding (the first bullet) and one wording defect remain.

## Evidence

- **C4-ci red is environmental. I confirmed this, so it is not a refutation.** `gate-logs/C4-ci.log` fails only on `docs/design/README.md:23` and `docs/design/README.md:24` (links into the untracked `docs/design/specs/`). I copied the target into my scratch directory, ran `git add -N docs/design/specs` and re-ran `.github/docs-check/docs_links.py`. Result: `176 relative links in 44 Markdown files, 0 broken`, with `v1.md`'s own links now included. So criterion (6) holds for `v1.md`, and links were not turned into inline code to get there (`docs/design/specs/review-file/v1.md:1304-1324` are all real links).
- **Criterion (8) on `eb0a431`: reproduced.** `check-0005-anchors.py v1.md <eb0a431 0005>` gives `11 fragments, 0 unresolved`, exit 0. A grep for `0005…:NNN` line citations in `v1.md` finds nothing.
- NEEDS-HUMAN [human] — I could not reproduce the second anchor run, against `67232fc`'s 0005. That commit is not in the target checkout: `git cat-file` reports "Not a valid object name 67232fc". This is a missing environment input, not a refutation. That half of criterion (8) rests on build-notes alone, which I was not given. The verdict on that half is provisional.
- Criterion (2) greps hold. `docs/design/README.md:23-31` no longer says "no specification yet" or "the second candidate", links `specs/README.md`, names the review-file spec as the first, and keeps "specified when the ledger writer is built".

## The fix (points A–D)

- NEEDS-HUMAN [human] — **Point A is only partly carried out. The spec keeps a row-level `m` ground inside `full`, even though A says that ground moves out of item 4.**
  - Brief A says: "the §7-FX-confirmation ground moves **out of** item 4's `full` into this new item".
  - `docs/design/specs/review-file/v1.md:108-112` (item 4) still gives `full` to "a §7 FX confirmation on the row's own ground (item 5)".
  - `v1.md:123-129`, the new case C107 (`v1.md:1135`) and question 23 (`v1.md:1263-1268`) add a third sub-case that A does not contain: a kNN/LLM guess, or a rule that only proposes, which the gate "only queues" as a possible FX leg. That row gets `full`, with `m` on every line of kind `m`.
  - **Concrete case:** E1's third file (`v1.md:847-852`), with a model proposing `Aktiva:Bank:Waehrungskonto` for `6a7b8c` instead of `Ausgaben:Lebensmittel`. The offer becomes `full`, so `m` on either of the two ambiguous single-currency candidates is accepted as a chosen match. Without the model's guess, the same row is `no_chosen_match` and C88 aborts.
  - So whether `m` is legal on an ordinary ambiguous row now depends on a low-trust model guess about the destination. A's per-candidate decision was meant to rule out exactly this kind of thing ("does not let a single-currency candidate become a chosen match just by standing next to an FX one").
  - 0005 §7 ("if either would hold the row back, the match becomes a chosen match", `0005:1229-1234`) arguably supports the builder's reading. But this is a new contract rule that #32 and #194 will build against, and the brief neither asked for it nor lists it as a forced edit.
  - The human should confirm at sign-off whether a "possible FX leg" row is `full`, or `no_chosen_match` with `m` only where 0005's "early `match_existing` result" applies. It is tagged `[human]` because it sets the scope of a binding interpretive decision.
- NEEDS-HUMAN [impl] — **R5's replacement rule has an ambiguous pronoun that can be implemented wrongly.**
  - `v1.md:712-713` says: "Where the row has such a line, `decide` records the result in this review's record (nothing covered: no judgement)."
  - The nearest antecedent of "such a line" is the line just described in `v1.md:709-711`: the proposed match's line of an automatic trade match, "whose line allows only the `u` of R1's create". It is meant to be "a line on which *Syntax* allows `u` as a judgement".
  - **Failing reading:** an implementer who follows the grammar records nothing for the C99 row (`no_create`, `u`-allowed lines, no trade match). That contradicts C99 (`v1.md:1127`). It also makes C100's "the new record's `unrelated` is `null`" (`v1.md:1128`) hold for the wrong reason.
  - Also, unlike `approved` (`v1.md:590-592`), nothing in R5 says `decide` sets the previous record's `unrelated` to `null` when it re-records kept coverage, such as P in C108, into this review's record. Only the invariant "at most one" at `v1.md:714-716` covers it.
  - Fix: name the antecedent, and state the nulling explicitly.
- I tried to break B (C108/C109, `v1.md:1136-1137`): an unedited save that keeps P; F cleared, which drops only F; a count increase on a partly covered line; an offer change through C99–C102. All come out consistent with R5 (`v1.md:694-733`). **Could not refute.**
- I tried to break C:
  - `c5d6e7` is now `no_create_multi` with the comment (`v1.md:871-884`, `:910-913`).
  - C19's condition (`v1.md:1063`) correctly isolates R2 as the cause of the abort, since `no_create_multi` allows `m` and both identities are unclaimed in `Waehrungskonto` EUR.
  - C110 (`v1.md:1138`) adds the `a` → exit 5 case.
  - The account history is plausible under 0005 §7's "or the entry Autobook created for its first side" (`0005:1133-1135`). The human still has to confirm it, as the brief says.
  - **Could not refute.**
- I tried to break D:
  - The sentence at `v1.md:699-703` is there.
  - C111/C112 (`v1.md:1139-1140`) use `6f2e88`, which is `full` and is not an automatic trade match, so R1's exception cannot rescue `a` plus `u`.
  - **Could not refute.**
- I tried to break A's fixtures:
  - The C103 variant (`v1.md:1131`) has `-12,00 EUR` plus `10,20 GBP @@ 12,00 EUR`, which balances by weight.
  - The ID `m4c6e8a0b2d39` is 12 hex digits and distinct from `3a4b5c`'s.
  - C104/C105/C106 match the brief.
  - C97 (`v1.md:1125`) now records `fx_confirmation` and `fx_offered` `true`, and E5's prose for `3a4b5c` has the `@@ 80,00 EUR` price (`v1.md:1026-1028`).
  - The R3 member table (`v1.md:534-535`) and the JSON example (`v1.md:499`) carry `fx_offered`.
  - **Could not refute.**
- Observation only, outside this round's edit scope: two FX candidate fixtures carried over from v5 are still shown without a price, and the brief froze them:
  - E5's `2c3d4e` candidate (`v1.md:1010-1012`: −80,00 EUR / 68,40 GBP);
  - E1's `8c01d2` / `e93f05` entry (`v1.md:821-827`).
  
  Whoever writes the #32 and #194 conformance fixtures will need to add a price or trading-account postings, as the brief did for `3a4b5c`. I'm not raising this as a defect of this patch.

## The verdict

- I found nothing in `check-gates.json` that overstates the result. It reports `overall: fail` (the C4-ci docs red, explained above) and C4-verify `unverifiable`, and it does not claim red→green.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review: review-file spec v1 (issue 198)

**Attacker-reachable inputs this diff touches:** none at runtime. The patch only changes documentation: `docs/design/README.md`, the new `docs/design/specs/README.md` and the new `docs/design/specs/review-file/v1.md`. No code, test, dependency or config changes. But v1 is a *normative* contract for the parser (#194) and the renderer (#32). It covers threat-model input 5, "the review file as handed back" (`.oss-scanner/threat_model.md:490-492`), and the memo text that gets echoed into that file (input 1). So I reviewed the spec text as the attacker would, to see whether a parser or renderer built faithfully to it would break a "What must hold" property.

## What I checked (no finding)

- **The file's structure comes from the record, not from echoed text.** The offer, `fx_offered`, the candidate set and the read-only fields all come from `reviews.baselines`. They are never read from a comment, the account column or the description (`v1.md:142-145`, `v1.md:187-192`, `v1.md:299-308`, `v1.md:523-526`). So a memo-derived narration that pretends to be a `#` comment or a status cannot change what `decide` records. A forged candidate line either duplicates a real ID, which aborts under §12, or carries an ID the record lacks, which also aborts (`v1.md:305`). The escaping of echoed text is explicitly deferred to #32/#196 (`v1.md:61`, open question 5 at `v1.md:1158-1159`). Under the reviewer protocol that deferral is settled.
- **Approval binds to what was shown.** `approved` refers to the record's `shown`, which is never recomputed at `decide` (`v1.md:560-570`). An entry recorded in `shown` without a line makes `decide` abort `a`/`m` (`v1.md:546-552`). An empty set is kept distinct from no set (`v1.md:603-613`). A destination the user typed over that changes the searches leaves `approved` null (`v1.md:572-601`). Together these close the "approval binds to an entry the file never showed" path.
- **Double-booking and the `m` rules.** `m` is barred on kind `e`, on destination-only lines, on indistinguishable (count > 1) lines and under `no_chosen_match` / `evidence_only`. Two `m` on one canonical identity abort, and `decide` re-checks `m` under the writer lock (`v1.md:310-342`, `v1.md:398-418`). No path lets the parser pick between candidates.
- **Money.** `amount_cents` is an integer. Non-cent amounts are an exact decimal string `units`, explicitly "never computed through a float" (`v1.md:476-482`, `v1.md:530-538`). Every shown amount carries its currency, or `(split)` with per-currency posting lines (`v1.md:251-297`).
- **No-create / evidence-only rows.** `a` aborts whatever the account column says (`v1.md:745-750`, R5 `v1.md:650-653`), so none of these rows can be turned into a create.
- **"Unrelated" judgement.** It records nothing in the ledger and does not change status or claims (`v1.md:660-663`). A judgement kept but not shown (`v1.md:707-724`) can only cause a closing-balance assertion to be *run* instead of deferred. If the user was wrong, that assertion fails loudly (exit 6). It does not cause a silent booking.
- **Privacy.** The examples use synthetic names only (Muster…, Zeta Markt). There are no IBANs, real memos or credentials. The spec says nothing about the model adapter, logs or remote backends.
- **The patch's test.** None is needed: the patch is documentation only. The C4 `docs` failure in `gate-logs/C4-ci.log:124-129` is a broken-link check on `docs/design/README.md:23-24`. That belongs to the gate, not to security.

## Findings

- **Informational (deferred, settled):** `docs/design/specs/review-file/v1.md:1295-1307`. The input is the user's saved file, which is trusted, but the risk is a misreading. On an automatic trade match, the record does not store which line was the proposed match, so re-reading the same file (`decide` then `apply --from`) "can ... read a create where the user meant the match". A parser that implements that reading would be a **Critical** outcome: an entry is written that differs from what the user approved, and a transfer could be booked twice. The spec names it as open and routes both halves to #199. Under the reviewer protocol that deferral is settled, so I am not raising it. It only means #194/#32 must not implement the R1 trade-match re-read before #199 lands.
- **Low (not tagged; no fix requested in this PR):** `docs/design/specs/review-file/v1.md:209-212` and `:1288-1290`. A candidate ID uses only 48 bits of the review fingerprint. If two fingerprints under one row share a prefix, the file gets a duplicate ID, and every parse of every review listing that row exits 5 ("v1 defines no longer form"). The input is narration that a counterparty's memo partly controls. The effect is a denial of review for the whole batch until the user edits the ledger, not a wrong booking, because the duplicate aborts instead of misbinding. I don't think an attacker could exploit this in practice: the fingerprint also covers fields the attacker cannot see, such as the user's account names, and a 48-bit accidental collision is negligible. An example test for #194: two synthetic ledger entries under one row whose fingerprints share their first 12 hex digits should produce exit 5 with the line number, never a match on either.

No NEEDS-HUMAN items: nothing in this diff lets an attacker controlling a statement line, a memo or a review-file edit get an unapproved or altered booking, a float, a leak, or a double booking, beyond what is already deferred to tracked issues.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm the iteration-5 carry-forward and the merged/closed/rejected prior-art check for all three changed paths. The applied diff is confined to the planned files, but the iteration-5 reference and the history behind the synthetic base are not in the supplied snapshot (`brief.md:57–80`, `:95`).
- [ ] C4 Verification (red→green) — Confirm the full gate on a commit tracking both new files and the 0005 fragments against main. The documentation probes went red→green, the tracked-docs scan passed, and the frozen CI red reproduced only with the files untracked. No behavioral test ran for this docs-only change (`gate-logs/C4-ci.log:253–267`, `gate-logs/C4-verify.log:7–10`, `docs/design/specs/review-file/v1.md:1304–1314`).
- [ ] C5 Causal adequacy — Reconfirm that §7 grants `m` per candidate when the candidate supplies the only FX ground. It decides whether a neighboring ordinary candidate can become a chosen match and fixes the contract #32 and #194 will implement (`docs/design/specs/review-file/v1.md:1248–1270`).
- [ ] T5 Judgment — Make the R5 storage trigger unambiguous. “Such a line” can refer to the just-mentioned automatic-trade line that cannot carry a judgement, which would leave an ordinary valid `u` like C99 without a persistence rule (`docs/design/specs/review-file/v1.md:705–715`, `:1127`).
- [ ] Validation — fitness-to-purpose — Decide whether this draft gives #32 and #194 enough to agree on the same saved-file decisions, and confirm E2’s first side could have been applied before the second currency was admitted so C19 tests indistinguishability, not an unreachable state (`docs/design/specs/review-file/v1.md:868–884`, `:1062–1063`, `:1131–1140`).
- [ ] I could not reproduce the second anchor run, against `67232fc`'s 0005. That commit is not in the target checkout: `git cat-file` reports "Not a valid object name 67232fc". This is a missing environment input, not a refutation. That half of criterion (8) rests on build-notes alone, which I was not given. The verdict on that half is provisional.
- [ ] **Point A is only partly carried out. The spec keeps a row-level `m` ground inside `full`, even though A says that ground moves out of item 4.**
- [ ] **R5's replacement rule has an ambiguous pronoun that can be implemented wrongly.**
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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the full gate on a commit tracking both new files and the 0005 fragments against main. The documentation probes went red→green, the tracked-docs scan passed, and the frozen CI red reproduced only with the files untracked. No behavioral test ran for this docs-only change (`gate-logs/C4-ci.log:253–267`, `gate-logs/C4-verify.log:7–10`, `docs/design/specs/review-file/v1.md:1304–1314`).; T5 Judgment — Make the R5 storage trigger unambiguous. “Such a line” can refer to the just-mentioned automatic-trade line that cannot carry a judgement, which would leave an ordinary valid `u` like C99 without a persistence rule (`docs/design/specs/review-file/v1.md:705–715`, `:1127`).; **R5's replacement rule has an ambiguous pronoun that can be implemented wrongly.**; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
