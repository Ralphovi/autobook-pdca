# Result — issue 160 / ofx-parser-and-admission-core

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: New modules `tests/test_ofx.py` and `tests/test_admission.py` pass with the patch applied and fail with the production change reverted. They use only synthetic OFX bytes from a standard-library-only builder under `tests/fixtures/synthetic/`, a synthetic Beancount ledger and `config.toml` in `tmp_path`, and `XDG_DATA_HOME` set to `tmp_path`. No real memo, IBAN, bank code or institution name appears. They assert:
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
  6. **One store transaction per call (D4).** A call with two files, the second of which fails after the first file's admission has been written to the store (the test makes a seam in admission or staging raise, inside the test body, for the second file only; Do names the seam in build-notes), leaves every store table's content identical to before the call, and no `statements` row for either file. A ledger-load error after the store is opened likewise leaves the store unchanged. Committing per file fails this case.
  7. **Privacy and the store.**
     - No standard-error text and no stored reason holds a memo, name, `ACCTID`, `BANKID`, amount or path.
     - The store directory is `0700` and the file `0600`.
     - A store with another schema version, or with group or other permissions, is refused with exit 2.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (372 of 377 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: AGENTS.md src/autobook/pipeline/admission.py src/autobook/
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #160, which adds `autobook propose` to parse OFX 1.0.2 statements, admit each whole or not at all, and stage accepted lines once in SQLite without writing to the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable whole-or-nothing admission invariant and the agreed fail-closed split. The production diff is 120,847 bytes, below the agreed 150 KB threshold (`brief.md:73`, `brief.md:102`, `brief.md:170`). |
| C2 Reproduction (red pre-fix) | PASS | With the new tests over the disposable target’s base, all 175 parser tests failed. The baseline bank fixture reaches the old parser stub and fails in the test body (`tests/test_ofx.py:53`). The frozen CLI red leg shows the missing `propose` command (`gate-logs/C4-verify.log:109`, `gate-logs/C4-verify.log:45228`). |
| C3 Change | FAIL | The patch does not yet satisfy whole-statement admission: after an interior decoding error, a rejected file can leave neither of the holds its later readable records require (`src/autobook/pipeline/statement_source.py:827`, `docs/design/proposals/draft/0005-beancount-ledger.md:700`). |
| C4 Verification (red→green) | PASS | Independently observed 175 parser tests red and then green, plus 19 passing import-boundary tests. Frozen runs show 372 of 377 tests red and all 377 green, all eight CI sessions successful, and 1,138 container tests collected (`gate-logs/C4-verify.log:17`, `gate-logs/C4-verify.log:45227`, `gate-logs/C4-ci.log:107`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN | Can the driver handover read a binary stream directly, without probing `stdin.buffer` and falling back to UTF-8 re-encoding? The text fallback cannot guarantee byte-for-byte path identity under the raw-byte contract (`src/autobook/cli.py:237`, `docs/design/proposals/draft/0005-beancount-ledger.md:234`). |
| T1 Structure | PASS | Parsing and staging remain separate from the ledger reader, so admission can be exercised without importing ledger libraries into the pipeline or adding a dependency. The source-tree import scan passed (`src/autobook/pipeline/statement_source.py:54`, `src/autobook/cli.py:303`, `tests/test_import_boundary.py:46`). |
| T2 Shape | PASS | The CLI and staging changes have matching architecture and threat-model updates. The threat-model touch check agrees with the affected paths (`docs/design/architecture/05-building-block-view.md:347`, `.oss-scanner/threat_model.md:78`, `gate-logs/T2-threat-model.log:10`). This check is about coverage of the change, not the behavioral claims in T5. |
| T3 Runtime | PASS | In real SQLite, a forced exception after staging left all four tables empty. In a separate mixed call, an out-of-range amount rejected only its own file, and a repeat of the admitted file added no rows (`src/autobook/staging.py:232`, `src/autobook/pipeline/admission.py:148`, `src/autobook/pipeline/admission.py:460`). |
| T4 Contribution | N/A | Commit and PR text are absent by design at Check. The contribution audit is rerun at publish (`check-gates.json:108`, `gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add `propose` regressions for a readable suffix after an encoding error, a source account with no declared currency, and an empty closing balance with a different currency from the actual balance. The current behavior loses holds, stages an ineligible line, or falsely rejects an otherwise valid file (`src/autobook/pipeline/statement_source.py:827`, `src/autobook/pipeline/admission.py:482`, `src/autobook/pipeline/admission.py:397`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether this slice is fit for ordinary v1 handovers once the admission defects are resolved. The already accepted limits mean users must hand refused files back in a later call until #161 and #31 lift them (`brief.md:138`, `docs/design/architecture/05-building-block-view.md:379`). |

### Confirmed observations behind T5

1. **A decoding error drops later hold evidence.** I admitted a synthetic baseline, then handed the real admission code a rejected file with an interior invalid UTF-8 byte followed by an intact correction record and a readable, conflicting same-date closing balance. The parser reported no marker or closing balance and SQLite recorded zero holds. The file should stay rejected, but the scan must continue far enough to record both holds. The existing mid-character test covers a truncated tail, not an intact suffix after the bad byte (`src/autobook/pipeline/statement_source.py:813`, `tests/test_admission.py:997`, `docs/design/proposals/draft/0005-beancount-ledger.md:703`).
2. **An unrestricted ledger account is not an explicitly denominated statement source.** With EUR in the source configuration but an empty currency list in an otherwise open CoA entry, admission staged one EUR proposal. The generic CoA contract says empty allows any currency, but admission specifically requires an explicit declaration on the source account. Apply also requires that declaration, so the accepted line cannot proceed unchanged (`src/autobook/contracts.py:148`, `src/autobook/pipeline/admission.py:481`, `docs/design/proposals/draft/0005-beancount-ledger.md:476`, `docs/design/proposals/draft/0005-beancount-ledger.md:1589`).
3. **An empty `BALAMT` still counts as a second balance.** A synthetic statement with an empty USD `LEDGERBAL`, an actual EUR `AVAILBAL` and currencies allowed by both source and ledger was rejected as “balances in more than one currency.” The profile says an empty `BALAMT` is no closing balance. Exclude an absent amount from stated-balance currency checks while retaining the specified cutoff check (`src/autobook/pipeline/admission.py:397`, `src/autobook/pipeline/admission.py:447`, `src/autobook/pipeline/admission.py:520`, `docs/design/proposals/draft/0005-beancount-ledger.md:342`).

### Evidence and prior art

- The patch reverse-checks cleanly against the supplied target. For red, I used a scratch copy of its pre-fix commit with the bundle tests retained, leaving the supplied tree unchanged. The direct runtime observations above used the patched parser, admission code and real SQLite with a synthetic CoA. They did not exercise the Beancount loader.
- Local docs and spelling checks, the 52 licence-checker unit tests, and Ruff lint passed. Available Ruff 0.15.0 would reformat one lambda in `tests/test_admission.py:2032`, but the pinned 0.14.2 gate passed (`noxfile.py:49`, `gate-logs/C4-ci.log:14`). This reviewer host lacks Beancount and scikit-learn and cannot access Docker. The full CLI and CI verdict relies on their actual frozen executions, and the container log establishes collection only. No new external dependency was left unexercised by the bundle’s gates (`brief.md:109`, `gate-logs/C4-ci.log:75`, `gate-logs/C4-testenv-collect.log:41`).
- Independently intersected all 15 affected paths with the changed-file lists for 50 merged and three open repository PRs. The closed-unmerged search returned none. Among those merged PRs, only #49 touched the three skeleton modules, and #139 touched the CLI for `export`. No prior PR touched the four new file paths. The open #164 touched only the threat model among these paths and corresponds to the already-declared ordering dependency (`brief.md:119`, `brief.md:122`). [Closed PRs](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed) · [Threat-model PR](https://github.com/Ralphovi/autobook/pull/164)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: #160 ofx-parser-and-admission-core (iteration 5)

**Evidence, re-run.** I ran the green leg on `$PDCA_TARGET` with the instance venv (Python 3.14, Beancount 3.2.3): `tests/test_ofx.py` and `tests/test_admission.py` gave 372 passed. In the red leg of `gate-logs/C4-verify.log`, 372 of 377 tests fail, with no setup or collection errors. The 5 that pass are the first 5 tests run, which are `tests/test_skeleton.py` tests, so they are not the bundle's own tests. The tests drive the real `autobook.cli.main(["propose", …])` path and read the store back through their own SQLite connection, so they do not test a copy of production. The tests for the four iteration-4 fixes check what they claim:
- header refusal: `tests/test_admission.py:1069-1110`, which also checks both holds;
- the plugin writing to descriptor 1 or `sys.__stdout__`: `:1540-1640`;
- fullwidth and Arabic-Indic digits: `:445-447`, `tests/test_ofx.py:284`;
- PERCENT/NUMBER `BAL` entries admitted and then chained: `:1495-1520`.

## Findings

- NEEDS-HUMAN [impl] — **Text shaped like a tag but outside the tag grammar is read silently as leaf text.** This hides correction markers, and even whole records, from the parser and from the hold scan. The cause is `src/autobook/pipeline/statement_source.py:126`: `_TAG` only matches `<NAME>`, `</NAME>` and `<NAME />` with nothing but whitespace after the name. Any other `<…>` is not a tag, so it becomes part of the leaf value that runs to the next real tag (`:606-610`, and the closed-leaf branch at `:598-605`). It only counts as a syntax error when it falls between leaves (`:583-584`). The parser is inconsistent here: `<MEMO>A <B> C</MEMO>` is refused ("does not parse as OFX"), but `<MEMO>A <B x> C</MEMO>` is admitted. Both cases below are reproduced:
  1. **Through `propose`.** I took the suite's own `JAN` file and changed `<MEMO>synthetic one</MEMO>` to `<MEMO>synthetic one <CORRECTACTION x>DELETE</MEMO>`. Result: exit **0**, `file 1: admitted`, both lines staged, **no `cash_correction` hold**, and the stored `raw_memo` holds the tag text. The check at `admission.py:338` never fires.
  2. **Parser only.** A record with an unclosed `<NAME>` (OFX 1.x SGML style), followed by `</STMTTRN x>`, `<STMTTRN x>`, `<TRNTYPE x>DEBIT`, `<DTPOSTED x>20260106`, `<TRNAMT x>-500.00`, `<FITID x>2`, then the real `</STMTTRN>`. `read_statements` returns **one** line, and its `NAME` swallows the second record. A lenient reader would see two records. On a source's first statement (`no_predecessor`), nothing downstream catches the missing −500.00.

  A converter that follows the profile never emits this, because ofxstatement escapes `<` as `&lt;` (0005 §4.6 rule 1: "closed tags and XML escapes"). So refusing it costs no valid file. Admitting it reads a statement that breaks the profile instead of refusing it. It also goes against the parser's own stated rule that it "never drops a record" (`:31`).

  **Fix:** treat a `<` followed by `/`, `!` or a letter that is not a complete `_TAG` match as a syntax error (`self.error()`). This keeps the scan's resync behaviour. Add red→green tests for both cases through `propose`, asserting exit 7, nothing staged and the `cash_correction` hold.

## Refutations tried that did not hold

None of these needs action:
- **Iteration-4 item 1 (header refusal still scans).** `_body` returns the header's reason and still parses the body (`statement_source.py:809-830`). `read_statements` then raises with `scanned` (`:1072-1074`), and `_judge` records the holds from it (`admission.py:209-210`). Variants tried, each refused with its reason and still scanned:
  - a stray header row;
  - `OFXHEADER:200` in front of an SGML body;
  - no header at all;
  - `<?xml` after header rows.
- **Iteration-4 item 2 (stdout).** `_admit` loads the ledger under `_stdout_kept` (`cli.py:298-303`), which moves descriptor 1 aside (`:442-477`).
- **Iteration-4 item 3 (digits).** `_DATE`, `_AMOUNT` and `_ENTITY` use `[0-9]` (`statement_source.py:129-138`). There is no `\d` or `isdigit` in the touched modules. A numeric entity that decodes to a fullwidth digit is still refused.
- **Iteration-4 item 4 (BALLIST).** `_money` (`:943-947`) skips PERCENT/NUMBER entries. A `BALTYPE` nested out of place or in lower case falls back to money, so the statement is rejected (fail-closed). `BAL` and `VALUE` out of place are refused (`_PLACE`, `:236-237`).
- **Amounts.** I tried `-.5`, `10.`, 101-digit values, 30-digit fractions and out-of-range values. Each gives whole cents exactly or a fixed rejection. `staged_sum` adds the amounts in Python (`staging.py:301`).
- **Hold missed inside one call.** A rejected file B that sorts before file A, and whose balance conflicts with A, gets no `balance_conflict` hold when A is admitted later in the same call. This matches 0005:740-744 ("as if each were handed over in its own call in that order"), and B gets the hold on its next handover. Not a defect.
- **A line in another currency** (CURDEF EUR, a `CURRENCY` of USD, both declared) is left out of the EUR reconciliation (`admission.py:639`) but the statement still records `passed`. This matches 0005 (one balance currency per v1 statement; overlap per currency is #31's). Not a defect in this diff.
- **Store and transaction.** One `BEGIN IMMEDIATE` per call, with a rollback on any exception (`staging.py:232-244`). The ledger is loaded inside it (`cli.py:302-304`). I found no commit on any other path.

I could not refute anything else. There is no `[human]` finding.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): ofx-parser-and-admission-core (#160, iteration 5)

**Untrusted inputs this diff touches:** OFX file contents (threat model, *Where untrusted input enters* item 1: memos, names, FITIDs, amounts, dates, balances, structure), the FITID (item 3), and the driver's producer strings and original checksums (`--producer`, `--originals-from -`; item 2). The config file and the ledger/plugins are trusted (*Trusted*, item 4).

## Findings

- NEEDS-HUMAN [impl] — **Low** (failure granularity; reachable only after the user changes a source's `ids` setting). `src/autobook/pipeline/admission.py:650` with `src/autobook/staging.py:84`/`:395-411`. A line is keyed by its raw FITID when `ids = "bank"` and by `f"{checksum}:{ordinal}"` when `ids = "synthesised"`. Both kinds share one key space, `PRIMARY KEY (source_account, line_key)`. The `staged_keys` pre-check only runs for `ids == "bank"` (`admission.py:572-575`). **Who controls it:** the FITID is written by the converter or bank (item 3), so it can be any string, including the shape `<64 hex>:<n>`. **What goes wrong:** say a statement is admitted under `ids = "bank"` with a FITID equal to `sha256(B) + ":0"`, and the user then switches the source to `ids = "synthesised"`. When file B is handed over on non-overlapping days, its first `INSERT INTO proposals` raises `sqlite3.IntegrityError`. `_propose` turns that into "the staging store failed" with exit 2 (`cli.py` `_propose`), and the whole call rolls back. Every other file in the call, valid ones included, is then not admitted, and this repeats on every call that includes B. Nothing is wrongly booked (the failure is closed and the store stays unchanged). But a problem with one statement stops the whole call instead of being one file's exit-7 rejection. That is the rubric's *Failure granularity* class, which iteration 1 item 2 already fixed for amount overflow. **Test that shows it:** stage a synthetic bank-ID statement whose `<FITID>` is `sha256(fileB) + ":0"`. Rewrite `config.toml` to `ids = "synthesised"`. Then call `propose fileB fileC` with fileC valid. Today this returns exit 2 and fileC is not admitted. Expected: fileB is rejected with exit 7 and a recorded reason, and fileC is admitted. **Fix options:** give the two key forms separate namespaces (for example a prefix that no FITID can produce, or a `key_kind` column in the key), or run `staged_keys` for synthesised keys too and reject.

No Critical, High or Medium finding.

## What was checked, with no finding

- **Whole-or-nothing / no line from a rejected statement** (High class). `admission._judge` (`admission.py:208-221`) calls `store.admit` only after `_statement` returns. Every check raises `_Reject` before the one `admit` write, which writes the statement row and all its lines together (`staging.py:356-416`). The whole call runs inside one `BEGIN IMMEDIATE` (`cli.py` `_admit`, `staging.py:231-244`), so a ledger-load error or an unexpected exception rolls back everything, the holds included. That matches D4 and brief criterion 6.
- **Skip only on an admitted checksum.** `admission.py:149-152` skips a file only when its row is `admitted`. A rejected file is parsed and judged again from the start. The original checksum is used only to reject (`admission.py:332-337`), never to skip.
- **Money.** `statement_source._cents` (`:882-904`) matches ASCII digits only (`:138`). It decides whole cents on the exact `Decimal` value, with a precision sized to the digits and `Inexact`/`Rounded` trapped. It uses no float and range-checks against signed 64 bits. `staged_sum` adds the amounts in Python (`staging.py:286-301`), so it cannot overflow. The balance check (`admission.py:639-642`) is exact integer arithmetic. All money is integer cents.
- **Currency read, never assumed.** A line or balance takes its currency from `CURSYM`, else `CURDEF`. A `CURRENCY` with no `CURSYM` makes the file misshapen (`:747-748`, `:907-912`). `ORIGCURRENCY` is never read. `_ledger` (`admission.py:476-485`) checks every currency used against the account's `open` currencies and the source's configured currencies.
- **Correction/reversal records and holds.** Markers are picked up at any depth for the scan (`:627-630`, `:749-754`), behind a refused header (`:1073-1074`) and past syntax errors. `_scan` runs before any rejection reason (`admission.py:209-210`), and the `cash_correction` and `balance_conflict` holds are written in the same transaction.
- **Parser robustness (crash or hang from a statement file).** Nesting is capped (`_MAX_DEPTH`, `:144`). Tags are read lazily (`:576-613`). An unterminated comment is a single `find`, not a re-scan (`:615-621`). Invalid dates such as year 0 or Feb 30 give `Moment(None, None)` (`:870-873`), not an exception. Entity decoding refuses NUL and surrogates (`:426`). A body that is not UTF-8 is cut at the first bad byte (`:827-830`). I found no uncaught exception path from file bytes other than the finding above.
- **Identity / source attribution.** A card's issuer is read only from the sign-on `FI` (`_SIGNON`, `:707-710`). Zero or several matching sources reject (`admission.py:385-394`). The config forbids two sources with the same account or identity (`config.py:230-236`).
- **Privacy of errors and stored reasons.** Every reason is a fixed constant (`admission.py:58-88`, `statement_source.py:83-87`). The `detail` text holds positions only (`admission.py:246-250`). The stderr lines are `file N: rejected: <reason>` (`cli.py` `_admit`). Usage errors name a record or argument position and never the checksum or path (`cli.py` `_handover`, `_originals`). `ConfigError` and `StoreError` print no values (`config.py:223-227`, `staging.py:175-180`). `--json` prints the position, the OFX checksum, the status and the fixed reason. Ledger-load errors pass on the reader's own words to the user's terminal, as `export` already did. No memo, name, account or institution ID, amount or path reaches stderr or a stored reason.
- **Store privacy.** The directory is created `0700` and the file `0600` with `O_EXCL`. The umask can only narrow those modes. A store with group or other permission bits, another owner (`staging.py:189-195`) or another `user_version` (`:216-219`) is refused with exit 2.
- **Driver inputs.** The `--originals-from` checksum is limited to printable ASCII, 1–128 characters (`cli.py` `_CHECKSUM`). Paths are compared as raw bytes. Duplicate or unmatched records are usage errors. Producer strings are stored as given and used only to compare copies of one file.
- **Boundary.** The new modules import neither `beancount` nor `ofxstatement`. The ledger is reached only through `reader.read` and the `coa` contract (`cli.py` `_read_ledger`). No program is started.
- **Tests on the attacker-reachable cases.** `tests/test_admission.py` (59 tests) and `tests/test_ofx.py` (46 tests) cover every rejection reason through `propose`, the hold scan on refused, truncated and broken files, the memory budget, the value-free stderr check and the single transaction. C4-verify reports red without the fix (372 of 377 failed) and green with it. The key-collision case above is not covered.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Can the driver handover read a binary stream directly, without probing `stdin.buffer` and falling back to UTF-8 re-encoding? The text fallback cannot guarantee byte-for-byte path identity under the raw-byte contract (`src/autobook/cli.py:237`, `docs/design/proposals/draft/0005-beancount-ledger.md:234`).
- [ ] T5 Judgment — Add `propose` regressions for a readable suffix after an encoding error, a source account with no declared currency, and an empty closing balance with a different currency from the actual balance. The current behavior loses holds, stages an ineligible line, or falsely rejects an otherwise valid file (`src/autobook/pipeline/statement_source.py:827`, `src/autobook/pipeline/admission.py:482`, `src/autobook/pipeline/admission.py:397`).
- [ ] Validation — fitness-to-purpose — Decide whether this slice is fit for ordinary v1 handovers once the admission defects are resolved. The already accepted limits mean users must hand refused files back in a later call until #161 and #31 lift them (`brief.md:138`, `docs/design/architecture/05-building-block-view.md:379`).
- [ ] **Text shaped like a tag but outside the tag grammar is read silently as leaf text.** This hides correction markers, and even whole records, from the parser and from the hold scan. The cause is `src/autobook/pipeline/statement_source.py:126`: `_TAG` only matches `<NAME>`, `</NAME>` and `<NAME />` with nothing but whitespace after the name. Any other `<…>` is not a tag, so it becomes part of the leaf value that runs to the next real tag (`:606-610`, and the closed-leaf branch at `:598-605`). It only counts as a syntax error when it falls between leaves (`:583-584`). The parser is inconsistent here: `<MEMO>A <B> C</MEMO>` is refused ("does not parse as OFX"), but `<MEMO>A <B x> C</MEMO>` is admitted. Both cases below are reproduced:
- [ ] **Low** (failure granularity; reachable only after the user changes a source's `ids` setting). `src/autobook/pipeline/admission.py:650` with `src/autobook/staging.py:84`/`:395-411`. A line is keyed by its raw FITID when `ids = "bank"` and by `f"{checksum}:{ordinal}"` when `ids = "synthesised"`. Both kinds share one key space, `PRIMARY KEY (source_account, line_key)`. The `staged_keys` pre-check only runs for `ids == "bank"` (`admission.py:572-575`). **Who controls it:** the FITID is written by the converter or bank (item 3), so it can be any string, including the shape `<64 hex>:<n>`. **What goes wrong:** say a statement is admitted under `ids = "bank"` with a FITID equal to `sha256(B) + ":0"`, and the user then switches the source to `ids = "synthesised"`. When file B is handed over on non-overlapping days, its first `INSERT INTO proposals` raises `sqlite3.IntegrityError`. `_propose` turns that into "the staging store failed" with exit 2 (`cli.py` `_propose`), and the whole call rolls back. Every other file in the call, valid ones included, is then not admitted, and this repeats on every call that includes B. Nothing is wrongly booked (the failure is closed and the store stays unchanged). But a problem with one statement stops the whole call instead of being one file's exit-7 rejection. That is the rubric's *Failure granularity* class, which iteration 1 item 2 already fixed for amount overflow. **Test that shows it:** stage a synthetic bank-ID statement whose `<FITID>` is `sha256(fileB) + ":0"`. Rewrite `config.toml` to `ids = "synthesised"`. Then call `propose fileB fileC` with fileC valid. Today this returns exit 2 and fileC is not admitted. Expected: fileB is rejected with exit 7 and a recorded reason, and fileC is admitted. **Fix options:** give the two key forms separate namespaces (for example a prefix that no FITID can produce, or a `key_kind` column in the key), or run `staged_keys` for synthesised keys too and reject.
- [ ] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [ ] **D1 is both in scope and out of scope.**
- [ ] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [ ] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [ ] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [ ] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [ ] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [ ] size backstop — this slice is behaving oversized: patch is 284 KB (threshold 100 KB); 4 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human chose iterate-do (round 6): rebuild this slice, do not re-split; the size backstop does not apply (production src/ diff ~121 KB, under the human's 150 KB production-code threshold). Fix the six attempt-5 findings, each with a red->green regression test through `propose`: 1. Decoding error mid-file must not end the hold scan (statement_source.py `_body`, which cuts at the first bad byte): keep scanning the intact suffix after an invalid UTF-8 byte (e.g. decode with a replacement/skip so later records stay readable) so a later correction record records a `cash_correction` hold and a later conflicting closing balance records a `balance_conflict` hold. The file stays rejected. Test: baseline admitted, then a file with an interior invalid byte followed by an intact CORRECTACTION record and a conflicting same-date LEDGERBAL -> exit 7, both holds recorded. 2. Tag grammar: inside leaf text, a `<` followed by `/`, `!` or a letter that is not a complete `_TAG` match (statement_source.py:126, :598-610) is a syntax error ("does not parse as OFX"), keeping the scan's resync. Tests through `propose`: `<MEMO>synthetic one <CORRECTACTION x>DELETE</MEMO>` -> exit 7, nothing staged, `cash_correction` hold; and the parser case where `</STMTTRN x>`/`<STMTTRN x>` inside an unclosed NAME would swallow a second record -> refused. 3. Source ledger account must explicitly declare currencies (admission.py `_ledger`, `if account.currencies and ...`): an open account with an empty currency list rejects with the currency-not-opened reason (apply requires the declaration, 0005:476, :1589). Test: EUR configured on the source, empty currency list on the CoA entry -> exit 7, nothing staged. 4. An empty `BALAMT` is no closing balance and must not count in the stated-balance currency checks (admission.py:397, :447, :520); keep the specified cutoff check. Test: empty USD LEDGERBAL + actual EUR AVAILBAL, both currencies allowed -> admitted, not "balances in more than one currency". 5. Line-key namespaces: bank FITIDs and synthesised `<checksum>:<ordinal>` keys share `PRIMARY KEY (source_account, line_key)` (staging.py:84, :395-411; admission.py:572-575, :650). Separate the namespaces (e.g. a prefix no FITID can produce, or a key_kind column) or pre-check synthesised keys too, so a collision is a per-file exit-7 rejection, never an IntegrityError -> exit 2 for the whole call. Test: stage a bank-ID statement whose FITID is sha256(fileB)+":0", switch the source to ids = "synthesised", `propose fileB fileC` -> fileB rejected exit 7 with a reason, fileC admitted. 6. `--originals-from -` (cli.py `_originals`): read standard input as bytes only; do not fall back to `stdin.read().encode("utf-8")`. If no binary stream is available, it is a usage error (exit 2), so raw-byte path identity (0005:234) is guaranteed. Test the no-buffer case. Previously decided and unchanged: Validation / fitness-to-purpose (the interim fail-closed rejections are accepted until #161/#31), and the Plan-advisory items answered by the brief revision (brief.md:121).
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
