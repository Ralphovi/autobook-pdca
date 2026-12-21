- **Slug:** review-file-parser-and-decide
- **Defect / goal:** This is missing functionality. Autobook cannot take a review file back. On `origin/main`, `autobook` has `export`, `propose` and `trial`, but no `decide` (`src/autobook/cli.py:88-150`). `src/autobook/pipeline/review_file.py` holds only the skeleton from `23ce73f`. No code gives exit code 5. Proposal 0005 §12 (`docs/design/proposals/draft/0005-beancount-ledger.md:2477-2596`), §4.2/§4.3 (`:270-283`) and the review-file spec `docs/design/specs/review-file/v1.md` (#126, reached through #32) define the command and the strict parse.

  **The contract has three layers.** The file format and the strict parser are 0005 §12 (`:2477-2530`), and the header and stale-review refusal are 0005 §10.3 (`:1519-1528`). The spec covers only #126's six topics: candidate lines and `m`, indistinguishable and destination-only candidates, the approved set, replacement and withdrawal, "unrelated", and decisions on `unverified`, FX-held and multi-currency rows. Where the spec and this brief differ on those, the spec wins and Do records the difference in build-notes. The renderer-owned choices #32 documented in ch.5's review-file section (displayed row-ID form, escaping of echoed text, layout) are what the parser reads. The **parser-owned choices** no source fixes (framing and encoding limits, below) this bundle settles and documents in the same ch.5 section. **Decided with the human at Plan (2026-12-10), binding:** the parser is a **pure function over the file text plus typed staging/review facts**. It implements every row kind 0005 §12 and the spec define: split posting lines, candidate lines and `m`, trade lines, `unverified` rows, and the evidence-only "unrelated" decision. It is tested on synthetic input even where staging cannot hold that row kind yet (correlation is order 7).

  **Tracker record.** This is a child of #33, filed by `split --accept`; #194 itself has no comments (checked 2026-12-10). The thread is the parent's: `sources/issue-33.md` (the #33 body, its amendments and the 2026-11-21 abuse-case comment).

  **Base.** The spec (#126) and the renderer (#32) are **not on `main`**: they are built in earlier waves of this run, and Do builds on the wave's folded base, which carries their accepted patches. If either is not accepted, the driver does not schedule this bundle. Every `path:line` below that is given on `main` is re-taken on the folded base, because #32 edits `cli.py`, `staging.py` and `review_file.py`. The spec is a draft. Where the parser finds it wrong or silent, Do corrects `v1.md` in this PR and lists each change, as #32 may.

  **Split boundary (child-2's):** this child reads the file with a plain open. Child 2 replaces that read with 0005 §12's hand-back privacy check. Nothing here checks owner, mode, ACL or file-system type.
- **Success criterion:** A new module `tests/test_decide.py` passes with the patch and fails with the production change reverted. It uses only synthetic data: a synthetic Beancount ledger and `config.toml` in `tmp_path`, a staging store under `XDG_DATA_HOME=tmp_path` seeded through the store API, and review files written by #32's writer or built by hand per the spec. It asserts:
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
- **Falsifiability:** RED comes from C4-verify (`engine/scripts/run-verify.sh`). Its red leg reverts every non-`tests/` hunk, so the `decide` subcommand and the new parser names do not exist. Every import of a new name happens **inside a test function body**, never at module level (a collection error is UNVERIFIABLE, `engine/scripts/run-verify.sh:22-24`) and never in a fixture (a setup error does not count as a failure; the lesson of #27). CLI tests call `autobook.cli.main([...])` and turn the red leg's argparse `SystemExit(2)` into an assertion failure. Fixtures that seed staging use only names that exist on the base (#32's). RED can be produced on the environment Do gets.
- **Writer rule (AGENTS.md; decided with the human at Plan, 2026-12-10):** AGENTS.md `:211-215` says "No other command may write before #38", and #38 is open. Ch.9 order 6 (`09-build-order-and-roadmap.md:49`) says "Until the writer exists, `autobook decide` records the saved review file's decisions to staging". So `decide` takes the same **scoped exception** as #32's `review-file`: it writes staging only, under `propose`'s D4 stopgap. The PR amends the AGENTS.md sentence to name `decide`. **Decided:** the human grants this exception. The AGENTS.md sentence conflicts with the build order: #38 is the first issue of milestone 9 ("09 · 5 — Ledger writer"), while the review loop is order 6. The exception is not a sign-off question.
- **Invariant to restore:** Saving the review file is the approval (AGENTS.md *Review interface rules*). A file is recorded whole or not at all. A recorded decision always belongs to the ID, revision and review it names, and only to destinations the live chart of accounts allows on that row's date. Sources: 0005 §12 and `:1522-1540`, AGENTS.md `:468-476` and `:585-604`, threat model `docs/design/architecture/14-threat-model.md:154-155` and `:161-166`. Self-test: guarding one rule cannot satisfy this, because it spans every row kind, the three bindings (review, staging, CoA) and the single transaction.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a (new functionality). On `origin/main`, `autobook decide --from x.review` exits 2 with "invalid choice: 'decide'".
- **Scope (one logical fix) / out of scope:**
  - **Parser:** in `src/autobook/pipeline/review_file.py` or a sibling module. A pure function from text plus typed review/staging/CoA facts to typed decisions or the first error (line number and reason kind).
  - **Command:** `autobook decide --from FILE [--check] [--config PATH]`.
    1. Load the configuration and the main ledger as `propose` does.
    2. Load the CoA through `_read_ledger`.
    3. Read the file plainly.
    4. Open **one** `Store.transaction` (`BEGIN IMMEDIATE`) **before the first staging read**, as `propose` does (`cli.py:347`, `staging.py:22-27`). Inside it, load the review record, the listed rows' revisions and statuses, run the pure parse and validation over those facts, the file text and the CoA, and record every decision. Then commit once. Any error rolls back, so nothing is recorded. No staging fact is read outside that transaction, so a concurrent `propose` cannot bump a `revision` between validation and write.

    Add `_EXIT_DECIDE = 5` (or the name of 0005 §4.3) beside the existing exit codes. Errors go through `_fail`.
  - **Staging:** the decision writes go on the **existing v2 columns only**: `status`, `approved_account`, `approved_splits`, `human_correction`, `revision`, `matched_entry` and `match_source`. **No schema change** (`user_version` stays 2). The `corrected` index-row reader is in scope too: #33's *Scope* says "corrections become `corrected` corpus rows" (`sources/issue-33.md`).
  - **Parser-owned choices** (no source fixes them; Do decides, documents them in ch.5's review-file section beside #32's renderer-owned choices, and lists them in the PR body for the human). #196 later writes them into the spec; this bundle does not: UTF-8 without BOM; LF line endings (CRLF accepted or refused: choose and state it); the maximum file size and line length; refusal of NUL, control characters and invalid UTF-8; accounts compared byte-exact with no Unicode normalisation.
  - **Docs, same PR:** the ch.5 sections on the review file and staging, as built. The threat model's `[OPEN]` bullet at `14-threat-model.md:154-155` covers the parser **and the adapter boundary**. It is split: the parser's abuse-case tests are recorded as built (naming `tests/test_decide.py`), and the adapter boundary stays `[OPEN]`. The spec's "chosen for v1, to confirm" items the parser had to fix are listed in build-notes and the PR body.

  Out of scope:
  - the hand-back privacy check (child-2);
  - `autobook apply` and anything written to the ledger;
  - the writer lock (#38);
  - the version gate (§9.3): the tuple comparison and the per-row version check (see A3);
  - the batch-journal refusal (0005 `:2024-2028`, exit 4 while a journal exists): nothing writes `operations` yet (`staging.py:14-15`), and it arrives with #38;
  - persisting "unrelated" judgements and approved candidate sets (no v2 column holds them; they come with correlation, order 7);
  - S2 trade-group rejection (no group model exists);
  - producing candidates or evidence (order 7);
  - `resolve`;
  - the rule-candidate file (#179).
- **External dependencies:** none
- **Test file:** tests/test_decide.py
- **Citations expected:** Do must cite path:line on the folded base (`main` plus #126 and #32) for every change. The lines below are on `main` at `67232fc` and move with #32's edits, so Do re-takes them. Peers:
  - `_read_ledger` `src/autobook/cli.py:167-197`, and how `_export` uses it (`:200-206`);
  - the main ledger from `[ledger] main` in `src/autobook/config.py`, as `_propose` does (`cli.py:309-330`);
  - `Store.transaction` `src/autobook/staging.py:360-375`;
  - staging row columns `staging.py:132-145`, and `reviews` `:163-170`;
  - exit codes `cli.py:51-66`, and `_fail` `cli.py:155`;
  - #32's review-file writer, which this parser must round-trip.
- **Difficulty:** high
- **Surfaces:** data
- **Prior-art check (triage cycles):** No parser, `decide` command or exit-5 handling exists on `origin/main`. `review_file.py` has only `23ce73f`. No open or closed PR implements any of this. PR #101 (proposal 0005) and PR #158 (driver contract and review-file privacy) are merged design text only.
- **Disposition hint:** new-feature
- **Depends on:** 32
- **Ordering note:** Builds after #32: it parses what #32 writes, edits `cli.py` and `review_file.py` after it, and reaches #126 through it (`Depends on: 32` added at Plan after `split --accept`). #179 depends on this child and child-2.

Plan-review response (revision, 2026-12-10): (1) the thread is the parent #33's, now in `sources/issue-33.md`; #194 has no comments (checked). (2) fixed — the spec and #32 are on the wave's folded base, not `main`; the driver holds this bundle if either is not accepted; line numbers are re-taken after the fold (`_read_ledger` corrected to `:167-197`). (3) fixed — no schema change: decisions use existing v2 columns only; persisting "unrelated" and approved candidate sets is out of scope until order 7, and their syntax is tested at parser level. (4) narrowed — S2 group rejection is out; the `corrected` reader stays because #33's own scope names it; the threat-model doc edit is precise. (5) fixed — A1 asserts clearing a stale `m`, restoring an orphan's claim, and leaving non-approved rows untouched. (6) fixed — A3 defines "stale" exactly; the tuple check is skipped while no gate exists. (7) fixed — every staging read is inside the one `BEGIN IMMEDIATE` transaction. (8) fixed — the journal refusal is named out of scope. Also added: a *Writer rule* exception for `decide` (NEEDS-HUMAN), and `human_correction` is NULL when unchanged.
Plan-review follow-up (2026-12-10): the writer-rule exception is decided by the human. #38 is the first issue of milestone 9, so the AGENTS.md rule conflicts with the build order. It is no longer a sign-off question; the PR amends the AGENTS.md sentence as scoped above.
Plan-review follow-up (2026-12-10): #126 now covers only its six topics. The contract is 0005 §12 and §10.3 for the format, strictness and stale review; the spec for the six topics; and #32's documented renderer choices. This bundle owns, and documents in ch.5, the parser-side choices no source defines (framing, encoding, limits). A5 lists them concretely, adds the split sum-to-zero check, and adds the injected-newline round-trip.


## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Not oversized: production logic is ~74 KB (under the 150 KB bar); the 141 KB includes tests/docs. Keep the slice; fix these defects: 1. T3: `decide` and `decide --check` must not migrate a v1 staging store before validating — parse/validate first, leave staging byte-identical on any refusal or --check. Add a test starting from a v1 store. 2. C5a: saving an older review whose pre-marked match conflicts with a later rejection (same revision, claim released) must exit 5, not restore `approved` (spec G2). 3. C5b: `a` with an edited destination must not decode as `confirm` of the old match — record a create to the edited account (C129), and refuse a closed destination (L1). 4. Update `.oss-scanner/threat_model.md` (:54, :58-60, :402-420, :880-883) to describe the built parser and `decide` (T2). 5. A long counterparty name/memo must not make `review-file` emit a file its own parser refuses — elide the echoed description or exclude it from the line limit; add a round-trip test. 6. An untouched account column must record the staged account, not a re-parse of the displayed (U+FFFD-substituted) text. Not ruled at sign-off (do not resolve unilaterally; flag in build-notes): the builder-added spec sentence approving `a` with no `shown` baseline (v1.md:684-686), and whether rebind writes into `human_correction` (spec R4) vs brief A4's "NULL unless destination changed". Deferred to §10, out of scope for this rebuild: trade-line detection via clearing_accounts; kNN double-count of corrected rows.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Not oversized: production logic is ~74 KB (under the 150 KB bar); the 141 KB includes tests/docs. Keep the slice; fix these defects:
  1. T3: `decide` and `decide --check` must not migrate a v1 staging store before validating — parse/validate first, leave staging byte-identical on any refusal or --check. Add a test starting from a v1 store.
  2. C5a: saving an older review whose pre-marked match conflicts with a later rejection (same revision, claim released) must exit 5, not restore `approved` (spec G2).
  3. C5b: `a` with an edited destination must not decode as `confirm` of the old match — record a create to the edited account (C129), and refuse a closed destination (L1).
  4. Update `.oss-scanner/threat_model.md` (:54, :58-60, :402-420, :880-883) to describe the built parser and `decide` (T2).
  5. A long counterparty name/memo must not make `review-file` emit a file its own parser refuses — elide the echoed description or exclude it from the line limit; add a round-trip test.
  6. An untouched account column must record the staged account, not a re-parse of the displayed (U+FFFD-substituted) text.
  Not ruled at sign-off (do not resolve unilaterally; flag in build-notes): the builder-added spec sentence approving `a` with no `shown` baseline (v1.md:684-686), and whether rebind writes into `human_correction` (spec R4) vs brief A4's "NULL unless destination changed".
  Deferred to §10, out of scope for this rebuild: trade-line detection via clearing_accounts; kNN double-count of corrected rows.
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
