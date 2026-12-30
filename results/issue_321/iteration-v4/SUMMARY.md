# Result — issue 321 / spec-recovery-kept-state

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: `docs/design/specs/recovery/v1.md` is added with the draft's R1 to R6, and:
  1. **The text is the draft's**, except for the changes below. `build-notes.md` holds the output of `diff` between the draft and the new file, each hunk with the criterion it belongs to or its reason.
  2. **R7 and R8 are placeholders**: each heading stands with one sentence that names what it will specify and that a later change adds it. *Motivation*, *Scope* and *Conventions* say the same. No linter checks a reference inside a document, so `build-notes.md` lists **every mention** in R1 to R6 of R7, R8, a sub-heading of them (R7.1, R8.1 to R8.3), one of R7's rows (M02 to M24, M12d, M14a, M16a: the draft has them in R1 and in R6, *Never in the kept file*) or a test that only #322 adds, with what became of it. A mention of a row or a sub-heading that does not exist yet is put in words, or says that #322 adds it.
  3. **Own entry (R4, R6).** The rule, and what it does not touch:
     - **What is exempt:** a **created** row S whose entry is its own write as R3 defines it (exactly one entry with its proposal ID, and that entry passes the row's create read-back). That entry is never a *possible entry* of a lost entry of another row R (R6). So it does not make R hold S, neither by standing in S's own searches nor otherwise.
     - **What still holds S:** the entry of R while it is located (so two creates of one batch, account and amount hold each other, CS9: each finds the **other's** entry); R's lost entry as it was **booked**; any other possible entry in S's searches; and S as a possible counterpart of R.
     - A **matched** row is not exempt: it writes nothing, and its entry "stays in its own baselines" (`0005:3739`).
     - **This is a new decision, for sign-off.** `0005:3734-3738` leaves a row's own verified created entry out of the screens searched for **that row**. It does not speak of a hold that another row's lost entry gives. The specification lists it under "Chosen for v1, to confirm" with the reason: S's entry carries S's ID and passes S's read-back, so it is accounted for by S and cannot be R's as well. R's hold is not released; it only does not reach through that entry.
     - R4's "before R3 leaves anything out" is reworded to agree.
     - **Tests** (Checking and Savings are sources, Groceries an expense account; `c1` of batch B and `d1` of batch B2 are `unverified`, both of one day; the owned file has changed, so the file rule rules nothing out in it; then `resolve B2 --keep-current`):
       1. `c1` Checking −10.00 to Groceries, `d1` Savings −25.00 to Groceries; the user deletes `c1`'s entry: `d1` becomes `applied`.
       2. As 1, but the user has also changed the narration of `d1`'s entry: `d1` becomes `applied`.
       3. `c1` a transfer from Checking to Savings, `d1` Savings +9.90 from an income account; `c1`'s entry deleted: `d1` stays `unverified` as a counterpart, since Savings is in `c1`'s `moved_accounts`.
       4. `c1` and `d1` both Checking −10.00 to Groceries; `c1`'s entry deleted: `d1` stays `unverified`, held by `c1`'s entry as booked.
       5. As 1, but `d1` is a match to a hand-written entry in a file that has changed: `d1` stays `unverified`.
  4. **Width of a lost match (open question 6): decided, for sign-off.** The wide hold is the rule of this specification. Until `apply-in` is changed, two documents divide it, and the text says so:
     - **`resolve`, `--reject` and `decide`** follow R6 from the start.
     - **`apply`** follows `ai` W23 as it stands, with "Nothing else waits" (`ai:848`). For `apply`, `apply-in` governs, so #38 has one rule at a time.
     - FP2, FP3 and R6's *Observable* are marked as pending the change of W23, and *Conformance* says that a pending test is not required yet. *Open questions* 6 becomes the record of this decision and names the issue that widens W23 (*Open questions* below, 1).
  5. **Conformance** holds what the tests here use: the setups J, U, V, L and S; the kill points; the edits **save** and **meta-edit**; and the tests JT, EV, RT, CS, RA and FP with those of criterion 3. The setups P and C and the edits **plugin-edit** and **path-edit** serve R7's and R8's tests alone: #322 adds them. *Requirements to tests* has rows for R1 to R6 only and names only tests that exist here. Where the draft names one that comes with #322 (DT1 to DT8, T06a, T08-rec, KP6, RS19 to RS21, RS23, RS37), the row says that #322 adds a test.
  6. **Open questions** keeps the draft's questions that belong to R1 to R6 and to what exists today (staging columns, `preimages.kind`, a durable commit, a lost store). `build-notes.md` lists those left for #322, with their text.
  7. **Every delegated question has an answer.** `build-notes.md` maps each item below to its requirement and its test, or to a numbered open question. An item without either is a gap: Do stops and reports it.
     - From `0005:2409-2416`: the fields of the journal (R1; JT1, JT2, JT5) and of the evidence (R2; EV1, EV2); what a retry leaves out, with unique resolution, the fingerprint after a reapproval and rejected siblings (R3; RT1 to RT9); the commit set (R4; CS1 to CS11); what a reapproval replaces and which destination governs (R5; RA1 to RA5); the footprints (R6; FP1 to FP7).
     - From `ai`, *Not decided* (`ai:5443`): an entry edited that keeps its identity (R6, first state); a copy that alone keeps it (open question 7; it has no test in the draft, so add one); a lost entry changed in its amount, its account, or into a transfer neither row shows (R6, *possible* and *counterpart*; FP2 has the amount only, so add the other two); and what the evidence takes from the journal (R2).
     - From `ai:320-323`: whether the accounts approved in a reapproval are added to `moved_accounts`. The draft's R5 has the field "kept", so they are not. The text says so in words, with the reason: a reapproval writes no entry.
  8. The index lists the specification as v1, draft, and the front matter has `tracking-issue: "#321"`. `git status --porcelain --untracked-files=all` shows the two files only.
  9. `nox -s gate` passes in a scratch clone with both files in the Git index. `build-notes.md` holds the commands and the end of the log.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/README.md docs/design/specs/recovery/v1.md)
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

Review the draft recovery v1 contract for what interrupted ledger batches retain, how they retry, and when they release holds.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | #321 defines the recovery state that must survive a crash and leaves the automatic recovery table and full resolve contract to #322. The delegated decisions are present in R1–R6. `brief.md:11`, `docs/design/specs/recovery/v1.md:18`, `docs/design/specs/recovery/v1.md:762` |
| C2 Reproduction (red pre-fix) | PASS | The promised document-absence check returned 1 with the patch stashed and the nonempty-file check returned 0 after restore. The base already passed docs and spelling, so this establishes the missing contract only. `brief.md:39`, `docs/design/specs/README.md:23` |
| C3 Change | NEEDS-HUMAN | Confirm draft fidelity and prior art for both affected paths before sign-off. The two-file scope matched locally, but the single-commit snapshot cannot establish merged or closed/rejected work by path, and the archived-draft comparison and delegation map are outside the review bundle. `brief.md:13`, `brief.md:33`, `brief.md:51`, `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:12` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the indexed docs and spelling reruns plus frozen CI suffice for this design round. The sole frozen failure reproduced with the new file unindexed and cleared when staged. The full local gate stopped at Ruff dependency resolution, and the behavioral oracle exited 77 because the cases are prose. `gate-logs/C4-ci.log:158`, `gate-logs/C4-ci.log:319`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:785` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Specify what the first keep-current resolution persists when that very run invalidates the approval. R2 says the initial flag is true and R5 requires false, so a retry could reuse the invalidated approval after the gate or configuration reverts. `docs/design/specs/recovery/v1.md:341`, `docs/design/specs/recovery/v1.md:363`, `docs/design/specs/recovery/v1.md:586` |
| T1 Structure | PASS | The draft has a discoverable index entry, parseable journal examples, and 63 unique conformance case IDs. R7 and R8 have one placeholder sentence each, preserving the split with #322. `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:103`, `docs/design/specs/recovery/v1.md:762`, `docs/design/specs/recovery/v1.md:843` |
| T2 Shape | PASS | The two-path patch is confined to the draft contract and its index. The threat-model gate found no security-relevant path touched. `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:7`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This slice supplies proposed behavior and conformance cases. Neither changed path contains runtime code, a dependency change or a test module. `docs/design/specs/recovery/v1.md:785`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The gate deferred the audit to its required publish-time rerun. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Assign the W23 widening before #38 implementation and confirm the review-file follow-up. The writer and automatic recovery use current W23 while attended resolution uses R6, and current G1 can refuse a file whose rows R4 would reject together. `brief.md:62`, `docs/design/specs/recovery/v1.md:719`, `docs/design/specs/recovery/v1.md:1025`, `docs/design/specs/review-file/v1.md:902` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the wide lost-match hold and the own-write exemption together. A lost match can delay unrelated hand-written matches across accounts and dates, while a uniquely verified create with a live claim escapes that route only. Booked entries and possible counterparts can still hold it. `docs/design/specs/recovery/v1.md:692`, `docs/design/specs/recovery/v1.md:941`, `docs/design/specs/recovery/v1.md:981` |

### Independent checks

- The disposable target matched the brief's base and the supplied patch. The applied tree changed exactly the two stated paths. Local history for those paths showed only the synthetic base commit for the index and no entry for the new recovery file. The brief records four archived issue #302 attempts and reports no open PR. The supplied evidence does not establish a path-based closed/rejected search. `brief.md:8`, `brief.md:51`
- The staged rerun of `nox -s docs typos` passed, with 262 relative links checked and zero broken. The unindexed rerun reported the same single broken link as both frozen attempts because the scanner builds its input from `git ls-files`. Both frozen attempts also passed formatting, lint, types, licensing and spelling, with 3,520 tests passing and 15 deselected each time. The review restored the original index and patch state. `.github/docs-check/docs_links.py:291`, `docs/design/specs/README.md:23`, `gate-logs/C4-ci.log:132`, `gate-logs/C4-ci.log:163`, `gate-logs/C4-ci.log:293`, `gate-logs/C4-ci.log:324`
- The R2/R5 conflict is reachable on the first attended resolution after K4. Change an input so that W27 computes a different gate result, then resolve with `--keep-current`. The row becomes `unverified` in that run. Conformance should require the same transaction to persist `approval_valid=false`, and should require a reapproval even if the gate later returns to its former result. RA2 starts with an already-unverified row and exercises a changed memo. `docs/design/specs/recovery/v1.md:292`, `docs/design/specs/recovery/v1.md:895`, `docs/design/specs/apply-in/v1.md:633`, `docs/design/proposals/draft/0005-beancount-ledger.md:2379`
- The symptom-guard check found no added capability probe or runtime fallback. The draft specifies evidence and state transitions for crash recovery and attended decisions. `docs/design/specs/recovery/v1.md:242`, `docs/design/specs/recovery/v1.md:600`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: spec-recovery-kept-state (iteration 4)

`rec` = `docs/design/specs/recovery/v1.md`, `ai` = `docs/design/specs/apply-in/v1.md`,
`rf` = `docs/design/specs/review-file/v1.md`, `0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **R6 drops W23's "as if it still had its `autobook-id`" rule, so for one lost entry its hold is narrower than the W23 it says it widens** (`rec:616-617`, `rec:689-690`).
  - **The rule.** `ai:823-826` ends the bullet on entries that may be the lost one with: "For this check the transfer screen shows an entry that may be the lost one as if it still had its `autobook-id`." R6 cites *A lost entry* for *Booked* and *Counterpart*, but not for *Possible*, and the rule appears nowhere in `rec`. It matters because the amount-independent transfer screen finds only entries that Autobook created (`0005` §7, *A booked side whose amount differs*). Once the ID is gone, a possible entry is in no such screen.
  - **Failing case.** `c1` (batch B, Checking −10.00 to Groceries) and `d1` (batch B2, Savings +9.90 from an income account) are both `unverified`, same day. The user removes the `autobook-id` of `c1`'s entry and changes its postings to Checking −10.00 / Savings +10.00. Then `resolve B2 --keep-current` runs.
  - **By R6's text nothing holds `d1`.** *Booked* is Checking/Groceries. The exact search for +9.90 does not find +10.00. The transfer screen skips an entry without an ID. It is no *counterpart* either: `c1`'s `moved_accounts` lacks Savings, and `d1`'s postings do not move Checking. So `d1` becomes `applied`, beside an entry that may already book the same movement.
  - **W23 would queue it**, since the entry still moves Checking by `c1`'s amount and so counts as possibly the lost one. R6 would also hold `d1` if the ID had stayed on (*Current*).
  - **The tests miss it.** This is the delegated case "into a transfer that neither row shows" (`ai:5443` on, criterion 7). FP10 (`rec:910`) uses +10.00 against +10.00, which the exact search finds. "The footprint below adds to W23" (`rec:604-606`) may be meant to import the rule, but it does not say so for `resolve`.
  - **Fix.** State the rule under *Possible*, and add a variant of FP10 with unequal amounts.

- NEEDS-HUMAN [impl] — **`rec` and `rf` require opposite results for the same `x`, and the text does not say which governs** (`rec:723-726`, `rec:1025-1027`).
  - **What `rec` says.** `decide` follows R6 "from the start", and CS13 (`rec:892`) requires `decide` to reject two rows of different batches.
  - **What `rf` says.** G1 requires exit 5 where rows hold each other "from another batch", or through an edited or lost entry (`rf:902-909`). Its conformance cases require this: C172 (`rf:2463`) and C220, *with a second row* (`rf:2492`).
  - **Failing case (C172).** Two creates of −64,30 on one account in one batch hold each other. The user edits one entry's amount to −64,50 and marks `x` on the other row. `rf` requires exit 5 with nothing recorded. By R4 the edited entry still holds as booked (`rec:517`), so both rows are rejected, exit 0.
  - **Failing case (C220).** The match's entry is lost and holds a create in one direction. `rf` requires exit 5. R4 rejects the match alone (`rec:516`).
  - **Why the current text is not enough.** For W23 the document says which text governs until the change and marks the affected tests **pending**. For G1 it says only "Both are to be revised". G1 calls its own rule provisional (`rf:922`), but C172 and C220 stay required, so no `decide` can pass both suites.
  - **Fix.** Say in R6 or in the gap entry that R4 replaces G1's exit 5 for these links, and name C172 (its edited variants) and C220 (second row) as superseded.

## Evidence

- **C4-ci red: confirmed as the allowed artifact.** The frozen log has one finding, `docs/design/specs/README.md:23: broken link: recovery/v1.md`, and one failed session, `docs`. In a scratch copy with both files staged, `docs_links.py` reports 0 broken links and `lint_docs.py` passes. I did not re-run the full `nox -s gate`; the frozen log shows its other sessions green (3520 tests passed).
- **C4-verify (exit 77) proves nothing about behaviour.** The patch ships prose cases only, as the brief expects. There is no executable red→green to refute.

## Attempted to refute; could not

- **The changes made for iteration 3's findings.** I traced these by hand against the W-checks:
  - CS14: `c3`'s `unverified` claim hides its entry from `m1`'s search (`ai:701`), so `m1` can pass.
  - FP12: H carries `c3`'s `hash` in a changed file, so the hold is the same on both paths.
  - OE4 and OE7: OE7 still detects a missing hold "as booked" once W23 is widened.
  - FP13, JT9 and JT11, and the durable-record rule against `0005` §10.4 and §10.6.
- **The own-entry exemption (criterion 3).** OE1 to OE6 follow from R3, R4 and R6 as written. I found no case where an exempt entry, which must pass its own row's read-back, could be the other row's lost one without the hold as booked still applying.
- **Quotations.** A script compared the quoted passages of `rec` with `0005`, `ai`, `rf` and the entry-format specification. None is misquoted.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none in code, since the patch is documentation only. The new specification governs how the future writer treats three inputs of the threat model: saves and permission changes by the ledger's other writers (item 4), the review file handed back (item 5), and crashes at any point.

## Findings

- NEEDS-HUMAN [impl] — **High** (threat model: "the owned file is replaced ... without the compare (every ledger file, the kept pre-images and the resolved include set ...)"), `docs/design/specs/recovery/v1.md:254`. **The last compare before the exchange leaves out the include set and the owned path's file type.**
  - **Input and who controls it:** another program, or the user, adds a file to the ledger tree while the journal and the scratch file are being written.
  - **What goes wrong:** item 6 says only "Compare every file and kept pre-image again, then exchange". A new file that starts to match an `include` glob changes no file on the journal's list, so an implementation of item 6 as written exchanges. 0005 §10.3 step 1 (`docs/design/proposals/draft/0005-beancount-ledger.md:1829-1833`) requires the include set to be compared "with every re-hash before the exchange". 0005 §10.6 also requires the `lstat` of the owned path to be repeated there.
  - **Why the other documents do not close it:** for an `apply`, apply-in W45 and W06 still ask for both checks (`docs/design/specs/apply-in/v1.md:651`, `:612`). But this list says it holds "for `apply` and for `undo` alike" (`:242`), and apply-in's checks do not cover an undo. An undo's own read-back should catch the new file afterwards ("no other file changed", 0005 §10.5). The result is then a write and a rollback (exit 6) where a refusal with nothing exchanged (exit 4) is required.
  - **Test that shows it:** setup J already includes `accounts/*.bean`. In a live run, after item 5, create `accounts/new.bean` with one comment line and change no existing file. Run it for `apply --from F` and for `undo B`. Required: nothing exchanged, the new content recorded `rejected`, no journal left, exit 4. JT6 (`:863`) covers only a save into the already listed `hand.bean`, and only for `apply`.
  - **Fix:** have item 6 name every file, the resolved include set, the kept pre-images and the `lstat` of the owned path (W45, W06), and add this variant to JT6.

## Checked, no finding

- **Journal privacy.** Mode `0600` under the final and the scratch name, in a `0700` directory (R1, JT1, JT3 with umask `022`). The journal holds ledger content and check inputs, and nothing in the text sends them to a log or a backend.
- **Permission changes around the exchange.** W51 and W52 include mode, owner, group, ACL and extended attributes. JT10 runs meta-edit in four variants, so comparing the mode alone fails it.
- **A saved version lost.** An exchange back that finds a second save records nothing and keeps every file (JT11). Records that come without a commit must also be durable before the journal is removed.
- **Applied without validation.** Passing item 7 commits nothing (JT9). The `resolve --keep-current` exception leaves failing rows `unverified`, as 0005 §10.4 says.
- **Approval bound to what was shown.** A reapproved create is validated only against its booked destination, and another account typed over it is refused (R5, RA3, RA5). The gate results and the postings they were computed on are replaced together (RA4).
- **Own-entry exemption.** It needs exactly one entry with the row's proposal ID and a passed read-back (W54 compares date, accounts, amounts and currencies). It ends when the row is rejected or undone (OE6), and the booked and counterpart holds remain (OE3, OE7). I found no edit that uses it to release the lost entry's own hold.
- **File rule.** It applies to creates only, by path and SHA-256. An entry moved into a changed or new file stays a possible entry.
- **Money.** Amounts are integer cents or decimal strings. No float appears in the journal's shape.
- **Limits the document states itself,** not raised again: `apply` keeps the narrower W23 until #38 (FP2 and FP3 pending), `moved_accounts` after a reapproved match (open question 16), and SQLite durability (#38).

**Basis:** I read the text and ran nothing, because the writer and `resolve` are not built. C4-ci is red only for `docs/design/specs/README.md:23: broken link: recovery/v1.md`, the one finding the brief allows.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm draft fidelity and prior art for both affected paths before sign-off. The two-file scope matched locally, but the single-commit snapshot cannot establish merged or closed/rejected work by path, and the archived-draft comparison and delegation map are outside the review bundle. `brief.md:13`, `brief.md:33`, `brief.md:51`, `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:12`
- [ ] C4 Verification (red→green) — Decide whether the indexed docs and spelling reruns plus frozen CI suffice for this design round. The sole frozen failure reproduced with the new file unindexed and cleared when staged. The full local gate stopped at Ruff dependency resolution, and the behavioral oracle exited 77 because the cases are prose. `gate-logs/C4-ci.log:158`, `gate-logs/C4-ci.log:319`, `gate-logs/C4-verify.log:10`, `docs/design/specs/recovery/v1.md:785`
- [ ] C5 Causal adequacy — Specify what the first keep-current resolution persists when that very run invalidates the approval. R2 says the initial flag is true and R5 requires false, so a retry could reuse the invalidated approval after the gate or configuration reverts. `docs/design/specs/recovery/v1.md:341`, `docs/design/specs/recovery/v1.md:363`, `docs/design/specs/recovery/v1.md:586`
- [ ] T5 Judgment — Assign the W23 widening before #38 implementation and confirm the review-file follow-up. The writer and automatic recovery use current W23 while attended resolution uses R6, and current G1 can refuse a file whose rows R4 would reject together. `brief.md:62`, `docs/design/specs/recovery/v1.md:719`, `docs/design/specs/recovery/v1.md:1025`, `docs/design/specs/review-file/v1.md:902`
- [ ] Validation — fitness-to-purpose — Approve the wide lost-match hold and the own-write exemption together. A lost match can delay unrelated hand-written matches across accounts and dates, while a uniquely verified create with a live claim escapes that route only. Booked entries and possible counterparts can still hold it. `docs/design/specs/recovery/v1.md:692`, `docs/design/specs/recovery/v1.md:941`, `docs/design/specs/recovery/v1.md:981`
- [ ] **R6 drops W23's "as if it still had its `autobook-id`" rule, so for one lost entry its hold is narrower than the W23 it says it widens** (`rec:616-617`, `rec:689-690`).
- [ ] **`rec` and `rf` require opposite results for the same `x`, and the text does not say which governs** (`rec:723-726`, `rec:1025-1027`).
- [ ] **High** (threat model: "the owned file is replaced ... without the compare (every ledger file, the kept pre-images and the resolved include set ...)"), `docs/design/specs/recovery/v1.md:254`. **The last compare before the exchange leaves out the include set and the owned path's file type.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/README.md docs/design/specs/recovery/v1.md)
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [ ] **Criterion 3's rule contradicts its own exception.** It says a row's own entry, where its identity resolves to exactly one entry, "never lets another row hold that row, whatever that other row has lost". It then requires that two creates of one batch, account and amount "still hold each other (CS9)". If both CS9 entries are present, each identity resolves to exactly one entry, so the rule as worded can be read to release both. The brief does not say what separates the cases. Revise it to name what is exempted (for example, only treating this row's own entry as the other row's *lost* entry) and what still holds (the other row's located entry, and its lost entry as it was booked).
- [ ] **The 0005 passage cited for criterion 3 does not support a rule that broad.** Three gaps:
- [ ] **The new test for criterion 3 covers only the harmless case.** `c1` is Checking −10.00 and `d1` is Savings −25.00, with different accounts, amounts and batches. The brief does not give `c1`'s other account, either date, or whether `c1`'s `moved_accounts` is known. Under the merged W23 text, a lost `c1` reaches `d1` as a counterpart only if `c1` moved Savings or its accounts are unknown (`ai`, *A lost entry*). If `c1` went to an expense account, `d1` is unrelated and the test also passes under a much narrower change than the stated rule. Fix those values, and add the cases that decide the rule: `c1` lost and booked as a transfer into `d1`'s account; the same account and amount with one entry lost; `d1` a match; `d1` edited but still carrying its ID.
- [ ] **Criterion 4 would leave two draft specifications in contradiction.** The brief says W23 "holds less until it is widened". But `ai:848` is a positive rule: "Nothing else waits. A line of the claiming row's own account that meets none of this is another movement of the bank". An implementer of #38 cannot satisfy both that and the wide hold. Editing `apply-in` is out of scope, and FP2 and FP3 are "not required yet", so no conformance test covers the difference. The brief should say which specification governs until W23 changes, and give the widening an issue number, not only a line in `build-notes.md`. It also leaves unclear whether open question 6 is being decided ("the wide hold stays") or stays open; the human needs to know which one they are signing.
- [ ] **No criterion checks that the delegated questions are answered.** The goal is to settle what 0005 §10.4 leaves open, but criterion 1 only asks that "the text is the draft's". Fidelity to a draft that four attempts did not get accepted is not evidence that the goal is met. Add a mapping from each item to a requirement and a test (or an explicit open question), for:
- [ ] **Criterion 8 and the expected red C4-ci leave no clear pass condition.** Criterion 8 needs `nox -s gate` green with both files in the index, while the brief says C4-ci "will be red for a reason that is not in the patch". The mechanism is real: `.github/docs-check/docs_links.py` takes its file list from `git ls-files`. But a red accepted in advance can hide a real failure. State the one permitted finding (the specs index's link to `recovery/v1.md`, and nothing else), and require the log of the indexed run as evidence for criterion 8.
- [ ] **The base-red check proves almost nothing.** `test -e docs/design/specs/recovery/v1.md` turns green for an empty file. The other falsifier, criterion 3 being "red on the draft", is a reader's judgement about prose, not a command. The two docs linters check that linked files exist, and `lint_docs.py` skips `#` links, so I found no gate for criterion 2's "every reference to them … still resolves". Name the reviewer checks explicitly, such as a list of every R7/R8 reference and its target, so that Check has something to fail.
- [ ] **The conflict declaration is incomplete.** The ordering note says #197 "edits the specs index too, so neither runs in the same wave", but `Conflicts with:` lists only 303. If the scheduler reads the field and not the prose, #197 can run alongside this slice. Add 197.
- [ ] **The tracker issue is never given.** Criterion 7 requires the front matter to name "this slice's tracker issue", but the brief only says "Child 1 of the issue-302 split" and names the sibling, #322. Do would have to guess, or copy #302 from the draft. State the number.
- [ ] **The scope depends on another issue's outcome.** The notes say that if #303 is in the base, `resolve --reject` alone rejects "and CS11 goes". That changes R4 item 2 and drops a test, against criterion 1 ("the text is the draft's") and criterion 5 (the CS tests are held). Fix the version for `57a9443`, where #303 is not mentioned in the docs, and send a base that contains #303 back to Plan.
- [ ] **Some of the content belongs to the sibling.** Criterion 5 keeps every setup, kill point and edit, "all of them, since #322's tests use them", while R7, R8 and their tests are out of scope. Material that only #322's tests use costs review here with no requirement to check it against. Keep what JT, EV, RT, CS, RA and FP use, and move the rest to #322, or say why it must land now.
- [ ] T5 Judgment — Confirm prior art by both changed paths against merged and closed or rejected work, and confirm the draft changes match the approved slice. The single-commit target and brief’s cycle list do not establish that comparison. `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:12`, `brief.md:51`
- [ ] **Reapproving an edited match drops an account from the hold** (`rec:495-496`, `rec:508-510`). For a match, R5 replaces `hash` with the newly shown fingerprint but keeps `postings` and `moved_accounts`. The reason given, "a reapproval writes no entry", fits a create only: a match never writes one, and here the user has approved an entry that posts elsewhere.
- [ ] **High (a transfer booked from both statements), narrow path.** `docs/design/specs/recovery/v1.md:496` and `:510`: reapproving an `unverified` **match** replaces `hash` with the newly shown entry's fingerprint, but keeps the old `postings` and `moved_accounts`. The stated reason, "a reapproval writes no entry", holds for a create. It does not separate the cases for a match, because a match never writes an entry, yet R2 (`:311`) still records the accounts of the entry it matched.
- [ ] C3 Change — Confirm fidelity to the approved archived draft and completion of the criterion maps at sign-off — the supplied patch verifies the two-file scope and #322 boundary, and the archive comparison and maps are outside the review bundle. `brief.md:13`, `brief.md:31`, `brief.md:33`, `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:700`
- [ ] T5 Judgment — Clear prior art by both affected paths — the supplied one-commit snapshot yielded only its base for the index and no history for the new path, and the brief’s four archived attempts do not establish which merged or closed work touched either file. `brief.md:43`, `brief.md:51`, `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:12`
- [ ] **High (a transfer booked from both statements): after a reapproved match is lost, the hold does not cover the accounts that the reapproval showed.** `docs/design/specs/recovery/v1.md:518`, with the table row at `:504`.
- [ ] T5 Judgment — Confirm prior-art review covered both changed paths in merged and closed or rejected work — the target contains one synthetic base commit, and the brief names archived attempts without a record of the file-path search. `brief.md:51`, `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:7`.
- [ ] **High (a transfer booked from both statements): a reapproved match drops an account from its hold once its entry is deleted.** `docs/design/specs/recovery/v1.md:542`, with the table at `:529-530`.

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail; passed: C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-ci (fail), C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Start from this attempt's text (iteration 4) and change only the five points below, with their tests. The rest stands; do not restructure. `rec` = docs/design/specs/recovery/v1.md. Fixes: 1. R1, order of durability, item 6 (rec:254): the last compare before the exchange must name every file, the resolved include set, the kept pre-images and the `lstat` (file type) of the owned path (0005 §10.3 step 1, §10.6; apply-in W45, W06), for `apply` and `undo` alike. Add a JT6 variant: after item 5 a new `accounts/new.bean` starts to match the include glob and no existing file changes; run it for `apply --from` and for `undo`. Nothing exchanged, new content recorded `rejected`, no journal left, exit 4. 2. R6, *Possible* (rec:616): state apply-in's rule (ai:823-826) that the transfer screen shows an entry that may be the lost one as if it still had its `autobook-id`. Add an FP10 variant with unequal amounts: `c1` Checking -10.00 to Groceries, its ID removed and its postings changed to Checking -10.00 / Savings +10.00; `d1` Savings +9.90 from an income account stays `unverified`. 3. R2 against R5 (rec:363, rec:586): `approval_valid` is not always `true` at first. Where the first `resolve --keep-current` itself invalidates the approval (such as a changed gate result), the same transaction stores `false`, and the row needs a reapproval even if the gate or configuration later reverts. Add a test. 4. R4/R6 against review-file G1 (rec:723-726, rec:1025-1027): say that R4 replaces G1's provisional exit 5 for these links, and name the review-file cases it supersedes: C172 (its edited variants) and C220 (with a second row). Do not edit the review-file specification; keep it in the follow-ups. 5. R5, reapproved match: HUMAN DECISION, overrides criterion 7's "they are not" for matches. For a match, a reapproval keeps the old accounts in `moved_accounts` and adds those of the entry as the new review showed it. For a create nothing is added, since a reapproval writes no entry. Update R5's table, R6 where it depends on this and open question 16 (now decided). Add a test: a matched entry's posting is moved to Savings, the match is reapproved, the entry is deleted before `resolve`; a create for the Savings line is held. Decided by the human, keep as written: - The wide hold of a lost match (open question 6) is approved. - The own-entry exemption for created rows (criterion 3, open question 14) is approved. C4-ci red only for `docs/design/specs/README.md:23: broken link: recovery/v1.md` stays accepted as the known harness limit; do not work around it.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
