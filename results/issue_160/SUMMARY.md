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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (652 of 657 failed), green with it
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

Review of #160, which adds `autobook propose` to parse OFX 1.0.2 and admit each statement whole into SQLite without writing the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The whole-or-nothing invariant, exact-cents and hold requirements, and fail-closed boundaries for #161/#31 give this slice testable acceptance criteria (`brief.md:19`, `brief.md:23`, `brief.md:73`, `brief.md:233`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing `src/` made all 345 parser cases fail, and the frozen run independently showed 652 failures out of 657 with no setup or collection errors (`tests/test_ofx.py:53`, `gate-logs/C4-verify.log:72244`). |
| C3 Change | PASS | The change stays within the approved first slice and size exception, with no ledger writes or new dependency. The affected-path prior-art check, including closed/unmerged work, was recorded and explicitly carried forward (`brief.md:119`, `brief.md:121`, `brief.md:231`, `brief.md:234`, `src/autobook/cli.py:319`). |
| C4 Verification (red→green) | PASS | The parser reran locally at 345 red → 345 green. The frozen logs show all 657 bundle tests green, all 1,398 selected CI tests passing, and 1,418 tests collected in the test image. Local dependency and Docker limits are host caveats, not patch failures (`gate-logs/C4-verify.log:21`, `gate-logs/C4-verify.log:72245`, `gate-logs/C4-ci.log:81`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep each readable card statement tied to its own issuer on refusal — two complete OFX bodies in one file with the same card ID and different issuers put the second card's correction hold on the first and miss the second card's balance-conflict hold (`src/autobook/pipeline/statement_source.py:1092`, `src/autobook/pipeline/statement_source.py:1129`, `src/autobook/pipeline/admission.py:292`). |
| T1 Structure | PASS | The standard-library builder and deferred imports keep the same synthetic tests collectible on both legs, and the ledger boundary scanner passed all 19 cases locally (`tests/fixtures/synthetic/ofx_builder.py:1`, `tests/test_ofx.py:21`, `tests/test_import_boundary.py:46`). |
| T2 Shape | PASS | The changed admission paths have a corresponding threat-model update, which the local path comparison and frozen scanner both confirmed (`.oss-scanner/threat_model.md:86`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | FAIL | The claimed proportional refusal cost does not hold on supported Python 3.12/3.13, where doubling distinct accounts and balances in one rejected statement takes nearly 4× as long because each identity rehashes the full balance tuple while the store's write transaction is held (`src/autobook/pipeline/statement_source.py:1137`, `src/autobook/cli.py:323`, `.oss-scanner/threat_model.md:146`, `noxfile.py:36`). |
| T4 Contribution | N/A | Contribution artifacts are absent by design at Check. The substantive PR-body and commit-message audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add regressions for independent card issuers in one refused file and for many distinct accounts and balances together on Python ≤3.13 — the current bank-only multi-statement case and separate memory cases miss both failure paths (`tests/test_ofx.py:887`, `tests/test_ofx.py:1629`, `tests/test_ofx.py:1695`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the interim refusal behavior is acceptable until #161/#31 — overlap, out-of-order and periodless files may require a later handover, and this slice does not retry them within the call (`brief.md:7`, `brief.md:19`, `brief.md:234`). |

Independent checks and caveats

- **Card holds.** With a synthetic CoA and real SQLite, I admitted January baselines for two issuers with the same card ID, then joined issuer A's clean OFX body to issuer B's body containing a correction and a conflicting January balance. The joined file was refused, but SQLite recorded only `cash_correction` with A's identity. B's body on its own recorded both `cash_correction` and `balance_conflict` with B's identity. This also reproduced with only one header. The refusal must stage no lines and preserve both holds for B (`docs/design/proposals/draft/0005-beancount-ledger.md:708`, `src/autobook/pipeline/statement_source.py:1126`).
- **Refusal cost.** For one synthetic statement with 1,000, 2,000, 4,000 and 8,000 distinct account aggregates and the same number of distinct closing balances, Python 3.12 median parse-to-refusal times were 0.064, 0.215, 0.779 and 2.976 seconds over three runs. The input grew from 185 KB to 1.47 MB. Python 3.13 showed the same growth as 3.12. Python 3.14 took 0.019, 0.038 and 0.076 seconds for the first three sizes, so the 3.14 gate does not expose this version-dependent cost (`src/autobook/pipeline/statement_source.py:414`, `src/autobook/pipeline/statement_source.py:1142`, `gate-logs/C4-ci.log:31`).
- **Boundary regressions and host limits.** The parser nesting suite passed locally. Through admission and SQLite with a synthetic CoA, the January/February/March case admitted January and rejected February for an intraday `AVAILBAL` and March for the resulting gap. The local offline nox run passed spelling and docs but lacked packages for the other sessions. Full host collection also lacked Beancount/scikit-learn and the Docker socket was inaccessible. The frozen runs exercised those dependencies, so I used their full output for the gate verdicts and excluded the local import failures from claims about the patch (`tests/test_ofx.py:823`, `tests/test_admission.py:2040`, `gate-logs/C4-ci.log:111`, `gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_160 (round 10: ofx-parser-and-admission-core)

**Verdict: I could not refute the fix.** I re-ran the proof, reverted each of this round's two fixes on a scratch copy, and swept the parser's depth handling with generated inputs. None of it produced a failing case. No finding needs a human decision or a rebuild.

## The evidence (red→green)

- **Re-ran green.** I ran `tests/test_ofx.py` and `tests/test_admission.py` against `$PDCA_TARGET` with the instance venv (`PYTHONPATH=src`): **652 passed**. This matches `gate-logs/C4-verify.log` (657 green, of which 652 failed on the red leg). The 5 tests that passed on the red leg are `tests/test_skeleton.py`, which is expected. The toolchain was available, so this verdict is not provisional.
- **C4's red leg alone doesn't prove this round's tests.** It reverts to the stubs, so it would pass even if this round's new tests were green without this round's change. I closed that gap with mutations on a scratch copy:
  - **Carry-forward 1 (intraday `DTASOF` on any stated balance).** I put back the LEDGERBAL-only check in `src/autobook/pipeline/admission.py:562-570`. Result: **8 tests red**, among them the `intraday-available-balance*` and `intraday-balance-list-entry*` rejection cases and both `test_a_balance_dated_during_the_day_does_not_bridge_a_gap_in_its_currency` cases (`tests/test_admission.py:2040`).
  - **Carry-forward 2 (a stray closing tag ending a dropped level early).** I made `close` end the innermost let-go level at any unmatched closing tag (`src/autobook/pipeline/statement_source.py:1048-1050`). Result: **17 tests red**. They include `test_a_correction_record_holding_a_nesting_is_read_to_its_own_closing_tag` at depth 34 and 45 (`tests/test_admission.py:1449`, `DEPTHS = (34, 45)` at `:1315`) and the matching parser tests in `tests/test_ofx.py`.
  - So both regression tests go through the production path (`cli.main(["propose", …])` and `read_statements`) and fail without their fix. Neither is a tautology.

## The fix — attempted refutations

- **Depth limit / hold scan** (`statement_source.py:865-946` `open`/`_let_go`, `:770-783` `_mark`, `:1032-1052` `close`). I generated about 60k variants of a held file (one correction record, plus a closing balance that conflicts with an admitted one).
  - What I inserted: wrappers of 26 kinds (FOO, records, balances, accounts, statements, `INVSTMTRS`, `CURRENCY`, sign-on path, mixes), opened and closed, opened only, or opened then a stray `</ZZZ>`.
  - Where I put them: 16 positions, including before the marker, inside `FITID`, inside or around `LEDGERBAL`, `BANKACCTFROM`, `BANKTRANLIST` and `CURDEF`, and before `SIGNONMSGSRSV1`.
  - Depths and strays: 30–49, 64 and 100, with 14 stray tails.
  - Each deep result was compared with a shallow one at the same position in the wrapper cycle. **No deep variant lost a marker, an identity or a closing balance that the shallow one yielded.** Every difference went the safe way (more holds).
- **Cost of re-reporting.** I tried to make `_count_marker` (`:785-794`), which copies an already-reported statement's account list on every marker, cost quadratic time (2k alternating accounts × 2k markers, 30–45 nested statements). I instrumented it: the re-report path never triggered. Time stayed linear (0.08 s for 0.7 MB).
- **Intraday rule edges** (`admission.py:557-570`, `statement_source.py:191-194`, `:1236-1239`).
  - `000000.000` reads as midnight, `000000.001` is intraday, `240000` is intraday, and a time-zone bracket is ignored. All of this matches 0005 §4.6 rule 9 (`docs/design/proposals/draft/0005-beancount-ledger.md:419-430`).
  - A `DTASOF` with a 4-digit fraction doesn't match the date pattern, so it becomes "no usable date" (`undated_balance`, admitted as `not_possible`, carrying nothing). That is 0005's own definition (`:683`), so it isn't a gap in this fix.
- **Profile elements hidden in an unknown aggregate.**
  - A correction marker, `TRNAMT`, `CURRENCY`, `BALAMT`, `DTEND`, `CURDEF`, `STMTTRN`, `LEDGERBAL` or `FI` inside `<FOO>…</FOO>` is refused as not OFX. Holds are still scanned where they apply.
  - A nested `<FOO><ACCTID>…</ACCTID></FOO>` inside `BANKACCTFROM` is admitted and ignored, and the direct `ACCTID` stays the identity. The `_PLACE` comment documents that choice (`statement_source.py:268-272`: names used elsewhere are not placed, and a value that is never read can't hide anything). I'm not filing it.
- **Store, transaction and CLI** (`staging.py:159-245`, `cli.py:288-342`).
  - The ledger load and every admission run inside one `BEGIN IMMEDIATE` and are rolled back on any `BaseException`.
  - The private-mode check, schema check and `--originals-from` (bytes only) match the brief. I found no path that commits per file.
- **Config identity matching** (`config.py` `Source.matches`, `_no_duplicates`). Two card sources whose issuers overlap (one keyed on org, one on fid) both match a statement, which is then rejected as ambiguous (fails closed). Values are compared exactly, unstripped, so a stray space fails closed too.
- **Gate scope.** `gate-logs/C4-ci.log:116` shows `nox -s gate` ran on 3.14 only. I parsed the new and changed modules with the 3.11 grammar (`ast.parse(feature_version=(3,11))`): all parse, and they use no post-3.11 standard-library API that I could find (`tomllib` and `datetime.UTC` are 3.11). CI's `test-matrix` remains the authority.

## The verdict — where the reviewer might have rationalized

- `check-gates.json` row C4-verify ("red without the fix (652 of 657 failed)") is accurate, but on its own it only shows the suite fails against the stubs. My mutations above back up the claim that this round's own tests fail without their fixes, so I don't consider it unwarranted.
- The two remaining docstring caveats are already disclosed (`statement_source.py:86-90`, `:924-925`: a scanned element let go of only when 38 scanned levels are nested). The sweep, which included 38+ levels of scanned wrappers, found no lost hold. I'm not filing them.

**Nothing found for a human to decide; no NEEDS-HUMAN items.**

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — #160 OFX parser and admission core

**Untrusted inputs this diff touches:** OFX file contents (threat model *Where untrusted input enters* item 1: memo, name, FITID, amounts, dates, balances, identity, header, markup), the bank-supplied or synthesised FITID (item 3), and the driver's `--producer` strings and `--originals-from -` records (item 2). They reach `statement_source.read_statements`, `admission.admit_statements`, the private staging store and `propose`'s stdout and stderr. No model adapter, review file, ledger writer or paperless path is touched.

**Verdict: no finding at or above Low on the threat model's scale.** The OFX inputs held up against everything I tried. What I checked, and how:

- **Parser crash or hang from a statement file** (`src/autobook/pipeline/statement_source.py:1416-1444`). `main` has no catch-all handler (`src/autobook/cli.py:583-591`), so an exception the parser does not expect would print a traceback. I mutation-fuzzed a synthetic two-line bank statement 60,000 times, inserting markup, comments, entities, `\xff`, NUL bytes, `CORRECTFITID`, oversized `TRNAMT` and impossible dates, and running `read_statements` and then `scan`. Every input either parsed or raised `Refused`: no other exception. I also timed hostile shapes of 0.5–2.7 MB: 200k nested unknown tags, 200k distinct nested names, closing-tag spam, 20k statements, unterminated comments, entity floods, bare `<`, stray closing tags. Each took ≤0.7 s, which is linear in the input. No crash or hang, and nothing out of proportion to the input.
- **Money** (`statement_source.py:1242-1264`). Amounts become `Decimal` from a regex-bounded string (`_AMOUNT`, `:195`), are scaled in a context wide enough for every digit with `Inexact`/`Rounded` trapped, and are range-checked to int64. No float anywhere. `staged_sum` adds the amounts in Python rather than with SQLite `sum()` (`src/autobook/staging.py:290-305`), so a sum past int64 cannot end the call. `,` or `- ` in an amount is `invalid` and rejects the file (`admission.py:483-489`). It is not repaired.
- **Partial admission or a line dropped silently.** An unclosed `STMTTRN` or `LEDGERBAL` makes the file `does not parse as OFX`, so the `record.closed` filter at `statement_source.py:1335` never drops a line from a statement that is admitted. I confirmed this by probe. `store.admit` writes the row and every line inside the caller's single `BEGIN IMMEDIATE` (`cli.py:323-325`, `staging.py:233-245`). Any exception rolls the whole call back.
- **Double staging.** The same statement re-exported with different bytes (so a new checksum) shares covered days and is rejected as an overlap (`admission.py:616-619`). The same lines moved under a later period are rejected as `LINE_BEFORE_PERIOD` (`:589`). A FITID crafted as `<sha256>:<n>` to collide with a synthesised key is caught by `staged_keys` before the plain `INSERT` (`admission.py:620-624`, `staging.py:278-288`). The result is one file's rejection, not an `IntegrityError` that ends the call.
- **Wrong source attribution.** Identity matching is exact equality on every configured field (`src/autobook/config.py:86-100`). A card statement with no issuer is rejected (`admission.py:413-414`). More than one match is rejected (`:418-419`). A lower-case `CURDEF` (`eur`) parses but fails the `open` currency check (`admission.py:519-522`), so it fails closed.
- **Memo text and other statement values in logs or reports.** stderr gets only the position, a fixed reason and a positions-only detail (`cli.py:326-331`, `admission.py:249-253`). The `--json` report carries position, SHA-256, status and the fixed reason (`cli.py:345-351`). Usage errors name positions, never values (`cli.py:216-285`). An I/O error shows `strerror`, never the path (`cli.py:294`, `staging.py:176-179`). Memo and name go only to the private store. The store directory must be 0700 and the file 0600, owned by the user (`staging.py:159-196`). That matches the threat model's "Staging … holds the statement's own lines, raw memo and name included".
- **Original checksum and producer string.** The checksum is compared for equality only and can only reject (`admission.py:358-363`). An already-admitted file is skipped first, on its own SHA-256 (`:152-155`). Copies of one file with different producers or originals are rejected (`:240-246`). A producer that is not UTF-8 is a usage error named by its position (`cli.py:229-230`).
- **Hold scan.** It runs before every rejection reason, refused files included (`admission.py:212-213`). It reads staging a bounded number of times per file (`:277-310`).

Notes. Neither is a finding; no action is needed in this diff:

- Memo and name are stored verbatim, including raw or entity-decoded newlines and bidi controls such as `&#10;` and `&#x202E;` (probe: memo `x\n2026-01-05 a AB-01ARZ3NDEKTSV4RRFFQ69G5FAV` is staged as written). This is by design: the memo must arrive unmodified. It is the review-file slice's job (threat model item 5): when the review file is built, its parser must not take row structure from memo text. Nothing in this diff renders memo text.
- A line whose counterparty is given in a `<PAYEE><NAME>` aggregate rather than a `NAME` leaf is staged with `name = ""` (probe: `payee` case). This only reduces classification input. No amount, date or account changes, so it is not security-relevant. Raise it with the reviewer if payee-only banks matter.
- The tests check the fixed reason on stderr (`tests/test_admission.py:1041`) but have no "sentinel memo or account ID never appears on stdout or stderr" assertion. The code makes a leak structurally impossible today, so this is not a finding. Such a test would guard against a future regression.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Keep each readable card statement tied to its own issuer on refusal — two complete OFX bodies in one file with the same card ID and different issuers put the second card's correction hold on the first and miss the second card's balance-conflict hold (`src/autobook/pipeline/statement_source.py:1092`, `src/autobook/pipeline/statement_source.py:1129`, `src/autobook/pipeline/admission.py:292`).
- [x] T5 Judgment — Add regressions for independent card issuers in one refused file and for many distinct accounts and balances together on Python ≤3.13 — the current bank-only multi-statement case and separate memory cases miss both failure paths (`tests/test_ofx.py:887`, `tests/test_ofx.py:1629`, `tests/test_ofx.py:1695`).
- [x] Validation — fitness-to-purpose — Confirm the interim refusal behavior is acceptable until #161/#31 — overlap, out-of-order and periodless files may require a later handover, and this slice does not retry them within the call (`brief.md:7`, `brief.md:19`, `brief.md:234`).
- [x] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [x] **D1 is both in scope and out of scope.**
- [x] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [x] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [x] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [x] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [x] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [x] size backstop — this slice is behaving oversized: patch is 390 KB (threshold 100 KB); 9 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- T3 (reviewer, #160): refusal cost grows superlinearly on Python 3.12/3.13 with thousands of distinct accounts/balances in one statement (~3 s at 8,000, 1.5 MB; 3.14 linear) while the store write lock is held — consider capping aggregates or fixing the balance-tuple rehash; add a ≤3.13 regression.
