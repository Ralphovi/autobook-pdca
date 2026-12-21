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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (49 of 49 failed), green with it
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

Review of Autobook #239, which introduces the version 1 `existing` contract so the pipeline can find ledger transactions from a single clean load before proposing a booking.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by path for the two changed documentation files and the new test before sign-off. The brief records searches for the three source modules and three rejected attempts, and the supplied base commit has no history to corroborate coverage of the remaining paths (`brief.md:96`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed and the test file still present, all 49 cases collected and failed at calls to the new API, reproducing the missing contract (`tests/ledger/test_existing.py:79`, `tests/ledger/test_existing.py:96`). |
| C3 Change | PASS | The reader, contract, tests and documentation fit the approved scope for #239. The documented wire shape identifies the settlement evidence as follow-up work for #240 (`docs/design/architecture/05-building-block-view.md:120`, `docs/design/architecture/05-building-block-view.md:163`). |
| C4 Verification (red→green) | PASS | The independent Python 3.13 run went from 49 failures to 49 passes after stash pop. Frozen CI passed 2,441 tests and Docker collected 2,453 (`gate-logs/C4-verify.log:2247`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep valid plugin transactions available to matching. A clean load with an exact one-cent net raises `Inexact`, and another clean load fails to build the contract for an exact finite posting with a seven-digit exponent (`src/autobook/book/reader.py:806`, `src/autobook/contracts.py:117`). |
| T1 Structure | PASS | The 49 bundle cases exercise the public reader and contract on synthetic ledgers. Import-boundary and reader regression tests also passed (`tests/ledger/test_existing.py:67`, `tests/ledger/test_existing.py:96`, `tests/test_import_boundary.py:42`). |
| T2 Shape | PASS | The threat model documents the in-process flow of ledger payee and narration. The changed Python files passed lint and format checks, and the patch secret scan reported zero findings (`.oss-scanner/threat_model.md:462`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The bundle ran locally in 0.14 s, and the single-load test recovered the original transaction on both requests after the ledger file changed on disk (`tests/ledger/test_existing.py:557`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The contribution gate records the deferral and runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Correct the arithmetic test oracle. It expects `Inexact` for whole-cent postings, so the suite can pass while valid whole-cent matches are unavailable. Cover exact cancellation and finite decimal round-tripping from plugin transactions (`tests/ledger/test_existing.py:445`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve whether v1 provides the evidence #36 needs for duplicate prevention. Match candidates and transfer-screen occurrences must be complete enough for the downstream pipeline to make safe booking decisions (`docs/design/architecture/05-building-block-view.md:130`, `docs/design/architecture/05-building-block-view.md:139`). |

**Observed on Beancount 3.2.3.** Using the synthetic plugin fixture, one balanced transaction posted `1E+2000`, `0.01` and `-1E+2000` to Girokonto with the opposite amounts to Lebensmittel. `read()` reported zero errors. Searching Girokonto for 1 cent raised `decimal.Inexact` before returning a candidate. The brief calls for integer-cent arithmetic on whole-cent amounts (`brief.md:60`, `src/autobook/book/reader.py:814`). A second balanced transaction moved `-0.01 EUR` in Girokonto and included offsetting `±1E-1000001 EUR` postings in other accounts. That load also reported zero errors, and the search for −1 cent raised `ContractError` when the contract tried to carry the finite decimal (`src/autobook/book/reader.py:904`, `src/autobook/contracts.py:624`).

**Reviewer host limits.** The relevant local Python 3.13 tests passed (314 total). The wider run passed 2,338 tests and encountered socket permission errors in the unchanged Paperless tests. Fava was unavailable locally. Docker access was unavailable, so the frozen logs supply the full Python 3.14 CI result and container collection result (`tests/test_paperless.py:72`, `gate-logs/C4-ci.log:50`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: reader-existing-core (issue_239)

I tried to refute the fix and mostly could not. One small gap in the contract's parse is worth a short Do iteration. The other notes are informational.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/contracts.py:507` and `:846`: `parse_existing` accepts a document whose `errors` list is not empty while its `ids`, `candidates` and `screen` are filled. **Failing case:** take `full_document(tmp_path)` from the test, set `document["errors"] = ["main.beancount:3: boom"]`, and `contracts.parse_existing(document)` returns a contract with no complaint. The brief's invariant ("A section is never silently incomplete: the contract is built only from a load with no errors", brief.md:38) holds on the reader side, because `reader.py:219` refuses an unclean load. But it does not hold on the wire path the contract exists for (fixtures, `--json`, a later `export --contract existing`). Parse already checks other cross-field rules (`ids`/`screen` counts, the fingerprint matching the hash, the searched movement), so this is the one invariant it skips. **Fix:** in `ExistingContract.__post_init__`, refuse a non-empty `errors`, or refuse any filled section when `errors` is not empty. Add a refusal row to `test_parse_refuses`. Since the reader never builds a contract that has errors, the field is always `()` in practice. If the human would rather drop the field than police it, re-tag this `[human]`.
- `src/autobook/book/reader.py:244` (informational, not a §6 item): `ids` reads `row.entry.meta["lineno"]` directly, but `_position` (`reader.py:789`, `_position` helper) uses `.get`. Failing case: a plugin transaction whose metadata has a valid `autobook-id` but no `lineno` key makes `existing()` raise a bare `KeyError` rather than a refusal the caller can name. Beancount's `data.new_metadata` always sets both keys (the A6 plugin test uses `("<plugin>", 0)`, which works), so this is unlikely. I'm noting it only for the same "loud, named failure" reason as the `TypeError` guards next to it.
- `src/autobook/book/reader.py:814` (informational): an inexact sum anywhere in the ledger raises `decimal.Inexact` out of `existing()` for every request, even when the entry is outside every searched account and window. The type is `decimal.Inexact`, not `LedgerLoadError`. This follows the brief ("an inexact sum is an error, never a rounded value") and the docstring at `reader.py:219` documents it. The consumer (#36) has to catch it. That is not a defect in this diff.
- `src/autobook/book/reader.py:860` (informational): the screen leaves out an Autobook entry whose postings in the account net to zero (+100/−100), even though Settled 4 says such an entry "moves" the account. This does not contradict the brief: brief.md:173 defines the screen as "net movement … non-zero", and `ExistingEntry.moves` (`contracts.py`) carries the per-posting rule for child-2. I'm recording it so the human knows the transfer screen relies on net movement, not on `moves`.

## Refutation attempts that failed

- **Red→green evidence.** I could not re-run it here: the only cached beancount wheel is for cp310, no Python 3.10 is installed, and the network is off. Instead I read the frozen `gate-logs/C4-verify.log`. It shows 49 of 49 tests red with the production hunks reverted, every one with `AttributeError` on `contracts.ExistingSearch` or `Reading.existing`, and 49 of 49 green with the fix. The test module imports only existing modules at top level, as brief.md:20-23 requires, so the red leg really is "API missing", not a collection error. `C4-ci` shows types, lint, the full test suite (2441 tests), licences and docs green, with no skips.
- **Production path.** Every test goes through `reader.read()` and then `Reading.existing()` on synthetic ledgers in `tmp_path`. None of them re-implements the logic. The A1 and A9 hashes are cross-checked against `identity.content_hash` over an independent `reader.load`.
- **Exactness under the caller's context.** In the build, every operation is exact or runs under `_SUM_CONTEXT`: comparisons, `copy_negate`, the integer-arithmetic `_whole_cents`, and `_SUM_CONTEXT.add` with `Inexact`/`InvalidOperation`/`Overflow` trapped. In parse, `_from_cents` builds its value from an `as_tuple` and compares it with `Decimal(text)`. I found no ambient-context arithmetic. The EXTREME fixture really does need a 20-digit sum, so the `prec=6` test would catch a regression.
- **Eligibility.** Pad exclusion is exactly the Settled 1 rule (`reader.py:789`). The pad test asserts empty candidates in both pad legs, so dropping the filter would turn it red. Plugin entries, and `#`/`P`/`!` entries, are tested as included. A9c confirms that non-transaction directives carrying an ID are neither counted nor listed.
- **Bounds.** `_search_amount` refuses 0 and ±(2^63+1) on both construction and parse. `bool` and `float` are refused by `type(...) is not int`.
- **One load.** `_entries` is captured from the same `read()` load, only when the load is clean (`reader.py`, `_entries=tuple(entries) if clean else None`). A9b deletes the entry on disk and still finds it in two different requests.
- **Screen sign mapping, ID pattern** (`fullmatch`, a trailing-newline case is tested), **ledger-wide counts**, **round trip**: all checked, and I found no failing input.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): reader-existing-core

**Attacker-reachable inputs this diff touches: none directly.** `Reading.existing()` reads only the ledger load. The threat model treats that load as trusted once the reader's load guards pass, and it trusts the plugins the main file names (threat_model.md "Where untrusted input enters", item 4, and the "Trusted" list). The typed `ExistingRequest` will later carry OFX-derived amounts, currencies and dates (item 1). Today nothing outside the tests calls `existing()`, `parse_existing` or `serialise_existing`: `grep` finds no caller in `src/` beyond `contracts.py:1078-1082`. So no counterparty-controlled byte reaches this code yet. The patch writes nothing, imports `beancount` only inside `book/`, and starts no program.

## Findings

No finding. What I checked:

- **Money: no float, exact sums.** Net movements are added under a private `_SUM_CONTEXT` (`src/autobook/book/reader.py:760-769`), which traps `Inexact`, `InvalidOperation` and `Overflow`, so the caller's context cannot round a sum. Cents are computed with integer arithmetic (`reader.py:740-752`, `:818-821`). On parse, the check that a candidate's movement equals the search amount compares Decimals exactly, building the wanted value from the cents by digits and exponent (`src/autobook/contracts.py:430-434`, `:629-632`). It does not multiply text by 100 under the caller's context. That closes the case a context-rounded `Decimal(text) * 100` would have allowed (`"1000000.01"` passing as 100000000 cents at `prec=6`). The test runs the build at `prec=6` with ±2**63 (`tests/ledger/test_existing.py:397-414`). It also checks the refusals at 0 and at one past either bound on both construction and parse (`:428`).
- **Search bounds from OFX.** `_search_amount` refuses 0 and anything outside ±2**63 (`contracts.py:617-621`). Currency is matched against `_CURRENCY` and the window is validated (`contracts.py:246-252`). A malformed OFX-derived value raises when the request is constructed and never reaches the reader.
- **Ownership: only valid `autobook-id`s count as Autobook's.** `_autobook_id` accepts only a `str` that matches `PROPOSAL_ID` in full (`reader.py:802-804`; pattern `contracts.py:105`). Any other value is the user's, and its claim key is its content hash (`reader.py:834`). The ID count is ledger-wide, and a copied entry is never collapsed (`reader.py:228`, `:849-868`). That keeps a duplicated ID visible to #36's "resolves to more than one entry" check (High in the threat model).
- **Identity: never file and line.** The claim key and fingerprint come from `identity.content_hash` (`reader.py:832`, `:866`). Candidates carry no position. `ids` carries file and line only as information (`reader.py:241-249`). The rename `_number` → `number_text` in `identity.py:118` does not change the hash layout, so recorded hashes stay valid.
- **Eligibility and silent incompleteness.** The contract is built only from a clean load (`reader.py:225-226`, `:295`). The only exclusion is a transaction at a `pad` directive's `(filename, lineno)` (`reader.py:782-795`), as the brief's Settled 1 requires. A hand-written transaction cannot share a pad's position. Only the user's own trusted plugin could make an entry that does, and it is out of scope. One more trusted-plugin edge case: an entry with no `lineno` in its metadata and a valid ID raises `KeyError` at `reader.py:244`. That fails loudly, not silently, so it is not a finding.
- **Screen direction.** "debit" means a negative posting, as documented at `contracts.py:107-109`, and `reader.py:861` implements exactly that. Tests at `tests/ledger/test_existing.py:516-553` cover the opposite sign, the other currency, the window and an entry with no ID. A net of zero is excluded, as the brief's screen spec says.
- **Privacy.** `existing` carries ledger payee and narration in process only. The threat model now says so (`.oss-scanner/threat_model.md:463-465`). The T2 gate passed. Nothing in the diff logs, exports or sends the contract to a model. The error messages I checked (`reader.py:810`, `:878`, `:907`) quote numbers or type names, never payee or narration. Test data is synthetic.
- **Resource use.** Each search and screen window scans the loaded entries once, and content hashes are computed only for matching rows. The cost grows in proportion to the input.

The patch's own tests reach the security-relevant edges through the public API: invalid ID, duplicate ID, ±2**63, a low caller precision, pad exclusion, plugin entries, a single load, and parse refusals of float, bool and a mismatched fingerprint. All 49 fail without the fix (`gate-logs/C4-verify.log`). No friendly-path-only gap found.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by path for the two changed documentation files and the new test before sign-off. The brief records searches for the three source modules and three rejected attempts, and the supplied base commit has no history to corroborate coverage of the remaining paths (`brief.md:96`).
- [ ] C5 Causal adequacy — Keep valid plugin transactions available to matching. A clean load with an exact one-cent net raises `Inexact`, and another clean load fails to build the contract for an exact finite posting with a seven-digit exponent (`src/autobook/book/reader.py:806`, `src/autobook/contracts.py:117`).
- [ ] T5 Judgment — Correct the arithmetic test oracle. It expects `Inexact` for whole-cent postings, so the suite can pass while valid whole-cent matches are unavailable. Cover exact cancellation and finite decimal round-tripping from plugin transactions (`tests/ledger/test_existing.py:445`).
- [ ] Validation — fitness-to-purpose — Approve whether v1 provides the evidence #36 needs for duplicate prevention. Match candidates and transfer-screen occurrences must be complete enough for the downstream pipeline to make safe booking decisions (`docs/design/architecture/05-building-block-view.md:130`, `docs/design/architecture/05-building-block-view.md:139`).
- [ ] `src/autobook/contracts.py:507` and `:846`: `parse_existing` accepts a document whose `errors` list is not empty while its `ids`, `candidates` and `screen` are filled. **Failing case:** take `full_document(tmp_path)` from the test, set `document["errors"] = ["main.beancount:3: boom"]`, and `contracts.parse_existing(document)` returns a contract with no complaint. The brief's invariant ("A section is never silently incomplete: the contract is built only from a load with no errors", brief.md:38) holds on the reader side, because `reader.py:219` refuses an unclean load. But it does not hold on the wire path the contract exists for (fixtures, `--json`, a later `export --contract existing`). Parse already checks other cross-field rules (`ids`/`screen` counts, the fingerprint matching the hash, the searched movement), so this is the one invariant it skips. **Fix:** in `ExistingContract.__post_init__`, refuse a non-empty `errors`, or refuse any filled section when `errors` is not empty. Add a refusal row to `test_parse_refuses`. Since the reader never builds a contract that has errors, the field is always `()` in practice. If the human would rather drop the field than police it, re-tag this `[human]`.
- [ ] **Do cannot start, and the dependency that blocks it is not declared.** The brief says "On current main, C4-verify cannot run any test … Pytest exits 4 with 0 tests run … This harness fix must land before Do." The target confirms the premise: `pyproject.toml:158-161` has `--strict-markers` and declares only `live_paperless`, with no `applier`. But the same brief says "this child has no open prerequisite and runs in wave 0." It has no `Depends on` / `Stacks on` id for the harness fix, no issue number, and no owner beyond "human-owned". `engine/scripts/run-verify.sh` is not in the target, so this fix lands in another repo. As written, the bundle is either blocked with nothing tracking the blocker or "wave 0" is false. Name the harness issue/bundle as an explicit prerequisite, or say what Do should do if the gate is still broken.
- [ ] **The tracker record is missing, so the problem statement and the "Settled at Plan (human, 2026-12-15)" block cannot be checked against the thread.** There is no `notes.json` or `sources/` in the inputs. The brief rests on facts only the thread or the parent bundle can confirm: "#26 is closed", three rejected attempts in `results/issue_35/iteration-v1..v3`, "the `*`/`!` eligibility allowlist they used is rejected", and the human-settled eligibility and number rules. I could not confirm or refute any of these. Either the driver failed to stage the inputs, or the brief relies on context the bundle does not carry. A human should confirm the Settled block before Do treats it as binding.
- [ ] **The type of "net movement per account and currency" in a candidate is not defined, and it conflicts with Settled 2.** Settled 2 says "A cash amount is integer cents … Units, cost and price are exact decimal text." The contract says each candidate carries "its net movement per account and currency", meaning every account the entry touches, not just the searched one. That includes non-cash legs: a security leg of 1.5 shares, or a sub-cent FX leg. If the field is cents, those entries cannot be represented, and the reader would either drop a valid candidate (which breaks the invariant "every transaction a person wrote … is visible") or fail. If it is decimal text, the parse check "net movement in the searched account equals the search amount" compares text with an int. No criterion covers a candidate with a non-cash or sub-cent second leg. Pin the type and add a criterion for it.
- [ ] **The success criterion leaves parts of the invariant and Settled 1 untested.**
- [ ] **"Eligible entry" is used for `ids`/`screen` but defined only for transactions.** Settled 1 defines eligibility over transactions (pad position match versus flag). Yet `ids` lists "every eligible entry whose `autobook-id` metadata is a string matching …", and `screen` says "every eligible entry carrying a valid `autobook-id`". Nothing says whether an `autobook-id` on a non-transaction directive (`open`, `balance`, `custom`, `note`) is listed, ignored, or counted in the "ledger-wide count". This changes A5/A9 counts and the parse rule "every screen occurrence's ID appears in `ids`, with the same count". The bookmark slice (#238, `custom "autobook-reconciled"`, `tests/ledger/test_custom_bookmark.py:1-15`) makes `custom` directives in the owned file a realistic case. State "transactions only" (or the opposite) explicitly.
- [ ] **Net-movement arithmetic is not required to be exact.** The reader's own rule is "copy_negate and comparison are exact; arithmetic would round to the context" (`reader.py:667`), and loads run under a 28-digit context (`reader.py:253-262`). The brief requires summing postings per account and currency ("net movement", A3's −100 + 20), but it does not require exact summation. Settled 2 ("never rounded") covers units, cost and price text, not the sum. A sum near the A7 bound with many decimal places could round silently. Add "summed exactly (integer cents or exact Decimal context)" to the scope.
- [ ] **The threat-model citation is off and the scope covers two docs.** The brief cites `.oss-scanner/threat_model.md:451-452`, but the reader paragraph is `:451-457`, and it currently says the reader "emits the chart of accounts and the corpus". The brief also names `docs/design/architecture/14-threat-model.md` as a second file to change. Neither change is behavioural, but two doc files plus docstrings in two modules is review surface outside the "one logical fix". Confirm both doc edits are wanted in this child rather than in #36 (the first consumer).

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Keep valid plugin transactions available to matching. A clean load with an exact one-cent net raises `Inexact`, and another clean load fails to build the contract for an exact finite posting with a seven-digit exponent (`src/autobook/book/reader.py:806`, `src/autobook/contracts.py:117`).; T5 Judgment — Correct the arithmetic test oracle. It expects `Inexact` for whole-cent postings, so the suite can pass while valid whole-cent matches are unavailable. Cover exact cancellation and finite decimal round-tripping from plugin transactions (`tests/ledger/test_existing.py:445`).; `src/autobook/contracts.py:507` and `:846`: `parse_existing` accepts a document whose `errors` list is not empty while its `ids`, `candidates` and `screen` are filled. **Failing case:** take `full_document(tmp_path)` from the test, set `document["errors"] = ["main.beancount:3: boom"]`, and `contracts.parse_existing(document)` returns a contract with no complaint. The brief's invariant ("A section is never silently incomplete: the contract is built only from a load with no errors", brief.md:38) holds on the reader side, because `reader.py:219` refuses an unclean load. But it does not hold on the wire path the contract exists for (fixtures, `--json`, a later `export --contract existing`). Parse already checks other cross-field rules (`ids`/`screen` counts, the fingerprint matching the hash, the searched movement), so this is the one invariant it skips. **Fix:** in `ExistingContract.__post_init__`, refuse a non-empty `errors`, or refuse any filled section when `errors` is not empty. Add a refusal row to `test_parse_refuses`. Since the reader never builds a contract that has errors, the field is always `()` in practice. If the human would rather drop the field than police it, re-tag this `[human]`.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
