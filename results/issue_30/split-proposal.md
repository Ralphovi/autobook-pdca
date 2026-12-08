<!-- pdca:split-proposal v1 -->
# Split proposal — issue 30

<!-- Authored by the planner at Plan with the human (2026-12-06), from results/issue_30/brief.md.
     Each child is a complete brief. Decisions D1–D5 of the parent brief bind both children. -->

## Why this slice is oversized

#30 as briefed has two separable outcomes, and each is a full cycle on its own.

1. **Statements come in.** This is the OFX parser, the source configuration, the staging store, the `propose` command with the driver contract (#158), and every rejection that judges a file by itself or against the latest admitted statement only. It is four new production surfaces plus a CLI command. On its own it is as large as #27 (flagged oversized).
2. **The balance chain handles real arrival orders.** This means:
   - statements handed over out of order, with the rechecks of every admitted statement whose check the newcomer changes (`uncovered_day`, the deferred assertion);
   - the pair rule between any two end-of-day balances, which holds the source;
   - the balance scan of a rejected statement against admitted coverage;
   - periodless sources, chained one after another, with the first call admitting all or none;
   - the missing-statement retry within one call.
   This is §5's densest text, `0005-beancount-ledger.md:504-659`, and it has its own review surface: whether a hold is raised and whether a check record is overwritten correctly.

The seam is clean. Child 1 can **fail closed** wherever child 2's rules would apply: a statement older than an admitted one of its source and currency is rejected, and a periodless source's statement is rejected. Every such rejection is checked again on the next handover (0005 §5: "A file that was rejected is checked again from the start"), so nothing is lost. Child 2 then removes those two refusals.

## Wave sketch

- **child-1 → child-2 → #31.** Child 2 builds on child 1's parser, store, admission loop and chain anchor. Both edit `src/autobook/pipeline/admission.py`, `tests/test_skeleton.py` (child 1 only) and ch.5 *Admission and dedup*, so they cannot share a wave.
- **#31 depends on child 2**, not on the parent. Retarget #31's `Depends on` to child 2's id after `--accept`.
- **Child 1 builds after #145** (the threat model on 0005), as the parent does. The split format takes only sibling labels in `Depends on`, so `145` is added to child 1's brief after `--accept`.

<!-- pdca:child child-1 -->
- **Slug:** ofx-parser-and-admission-core
- **Defect / goal:** This is missing functionality: Autobook cannot take a statement in. On `origin/main` (`80f10c1`), `src/autobook/pipeline/statement_source.py:16-18`, `src/autobook/pipeline/admission.py:16-18` and `src/autobook/staging.py:17-19` are skeleton stubs that raise `NotImplementedError`. `autobook` has only `export` (`src/autobook/cli.py:64-89`): no `propose`, no OFX parser, no source configuration.

  The normative design is proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`): §4.1 `:217-224`, §4.2 `propose` `:234`, §4.3 `:270-283`, §4.5 `:299-321`, §4.6 `:323-418`, §5 `:420-799` and §11 `:2287-2445`. The driver contract is #158 (`31791ba`).

  **Decisions taken at Plan (human, 2026-12-06), binding:**
  - **D1. Overlap is #31's.** A statement sharing a covered day with an admitted statement of the same source is rejected ("overlaps an admitted statement"), and a bank-supplied ID already staged is rejected ("bank ID already staged"). Both are fail-closed and checked again on the next handover.
  - **D3. Conservative v1 answers**, recorded in 0005:
    - no declared gaps;
    - no ledger seeding (a first statement records `not_possible`/`no_predecessor`);
    - a line before `DTSTART` rejects;
    - an intraday cutoff rejects;
    - a memo-format change stays rejected (#31);
    - no replacing of an admitted statement;
    - no clearing of holds;
    - no restarting of a periodless chain.
  - **D4. No writer lock yet.** The writer lock, journal and pre-image checks are deferred to #38. Until then, a `propose` call holds SQLite's `BEGIN IMMEDIATE` from before its first staging read to one commit at the end.
  - **D5. File locations.** Configuration `$XDG_CONFIG_HOME/autobook/config.toml` (or `~/.config/…`), overridable with `--config PATH`. Store `$XDG_DATA_HOME/autobook/staging.sqlite3` (or `~/.local/share/…`).
  - **Split boundary (child 2's).** This child **rejects**:
    - a statement whose covered days end before the latest covered day of an admitted statement of its source and currency ("earlier than an admitted statement");
    - a statement of a source configured `periodless = true` ("periodless sources not supported yet").
    It does **no** retry within a call. Child 2 lifts all three.
- **Success criterion:** New modules `tests/test_ofx.py` and `tests/test_admission.py` pass with the patch applied and fail with the production change reverted. They use only synthetic OFX bytes from a standard-library-only builder under `tests/fixtures/synthetic/`, a synthetic Beancount ledger and `config.toml` in `tmp_path`, and `XDG_DATA_HOME` set to `tmp_path`. No real memo, IBAN, bank code or institution name appears. They assert:
  1. **Parser (§4.6).**
     - It reads a bank statement (`STMTRS`/`BANKACCTFROM`: `BANKID`, `BRANCHID` where present, `ACCTID`, `ACCTTYPE`) and a card statement (`CCSTMTRS`/`CCACCTFROM`, with the issuer from the sign-on `ORG`/`FID`).
     - For each it returns `CURDEF`, `DTSTART`/`DTEND` and `LEDGERBAL` (`BALAMT` in integer cents, `DTASOF`).
     - Per line it returns `FITID`, the date of `DTPOSTED` (time and zone ignored, `DTUSER` unread), `TRNAMT` in integer cents, and `NAME` and `MEMO` byte for byte (line breaks kept, XML escapes decoded, no length limit). The effective currency is `CURRENCY` over `CURDEF`, never `ORIGCURRENCY`. It also reports the presence of `CORRECTFITID`, `CORRECTACTION` and `REVERSALFITID`.
     - It accepts unclosed leaf elements, treats `<BALAMT />` as absent, and accepts a statement without lines.
     - It refuses OFX 2.x (unsupported), a header other than `OFXHEADER:100`/`DATA:OFXSGML`/`VERSION:102`, unparsable input, two statements in a file, and `INVSTMTRS` (not before S2).
     - For a multi-statement or truncated file it still yields every intact record's correction markers and every readable statement's identity and end-of-day closing balance, for the hold scan.
  2. **Each rejection rejects the whole statement and stages nothing.** One parametrised case per reason. Each asserts:
     - exit **7**;
     - the standard-error report names the argument position and the reason;
     - `statements.status = rejected` with the reason;
     - no `proposals` or `statement_lines` row for that file.
     The reasons are:
     - parse failure; OFX 2.x; multiple statements; investment statement;
     - a line without date, amount or currency; an amount not in whole cents (line or balance); balances in more than one currency;
     - identity unconfigured, or matching several sources (a card's issuer missing or ambiguous);
     - a statement, line or balance currency not on the account's `open` directive, or not among the source's configured currencies;
     - the ledger account not open;
     - "period missing", "period ends before it starts", "intraday cutoff not supported";
     - a line after `DTEND` or after the closing balance's date, or before `DTSTART`; a closing balance dated before the period;
     - a cash correction or reversal record, which also records a `cash_correction` hold. The hold is recorded as well when a multi-statement or truncated file is rejected for that reason first.
     - "bank ID missing" and "duplicate bank ID in the statement" (bank-supplied sources);
     - D1's two reasons, and the split boundary's two reasons;
     - "already admitted from the same original statement" (#158); "one file, two producers"; "one file, two originals";
     - "previous statement not admitted" (an uncovered day directly before this statement's first covered day, after the latest day admitted statements cover, also with no movement in it);
     - "lines do not reconcile with the previous statement's closing balance";
     - "conflicting closing balance" (same as-of date, different amount), which also records a `balance_conflict` hold. That holds even when the file is rejected for another reason first.
  3. **Chain basics.**
     - Three consecutive statements are admitted, with `balance_check = passed` and `balance_anchor` set to the previous statement's checksum; the first records `not_possible`/`no_predecessor`.
     - A statement without lines continues the chain.
     - `no_closing_balance` and `undated_balance` are recorded where §5 *Recording the check* says.
  4. **Idempotency.**
     - Handing over an admitted file again leaves every table's content identical, with exit 0.
     - A file rejected for an unconfigured account is admitted once the configuration names it.
     - In one call, a planted balance mismatch rejects one file (exit 7) while another file is admitted with its lines staged.
  5. **Driver contract (§4.2, #158).**
     - `--producer FILE STRING` is stored in `statements.producer`.
     - `--originals-from -` reads NUL-ended `checksum<TAB>path` records from standard input. Paths are compared as raw bytes with the `FILE` arguments, and the value is stored in `statements.original_checksum`.
     - Each §4.2 usage error exits **2**, naming the record's position and never the checksum.
  6. **Privacy and the store.**
     - No standard-error text and no stored reason holds a memo, name, `ACCTID`, `BANKID`, amount or path.
     - The store directory is `0700` and the file `0600`.
     - A store with another schema version, or with group or other permissions, is refused with exit 2.
- **Falsifiability:** RED comes from C4-verify (`engine/scripts/run-verify.sh`: host pytest with `PYTHONPATH=$WT/src`). Its red leg reverts every non-`tests/` hunk: the three modules return to their stubs, `config.py` disappears, and `cli` loses `propose`.
  - Every import of `autobook.pipeline.statement_source`, `autobook.pipeline.admission`, `autobook.staging` and `autobook.config` happens **inside test function bodies**, never at module level (a collection error is UNVERIFIABLE) and never in fixtures (a setup error is not counted as a failure, so the gate reads "green without the fix"; lesson of #27).
  - The OFX builder imports only the standard library.
  - CLI tests call `autobook.cli.main([...])` and turn the red leg's argparse `SystemExit(2)` into an assertion failure.
  The reader (`book/reader.py`) is unchanged, so the synthetic ledger loads in both legs. RED can be produced on the environment Do gets.
- **Invariant to restore:** A statement is admitted whole or not at all, and an admitted statement's lines are staged once under stable keys. Nothing a rejected statement holds is staged. Every decision is recorded with the file's checksum, so the same file never changes staging twice, and a rejected one is judged again from the start. Sources: 0005 §5 and §17; AGENTS.md hard rules ("Only an admitted statement is skipped on its checksum"; "A statement is admitted whole or not at all"); ch.5 §5.2. Self-test: guarding one rule cannot satisfy this, because it spans every rejection reason, the hold scan and the single store transaction.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** On `origin/main` (`80f10c1`), `python -c "from autobook.pipeline import admission; admission.admit_statement()"` raises `NotImplementedError`. `autobook propose x.ofx` exits 2 with "invalid choice: 'propose'".
- **Scope (one logical fix) / out of scope:**
  - **Parser:** `src/autobook/pipeline/statement_source.py`, standard library only, a pure function from bytes to parsed statement(s) plus scan data, or a refusal.
  - **Configuration:** a new `src/autobook/config.py` (`tomllib`; unknown keys and duplicate sources are exit 2).
    - `[ledger]`: `main` and `owned` (recorded, not used yet).
    - `[[sources]]`, each with:
      - `account` (a path-component list);
      - `kind = "bank" | "card"`;
      - bank: `bankid`, optional `branchid`, `acctid`, `accttype`;
      - card: `acctid`, and `issuer = { org, fid }` with at least one key, each given one required to match;
      - `ids = "bank" | "synthesised"`;
      - `currencies` (non-empty);
      - `periodless` (default false).
  - **Store:** `src/autobook/staging.py` creates or opens SQLite with `PRAGMA user_version = 1`. It holds `statements`, `statement_lines`, `proposals` and `correction_holds`, each as §11, but only the columns this child writes. `proposals` rows have `status = pending`, the line facts and `proposal_id` = `AB-` + a ULID from the standard library (no new dependency). The line key is the bank ID, or `(checksum, ordinal)`.
  - **Admission:** `src/autobook/pipeline/admission.py`, every reason above, in §5's fixed call order (`:699-710`).
  - **Command:** `autobook propose [--config PATH] [--producer FILE STRING]… [--originals-from -] [--json] FILE…`.
    - The ledger comes from the configuration, and the `coa` is read through `autobook.book.reader` as `export` does.
    - Exit 0 when nothing is rejected (an all-skipped call included); exit 7 on any rejection; exit 2 for usage, configuration and ledger-load errors (provisional, like `export`, until #38).
    - `--json` prints per file its position, checksum, status and reason.
  - **Docs, same PR:**
    - ch.5 package layout `:24-30`, *Statement source* `:151-205`, *Admission and dedup* `:207-291`, *Staging store* `:1000-1096` and §5.5 `:1239-1341`, all as built, with D4 and D5 and the split boundary stated.
    - 0005: every "settled with milestone 3a" (`:356`, `:398`, `:418`, `:438`, `:556`, `:629`, `:649`, `:659`, `:672`, `:1405`) gets its D3 answer and an *Open questions* entry. The PR body lists them for the human to file as issues.
    - AGENTS.md: a dated D4 note under *One Autobook writer at a time*.
    - `.oss-scanner/threat_model.md`: the admission bullet as built.
    - `tests/test_skeleton.py:22`: `IMPLEMENTED` gains the three modules.
  / out of scope:
  - child 2's rules: out-of-order rechecks, `uncovered_day`, the pair rule and its holds, the pair scan of a rejected file, periodless chains, the call retry;
  - D1 (#31);
  - the writer lock (#38);
  - normalisation and every later pipeline step;
  - S2, FX, PostgreSQL, `status`, hold clearing;
  - the architecture diagrams (#114): a diagram that is still stale is named in the PR body, not edited;
  - any real data.
- **External dependencies:** none (Beancount is already a project dependency in the instance venv, and ledger tests need no Docker)
- **Test file:** tests/test_admission.py
- **Citations expected:** Do must cite path:line on `main` for every change. Peers to mirror:
  - `src/autobook/cli.py`: `_parser` `:64-89`, `_fail` `:91-96`, and `_export` `:99-135` (the `reader.read` call and the refusal in the reader's words);
  - XDG resolution: `_default_user_dir`, `src/autobook/pipeline/normaliser.py:143-147`;
  - value-free errors: `src/autobook/pipeline/trial.py:715`, `:751`;
  - account currencies: `CoaAccount`, `src/autobook/contracts.py:140-150`;
  - synthetic ledgers in `tmp_path`: `tests/ledger/test_export.py`.
- **Difficulty:** high
- **Surfaces:** data
- **Prior-art check (triage cycles):** The three modules have only the skeleton commit `23ce73f` (and `a9f48e5`'s wording). No parser, config, admission test or store exists in any history. No open or closed-unmerged PR.
- **Disposition hint:** likely-fix
- **Ordering note:** Builds after #145 (the threat model on 0005), as the parent does: its security review is graded against the rewritten model, and both edit `.oss-scanner/threat_model.md`. The split format allows only sibling labels here, so `Depends on: 145` is added to this child's materialised brief after `split --accept`.
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
- **Slug:** balance-chain-full
- **Defect / goal:** Once child 1 lands, admission handles statements only in order, and only for sources that print a period. These four cases are rejected fail-closed instead:
  - a statement whose days end before an admitted one's: "earlier than an admitted statement";
  - any statement of a `periodless = true` source: "periodless sources not supported yet";
  - a missing statement that a later file of the same call would supply: the call is not retried;
  - a rejected statement's closing balance is compared only against same-date admitted balances.
  Proposal 0005 §5 (`docs/design/proposals/draft/0005-beancount-ledger.md:504-678` and `:699-732`) specifies the full chain:
  - out-of-order arrival, with rechecks of every admitted statement whose check the newcomer changes;
  - the `uncovered_day` record, and a check after a later as-of date that is deferred;
  - the pair rule between any two end-of-day closing balances whose days are covered, holding the source on failure;
  - the pair scan of a rejected file against admitted coverage;
  - periodless sources chained one after another, with `coverage_start` and the first call that admits all or none (discarding holds raised only against the discarded statements);
  - the missing-statement retry until a pass admits nothing.
  Decisions D1, D3, D4 and D5 of #30 bind this child too. In particular, under D3 there is no declared gap, no ledger seeding and no chain restart.
- **Success criterion:** A new module `tests/test_balance_chain.py` passes with the patch applied and fails with the production change reverted. It uses the same synthetic builder, ledger and config fixtures as child 1, and drives admission through `autobook propose`. It asserts:
  1. **A statement before its predecessor.**
     - A statement handed over before an earlier one of the same source is no longer rejected for the split boundary.
     - Handed over before its predecessor, it is admitted as the source's first statement (`no_predecessor`); the predecessor is admitted after it. The later statement's check is then rewritten to `passed` with the new anchor, in the same transaction that admits the predecessor.
     - A statement that leaves a gap behind an admitted one stays admitted, with its recheck recorded as `not_possible`/`uncovered_day`.
  2. **Within one call** a missing-statement rejection is retried after the others, so S3 then S2 then S1 in one call admits all three.
  3. **The pair rule.** Two end-of-day balances whose days become fully covered and whose lines do not sum to their difference make the statement causing it rejected ("does not reconcile with an admitted statement", naming its checksum) and record a `balance_conflict` hold naming both checksums. A **rejected** statement's valid closing balance is also compared against admitted balances over admitted coverage alone, and can hold the source.
  4. **A periodless source.**
     - Its chain admits in closing-date order, each statement's `coverage_start` the day after its predecessor's closing date.
     - It rejects "periodless statement out of order", "line before the previous statement's closing date" and "previous statement not admitted, or lines do not reconcile" (no hold).
     - It rejects a missing end-of-day balance, or the wrong date shape (`DTEND ≠ DTASOF`).
     - A same-date different balance is rejected as a conflicting closing balance with a hold.
     - A source's first call with one bad file admits none, and drops any hold raised only against a discarded statement.
     - A call holding an unattributable file starts no periodless chain.
  5. Every child-1 test still passes.
- **Falsifiability:** RED comes from C4-verify (`engine/scripts/run-verify.sh`). The red leg reverts this child's production hunks to child 1's admission, which **runs** and rejects with the split-boundary reasons, so each assertion fails as an ordinary assertion. Child 1's modules exist on the base (the wave fold), so no import fails. Imports of `autobook.*` still happen inside the test bodies, as in child 1. RED can be produced on the environment Do gets.
- **Invariant to restore:** The order in which statements are handed over never changes what is finally admitted or how each check is recorded. No two end-of-day balances of a source and currency both stand while the lines between them contradict them. Sources: 0005 §5 (*A missing statement*, *Out of order*, *Conflicting balances*, *A periodless source*, *Recording the check*), §11 `statements`, AGENTS.md "A statement is admitted whole or not at all". Self-test: no single guard satisfies this, because it spans every arrival order, every currency carried, and both source kinds.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** On the folded base (child 1 applied), hand over S2 then S1 of one source in two calls: S1 is rejected "earlier than an admitted statement". Configure a source `periodless = true`: each statement is rejected "periodless sources not supported yet".
- **Scope (one logical fix) / out of scope:**
  - `src/autobook/pipeline/admission.py`: remove the split-boundary refusals and implement criteria 1–4 exactly as 0005 §5 states them. The rechecks run in date order, and each recheck overwrites its record in the transaction that admits the statement causing it.
  - `src/autobook/staging.py`: only the columns these need, for example `coverage_start` for periodless sources, if child 1 did not add them.
  - Docs, same PR: ch.5 *Admission and dedup* (`:207-291`) without the split boundary, and the threat model's admission bullet if its wording changes.
  / out of scope:
  - D1 (#31), D3's deferred mechanisms, the writer lock (#38);
  - the version gate's refusal of a changed periodless setting (exit 3, #46). Until then, a changed setting for a source with admitted statements is refused with exit 2, and ch.5 says so.
- **External dependencies:** none
- **Test file:** tests/test_balance_chain.py
- **Citations expected:** Do must cite path:line on `main` (the folded base) for every change. Peer: child 1's own chain-anchor and hold-recording code in `src/autobook/pipeline/admission.py`, which this child extends rather than duplicates.
- **Difficulty:** high
- **Surfaces:** data
- **Prior-art check (triage cycles):** None beyond child 1. The rules come from #153, #155 and #157 (design).
- **Disposition hint:** likely-fix
- **Depends on:** child-1
<!-- pdca:end child-2 -->
