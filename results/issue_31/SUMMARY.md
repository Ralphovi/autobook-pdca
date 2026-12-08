# Result — issue 31 / staging-dedup-and-overlap

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: This is missing functionality, left fail-closed by #30 (decision D1, taken at Plan with the human on 2026-12-06), now built as its split children #160 and #161. After them, admission **rejects** two things:
  - every statement that shares a covered day with an admitted statement of its source ("overlaps an admitted statement");
  - every line whose bank-supplied ID is already staged ("bank ID already staged").
  The staging store holds only the four tables #30 writes, at schema version 1 (`PRAGMA user_version = 1`, `src/autobook/staging.py`). A re-export of a statement already admitted (a new checksum, the same lines) can never be admitted, and neither can a statement that overlaps the previous one by a few days, as most bank exports do.

  Proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`) specifies what is missing:
  - §5 *Dedup* (`:739-761`): bank-supplied IDs reuse the staged proposal when date, amount and currency agree, a different memo is recorded and is not a conflict, and a differing fact rejects with "conflicting line for a known bank ID". Synthesised IDs take `(checksum, ordinal)`, and the count-aware overlap rule on `(post_date, amount, currency, name, raw_memo)` decides repeats.
  - The both-ways overlap rule on covered days (`:486-503`, `:679-689`) and *Overlap is judged per currency* (`:763-776`): a carried currency is matched both ways, and an observed-only currency fails closed.
  - The memo-format reason of §4.6 rule 7 (`:389-400`).
  - *Membership* (`:795-799`): a reused line belongs to every statement it appears in (`statement_lines`).
  - The balance check counts each overlapped line once, "as the overlap rule matched it" (`:516-520`).
  - The full §11 schema (`:2287-2445`).
  - `out_of_scope` excluded from the queue and the metrics (issue body; 0005 §8).
- Success criterion: A new module `tests/test_staging.py` passes with the patch applied and fails with the production change reverted. It uses the synthetic OFX builder, ledger and `config.toml` fixtures that #30 added under `tests/fixtures/synthetic/` and `tmp_path`, drives admission through `autobook.cli.main(["propose", …])`, and inspects the store with `sqlite3`. It asserts:
  1. **The issue's own two cases.**
     - **Same statement twice.** A second export of an admitted statement has a different checksum (another `DTSERVER`) and the same lines. It is admitted, and staging still holds **one** `proposals` row set: no new `proposals` row, every line of both statements in `statement_lines`, pointing at the one proposal.
     - **One changed line.** An overlapping statement with one line changed in the overlap (amount, date, name or memo) is **rejected** with exactly "overlap with an admitted statement is incomplete" (0005 `:498-503`), stages nothing and exits 7.
  2. **The match is count-aware, both ways, and per currency (synthesised IDs).**
     - Two identical lines on one overlapped day match two staged rows, and three do not. A missing line or an extra line in the overlap rejects.
     - The same number in another currency is a different line.
     - Separate EUR and GBP statements for one month, each carrying its own currency, are both admitted.
     - A line in a currency the incoming statement only **observes** (via a line `CURRENCY` override, not `CURDEF` or a dated balance) must be contained in a covering statement that carries that currency. Where both statements only observe it, any such line rejects the incoming statement. Both arrival orders are tested.
  3. **Bank-supplied IDs.**
     - A later statement repeating a staged bank ID, with the same date, amount and currency, reuses the proposal (no new row; membership recorded), and a different memo is stored but is no conflict.
     - A differing date, amount or currency rejects the whole statement ("conflicting line for a known bank ID").
     - #30's "bank ID already staged" reason is gone.
  4. **Memo format.** Two statements overlap, and their lines match on `(post_date, amount, currency)` but not on `name` and `raw_memo`. Their producer strings carry memo-format versions N ≠ M. The newer statement is rejected with "memo format changed from N to M". Without a producer string the same pair is rejected as an ordinary unresolved overlap ("overlap with an admitted statement is incomplete"). **Original checksum first** (0005 `:396`, `:425-429`): the same pair, where the newer file also comes with the original checksum already recorded for the admitted statement (same source and `CURDEF`), is rejected "already admitted from the same original statement" — #160's reason — and not "memo format changed".
  5. **Balance check with overlap.** A statement overlapping its predecessor by some days, its lines matching both ways, is admitted with `balance_check = passed`. The interval's sum counts each overlapped line once. The same pair with one overlapped line dropped from the newer file is rejected: the overlap rule, not the sum, catches it.
  6. **Schema.**
     - A fresh store is created at schema version 2 at #160's location (D5 of #30: `$XDG_DATA_HOME/autobook/staging.sqlite3`, unchanged here) with every §11 table and column: `statements`, `proposals` (with `proposal_id`, `disposition`, `queue_reason`, `proposed_splits`, `approved_splits`, `matched_entry`, `match_source`, `revision`, `released_entry`, `status` with `skipped` and `unverified`, `applied_entry`, `applied_hash`, `batch`), `correction_holds` (§11's minimal shape), `clearing_accounts`, `transfers_pending`, `statement_lines`, `reviews`, `operations` and `preimages`.
     - `proposals` has the primary key `(source_account, line_key)` (0005 §11, `:2355`), checked with `PRAGMA table_info`/`index_list`: a second insert of the same pair fails at the storage level, so "each line staged once" does not rest on code alone.
     - A version-1 store that #30 wrote, holding admitted statements, is upgraded in place to version 2 with every row kept. An unknown version is refused (exit 2).
     - `autobook.staging.pending_queue(store)` (the pending review queue) never returns a row whose `disposition` is `out_of_scope`, and `autobook.staging.status_counts(store)` (per-status counts of `proposals`) excludes such rows. Nothing in this patch writes `out_of_scope` (classification is out of scope), so the test seeds such a row by a direct SQL `INSERT` into `proposals` beside ordinary pending rows. The coverage and drift metrics 0005 §8 (`:140`) also excludes them from do not exist yet; ch.5 *Staging store* records the exclusion as binding on whichever bundle builds them.
  7. Every test of #30 (`tests/test_ofx.py`, `tests/test_admission.py` from #160, `tests/test_balance_chain.py` from #161) still passes, except tests that asserted D1's two fail-closed reasons — #160's parametrised D1 cases and #161's in-call retry case (criterion 2 there), whose file A is rejected "overlaps an admitted statement" under D1. Those are rewritten to the real rule in this patch, and the PR body lists each one.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: In `src/autobook/pipeline/admission.py`, replace #30's two fail-closed reasons with §5's dedup, both-ways overlap, per-currency, memo-format and membership rules (criteria 1–5). Make the balance chain count each overlapped line once.
  - **Store.** In `src/autobook/staging.py`, bring the schema to all of §11 at version 2. Upgrade a version-1 store in place, additive only, with no row dropped. Expose the pending-queue and count queries that exclude `out_of_scope`. The new tables (`reviews`, `operations`, `preimages`, `clearing_accounts`, `transfers_pending`) are created empty and get no behaviour here.
  - **Producer-string syntax (confirmed by the human at Plan, 2026-12-06).** The memo-format version is the producer string's **last space-separated token**, when that token is a non-negative integer. A producer string of any other shape has an unknown version, and such a statement fails as an ordinary unresolved overlap (0005 `:399-400`). Record the syntax in 0005 §4.1 and ch.5 *Statement source*. 0005 `:222` names the parts the producer string carries without fixing their order; the driver (a separate project, same maintainer) must emit the version last. The PR body states this as a driver-contract requirement for the driver's side to follow, as #158 did for the original checksum.
  - **Docs, same PR:**
    - ch.5 *Admission and dedup* (`docs/design/architecture/05-building-block-view.md:207-291`) and *Staging store* (`:1000-1096`) as built, without D1;
    - 0005 §4.1 (the producer syntax);
    - `.oss-scanner/threat_model.md`'s admission bullet, if its wording changes.
  / out of scope:
  - the PostgreSQL URI. It needs a new runtime dependency through `nox -s licences` (ADR-0007), and the store identity and host check that 0005 §11 ties to `init` (#38). It is recorded in ch.5 as not yet built.
  - The store UUID, the state directory and the writer lock (#38).
  - Behaviour on `reviews`, `operations`, `preimages`, `clearing_accounts` and `transfers_pending` (their steps).
  - Normalisation and classification of staged rows.
  - Correction records and hold clearing (D3).
  - S2 investment-record comparison.
  - Any real data.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (80 of 433 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/admission.py src/autobook/staging.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #31’s statement deduplication, per-currency overlap checks, and in-place SQLite staging upgrade.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The criteria distinguish valid re-exports from contradictory overlaps and require the upgrade to preserve existing proposals. The prior sign-off settled the bundle scope and the carrier exception (`docs/design/proposals/draft/0005-beancount-ledger.md:508`, `docs/design/proposals/draft/0005-beancount-ledger.md:780`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed and the tests retained, 80 of 433 failed without collection errors. The pre-fix CLI refused a valid re-export and the store lacked schema v2 (`tests/test_staging.py:175`, `tests/test_staging.py:753`, `gate-logs/C4-verify.log:2355`). |
| C3 Change | PASS | The admission and store changes stay within the agreed SQLite and CLI scope. Affected architecture docs follow that scope, and the upgrade preserves v1 rows in place without adding booking or classification behavior (`src/autobook/pipeline/admission.py:750`, `tests/test_staging.py:833`, `docs/design/architecture/05-building-block-view.md:1338`). |
| C4 Verification (red→green) | PASS | Restoring the patch took the asserted suite from 80 failures to 433 passes. An expanded run including OFX and import-boundary tests passed all 797 tests. The frozen logs also show the full CI retry and container collection passing. Additional review probes are accounted for in C5 (`gate-logs/C4-verify.log:18`, `gate-logs/C4-ci.log:247`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Distinguish real bank IDs from generated keys so a mode change cannot merge unproven payments or reject a valid re-export. Preserve the memo-format diagnosis when an observed currency has a carrier (`src/autobook/pipeline/admission.py:976`, `src/autobook/pipeline/admission.py:1053`, `src/autobook/pipeline/admission.py:1119`). |
| T1 Structure | PASS | The CLI tests check persisted proposals and membership, not just exit codes. They also verify that SQLite itself rejects a duplicate source/key pair (`tests/test_staging.py:175`, `tests/test_staging.py:759`). |
| T2 Shape | PASS | The patched threat model covers changed admission and staging boundaries, including private storage and whole-statement rejection. The independent path check matched the scanner log (`.oss-scanner/threat_model.md:47`, `.oss-scanner/threat_model.md:96`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The exercised runtime preserves atomic rejection, exact-cent balance totals, and migration rollback. Seeded out-of-scope rows stay out of both queue and counts (`tests/test_admission.py:1030`, `tests/test_staging.py:622`, `tests/test_staging.py:856`, `tests/test_staging.py:881`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the substantive PR-body and commit-message audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the merged and closed/rejected prior-art search covered both production paths. The brief records a staging-path search and prior design work, but the disposable target has one folded commit and no remote, so it cannot establish complete path coverage or verify the closed-PR claim (`src/autobook/staging.py:57`, `src/autobook/pipeline/admission.py:959`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the overlap policy fits actual statement handoffs and confirm the separate driver emits the memo-format version last. The driver was not exercised, so the end-to-end contract still rests on synthetic CLI metadata (`docs/design/proposals/draft/0005-beancount-ledger.md:222`, `tests/test_staging.py:550`). |

### C5 findings reproduced through `autobook propose`

- **Mixed ID modes can merge lines without proving they are the same payment.** Stage a EUR line in synthesised mode, switch the source to bank IDs, then hand over a same-day, same-amount EUR line whose FITID equals the first proposal’s generated key. The second file was admitted and both memberships pointed to one proposal, despite no previously staged bank ID establishing that identity. The key lookup and both-carry comparison accept the same string as proof. Reject ambiguous reuse and cover the mode transition with a regression (`src/autobook/pipeline/admission.py:976`, `src/autobook/pipeline/admission.py:1040`, `src/autobook/pipeline/admission.py:1092`).
- **The same key-shape inference rejects genuine bank-ID re-exports.** With bank IDs configured throughout, stage a EUR statement that observes one USD line whose FITID has the shape of a generated key. A DTSERVER-only re-export returned exit 7 and gained no membership, although the date, amount, currency and bank ID all agreed. Determine key origin from provenance, not from its spelling (`src/autobook/pipeline/admission.py:130`, `src/autobook/pipeline/admission.py:1119`).
- **A memo-only change loses its required diagnosis in a covered observed currency.** Admit a USD carrier and a EUR observer of the same USD line with producer version 1. Its EUR re-export changes only the USD name and memo and declares version 2. It correctly stages nothing, but says “overlap with an admitted statement is incomplete” rather than “memo format changed from 1 to 2”. The facts-only retry still tests carrier membership using a proposal key assigned under the memo-sensitive match. Diagnose the memo-only change without relaxing admission (`src/autobook/pipeline/admission.py:983`, `src/autobook/pipeline/admission.py:1053`, `src/autobook/pipeline/admission.py:1119`, `docs/design/proposals/draft/0005-beancount-ledger.md:398`).

### Gate evidence and limits

- The frozen nox retry ran the pinned formatter and linter, mypy, 1,524 passing tests, and the licence, spelling and docs checks. Its initial test failure was an inherited order-sensitive assertion, not a balance regression. `PYTHONHASHSEED=29` reproduced the same failure with and without the production patch (`gate-logs/C4-ci.log:89`, `gate-logs/C4-ci.log:174`, `gate-logs/C4-ci.log:247`, `gate-logs/C4-ci.log:259`, `tests/test_balance_chain.py:320`).
- Local lint, spelling, docs checks and licence-checker unit tests passed. The locally available newer formatter only flagged an unchanged test block, while the pinned formatter passed in the frozen log. The wider local suite was limited by denied loopback sockets in the unrelated Paperless tests. Local collection skipped GnuCash and Fava, and the sandbox denied Docker access, so the frozen container run is the evidence for its 1,544 collected tests (`tests/test_admission.py:2700`, `tests/test_paperless.py:237`, `gate-logs/C4-ci.log:176`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 31 / staging-dedup-and-overlap (iteration 3)

**Verdict: I tried to refute the fix and could not.** I found no concrete failing case for the two round-2 fixes or for the code kept from earlier rounds. No NEEDS-HUMAN items.

## Evidence — re-run and attacked

- **Green reproduced.** I copied `$PDCA_TARGET` into a scratch directory, synced its dependencies offline and ran `tests/test_staging.py`, `tests/test_admission.py` and `tests/test_balance_chain.py`. Result: 433 passed, matching `gate-logs/C4-verify.log` (green 433/433, red 80 failed).
- **The red leg alone doesn't prove the round-2 fixes, so I mutated them.** Many red-leg failures happen only because the reason text changed ("overlaps an admitted statement" became "overlap with an admitted statement is incomplete"). That alone says nothing about the round-2 logic, so I broke each fix in turn on the patched tree:
  - **M1:** removed the synthesised-key guard in `src/autobook/pipeline/admission.py:1119`, leaving `line.key in held or identified`. This fails `test_a_line_staged_before_the_source_turned_to_bank_ids_is_not_staged_again` (`tests/test_staging.py:510`).
  - **M2:** removed the `line.key in held` clause at `admission.py:1119`. This fails `test_where_neither_carries_a_currency_a_carrier_holding_its_line_settles_it` (`tests/test_staging.py:358`) and `test_an_observed_line_a_carrier_holds_rejects_no_statement_without_one` (`tests/test_staging.py:373`). These are the two adversary probes that the round-2 sign-off required to be admitted.
  - Both fixes are therefore pinned by tests that go through the production `propose` path. Neither is a tautology or a test-only copy of the logic.
- **The flaky C4-ci attempt is not caused by this diff.** The first attempt failed at `tests/test_balance_chain.py:320` (`test_every_admitted_statement_whose_recheck_fails_is_named`). That line is unchanged by the patch. It sorts tuples that contain sets by `str()`, and the text of a set depends on the hash seed.
  - I ran the test with `PYTHONHASHSEED` 0–150. The patched tree fails at seeds 29, 52, 58, 80, 87, 96, 121, 128, 142 and 148. The base (patch stashed) fails at exactly the same seeds.
  - So the flake predates the patch, and passing on the re-run is legitimate. If anyone wants it fixed, it belongs in its own issue, not this diff.

## Attacks on the fix that did not land

- **ID-mode change on a carried currency** (`admission.py:1089-1096`). With bank IDs, the both-ways rule compares keys. An admitted line keyed `checksum:ordinal` never equals a new FITID, so any shared-day line in a carried currency rejects (fails closed) instead of staging the line twice.
- **USD carrier plus EUR observer after a switch to bank IDs.** Statement C carries USD and statement O is EUR; both hold line X under synthesised key K. An O re-export now arrives with FITID F-1.
  - The pair (re-export, O) passes, because K is held by a carrier.
  - The pair (re-export, C) then compares `{F-1} <= {K}` and fails. The statement is rejected, so X is not staged twice.
- **Count-aware dedup through `held`** (`admission.py:959-1010`, `:1061-1070`). Suppose the incoming observer has X twice and the carrier holds X once. Dedup gives the second X a new, unheld key, so `_told_apart` rejects it.
  - The pair against the carrier also compares 2 ≤ 1 and fails.
  - When a carrier holds X twice, both keys are held and the statement is correctly admitted.
- **An unheld observed line in an admitted statement.** For example, a USD line on a day no carrier covers. It still rejects every later overlapping statement, even one with no USD line.
  - That is the narrowed rule the human chose in round 2 ("fail closed only when no carrier covers it"). It is not a new defect.
- **Bank IDs where neither statement carries the currency** (`admission.py:1119`). An observed line in an admitted statement that the incoming bank-ID statement lacks is accepted. `tests/test_staging.py:487-498` asserts exactly this behaviour.
  - Round 2 kept the bank-ID shortcut and only restricted it for lines staged under synthesised keys, so this is settled. It is also no risk of double-booking.
- **Spotting synthesised keys by their shape** (`admission.py:132`). `_key` (`admission.py:1266-1271`) always writes a lower-case SHA-256 followed by `:ordinal`, so a synthesised key always matches the pattern.
  - The only possible mistake goes the other way: a bank FITID that happens to look like a synthesised key would be treated as unproven and rejected. That is the safe direction.
- **Balance check counting each line once** (`admission.py:588-594`). Lines are de-duplicated by key, and only across statements that carry the currency.
  - Bank-ID reuse requires the same date, amount and currency (`_dedup`, `CONFLICTING_LINE`).
  - Synthesised reuse requires the identical tuple.
  - So a key cannot carry two different amounts or days into the sum.
- **Schema upgrade** (`src/autobook/staging.py:315-340`). It runs under `BEGIN IMMEDIATE`, checks the version again after taking the lock, only adds tables and columns, and rolls back on any error. The new `disposition` and `match_source` CHECK constraints accept NULL, so existing rows in a version-1 store stay valid.
- **`withdraw` deleting a reused proposal** (`staging.py:604-618`). It is only called for a periodless source's first call (`admission.py:322`). There, `_dedup(..., ())` either stages every line as new or rejects: a repeated bank ID always falls on a different day and hits `CONFLICTING_LINE`. So no proposal belongs to two statements in that path.

## Where the reviewer might have rationalised

- Nowhere that changes the verdict. `check-gates.json`'s "red without the fix (80 of 433 failed)" overstates how specific the evidence is, because part of the red comes from the renamed reason string. The mutations above close that gap, and each round-2 fix has a test that goes red without it.

No NEEDS-HUMAN findings.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 31 / staging-dedup-and-overlap

**Attacker-reachable inputs this diff touches:** OFX file contents (lines' date, amount, currency, name, memo; `CURDEF`, balances, per-line `CURRENCY`; threat model *Where untrusted input enters* 1), the FITID (item 3), and the driver's producer string (item 2). All three reach `src/autobook/pipeline/admission.py` (`_dedup`, `_overlap`/`_matched`/`_told_apart`, `_memo_format`, `_missing`, the `_View` balance sum) and `src/autobook/staging.py` (`Store.add` membership, `line_facts`, `staged_lines`). The schema upgrade (`_check_schema`) and `pending_queue`/`status_counts` read only the private store, so no attacker reaches them.

## Findings

No security finding rated on the threat model's scale. Here is what I checked, all against the patched tree at `$PDCA_TARGET`:

- **Can a real line be swallowed into another proposal ("statement partly admitted", High)?** I found no way. In synthesised mode, `_dedup` (`admission.py:959-1003`) gives each staged key to at most one incoming line (the `taken` set). A tuple seen more often than it is held gets a fresh key. `_matched` (`admission.py:1073-1102`) then checks the counts on the shared days in both directions for a currency both statements carry, and checks containment toward the carrier where only one carries it. So for an overlap of one identical line, 2-vs-1 or 1-vs-2 rejects, and every extra line is staged under its own key. A reused key always has the same `(date, amount, currency, name, memo)`. Lines must lie inside their statement's coverage, so the admitted holder covers that day, and `_overlap` always judges the reuse. In bank mode, a staged FITID is reused only if date, amount and currency are equal (`admission.py:976-981`). A FITID repeated in one statement still rejects (`_bank_ids`).
- **Can a line be booked twice when a source changes its ID mode (High)?** Covered. Take a line staged under `checksum:ordinal` and re-exported with a FITID. For a carried currency the keys differ, so the count check rejects. For a currency neither statement carries, `_told_apart` (`admission.py:1105-1122`) refuses keys shaped like synthesised ones and trusts a bank ID only in bank mode. The regression test `tests/test_staging.py:510-525` asserts the original proposal is unchanged and that exactly one USD proposal exists. A converter could forge a FITID equal to Autobook's `sha256:ordinal` key, but that still needs equal date, amount and currency to be reused, so it adds nothing beyond the known gap "a wrong but self-consistent OFX file".
- **Is `withdraw` safe now that lines are shared?** `staging.py:604-612` deletes proposals by `statement_checksum`, the statement that first staged them. It is reached only from a periodless source's first call (`admission.py:322`). There, every later statement's lines must be dated after the predecessor's closing date (`admission.py:1258-1259`), so no statement of that call can hold a proposal of another. No other statement's membership is orphaned.
- **Is each overlapped line counted once in the balance chain?** Yes. `_View` keys lines by proposal (`admission.py:586-596`) and takes only statements that carry the currency. Together with the both-ways equality, the union on the new statement's days equals its own lines, as 0005 `:516-520` requires. `tests/test_staging.py:636` shows that a line dropped from the newer export is not filled in from the older one.
- **What reaches `propose`'s standard error and the stored reason from the producer string?** `_memo_format` (`admission.py:1139-1148`) accepts only `fullmatch("[0-9]+")` on a `str` pattern, so ASCII digits only. A newline, a sign, a superscript or a trailing space gives an unknown version, all tested at `tests/test_staging.py:555-586`. No memo, name, account or path can enter the reason. The digit run has no length limit, but it grows only in proportion to the driver's own input and never goes through `int()`, so it cannot hit the int-max-str-digits error (tested with 5000 digits, `:589-593`). The threat model's reason bullet is updated to say this.
- **Does a currency neither statement carries reject statements with no line on the shared days?** Yes: `admission.py:1098-1099` with `:1105-1122` rejects them. This is the rule the human chose at the round-1 and round-2 sign-offs (brief, iteration carry-forwards), so I am not raising it again.
- **Store privacy and upgrade.** `_check_schema` (`staging.py:315-338`) runs after the 0700/0600/owner checks and upgrades version 1 in one `BEGIN IMMEDIATE`, checking the version again under the lock. Any other version is refused. The new `statement_lines.name`/`raw_memo` columns keep memo text inside the private store, which 0005 §11 allows.
- **Tests on the attacker-reachable cases.** `tests/test_staging.py` covers hostile or wrong input on each path above, not only the friendly path: changed facts on a known bank ID, an ID-mode change, observed-only currencies in both arrival orders, malformed producer strings, and memo-format reasons ranking below the original-checksum reason. Money stays integer cents throughout. I saw no float in the changed lines.

## Note outside the security lens (not a finding)

- The C4-ci gate passed on its second attempt (`gate-logs/C4-ci.log:89-126`). The first attempt failed `tests/test_balance_chain.py:320`, a test this patch does not change. It compares `sorted(..., key=str)` lists of tuples holding `set`s. The kind and checksum matched in that diff; only the set differed. That looks like the `str()` of two equal sets ordering differently, which misaligns the two sorted lists, rather than holds being recorded non-deterministically. I could not confirm this: `beancount` is missing from this sandbox, so the test does not run here. Whoever owns the test should confirm it is a test-harness flake.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C5 Causal adequacy — Distinguish real bank IDs from generated keys so a mode change cannot merge unproven payments or reject a valid re-export. Preserve the memo-format diagnosis when an observed currency has a carrier (`src/autobook/pipeline/admission.py:976`, `src/autobook/pipeline/admission.py:1053`, `src/autobook/pipeline/admission.py:1119`).
- [x] T5 Judgment — Confirm the merged and closed/rejected prior-art search covered both production paths. The brief records a staging-path search and prior design work, but the disposable target has one folded commit and no remote, so it cannot establish complete path coverage or verify the closed-PR claim (`src/autobook/staging.py:57`, `src/autobook/pipeline/admission.py:959`).
- [x] Validation — fitness-to-purpose — Decide whether the overlap policy fits actual statement handoffs and confirm the separate driver emits the memo-format version last. The driver was not exercised, so the end-to-end contract still rests on synthetic CLI metadata (`docs/design/proposals/draft/0005-beancount-ledger.md:222`, `tests/test_staging.py:550`).
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took a second
- [x] **Scope is several logical changes, not one fix.** The issue's own test is two cases. The brief's Scope bundles five separate pieces of work:
- [x] **The prerequisite is not built, and the fixtures the tests rely on don't exist on the target.**
- [x] **Criterion 6's `out_of_scope` assertion has no named API, and the issue's "metrics" is narrowed.**
- [x] **Two criteria have assertions that can't be pinned down.**
- [x] **A design decision is made inside a build bundle.** The producer-string syntax ("last space-separated token … non-negative integer") is a new rule recorded in 0005 §4.1 by this patch. It is confirmed by the human at Plan, but:
- [x] **The issue scope mentions a store location the brief leaves unaccounted.**
- [x] size backstop — this slice is behaving oversized: patch is 109 KB (threshold 100 KB); 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up issue (from issue_31 sign-off): C5c — memo-only change in an observed currency covered by a carrier is rejected as "overlap with an admitted statement is incomplete" instead of "memo format changed from N to M" (admission.py:1053/:1119 facts-only retry); restore the specific diagnosis without relaxing admission.
- Follow-up issue (from issue_31 sign-off): C4 flake — tests/test_balance_chain.py:320 sorts tuples containing sets by str(), hash-seed dependent (fails at PYTHONHASHSEED 29,52,58,80,87,96,121,128,142,148 with and without the patch); make the comparison order-independent.
