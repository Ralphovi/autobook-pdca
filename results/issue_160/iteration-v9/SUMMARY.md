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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (586 of 591 failed), green with it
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

Review #160, which adds `autobook propose` to ingest OFX 1.0.2 statements, record rejections and holds, and stage whole accepted statements without writing the ledger.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Whole-statement admission, the driver handover and the interim fail-closed rules are testable without pulling #161, #31 or #38 into this slice (brief.md:19, brief.md:23, brief.md:73). |
| C2 Reproduction (red pre-fix) | PASS | With the same tests and only pre-fix production code on the import path, 586 failed and 5 passed. The frozen run confirms zero setup or collection errors (tests/test_admission.py:207, gate-logs/C4-verify.log:63764). |
| C3 Change | PASS | The patch confines writes to staging and keeps the accepted split. The path-based check for merged and closed-unmerged prior art was already confirmed at sign-off (src/autobook/cli.py:323, brief.md:119, brief.md:224). |
| C4 Verification (red→green) | PASS | Independently reproduced 586 failures before and 591 passes after the fix with real Beancount. Frozen logs confirm the full CI gate and 1,352 container collections (gate-logs/C4-verify.log:63765, gate-logs/C4-ci.log:111, gate-logs/C4-testenv-collect.log:41). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reject an intraday `DTASOF` on an available balance before it can count as whole-day coverage. `propose` admitted it with exit 0 and used it to bridge a USD gap that otherwise rejected March (src/autobook/pipeline/admission.py:433, src/autobook/pipeline/admission.py:551, docs/design/proposals/draft/0005-beancount-ledger.md:426). |
| T1 Structure | PASS | Admission uses the ledger reader rather than opening a second path into ledger internals. The rollback test checks that a failure after the first write leaves no partial staging (AGENTS.md:102, src/autobook/cli.py:323, tests/test_admission.py:2410). |
| T2 Shape | PASS | The threat model now distinguishes implemented staging and hold behavior from deferred writer features. The touch check agrees with the changed paths (\`.oss-scanner/threat_model.md:50\`, \`.oss-scanner/threat_model.md:86\`, gate-logs/T2-threat-model.log:10). |
| T3 Runtime | PASS | Local regression runs passed the bounded staging-read check and the malformed-input memory checks. The rejected-file scan does not reread admitted history for each embedded statement in the tested case (tests/test_admission.py:1393, tests/test_ofx.py:1587). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The gate runs its substantive audit at publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | PASS | The carried-forward cross-kind depth matrix checks both hold types against the right source and prior checksum, and checks that no lines stage. The targeted replay passed (tests/test_admission.py:1284, tests/test_admission.py:1363). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm this intake-only slice is usable with the agreed deferrals — operators must retain and resubmit overlap, out-of-order and periodless files until #161/#31 land, and `propose` never writes the ledger (brief.md:17, brief.md:19, brief.md:224, tests/test_admission.py:2551). |

**Independent evidence.** I replayed the tests against the target's committed baseline through a scratch import path and then against the supplied patched tree without modifying it. Ruff formatting and lint, targeted mypy, typos, docs checks, the licence checker on locally installed runtime metadata, and the licence unit tests passed. The wider local replay could not bind Paperless test sockets, local full typing lacked Fava, and the Docker socket was unavailable. The frozen CI and container logs supply that evidence. The target has one snapshot commit and no remote, so it cannot independently repeat the already confirmed prior-art search.

**C5 observation.** A synthetic file using a noon `AVAILBAL.DTASOF` returned exit 0 and staged two lines and two proposals. The same time on `LEDGERBAL.DTASOF` returned exit 7 and staged nothing. In a separate three-file run, February consisted of a EUR statement with a noon USD available balance. March's USD statement changed from `previous statement not admitted` to admitted because February was recorded as carrying USD.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_160, round 9 (cross-kind nesting past the depth limit)

**Scope of this attack.** I targeted the round-9 carry-forward: holds must survive the nesting limit, whatever kind of element does the wrapping. I attacked the parser directly (`read_statements` → `Refused.scanned`) against `$PDCA_TARGET`. I did not rely on build-notes.

**What I ran.**
- **Wrappers around each element (≈9,000 cases).** I wrapped the marked record, the closing balance, the statement, the account, the transaction list, `OFX` and the message set in random mixes of 1–5 kinds out of 23. I tried depths 39, 40, 41, 45, 60, 77, 120 and 200, with closing tags that were proper, missing, or mismatched (`</XWRAP>`). I compared each against the same nesting at 30.
- **Junk nesting inserted elsewhere (3,000 cases).** I inserted junk nestings at every tag boundary of the file.
- **Crash fuzz (40,000 tag-soup files).** I looked for uncaught exceptions.
- **Cost (2 MB hostile files).** I measured time and memory.

**Results.**
- With wrappers around the element, no marker and no closing balance was ever lost. With statements among the wrappers, only the identity the marker is attributed to moves.
- The tag-soup fuzz found no uncaught exception.
- On 2 MB hostile files, peak memory stayed at 1.0–2.1× the file size and the time at about 1 s.
- The gate logs agree: C4-ci 1332 passed, 1 skipped (gnucash, unrelated); C4-verify red 586/591, green 591.

One real hole remains:

- NEEDS-HUMAN [impl] — **A correction record dropped at the depth limit is ended early by any later stray closing tag, so its correction marker is lost.** This breaks the module's own claim (`src/autobook/pipeline/statement_source.py:54-62`, "wrappers of any depth and of any kind … hide no record").
  - **Mechanism.** `_let_go` drops the record first, because a record is an "idle" level (`statement_source.py:886`, `:914-916`). It marks the record's parent `opaque`, since `STMTTRN` is in `_AGGREGATES` (`:924`). `close` then ends that hidden level at the next closing tag of **any** name (`:946-951`; this is the designed rule at `:76-78`). Any `CORRECTACTION`/`CORRECTFITID`/`REVERSALFITID` after that point is read in `BANKTRANLIST` with `record = None`, and `_mark` drops it (`:754-761`).
  - **Concrete failing case.** Take the second record of the test's own `HELD`/`jan(...)` file. Insert this immediately before `<CORRECTACTION>DELETE`:
    - `"<BANKACCTFROM>"*34 + "</BANKACCTFROM>"*34 + "</FOO>"`
    - `LEDGERBAL` or `STMTRS` instead of `BANKACCTFROM` behaves the same, and `</NAME>` works as the stray tag too.
  - **Results by depth.**
    - Depth 30 and 33: a Scanned with `markers=True`.
    - **Depth 34: `markers=False` on every Scanned.**
    - Depth 35 and 45: `True` again. More levels are hidden there, so one stray tag no longer ends the record.
  - The same happens with no explicit stray tag: insert the nesting right after `<FITID>` of the marked record, with wrappers `CCSTMTRS/INVSTMTRS/STMTRS/BANKACCTFROM` ×45. The leftover `A-9</FITID>` ends the dropped record.
  - The file is refused `NOT_OFX`, so `admission.py:212-213` passes the scan to `_scan`. That records `cash_correction` only `if item.markers` (`admission.py:293-294`), so **no hold is recorded**. The record is intact by the module's own definition: its own tags are read and nothing of the profile is left open in it. The 30-deep file does raise the hold.
  - **Why the tests miss it.** Both depth matrices use a single `DEEP = 45` and never put a stray closing tag after the nesting inside the record (`tests/test_ofx.py:562`, `:631-718`; `tests/test_admission.py:1284-1373`). At 45, extra hidden levels hide the bug.
  - **Possible fixes** (for the builder to choose):
    - a dropped `STMTTRN` ends only at `</STMTTRN>` (or at the end of the statement);
    - or, fail-closed, a correction marker read outside any record in a file already `broken` counts as `loose`/for `found`.
  - **Regression tests to add:** depths 34 and 45, each with `</FOO>` and with the `<FITID>` placement, asserting the `cash_correction` hold through `propose`.
  - I proved this at parser level only. Beancount is missing from my sandbox, so `propose` end to end could not run. The admission path from `Refused.scanned` to `_scan` is deterministic, so the missing tool does not make the result uncertain.

- Not a refutation, no action proposed: in a file that nests **statements inside statements** among the wrappers, crossing the limit can change *which* identity a `cash_correction` hold is attributed to, without losing it.
  - Example: `BANKTRANLIST` wrapped in `CCSTMTRS/BAL/LEDGERBAL/BANKACCTFROM` ×60 moves the marker from `identity=None` to a card identity with no `ACCTID`.
  - `statement_source.py:85-89` documents this ("only where all the elements open below … 38 of them … are such elements"). No hold is cleared or consumed in this child (0005 §11 `correction_holds`: "no clearing path in v1"), and the file is a multi-statement refusal either way.
  - I mention it only so the human knows the test's own "same as shallower" invariant (`tests/test_admission.py:1373`) does not hold in general.

- I tried and failed to break these, so I raise no finding on them:
  - a conflicting closing balance or an account lost behind wrappers of any kind or mix;
  - an uncaught exception on random markup;
  - memory or time growing worse than linear;
  - the earlier fixes for unclosed NAME/MEMO text, the declared encoding and the scan's staging-read count. I did not re-break these, though the fuzz did not target them.
  - Three of the five "losses" the insertion fuzz reported were artifacts of the wrapper cycle: they reproduce at depths 29 and 31 too, below the limit. The fourth was a pure attribution shift (no marker lost), so I discarded those four. The fifth is the finding above.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: ofx-parser-and-admission-core (#160)

**Attacker-reachable inputs this diff touches:** the OFX file's contents (threat model *Where untrusted input enters* item 1: `NAME`/`MEMO` counterparty text, and amounts, dates, FITIDs and identity fields that a converter can misparse), the FITID (item 3), and the driver-stated producer string and original checksum (item 2). The config and the ledger are trusted. The paperless, model-adapter, review-file and ledger-writer surfaces are not touched.

## Findings

None. Every changed line on an attacker-reachable path rejects whole, fails closed, or stores the input privately as the design says. I found nothing to rate on the threat model's scale.

## What I checked

- **Money (no float, exact cents).** `src/autobook/pipeline/statement_source.py:1140-1162`: `_cents` accepts only `[0-9]` digits with no exponent (`:189`). It builds `Decimal` from the string, scales it in a context that traps `Inexact`/`Rounded`, and returns `fraction`/`range`/`invalid` states instead of rounding. Admission rejects each of those states whole (`admission.py:477-497`). The balance check (`admission.py:683-686`) and `staged_sum` (`staging.py:290-305`) use integer arithmetic and sum in Python, so an int64 sum cannot overflow. I found no float anywhere on the path.
- **Whole-or-nothing admission.** `admission.py:211-224`: any `_Reject` records the reason and stages nothing. `Store.admit` (`staging.py:360-420`) is the only write that stages lines, and it runs inside the single `BEGIN IMMEDIATE` transaction (`staging.py:232-245`, `cli.py` `_admit`). An exception or Ctrl-C rolls the whole call back. A parsed record is dropped (`statement_source.py:1233`, `if record.closed`) only when the parse is `broken`: every `finish(closed=False)` path calls `error()` first (`:806`, `:964`). So no line can silently drop out of a statement that is otherwise admitted.
- **Misplaced or nested structure (records, amounts, FITIDs, balances, statements).** `_PLACE`/`_ONCE` (`statement_source.py:199-292`) refuse a repeated or misplaced reader-read element, a non-uppercase tag and an aggregate written as a leaf, so a nested `BANKTRANLIST` or a wrapped `STMTTRN`/`TRNAMT` cannot hide data from the reader.
- **Memo text forging structure.** Markup is matched on the raw body before entities are decoded (`:171-175`, `_decode` at `:494-502`). So `&lt;CORRECTACTION&gt;` in a memo stays text and cannot open an element, close a record or create a hold. `_decode` never produces U+0000 or a lone surrogate (`:295-296`, `:500`), and the body is decoded strictly or with `replace` (`:1070-1074`). So no memo value can make the SQLite bind raise a non-`sqlite3.Error` crash.
- **Resource exhaustion and crashes from a statement file.** I ran a synthetic bench (scratch script in cwd, `python3 -I`) against the target parser:
  - 200k-deep `<A>` and `<STMTRS>` nesting;
  - 50k sequential and nested statements and accounts;
  - 200k comments, unclosed comments, bare `<`, malformed tags and stray closing tags;
  - markers past the depth limit;
  - 200k entities;
  - 200k records.

  Every run is linear, at 0.0–1.7 s for 0.6–9.2 MB. The depth cap (`_MAX_DEPTH`, `:196`) bounds the stack, the `_MARKUP` regex has no backtracking blow-up, and `_scan` reads staging a bounded number of times per file (`admission.py:277-310`). Date and amount conversions catch their `ValueError`/`InvalidOperation` (`:1128-1131`, `:1155`).
- **FITID dedup and line keys.** On a source with `ids = "bank"`:
  - a missing or duplicate FITID rejects the whole statement (`admission.py:588-593`);
  - any key already staged rejects it, bank ID or `checksum:ordinal` alike, so the key namespaces cannot collide into an IntegrityError that would abort the whole call (`:596-619`).

  An overlapping covered day rejects too (D1).
- **Producer and original checksum.** The original checksum is validated to printable ASCII (`cli.py` `_CHECKSUM`), compared only for equality, and used only to reject (`admission.py:358-363`), as threat model item 2 requires. A non-UTF-8 producer string is a usage error that names its position, never its value.
- **Privacy.** Every rejection reason is a fixed constant (`admission.py:60-91`, `statement_source.py:120-125`). The `--json` report and stderr carry only position, checksum, status and reason. `ConfigError`/`StoreError` messages quote no values (`config.py:223-227`, `staging.py:176-196`). The raw memo, name and identity go only to staging, which the threat model allows (*From paperless, staging keeps only…* / *Staging is private*). The fixtures are synthetic: the bank IDs are `111000`-style, the issuer is `EXAMPLE CARD`, and the grep found no IBAN or BIC pattern in the new test files or the builder.
- **Staging privacy.** `open_store` creates the directory `0700` and the file `0600` with `O_EXCL`, and refuses a store whose mode has group/other bits or that another user owns (`staging.py:165-196`). `_check_private` follows symlinks and is check-then-use. That only matters to code already running as the user, which the threat model puts out of scope.
- **Boundary.** The new modules import neither `beancount`, `ofxstatement` nor `gnucash`. The ledger is reached only through `reader.read` and the `coa` contract. No subprocess is started.
- **Tests on the attacker-reachable cases.** `tests/test_ofx.py` and `tests/test_admission.py` exercise the hostile cases through `propose`:
  - malformed and closing-slash tags;
  - nesting past the depth limit;
  - declared charsets;
  - non-ASCII digits;
  - a mid-file invalid byte;
  - an unescaped marker in memo text;
  - colliding key namespaces.

  The C4-verify log shows 586 of 591 tests red before the fix and green after it. Not just the friendly path is covered.

## Notes (not findings)

- A converter that fails to escape `<` in a counterparty memo lets that counterparty's text (for example the synthetic `<MEMO>x <CORRECTACTION y>`) put a `cash_correction` hold on the source, and v1 has no path to clear it. The human already ruled that a malformed marker counts for the hold scan (brief, round 6 item 2). Escaping is the converter's duty under profile §4.6, and hold clearing is deferred under D3. I am not raising it again.
- The writer lock is not built yet (deferred to #38 under D4). Until it lands, a single SQLite `BEGIN IMMEDIATE` stands in for it, and `propose` writes only to staging. AGENTS.md records this as settled.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Reject an intraday `DTASOF` on an available balance before it can count as whole-day coverage. `propose` admitted it with exit 0 and used it to bridge a USD gap that otherwise rejected March (src/autobook/pipeline/admission.py:433, src/autobook/pipeline/admission.py:551, docs/design/proposals/draft/0005-beancount-ledger.md:426).
- [x] Validation — fitness-to-purpose — Confirm this intake-only slice is usable with the agreed deferrals — operators must retain and resubmit overlap, out-of-order and periodless files until #161/#31 land, and `propose` never writes the ledger (brief.md:17, brief.md:19, brief.md:224, tests/test_admission.py:2551).
- [ ] **A correction record dropped at the depth limit is ended early by any later stray closing tag, so its correction marker is lost.** This breaks the module's own claim (`src/autobook/pipeline/statement_source.py:54-62`, "wrappers of any depth and of any kind … hide no record").
- [x] **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.
- [x] **D1 is both in scope and out of scope.**
- [x] **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
- [x] **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
- [x] **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.
- [x] **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.
- [x] **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.
- [x] size backstop — this slice is behaving oversized: patch is 370 KB (threshold 100 KB); 8 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Human chose iterate-do (round 10): rebuild this slice, do not re-split; the size backstop does not apply (production src/ diff ~141 KB, under the human's 150 KB production-code threshold; tests and docs don't count). Fix these two attempt-9 findings, each with a red->green regression test through `propose`: 1. Intraday DTASOF on any stated balance (C5): the intraday check in `_period` (admission.py:551-558) only checks `LEDGERBAL.DTASOF`, but `_dated_currencies`/`_carried` (admission.py:426-442) count every dated balance (incl. `AVAILBAL`) as carrying its currency for coverage. Apply the intraday rule to every stated balance whose date counts (or exclude an intraday-dated balance from carried currencies) so it can never count as whole-day coverage, per 0005 §5 (:426). Tests: (a) a statement with a noon `AVAILBAL.DTASOF` -> exit 7 "intraday cutoff not supported", nothing staged (same as for LEDGERBAL); (b) the reviewer's three-file case: Feb EUR statement with a noon USD AVAILBAL must not bridge the USD gap, so March USD still rejects "previous statement not admitted". 2. Dropped record ended early by a stray closing tag at the depth limit (adversary): a `STMTTRN` let go at the depth limit marks its parent opaque, and `close` ends that hidden level at the next closing tag of any name (statement_source.py:886, :914-916, :924, :946-951), so later CORRECTACTION/CORRECTFITID/REVERSALFITID are read with `record = None` and dropped (:754-761) -> no `cash_correction` hold. Fix so a dropped record ends only at `</STMTTRN>` (or end of statement), or fail-closed: a correction marker read outside any record in a `broken` file still counts for the hold scan. Keep the depth bound. Make the docstring claim (statement_source.py:54-62) true. Tests: the depth matrix must not use only DEEP=45; add depths 34 and 45, each with `"<BANKACCTFROM>"*N + "</BANKACCTFROM>"*N + "</FOO>"` inserted before `<CORRECTACTION>` and with the nesting inserted right after `<FITID>` of the marked record -> exit 7, `cash_correction` hold recorded. Previously decided and unchanged: C3 prior-art confirmation; Validation / fitness-to-purpose (interim fail-closed rejections, no in-call retry, accepted until #161/#31); the Plan-advisory items answered by the brief revision (brief.md:121); the slice size. Keep the attempt-7 and attempt-8 fixes (unclosed NAME/MEMO text, declared encoding, hold-scan cost, cross-kind depth holds).
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
