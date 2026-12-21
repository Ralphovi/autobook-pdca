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

Review #198’s draft v1 contract for rendering, parsing and recording review-file candidates, approvals and unrelated evidence, with withdrawal and unverified rows deferred to #199.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the reported merged and closed/rejected prior-art search for both new spec paths and the design index — the supplied one-commit target has no remote history, so it establishes the starting state but cannot corroborate the brief’s history claims (`brief.md:105`, `docs/design/README.md:23`, `docs/design/specs/README.md:20`). |
| C2 Reproduction (red pre-fix) | N/A | This is a new documentation contract, not a behavioral bug. Stashing in the scratch copy removed both spec files and restored “no specification yet”, so the document-presence check went red as expected (`patch.diff:9`, `docs/design/README.md:23`). |
| C3 Change | PASS | The patch stays within the draft and its two indexes. It leaves the ledger format to the writer, identifies the framing owners, and reserves withdrawal and unverified handling for #199 (`docs/design/README.md:23`, `docs/design/README.md:29`, `docs/design/specs/README.md:20`, `docs/design/specs/review-file/v1.md:61`, `docs/design/specs/review-file/v1.md:468`, `docs/design/specs/review-file/v1.md:537`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Require a green harness run with both new files indexed and confirm anchors on the #186 fold — both frozen attempts failed only on unindexed link targets, while the independent indexed docs and spelling run passed with 176 links in 44 files and zero broken. The anchor check passed on the supplied tree, but the behavioral gate ran no test (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`, `brief.md:38`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Define one displayed movement and one `u` outcome when a transfer’s destination search and the settlement screen find the same entry but the source exact search does not — the current rules can show different amounts and both require and forbid accepting the mark, so renderer and parser can disagree and a closing balance can stay deferred (`docs/design/specs/review-file/v1.md:191`, `docs/design/specs/review-file/v1.md:205`, `docs/design/specs/review-file/v1.md:339`, `docs/design/specs/review-file/v1.md:475`). |
| T1 Structure | PASS | The draft metadata, template sections, index status and R1–R6 ordering make the contract and next-revision boundaries discoverable (`docs/design/templates/spec.md:27`, `docs/design/specs/README.md:20`, `docs/design/specs/review-file/v1.md:3`, `docs/design/specs/review-file/v1.md:28`, `docs/design/specs/review-file/v1.md:119`, `docs/design/specs/review-file/v1.md:789`). |
| T2 Shape | PASS | No runtime security path changed, the review-file privacy check remains owned by 0005, and the added examples are synthetic with exact integer cents or decimal strings in the stored shape (`gate-logs/T2-threat-model.log:10`, `docs/design/specs/review-file/v1.md:56`, `docs/design/specs/review-file/v1.md:367`, `docs/design/specs/review-file/v1.md:596`). |
| T3 Runtime | N/A | No executable, dependency, test module or test environment changes. The collection gate explicitly did not collect tests for this patch (`patch.diff:1`, `patch.diff:27`, `patch.diff:53`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The substantive T4 audit is required at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make E2 and C21 consistent with the duplicate screen — the two July 31 entries for `c5d6e7` also match `6f2e88`’s +200 EUR Girokonto leg on July 30, so an independent renderer cannot produce the file used to test the approved set (`docs/design/specs/review-file/v1.md:633`, `docs/design/specs/review-file/v1.md:652`, `docs/design/specs/review-file/v1.md:656`, `docs/design/specs/review-file/v1.md:743`, `docs/design/proposals/draft/0005-beancount-ledger.md:1766`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether #32 and #194 have a sufficiently precise contract after the overlap fixes, including whether the prior-full rejection in E3 can actually become FX-held, whether the displayed-currency/split storage suffices, and which ID prefix wins for an orphan if the hashes differ (`docs/design/specs/review-file/v1.md:176`, `docs/design/specs/review-file/v1.md:425`, `docs/design/specs/review-file/v1.md:593`, `docs/design/specs/review-file/v1.md:666`, `docs/design/proposals/draft/0005-beancount-ledger.md:1425`). |

Evidence and follow-through

- In a disposable copy of the supplied target, the presence/index check exited 1 with the patch stashed and 0 after restore. The unchanged link scanner gave the same two errors as the frozen CI while the files were unindexed. After `git add -N docs/design/specs`, `git ls-files` listed both files and `nox -s docs typos` passed. The full local gate could not install Ruff, mypy, pytest or hatchling offline. The frozen runs show all non-doc sessions green, including 1,969 tests each, but do not show a green full gate (`noxfile.py:126`, `gate-logs/C4-ci.log:99`, `gate-logs/C4-ci.log:130`, `gate-logs/C4-ci.log:228`, `gate-logs/C4-ci.log:259`).
- An independent heading-slug check resolved all 11 proposal fragments and both AGENTS fragments in the supplied tree. Changing one fragment in memory made the check fail. No proposal line citation was present. The named bundle script and independently identifiable #186 fold were not available, so this is evidence for the supplied target only (`docs/design/specs/review-file/v1.md:872`, `docs/design/specs/review-file/v1.md:884`, `brief.md:36`).
- C5 counterexample. A −200 EUR transfer from a settlement account to Girokonto faces a same-day ledger entry posting −25 EUR to the settlement account, +200 EUR to Girokonto and −175 EUR elsewhere. It is not a source exact match, but it is destination evidence and, before closing, deferring settlement evidence. With `?` and `u`, R2 says abort and R5 says record. Pin one candidate line, its displayed amount and what `unrelated` records in a vector (`docs/design/proposals/draft/0005-beancount-ledger.md:1766`, `docs/design/proposals/draft/0005-beancount-ledger.md:3200`, `docs/design/proposals/draft/0005-beancount-ledger.md:3363`). No capability probe or runtime guard is introduced.
- T5 fixture check. Both E2 duplicate entries are only one day from `6f2e88`, and the destination search ignores claims. Either isolate the indistinguishable pair outside that search or show the additional grouped candidate under `6f2e88` and assert its membership and count in C21. The three carry-forward corrections are otherwise present, with C77–C81 covering offer overlap, full-row `s`/`x` with `u`, and the amount-column split marker (`docs/design/specs/review-file/v1.md:638`, `docs/design/specs/review-file/v1.md:658`, `docs/design/specs/review-file/v1.md:783`).
- Prior art and source scope. The path-filtered local log returned one synthetic base commit for the design index and no entries for the two new files. The brief records adjacent merged PRs and rejected #126 iterations, but the tracker evidence and v3 text are not in the supplied inputs, so exact preservation outside the listed amendments was not independently verified (`brief.md:67`, `brief.md:104`, `brief.md:105`). For E3, the proposal allows some FX gate results to change after a ledger `open` edit and preserves rejection across memo revisions, but those rules alone do not demonstrate that the rejected row’s FX disposition is recomputed in that history (`docs/design/proposals/draft/0005-beancount-ledger.md:1188`, `docs/design/proposals/draft/0005-beancount-ledger.md:3083`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 198 (review-file spec v1, review part)

This patch only touches docs, so no test can go red and then green. I attacked the gate evidence, the brief's criteria and the internal consistency of `docs/design/specs/review-file/v1.md`. Every cited line is in `$PDCA_TARGET`.

## The evidence

- **The C4-ci red comes from the environment, not from the patch.** I reproduced it both ways.
  - In both frozen attempts, the only broken links are the two that point *to* the untracked `specs/` files (`gate-logs/C4-ci.log:125-127`, `:254-256`). Every other session passed (`:131-137`).
  - I made a scratch copy of the target, ran `git add -N docs/design/specs`, and then ran `python3 -I .github/docs-check/docs_links.py`. It reported `176 relative links in 44 Markdown files, 0 broken`. Without the new files the count is 42, so `v1.md` and `specs/README.md` were both scanned. `lint_docs.py` reported OK.
  - Criterion (6) still needs a human, because the gate itself never scanned `v1.md`.
- **The criterion (8) checks pass.**
  - No `0005…:NNN` line citation appears in the three touched files.
  - All 11 fragments into 0005 resolve to GitHub heading slugs on this tree, and so do the 2 fragments into AGENTS.md (`v1.md:872-884`). I used my own slug script; the bundle's `check-0005-anchors.py` is not available here.
  - The target's 0005 already has the cross-references the carry-forward cites (`0005:3372`), so this looks like the folded tree. Someone should still confirm that #186 is folded.
- **The ID and money checks pass.**
  - Every candidate ID has 12 hex digits, and every JSON identity and fingerprint has 64.
  - The ULIDs use Crockford's alphabet and have 26 characters.
  - The JSON holds no float. Units are a string (`v1.md:367-371`, C76).
- NEEDS-HUMAN [human] — **C4-ci (`gate-logs/C4-ci.log:125-129`) and C4-verify (`gate-logs/C4-verify.log:10`, exit 77) can't sign off this patch.** C4-ci never ran with the new files tracked, and C4-verify cannot run on a docs-only patch. My scratch rerun shows 0 broken links in 44 files, but that is advisory, not a gate. The human accepts criterion (6) on this evidence or on a harness rerun with the files tracked.

## The fix: inputs that break it

- NEEDS-HUMAN [impl] — **R2 and R5 contradict each other on an entry that is both destination-only and settlement evidence.**
  - R2 (`v1.md:339-348`) says that `u` on a destination-only line "MUST abort, because it is not a candidate of this line in the closing-balance check".
  - R5 (`v1.md:475-477`) makes `u` legal on any line whose entry is in the row's settlement evidence.
  - The settlement screen holds *every* entry that moves the settlement account in the window (`0005:3200-3207`), and that evidence defers the assertion (`0005:3362-3368`). So R2's stated reason is false for such an entry.
  - **Concrete case.** Take E2's row `6f2e88` (`Aktiva:Broker:Verrechnung` → `Aktiva:Bank:Girokonto`, −200,00 EUR, offer `full`). Its window holds a hand-booked entry: `Verrechnung −203,00 EUR`, `Girokonto +200,00 EUR`, `Ausgaben:Gebuehren +3,00 EUR`.
    - The exact search of the source misses it, because −203 ≠ −200.
    - The destination search finds it, so R2 makes it a destination-only line.
    - The settlement screen holds it, so it defers Verrechnung's EUR closing balance.
  - With `?` on the row and `u` on that line, R2 gives exit 5 and R5 records it under `unrelated`.
  - The amount column also has two readings. R1 `:191-192` says the searched account of a destination-only line is the destination account, which gives `200,00 EUR`. R1 `:202-209` says a line the settlement screen holds shows its movement in the settlement account, which gives `-203,00 EUR`. So #32 and #194 can disagree on the read-only compare (`:247-251`).
  - It is also undetermined which searched account the `unrelated` entry is stored under (`:511-514`).
  - R2's tie-break at `:350-352` only covers the exact search together with the destination search. No case covers this overlap: C20, C21 and C80 use separate lines.
  - **Fix:** add a precedence rule (settlement-screen membership decides both the `u` legality and the amount column, or the other way round), plus one case.
- NEEDS-HUMAN [impl] — **E3 does not say whether the source accounts are single-currency, yet C49 checks the offer that `review-file` derives from that.**
  - C49 (`v1.md:755`) requires `review-file` to record `no_create` for `77b3c5`.
  - E3's prose (`v1.md:663-670`) states that offer outright, but never says that `77b3c5`'s source account is single-currency. Under *Conventions* (`:105-107`), that fact alone decides between `no_create` and `no_create_multi`.
  - E5 does state it for its rows (`:690-701`).
  - A test written from E3 alone cannot derive the expected output. **Fix:** name `77b3c5`'s source account in E3 and say it is single-currency.
- NEEDS-HUMAN [human] — **A file that `review-file` itself wrote aborts after the most natural edit.**
  - R5 `:520-523` says `review-file` writes `u` on a line that a judgement in force covers.
  - R5 `:492-493` says `a` with `u` aborts outside R1's automatic-match case. R1 `:259-260` likewise bars `m` while any `u` stands under the row.
  - **Case:** a `full` row whose settlement-evidence line was judged unrelated in an earlier review is shown again with `u` already written. The user types `a`, and the parse exits 5 until they clear the `u` they never typed. The same happens to `m` on a no-create row whose other exact candidate already holds a judgement.
  - The rule is consistent and fails loudly, so it is not a correctness defect. Still, no case pins it, and a create ends the deferral anyway (`0005:3369-3371`). Whether the redundant `u` should abort or be ignored is a UX choice for the human.

## The verdict

- I attacked the parts the carry-forward asked to fix, and could not refute them:
  - R1's offer table now gives a rule-excluded or FX-held row with deferring evidence a no-create offer (`v1.md:129-145`, R6 `:542-547`, C77/C78);
  - `x` or `s` with `u` on a `full` row is pinned (`:486-493`, C80);
  - the `(split)` amount-column form has an inline example and a compare rule (`:215-233`, C73/C81).
- I also checked every case that brief criterion (4) requires, and all are in the table:
  - point 1: C56, C57, C58;
  - point 2: C67;
  - point 3: C69;
  - point 4: C70, C71, C72;
  - kept from v3: C4, C5, C10, C11, C16–C19, C40, C49, C63, C65, C74.
- In the README, criterion (2) holds:
  - the paragraph drops "no specification yet" and the old ordinals;
  - it still defers the ledger format to the writer;
  - it links both the index and the spec (`docs/design/README.md:23-31`).
- One claim the reviewer would rationalise: that settled point 4 plus the R2 text cover every display case. They do not; see the R2/R5 overlap above.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue 198, review-file spec v1

**Attacker-reachable inputs this diff touches: none in code.** The patch is three Markdown files (`docs/design/README.md`, `docs/design/specs/README.md`, `docs/design/specs/review-file/v1.md`); nothing built reads untrusted input differently after it. It is, however, the normative contract for the **review-file parser** (threat model, *Components that matter most* no. 2) and for untrusted input no. 5, *the review file as handed back*. That component is designed only, so per *Known gaps* ("Little is built yet") I read the spec as a design and rate what it would let a conforming implementation do. Severity labels are the threat model's. Paths are relative to `$PDCA_TARGET`; `v1.md` is `docs/design/specs/review-file/v1.md`, `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **High (design): an approval can bind to an entry the file never showed, which lets a transfer be booked twice.** `v1.md:445-447` makes the approved candidate set "this record's `shown`: what the user saw", and `a` on a `full` row records a create over all of it. Nothing in v1 requires every entry in `shown` to be on a candidate line.
  - **Where the gap is.**
    - `v1.md:123-146`: the R1 table is the list of rows under which `review-file` MUST write candidate lines. A single-currency, non-settlement row that §7's amount-independent transfer screen queues ("transfer amounts disagree") is not in it. Yet 0005 gives every row that screen's baseline (`0005:1316-1317`), and v1's own JSON example carries `shown.transfer` (`v1.md:407`).
    - `v1.md:865-867`: *Left open* says outright that v1 does not require candidate lines for a transfer row queued on a destination-search hit.
    - `v1.md:364-366`: a row is keyed in `baselines` when it "has a screen baseline", whether or not it shows lines.
    - `v1.md:255-256`: the abort for a missing candidate line protects only lines the record holds in `lines`, not an entry that is in `shown` with no line.
  - **Input and who controls it.** The ledger entries a screen finds: an entry Autobook created from the other account's statement line, or one the user booked by hand (threat model: *Accident*, *The ledger's other writers*). No hostile party is needed.
  - **What goes wrong.** A conforming `review-file` records the entry in `shown` and displays only the row line. The user types `a`. `decide` records `approved.decision` `create` over the unseen entry. Apply's duplicate screens then pass the create for exactly the entries it was "approved over" (`0005:1310-1316`; §10.3 step 3, `0005:1765-1772`), so the second side of the transfer is created. That breaks *No transfer is booked from both statements*; the user's `a` is not an approval of what was shown.
  - **Test that shows it (synthetic).** Row `f1a2b3` on `Aktiva:Bank:Girokonto`, `98,00 EUR`, memo `UEBERTRAG`, queued "transfer amounts disagree" because an entry Autobook created from an `Aktiva:Bank:Tagesgeld` line posts `105,00 EUR` to `Aktiva:Bank:Girokonto` inside the window. The review record holds `"lines": []` and `"shown": {"transfer": [{"account": ["Aktiva","Bank","Girokonto"], "entries": [{…, "count": 1}]}]}`. The file holds the row line and no candidate line. Save it with `a`. A safe spec gives either a file that must contain `f1a2b3.e<12 hex>` or exit 5; v1 as written accepts it and records a create over that entry. No case covers it: C10 and C21 are both paths where the line is shown.
  - **Fix the builder can make.** State the invariant in R1 or R3: every entry in any member of a row's `shown` is on exactly one candidate line of that row, and `review-file` MUST NOT record in `shown` an entry it writes no line for. Add the amount-independent-screen row to R1's table (or say the table is not exhaustive). Add two cases: what `review-file` writes and records for the row above, and `a` on a row whose record holds a `shown` entry with no line → exit 5. This closes the hazard whichever way the left-open question at `:865-867` is later answered.

- **Low: the stored form of a non-cent line amount is undefined, on the read-only compare path.** `v1.md:430-431` holds such an amount as `units`, "like such a posting amount"; `v1.md:368-370` defines `units` as "a decimal string exactly as the ledger states it". A line amount is a net movement, a sum of postings, so the ledger states no such string.
  - **Example.** A hand-written entry with `10.005 EUR` and `0.0050 EUR` in the searched account: is `units` `"10.0100"`, `"10.01"` or `"10.010"`? The renderer (#32) and the parser (#194) compare this value with the amount column (`v1.md:248-251`).
  - **What goes wrong.** If they disagree, an unedited file exits 5. That is loud, hence Low. The risk worth naming is the shortcut: normalising through a float or a quantise, which the *Money* rules forbid.
  - **Suggested fix.** One sentence giving the canonical form (exact `Decimal` sum, no exponent, a fixed rule for trailing zeros) and a case beside C76. Not tagged for a human; fold it in if the patch is rebuilt anyway.

## Checked, no finding

- **Echoed text.** A candidate line's description is the entry's narration. For an entry Autobook created that is counterparty text, and the OFX profile keeps line breaks in memos (`0005:340-342`). v1 neither compares nor escapes it (`v1.md:251`, `:805-806`). Escaping is deferred with named owners (#32, #194, #196) at `v1.md:61` and is binding in the brief (settled point 9), so I do not raise it. The structure v1 does add fails closed on a forged line: an unknown candidate ID, a duplicate ID and an incomplete candidate group all exit 5 (`v1.md:253-256`; C4). For #196: the escaping rule has to cover narrations on candidate lines, not only the statement memo on row lines, and it needs the abuse cases the threat model lists as an open gap.
- **Memo text or an edit cannot change what a row offers.** The parser takes the offer from the review record, never from a `#` comment or the account column (`v1.md:110-114`, `:148-153`). C51, C52 and C60 are the hostile-path cases (account typed over, comment deleted), not only the friendly path.
- **A match binds to the full identity and fingerprint the record holds.** The 12 hex digits only select the line (`v1.md:440-447`); `decide` re-checks the chosen-match conditions under the writer lock (`v1.md:266-273`), as `0005:3263-3268` requires. One line standing for several entries refuses `m` (C17, C19); two `m` on one entry abort (C2).
- **Money.** `amount_cents` is an integer, `units` a decimal string, "no amount is ever a float" (`v1.md:366-371`; C76). The JSON example holds integers only.
- **Privacy.** Every fixture is synthetic (`MUSTERMARKT`, `ZETA MARKT`, `MUSTER ENTGELT`, `KAUF MUSTER ETF`, generic account names, made-up ULIDs and hashes). I found no IBAN, creditor ID, bank or employer name, or credential. `reviews.baselines` holds accounts, dates, amounts and hashes: no memo, narration or paperless data, and nothing in the spec sends any of it to a model backend or a log.
- **12-hex prefix collision.** It gives a duplicate ID and a loud abort. The spec lists it as left open (`v1.md:868-870`). Forcing one needs the user's own account names, which go into the fingerprint. Low, already recorded, not raised.
- **A row whose state changed after the review was written.** 0005 re-proposes it with a new revision when the gate result changes and runs the gate again at `decide` and `apply` (`0005:1149-1153`), and v1 leaves the stale-review refusal to 0005. Re-deciding a row an earlier `decide` rejected is routed to R4 (`v1.md:501-503`), which is #199's. For #199: R4 also has to cover a row rejected through a *different* review file while this one is still valid; otherwise the frozen `full` offer would accept `a` or `m` on it.
- **Match or create on `a`.** From the lines v1 requires, the user cannot tell whether `a` confirms an automatic trade match (books nothing) or creates over the one shown candidate (books an entry). The parser can, from staging. The proposal-method hint that would show it is #32's by the scope table (`v1.md:60`), so this is a note for #32, not a finding here.
- **Gate evidence.** T2 passing with "no security-relevant path touched" is right for a docs-only patch; the threat model describes code. C4-ci is red only on the two links from `docs/design/README.md` to the new, untracked files (`gate-logs/C4-ci.log:125-126`, `:254-255`), which the brief calls environmental; that run scanned 42 files and never read `v1.md`. As a side check I computed the heading slugs for the 13 fragment links `v1.md` makes into 0005 and `AGENTS.md`: all resolve. I did not re-run `docs_links.py` with the files staged, since the target is read-only to me.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the reported merged and closed/rejected prior-art search for both new spec paths and the design index — the supplied one-commit target has no remote history, so it establishes the starting state but cannot corroborate the brief’s history claims (`brief.md:105`, `docs/design/README.md:23`, `docs/design/specs/README.md:20`).
- [ ] C4 Verification (red→green) — Require a green harness run with both new files indexed and confirm anchors on the #186 fold — both frozen attempts failed only on unindexed link targets, while the independent indexed docs and spelling run passed with 176 links in 44 files and zero broken. The anchor check passed on the supplied tree, but the behavioral gate ran no test (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`, `brief.md:38`).
- [ ] C5 Causal adequacy — Define one displayed movement and one `u` outcome when a transfer’s destination search and the settlement screen find the same entry but the source exact search does not — the current rules can show different amounts and both require and forbid accepting the mark, so renderer and parser can disagree and a closing balance can stay deferred (`docs/design/specs/review-file/v1.md:191`, `docs/design/specs/review-file/v1.md:205`, `docs/design/specs/review-file/v1.md:339`, `docs/design/specs/review-file/v1.md:475`).
- [ ] T5 Judgment — Make E2 and C21 consistent with the duplicate screen — the two July 31 entries for `c5d6e7` also match `6f2e88`’s +200 EUR Girokonto leg on July 30, so an independent renderer cannot produce the file used to test the approved set (`docs/design/specs/review-file/v1.md:633`, `docs/design/specs/review-file/v1.md:652`, `docs/design/specs/review-file/v1.md:656`, `docs/design/specs/review-file/v1.md:743`, `docs/design/proposals/draft/0005-beancount-ledger.md:1766`).
- [ ] Validation — fitness-to-purpose — Decide whether #32 and #194 have a sufficiently precise contract after the overlap fixes, including whether the prior-full rejection in E3 can actually become FX-held, whether the displayed-currency/split storage suffices, and which ID prefix wins for an orphan if the hashes differ (`docs/design/specs/review-file/v1.md:176`, `docs/design/specs/review-file/v1.md:425`, `docs/design/specs/review-file/v1.md:593`, `docs/design/specs/review-file/v1.md:666`, `docs/design/proposals/draft/0005-beancount-ledger.md:1425`).
- [ ] **C4-ci (`gate-logs/C4-ci.log:125-129`) and C4-verify (`gate-logs/C4-verify.log:10`, exit 77) can't sign off this patch.** C4-ci never ran with the new files tracked, and C4-verify cannot run on a docs-only patch. My scratch rerun shows 0 broken links in 44 files, but that is advisory, not a gate. The human accepts criterion (6) on this evidence or on a harness rerun with the files tracked.
- [ ] **R2 and R5 contradict each other on an entry that is both destination-only and settlement evidence.**
- [ ] **E3 does not say whether the source accounts are single-currency, yet C49 checks the offer that `review-file` derives from that.**
- [ ] **A file that `review-file` itself wrote aborts after the most natural edit.**
- [ ] **High (design): an approval can bind to an entry the file never showed, which lets a transfer be booked twice.** `v1.md:445-447` makes the approved candidate set "this record's `shown`: what the user saw", and `a` on a `full` row records a create over all of it. Nothing in v1 requires every entry in `shown` to be on a candidate line.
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
- [ ] T5 Judgment — Confirm the merged and closed/rejected prior-art search by each affected path before adopting the draft — the brief records the search, but the one-commit target has no remote or historical refs to corroborate it (`brief.md:105`, `patch.diff:1`, `patch.diff:27`, `patch.diff:53`).
- [ ] The gate row C4-ci is red only because the harness applies new files untracked. Clearing it needs a gate re-run with the files tracked, or a human override at sign-off. I confirmed the green in a scratch copy, but that run is not the gate.
- [ ] Nothing in the target tells me whether #186's edits to 0005 are folded in. The brief requires the anchor check to be re-run on the folded tree after #186, and that re-run is still open.
- [ ] **High if built as written (a trade booked twice); design gap, unconfirmed.** `docs/design/specs/review-file/v1.md:258-283` with the record shape at `docs/design/specs/review-file/v1.md:394-398`.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Require a green harness run with both new files indexed and confirm anchors on the #186 fold — both frozen attempts failed only on unindexed link targets, while the independent indexed docs and spelling run passed with 176 links in 44 files and zero broken. The anchor check passed on the supplied tree, but the behavioral gate ran no test (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`, `brief.md:38`).; C5 Causal adequacy — Define one displayed movement and one `u` outcome when a transfer’s destination search and the settlement screen find the same entry but the source exact search does not — the current rules can show different amounts and both require and forbid accepting the mark, so renderer and parser can disagree and a closing balance can stay deferred (`docs/design/specs/review-file/v1.md:191`, `docs/design/specs/review-file/v1.md:205`, `docs/design/specs/review-file/v1.md:339`, `docs/design/specs/review-file/v1.md:475`).; T5 Judgment — Make E2 and C21 consistent with the duplicate screen — the two July 31 entries for `c5d6e7` also match `6f2e88`’s +200 EUR Girokonto leg on July 30, so an independent renderer cannot produce the file used to test the approved set (`docs/design/specs/review-file/v1.md:633`, `docs/design/specs/review-file/v1.md:652`, `docs/design/specs/review-file/v1.md:656`, `docs/design/specs/review-file/v1.md:743`, `docs/design/proposals/draft/0005-beancount-ledger.md:1766`).; **R2 and R5 contradict each other on an entry that is both destination-only and settlement evidence.**; **E3 does not say whether the source accounts are single-currency, yet C49 checks the offer that `review-file` derives from that.**; **High (design): an approval can bind to an entry the file never showed, which lets a transfer be booked twice.** `v1.md:445-447` makes the approved candidate set "this record's `shown`: what the user saw", and `a` on a `full` row records a create over all of it. Nothing in v1 requires every entry in `shown` to be on a candidate line.; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
