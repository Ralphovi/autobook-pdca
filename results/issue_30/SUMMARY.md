# Result — issue 30 / ofx-input-and-admission

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: This is missing functionality: Autobook cannot take a statement in. On `origin/main` (`80f10c1`), three modules are still the skeleton stubs of `23ce73f`: `src/autobook/pipeline/statement_source.py:16-18`, `src/autobook/pipeline/admission.py:16-18` and `src/autobook/staging.py:17-19`. Each raises `NotImplementedError`. `autobook` has one command, `export` (`src/autobook/cli.py:64-89`). There is no `propose`, no OFX parser and no configuration of sources.

  The design is settled and normative: proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`):
  - §4.1 *What the driver hands over*, `:217-224`;
  - §4.2 `propose`, `:234`;
  - §4.3 exit codes, `:270-283`;
  - §4.5 configuration, `:299-321`;
  - §4.6 *The OFX profile*, `:323-418`;
  - §5 *Statement input and admission*, `:420-799`;
  - §11 staging, `:2287-2445`.
  The driver contract (`--producer`, `--originals-from -`, the original-checksum rejection) was settled by #158 (`31791ba`).

  **Decisions taken at Plan (human, 2026-12-06):**
  - **D1. Overlap is #31's.** Any statement that shares a covered day with an admitted statement of the same source is **rejected** here ("overlaps an admitted statement"). That is fail-closed, and the rejection is checked again on every handover. A bank-supplied ID already staged is rejected the same way ("bank ID already staged"). The real both-ways, per-currency overlap rule, the memo-format reason, known-bank-ID reuse or conflict, line membership across statements, the rest of the §11 schema, the store location options and `out_of_scope` all belong to #31.
  - **D2.** This slice is expected to be **split** (see the bundle's `split-proposal.md`).
  - **D3. The "Open for Plan" items are answered conservatively for v1** and recorded in 0005:
    - no declared gaps;
    - no seeding from the ledger, so a first statement records `not_possible`/`no_predecessor`;
    - a line dated before `DTSTART` still rejects the statement;
    - an intraday cutoff still rejects it;
    - a statement rejected for a changed memo format stays rejected (the reason itself is #31's);
    - no path to replace an admitted statement with a corrected conversion;
    - no clearing path for `cash_correction` or `balance_conflict` holds;
    - no restarting or re-seeding of a periodless chain.
  - **D4. No writer lock yet.** The writer lock, the journal check and the pre-image check of `propose` (0005 `:1998-2003`, `:2201-2207`, `:2240-2243`) are deferred to #38, which creates the state directory they live in. Until then, a `propose` call holds SQLite's write lock (`BEGIN IMMEDIATE`) from before its first read of staging to one commit at the end, so two calls serialise.
  - **D5. File locations.**
    - Configuration: `$XDG_CONFIG_HOME/autobook/config.toml` (or `~/.config/autobook/config.toml`), overridable with `--config PATH`.
    - Store: SQLite at `$XDG_DATA_HOME/autobook/staging.sqlite3` (or `~/.local/share/autobook/staging.sqlite3`).
- Success criterion: The new test modules `tests/test_ofx.py` (parser) and `tests/test_admission.py` (admission and `autobook propose`) pass with the patch applied and fail with the production change reverted. They use only synthetic OFX bytes built by a helper under `tests/fixtures/synthetic/`, a synthetic Beancount ledger and `config.toml` written to `tmp_path`, and `XDG_DATA_HOME` pointed at `tmp_path`. No real statement, memo, IBAN, bank code or institution name appears anywhere. They assert:
  1. **Parser (§4.6).** For a bank (`STMTRS`/`BANKACCTFROM`) and a card (`CCSTMTRS`/`CCACCTFROM`, issuer in the sign-on's `<FI>`) statement in the profile, the parser returns:
     - the identity (`BANKID`, `BRANCHID` where present, `ACCTID`, `ACCTTYPE`; for a card `ACCTID` and the sign-on `ORG`/`FID`);
     - `CURDEF`;
     - `DTSTART` and `DTEND`;
     - the closing balance (`LEDGERBAL` `BALAMT` as integer cents and `DTASOF`);
     - per line: `FITID`, `DTPOSTED` as a date (time and zone ignored, `DTUSER` not read), `TRNAMT` as integer cents, `NAME` and `MEMO` byte for byte (line breaks and XML-escaped characters decoded, no length limit), and the effective currency (`CURRENCY` overrides `CURDEF`; `ORIGCURRENCY` never does);
     - the presence of `CORRECTFITID`, `CORRECTACTION` or `REVERSALFITID`.
     It also accepts leaf elements without a closing tag, treats `<BALAMT />` as absent, and parses a statement **without lines**. It rejects:
     - OFX 2.x, as unsupported;
     - a header other than `OFXHEADER:100`/`DATA:OFXSGML`/`VERSION:102`;
     - a file that does not parse;
     - a file with two statements, as a multi-statement file;
     - an `INVSTMTRS`, as not supported before S2.
     A file that holds several statements or is truncated still yields, for every intact transaction record, its correction markers, and for every readable statement its identity and end-of-day closing balance, for the hold scan of §5.
  2. **Every rejection rejects the whole statement and stages nothing.** One parametrised case per reason. Each asserts:
     - `propose` exits **7**;
     - the per-file report on standard error names the argument position and the reason;
     - a `statements` row records `status = rejected` and the reason;
     - **no** `proposals` or `statement_lines` row exists for that file.
     The reasons are those of §5 that this slice owns:
     - does not parse; OFX 2.x; more than one statement; investment statement;
     - a line without date, amount or currency; an amount (line or balance) not in whole cents; balances in more than one currency;
     - qualified identity not configured, or matching more than one source (a card whose issuer is missing or matches several);
     - a statement, line or balance currency not declared on the ledger account's `open` directive, or not in the source's configured currencies;
     - the ledger account not open in the ledger;
     - "period missing", "period ends before it starts", "intraday cutoff not supported";
     - a line dated after `DTEND` or after the closing balance's date, or before `DTSTART`; a closing balance dated before the period starts;
     - a cash correction or reversal record. This also records a `cash_correction` hold in `correction_holds`, and the hold is recorded too when the file is rejected for another reason first (a multi-statement file, a truncated one);
     - for a source with bank-supplied IDs: "bank ID missing", and "duplicate bank ID in the statement";
     - "overlaps an admitted statement" and "bank ID already staged" (D1);
     - "already admitted from the same original statement" (#158);
     - "one file, two producers" and "one file, two originals";
     - every balance-chain reason of criterion 3.
  3. **Balance check by chaining (§5).**
     - A chain of three consecutive statements is admitted, each recording `balance_check = passed` and its anchor's checksum, except the first: `not_possible`/`no_predecessor`.
     - A skipped middle statement, a gap with no movement, a missing line and a balance that does not reconcile each reject, with §5's reason.
     - A conflicting closing balance on the same date rejects **and** records a `balance_conflict` hold.
     - A statement handed over before its predecessor is rejected ("previous statement not admitted"). It is admitted once the predecessor is: later in the same call through the retry, and on a later call.
     - A statement without lines continues the chain.
     - `no_closing_balance` and `undated_balance` are recorded where §5 says.
     - The out-of-order recheck, the pair rule and a periodless source chain each behave as §5 states. That includes "periodless statement out of order", "line before the previous statement's closing date", and a first call that admits all or none.
  4. **Idempotency.**
     - Handing over an admitted file again changes nothing: every staging table has the same content before and after, and the exit code is 0.
     - A file rejected because its account was not configured is admitted once the configuration names it (*Added after review of PR #101*).
     - A planted balance mismatch in one file of a call rejects that file (exit 7), while another file of the same call is admitted with all its lines staged.
  5. **Driver contract (#158, §4.2).**
     - `--producer FILE STRING` attaches to that file. The value is stored in `statements.producer`.
     - `--originals-from -` reads NUL-ended `checksum<TAB>path` records from standard input. The paths are compared as raw bytes with the `FILE` arguments, and the value is stored in `statements.original_checksum`.
     - Each of §4.2's usage errors exits **2** with a message naming the record's position and never the checksum: a malformed record, a bad checksum, a record or producer naming no `FILE`, a second one for the same file, a path given twice.
  6. **Privacy and the store.**
     - No standard-error output and no stored `reason` contains a synthetic memo, name, `ACCTID`, `BANKID`, amount or file path. Reasons are fixed phrases, plus argument positions and checksums where §5 names another statement.
     - The store directory is created `0700` and the database `0600`.
     - An existing store with another schema version, or with group or other permissions, is refused with exit 2.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Build the input block of 0005 §3, everything up to "stage", for bank and card statements.
  - **Parser.** In `src/autobook/pipeline/statement_source.py`, standard library only, no `ofxstatement`. It is a pure function from the file's bytes to the parsed statement(s) plus the scan data, or to a parse refusal.
  - **Configuration.** In a new `src/autobook/config.py`: `tomllib`, unknown keys and duplicate sources refused with exit 2.
    - `[ledger]`: `main` (the main ledger file) and `owned`, which is recorded but not used here.
    - One `[[sources]]` table per source, with:
      - `account` (a list of path components, as `accounts.toml`'s `path`, ch.5 `:399-405`);
      - `kind = "bank" | "card"`;
      - for a bank: `bankid`, optional `branchid`, `acctid`, `accttype`;
      - for a card: `acctid`, and `issuer = { org = …, fid = … }` with at least one key, each given one required to match;
      - `ids = "bank" | "synthesised"`;
      - `currencies` (the non-empty list of statement currencies);
      - `periodless` (default false).
    Normalisation-profile and payment-provider keys are out of scope: the normaliser keeps its `accounts.toml`.
  - **Admission.** In `src/autobook/pipeline/admission.py`, the rules of 0005 §5 this slice owns (criteria 2–3), applied file by file in §5's fixed order, with the missing-statement retry and the periodless first-call rule. The writer lock is excluded (D4).
  - **Store.** `src/autobook/staging.py` creates or opens the SQLite store with `PRAGMA user_version = 1`. It holds four tables, each as §11 has it, but only the columns this slice writes (#31 adds the rest, and the other tables):
    - `statements`, keyed by the OFX checksum, with producer, original checksum, period, `periodless`, `coverage_start`, opening and closing balance, `balance_currency`, `closing_balance_date`, `ofx_identity`, `statement_currency`, status, reason, `admitted_ts`, `balance_check`, `balance_check_reason`, `balance_anchor`;
    - `statement_lines`;
    - `proposals`, with `source_account`, `line_key`, `statement_checksum`, `proposal_id`, `post_date`, `amount`, `currency`, `name`, `raw_memo` and `ts`, and `status = pending`. Disposition and classification are left empty: they are filled by later steps.
    - `correction_holds`.
    The line key is the bank ID, or `(statement checksum, ordinal)` for synthesised IDs. `proposal_id` is `AB-` plus a ULID generated with the standard library, with no new dependency.
  - **Command.** `autobook propose [--config PATH] [--producer FILE STRING]… [--originals-from -] [--json] FILE…`. The main ledger comes from the configuration. Each file is read once into memory. The `coa` is read through `autobook.book.reader` as `export` does. Exit codes:
    - 0: nothing rejected, including a call where every file was already admitted;
    - 7: at least one file rejected;
    - 2: usage or configuration errors, and a ledger that does not load. That code stays provisional, as for `export`, until #38 adds 4.
    `--json` prints one JSON document per call on standard output: per file its position, checksum, `admitted | rejected | skipped` and reason.
  - **Docs in the same PR:**
    - ch.5: the package layout (`:24-30`), *Statement source* (`:151-205`), *Admission and dedup* (`:207-291`), *Staging store* (`:1000-1096`) and §5.5 (`:1239-1341`). They describe what is built, the file names of D5, the interim lock of D4, and the exit codes.
    - 0005: every "settled with milestone 3a" (`:356`, `:398`, `:418`, `:438`, `:556`, `:629`, `:649`, `:659`, `:672`, `:1405`) replaced with the v1 answer of D3, each also listed under *Open questions* as a later decision. The PR body lists them for the human to file as issues.
    - AGENTS.md: a short dated note under *One Autobook writer at a time* that `propose` holds the store's write transaction until #38.
    - `.oss-scanner/threat_model.md`: the admission bullet as built.
    - `tests/test_skeleton.py:22`: `IMPLEMENTED` gains `autobook.pipeline.statement_source`, `autobook.pipeline.admission` and `autobook.staging`.
  / out of scope:
  - everything of D1 (#31);
  - the writer lock, journal and pre-image checks (#38);
  - normalisation, correlation, classification, disposition, the batch and version gates (exit 3, #46) and the review file;
  - investment statements (S2) and FX;
  - PostgreSQL;
  - `autobook status` and coverage;
  - clearing holds;
  - the architecture diagrams (#114, wave 1): a diagram that is still stale is named in the PR body, not edited;
  - any real data.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.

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
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
