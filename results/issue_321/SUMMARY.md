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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): fail — nox > * docs: failed, took 6 seconds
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

Review of #321, the draft recovery contract for what interrupted ledger writes leave in staging and which rows a retry, reapproval, or rejection may release.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines six recovery decisions and a separate #322 delivery, and the carry-forward explicitly records the approved scope and the remaining sign-change decision. `brief.md:11`, `brief.md:116`, `brief.md:122` |
| C2 Reproduction (red pre-fix) | PASS | The spec-presence check exited 1 with the patch stashed and 0 after restoration. This establishes the missing-document baseline. `brief.md:39`, `docs/design/specs/README.md:23` |
| C3 Change | PASS | The patch matches the supplied target and touches only the new draft and its index. The latest carry-forward has corresponding cases for an include-glob change, a duplicate ID, approval invalidation during a batch failure, the G1 outcomes, and the reapproved match in a later resolve. `docs/design/specs/recovery/v1.md:7`, `docs/design/specs/recovery/v1.md:531`, `docs/design/specs/recovery/v1.md:929`, `docs/design/specs/recovery/v1.md:967`, `docs/design/specs/recovery/v1.md:969`, `docs/design/specs/recovery/v1.md:981` |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the staged docs and spelling reruns and frozen CI are sufficient for this draft. Local package resolution prevented a full gate rerun, and the behavioral oracle exited 77 because the conformance cases are prose. `gate-logs/C4-ci.log:293`, `gate-logs/C4-ci.log:319`, `gate-logs/C4-verify.log:10` |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether v1 can ship with the disclosed sign-change limit pending an apply-in change. If a reapproved match is deleted after a posting reverses sign in an existing account, a create for that movement may escape the hold and duplicate it if the entry is restored. `brief.md:122`, `docs/design/specs/recovery/v1.md:574`, `docs/design/specs/recovery/v1.md:1075` |
| T1 Structure | PASS | R1–R6 have a requirement-to-test map, and both command requirements are single-paragraph placeholders tied to #322. The conformance section identifies which cases await W23. `docs/design/specs/recovery/v1.md:827`, `docs/design/specs/recovery/v1.md:852`, `docs/design/specs/recovery/v1.md:908` |
| T2 Shape | PASS | The examples parse as JSON and the contract specifies private journal permissions and validation before a commit. The path-based threat-model gate found no security-relevant implementation path changed. `docs/design/specs/recovery/v1.md:99`, `docs/design/specs/recovery/v1.md:291`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This draft adds prose conformance cases. The CLI has no recovery command to exercise, and the test-environment gate found no collection-relevant changes. `docs/design/specs/recovery/v1.md:850`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The contribution gate defers the substantive audit to publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the delta against the last rejected draft and assign the W23 follow-up before #38 implements the writer. Public path history was available, while the archived attempt and its comparison were outside the review bundle. `brief.md:62`, `brief.md:112`, `docs/design/specs/recovery/v1.md:795`, `docs/design/specs/recovery/v1.md:1101` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve R1–R6 as the recovery contract for #38 and #39, including the remaining v1 choices about journal evidence and cross-batch undo. These choices determine whether an interrupted operation can finish safely and which rows may still require attended resolution. `docs/design/specs/recovery/v1.md:997`, `docs/design/specs/recovery/v1.md:1008`, `docs/design/specs/recovery/v1.md:1052` |

The repository link checker found 0 broken links on the base, reproduced the single frozen broken index link with the patch unindexed, and found 0 broken links across 263 links with both changed files staged in a scratch clone. The staged docs session also passed all six checker tests, the documentation lint and the ADR index checker. The spelling session passed with `typos` 1.48.0. Local `nox -s gate` could not resolve Ruff, mypy, pytest or hatchling. Both frozen attempts passed formatting, lint, types, 3,520 tests, licensing and spelling, with only the exact index-link failure allowed by the brief. `gate-logs/C4-ci.log:158`, `gate-logs/C4-ci.log:293`, `gate-logs/C4-ci.log:319`, `brief.md:106`

The prior-art check queried merged history for both exact paths at the supplied base. It found four index commits and no recovery-file commit. The candidate closed PR file lists confirmed the index changes and the search for closed unmerged recovery PRs returned no results. The brief records the archived rejected attempts, whose contents were unavailable for comparison. [Index history](https://github.com/Ralphovi/autobook/commits/57a9443feb308e7a5d73c5fc960ada214d25fade/docs/design/specs/README.md) [Recovery path history](https://github.com/Ralphovi/autobook/commits/57a9443feb308e7a5d73c5fc960ada214d25fade/docs/design/specs/recovery/v1.md) [Related merged PR](https://github.com/Ralphovi/autobook/pull/313)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review (advisory): issue 321, iteration 6

`rec` = `docs/design/specs/recovery/v1.md`, `ai` = `docs/design/specs/apply-in/v1.md`.

**Result: attempted to refute the three round-6 changes, the gate verdict and the citations; could not.** No finding needs to go back to Do. The limits below are listed so that sign-off does not rest on more than was shown.

## Evidence

- **C4-ci red is the known harness limit; not refuted.** Both attempts in `gate-logs/C4-ci.log` (lines 158 and 319) fail on `docs/design/specs/README.md:23: broken link: recovery/v1.md` and nothing else. The docs session aborts there, so `adr_index.py`, the step after it (`noxfile.py:135`), never ran in the gate. I ran the docs steps on a scratch copy with both files in the Git index: `docs_links.py` gave 263 links in 47 files, 0 broken; `lint_docs.py`, the docs-check unit tests and `adr_index.py` pass. `typos` on the two paths is clean. I did not rerun the whole `nox -s gate`; formatting, lint, types, tests and licences rest on the frozen log.
- **There is no executable red→green, as the brief states.** `gate-logs/C4-verify.log` exits 77 because the patch ships no test. The tables at `rec:921-993` are prose, so my check of them is by reading, not by running. "Conforms" cannot be shown until #38, #39 and #322 exist.
- **References hold.** Every test ID named in `rec` is defined exactly once (71), every test row has all its columns, and no row of R7, sub-heading of R7 or R8, or #322-only test ID is mentioned. All link labels resolve, and so do the anchors into other documents. Text quoted from 0005, `ai` and the review-file specification was found in those documents.

## Attempts on the fix

- **Ownership by an ID on two entries (`rec:731`, `rec:744-749`, FP9a at `rec:981`): not refuted.** I tried to show that FP9a still loses its hold through the rule above it, "a validated claim ... names it" (`rec:730`), since `a1` is `applied` and the lost entry now carries `a1`'s ID. It does not: `ai:484` calls a claim validated only where exactly one entry has the identity and that entry has the recorded fingerprint. The own-write rule (`rec:732`) needs a unique ID too. `c1` as booked does not reach `d1` (Checking against Savings), so the test does isolate the changed rule and would fail on the previous text.
- **`approval_valid` stored `false` beside a failed batch assertion (`rec:636-641`, RA6a at `rec:967`): not refuted.** An implementation that stops at the batch assertion and never evaluates the gate would store `true`, and the second `resolve` would then wrongly pass `c1`. The test catches that. No other row holds `c1` in that setup, so the stored value alone decides.
- **The account a reapproval adds, in `resolve` (`rec:591-600`, RA7a at `rec:969`): not refuted.** Before the reapproval `m1` moved only Checking and Groceries, so neither *booked* nor *counterpart* reaches `d1` on Savings. H is deleted before the `resolve`, so *current* and *possible* do not either. The hold comes from the added account only, and `m1`'s set has no row of B2, so `rec:511-518` gives the required listing.
- **The new uniqueness condition against the older tests: no conflict found.** It can only make more entries possible. In RT3 (`rec:939`) and FP8 (`rec:979`), the tests that copy an entry with its ID, `c1` counts as located, so the table is not consulted for it.

## Known limits, disclosed in the text (no action asked)

- **The hold can still be lost where the borrowed ID is on one entry only.** Case: FP9a, with `a1`'s own entry deleted as well. The lost entry is then the only one with `a1`'s ID, ownership rules it out, and `d1` becomes `applied`. `rec:1028-1031` says so, and it follows from the rule as the iteration 5 sign-off set it. It is an exception to the brief's invariant that no edit ends a hold on an entry that may be the lost one.
- **The sign-change limit of open question 16** (`rec:1075-1078`) stands as disclosed. The brief reserves it for the human at this sign-off.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): spec-recovery-kept-state

**Attacker-reachable inputs this diff touches:** no code path, since the patch is docs only. It fixes the contract that #38 and #39 will build for one untrusted input of the threat model: the ledger's other writers (item 4), meaning a save, edit, deletion or permission change at any moment. A crash at any point is the matching accidental cause. Statement lines and the handed-back review file enter only through rows that are already staged or approved.

`rec` = `docs/design/specs/recovery/v1.md`, `ai` = `docs/design/specs/apply-in/v1.md`. I checked everything by reading. The writer is not built, so no case below could be run.

## Findings

- NEEDS-HUMAN [impl] — **High if an implementation gets it wrong; the finding is a missing test.** `docs/design/specs/recovery/v1.md:674` (tests at `rec:968`, `rec:969`). **Input:** the user's edit, then deletion, of a matched entry.
  - **What goes wrong:** `rec:674` says that both *booked* and *counterpart* reach the accounts a match's reapproval added, and names RA7 and RA7a as the tests. In both tests the held create is Savings **+30.00** against `m1`'s Checking −30.00. Those signs are opposite, so *counterpart* alone holds it. An implementation that feeds the added accounts to *counterpart* and not to *booked* passes both tests.
  - A movement of the **same** sign as the matched line is no counterpart (`ai`, *Possible counterparts*: "amounts of opposite sign"). Only the *booked* transfer screen holds it, through "in either direction in an account that `moved_accounts` names and `postings` does not" (`ai:811`). No test here reaches that path. If it is missed, the create is booked, and the restored entry books the movement twice.
  - **Concrete test, a variant of RA7a:** H carries an `autobook-id` and posts Checking −30.00 / Groceries +30.00. `d1` is a create of Savings **−20.00** to Groceries, same day, made `unverified` in B2 before the edits. Change H to Checking −30.00 / Savings −20.00 / Groceries +50.00, ID left on. Reapprove with `m` on H, `decide`, then delete H. `resolve B2 --keep-current` must leave `d1` `unverified`, with `m1` named as the holder. The same amounts through `apply --from`, as in RA7, must queue the create.

- NEEDS-HUMAN [human] — **High, already disclosed; the brief reserves it for this sign-off.** `docs/design/specs/recovery/v1.md:1075` (open question 16). **Input:** the user's edit, then deletion, of a reapproved match's entry.
  - **What goes wrong:** the evidence keeps `postings` as first matched. A sign change in an account the entry **already** moved is therefore in neither *booked* nor *counterpart*, and a line can be booked twice.
  - **Concrete case:** H carries an `autobook-id` and posts Checking −30.00 / Savings +30.00. Change it to Checking −30.00 / Savings −20.00 / Groceries +50.00, reapprove with `m`, and delete H. A create of Savings −20.00 to Groceries is not held. Put H back, and the ledger has the −20.00 twice.
  - **To decide:** accept the limit for v1, or have a reapproval also keep the postings its review showed. For `apply`, the second needs a change to `apply-in`, which is out of scope here. The disclosure matches the rules as written, and I found no wider form of the gap.

## Checked, no finding

- **Holds released by an edit (R6).** The new ownership condition closes the swapped-ID case. The validated-claim rule at `rec:730` states no such condition, but `ai:484` already requires exactly one entry with that identity and an unchanged fingerprint. FP9a is therefore consistent with it. The remaining limit, an ID that no other entry carries, is disclosed in open question 7.
- **Own-entry exemption (R4, R6).** It needs a unique ID, a passing create read-back and a live claim, and it ends on `rejected` or undo (OE6). *Booked* and *counterpart* still apply (OE3, OE4, OE7).
- **File rule.** It applies to creates only, by path and SHA-256, and is not used where `files` is missing. It therefore errs towards holding.
- **Compare and exchange (R1).** The last compare covers every ledger file, the resolved include set, the kept pre-images and the `lstat` of the owned path, for `apply` and `undo`. JT6 and JT6a cover the changes. The swapped-out content and metadata are checked, and so is the exchange back (JT7, JT10, JT11). No path deletes or overwrites a saved version.
- **No commit without validation.** Passing item 7 commits nothing (JT9). The `resolve` exception leaves failing rows `unverified`, never `applied`. An invalidated approval is stored and survives a later revert (RA6, RA6a).
- **Approval binding (R5).** A reapproved create is bound to its booked destination, and a typed-over account is refused (RA5).
- **Group rejection in place of G1's exit 5 (R4).** It writes nothing to the ledger, and G1's reporting of rows the file did not mark `x` stands.
- **Privacy.** The journal holds ledger content, but it is `0600` in a `0700` directory, under its scratch name too, whatever the umask (JT1, JT3). Nothing here goes to a log, a pack or a model backend. The example data is synthetic.
- **Money.** Amounts are integer cents or decimal strings, never floats.
- **C4-ci red.** Its log shows one failure, `docs/design/specs/README.md:23: broken link: recovery/v1.md`. That is the harness limit the brief accepts, and it has no security meaning.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Decide whether the staged docs and spelling reruns and frozen CI are sufficient for this draft. Local package resolution prevented a full gate rerun, and the behavioral oracle exited 77 because the conformance cases are prose. `gate-logs/C4-ci.log:293`, `gate-logs/C4-ci.log:319`, `gate-logs/C4-verify.log:10`
- [x] C5 Causal adequacy — Decide whether v1 can ship with the disclosed sign-change limit pending an apply-in change. If a reapproved match is deleted after a posting reverses sign in an existing account, a create for that movement may escape the hold and duplicate it if the entry is restored. `brief.md:122`, `docs/design/specs/recovery/v1.md:574`, `docs/design/specs/recovery/v1.md:1075`
- [x] T5 Judgment — Confirm the delta against the last rejected draft and assign the W23 follow-up before #38 implements the writer. Public path history was available, while the archived attempt and its comparison were outside the review bundle. `brief.md:62`, `brief.md:112`, `docs/design/specs/recovery/v1.md:795`, `docs/design/specs/recovery/v1.md:1101`
- [x] Validation — fitness-to-purpose — Approve R1–R6 as the recovery contract for #38 and #39, including the remaining v1 choices about journal evidence and cross-batch undo. These choices determine whether an interrupted operation can finish safely and which rows may still require attended resolution. `docs/design/specs/recovery/v1.md:997`, `docs/design/specs/recovery/v1.md:1008`, `docs/design/specs/recovery/v1.md:1052`
- [x] **High if an implementation gets it wrong; the finding is a missing test.** `docs/design/specs/recovery/v1.md:674` (tests at `rec:968`, `rec:969`). **Input:** the user's edit, then deletion, of a matched entry.
- [x] **High, already disclosed; the brief reserves it for this sign-off.** `docs/design/specs/recovery/v1.md:1075` (open question 16). **Input:** the user's edit, then deletion, of a reapproved match's entry.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/README.md docs/design/specs/recovery/v1.md)
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took 6 seconds
- [x] **Criterion 3's rule contradicts its own exception.** It says a row's own entry, where its identity resolves to exactly one entry, "never lets another row hold that row, whatever that other row has lost". It then requires that two creates of one batch, account and amount "still hold each other (CS9)". If both CS9 entries are present, each identity resolves to exactly one entry, so the rule as worded can be read to release both. The brief does not say what separates the cases. Revise it to name what is exempted (for example, only treating this row's own entry as the other row's *lost* entry) and what still holds (the other row's located entry, and its lost entry as it was booked).
- [x] **The 0005 passage cited for criterion 3 does not support a rule that broad.** Three gaps:
- [x] **The new test for criterion 3 covers only the harmless case.** `c1` is Checking −10.00 and `d1` is Savings −25.00, with different accounts, amounts and batches. The brief does not give `c1`'s other account, either date, or whether `c1`'s `moved_accounts` is known. Under the merged W23 text, a lost `c1` reaches `d1` as a counterpart only if `c1` moved Savings or its accounts are unknown (`ai`, *A lost entry*). If `c1` went to an expense account, `d1` is unrelated and the test also passes under a much narrower change than the stated rule. Fix those values, and add the cases that decide the rule: `c1` lost and booked as a transfer into `d1`'s account; the same account and amount with one entry lost; `d1` a match; `d1` edited but still carrying its ID.
- [x] **Criterion 4 would leave two draft specifications in contradiction.** The brief says W23 "holds less until it is widened". But `ai:848` is a positive rule: "Nothing else waits. A line of the claiming row's own account that meets none of this is another movement of the bank". An implementer of #38 cannot satisfy both that and the wide hold. Editing `apply-in` is out of scope, and FP2 and FP3 are "not required yet", so no conformance test covers the difference. The brief should say which specification governs until W23 changes, and give the widening an issue number, not only a line in `build-notes.md`. It also leaves unclear whether open question 6 is being decided ("the wide hold stays") or stays open; the human needs to know which one they are signing.
- [x] **No criterion checks that the delegated questions are answered.** The goal is to settle what 0005 §10.4 leaves open, but criterion 1 only asks that "the text is the draft's". Fidelity to a draft that four attempts did not get accepted is not evidence that the goal is met. Add a mapping from each item to a requirement and a test (or an explicit open question), for:
- [x] **Criterion 8 and the expected red C4-ci leave no clear pass condition.** Criterion 8 needs `nox -s gate` green with both files in the index, while the brief says C4-ci "will be red for a reason that is not in the patch". The mechanism is real: `.github/docs-check/docs_links.py` takes its file list from `git ls-files`. But a red accepted in advance can hide a real failure. State the one permitted finding (the specs index's link to `recovery/v1.md`, and nothing else), and require the log of the indexed run as evidence for criterion 8.
- [x] **The base-red check proves almost nothing.** `test -e docs/design/specs/recovery/v1.md` turns green for an empty file. The other falsifier, criterion 3 being "red on the draft", is a reader's judgement about prose, not a command. The two docs linters check that linked files exist, and `lint_docs.py` skips `#` links, so I found no gate for criterion 2's "every reference to them … still resolves". Name the reviewer checks explicitly, such as a list of every R7/R8 reference and its target, so that Check has something to fail.
- [x] **The conflict declaration is incomplete.** The ordering note says #197 "edits the specs index too, so neither runs in the same wave", but `Conflicts with:` lists only 303. If the scheduler reads the field and not the prose, #197 can run alongside this slice. Add 197.
- [x] **The tracker issue is never given.** Criterion 7 requires the front matter to name "this slice's tracker issue", but the brief only says "Child 1 of the issue-302 split" and names the sibling, #322. Do would have to guess, or copy #302 from the draft. State the number.
- [x] **The scope depends on another issue's outcome.** The notes say that if #303 is in the base, `resolve --reject` alone rejects "and CS11 goes". That changes R4 item 2 and drops a test, against criterion 1 ("the text is the draft's") and criterion 5 (the CS tests are held). Fix the version for `57a9443`, where #303 is not mentioned in the docs, and send a base that contains #303 back to Plan.
- [x] **Some of the content belongs to the sibling.** Criterion 5 keeps every setup, kill point and edit, "all of them, since #322's tests use them", while R7, R8 and their tests are out of scope. Material that only #322's tests use costs review here with no requirement to check it against. Keep what JT, EV, RT, CS, RA and FP use, and move the rest to #322, or say why it must land now.
- [x] T5 Judgment — Confirm prior art by both changed paths against merged and closed or rejected work, and confirm the draft changes match the approved slice. The single-commit target and brief’s cycle list do not establish that comparison. `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:12`, `brief.md:51`
- [x] **Reapproving an edited match drops an account from the hold** (`rec:495-496`, `rec:508-510`). For a match, R5 replaces `hash` with the newly shown fingerprint but keeps `postings` and `moved_accounts`. The reason given, "a reapproval writes no entry", fits a create only: a match never writes one, and here the user has approved an entry that posts elsewhere.
- [x] **High (a transfer booked from both statements), narrow path.** `docs/design/specs/recovery/v1.md:496` and `:510`: reapproving an `unverified` **match** replaces `hash` with the newly shown entry's fingerprint, but keeps the old `postings` and `moved_accounts`. The stated reason, "a reapproval writes no entry", holds for a create. It does not separate the cases for a match, because a match never writes an entry, yet R2 (`:311`) still records the accounts of the entry it matched.
- [x] C3 Change — Confirm fidelity to the approved archived draft and completion of the criterion maps at sign-off — the supplied patch verifies the two-file scope and #322 boundary, and the archive comparison and maps are outside the review bundle. `brief.md:13`, `brief.md:31`, `brief.md:33`, `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:700`
- [x] T5 Judgment — Clear prior art by both affected paths — the supplied one-commit snapshot yielded only its base for the index and no history for the new path, and the brief’s four archived attempts do not establish which merged or closed work touched either file. `brief.md:43`, `brief.md:51`, `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:12`
- [x] **High (a transfer booked from both statements): after a reapproved match is lost, the hold does not cover the accounts that the reapproval showed.** `docs/design/specs/recovery/v1.md:518`, with the table row at `:504`.
- [x] T5 Judgment — Confirm prior-art review covered both changed paths in merged and closed or rejected work — the target contains one synthetic base commit, and the brief names archived attempts without a record of the file-path search. `brief.md:51`, `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:7`.
- [x] **High (a transfer booked from both statements): a reapproved match drops an account from its hold once its entry is deleted.** `docs/design/specs/recovery/v1.md:542`, with the table at `:529-530`.

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail; passed: C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-ci (fail), C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up for #38: add a same-sign variant of RA7/RA7a to the recovery spec (Savings -20.00 create against a reapproved, then deleted match), so the *booked* path over accounts a reapproval added is tested (`recovery/v1.md:674`; values in check-advisory-security-review.md).
- Follow-up for #38, before it starts: record there (or in its own issue) that `apply-in` W23 is to be widened to recovery R6, for `apply` and recovery, including that ownership by an ID counts only while that ID is on exactly one entry.
