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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (95 of 99 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: AGENTS.md docs/design/architecture/14-threat-model.md src/
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Autobook #194 adds a strict saved-review parser and `autobook decide` to validate and record review decisions atomically in staging.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide whether an edit that changes transfer searches can record approval when `review-file` ran no search and recorded no `shown` baseline — the approval would otherwise be held for review against the new candidate set (`docs/design/specs/review-file/v1.md:668`, `docs/design/specs/review-file/v1.md:685`). |
| C2 Reproduction (red pre-fix) | PASS | With the new tests retained and production reverted, `decide` was rejected by argparse and parser imports failed in the test bodies. The independent run produced 95 failures and four passes with no setup or collection errors (`tests/test_decide.py:157`, `gate-logs/C4-verify.log:11305`). |
| C3 Change | NEEDS-HUMAN | Decide whether a rebind with an unchanged destination should populate `human_correction` or how #179 will exclude it — a non-NULL value would otherwise count a match repair as a destination correction (`src/autobook/pipeline/decide.py:416`, `docs/design/specs/review-file/v1.md:833`). |
| C4 Verification (red→green) | PASS | The independent run went from 95 failures to 99 passes after restoring the patch. The frozen logs show all eight CI sessions passing and 2,335 test-container items collecting (`gate-logs/C4-verify.log:11306`, `gate-logs/C4-ci.log:130`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Restrict the trade queue exception to the clearing account's open dates — changing its declared currency from EUR to USD made `decide` exit 0 and approve another row in the same file, although the exception covers a change to `open` or `close` (`src/autobook/pipeline/review_parser.py:401`, `src/autobook/pipeline/review_parser.py:760`, `docs/design/proposals/draft/0005-beancount-ledger.md:3103`). |
| T1 Structure | PASS | The parser is independently exercised with typed facts, and the CLI obtains staging facts, parses, and plans every row before writing in one transaction (`tests/test_decide.py:290`, `src/autobook/cli.py:495`, `src/autobook/pipeline/decide.py:583`). |
| T2 Shape | PASS | Both threat models cover the parser and the staging-only command, and the boundary tests and threat-model path check corroborate the documented scope (`.oss-scanner/threat_model.md:426`, `docs/design/architecture/14-threat-model.md:154`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Refusal and `--check` left the version 1 store byte-identical in all six cases. Version 2 decisions take SQLite's write reservation before any review or proposal read (`tests/test_decide.py:777`, `src/autobook/cli.py:484`, `src/autobook/staging.py:488`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The frozen gate deferred its substantive audit to the required publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Enforce L2 in typed decision validation and cover a claim that became orphaned after review — `u` returned an unrelated judgment and passed the record step with `orphaned=True`, although R5 and L2 require refusal (`src/autobook/pipeline/review_parser.py:707`, `src/autobook/pipeline/decide.py:525`, `docs/design/specs/review-file/v1.md:904`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the save-and-hand-back workflow and its line-numbered refusals are suitable for operators — the saved marks now control staging approvals and can withdraw earlier ones (`src/autobook/cli.py:447`, `src/autobook/pipeline/decide.py:218`). |

### Independent evidence

- Stashed the supplied patch, ran the bundle tests on the stashed target's base with the exact patched test files, then restored the patch and reran them in the target. Python 3.13 used real Beancount 3.2.3 and scikit-learn. The existing regressions for v1 staging, stale pre-marked matches, typed-over destinations, escaped account columns and long descriptions all passed with the patch. The 171 adjacent review-file, staging and import-boundary tests also passed (`tests/test_decide.py:777`, `tests/test_decide.py:895`, `tests/test_decide.py:1217`, `tests/test_decide.py:1272`, `tests/test_decide.py:1487`).
- For C5, rendered two staged EUR rows, one to a registered EUR clearing account and one to an ordinary expense account. Changed the clearing account's ledger declaration to USD, marked both rows `a`, and ran the CLI. It reported the clearing row queued and committed the ordinary row as `approved`. The existing closed-date test exercises the permitted queue case (`tests/test_decide.py:647`, `src/autobook/pipeline/review_parser.py:760`).
- For T5, rendered a review with a settlement candidate, then supplied typed facts with the row's claim now orphaned and marked the candidate `u`. The parser returned `keep` with a nonempty `unrelated` judgment and `record` returned normally. The typed facts already carry the orphan result for the in-scope parser and decision checks (`src/autobook/pipeline/review_parser.py:145`, `src/autobook/pipeline/review_parser.py:829`, `src/autobook/pipeline/decide.py:559`).
- Re-ran docs checks, licence unit tests, Typos, Ruff lint and formatting for the changed Python files, and local collection. The wider local suite passed 2,212 tests. The sandbox denied socket creation in 100 unchanged Paperless cases and access to Docker. GnuCash and Fava were unavailable locally. The frozen CI run shows 2,315 passing tests, including the Paperless cases, and the frozen container run confirms collection (`tests/test_paperless.py:787`, `gate-logs/C4-ci.log:81`, `gate-logs/C4-ci.log:100`, `gate-logs/C4-testenv-collect.log:41`).

### Prior art

Checked `main` commit history separately for all 12 changed paths and compared those paths against the changed-file lists for all 65 closed PRs returned for the repository. No closed-unmerged PRs were returned. The prior `review_file.py` change on `main` is the package skeleton, and none of the closed changes introduced `review_parser.py`, `decide.py` or `test_decide.py`. The overlapping open PRs contain the prerequisite spec and renderer work. [Review-file history on main](https://github.com/Ralphovi/autobook/commits/main/src/autobook/pipeline/review_file.py), [closed pull requests](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed), [initial spec](https://github.com/Ralphovi/autobook/pull/201), [renderer prerequisite](https://github.com/Ralphovi/autobook/pull/213).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #194 (review-file parser and `decide`)

**Bottom line.** I re-ran the red→green proof and tried to break the parser and the decide table with concrete inputs. I could not refute the fix on its core claims. Two of the findings below are the sign-off questions that were left open, and both are still live in this patch. One is a note only.

## Evidence re-run

- **The green leg reproduces.** In a scratch venv (beancount 3.x, Python 3.14), `tests/test_decide.py` gives **94 passed**. The red leg in `gate-logs/C4-verify.log` is sound:
  - All 95 failures are in `tests/test_decide.py`. The 4 tests that passed are all in `tests/test_skeleton.py`, which is not evidence for this fix.
  - Every failure comes from a `ModuleNotFoundError` inside a test body, or from argparse's `invalid choice: 'decide'`.
  - The CLI tests call `autobook.cli.main([... "decide" ...])` (`tests/test_decide.py:157-170`), so they exercise the production path, not a copy of it.
  - The record-step tests (`_record`, `tests/test_decide.py:310-319`) call production `decide.record` with typed decisions, as brief A4 allows.
- **No step was silently skipped.** `gate-logs/C4-ci.log` shows every nox session green; the only skip is the GnuCash-image test. All the changed modules also parse under the Python 3.11 grammar, so the 3.11–3.14 CI matrix is not at risk from syntax.

## Refutation attempts that failed

Each of these was checked against the code or run as a probe:

- **Framing:**
  - `_decode` (`src/autobook/pipeline/review_parser.py:221-246`) refuses a BOM, invalid UTF-8, CRLF, NUL, a tab, bidi controls, U+2028 and a missing final LF.
  - The line limit is checked on raw bytes before decoding.
  - The CLI reads `MAX_FILE_BYTES + 1` bytes (`src/autobook/cli.py:460-461`).
  - A NBSP or a homoglyph in an account falls through to the byte-exact chart lookup (`review_parser.py:445-447`).
- **IDs:**
  - Duplicate keys are `(proposal, candidate, posting)` (`review_parser.py:358-360`).
  - A posting number is at most 4 digits.
  - A leading `01` is refused as malformed.
  - A comment-indented `#` line is refused as malformed.
- **Atomicity:**
  - `open_current` (`src/autobook/staging.py:393-430`) creates, upgrades and writes nothing.
  - Every fact is read inside `Store.transaction` (`cli.py:494-497`), and the rollback is on `BaseException` (`staging.py:494-499`).
  - The store is in rollback-journal mode (no WAL), so the byte-identical claim holds.
- **Close-date boundary.** `bookable` uses `row.date > close` (`review_parser.py:406`). That matches Beancount, which sorts `Close` after transactions on the same day (`validate_active_accounts`), so a posting on the close date is valid.
- **Older review replayed after an `x`.** I decided `x`, then re-decided the same file with `a`: the row came back as `approved` with exit 0. That matches spec C128/C34 (the R4 `skipped`/`rejected` + `create` cell). G2's "never overridden by an older review" covers re-asserted *matches* only (`docs/design/specs/review-file/v1.md:1011-1022`), so this is not a defect.
- **`?` with an account typed over.** Probe: exit 0 and nothing recorded. The spec's R4 cell is "keep … Edited any → no-op" (`v1.md:814`), so this is not a defect.
- **Leaking memo text.** No error path quotes a memo, a description or a typed account. Uncaught `TypeError`/`ValueError`/`KeyError` are masked (`cli.py:474-478`).

## Findings

- NEEDS-HUMAN [human] — **`a` to the user's own account is recorded as an approved create, with no transfer search ever run.** The spec sentence the builder added, which sign-off explicitly left unruled, is still in the patch (`docs/design/specs/review-file/v1.md:684-686`). Its effect in this slice is concrete:
  - No review rendered from staging carries `shown`, so `searches_changed` is always false (`review_parser.py:803-809`).
  - Probe: stage a pending row proposed to `Expenses:Food`, then save it with `a` and the account typed over to `Assets:Savings`. Result: exit 0, `status='approved'`, `approved_account='Assets:Savings'`, `human_correction={"proposed":["Expenses","Food"],"saved":["Assets","Savings"]}`.

  Today, the only guard against booking a transfer twice is apply's re-search of own-account destinations, and apply is not built (#38). Keeping the sentence in `v1.md` effectively rules on the open question. A human should either confirm it, or have `decide` refuse or queue an own-account create while no search baseline exists (spec C91/C129 treat this edit as "pending, no approval").
- NEEDS-HUMAN [human] — **`human_correction` holds a rebind and a rejected rebind, not just destination edits.** This is the second unruled question, and the patch writes into the column anyway:
  - `rebind` and `rebind_unverified` write the replaced match into `human_correction` (`src/autobook/pipeline/decide.py:416-422`, `:448-449`).
  - `reject` keeps the rebind record there (`decide.py:433-440`).

  So a row whose destination was never edited has `human_correction IS NOT NULL`. Brief A4 says that column means "corrected", and #179's staleness count relies on it. The decide-level path cannot produce a rebind before order 7, but `record()` already does, and it is exported. The spec (R4/C178) and the brief disagree here, and the patch follows the spec without a ruling.
- **Note, not NEEDS-HUMAN — one malformed staged split blocks the whole review loop.**
  - `_from_staging` now passes the staged splits to `ReviewRow` (`src/autobook/pipeline/review_file.py:778-781`).
  - `ReviewRow.__post_init__` refuses a split that does not balance (`review_file.py:247-255`).
  - `review_pending` then refuses the **whole** pending queue (`review_file.py:826-829`).

  Probe: one row with `proposed_splits` summing to 8901 against −8900 makes `autobook review-file` exit 2 (`the staged row AB-… cannot be shown`), so no review can be written and `decide` has nothing to read. Before this patch that row rendered as `(none)` and the review was written. The rubric names this class ("a per-row problem that halts the batch"). I am not raising it as NEEDS-HUMAN because:
  - The refuse-the-review policy is #32's, and it already exists.
  - Nothing in `src/` writes `proposed_splits` yet.

  It should be settled before the rules-tier split producer lands.

No other refutation held up: I could not break the parser framing, the ID handling, atomicity, the A1 withdrawal semantics, the A3 staleness checks, or the corrected-row reader.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): review-file parser and `autobook decide` (#194)

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters* item 5), and through it the counterparty memo and name text the renderer echoes into the file (item 1). The `corrected` reader (`decide.corrected_rows`) also reads the raw memo from staging and passes it to the local normaliser. No model backend, paperless, ledger write or OFX admission path is touched.

## Findings

No Critical, High or Medium finding. Here is what I checked against *What must hold*, with each conclusion:

- **A memo cannot forge or shift a row.** The renderer replaces `Cc/Cf/Cs/Zl/Zp` in echoed text (`src/autobook/pipeline/review_file.py:81`, `:451-458`), and `_column` also replaces whitespace in every column before the description. The parser refuses any such character anywhere in the file (`src/autobook/pipeline/review_parser.py:238-243`). It splits only on `\n`, never with `splitlines()` (`:237`), and never reads the description column: only `tokens[0..5]` are read, plus the `(orphaned match)` pair (`:310-323`). So no counterparty text can add a line, change a status or change an account. `tests/test_decide.py:1469-1479` covers this with a synthetic memo that carries `\n`, a fake `a` row, U+2028, U+202E and NUL, and the file parses to exactly the two staged rows.
- **What is approved is what was shown.** Date, amount and currency are compared with staging's rendering (`review_parser.py:467-470`). For a split, every posting's amount and the source account are compared (`:499-508`), and the sum to zero is checked with integer cents, not Beancount's tolerance (`:522-523`). A typed account must be in the chart byte for byte (`:445-447`). For a create, every booked account must be open on the row's date and allow its currency (`:401-410`, `:744-767`). The source account is refused as a destination (`:451-457`). An untouched column returns the staged account, not the U+FFFD-substituted display (`:441-442`, carry-forward item 6). I found no float on any monetary path.
- **Whole or nothing.** Framing and header are checked before staging is opened. `open_current` neither creates nor upgrades a store (`src/autobook/staging.py:393-430`, carry-forward item 1). Every staging read, the parse and every write run inside one `BEGIN IMMEDIATE` (`src/autobook/cli.py:487-500`). `--check` skips `_write` (`src/autobook/pipeline/decide.py:594-597`). The tests assert the staging file is byte-identical on every refusal (`tests/test_decide.py:194-201`).
- **No personal data on stderr.** Every `Refusal` message is a fixed reason plus a line number or row-ID suffix (`review_parser.py:94-101`). `_decide` swallows `TypeError/ValueError/KeyError` text (`cli.py:474-478`). The abuse tests assert that no synthetic memo, name or typed account appears on stderr (`tests/test_decide.py:57-60`, `:200`).
- **Crash or hang from file content.** Reads are bounded to `MAX_FILE_BYTES + 1` (`cli.py:463`). Size and line length are checked before decoding (`review_parser.py:223-231`). Posting numbers are limited to 4 digits by the ID regex (`:65-67`). I ran a 200,000-case random-mutation fuzz of `parse_review_file` over synthetic facts (a plain row plus a 2-posting split). Every input either parsed or raised `Refusal`, with no other exception, so no traceback is reachable from file bytes in that space. A FIFO or symlink handed in as `--from` is child-2's hand-back check, which the brief scopes out.
- **Stale or replayed files.** An `applied` row accepts only a no-op re-decision; anything else needs `undo` (`decide.py:289-304`). Rejecting an `unverified` row bumps its revision (`:441-443`). A re-asserted held match is accepted only while the row still holds it (`:500-514`, carry-forward C5a). `a` over a typed-over destination decodes as `create`, not `confirm` (`review_parser.py:732-736`, carry-forward C5b).
- **Settled or out of scope, not raised:** the version gate (`# deferred: #46`, `decide.py:582`); the writer lock and the journal refusal (#38; the scoped AGENTS.md exception, which the human granted at Plan); the hand-back privacy check (child-2); and kNN double-counting of corrected rows (deferred to §10 at sign-off).

## Advisory note (Low, no action needed)

- **Low:** `src/autobook/pipeline/review_file.py:72-76` and `:744-750`. Input: counterparty name or memo length, which the counterparty controls. `review-file` refuses the whole queue (exit 2, nothing recorded) once the rendered file is over 4 MiB. Each description is cut to fit a 4,096-byte line, so about 1,000 pending rows with very long names are enough to block the review loop until the backlog shrinks. `tests/test_decide.py:1504-1543` (1,100 rows with 9,000-byte names) shows this. It is loud and writes nothing, and real bank memos are far shorter (a SEPA remittance is 140 characters), so I rate it Low. A shorter description cap would make the limit practically unreachable, but that is a parser-owned choice the brief leaves to the PR body. I am not filing it as a NEEDS-HUMAN item.

Nothing in this diff needs a human security decision.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Decide whether an edit that changes transfer searches can record approval when `review-file` ran no search and recorded no `shown` baseline — the approval would otherwise be held for review against the new candidate set (`docs/design/specs/review-file/v1.md:668`, `docs/design/specs/review-file/v1.md:685`).
- [x] C3 Change — Decide whether a rebind with an unchanged destination should populate `human_correction` or how #179 will exclude it — a non-NULL value would otherwise count a match repair as a destination correction (`src/autobook/pipeline/decide.py:416`, `docs/design/specs/review-file/v1.md:833`).
- [x] C5 Causal adequacy — Restrict the trade queue exception to the clearing account's open dates — changing its declared currency from EUR to USD made `decide` exit 0 and approve another row in the same file, although the exception covers a change to `open` or `close` (`src/autobook/pipeline/review_parser.py:401`, `src/autobook/pipeline/review_parser.py:760`, `docs/design/proposals/draft/0005-beancount-ledger.md:3103`).
- [x] T5 Judgment — Enforce L2 in typed decision validation and cover a claim that became orphaned after review — `u` returned an unrelated judgment and passed the record step with `orphaned=True`, although R5 and L2 require refusal (`src/autobook/pipeline/review_parser.py:707`, `src/autobook/pipeline/decide.py:525`, `docs/design/specs/review-file/v1.md:904`).
- [x] Validation — fitness-to-purpose — Decide whether the save-and-hand-back workflow and its line-numbered refusals are suitable for operators — the saved marks now control staging approvals and can withdraw earlier ones (`src/autobook/cli.py:447`, `src/autobook/pipeline/decide.py:218`).
- [x] **`a` to the user's own account is recorded as an approved create, with no transfer search ever run.** The spec sentence the builder added, which sign-off explicitly left unruled, is still in the patch (`docs/design/specs/review-file/v1.md:684-686`). Its effect in this slice is concrete:
- [x] **`human_correction` holds a rebind and a rejected rebind, not just destination edits.** This is the second unruled question, and the patch writes into the column anyway:
- [x] **There is no tracker record to check the problem statement against.** The sandbox holds only `brief.md` and `dependency-state.json`: no `notes.json` and no `sources/`. So the brief's framing ("missing functionality", the 2026-12-10 binding decision that the parser is pure and covers every row kind, the "lesson of #27") cannot be checked against the thread. The code side holds up: `cli.py:95-151` has only `export`/`propose`/`trial`, `review_file.py:13-18` is a stub, and `cli.py:54-66` has no code 5. Before sign-off, confirm that the thread record really is empty and was not just left out of the bundle.
- [x] **The contract the brief defers to does not exist on the base.** The brief says "The spec is the contract … the spec wins" and puts `docs/design/specs/review-file/v1.md` (#126, through #32) at the centre of A2/A4/A5 ("per spec", "spec R10", "the spec's encoding tricks", "except where the spec says otherwise"). That file is not on the target: `docs/design/specs/**` matches nothing. `dependency-state.json` shows `"32": {"exists": true, "state": "PLANNED"}`, so #32 is planned, not merged. With no spec in hand, A4 and A5 cannot be checked. Any assertion written "per spec" stays vague until #32 lands, and the brief itself says it is "added at Plan after split --accept". Gate Do on #32 having merged, not just existing. Also re-take every `path:line` citation after the fold: `cli.py` and `review_file.py` are both edited by #32, so `cli.py:51-66`, `:155`, `:167-189` and `:309-330` will drift. `_read_ledger` already runs to `:197`, not `:189`.
- [x] **Hidden schema change: "existing columns" cannot hold two of the promised records.** The scope says "the decision writes on the existing columns (…), the `m` choice (…) and the 'unrelated' judgement per spec". But staging v2 has no column or table for an "unrelated" judgement: `staging.py:119-170` has no such field, and Grep finds "unrelated" nowhere in `src/`. A4's "Approved candidate sets are stored with the review (spec R10)" has no home either: `reviews` is `review_id, version_tuple, row_revisions, ts, gate_results, baselines` (`staging.py:163-170`). 0005 §18.1 (`:3254-3281`) says the judgement is "bound to the evidence the user saw" / "the shown candidates' fingerprints". Storing that probably means a `user_version = 3` migration with the upgrade-in-place guarantee of `staging.py:16-19`. That is a second change with its own tests. Either name it in scope, or say exactly which existing column carries each record.
- [x] **Scope is several features, not one fix.** Besides the parser and `decide`, the brief adds:
- [x] **A1/A4 do not test the withdrawal semantics the scope promises.** A1 only says implicit withdrawal "applies only to `approved` rows". 0005 `:1545-1554` also requires an earlier `m` that the file no longer carries to clear `matched_entry`, and an orphan's old claim to be restored from `human_correction`. Neither is asserted. As written, a patch that resets `status` to `pending` and leaves `matched_entry`/`match_source='chosen'` stale passes every criterion. Add a red→green assertion for each.
- [x] **A3 "stale review" is undefined, and it overlaps a scope exclusion.** A3 asserts exit 3 for an "unknown or stale review". The brief also excludes "the version gate (§9.3) beyond the spec's header binding". 0005 `:1522-1527` makes "whose review's tuple is no longer the validated one" a refusal in its own right, and `:1417-1418` re-runs the §9.3 gate "at `decide`". The brief needs to say which counts as "stale" here: the tuple comparison against `reviews.version_tuple`, the per-row classifier/normaliser versions, or only `row_revisions`. Otherwise Do and Check will read A3 differently.
- [x] **The transaction boundary allows a TOCTOU that the invariant forbids.** Scope steps 4–5 say to validate "against the review, staging and the CoA" and then record "in one `Store.transaction`, after the whole parse has succeeded". `propose` does the opposite on purpose. `cli.py:347-351` says "One transaction for the whole call (decision D4 …): begun before the first staging read", and `staging.py:24-27` says "`BEGIN IMMEDIATE` before the first read". If `decide` reads revisions and review facts outside the transaction, a concurrent `propose` can bump a `revision` between validation and write. That breaks "A recorded decision always belongs to the ID, revision and review it names", and #38's lock is out of scope, so nothing else guards it. State that the staging and review reads happen inside the same `BEGIN IMMEDIATE` transaction as the writes (a pure parse over facts loaded in that transaction still works). Either way, no test as written would catch the difference.
- [x] **A minor gap in the cited prior art.** 0005 `:2026-2028` says a `decide` that would record a decision must refuse (exit 4) while a batch journal exists, before it parses. The brief leaves out the writer lock (#38) but does not mention the journal check. On `main` nothing writes `operations`/journals (`staging.py:15`), so deferring it is reasonable. Name it explicitly as out of scope so Check does not flag it as missing.
- [x] size backstop — this slice is behaving oversized: patch is 174 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-13

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_194 follow-up: rule whether `a` to an own account may record approval with no `shown` search baseline (v1.md:684-686) — deferred pending the 0005 redesign; file as an issue.
- issue_194 follow-up: rule whether a rebind / rejected rebind writes into `human_correction` (spec R4) vs brief A4 "NULL unless destination changed" (affects #179) — deferred pending the 0005 redesign; file as an issue.
- issue_194 follow-up (C5): clearing-account currency change makes `decide` queue that row and approve the rest (exit 0) — should refuse the whole file; restrict the queue exception to open/close date changes (review_parser.py:760).
- issue_194 follow-up (T5): typed-decision validation does not enforce L2 — `u` on a claim orphaned after review passes record(); unreachable in this slice (load_facts never sets orphaned) but must be fixed before order 7 (review_parser.py:707, decide.py:525).
