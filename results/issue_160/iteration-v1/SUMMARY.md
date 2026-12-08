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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (160 of 165 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: AGENTS.md src/autobook/config.py src/autobook/pipeline/adm
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #160, which adds `autobook propose` to parse OFX 1.0.2 and atomically admit or reject whole statements in a private SQLite staging store.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable whole-file admission, stable keys, per-call rollback and a falsifiable pre-fix failure, with the overlap and writer work assigned to later slices (`brief.md:31`, `brief.md:63`, `brief.md:101`). |
| C2 Reproduction (red pre-fix) | PASS | With the frozen pre-fix base and only the test hunks applied, 160 of 165 tests failed in test bodies, with no collection or setup errors. The pre-fix CLI rejects `propose` (`tests/test_admission.py:561`, `gate-logs/C4-verify.log:24438`). |
| C3 Change | NEEDS-HUMAN | Decide whether `uncovered_day` belongs here or stays with #161 as planned — a February statement with a March 1 balance cutoff was admitted with that outcome, so this is a reachable change to the agreed split (`brief.md:101`, `src/autobook/pipeline/admission.py:571`). |
| C4 Verification (red→green) | PASS | Independent replay went from 160 failures to 165 passes with real Beancount. Frozen logs also show all eight nox sessions passing and 926 container tests collecting (`gate-logs/C4-verify.log:14`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve correction and balance evidence on refusal, and reject gaps in each carried currency — a mid-character truncation erased a readable correction and balance, a second transaction list was silently dropped, and a missing USD month was admitted (`src/autobook/pipeline/statement_source.py:329`, `src/autobook/pipeline/statement_source.py:431`, `src/autobook/pipeline/admission.py:343`). |
| T1 Structure | PASS | The parser remains independent of the ledger and store, and the CLI obtains typed ledger data through the reader before delegating admission, preserving the import and no-ledger-write boundaries (`src/autobook/pipeline/statement_source.py:27`, `src/autobook/cli.py:296`). |
| T2 Shape | PASS | The new command, staging contract and trust boundary are documented alongside the code, and the threat-model touch check agrees with the changed paths (`docs/design/architecture/05-building-block-view.md:314`, `.oss-scanner/threat_model.md:78`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | FAIL | One whole-cent amount beyond SQLite's integer range raised an uncaught `OverflowError` and rolled back an unrelated valid file in the same call. The bad statement needs a recorded refusal without losing its peer (`src/autobook/staging.py:391`, `src/autobook/cli.py:279`). |
| T4 Contribution | N/A | Contribution artifacts are absent by design at Check. The contribution gate deferred its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Require exact cent conversion and a regression beyond the current short fractions — the parser accepted `1.00000000000000000000000000001` as 100 cents after Decimal context rounding, silently changing the input (`src/autobook/pipeline/statement_source.py:352`, `tests/test_ofx.py:165`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the driver's first rollout can tolerate rejecting overlaps, older files and periodless sources without an in-call retry — synthetic tests exercise those policies but cannot establish their impact on real handovers (`docs/design/architecture/05-building-block-view.md:337`). |

**Independent runtime observations**

- Cutting synthetic OFX immediately before `é` preserved the previous readable statement's correction marker and closing balance in the refusal scan. Cutting one byte later returned an empty scan. A separate file with two `BANKTRANLIST` aggregates, the second containing a correction, exited 0 with one proposal and no hold. Both outcomes defeat the required scan of intact evidence (`src/autobook/pipeline/statement_source.py:329`, `src/autobook/pipeline/statement_source.py:431`, `docs/design/proposals/draft/0005-beancount-ledger.md:700`).
- January declared `CURDEF=EUR` and a dated USD closing balance. March declared `CURDEF=USD`, with no February coverage. The two-file CLI call exited 0 and admitted March. January already carried USD, so March should have recorded “previous statement not admitted” (`src/autobook/pipeline/admission.py:343`, `docs/design/proposals/draft/0005-beancount-ledger.md:526`, `docs/design/proposals/draft/0005-beancount-ledger.md:772`).
- A valid January statement followed by a February line for `92233720368547758.08` left no statement or proposal rows. The parser supplied `9223372036854775808` cents, which SQLite could not bind (`src/autobook/pipeline/statement_source.py:352`, `src/autobook/staging.py:391`).

**Verification and prior art**

- The patch reverse-checks cleanly against the supplied, patched target. Local format, lint, types, licences, spelling and docs checks passed. The full local test run hit sandbox-denied loopback sockets in unchanged Paperless tests. A follow-up without that module passed 747 tests, and host collection found 921 tests. Docker access was unavailable locally. The frozen nox log shows 906 passes with the loopback tests included, and the frozen test-environment log shows successful container collection. These are host limits, not unmet admission dependencies (`brief.md:109`, `gate-logs/C4-ci.log:73`, `gate-logs/C4-testenv-collect.log:41`).
- Compared affected paths with the changed-file lists for all 41 returned closed PRs and all three open PRs. All 41 closed PRs were merged. The three parser/admission/store source paths matched only the package skeleton, and none of the new config or OFX/admission test paths matched prior work. The only open overlap was the expected #145 prerequisite on the threat model. [Package skeleton PR #49](https://github.com/Ralphovi/autobook/pull/49), [threat-model PR #164](https://github.com/Ralphovi/autobook/pull/164).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_160 (OFX parser and admission core)

I tried to refute the red→green evidence, the D4 single-transaction claim, and the "admitted whole or rejected with a recorded reason" invariant. The evidence holds. The fix has three concrete holes. I reproduced each one by calling the production `autobook.cli.main([...])` through the bundle's own `World` fixture, using the instance venv with `PYTHONPATH=$PDCA_TARGET/src`. The probe tests are in `probe/test_probe.py` in this sandbox.

## Findings

- NEEDS-HUMAN [impl] — **One file with an oversized amount crashes the whole call. Nothing is recorded and the other files are not admitted.** `src/autobook/pipeline/statement_source.py:80` accepts up to 30 integer digits. `_cents` (`:357-363`) returns them as an unbounded Python `int`. The amount then reaches `INSERT INTO proposals` at `src/autobook/staging.py:392-408`, and SQLite raises `OverflowError: Python int too large to convert to SQLite INTEGER`. `_propose` catches only `ConfigError`/`StoreError`/`_Refused`/`sqlite3.Error` (`src/autobook/cli.py:276-284`), and `main` catches only interrupts (`cli.py:558-561`). So the traceback escapes and the process exits 1, which is not a §4.3 code.
  - **Failing case:** `propose good.ofx huge.ofx`. Here `good.ofx` is a valid January statement, and `huge.ofx` is a Savings (`ids = "bank"`) statement with `TRNAMT -999999999999999999999.00` and no `LEDGERBAL`.
  - **Result:** `OverflowError` is raised and `SELECT checksum, status FROM statements` returns `[]`. The valid file is not admitted, and the bad file gets no `rejected` row and no reason.
  - **Rubric classes hit:** *Failure granularity* (a per-file problem halts the call) and *Admission* (a rejection without a recorded reason).
  - The patch's own comment at `statement_source.py:81-82` says "a per-file problem must not halt the call".
  - The same risk exists in `staged_sum` (`staging.py:291-298`): SQLite's `sum()` raises "integer overflow". That one is caught, but it gives exit 2 and the whole call fails anyway.
  - **Fix:** bound the cents to the signed 64-bit range in the parser or in `_content`, and reject outside it with a fixed reason.
  - D4's rollback did hold: the store was left untouched.

- NEEDS-HUMAN [impl] — **The parser silently rounds a sub-cent amount once it has more than 28 significant digits.** `src/autobook/pipeline/statement_source.py:358` computes `Decimal(text) * 100` in the default context, which has 28-digit precision, so the product is rounded before the `to_integral_value()` test at `:361`.
  - **Failing case:** a line with `TRNAMT -1.00000000000000000000000000001`.
  - **Result:** the file is **admitted** (exit 0) with `proposals.amount = -100`. It should be rejected with "amount not in whole cents".
  - This contradicts the module docstring ("the parser never rounds", `:11-12`), 0005 §4.6 rule 4, and the *Money* rubric (rounding that does not preserve the exact-sum property).
  - `tests/test_ofx.py:165-178` has no value longer than 28 digits, so the test passes while the bug is present.
  - **Fix:** test the exponent of the exact `Decimal` (`Decimal(text).as_tuple().exponent >= -2` once trailing zeros are normalised), or scale inside a `localcontext` with enough precision and the `Inexact` trap set. Add a 30-digit case to the parametrisation.

- NEEDS-HUMAN [human] — **A statement for days before its ledger account was opened is admitted, and once admitted it is skipped on its checksum for good.** `_open` (`src/autobook/pipeline/admission.py:434-444`) compares `account.open` only with the earliest *line* date. It never compares it with `DTSTART`, `DTEND` or the closing balance's date.
  - **Failing case 1:** `Assets:Late` is opened `2026-02-01` in the test ledger. A January 2026 statement for it with no lines and `LEDGERBAL 100.00` is admitted (exit 0, `status = admitted`, `period_start = 2026-01-01`).
  - **Failing case 2:** the same account with period `2026-01-15..2026-02-15` and one line on `02-10` is also admitted.
  - In both cases the closing balance is dated on days the ledger says the account did not exist. It then becomes the source's chain anchor (`_balance_check`, `admission.py:554-566`), and D1 blocks any later correct statement for those days.
  - The ch.5 text (`docs/design/architecture/05-building-block-view.md:331`) and 0005 §5 (`docs/design/proposals/draft/0005-beancount-ledger.md`, about line 746: "an account not yet opened in the ledger … is admitted once that is fixed") expect this to be rejected and judged again.
  - Tagged `[human]` because "open" is not defined for a statement as a whole. Someone has to decide whether the open date must cover the period start, the closing-balance date, or only the lines. The code change is small once that is decided.

## Attempted and could not refute

- **The red→green evidence is genuine.** `gate-logs/C4-verify.log` shows 160 of 165 failing in the red leg, through argparse's `invalid choice: 'propose'` and `AttributeError` on the stubs. These are test failures, not collection or setup errors: every Autobook import is inside a test body (`tests/test_admission.py:10-11`, `:181`). The 5 tests that pass in the red leg are the skeleton/IMPLEMENTED tests.
- **Criterion 6 goes through production code.** It patches the real `Store.admit` (`tests/test_admission.py:1103-1111`); it does not use a copy. The seam only raises `sqlite3.OperationalError`, but my overflow probe shows `Store.transaction` (`staging.py:238-243`) also rolls back on non-SQLite exceptions.
- **I found no bypass** in:
  - the copy and two-producer merging (`admission.py:230-236`);
  - hold idempotency on a second handover (`INSERT OR IGNORE`, `staging.py:424-429`);
  - D1 overlap and bank-ID checks (`admission.py:496-512`);
  - the anchor and gap arithmetic in `_balance_check` (`admission.py:532-577`).
- I did not file a lower-value point: `BALLIST`/`BAL` `VALUE` is read as money whatever `BALTYPE` says, so a percentage `BAL` rejects with "amount not in whole cents" (reproduced). ofxstatement does not write `BALLIST`, which puts it outside the 0005 §4.6 profile.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): ofx-parser-and-admission-core (#160)

**Untrusted inputs this diff touches:** OFX file contents (item 1: memo, name, FITID, and amounts and structure written by the converter), the producer string and original checksum (item 2, `--producer`, `--originals-from -`), and the FITID as a staging key (item 3). The config file and the ledger are trusted.

Reproducers are in `scratch/` (`probe_amounts.py`, `probe_admit.py`, `probe_shape.py`). They use only the patch's synthetic `ofx_builder` and a `CoaContract` built in code. Beancount is not installed on this host, so I could not run `autobook propose` end to end. I drove `admission.admit_statements` inside `Store.transaction()` directly, the same way `cli._admit` does (`src/autobook/cli.py:299-301`).

## Findings

- NEEDS-HUMAN [impl] — **High on the letter of the scale; low real-world impact.** `src/autobook/pipeline/statement_source.py:80` with `:358-363`. The amount comes from the OFX file (converter output). `_AMOUNT` accepts up to 30 integer digits and 30 fraction digits. `Decimal(text) * 100` then runs in the default 28-digit context, so the product is **rounded** before the whole-cents test, and an amount that is not in whole cents comes back `"ok"`. Confirmed:
  - `_cents("1.000000000000000000000000000001")` returns `(100, "ok")`;
  - `_cents("12345678901234567890123456.785")` returns `(1234567890123456789012345678, "ok")`, so the half cent is rounded away;
  - through admission, a statement with `TRNAMT` `1.000000000000000000000000000001` is **admitted** with its line staged at 100 cents.

  This breaks "the parser never rounds" (module docstring `:11-12`) and admits a statement over the "amount not in whole cents" reason, which is the threat model's High case "a statement is admitted although a reason … rejects it". Only a converter bug or a garbled file can produce such an amount, and the loss in the small case is 10⁻³⁰. Fix: decide whole cents from the digits, not from context arithmetic. For example, use `Decimal(text).as_tuple()` and its exponent, or a `localcontext` with `Inexact` trapped, and cap the digit count. The tests (`tests/test_ofx.py:171-174`, `tests/test_admission.py:362,365`) only cover short friendly fractions (`12.505`, `0.001`, `-10.005`). Add the two strings above as cases.

- NEEDS-HUMAN [impl] — **Low (loud, nothing persists), but it breaks *Each failure stops at its own level*.** `src/autobook/staging.py:392-408` with `src/autobook/cli.py:283`. A `TRNAMT` such as `99999999999999999999` parses as `9999999999999999999900` cents, which is above SQLite's 64-bit INTEGER. `Store.admit` then raises Python's `OverflowError` ("Python int too large to convert to SQLite INTEGER"). That is not a `sqlite3.Error`, so `_propose` does not catch it, and it escapes `main()` as an uncaught traceback with exit 1, which §4.3 does not define. Confirmed: in one call with a valid file 1 and this file 2, the transaction rolls back and `statements` holds 0 rows. File 1's valid admission is lost, and file 2 gets no recorded reason, although a bad statement should be rejected on its own (exit 7) while the others proceed (brief criterion 4, third bullet). The traceback carries no value, so this is not a privacy leak. Fix: reject an amount outside a sane bound (for example `|cents| < 2**63`, or a digit cap shared with the finding above) in the parser or in `_content`, as an ordinary statement-level rejection, and add a test.

- NEEDS-HUMAN [impl] — **High (a statement partly admitted, or "repaired" instead of rejected), when the converter misbehaves.** `src/autobook/pipeline/statement_source.py:226-227` (`_Node.child` returns the first match), `:431` (`BANKTRANLIST`), `:437` (`LEDGERBAL`), `:419` (account aggregate) and `:461-470` (`walk` stops at `STMTRS`). Elements the OFX profile allows once per statement or record are taken first-wins, and the rest are **silently ignored**. Records outside `BANKTRANLIST` are dropped. Confirmed with synthetic files, each **admitted**:
  - a second `<BANKTRANLIST>` holding one more `STMTTRN`: 1 line parsed, the other dropped;
  - a `STMTTRN` placed directly under `STMTRS`: dropped;
  - two `LEDGERBAL`: the first (`999.00`) is used and the real `100.00` is ignored;
  - a second `<TRNAMT>-99.00` in a record: ignored, and `-10.00` is staged.

  The threat model counts converter bugs as the main cause of harm (*Who or what causes harm*; item 1: "a misparse can change an amount"). AGENTS.md says a malformed statement is rejected, never repaired. On a source's first statement, where the balance check is `not_possible`/`no_predecessor`, nothing else catches the dropped line. Fix: treat a repeated singleton element (`BANKTRANLIST`, `LEDGERBAL`, `BANKACCTFROM`/`CCACCTFROM`, `CURDEF`, and per record `TRNAMT`, `DTPOSTED`, `FITID`, `NAME`, `MEMO`, `CURRENCY`), or a `STMTTRN` outside `BANKTRANLIST`, as "does not parse as OFX". Add one parser test per shape.

- NEEDS-HUMAN [impl] — **Low (resource use out of proportion to the input; only the driver can trigger it).** `src/autobook/pipeline/statement_source.py:263`. `_build` turns every tag match into a list before it walks them. `_MAX_DEPTH` (`:83`) stops deep nesting but not a long flat run of tags. Confirmed: a 28 MB body of `<A></A>` repeated took about 2.1 GB peak RSS and 4.3 s before it was refused "does not parse as OFX", roughly 77 times the input size. All files of a call are read into memory up front (`cli.py` `_handover`). The parse peaks come one file at a time and do not add up. Fix: iterate `_TAG.finditer` lazily with a one-match lookahead, and optionally cap the file size or tag count. No test covers this.

## Checked, no finding

- **What reaches standard error, `--json` and stored reasons.** Every reason is a fixed constant (`admission.py:55-83`, `statement_source.py:50-54`). `_detail` holds positions only. The usage errors (`cli.py` `_handover`, `_originals`) name positions, never a path, checksum or value. A FILE read error shows `strerror` only. `ConfigError` shows a key name only when it is a plain identifier (`config.py:226`). JSON is `ensure_ascii`. No memo, name, ACCTID, BANKID, amount or path reaches any of them.
- **Entity decoding and memo text.** Tags are split before entities are decoded (`statement_source.py:263-290`), so a memo with `&lt;STMTTRN&gt;` stays text and cannot add a record. Numeric references outside Unicode, and surrogates, are kept literally (`:254`).
- **Recursion.** `descendants` and `walk` are bounded by `_MAX_DEPTH`.
- **Only an admitted statement is skipped.** `admission.py:144-147` skips only `status == "admitted"`, and a rejected file is judged again. The original checksum only rejects (`:324-329`), never admits or skips.
- **Admitted whole or not at all.** One `INSERT` per row plus all lines inside the single `BEGIN IMMEDIATE` transaction (`staging.py:232-244`, `:353-413`). A rejection writes the `statements` row and holds only. Holds are recorded before any reason is chosen (`admission.py:202-203`), so they survive any rejection.
- **Staging keys.** On a `bank` source a FITID that collides with a synthesised `checksum:ordinal` key is caught by `staged_keys` (`BANK_ID_STAGED`) before the `INSERT`. Duplicates within a statement are rejected (`:488-493`).
- **Currency.** No currency is assumed. Every currency used, including line `CURRENCY` and balance currencies, must be in both the account's `open` currencies and the configured list (`admission.py:422-431`), and the configured list is regex-checked (`config.py:49`).
- **Money and float.** No float on any path. Amounts are `Decimal`, then `int`, then SQLite `INTEGER`, apart from the context rounding above.
- **Store privacy.** The directory is created 0700 and the file `O_EXCL` 0600. Another owner or any group/other bit is refused, and so is another schema version (`staging.py:166-219`). `secrets.randbits` feeds the ULID.
- **Boundary.** No `beancount`, `ofxstatement` or `gnucash` import in the new modules. No program is started.
- **Gates.** C4-ci, C4-verify (160 of 165 tests red without the fix, green with it) and C4-testenv-collect pass. T2 confirms the threat model was updated, and the admission bullet's "as built" text matches the code I read.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether `uncovered_day` belongs here or stays with #161 as planned — a February statement with a March 1 balance cutoff was admitted with that outcome, so this is a reachable change to the agreed split (`brief.md:101`, `src/autobook/pipeline/admission.py:571`).
- [ ] C5 Causal adequacy — Preserve correction and balance evidence on refusal, and reject gaps in each carried currency — a mid-character truncation erased a readable correction and balance, a second transaction list was silently dropped, and a missing USD month was admitted (`src/autobook/pipeline/statement_source.py:329`, `src/autobook/pipeline/statement_source.py:431`, `src/autobook/pipeline/admission.py:343`).
- [ ] T5 Judgment — Require exact cent conversion and a regression beyond the current short fractions — the parser accepted `1.00000000000000000000000000001` as 100 cents after Decimal context rounding, silently changing the input (`src/autobook/pipeline/statement_source.py:352`, `tests/test_ofx.py:165`).
- [ ] Validation — fitness-to-purpose — Confirm that the driver's first rollout can tolerate rejecting overlaps, older files and periodless sources without an in-call retry — synthetic tests exercise those policies but cannot establish their impact on real handovers (`docs/design/architecture/05-building-block-view.md:337`).
- [ ] **One file with an oversized amount crashes the whole call. Nothing is recorded and the other files are not admitted.** `src/autobook/pipeline/statement_source.py:80` accepts up to 30 integer digits. `_cents` (`:357-363`) returns them as an unbounded Python `int`. The amount then reaches `INSERT INTO proposals` at `src/autobook/staging.py:392-408`, and SQLite raises `OverflowError: Python int too large to convert to SQLite INTEGER`. `_propose` catches only `ConfigError`/`StoreError`/`_Refused`/`sqlite3.Error` (`src/autobook/cli.py:276-284`), and `main` catches only interrupts (`cli.py:558-561`). So the traceback escapes and the process exits 1, which is not a §4.3 code.
- [ ] **The parser silently rounds a sub-cent amount once it has more than 28 significant digits.** `src/autobook/pipeline/statement_source.py:358` computes `Decimal(text) * 100` in the default context, which has 28-digit precision, so the product is rounded before the `to_integral_value()` test at `:361`.
- [ ] **A statement for days before its ledger account was opened is admitted, and once admitted it is skipped on its checksum for good.** `_open` (`src/autobook/pipeline/admission.py:434-444`) compares `account.open` only with the earliest *line* date. It never compares it with `DTSTART`, `DTEND` or the closing balance's date.
- [ ] **High on the letter of the scale; low real-world impact.** `src/autobook/pipeline/statement_source.py:80` with `:358-363`. The amount comes from the OFX file (converter output). `_AMOUNT` accepts up to 30 integer digits and 30 fraction digits. `Decimal(text) * 100` then runs in the default 28-digit context, so the product is **rounded** before the whole-cents test, and an amount that is not in whole cents comes back `"ok"`. Confirmed:
- [ ] **Low (loud, nothing persists), but it breaks *Each failure stops at its own level*.** `src/autobook/staging.py:392-408` with `src/autobook/cli.py:283`. A `TRNAMT` such as `99999999999999999999` parses as `9999999999999999999900` cents, which is above SQLite's 64-bit INTEGER. `Store.admit` then raises Python's `OverflowError` ("Python int too large to convert to SQLite INTEGER"). That is not a `sqlite3.Error`, so `_propose` does not catch it, and it escapes `main()` as an uncaught traceback with exit 1, which §4.3 does not define. Confirmed: in one call with a valid file 1 and this file 2, the transaction rolls back and `statements` holds 0 rows. File 1's valid admission is lost, and file 2 gets no recorded reason, although a bad statement should be rejected on its own (exit 7) while the others proceed (brief criterion 4, third bullet). The traceback carries no value, so this is not a privacy leak. Fix: reject an amount outside a sane bound (for example `|cents| < 2**63`, or a digit cap shared with the finding above) in the parser or in `_content`, as an ordinary statement-level rejection, and add a test.
- [ ] **High (a statement partly admitted, or "repaired" instead of rejected), when the converter misbehaves.** `src/autobook/pipeline/statement_source.py:226-227` (`_Node.child` returns the first match), `:431` (`BANKTRANLIST`), `:437` (`LEDGERBAL`), `:419` (account aggregate) and `:461-470` (`walk` stops at `STMTRS`). Elements the OFX profile allows once per statement or record are taken first-wins, and the rest are **silently ignored**. Records outside `BANKTRANLIST` are dropped. Confirmed with synthetic files, each **admitted**:
- [ ] **Low (resource use out of proportion to the input; only the driver can trigger it).** `src/autobook/pipeline/statement_source.py:263`. `_build` turns every tag match into a list before it walks them. `_MAX_DEPTH` (`:83`) stops deep nesting but not a long flat run of tags. Confirmed: a 28 MB body of `<A></A>` repeated took about 2.1 GB peak RSS and 4.3 s before it was refused "does not parse as OFX", roughly 77 times the input size. All files of a call are read into memory up front (`cli.py` `_handover`). The parse peaks come one file at a time and do not add up. Fix: iterate `_TAG.finditer` lazily with a one-match lookahead, and optionally cap the file size or tag count. No test covers this.
- [x] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [x] **D1 is both in scope and out of scope.**
- [x] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [x] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [x] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [x] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [x] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [ ] size backstop — this slice is behaving oversized: patch is 179 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human chose iterate-do over the size backstop's iterate-plan: the size was already confirmed at Plan (brief.md:121). Fix these reproduced defects, each with a red→green regression test: 1. Exact cents: decide whole cents from the exact Decimal (exponent / localcontext with Inexact trapped), never the 28-digit default context; add 30+ digit cases (e.g. 1.000000000000000000000000000001, 12345678901234567890123456.785) — must reject "amount not in whole cents". 2. Bound amounts to signed 64-bit cents in the parser/_content and reject out-of-range as an ordinary per-file rejection (exit 7, reason recorded) so a valid peer file in the same call is still admitted; no uncaught OverflowError (also guard staged_sum). 3. Repeated singleton elements (second BANKTRANLIST, LEDGERBAL, account aggregate, CURDEF; per record TRNAMT/DTPOSTED/FITID/NAME/MEMO/CURRENCY) and STMTTRN outside BANKTRANLIST must refuse "does not parse as OFX", never first-wins; one parser test per shape. 4. Truncated/multi-statement scan must keep every intact record's correction markers and readable closing balances even when cut mid-character (statement_source.py:329). 5. Gap check per carried currency: a statement whose currency was carried by an earlier statement must see a missing month in that currency as "previous statement not admitted" (admission.py:343). 6. Parse lazily (no list of all tag matches) and/or cap file size/tag count so a flat junk file does not use ~77x its size in memory. Human decisions on the judgment items (derived from 0005 and the child briefs, confirmed by the human): 7. uncovered_day belongs to #161 (issue_161/brief.md:20; out of scope here per brief.md:102). This child must NOT admit with not_possible/uncovered_day: fail closed instead — reject a statement whose closing balance is dated after its period end with a fixed split-boundary reason (e.g. "closing balance after period end not supported yet"), rechecked on every handover; #161 lifts it. Add a rejection case for it. 8. "Account open" for a statement: reject ("ledger account not open") when any line date OR the closing balance's as-of date is before the account's open date (a balance assertion before open would fail to load at step 7). Days of the period before open with no lines are allowed. Tests: Jan statement, no lines, balance dated Jan, account opened Feb 1 -> rejected; period Jan 15..Feb 15, line Feb 10, balance Feb 15 -> admitted. 9. Fitness-to-purpose: the fail-closed rejections (overlap, earlier-than-admitted, periodless, no in-call retry) are accepted as interim until #161/#31; they are rechecked on every handover, so nothing is lost. No change needed.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
