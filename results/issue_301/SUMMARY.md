# Result — issue 301 / spec-apply-in

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A new `docs/design/specs/apply-in/v1.md` from `docs/design/templates/spec.md`, `status: draft`, with these properties:
  1. One table per object gives each field's name, JSON type, whether it may be absent or null and what that means, and its source: the staging column, configuration key or contract field it comes from. Money is integer cents with a currency, account paths are component lists, and dates are ISO dates, as in the existing contracts.
  2. It covers every input §4.4 names (`:307`): per row the proposal ID, disposition, accounts or split, amount, currency, date, narration, optional document URL, optional match hash, for a match how it was decided and its canonical identity, and for a trade create the expected clearing account; the approval baselines, with an empty set distinct from none; the FX gate's results per leg and its inputs; the clearing-account registry; the claims with their fingerprints; the holds in force; the closing-balance inputs of step 7 with each statement's checksum and each account's bookmark.
     It also covers what §4.4 does not name but the writer needs, since it cannot read staging:
     - the value date of a row, which the entry carries (§10.2, `:1704-1707`);
     - the configured order of the sources (§10.3 step 3, the canonical side);
     - the staged rows that are **not** in the batch and not yet applied, with their postings (step 3, `:1937-1947`), and every staged line of each source account, deduplicated by line key, each with its status, its matched entry and that entry's date (step 7, `:2090-2099`, `:2144-2152`);
     - the open statements of each source account in date order, each with its checksum and the line keys it holds, lines it shares with another statement included. Deduplicated lines alone do not say whether a statement is complete (`:2176-2183`, `:2766-2769`, `:2869-2872`);
     - the coverage of the admitted statements, per account and currency (step 7, `:2080-2091`, `:2109-2119`);
     - the recorded "unrelated" judgements (step 7, `:2044-2049`);
     - which rows are `applied` already, or have an `applied_entry`, with its hash (step 2, `:1825-1836`).
  2b. **The call before `apply-in`.** Step 1 runs before there is an `apply-in`: the ledger package reads the ledger, returns `coa` and `existing`, the command records the decisions, and only then the writer gets `apply-in` and "goes on with step 2" (`docs/design/architecture/06-runtime-view.md:390-398`). The specification says so and fixes the boundary:
     - The inputs of step 1 come with that first call and are listed in a table of their own: the paths of the main ledger file and of the owned file, and every kept pre-image with its path and recorded hash (`:1822-1823`).
     - What step 1 finds stays in the writer until the end of the run, under the lock: the hash of every file, the include set, the load errors, the balances, and the owned file's content and metadata. Steps 5 to 8 compare with it, and `apply-in` does not repeat it.
     - The journal has its own copy for recovery (#302). This boundary is the specification's own choice and is listed under *Open questions*.
  3. **Every check has its input.** A table has one row per check that runs **at apply, in the read-back or in recovery**: those of §10.3 steps 1, 2, 3, 5, 6, 7 and 8 (step 8: the restore runs "only if the file still holds exactly what step 5 wrote, with the metadata it was given", `:2204-2205`), those of §7, §8.2 and §18.1 that these steps repeat, the **pre-write projection** with its fixed selection order (date, then proposal ID; §18.1, `:3686-3705`), which runs before the write and is in no step of §10.3, and what makes a statement complete (`:2175-2183`). A check that runs only at proposal or in `decide` is not in it. `autobook resolve` repeats the same checks on the journal's copy of these inputs (§10.4); what it needs beyond them is #302's. Each row links the section of 0005 it comes from, with a short quote, as the review-file specification does; `build-notes.md` has the `path:line`, because 0005 is still edited and lines move. Each row names what it reads, from a **closed set** of sources: a field of `apply-in`; an input of the first call (2b); the ledger as loaded in step 1 or step 6; the writer's own result of a named step; the files as they are now. A row that reads no field of `apply-in` says so. No row says "staging" or "configuration", and none is empty. 0005 bars only staging (§4.4, "so the writer never reads staging"). That `apply-in` carries **every configuration value** the writer uses as well is this specification's own decision: recovery must check against what apply checked, "not against a configuration changed since" (§10.4, `:2241-2244`). It is listed under *Open questions* as chosen for v1.
  4. **The writer part of the review-file specification** (§18.1, `:3785-3796`; `docs/design/specs/review-file/v1.md:69`) is settled as far as `apply-in` goes: how apply queues a row; how a match's mode and the candidate set a create was approved over are carried, tied to R3's record in `docs/design/specs/review-file/v1.md`. How a decision an earlier `decide` recorded is replaced or withdrawn is **R4's** in that specification. This one links R4 and says only that `apply-in` carries the decisions as they stand after it. What the **journal** carries and how recovery refers to the approved candidate set is #302's. `v1.md:69` names #129 as the owner. #129 is the parent issue: it was split into #300, #301 and #302 and stays open until all three are done, so that line is still right and needs no edit.
  5. `apply-out` is given the same way: per row `{proposal_id, entry, status}` and, for a queued row, its **queue reason**, because staging keeps one (§10.3 step 3: "a held row is queued with the hold as its reason", "pending transfer", "transfer amounts disagree", "ambiguous transfer") and nothing else tells the pipeline. `status` is a closed set of values, and so are the reasons.
     - **Reasons.** `proposals.queue_reason` has values already: the engine's codes (`QueueCode`, `src/autobook/pipeline/rules.py:141-152`) and the fixed texts of #36 and #297. A reason the column knows is reused as it is (`account-not-open`, `currency-not-allowed`, "pending transfer"), and a new one is added only for a new cause. The table gives the origin of each, so that one cause never has two names.
     - **Outcomes.** `status` has a member for each of these, and the table says what `entry` holds in each: created; matched; queued; left out because it is in the ledger already (step 2); left out because it was `applied` and its entry is missing, so that it returns to `pending` (`:1828-1836`).
     - **The batch.** One field says how it ended: applied, refused before the write (exit 4), rolled back (exit 6), or left as a conflict (exit 4). For each, the specification says whether there is an `apply-out`, and what its rows say when nothing was applied.
     - **What staging has to record.** For each applied row the review fingerprint of the entry as validated (`applied_hash`, `:2731`). The operation ID (`:2298-2306`). Each pre-image with path, kind and hash (`:2306-2310`, `:2795-2801`), also a `rejected` one on the paths that apply nothing (`:1961-1967`, `:2210-2213`).
     - And per closing balance `asserted`, `failed` or `deferred` with the reason, the completed statements and the new bookmarks.
  6. *Conformance* has a complete synthetic document for: a create, a split, a `search` match, a `chosen` match, a trade create with an empty evidence set, a batch with only matched rows, a transfer that is searched in two accounts, and the `apply-out` of each. One `apply-out` has a queued row, one a `deferred` closing balance with its reason, one a `failed` one from a batch that was rolled back, with its `rejected` pre-image, and one a completed statement. A throwaway script, whose text and output go into `build-notes.md` and not into the patch, shows for each block that it parses, that every key in it is in the table of its object, and that every field that may not be absent is there.
  7. The index lists it as v1, draft, and the front matter has `tracking-issue: "#301"`. `git status --porcelain --untracked-files=all` in the target tree shows the two files only (plain `git diff` does not list a new file), and `nox -s gate` passes.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/README.md docs/design/specs/apply-in/v1.md)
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

Review of #301, the draft v1 apply-in/apply-out contract that gives the ledger writer and pipeline a shared interface for cash rows and S1 trade creates.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable writer boundary, a closed set of check inputs and concrete conformance cases for the future writer (#37). The draft scope identifies the applicable rows and separates recovery-journal and entry-rendering decisions (`docs/design/specs/apply-in/v1.md:29`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the spec-presence check exited 1 and the index listed only its existing contracts, reproducing the missing writer contract (`docs/design/specs/README.md:20`). |
| C3 Change | PASS | The patch stays within the two draft-spec paths. Affected-path history and closed PR file lists showed review-file work on the shared index and no earlier apply-in contract (`docs/design/specs/README.md:22`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm a full indexed gate run before sign-off. The spec-presence check went red→green, and indexing the new file cleared the frozen docs failure (230 links, zero broken), but the local full run could not install dependencies (`docs/design/specs/README.md:22`, `gate-logs/C4-ci.log:307`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make W71's inputs agree with the expected-balance rule it feeds into W72. W71 omits `unrelated` and names no result carrying it, yet the formula treats such a line as outstanding and its counterpart posting as ledger-only. An implementation following W71's declared inputs can calculate the wrong closing balance (`docs/design/specs/apply-in/v1.md:678`, `docs/design/specs/apply-in/v1.md:927`). |
| T1 Structure | PASS | The lock and step-1 snapshot remain with the writer across both calls, and the defined hand-off lets the writer validate a batch without reading staging or configuration (`docs/design/specs/apply-in/v1.md:100`). |
| T2 Shape | PASS | All 58 JSON blocks parse and match the required field sets and basic types of the draft tables. The frozen threat-model path scan found no security-relevant path touched (`docs/design/specs/apply-in/v1.md:55`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This round defines the interface for the future writer, whose entry point is still a stub. There is no changed runtime to exercise (`src/autobook/book/applier.py:14`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, so the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make C16 distinguish preserved journal evidence from the missing-evidence fallback. Returning null after failing to recover the edited entry still queues the July 8 row, so the claimed result cannot catch loss of the journal evidence. Assert the exact recovered fields or include a same-window row in an account the entry never moved that should proceed only when those fields survive (`docs/design/specs/apply-in/v1.md:4264`, `docs/design/specs/apply-in/v1.md:4384`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether #37 can start from this draft while the first call's response to a ledger with existing load errors is open. The proposal permits applying against that baseline, so the caller needs a usable hand-off without losing the ability to detect new errors (`docs/design/specs/apply-in/v1.md:5463`). |

### Verification evidence

- The target matched the patch, including the #300 entry-format prerequisite. `git stash push --include-untracked` made `test -e docs/design/specs/apply-in/v1.md` exit 1. `git stash pop` restored the patch and the same check exited 0. The independent scope check showed the index edit and the new spec.
- `python3 -I .github/docs-check/docs_links.py` scanned 200 links on the base with zero broken. With the patch restored and the new spec untracked, it scanned 201 links and reproduced the single frozen failure. With both changes in a temporary Git index, it scanned 230 links across 46 Markdown files with zero broken. The docs linter, six docs-check unit tests, ADR index checker, spelling scan and staged whitespace check also passed. The broken-link result comes from the checker's tracked-file inventory, the harness condition tracked in eduralph/pdca-harness#1119. `.github/docs-check/docs_links.py:8`, `gate-logs/C4-ci.log:307`.
- The frozen full gate ran twice and each run passed formatting, lint, types, 3,289 tests, licence checks and spelling before the docs link check failed. The independent full gate attempt reached nox but could not download its Python dependencies. The pytest verification oracle exited 77 because the docs-only patch ships no test. The testenv collection gate took its no-change branch and did not collect modules. `gate-logs/C4-ci.log:281`, `gate-logs/C4-ci.log:319`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`.
- The prior-art check queried merged history for both affected paths and checked changed filenames in closed PRs returned by the path and contract searches. The two merged index edits were for the review-file specification. The closed-unmerged search returned no PRs. [PR #201](https://github.com/Ralphovi/autobook/pull/201), [PR #290](https://github.com/Ralphovi/autobook/pull/290).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: apply-in / apply-out specification (iteration 9)

**Result: attempted to refute the four carry-forward fixes, the conformance examples and the gate evidence; could not.** There is no NEEDS-HUMAN finding. Three small defects in the text are listed below. None changes what a writer built from this document does, so none is worth another build round on its own. They can be corrected at sign-off.

## Minor findings

- `docs/design/specs/apply-in/v1.md:4265-4267`: **the stated consequence contradicts the document's own rule.** The text says that if `autobook resolve` had looked in the ledger, "it would have found none, and the row would book the payment a second time". By `:325-330`, a row with no record has `null` in both fields and may not get `[]`. The Checking line then waits, as the very next example shows (`:4269` on). The double booking follows only if `[]` is written, or if the entry as it now stands is taken for something else. Suggested wording: "Had it put `[]` there, the row would book the payment a second time."
- `docs/design/specs/apply-in/v1.md:4170`: **the new C16 vector tests nothing new for the writer.** Its `apply-in` is identical, value for value, to the third C16 case at `:3960`. An implementation passes or fails both together. What the case is about, `resolve` copying from the journal and not from the ledger, cannot be seen in `apply-in`; only a test of `resolve` under #302 can show it. The example was asked for and is correct as an illustration. It should not be counted as test evidence for the capture rule at `:310-314`.
- `docs/design/specs/apply-in/v1.md:675`, `:677`, `:679`: **`unrelated` is now in Reads of W68, W70 and W72, but by the definitions it cannot change their result.** Outstanding (`:918-919`), counterpart (`:920`) and unevidenced (`:932`) depend only on whether an *applied* line accounts for the entry. The paragraph at `:927-931` says a judgement does not change that. So the entry is harmless, but it does not fit "names every source of a check, and only these" (`:588`). The addition was requested at sign-off, and I do not suggest removing it.

## What I checked

- **Gate C4-ci (red).** The only failure in `gate-logs/C4-ci.log` is `docs/design/specs/README.md:22: broken link: apply-in/v1.md`. I copied the target's docs, sources, tests and tools into a scratch repository with the new file tracked: `docs_links.py` reports 0 broken links, `lint_docs.py` is OK, and `typos` on `docs/design/specs` passes. This supports the brief's statement that the red is false. I did not re-run the full `nox -s gate`; the frozen log shows its other sessions passing.
- **Gate C4-verify (unverifiable).** The patch changes two files under `docs/` and ships no test, so there is no red→green proof to refute. The brief expects this.
- **Patch and target agree.** The new file in `patch.diff` is identical to `docs/design/specs/apply-in/v1.md` in the target.
- **Examples.** With a script of my own I checked every JSON block for: valid JSON; exactly the fields of its table; `null` only where allowed; and basic types. In each `apply-in` I also checked that: every `line_keys` entry has a line; rows, lines and claims agree; `postings` sum to zero; `postings` and `moved_accounts` are `null` together; and `rows` are in order. No errors. Enumerated string values were not checked by the script.
- **Quotes and links.** All 81 quotations of 0005 that the script could pair with a section link occur in 0005. All in-page links resolve. The IDs W01 to W78 are all present, each once.
- **Fix 1, evidence of a lost match** (`:300-330`, `:829-846`). It is captured from ledger 1 before the exchange, copied by `resolve`, and `null` is distinct from `[]`. I looked for another check that would read a `null` `postings`: W37 to W40 take only `pending` and `approved` objects of `other_rows`, so none does. In the `null` example the line of 8 July waits and the line of 28 July is outside every window, as stated.
- **Fix 2, evidence of an `unverified` create** (`:305-309`, example from `:4685`). Both rules named there hold the Savings line of +198.00: the transfer screen on 10 July, and `moved_accounts`. The proposed postings would trigger neither.
- **Fix 3, `unrelated`** (`:673-681`). W66 and W67 had it, and W68, W70 and W72 now do. W69 and W71 turn only on applied lines. W73 and W74 read the result of step 7. I found no missing input.
- **Fix 4, C15** (`:3443` on). `from` is 2026-07-01 in both runs, and `:392-395` says the bookmark bounds the check. This agrees with 0005 §11.3, which sets `coverage_start` to the day after the bookmark only when a straddling statement is admitted. The balances add up: 1,500.00 - 25.00 - 42.90 = 1,432.10, and 1,432.10 - 12.00 - 20.00 = 1,400.10.
- **Settled points.** I did not reopen open questions 13, 22 and 29, or the rule that every currency must be confirmed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** none at runtime, because the patch adds one draft specification and one index row and no code. I reviewed it as the contract #37 will build. In that role it carries counterparty text (`rows.payee`, `rows.narration`), bank-stated amounts, dates and closing balances, a paperless document ID (`rows.document_url`), and a ledger that other programs can change during or after a run.

**Result: no finding.** Nothing here needs a human decision or a rebuild on security grounds.

## What I checked

Paths are in `docs/design/specs/apply-in/v1.md` unless another file is named. I traced each case by reading the rules against proposal 0005 and `.oss-scanner/threat_model.md`. No writer exists, so nothing could be run against an implementation.

- **Double booking (High class), evidence of a lost entry: this round's change.** The `other_row` object now takes `postings` and `moved_accounts` from the journal, never from the ledger as `autobook resolve` finds it. `null` ("not known") is distinct from `[]`. I tried four cases, and W23 queues the row in each:
  - the user moves the matched entry between the crash and `resolve` (C16);
  - an invalidated approval leaves only the old proposed destination in staging (C17);
  - a fee makes the two sides differ, -201.50 against 200.00 (C16);
  - no record exists. The entry then counts as having moved every one of the user's own accounts, and only the affected rows wait (C16).
- **Double booking, one side approved as an expense in the same batch.** Checking -200.00 is approved as an expense and Savings +200.00 as a transfer from Checking. The reciprocal pairing (W39) does not see this pair. The projection (W42) does, because the second entry would enter the first row's transfer screen, so the later row is queued. Split over two batches, W33 catches it, since the destination search ignores claims.
- **Approved is what is written (Critical class).** W54 compares date, accounts, amounts and currencies. It does not name payee, narration, value date or document URL. W59 covers those by comparing the owned file's bytes with the rendered content. A plugin that rewrites the entry at load makes it "not as written" (W56), so it then counts against the batch's own searches.
- **Partial batch and conflicts (High class).** A failure in step 6 rolls back the whole batch and never queues a single row. Every exchange back is preceded by the symbolic-link check (W06) and checked by W52 and W77. A `conflict` marks no row applied and keeps every version.
- **False reconciliation.** A crafted or wrong closing balance cannot complete a statement over an outstanding line, an unevidenced posting, a changed reconciled period or an unconfirmed second currency (W65 to W74). The checks that depend on the "unrelated" judgements (W66, W67, W68, W70, W72) now read `unrelated`.
- **Holds.** A hold without a resolvable account refuses the run instead of being dropped. A hold on any leg queues a create (W14).
- **Counterparty text and privacy.** Payee and narration are plain strings, and the entry format escapes them (`docs/design/specs/entry-format/v1.md`, R5), so a memo cannot add a line to the ledger. A refused document is reported by contract and field path, "MUST NOT repeat a value". `queue_reason` is a closed set of fixed texts, and `apply-out` has no memo field.
- **Money.** Amounts are integer cents. The two decimal fields of `apply-out` are strings, so no float enters the contract.
- **Fixtures.** Names and narrations in the examples are visibly synthetic. A search for IBAN-shaped values and e-mail addresses found none. A throwaway script parsed every JSON block. It confirmed the exact key sets of the `apply-in`, `row` and `other_row` objects, zero-sum `postings`, a `lines` object for every `line_keys` entry, and `null` in `postings` exactly where `moved_accounts` is `null`.

## Notes, not findings

- **Settled deferral.** W23 does not fully cover an `unverified` entry that was edited but keeps its `autobook-id`, for example one moved out of the match window. It also does not cover a lost entry whose amount or account was changed. The specification leaves both to #302 under *Not decided*. They fall in the High class (a transfer booked twice), so #302 should close them before the writer ships.
- **Example coverage.** Every example has `"document_url": null`, so no `apply-in` vector exercises a linked bill. The entry-format vectors cover how the link is rendered.
- **Red C4-ci.** The only failure in `gate-logs/C4-ci.log` is the broken link to `apply-in/v1.md`, which the brief explains as an untracked-file artefact of the gate. It has no security bearing.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Confirm a full indexed gate run before sign-off. The spec-presence check went red→green, and indexing the new file cleared the frozen docs failure (230 links, zero broken), but the local full run could not install dependencies (`docs/design/specs/README.md:22`, `gate-logs/C4-ci.log:307`).
- [x] C5 Causal adequacy — Make W71's inputs agree with the expected-balance rule it feeds into W72. W71 omits `unrelated` and names no result carrying it, yet the formula treats such a line as outstanding and its counterpart posting as ledger-only. An implementation following W71's declared inputs can calculate the wrong closing balance (`docs/design/specs/apply-in/v1.md:678`, `docs/design/specs/apply-in/v1.md:927`).
- [x] T5 Judgment — Make C16 distinguish preserved journal evidence from the missing-evidence fallback. Returning null after failing to recover the edited entry still queues the July 8 row, so the claimed result cannot catch loss of the journal evidence. Assert the exact recovered fields or include a same-window row in an account the entry never moved that should proceed only when those fields survive (`docs/design/specs/apply-in/v1.md:4264`, `docs/design/specs/apply-in/v1.md:4384`).
- [x] Validation — fitness-to-purpose — Decide whether #37 can start from this draft while the first call's response to a ledger with existing load errors is open. The proposal permits applying against that baseline, so the caller needs a usable hand-off without losing the ability to detect new errors (`docs/design/specs/apply-in/v1.md:5463`).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/README.md docs/design/specs/apply-in/v1.md)
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [x] **Step 1 runs before `apply-in` exists, but criteria 2 and 3 treat `apply-in` as its input.** `docs/design/architecture/06-runtime-view.md:390-398` says the step 1 read returns `coa` and `existing` to the `apply` command, which reruns the FX gate and records the decisions. "Only then" does the writer get `apply-in` "and goes on with step 2". `diagrams/booking-run-sequence.mermaid:58-63` shows the same order. So the ledger paths and pre-image hashes that step 1 checks must arrive with an earlier call, and criterion 3's step 1 rows cannot be filled from `apply-in` fields. The reverse gap is also open: steps 5 and 7 compare with step 1's file hashes, include set and load errors, and the brief does not say whether these cross in `apply-in` or stay in the writer between two calls. Decide the call boundary in the brief. Either list the step 1 results as fields, or state that the writer holds them, and take step 1 out of the `apply-in` check table or name the call that feeds it.
- [x] **`apply-out` as scoped cannot fill the staging columns that a successful apply must write.** Criterion 5 lists `entry`, `status`, queue reason, balances, completed statements and bookmarks. Missing are:
- [x] **Criterion 5 defines `entry` only for created, matched and queued rows, which leaves out other outcomes.** Step 2 drops rows already in the ledger, and it "excluded and reported" an `applied` row whose entry is missing, which then returns to `pending` (`:1825-1836`). There are also the rows of a batch that was rolled back (exit 6), refused or left in conflict (exit 4). The brief requires a closed `status` set but names no members and does not say whether `apply-out` exists at all on exit 4 or 6. Yet criterion 6 demands an `apply-out` with a `failed` balance, which is a rolled-back batch. Name these outcomes in the criterion.
- [x] **The step 7 input list is not enough to decide completion.** Criterion 2 asks for "every staged line of each source account, deduplicated by line key". Completion needs to know which lines belong to which statement: a statement completes only if every line of it is applied and every earlier open statement's lines are too (`:2176-2180`, `:2837`, `:2869`). Deduplicating on `(source_account, line_key)` loses the membership that `statement_lines` holds per `statement_checksum` (`:2766-2769`). Each line's status and matched entry are needed as well. Ask for the open statements in date order with their line keys, plus the deduplicated lines, and add a completion row to criterion 3's table.
- [x] **Criterion 3's pass rule refutes correct rows.** It says each row "names the fields it reads" and "one check without its input refutes it". Many checks in the named steps read no `apply-in` field, only the ledger or the writer's own earlier results: no new load error, balances moved by exactly the postings, owned-file bytes and metadata unchanged, live files re-hashed (step 7, `:1994-2019`, `:2193`). Allow a closed set of non-field sources, such as "ledger as loaded" and "writer's own state from step N", so that a truly missing field can be told apart from a check that needs none.
- [x] **The check table's step list leaves out checks that run at apply.** Step 8's conditional restore ("only if the file still holds exactly what step 5 wrote, with the metadata it was given") is not among "steps 1, 2, 3, 5, 6 and 7". The projected-write check and the fixed selection order (date, then proposal ID) run "before the write" (`:3686-3702`) but are not written in any §10.3 step, so "that these steps repeat" leaves it unclear whether they count. Name both explicitly.
- [x] **Criterion 4 reopens something the review-file specification already settles.** It asks this specification to settle "how a decision an earlier `decide` recorded is replaced or withdrawn". `docs/design/specs/review-file/v1.md:42` puts that in its own scope and R4 (`:707`) defines it. Its `:69` leaves the writer part only what `apply-in` and the journal carry, recovery's reference to the approved set, and how apply queues a row. Decisions are also recorded before `apply-in` is built (`booking-run-sequence.mermaid:62-63`). As written, Do would produce a second normative definition of R4. Reduce this to: cite R4, and state that `apply-in` carries only the resulting decisions.
- [x] **The closed set of queue reasons has no stated source and ignores the existing one.** The code already has a closed `QueueCode` set of kebab-case codes for queued rows (`src/autobook/pipeline/rules.py:141-152`), including `account-not-open` and `currency-not-allowed`, which step 3 can also hit. The brief quotes prose reasons from 0005 instead ("pending transfer") and its prior-art line does not mention `QueueCode`. Say whether the writer's reasons reuse those codes, extend them or form a separate set. Otherwise one staging column gets two vocabularies.
- [x] **The dependency resolves but is not accepted, and the ordering note states otherwise as fact.** `dependency-state.json` gives #300 as `AWAITING_SIGNOFF`. The brief says "its accepted patch is in the base", but at `d13e147` `docs/design/specs/README.md` lists only the review file and there is no entry-format specification. If #300 is revised or rejected, `apply-out.entry` and the rendering references cite nothing. Make its acceptance a precondition of starting Do.
- [x] **`path:line` citations inside the new specification will go stale.** Criterion 3 requires each row to cite 0005 as `path:line`. 0005 is still a draft, which ADR-0004 lets anyone "edit freely", so any insertion shifts the lines without a gate noticing. The review-file specification cites sections with links instead. Require a section link plus a short quote in the specification, and keep line numbers for `build-notes.md`.
- [x] **The match to the tracker thread could not be checked.** This run had no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. The claims about #129, #300 and #302 (the split, and #302 owning the journal part), and whether a maintainer comment was ignored, are therefore unverified. Someone with the thread should confirm them.
- [x] C1 Spec — Confirm prior work by both affected paths before adopting this as the first field-level contract. The path-scoped log contains one synthetic base commit and no closed or rejected work, while the base architecture delegates the field list to this spec (`docs/design/architecture/05-building-block-view.md:244`).
- [x] **The red C4-ci gate looks like a harness artefact, not a defect in the patch.** `gate-logs/C4-ci.log` fails only on `docs/design/specs/README.md:22: broken link: apply-in/v1.md`. `docs_links.py` accepts only files in `git ls-files`, and the new file is untracked in the tree. With a temporary index that includes it, I got "228 relative links in 46 Markdown files, 0 broken", and `adr_index.py`, which the failed session never reached, reported 0 problems. The gate as recorded is still `fail`, so criterion 7 ("`nox -s gate` passes") is unproven until a run with the file tracked. I did not re-run the full `nox` gate.
- [x] C1 Spec — Confirm prior art by both affected paths before adopting the new contract — the architecture delegates the field list, and the supplied history is a single synthetic base commit with no merged or closed/rejected search evidence (`docs/design/architecture/05-building-block-view.md:244`, `docs/design/specs/README.md:22`).
- [x] **One mis-delivered file can block `apply` for every account, with no clearing path.** `docs/design/specs/apply-in/v1.md:392` makes the command refuse the whole run (exit 2) when a hold resolves to no account. It assumes this only happens for a source that was removed ("configuring the source **again**", `:394`).
- [x] **The C4-ci red is not a defect in this patch, and another build round cannot clear it.** The only failure is `docs/design/specs/README.md:22: broken link: apply-in/v1.md` (`gate-logs/C4-ci.log`). `docs_links.py` resolves links against `git ls-files`, and the new file is untracked in the gate's tree. In a scratch copy with the file staged, `lint_docs.py`, `docs_links.py` (229 links, 0 broken) and `adr_index.py` all pass; the frozen run never reached the last one. The other sessions in the log are green. I did not re-run the full `nox -s gate`. The harness has to index new files before it runs the gate; the previous round was sent back for the same red.
- [x] **Low** (it fails closed and loudly, but it blocks all booking). `docs/design/specs/apply-in/v1.md:392-395`: **one OFX file for an account the user never configured can stop every `apply`.**
- [x] external dependency: gate-worktree-tracks-added-files — Check's tree does not track a file the patch adds (eduralph/pdca-harness#1119), so C4-ci reports one false broken link, to docs/design/specs/apply-in/v1.md. With the file tracked, the full nox -s gate passes.
- [x] C3 Change — Confirm prior art by both affected paths before adopting the draft. The patch stays within the new spec and its index, but the supplied history is a single synthetic base commit and contains no closed or rejected work (`docs/design/specs/README.md:22`, `docs/design/specs/apply-in/v1.md:29`, `brief.md:40`).
- [x] T5 Judgment — Decide whether an edit on or before a bookmark may roll back a later batch for that account. The draft's cumulative assertion can block later applies while proposal 0005 describes the historical discrepancy as report-only (`docs/design/specs/apply-in/v1.md:3528`, `docs/design/proposals/draft/0005-beancount-ledger.md:2964`).
- [x] **The red `C4-ci` row is not evidence against the patch, and another rebuild will probably not clear it.** The only failure is `docs/design/specs/README.md:22: broken link: apply-in/v1.md` (`gate-logs/C4-ci.log`). `git status` in the target shows `docs/design/specs/apply-in/` as untracked. In a scratch copy with the file in the index, `docs_links.py` reports 0 broken links and `lint_docs.py` is OK. In the frozen log every other session of the gate passed. This is the third round with the same cause, so the harness has to index new files before it runs the gate. I did not run the full `nox -s gate` on an indexed tree, so criterion 7 is still unproven end to end.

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
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- #301: before #37 starts, decide what the first call returns for a ledger with existing load errors.
- #301: correct the C16 sentence at `v1.md:4265`; #302 needs a `resolve` test that journal evidence survives an edit.
