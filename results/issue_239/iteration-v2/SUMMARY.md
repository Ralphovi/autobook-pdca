# Result — issue 239 / reader-existing-core

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: Criteria A1–A10 below (with A3b, A9b and A9c) all hold. They are
  proven through the reader's public API by tests that build synthetic ledgers in `tmp_path`.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (51 of 51 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/book/identity.py src/autobook/book/reader.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review Autobook’s version 1 `existing` contract, which exposes transactions from one Beancount load so downstream matching can prevent duplicate bookings.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the changed architecture, threat model and test paths before freezing the wire format. The brief records merged and closed/rejected work for the three source paths and summarizes the rejected parent attempts. The single-commit target cannot settle the remaining path checks (`brief.md:96`, `docs/design/architecture/05-building-block-view.md:120`, `.oss-scanner/threat_model.md:464`, `tests/ledger/test_existing.py:147`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed and the new tests present, all 51 collected cases failed in their bodies because the reader or request API was absent (`tests/ledger/test_existing.py:85`, `gate-logs/C4-verify.log:2375`). |
| C3 Change | FAIL | Bring the export documentation in line with the shipped reader API so users can tell which interface provides `existing`. The output section still says the contract is pending, and CLI support is outside this slice (`docs/design/architecture/05-building-block-view.md:2073`, `src/autobook/book/reader.py:220`, `src/autobook/cli.py:82`, `brief.md:79`). |
| C4 Verification (red→green) | PASS | The independent stash rerun gave 51 expected failures before the fix and 51 passes after restore. The frozen logs show the same transition, 2,443 CI test passes and 2,455 test-environment collections (`gate-logs/C4-verify.log:12`, `gate-logs/C4-verify.log:2375`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep the full matching snapshot available for clean plugin loads and reject unusable numbers at the wire boundary. A plugin ID at synthetic line `-1` aborts the entire request, and an unrepresentable exponent can escape validation and raise `InvalidOperation` during parsing or use (`src/autobook/book/reader.py:244`, `src/autobook/contracts.py:392`, `src/autobook/contracts.py:630`, `src/autobook/contracts.py:439`). |
| T1 Structure | PASS | The pipeline-facing contract can be used without importing Beancount. Ledger conversion stays behind the reader and the existing import-boundary tests pass (`src/autobook/book/reader.py:64`, `src/autobook/contracts.py:40`, `tests/test_import_boundary.py:1`). |
| T2 Shape | PASS | The threat model accounts for the new in-process payee and narration flow. The changed ledger paths and corresponding threat-model edit agree with the scanner evidence (`.oss-scanner/threat_model.md:461`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Two requests against the same real Beancount load still found the transaction after the test removed it from disk, preserving the snapshot used for matching and screening (`tests/ledger/test_existing.py:596`, `src/autobook/book/reader.py:228`). |
| T4 Contribution | N/A | The contribution gate deferred because the PR description had yet to be drafted. It audits both contribution artifacts at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add regressions for a clean plugin load with a negative synthetic line and for decimal exponents that cannot be represented, so green tests verify both matching availability and reliable rejection at the parser boundary (`tests/ledger/test_existing.py:374`, `tests/ledger/test_existing.py:651`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether version 1 supplies the read-only, claim-blind input #36 needs after the reader and parser defects are corrected. That input determines which existing bookings the matcher can see before a duplicate could be proposed (`docs/design/proposals/draft/0005-beancount-ledger.md:1420`, `brief.md:45`). |

**Reproduced cases**

- Following the plugin fixture, set the generated transaction’s metadata to `data.new_metadata("<plugin>", -1, {"autobook-id": ID_A})` and give it balanced EUR postings of `-10.00` and `10.00`. Beancount 3.2.3 returned a clean load. A `-1000` cent request raised `ContractError` with `line: must be at least 0, got -1`, before any results were returned (`tests/ledger/test_existing.py:336`, `src/autobook/book/reader.py:241`, `src/autobook/contracts.py:389`).
- In `full_document(tmp_path)`, replace `ids[0].entry.postings[0].units.number` with `"1E+9999999999999999999"`. `parse_existing` accepted the document and the parsed posting’s `moves` property raised `decimal.InvalidOperation`. Putting the same text in the first candidate’s searched net movement raised `decimal.InvalidOperation` during parsing instead of returning a field-specific `ContractError` (`tests/ledger/test_existing.py:630`, `src/autobook/contracts.py:332`, `src/autobook/contracts.py:439`, `src/autobook/contracts.py:630`).

**Rerun limits**

- The local Python 3.13 rerun used Beancount 3.2.3 and pytest 9.2.0. Ledger, contract and import-boundary tests yielded 408 passes with Fava skipped. Local collection found 2,455 tests. Docs, spelling and the 52 licence-checker unit tests passed. The checked-in Nox gate could only run its available sessions because offline package installation failed. Docker access was denied. A separate local full-suite attempt reached 2,340 passes and hit 100 loopback socket permission errors in Paperless tests. The frozen CI log records successful pinned formatting, lint, types, tests and runtime licensing, and the frozen collection log records the container run (`gate-logs/C4-ci.log:133`, `gate-logs/C4-testenv-collect.log:10`).
- The frozen verify wrapper ran both legs, satisfying the harness prerequisite named in the brief for this round. The restored target also passed a reverse-apply check against the supplied diff (`brief.md:24`, `gate-logs/C4-verify.log:2376`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: reader-existing-core (iteration 2)

I re-ran the proof myself. I built a scratch venv in the sandbox with beancount 3.2.3 and pytest, and ran `tests/ledger/test_existing.py` against the patched `$PDCA_TARGET/src`: **51 passed**. In the frozen red leg (`gate-logs/C4-verify.log`), all 51 tests fail with `AttributeError` on the missing `ExistingSearch` / `Reading.existing`. That is the right reason. The tests call the production `reader.read()` → `Reading.existing()` path, not a copy of it. I also ran a sanity mutant that drops the pad exclusion at `src/autobook/book/reader.py` `_existing_rows`: `test_the_loaders_padding_entry_is_in_no_section` (`tests/ledger/test_existing.py:311`) goes red, so the suite does exercise the source under test.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/contracts.py:119` (`_DECIMAL_TEXT`) and `:439` (`SearchResult.__post_init__`, `Decimal(movement.amount) == wanted`). `parse_existing` lets a raw `decimal.InvalidOperation` escape instead of raising `ContractError`. That breaks the module's rule at `contracts.py:19` that `parse_*` rejects a bad document with `ContractError`. **Failing case:** build a document from a clean one-entry ledger, set `candidates[0].candidates[0].net_movements[0].amount = "1E+99999999999999999999"`, and call `contracts.parse_existing(doc)`. It raises `InvalidOperation`. The regex accepts any length of exponent, but `Decimal()` cannot represent this one. The result also depends on the decimal context, which this contract promises it never does: in a context where `InvalidOperation` is not trapped, the same document fails with `ContractError` ("does not move the searched account"). The same text in `postings[*].units.number` parses cleanly, but then `ExistingEntry.moves()` raises `InvalidOperation` at `contracts.py:336`. That contradicts its own comment, "exact in any decimal context". **Fix:** in `_decimal_text`, also refuse text `Decimal` cannot represent: build it under a fixed trapping context and turn the error into `ContractError`. Add a refusal row to `test_parse_refuses`. Only the wire path is affected (fixtures, `--json`); the reader cannot produce such text.
- NEEDS-HUMAN [impl] — `src/autobook/book/reader.py:858` (`_screen` window check) and `tests/ledger/test_existing.py:568`. The screen window is meant to have inclusive dates (brief: "with inclusive dates"; A9), but nothing tests that. **Failing case:** I changed `window.date_from <= row.entry.date <= window.date_to` to strict `<` at `reader.py:858`, and all 51 tests still pass. Every screened entry in the test is dated `2026-03-02` or `2026-04-01`, so a debit dated on `2026-03-01` or `2026-03-31` is never checked. The candidate search does have this boundary test (A3: the `erster`/`letzter` entries), but the screen has none. **Fix:** add `2026-03-01` and `2026-03-31` entries with an ID to the screen test, and assert they are present.

## Refutation attempts that failed (the fix holds)

- **Plugin entry with no line number.** `reader.py` casts `meta.get("lineno")` with `cast(int, …)`, and `ExistingId` refuses `None`. I loaded a plugin that adds an ID-carrying transaction with no `lineno`. Beancount's own `data.entry_sortkey` (`beancount/core/data.py:708`) raises `KeyError` inside the loader before the reader runs, so this path cannot be reached through `read()`.
- **Exactness.** The `±2**63` searches under `prec=6` (`test_existing.py:407`), a 1E+2000 cancellation, and a 1E-5000 cancellation all come out exact. `decimal_cents` builds from a digit tuple, so it does not depend on the context. Comparisons between Decimals are exact. I found no input that rounds.
- **Screen sign.** "debit" means a negative movement (`contracts.py:110`). That matches proposal 0005's bank-statement use of "debit" (money out), and `05-building-block-view.md` in the patch says the same. Flipping the sign is caught by the screen test.
- **Previous iteration's finding.** `ExistingContract.__post_init__` now refuses a non-empty `errors`, and `test_parse_refuses` has that row. The `Inexact` problem on a one-cent net and the seven-digit exponent problem are both fixed and tested.
- **Gate claims.** Neither `check-gates.json` nor the gate logs overstate anything. `C4-ci` ran 2443 tests and all passed (the 15 deselected are by marker). `C4-testenv-collect` collected all 2455 tests. I could not refute the gates' verdict.

Both findings are small. Neither touches the ledger path that builds `existing` from a clean load, and I found no input that breaks the brief's main invariant (every eligible transaction visible, pad entries excluded, exact sums, one load).

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): reader-existing-core

**Attacker-reachable inputs this diff touches:** only the loaded ledger (input class 4 in the threat model, "the ledger's other writers and the code a ledger load can run"). That covers hand-written entries, including copied or forged `autobook-id` values, and entries a user plugin adds. Payee and narration text in the ledger can also hold counterparty text that came from an earlier memo. No OFX, review-file, paperless, model or rule-pack input is touched. The `existing` JSON wire path (`parse_existing` / `existing_from_json`) is new, but nothing feeds it yet: `export --contract existing` and every pipeline consumer are out of scope (brief.md:73-80). So it is not attacker-reachable in this diff.

## What I checked

- **Money / exactness:**
  - `src/autobook/book/reader.py:764-773`: `_SUM_CONTEXT` uses `MAX_PREC`, `MIN_EMIN`/`MAX_EMAX`, and traps `Inexact`, `Rounded`, `InvalidOperation` and `Overflow`. The sum is exact whatever the caller's context, and a float can't get in: `_net_movements` (`reader.py:808`) refuses any units number that isn't a finite `Decimal`.
  - Matching compares `Decimal`s exactly against `decimal_cents()` (`contracts.py:635`). That value is built from a digit tuple, not by multiplying under a context.
  - `ExistingSearch` refuses `bool`, `0` and anything outside ±2**63 (`contracts.py:623`).
  - Parse never multiplies decimal text: `SearchResult.__post_init__` compares `Decimal(text) == wanted`, and string construction is exact.
  - Resource use is proportional to the digits actually written in the ledger, because the beancount lexer has no exponent syntax. The only way to get extreme exponents is a plugin, and plugins are trusted configuration (threat model, item 4). No finding.
- **Double-booking / claim identity:**
  - Candidates are filtered on account, currency and amount together, inside an inclusive window (`reader.py:823-833`).
  - Account components containing `:` are refused (`contracts.py:598`), so the `":".join` key can't be ambiguous.
  - The claim key is the valid `autobook-id` or else the content hash (`reader.py:835`), and the hash comes from `identity.content_hash`, not `hash_entry`.
  - An ID that doesn't match `PROPOSAL_ID` falls back to the user's entry (`reader.py:803-805`, tested by A4).
  - Copied IDs are counted, never collapsed (A5, A9). A copied ID on an `open` or `custom` directive doesn't add to the count (A9c).
  - No file or line rides on a candidate, so nothing can identify a matched entry by file and line.
- **Eligibility:** pad synthesis is excluded by an exact `(filename, lineno)` match with a `pad` directive (`reader.py:784-800`). A hand-written transaction can't share a pad's position. Plugin entries stay visible (A6). No finding.
- **Clean-load rule:**
  - `Reading.existing` refuses when `errors` is non-empty or `_entries is None` (`reader.py:226-227`), and `_entries` is set only when the load is clean (`reader.py:297`).
  - The round-1 gap on the wire path is closed: `ExistingContract.__post_init__` (`contracts.py:495`) now refuses non-empty `errors`. The `test_parse_refuses` row for it was red before the fix and green after (gate-logs/C4-verify.log).
- **One load:** the build uses only the stored `_entries`. No file is reopened (A9b).
- **Boundary:** `contracts.py` adds only `decimal` and `collections`, not `beancount`. The `beancount` imports in `reader.py` stay inside `book/`.
- **Privacy:** `existing` now carries ledger payee and narration, in process. The threat model's reader paragraph (`.oss-scanner/threat_model.md:462-465`) was updated to say so. The patch adds no log, model-adapter or file sink. The test fixtures are synthetic: German placeholder narrations, `AB-` IDs, no IBANs and no real names.
- **Writes:** none. The reader still only reads.

## Findings

- **Low** (advisory, not reachable today), `src/autobook/contracts.py:398` (`Candidate.__post_init__`) and `:495` (`ExistingContract.__post_init__`). On the wire path, `parse_existing` accepts a candidate whose `claim_key` is a well-formed `AB-` ID that appears nowhere in `ids`, or that differs from the ID on the entry listed there. The reader never produces such a document: its claim key is always the entry's own listed ID or its hash. Once a later step serialises `existing` and parses it back (a fixture, `--json`), a hand-edited document could make a hand-written entry look like Autobook's. A test that would show it: take the test's full document and set `candidates[0].candidates[0].claim_key = "AB-" + "0"*26`, an ID absent from `ids`. `parse_existing` accepts it. The brief's required parse checks (brief.md:178-183) don't include this one, and no untrusted source feeds this path in this diff. I'm recording it for whoever builds the first consumer (#36 or the export), not asking for a rebuild here.

No Critical, High or Medium finding. The diff opens no new path from an untrusted OFX, memo, review-file, document or model input to a booking, a ledger write or a model backend.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art coverage for the changed architecture, threat model and test paths before freezing the wire format. The brief records merged and closed/rejected work for the three source paths and summarizes the rejected parent attempts. The single-commit target cannot settle the remaining path checks (`brief.md:96`, `docs/design/architecture/05-building-block-view.md:120`, `.oss-scanner/threat_model.md:464`, `tests/ledger/test_existing.py:147`).
- [ ] C5 Causal adequacy — Keep the full matching snapshot available for clean plugin loads and reject unusable numbers at the wire boundary. A plugin ID at synthetic line `-1` aborts the entire request, and an unrepresentable exponent can escape validation and raise `InvalidOperation` during parsing or use (`src/autobook/book/reader.py:244`, `src/autobook/contracts.py:392`, `src/autobook/contracts.py:630`, `src/autobook/contracts.py:439`).
- [ ] T5 Judgment — Add regressions for a clean plugin load with a negative synthetic line and for decimal exponents that cannot be represented, so green tests verify both matching availability and reliable rejection at the parser boundary (`tests/ledger/test_existing.py:374`, `tests/ledger/test_existing.py:651`).
- [ ] Validation — fitness-to-purpose — Decide whether version 1 supplies the read-only, claim-blind input #36 needs after the reader and parser defects are corrected. That input determines which existing bookings the matcher can see before a duplicate could be proposed (`docs/design/proposals/draft/0005-beancount-ledger.md:1420`, `brief.md:45`).
- [ ] `src/autobook/contracts.py:119` (`_DECIMAL_TEXT`) and `:439` (`SearchResult.__post_init__`, `Decimal(movement.amount) == wanted`). `parse_existing` lets a raw `decimal.InvalidOperation` escape instead of raising `ContractError`. That breaks the module's rule at `contracts.py:19` that `parse_*` rejects a bad document with `ContractError`. **Failing case:** build a document from a clean one-entry ledger, set `candidates[0].candidates[0].net_movements[0].amount = "1E+99999999999999999999"`, and call `contracts.parse_existing(doc)`. It raises `InvalidOperation`. The regex accepts any length of exponent, but `Decimal()` cannot represent this one. The result also depends on the decimal context, which this contract promises it never does: in a context where `InvalidOperation` is not trapped, the same document fails with `ContractError` ("does not move the searched account"). The same text in `postings[*].units.number` parses cleanly, but then `ExistingEntry.moves()` raises `InvalidOperation` at `contracts.py:336`. That contradicts its own comment, "exact in any decimal context". **Fix:** in `_decimal_text`, also refuse text `Decimal` cannot represent: build it under a fixed trapping context and turn the error into `ContractError`. Add a refusal row to `test_parse_refuses`. Only the wire path is affected (fixtures, `--json`); the reader cannot produce such text.
- [ ] `src/autobook/book/reader.py:858` (`_screen` window check) and `tests/ledger/test_existing.py:568`. The screen window is meant to have inclusive dates (brief: "with inclusive dates"; A9), but nothing tests that. **Failing case:** I changed `window.date_from <= row.entry.date <= window.date_to` to strict `<` at `reader.py:858`, and all 51 tests still pass. Every screened entry in the test is dated `2026-03-02` or `2026-04-01`, so a debit dated on `2026-03-01` or `2026-03-31` is never checked. The candidate search does have this boundary test (A3: the `erster`/`letzter` entries), but the screen has none. **Fix:** add `2026-03-01` and `2026-03-31` entries with an ID to the screen test, and assert they are present.
- [ ] **Do cannot start, and the dependency that blocks it is not declared.** The brief says "On current main, C4-verify cannot run any test … Pytest exits 4 with 0 tests run … This harness fix must land before Do." The target confirms the premise: `pyproject.toml:158-161` has `--strict-markers` and declares only `live_paperless`, with no `applier`. But the same brief says "this child has no open prerequisite and runs in wave 0." It has no `Depends on` / `Stacks on` id for the harness fix, no issue number, and no owner beyond "human-owned". `engine/scripts/run-verify.sh` is not in the target, so this fix lands in another repo. As written, the bundle is either blocked with nothing tracking the blocker or "wave 0" is false. Name the harness issue/bundle as an explicit prerequisite, or say what Do should do if the gate is still broken.
- [ ] **The tracker record is missing, so the problem statement and the "Settled at Plan (human, 2026-12-15)" block cannot be checked against the thread.** There is no `notes.json` or `sources/` in the inputs. The brief rests on facts only the thread or the parent bundle can confirm: "#26 is closed", three rejected attempts in `results/issue_35/iteration-v1..v3`, "the `*`/`!` eligibility allowlist they used is rejected", and the human-settled eligibility and number rules. I could not confirm or refute any of these. Either the driver failed to stage the inputs, or the brief relies on context the bundle does not carry. A human should confirm the Settled block before Do treats it as binding.
- [ ] **The type of "net movement per account and currency" in a candidate is not defined, and it conflicts with Settled 2.** Settled 2 says "A cash amount is integer cents … Units, cost and price are exact decimal text." The contract says each candidate carries "its net movement per account and currency", meaning every account the entry touches, not just the searched one. That includes non-cash legs: a security leg of 1.5 shares, or a sub-cent FX leg. If the field is cents, those entries cannot be represented, and the reader would either drop a valid candidate (which breaks the invariant "every transaction a person wrote … is visible") or fail. If it is decimal text, the parse check "net movement in the searched account equals the search amount" compares text with an int. No criterion covers a candidate with a non-cash or sub-cent second leg. Pin the type and add a criterion for it.
- [ ] **The success criterion leaves parts of the invariant and Settled 1 untested.**
- [ ] **"Eligible entry" is used for `ids`/`screen` but defined only for transactions.** Settled 1 defines eligibility over transactions (pad position match versus flag). Yet `ids` lists "every eligible entry whose `autobook-id` metadata is a string matching …", and `screen` says "every eligible entry carrying a valid `autobook-id`". Nothing says whether an `autobook-id` on a non-transaction directive (`open`, `balance`, `custom`, `note`) is listed, ignored, or counted in the "ledger-wide count". This changes A5/A9 counts and the parse rule "every screen occurrence's ID appears in `ids`, with the same count". The bookmark slice (#238, `custom "autobook-reconciled"`, `tests/ledger/test_custom_bookmark.py:1-15`) makes `custom` directives in the owned file a realistic case. State "transactions only" (or the opposite) explicitly.
- [ ] **Net-movement arithmetic is not required to be exact.** The reader's own rule is "copy_negate and comparison are exact; arithmetic would round to the context" (`reader.py:667`), and loads run under a 28-digit context (`reader.py:253-262`). The brief requires summing postings per account and currency ("net movement", A3's −100 + 20), but it does not require exact summation. Settled 2 ("never rounded") covers units, cost and price text, not the sum. A sum near the A7 bound with many decimal places could round silently. Add "summed exactly (integer cents or exact Decimal context)" to the scope.
- [ ] **The threat-model citation is off and the scope covers two docs.** The brief cites `.oss-scanner/threat_model.md:451-452`, but the reader paragraph is `:451-457`, and it currently says the reader "emits the chart of accounts and the corpus". The brief also names `docs/design/architecture/14-threat-model.md` as a second file to change. Neither change is behavioural, but two doc files plus docstrings in two modules is review surface outside the "one logical fix". Confirm both doc edits are wanted in this child rather than in #36 (the first consumer).
- [ ] C1 Spec — Confirm prior art by path for the two changed documentation files and the new test before sign-off. The brief records searches for the three source modules and three rejected attempts, and the supplied base commit has no history to corroborate coverage of the remaining paths (`brief.md:96`).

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Keep the full matching snapshot available for clean plugin loads and reject unusable numbers at the wire boundary. A plugin ID at synthetic line `-1` aborts the entire request, and an unrepresentable exponent can escape validation and raise `InvalidOperation` during parsing or use (`src/autobook/book/reader.py:244`, `src/autobook/contracts.py:392`, `src/autobook/contracts.py:630`, `src/autobook/contracts.py:439`).; T5 Judgment — Add regressions for a clean plugin load with a negative synthetic line and for decimal exponents that cannot be represented, so green tests verify both matching availability and reliable rejection at the parser boundary (`tests/ledger/test_existing.py:374`, `tests/ledger/test_existing.py:651`).; `src/autobook/contracts.py:119` (`_DECIMAL_TEXT`) and `:439` (`SearchResult.__post_init__`, `Decimal(movement.amount) == wanted`). `parse_existing` lets a raw `decimal.InvalidOperation` escape instead of raising `ContractError`. That breaks the module's rule at `contracts.py:19` that `parse_*` rejects a bad document with `ContractError`. **Failing case:** build a document from a clean one-entry ledger, set `candidates[0].candidates[0].net_movements[0].amount = "1E+99999999999999999999"`, and call `contracts.parse_existing(doc)`. It raises `InvalidOperation`. The regex accepts any length of exponent, but `Decimal()` cannot represent this one. The result also depends on the decimal context, which this contract promises it never does: in a context where `InvalidOperation` is not trapped, the same document fails with `ContractError` ("does not move the searched account"). The same text in `postings[*].units.number` parses cleanly, but then `ExistingEntry.moves()` raises `InvalidOperation` at `contracts.py:336`. That contradicts its own comment, "exact in any decimal context". **Fix:** in `_decimal_text`, also refuse text `Decimal` cannot represent: build it under a fixed trapping context and turn the error into `ContractError`. Add a refusal row to `test_parse_refuses`. Only the wire path is affected (fixtures, `--json`); the reader cannot produce such text.; `src/autobook/book/reader.py:858` (`_screen` window check) and `tests/ledger/test_existing.py:568`. The screen window is meant to have inclusive dates (brief: "with inclusive dates"; A9), but nothing tests that. **Failing case:** I changed `window.date_from <= row.entry.date <= window.date_to` to strict `<` at `reader.py:858`, and all 51 tests still pass. Every screened entry in the test is dated `2026-03-02` or `2026-04-01`, so a debit dated on `2026-03-01` or `2026-03-31` is never checked. The candidate search does have this boundary test (A3: the `erster`/`letzter` entries), but the screen has none. **Fix:** add `2026-03-01` and `2026-03-31` entries with an ID to the screen test, and assert they are present.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
