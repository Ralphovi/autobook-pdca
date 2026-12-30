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

Review Autobook’s draft recovery contract for what interrupted ledger batches retain and when an edited or lost entry can release a held row.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 delegates the journal, retained evidence, retries, joint decisions, reapproval and hard holds. The brief gives each a criterion and reserves the command procedures for #322. `docs/design/proposals/draft/0005-beancount-ledger.md:2409`, `docs/design/specs/recovery/v1.md:33` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the recovery spec was absent. After `git stash pop` it was present. This reproduces the missing contract identified by the brief. `docs/design/specs/README.md:23` |
| C3 Change | PASS | The two changed paths deliver the R1–R6 draft under #321 and its index entry within the child’s scope. `docs/design/specs/recovery/v1.md:7`, `docs/design/specs/README.md:23` |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm that the staged docs and spelling reruns plus the frozen CI results satisfy this docs-only round. Local PyPI resolution blocked the full rerun, and the behavior oracle exited 77 because the patch supplies prose cases. `docs/design/specs/recovery/v1.md:704`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:319` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the commit prerequisite unambiguous so passing the swapped-out file check cannot commit a batch before ledger read-back and assertions. Add a current `resolve` case that distinguishes a lost match’s wide hold from W23. `docs/design/specs/recovery/v1.md:248`, `docs/design/specs/recovery/v1.md:265`, `docs/design/specs/recovery/v1.md:812` |
| T1 Structure | PASS | The versioned draft and index follow the existing spec structure. R7 and R8 each have a placeholder and the R1–R6 test map uses cases defined in this slice. `docs/design/specs/README.md:18`, `docs/design/specs/recovery/v1.md:681`, `docs/design/specs/recovery/v1.md:760` |
| T2 Shape | PASS | The journal examples parse as JSON and the locally named test IDs in the conformance map resolve. The threat-model scan reports that no affected path triggers its check. `docs/design/specs/recovery/v1.md:102`, `docs/design/specs/recovery/v1.md:144`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | The deliverable is a draft contract. The writer and undo entry points at this base are stubs, so the crash and recovery cases are future conformance tests. `src/autobook/book/applier.py:14`, `src/autobook/book/undo.py:14`, `docs/design/specs/recovery/v1.md:706` |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The deferred audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by both changed paths against merged and closed or rejected work, and confirm the draft changes match the approved slice. The single-commit target and brief’s cycle list do not establish that comparison. `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:12`, `brief.md:51` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether unique ID plus create read-back is enough to exclude another row’s lost entry, and whether a single lost match may suspend otherwise independent hand-written matches. Track widening W23 before #38 starts so the command rules converge. `docs/design/specs/recovery/v1.md:845`, `docs/design/specs/recovery/v1.md:883`, `brief.md:62` |

## Findings

- **R1 — commit after read-back.** R1 calls the check on the displaced file “step 7,” then uses the same step number in its commit prerequisite. Apply-in assigns the displaced-file check to W51 in apply step 5 and places ledger read-back and assertions in apply steps 6 and 7. A successful exchange can still fail W55 if a posting loads with a cost or price. State explicitly that commit and journal removal follow the operation’s read-back and assertions, including undo’s own checks. `docs/design/specs/recovery/v1.md:248`, `docs/design/specs/recovery/v1.md:257`, `docs/design/specs/recovery/v1.md:265`, `docs/design/specs/apply-in/v1.md:657`, `docs/design/specs/apply-in/v1.md:661`, `docs/design/proposals/draft/0005-beancount-ledger.md:2462`
- **R6 — exercise the wide lost-match hold in `resolve`.** EV2 checks what a lost match retains. FP3 checks what that lost match holds through `apply` and is pending W23. OE5 checks a lost create holding a match. To isolate the policy that takes effect in this slice, lose an unverified Checking match’s identity and run `resolve --keep-current` on a second batch with an otherwise valid unverified Savings match to an unrelated hand-written entry. Give that entry a different fingerprint and amount, with no transfer or validated Checking claim. R6 keeps the Savings match `unverified`. W23 would let it through. `docs/design/specs/recovery/v1.md:604`, `docs/design/specs/recovery/v1.md:653`, `docs/design/specs/recovery/v1.md:784`, `docs/design/specs/recovery/v1.md:812`, `docs/design/specs/recovery/v1.md:826`, `docs/design/specs/apply-in/v1.md:814`

## Evidence and limits

- The disposable target matched the base identified in the brief, included `apply-in/v1.md`, and passed the reverse patch check after restoration. The restored target status listed exactly the two expected files. The conformance scan found 52 unique case IDs, all named map endpoints present, and no use of the deferred sibling case IDs. `docs/design/specs/recovery/v1.md:760`, `brief.md:8`
- Both frozen CI attempts ran format, lint, types, test, licence and spelling sessions successfully. Each test run reported 3,520 passed and 15 deselected. Both attempts failed solely on the unindexed `recovery/v1.md` link. I reproduced that failure and then ran `nox -s docs typos` in a scratch clone with both files staged. Six docs tests passed, with zero broken links across 262 links and zero ADR index problems. The full staged `nox -s gate` rerun passed docs and spelling and hit a host DNS failure fetching dependencies for format, lint, types, tests and licences. `docs/design/specs/README.md:23`, `gate-logs/C4-ci.log:132`, `gate-logs/C4-ci.log:158`, `gate-logs/C4-ci.log:293`, `gate-logs/C4-ci.log:319`
- The frozen verify wrapper reports exit 77 for a docs-only patch. Test-environment collection returned success because neither a dependency nor a test or test-environment file changed. These rows supply no behavioral red→green. `gate-logs/C4-verify.log:7`, `gate-logs/C4-testenv-collect.log:10`
- The path-limited local history check returned only the synthetic base commit for the specs index and no history for the new path. The brief names four archived draft attempts and no open PR. The archived draft and its comparison or mapping evidence are outside the reviewer bundle, so draft fidelity, the archived red for OE1–OE2, and the merged and closed or rejected path audit remain unresolved. `brief.md:3`, `brief.md:39`, `brief.md:51`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_321 (advisory)

Paths are relative to `$PDCA_TARGET`. `rec` is `docs/design/specs/recovery/v1.md`, `ai` is `docs/design/specs/apply-in/v1.md`, `rf` is `docs/design/specs/review-file/v1.md`, `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`. The cases below are traced through the text; there is no code to run them on.

## Findings

- NEEDS-HUMAN [human] — **Reapproving an edited match drops an account from the hold** (`rec:495-496`, `rec:508-510`). For a match, R5 replaces `hash` with the newly shown fingerprint but keeps `postings` and `moved_accounts`. The reason given, "a reapproval writes no entry", fits a create only: a match never writes one, and here the user has approved an entry that posts elsewhere.
  - **Failing case:** `m1` is an `unverified` `chosen` match, Checking −30.00, to H, which carries an `autobook-id` and posts to Leisure. The user changes H's second posting to Savings and reapproves it with `m`. RA1 (`rec:805`) and `rf` C199's variant (`rf:2483`) allow a reapproval after an edit. Before `resolve` validates `m1`, the user deletes H. Savings then shows +30.00, approved as a create from income.
  - **Result:** the create is not held. *Booked* uses the old `postings`, there is no *possible* entry, and *counterpart* finds Savings neither in `moved_accounts` nor in the new row's postings (`ai:827-836`). While H was located, *current* did cover Savings. So the deletion ends a hold on an account the approval in force named, against `rec:665` ("No state does") and `0005:1482-1486`. If the user then books `m1`'s line by hand as the transfer, Savings is booked twice.
  - RA1 changes only the narration, so no test shows this. An option is to add the reapproved entry's accounts to `moved_accounts` for a match, and take its `postings`. It is tagged human because brief criterion 7 itself prescribes "kept".

- NEEDS-HUMAN [impl] — **The own-entry exemption does not say whether a `rejected` row S still qualifies** (`rec:615`, `rec:633-639`). It covers any "created row S whose entry is its own write as R3 defines it", with no status. R3's definition (`rec:375-378`) has none either, but `rec:408-411` says that once a row is `rejected`, or returned to `pending` by an undo, "its entry is no write of the batch".
  - **Case:** as OE1, but `d1` is `rejected` and its entry stays in the changed owned file. `c1`'s entry is deleted, and `resolve` then checks an `unverified` match to `d1`'s old entry. By `rec:615` that entry is ruled out and the match passes. By `rec:408` it is an ordinary nobody's entry (`ai:551-552`) and the match is held. Two conforming implementations differ.
  - The stated reason, "accounted for by S", does not hold once S has released its claim. Limit the rule to a row that still has its claim (`unverified`, `applied`, or being checked by this run), and add that case beside OE1 to OE5.

- NEEDS-HUMAN [impl] — **The split of the hold's width omits recovery** (`rec:653-660`). It assigns `resolve`, `--reject` and `decide` to R6 and `apply` to W23. Recovery also runs W23, since a check of step 6 "runs again in recovery" (`ai:563-566`, and W23's Steps `3, 6`, `ai:629`), and `undo` starts recovery as well as `apply` (`0005` §10.4).
  - **Case:** `m0` is an `unverified` match whose hand-written entry was edited and is lost. A later batch, with a create and a match to an unrelated hand-written entry of another amount, passes W23 and is killed at K4. `undo` then recovers it. By W23 the batch commits; by the wide rule it fails and is exchanged back (exit 6).
  - The text should say that recovery of an apply follows the rule its apply used, whichever command runs it. Otherwise a batch can pass at apply and fail in its own recovery.

## Attempted and not refuted

- **The C4-ci red.** Both attempts fail only on `docs/design/specs/README.md:23: broken link: recovery/v1.md`, the one finding the brief allows; every other session passed (`gate-logs/C4-ci.log`). That run did not check the links *inside* the new file, because it is untracked. In a scratch clone with both files in the index, `docs_links.py` reports 262 links and 0 broken, and `lint_docs.py` and `typos` pass. I did not re-run the full `nox -s gate`.
- **Red on the base.** The file is absent at the base commit, so the check is red there. As the brief says, that proves little.
- **References.** The link checker skips `#fragment` anchors, so I checked them separately: every anchor resolves, no link reference is undefined or unused, and every test named in the document exists in it. No `M..`, `DT`, `RS`, `T0x` or `KP` name, and no R7.x or R8.x sub-heading, is left over.
- **Quotations.** Those my script could isolate from 0005, `apply-in` and the review-file specification match their sources, ignoring markup and line breaks.
- **OE1 to OE5.** The required results follow from R3, R4 and R6 with the stated values, including the setup orders in OE3 and OE4 that avoid W35 and W23. In OE4, `c1` and `d1` hold each other, so `d1` fails as a member of the set and not strictly because it is "held"; the result is the same.
- **FP8 to FP10.** Each follows from the text, and each fails for an implementation without the rule it tests.
- **The new exemption against CS3 to CS5, FP5a, FP6a and FP6b.** None of their stated results changes.

## Not verified

- `build-notes.md` is withheld here, and I did not open the archived draft, which is outside my inputs. So criterion 1 (the diff against the draft), the lists of criteria 2, 6 and 7, the builder's own gate log (9), and the claim that criterion 3 is red on the draft are unconfirmed by this review.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): recovery specification, R1 to R6

**Attacker-reachable inputs this diff touches:** no code path, since the patch is documentation only. As a design for the writer, journal and claims (the threat model's top components) it governs one untrusted input, *the ledger's other writers*: an editor or Fava save, a removed `autobook-id`, a changed or deleted entry. It also governs accidental crashes. Findings are therefore against the design. Nothing was executed, because the writer, recovery and `resolve` do not exist yet.

## Findings

- NEEDS-HUMAN [human] — **High (a transfer booked from both statements), narrow path.** `docs/design/specs/recovery/v1.md:496` and `:510`: reapproving an `unverified` **match** replaces `hash` with the newly shown entry's fingerprint, but keeps the old `postings` and `moved_accounts`. The stated reason, "a reapproval writes no entry", holds for a create. It does not separate the cases for a match, because a match never writes an entry, yet R2 (`:311`) still records the accounts of the entry it matched.
  - **Input and who controls it:** the matched entry, edited by the user in an editor or Fava. No attacker is needed.
  - **What goes wrong:** the evidence then pairs the new entry's fingerprint with the old entry's accounts. If that entry is lost before `resolve`, the counterpart hold misses an account the user was shown and approved.
  - **Concrete case (synthetic):**
    1. `m1` is `unverified`, a chosen match of Checking −30.00 to H. H carries an `autobook-id` and posts Checking −30.00, Visa +30.00.
    2. The user edits H to Checking −30.00, Visa +20.00, Savings +10.00. A new review shows it, and `m` plus `decide` reapproves it. The identity and the Checking movement still agree. `moved_accounts` stays Checking and Visa.
    3. Before `resolve`, the user removes the `autobook-id` and changes H to Checking −30.10, Visa +20.20, Savings +9.90.
    4. A Savings line of +10.00 is approved as a create from an income account, then `apply` runs.
  - **Why nothing else catches it:** the exact search misses 9.90, and the transfer screen needs the ID. W23 as it stands looks only for the same fingerprint or the claiming row's amount (`docs/design/specs/apply-in/v1.md:629`). The counterpart rule would queue the line, but only if `moved_accounts` named Savings.
  - **Limits:** once W23 is widened to R6's possible entries, this edited-entry case should be held. The case where H is **deleted** stays unheld, although FP7 (`:818`) requires that hold for a deleted entry whose accounts are recorded.
  - **Test gap:** RA1 (`:805`) changes only H's narration, so no test reapproves a match whose accounts changed.
  - **Decision needed:** the brief (criterion 7) fixes "not added", so this is not the builder's to change. The safer rule is to keep the old accounts and, for a match only, **add** those of the entry the new review showed. A test would be the case above, expecting the Savings row to be queued.

## Checked, no finding

- **Second booking after a crash (R1).** The journal is durable before the exchange, and the pre-image is durable and published before it. The compare is repeated, the replace is an exchange, and the journal goes only after a durable staging commit. The spec itself lists the store's current commit durability as a gap for #38.
- **Displaced versions (R1).** A pre-image with a changed hash is never re-recorded, so a later save cannot become the baseline. The refusal and rollback paths keep the displaced or rejected content.
- **The new own-entry exemption (R4, R6, OE1 to OE5).** It needs a unique proposal ID and a passing create read-back, and it applies to created rows only. Another row's entry stays held while located, as booked, through other possible entries and as a counterpart. I found no edit that uses the exemption to get a second entry written.
- **Holds under edits (R3, R4, R6).** An edited sibling counts again, also in later runs, because the rendered fingerprint is kept apart from `applied_hash`. The file rule is limited to creates and to files with an unchanged hash.
- **Approval binding (R5).** A create is validated only against its booked destination, and a review naming another account is refused (RA5). I found no path to an unapproved account.
- **Money.** Journal amounts are integer cents or decimal strings. No float appears.
- **Privacy.** The journal holds the owned file's previous content and the check inputs. It is `0600` in a `0700` directory, under its scratch name too. The examples and tests use synthetic data.
- **Width of W23 until #38 (FP2, FP3 pending).** This is a real interim gap in `apply`, but the brief decided it and the spec records it as open question 6. The writer is not built, so it is not raised again. It does need W23 widened before the writer ships.
- **Gate C4-ci.** Its log shows one failure, `docs/design/specs/README.md:23: broken link: recovery/v1.md`, which is the one the brief allows. It has no security relevance.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm that the staged docs and spelling reruns plus the frozen CI results satisfy this docs-only round. Local PyPI resolution blocked the full rerun, and the behavior oracle exited 77 because the patch supplies prose cases. `docs/design/specs/recovery/v1.md:704`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:319`
- [ ] C5 Causal adequacy — Make the commit prerequisite unambiguous so passing the swapped-out file check cannot commit a batch before ledger read-back and assertions. Add a current `resolve` case that distinguishes a lost match’s wide hold from W23. `docs/design/specs/recovery/v1.md:248`, `docs/design/specs/recovery/v1.md:265`, `docs/design/specs/recovery/v1.md:812`
- [ ] T5 Judgment — Confirm prior art by both changed paths against merged and closed or rejected work, and confirm the draft changes match the approved slice. The single-commit target and brief’s cycle list do not establish that comparison. `docs/design/specs/README.md:23`, `docs/design/specs/recovery/v1.md:12`, `brief.md:51`
- [ ] Validation — fitness-to-purpose — Decide whether unique ID plus create read-back is enough to exclude another row’s lost entry, and whether a single lost match may suspend otherwise independent hand-written matches. Track widening W23 before #38 starts so the command rules converge. `docs/design/specs/recovery/v1.md:845`, `docs/design/specs/recovery/v1.md:883`, `brief.md:62`
- [ ] **Reapproving an edited match drops an account from the hold** (`rec:495-496`, `rec:508-510`). For a match, R5 replaces `hash` with the newly shown fingerprint but keeps `postings` and `moved_accounts`. The reason given, "a reapproval writes no entry", fits a create only: a match never writes one, and here the user has approved an entry that posts elsewhere.
- [ ] **The own-entry exemption does not say whether a `rejected` row S still qualifies** (`rec:615`, `rec:633-639`). It covers any "created row S whose entry is its own write as R3 defines it", with no status. R3's definition (`rec:375-378`) has none either, but `rec:408-411` says that once a row is `rejected`, or returned to `pending` by an undo, "its entry is no write of the batch".
- [ ] **The split of the hold's width omits recovery** (`rec:653-660`). It assigns `resolve`, `--reject` and `decide` to R6 and `apply` to W23. Recovery also runs W23, since a check of step 6 "runs again in recovery" (`ai:563-566`, and W23's Steps `3, 6`, `ai:629`), and `undo` starts recovery as well as `apply` (`0005` §10.4).
- [ ] **High (a transfer booked from both statements), narrow path.** `docs/design/specs/recovery/v1.md:496` and `:510`: reapproving an `unverified` **match** replaces `hash` with the newly shown entry's fingerprint, but keeps the old `postings` and `moved_accounts`. The stated reason, "a reapproval writes no entry", holds for a create. It does not separate the cases for a match, because a match never writes an entry, yet R2 (`:311`) still records the accounts of the entry it matched.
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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm that the staged docs and spelling reruns plus the frozen CI results satisfy this docs-only round. Local PyPI resolution blocked the full rerun, and the behavior oracle exited 77 because the patch supplies prose cases. `docs/design/specs/recovery/v1.md:704`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:319`; C5 Causal adequacy — Make the commit prerequisite unambiguous so passing the swapped-out file check cannot commit a batch before ledger read-back and assertions. Add a current `resolve` case that distinguishes a lost match’s wide hold from W23. `docs/design/specs/recovery/v1.md:248`, `docs/design/specs/recovery/v1.md:265`, `docs/design/specs/recovery/v1.md:812`; **The own-entry exemption does not say whether a `rejected` row S still qualifies** (`rec:615`, `rec:633-639`). It covers any "created row S whose entry is its own write as R3 defines it", with no status. R3's definition (`rec:375-378`) has none either, but `rec:408-411` says that once a row is `rejected`, or returned to `pending` by an undo, "its entry is no write of the batch".; **The split of the hold's width omits recovery** (`rec:653-660`). It assigns `resolve`, `--reject` and `decide` to R6 and `apply` to W23. Recovery also runs W23, since a check of step 6 "runs again in recovery" (`ai:563-566`, and W23's Steps `3, 6`, `ai:629`), and `undo` starts recovery as well as `apply` (`0005` §10.4).; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 14 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
