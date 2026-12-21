# Result — issue 194 / review-file-parser-and-decide

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A new module `tests/test_decide.py` passes with the patch and fails with the production change reverted. It uses only synthetic data: a synthetic Beancount ledger and `config.toml` in `tmp_path`, a staging store under `XDG_DATA_HOME=tmp_path` seeded through the store API, and review files written by #32's writer or built by hand per the spec. It asserts:
  - **(A1)** Reordered rows and deleted rows parse to the same decisions by ID. An implicit withdrawal (a row the file omits, or no longer marks `a`) applies only to `approved` rows (0005 `:1545-1550`). These cases are seeded in staging with SQL on the base schema:
    - an `approved` row the file omits returns to `pending`, with `approved_account` and `approved_splits` cleared;
    - an `approved` row whose earlier `m` recorded `matched_entry` with `match_source = 'chosen'`, and which the file no longer carries, gets `matched_entry` and `match_source` cleared, and is decided by this file alone;
    - an orphaned row that an earlier `m` had rebound gets its old `matched_entry` restored from `human_correction` (0005 `:1550-1554`);
    - an omitted `rejected`, `skipped` or `unverified` row is unchanged, byte for byte, in every column.
  - **(A2)** Each of these aborts with **exit 5** and its line number:
    - a typo'd account;
    - an unknown ID;
    - a duplicate ID or posting line;
    - an unknown status;
    - a date, amount or currency that differs from staging;
    - a split posting line whose amount or source account differs;
    - a posting line with no parent, or a parent missing a posting;
    - an edit of a trade line's clearing destination;
    - two `m` on one entry in one account and currency.

    On every abort, the staging file is **byte-identical** before and after.
  - **(A3)** Each of these exits **3** and records nothing: a file with no header; a header naming no recorded review; a row whose `revision` differs from the one recorded in that review's `row_revisions` (a re-proposed row); and a row not in that review's `row_revisions` (0005 `:1519-1528`). That is the whole meaning of "stale" in this slice. The version-tuple comparison and the per-row classifier/normaliser version check (0005 `:1414-1418`, `:1515-1518`) are the §9.3 gate, which is not built. #32 records `version_tuple` NULL, and `decide` skips the comparison while no validated tuple exists. The PR body states this.
  - **(A4)** Decisions are recorded as follows:
    - `a` records `approved` with `approved_account`, plus `approved_splits` for a split.
    - `s` records `skipped`.
    - `x` records `rejected`.
    - Each row records the difference between proposed and saved in `human_correction`. It is **NULL when the saved destination equals the proposal**, so `human_correction IS NOT NULL` means "corrected" (#179's staleness counts on this).
    - An `m` on a candidate records `matched_entry` and `match_source = 'chosen'`. This is tested by calling the record step with typed decisions, since no review rendered from staging can show a candidate before order 7.
    - A decision on an `unverified` row (seeded with SQL) is staging-only. `a` sets the reapproval and the row stays `unverified`. `x` rejects the row and gives it a new `revision`. `s` changes nothing. The S2 trade-group extension (0005 `:1534-1536`, "rejects the group's unresolved rows together") is out of scope: no group model exists in `src/`. The PR body names it as the extension S2 must add.
    - A staging reader yields the decided rows whose saved destination differs from the proposal as `classifier.IndexRow` with provenance `corrected`. It yields no `corpus` contract rows (`contracts.py:75-77`).
    - `--check` parses and validates but records nothing.
    - **Parser level** (the pure function, on synthetic typed facts): candidate lines with `m`, and the evidence-only "unrelated" decision, parse to their typed decisions as the spec says, including the approved candidate set (the spec's R3). At `decide` level, a file carrying such a line exits 5, because no review in staging can have shown one before correlation (order 7). Nothing persists them yet: they get their storage with the slice that produces candidates.
  - **(A5)** Each of the parser abuse cases (#33's 2026-11-21 comment, `sources/issue-33.md`) aborts with exit 5 and records nothing:
    - a file over the parser's size limit, and a line over its line-length limit;
    - a malformed ID;
    - a posting number out of range;
    - an account not in the chart;
    - invalid UTF-8, and a UTF-8 BOM;
    - a NUL or other control character outside the escaped description column;
    - an encoding trick: a bidi control, or an account that differs from a chart account only by a homoglyph (accounts are compared byte-exact, never normalised);
    - a split whose postings, the source posting included, do not sum to exactly zero (`14-threat-model.md:76`).

    A file holding a memo with an injected newline and fake row, rendered by #32's renderer, parses to exactly the rows #32 rendered (the round-trip of #32's criterion (7)). No standard-error text quotes a memo, a description or a typed account.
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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (77 of 81 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: AGENTS.md docs/design/architecture/14-threat-model.md src
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Add `autobook decide` to validate saved review files against staging and the live chart of accounts, then record their decisions atomically in staging.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines whole-file recording, stale review criteria, supported row kinds and a staging-only scope that can be checked against the review-file contract (brief.md:4, brief.md:29, brief.md:53). |
| C2 Reproduction (red pre-fix) | N/A | This is new functionality. The base CLI’s rejection of `decide` is covered by the C4 red leg (brief.md:55, gate-logs/C4-verify.log:660). |
| C3 Change | PASS | The new command leaves booking to the future writer and puts decision reads and writes in the same SQLite transaction under the approved staging-only exception (AGENTS.md:211, src/autobook/cli.py:454, src/autobook/cli.py:470). |
| C4 Verification (red→green) | PASS | I reproduced 77 failures and 4 passes with production changes reverted and 81 passes with the patch. Frozen CI and container collection passed (gate-logs/C4-verify.log:13, gate-logs/C4-verify.log:8841, gate-logs/C4-ci.log:130, gate-logs/C4-testenv-collect.log:41). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Fix two approval errors reproduced with typed review facts. A saved pre-marked match can reverse a later rejection, and an edited destination can silently confirm the old match, even when the edited account is closed (src/autobook/pipeline/decide.py:240, src/autobook/pipeline/review_parser.py:719, docs/design/specs/review-file/v1.md:1011, docs/design/specs/review-file/v1.md:1858). |
| T1 Structure | PASS | The parser can be exercised independently of SQLite and the command can give validation and recording the same staging snapshot (src/autobook/pipeline/review_parser.py:835, src/autobook/pipeline/decide.py:551, src/autobook/staging.py:445). |
| T2 Shape | NEEDS-HUMAN | Confirm the scanner threat model is updated for a live input that can change staging. It still lists hand-back parsing as designed only, while chapter 14 records the parser tests as built (gate-logs/T2-threat-model.log:10, .oss-scanner/threat_model.md:402, docs/design/architecture/14-threat-model.md:154). |
| T3 Runtime | FAIL | Preserve staging bytes on refusal and in `--check`. The real CLI returned exit 5 for invalid UTF-8 but committed a v1-to-v2 migration before validation (src/autobook/cli.py:464, src/autobook/staging.py:399, brief.md:38). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive `contribcheck` audit reruns at publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected file path against merged history and closed or rejected work. The supplied path-scoped Git query returned only the synthetic base commit, and the brief’s tracker summary lacks a path-by-path record (brief.md:91). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the staging-only hand-back meets the intended review workflow and whether the UTF-8, LF-only and size limits fit the driver and editor users will use (docs/design/architecture/05-building-block-view.md:1339, docs/design/architecture/05-building-block-view.md:1371). |

### Findings

- **Saved match after rejection.** A synthetic review pre-marked a chosen match under `no_chosen_match`. With that same row now rejected and its claim released, saving the older review as written produced a plan to restore `approved`. G2 requires exit 5 when a review tries to reassert a claim the row no longer holds. The check must cover later decisions that keep the same revision. See `src/autobook/pipeline/decide.py:240`, `src/autobook/pipeline/decide.py:487` and `docs/design/specs/review-file/v1.md:1011`.
- **Edited destination and a proposed automatic match.** On a synthetic row with an editable expense destination, saving `a` with a different open expense account decoded as `confirm` and planned approval of the old match. The same probe with a closed expense account also planned approval. C129 requires a create to the edited expense account when the search set is unchanged, and L1 requires the closed destination to be refused. See `src/autobook/pipeline/review_parser.py:719`, `src/autobook/pipeline/review_parser.py:792`, `docs/design/specs/review-file/v1.md:895` and `docs/design/specs/review-file/v1.md:1858`.
- **Legacy staging on refusal.** On separate v1 stores, `decide --check` returned exit 3 for a missing header and exit 5 for invalid UTF-8. Both calls changed the database bytes and left `user_version` at 2. The CLI currently opens staging through the migration path before parsing the file. The bundle fixture starts with a v2 store, so its byte-identity assertions do not exercise this case. See `src/autobook/cli.py:464`, `src/autobook/staging.py:406` and `tests/test_decide.py:100`.

### Verification environment

I used Python 3.13 with the real Beancount runtime on scratch copies of the supplied base and patch. The changed Python files passed local Ruff formatting and lint checks, and the docs and spelling checks passed. The local broad suite passed 2,194 tests. Its 100 Paperless failures or setup errors came from denied socket operations. Docker access was denied, and local collection skipped Fava and GnuCash modules. The frozen Python 3.14 CI run passed 2,297 tests, and the frozen container run collected 2,317. See `gate-logs/C4-ci.log:100` and `gate-logs/C4-testenv-collect.log:41`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue #194 (review-file parser and `autobook decide`)

**Summary.** I tried to refute the red→green evidence and could not. The parser's framing, ID, column and account checks held against every concrete input I built. The findings below are mainly about a spec change the builder made, an overloaded column, and design choices that are hidden today but will matter once later slices add data. None of them is a broken abort path.

## The evidence

- **The red→green holds. I could not refute it.** In `gate-logs/C4-verify.log`, 77 of 81 tests fail on the red leg, every `tests/test_decide.py` test among them. They fail for the right reasons: `ModuleNotFoundError: autobook.pipeline.review_parser`, or argparse `invalid choice: 'decide'` turned into `pytest.fail` (`tests/test_decide.py:166-167`). They pass on the green leg. The tests run the production path, not a copy:
  - `World.review()` calls `cli.main(["review-file"])` (`tests/test_decide.py:151-155`).
  - `World.decide()` calls `cli.main(["decide", …])` (`tests/test_decide.py:157-170`).
  - `refused()` asserts that the staging SHA-256 is byte-identical, that the exit code is right, and that no memo, name or typed account appears on stderr (`tests/test_decide.py:194-201`).
  - `test_the_unchanged_file_those_aborts_start_from_is_accepted` (`:635-640`) is the control: it shows the A2 aborts are not caused by the fixture.

  I could not re-run the CLI suite here because `beancount` is not installed in this sandbox. That is a toolchain gap, not a refutation. The frozen log decides the gate, and I ran the parser module directly for the probes below.
- **The abuse-case tests are weaker than their names (not tagged; it only affects what the tests prove).** `test_the_parsers_abuse_cases_abort_and_record_nothing` checks only exit 5 and `review file line \d+:` (`tests/test_decide.py:1215-1219`), not the reason. Some cases therefore reach a different check than their name says. I confirmed one by running the parser regexes: "a no-break space" (`:1194`) puts the NBSP right after the row ID. `_ID` takes `ABCDEF\xa0` as the row part, and `_ROW_ID` rejects it (`src/autobook/pipeline/review_parser.py:62-65, 324-325`). So the test exercises "malformed ID", never an NBSP in the account column. It is still refused, so this is not a defect. Asserting the reason per case would make the A5 evidence say what it claims.

## The fix

- NEEDS-HUMAN [human] — **The builder changed the spec on the double-booking surface, and the human should ratify it.**
  - **The change.** The patch adds this sentence to the spec: "So is `a` on a row for which the review record holds no `shown` … recorded as usual" (`docs/design/specs/review-file/v1.md:684-686`). The code matches it: `searches_changed` requires `bool(baseline.get("shown"))` (`src/autobook/pipeline/review_parser.py:784-790`).
  - **Why it is reachable on every row today.** A review written from staging has no screens. The renderer writes no baseline for such a row (`src/autobook/pipeline/review_file.py:709`).
  - **The failing case.** On a plain `Expenses:Food` row, the user types `Assets:Savings` (one of their own accounts, open, EUR) and saves `a`. The row is recorded `approved` as a create to that account, although no transfer screen ever ran.
  - **Before the patch,** the R3 text said an edit whose postings give "one more" search is not an approval. This case gives exactly one more search, so the row would have stayed queued with the edit.
  - **Why a human must decide.** The patch relies on `apply` (#38, not built) to search again (`docs/design/architecture/05-building-block-view.md:1393-1396`). That makes a spec rule depend on a component that does not exist yet.
- NEEDS-HUMAN [human] — **`human_correction IS NOT NULL` no longer means "corrected", which contradicts brief A4.**
  - **What the brief claims.** A4 says #179 relies on "NULL when the saved destination equals the proposal".
  - **What the code writes.** `rebind` writes the former `matched_entry`, `match_source` and `applied_entry` into `human_correction` with no destination edit (`src/autobook/pipeline/decide.py:413-419`). `rebind_unverified` does the same (`:445-446`), and `reject` keeps that record (`:430-437`). A rebound row with an unchanged destination is therefore "corrected" to any `IS NOT NULL` counter.
  - **Who decides.** Spec R4 (`v1.md:833, 861, 870`) requires this shape, so the spec and the brief conflict, and that needs a decision for #179. It can only be reached through `decide.record()` today, not through the CLI.
- NEEDS-HUMAN [human] — **`decide` guesses which rows are trade lines, and the file shown to the user does not match.**
  - **The guess.** `_staged` treats any row whose proposed account is in `clearing_accounts` as a trade line with a fixed destination. That includes `retired` clearing accounts (`src/autobook/pipeline/decide.py:84-96`; `src/autobook/staging.py:591-596`).
  - **The renderer disagrees.** `_from_staging` never sets `clearing_destination` (`src/autobook/pipeline/review_file.py:732-749`). The file therefore shows that account as an ordinary editable column, without the "trade line: the clearing account is fixed" comment (`review_file.py:494-495`).
  - **The failing case.** A non-trade line is proposed to a clearing account, for example by kNN from ledger history. The user corrects it to `Expenses:Food`. `decide` exits 5 with "a trade line's clearing account is fixed", for a restriction the file never showed. The inverse also fails: a misclassified non-trade row marked `a` whose proposed clearing account is closed is quietly queued, when it should be refused.
  - **Why it is hidden today.** Nothing writes `clearing_accounts` yet. A proper fix needs a trade flag in staging, which means a schema change, and this bundle allows none.
- NEEDS-HUMAN [human] — **Corrections may be counted twice in the kNN index once a consumer exists.** `Store.corrected()` returns both `approved` and `applied` rows (`src/autobook/staging.py:598-609`). Once a corrected row is applied, the ledger `corpus` also yields that same transaction as `observed`. An index fed from both then counts one transaction twice, which inflates the neighbour vote: the rubric's *abstention-erosion* class. Nothing feeds an index yet (`05-building-block-view.md:1367-1369`). The design question of which source wins after apply should be settled before one does.
- **Probed and could not break:**
  - **Framing:** `_decode` (`review_parser.py:215-240`) for size, line length, BOM, invalid UTF-8, CR/tab/NUL/bidi/U+2028 and the final LF.
  - **Duplicates:** duplicate row, posting and candidate IDs, keyed on `(proposal, candidate, number)` (`:352-354`).
  - **Posting numbers:** a leading zero (`.01`) or an unbounded number is refused by the regex (`:62-64`).
  - **Parent lines:** a missing parent or a missing posting (`:373-383, 488-492`).
  - **Column shifts:** an echoed memo cannot shift columns, because the renderer turns whitespace into U+FFFD (`review_file.py:443-445`).
  - **Accounts:** compared byte-exact through a tuple dict, so a homoglyph is a different account (`review_parser.py:391, 435`).
  - **Atomicity:** `Store.transaction` rolls back on any `BaseException` (`staging.py:445-457`). A JSON or `KeyError` fault in staging data ends in exit 2 with no row text (`src/autobook/cli.py:480-484`).
  - **Re-running** the same file is a no-op, because `_plan` drops unchanged columns (`decide.py:509-513`).

## The verdict

- NEEDS-HUMAN [impl] — **The scanner threat model was not updated, which is why T2 is UNVERIFIABLE** (`gate-logs/T2-threat-model.log`). `.oss-scanner/threat_model.md:402-403` still says the review file's "reading it back [is] designed only". `:54` and `:58-60` still say only `review-file` writes `reviews`, and that what "`decide` do[es] with the store" is "designed only". This patch builds the parser for input #5, "The review file as handed back" (`:513-515`), and a `decide` that writes the decision columns of `proposals`. That is a newly built trust-boundary input, and under the AGENTS.md *Docs currency* rule the stale text has to be updated in the same PR. The builder updated `14-threat-model.md` but not the file the gate checks.
- **A smaller inaccuracy (not tagged).** `14-threat-model.md:154-157` (patched) describes the parser abuse cases as "built" with "encoding tricks". Some of the named cases only show that some exit-5 path fired (see the abuse-case bullet above). The claim is directionally true, but its precision is overstated.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review — issue 194 (`autobook decide`, review-file parser)

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model *Where untrusted input enters* item 5). That covers the user's edits, which are trusted intent, and the counterparty memo/name text the renderer echoes into it (item 1). Staging facts and the chart of accounts are read as trusted. The ledger is only read, through `_read_ledger`, and no model backend is touched.

## Findings

- NEEDS-HUMAN [impl] — **Low** (availability; nothing wrong is recorded). `src/autobook/pipeline/review_parser.py:54`, `:223-225` against `src/autobook/pipeline/review_file.py:541`. **Input:** the OFX `NAME`/memo, written by a counterparty. `statement_source.py:10` reads it with "no length limit, and nothing trimmed", and the renderer echoes it as the description column without truncating it. **What goes wrong:** one long payee name makes `review-file` write a file that its own parser then refuses (exit 5). Every decision in that review is blocked until the user finds and edits that line by hand. The 4 MiB file limit (`:53`, `:217`) can be reached the same way by many long-memo lines in one statement. The refusal is loud, rolls back and quotes nothing, so this is a round-trip break, not a wrong booking. **Reproducer (run, synthetic):** using the `World` fixture from `tests/test_decide.py`: `world.stage(name="SYNTHETIC " + "X"*9000, proposed_account=FOOD)`, then `world.decide(world.review())` with the file unedited, returns exit 5 with `review file line 3: the line is longer than 8192 bytes`. **Fix:** either the renderer elides the echoed description so a rendered line fits the limit, or the line limit counts only the columns before the description. Add this round-trip case beside `test_a_memo_with_an_injected_row_round_trips_as_one_row` (`tests/test_decide.py:1239`), which covers only the injected newline.
- NEEDS-HUMAN [impl] — **Low** (needs account names the user created). `src/autobook/pipeline/review_parser.py:428-437`, used at `:476` and `:504`. **Input:** an account column the user leaves untouched. **What goes wrong:** when the column is not typed over, the saved destination is `_parsed(column)`, which parses the *displayed* text. It is not the staged `row.destination`. `_column` (`review_file.py:443-445`) turns whitespace and Cc/Cf characters into U+FFFD. Suppose the ledger opens both `Expenses:A​B` (proposed) and `Expenses:A�B`, and the user marks the untouched row `a`. Then `approved_account` is recorded as the *other* account, with `typed_over=False` and `human_correction` NULL. That breaks the brief's "`human_correction IS NOT NULL` means corrected" invariant, and `staging.Store.corrected` (`staging.py`, the `approved_account IS NOT proposed_account` clause) would still yield the row as `corrected`. Without such a second account it fails loudly ("no such account"). **Test (not run; it needs a synthetic ledger with both accounts):** stage the proposal on the first account, mark it `a` unedited, and check that `approved_account` comes back as the U+FFFD account. **Fix:** when the column is not typed over, use the staged account. Better, refuse `a` on a row whose account the renderer could not show as proposed, matching the renderer's rule that such a row is never pre-marked (threat model, *Review file*).
- NEEDS-HUMAN [impl] — **Low** (docs currency, T2 `unverifiable`, `gate-logs/T2-threat-model.log`). `.oss-scanner/threat_model.md:402-420` still says reading the review file back is "designed only". `:58-60` still lists what `decide` does with the store as designed only. `:880-883` keeps the review-file parser's abuse-case tests under *Known gaps*. The patch builds all three and updates chapter 14, but it does not touch this file. That file says "each change that lands code updates this file to describe the code". **Fix:** describe the built parser there: framing limits, UTF-8 without BOM, LF only, control/bidi refusal, byte-exact accounts, `decide` under `BEGIN IMMEDIATE`, exit 3/5. Narrow the *Known gaps* bullet to the adapter boundary, as the ch.14 edit does.

## What I checked, no finding

- **Row structure comes from the parser, not from the text** (item 5). Lines split on `\n` only (`review_parser.py:231`). Cc/Cf/Cs/Zl/Zp anywhere in the file is refused (`:232-237`). Columns are ASCII-space tokens, and the description is never read (`:304-317`). An injected memo row is covered by `tests/test_decide.py:1239`. Comment lines (`:342`) can't be forged, because echoed text never starts a line.
- **What is approved is what was shown.** Matching is by ID through the review's `row_revisions` (`:320-333`). Duplicates are refused (`:352-354`). Date, amount and currency are compared with the renderer's own `_money` (`:456-459`). Split amounts are taken from staging, not from the file (`:502`, `:512`), and must sum exactly to zero (`:513-514`). The source account and a trade's clearing account cannot be edited (`:474-475`, `:496-497`). Typed accounts are compared byte-exact (`:435`). Open date and currency are checked for every create (`:395-404`, `:740-753`). A source account as destination is refused (`:440-446`). Money stays integer cents throughout, with no float.
- **Atomicity.** Every staging read and write happens inside one `store.transaction()` (`cli.py:465-467`). Every refusal raises before `_write`, so it rolls back, and `--check` skips `_write` (`decide.py:572-575`). `decide_row` writes only the existing v2 decision columns, with parameterised SQL.
- **Stderr.** Refusals carry a line number, a fixed reason and the Autobook row ID only. Generic `TypeError`/`ValueError`/`KeyError` are swallowed without their text (`cli.py:481-485`). The tests assert that no `SECRETS` appear (`tests/test_decide.py:200`).
- **Resource use.** The read is capped at `MAX_FILE_BYTES + 1` (`cli.py:460`). The posting number is bounded by the regex (`review_parser.py:63`). The parse is linear apart from the `endswith` scan, which runs once, and only on a line that is about to be refused.
- **Settled or out of scope, not raised:** the version gate (`# deferred: #46`, `decide.py:560`), the writer lock and the journal refusal (#38, AGENTS.md scoped exception), the hand-back privacy check (child-2, including a FIFO path blocking `open`), and the predicate-less `record()` path for `m`/rebind. `record()` is not wired to the CLI: `decide` refuses every candidate decision (`decide.py:563-571`), and its docstring names the missing predicate check.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Fix two approval errors reproduced with typed review facts. A saved pre-marked match can reverse a later rejection, and an edited destination can silently confirm the old match, even when the edited account is closed (src/autobook/pipeline/decide.py:240, src/autobook/pipeline/review_parser.py:719, docs/design/specs/review-file/v1.md:1011, docs/design/specs/review-file/v1.md:1858).
- [ ] T2 Shape — Confirm the scanner threat model is updated for a live input that can change staging. It still lists hand-back parsing as designed only, while chapter 14 records the parser tests as built (gate-logs/T2-threat-model.log:10, .oss-scanner/threat_model.md:402, docs/design/architecture/14-threat-model.md:154).
- [ ] T5 Judgment — Confirm prior art by affected file path against merged history and closed or rejected work. The supplied path-scoped Git query returned only the synthetic base commit, and the brief’s tracker summary lacks a path-by-path record (brief.md:91).
- [ ] Validation — fitness-to-purpose — Decide whether the staging-only hand-back meets the intended review workflow and whether the UTF-8, LF-only and size limits fit the driver and editor users will use (docs/design/architecture/05-building-block-view.md:1339, docs/design/architecture/05-building-block-view.md:1371).
- [ ] **The builder changed the spec on the double-booking surface, and the human should ratify it.**
- [ ] **`human_correction IS NOT NULL` no longer means "corrected", which contradicts brief A4.**
- [ ] **`decide` guesses which rows are trade lines, and the file shown to the user does not match.**
- [ ] **Corrections may be counted twice in the kNN index once a consumer exists.** `Store.corrected()` returns both `approved` and `applied` rows (`src/autobook/staging.py:598-609`). Once a corrected row is applied, the ledger `corpus` also yields that same transaction as `observed`. An index fed from both then counts one transaction twice, which inflates the neighbour vote: the rubric's *abstention-erosion* class. Nothing feeds an index yet (`05-building-block-view.md:1367-1369`). The design question of which source wins after apply should be settled before one does.
- [ ] **The scanner threat model was not updated, which is why T2 is UNVERIFIABLE** (`gate-logs/T2-threat-model.log`). `.oss-scanner/threat_model.md:402-403` still says the review file's "reading it back [is] designed only". `:54` and `:58-60` still say only `review-file` writes `reviews`, and that what "`decide` do[es] with the store" is "designed only". This patch builds the parser for input #5, "The review file as handed back" (`:513-515`), and a `decide` that writes the decision columns of `proposals`. That is a newly built trust-boundary input, and under the AGENTS.md *Docs currency* rule the stale text has to be updated in the same PR. The builder updated `14-threat-model.md` but not the file the gate checks.
- [ ] **Low** (availability; nothing wrong is recorded). `src/autobook/pipeline/review_parser.py:54`, `:223-225` against `src/autobook/pipeline/review_file.py:541`. **Input:** the OFX `NAME`/memo, written by a counterparty. `statement_source.py:10` reads it with "no length limit, and nothing trimmed", and the renderer echoes it as the description column without truncating it. **What goes wrong:** one long payee name makes `review-file` write a file that its own parser then refuses (exit 5). Every decision in that review is blocked until the user finds and edits that line by hand. The 4 MiB file limit (`:53`, `:217`) can be reached the same way by many long-memo lines in one statement. The refusal is loud, rolls back and quotes nothing, so this is a round-trip break, not a wrong booking. **Reproducer (run, synthetic):** using the `World` fixture from `tests/test_decide.py`: `world.stage(name="SYNTHETIC " + "X"*9000, proposed_account=FOOD)`, then `world.decide(world.review())` with the file unedited, returns exit 5 with `review file line 3: the line is longer than 8192 bytes`. **Fix:** either the renderer elides the echoed description so a rendered line fits the limit, or the line limit counts only the columns before the description. Add this round-trip case beside `test_a_memo_with_an_injected_row_round_trips_as_one_row` (`tests/test_decide.py:1239`), which covers only the injected newline.
- [ ] **Low** (needs account names the user created). `src/autobook/pipeline/review_parser.py:428-437`, used at `:476` and `:504`. **Input:** an account column the user leaves untouched. **What goes wrong:** when the column is not typed over, the saved destination is `_parsed(column)`, which parses the *displayed* text. It is not the staged `row.destination`. `_column` (`review_file.py:443-445`) turns whitespace and Cc/Cf characters into U+FFFD. Suppose the ledger opens both `Expenses:A​B` (proposed) and `Expenses:A�B`, and the user marks the untouched row `a`. Then `approved_account` is recorded as the *other* account, with `typed_over=False` and `human_correction` NULL. That breaks the brief's "`human_correction IS NOT NULL` means corrected" invariant, and `staging.Store.corrected` (`staging.py`, the `approved_account IS NOT proposed_account` clause) would still yield the row as `corrected`. Without such a second account it fails loudly ("no such account"). **Test (not run; it needs a synthetic ledger with both accounts):** stage the proposal on the first account, mark it `a` unedited, and check that `approved_account` comes back as the U+FFFD account. **Fix:** when the column is not typed over, use the staged account. Better, refuse `a` on a row whose account the renderer could not show as proposed, matching the renderer's rule that such a row is never pre-marked (threat model, *Review file*).
- [ ] **Low** (docs currency, T2 `unverifiable`, `gate-logs/T2-threat-model.log`). `.oss-scanner/threat_model.md:402-420` still says reading the review file back is "designed only". `:58-60` still lists what `decide` does with the store as designed only. `:880-883` keeps the review-file parser's abuse-case tests under *Known gaps*. The patch builds all three and updates chapter 14, but it does not touch this file. That file says "each change that lands code updates this file to describe the code". **Fix:** describe the built parser there: framing limits, UTF-8 without BOM, LF only, control/bidi refusal, byte-exact accounts, `decide` under `BEGIN IMMEDIATE`, exit 3/5. Narrow the *Known gaps* bullet to the adapter boundary, as the ch.14 edit does.
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: AGENTS.md docs/design/architecture/14-threat-model.md src
- [ ] **There is no tracker record to check the problem statement against.** The sandbox holds only `brief.md` and `dependency-state.json`: no `notes.json` and no `sources/`. So the brief's framing ("missing functionality", the 2026-12-10 binding decision that the parser is pure and covers every row kind, the "lesson of #27") cannot be checked against the thread. The code side holds up: `cli.py:95-151` has only `export`/`propose`/`trial`, `review_file.py:13-18` is a stub, and `cli.py:54-66` has no code 5. Before sign-off, confirm that the thread record really is empty and was not just left out of the bundle.
- [ ] **The contract the brief defers to does not exist on the base.** The brief says "The spec is the contract … the spec wins" and puts `docs/design/specs/review-file/v1.md` (#126, through #32) at the centre of A2/A4/A5 ("per spec", "spec R10", "the spec's encoding tricks", "except where the spec says otherwise"). That file is not on the target: `docs/design/specs/**` matches nothing. `dependency-state.json` shows `"32": {"exists": true, "state": "PLANNED"}`, so #32 is planned, not merged. With no spec in hand, A4 and A5 cannot be checked. Any assertion written "per spec" stays vague until #32 lands, and the brief itself says it is "added at Plan after split --accept". Gate Do on #32 having merged, not just existing. Also re-take every `path:line` citation after the fold: `cli.py` and `review_file.py` are both edited by #32, so `cli.py:51-66`, `:155`, `:167-189` and `:309-330` will drift. `_read_ledger` already runs to `:197`, not `:189`.
- [ ] **Hidden schema change: "existing columns" cannot hold two of the promised records.** The scope says "the decision writes on the existing columns (…), the `m` choice (…) and the 'unrelated' judgement per spec". But staging v2 has no column or table for an "unrelated" judgement: `staging.py:119-170` has no such field, and Grep finds "unrelated" nowhere in `src/`. A4's "Approved candidate sets are stored with the review (spec R10)" has no home either: `reviews` is `review_id, version_tuple, row_revisions, ts, gate_results, baselines` (`staging.py:163-170`). 0005 §18.1 (`:3254-3281`) says the judgement is "bound to the evidence the user saw" / "the shown candidates' fingerprints". Storing that probably means a `user_version = 3` migration with the upgrade-in-place guarantee of `staging.py:16-19`. That is a second change with its own tests. Either name it in scope, or say exactly which existing column carries each record.
- [ ] **Scope is several features, not one fix.** Besides the parser and `decide`, the brief adds:
- [ ] **A1/A4 do not test the withdrawal semantics the scope promises.** A1 only says implicit withdrawal "applies only to `approved` rows". 0005 `:1545-1554` also requires an earlier `m` that the file no longer carries to clear `matched_entry`, and an orphan's old claim to be restored from `human_correction`. Neither is asserted. As written, a patch that resets `status` to `pending` and leaves `matched_entry`/`match_source='chosen'` stale passes every criterion. Add a red→green assertion for each.
- [ ] **A3 "stale review" is undefined, and it overlaps a scope exclusion.** A3 asserts exit 3 for an "unknown or stale review". The brief also excludes "the version gate (§9.3) beyond the spec's header binding". 0005 `:1522-1527` makes "whose review's tuple is no longer the validated one" a refusal in its own right, and `:1417-1418` re-runs the §9.3 gate "at `decide`". The brief needs to say which counts as "stale" here: the tuple comparison against `reviews.version_tuple`, the per-row classifier/normaliser versions, or only `row_revisions`. Otherwise Do and Check will read A3 differently.
- [ ] **The transaction boundary allows a TOCTOU that the invariant forbids.** Scope steps 4–5 say to validate "against the review, staging and the CoA" and then record "in one `Store.transaction`, after the whole parse has succeeded". `propose` does the opposite on purpose. `cli.py:347-351` says "One transaction for the whole call (decision D4 …): begun before the first staging read", and `staging.py:24-27` says "`BEGIN IMMEDIATE` before the first read". If `decide` reads revisions and review facts outside the transaction, a concurrent `propose` can bump a `revision` between validation and write. That breaks "A recorded decision always belongs to the ID, revision and review it names", and #38's lock is out of scope, so nothing else guards it. State that the staging and review reads happen inside the same `BEGIN IMMEDIATE` transaction as the writes (a pure parse over facts loaded in that transaction still works). Either way, no test as written would catch the difference.
- [ ] **A minor gap in the cited prior art.** 0005 `:2026-2028` says a `decide` that would record a decision must refuse (exit 4) while a batch journal exists, before it parses. The brief leaves out the writer lock (#38) but does not mention the journal check. On `main` nothing writes `operations`/journals (`staging.py:15`), so deferring it is reasonable. Name it explicitly as out of scope so Check does not flag it as missing.
- [ ] size backstop — this slice is behaving oversized: patch is 141 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Not oversized: production logic is ~74 KB (under the 150 KB bar); the 141 KB includes tests/docs. Keep the slice; fix these defects: 1. T3: `decide` and `decide --check` must not migrate a v1 staging store before validating — parse/validate first, leave staging byte-identical on any refusal or --check. Add a test starting from a v1 store. 2. C5a: saving an older review whose pre-marked match conflicts with a later rejection (same revision, claim released) must exit 5, not restore `approved` (spec G2). 3. C5b: `a` with an edited destination must not decode as `confirm` of the old match — record a create to the edited account (C129), and refuse a closed destination (L1). 4. Update `.oss-scanner/threat_model.md` (:54, :58-60, :402-420, :880-883) to describe the built parser and `decide` (T2). 5. A long counterparty name/memo must not make `review-file` emit a file its own parser refuses — elide the echoed description or exclude it from the line limit; add a round-trip test. 6. An untouched account column must record the staged account, not a re-parse of the displayed (U+FFFD-substituted) text. Not ruled at sign-off (do not resolve unilaterally; flag in build-notes): the builder-added spec sentence approving `a` with no `shown` baseline (v1.md:684-686), and whether rebind writes into `human_correction` (spec R4) vs brief A4's "NULL unless destination changed". Deferred to §10, out of scope for this rebuild: trade-line detection via clearing_accounts; kNN double-count of corrected rows.
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_194 follow-up: `decide` guesses trade lines from `clearing_accounts` while the renderer never shows them as fixed — needs a trade flag in staging (schema change); file separately.
- issue_194 follow-up: `Store.corrected()` yields approved + applied rows, so a kNN index fed from it and the ledger corpus would double-count corrections — settle which source wins after apply before any index consumer lands.
- size backstop counts the whole diff (tests + docs); sign-off rule: under 150 KB of production logic is not oversized — consider measuring production code only.
