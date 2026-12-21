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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (67 of 67 failed), green with it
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

Review the version 1 `existing` contract, which gives the pipeline matching and duplicate-screening evidence from a single clean Beancount load.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Complete the prior-art check for the two changed documentation files and the new test file — the brief records merged, closed and rejected work for the reader, identity and contract sources, and the path-scoped target history contains only the synthetic base (`brief.md:96`, `docs/design/architecture/05-building-block-view.md:120`, `.oss-scanner/threat_model.md:464`, `tests/ledger/test_existing.py:1`). |
| C2 Reproduction (red pre-fix) | PASS | With the tracked changes stashed, all 67 tests reached their bodies and failed because the request types or reader API were absent (`tests/ledger/test_existing.py:87`, `tests/ledger/test_existing.py:95`, `tests/ledger/test_existing.py:103`). |
| C3 Change | PASS | The change stays within the read-only snapshot and its versioned wire contract, with the architecture documentation required for a contract change (`src/autobook/book/reader.py:220`, `docs/design/architecture/05-building-block-view.md:82`). |
| C4 Verification (red→green) | PASS | The independent run reproduced 67 failures before the fix and 67 passes after restoration. Frozen CI records 2,459 passes, including the loopback tests the reviewer sandbox could not run (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:103`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep matching available for clean plugin loads — a single balanced transaction with an unset flag or narration aborts the entire request, with or without an Autobook ID (`src/autobook/book/reader.py:247`, `src/autobook/book/reader.py:845`, `src/autobook/contracts.py:354`, `src/autobook/book/identity.py:75`). |
| T1 Structure | PASS | Synthetic ledgers and local test plugins exercise the public reader through Beancount, including reuse of the loaded snapshot after the ledger file changes (`tests/ledger/test_existing.py:69`, `tests/ledger/test_existing.py:340`, `tests/ledger/test_existing.py:630`). |
| T2 Shape | PASS | Version and field validation support the wire contract, the import-boundary scanner passed, and the threat model records the in-process payee and narration exposure (`src/autobook/contracts.py:881`, `tests/test_import_boundary.py:46`, `.oss-scanner/threat_model.md:464`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The bundle ran against Beancount 3.2.3, and a host environment with only project runtime dependencies plus the test runner collected 2,471 tests, matching the frozen Docker collection (`tests/ledger/test_existing.py:412`, `gate-logs/C4-testenv-collect.log:41`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and the substantive audit runs again at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add clean-load regressions with each field unset and assert listing, matching, screening and round-trip behavior — the current plugin fixture always supplies both strings and misses the request-wide failure (`tests/ledger/test_existing.py:367`, `tests/ledger/test_existing.py:397`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that #36 can use the version 1 candidate and screen evidence for safe matching and duplicate prevention once the separate bookmark and settlement prerequisites are in place (`docs/design/architecture/05-building-block-view.md:135`, `docs/design/architecture/05-building-block-view.md:143`, `brief.md:42`). |

I reproduced the plugin defect on the patched target with Beancount 3.2.3. In the synthetic plugin fixture, I set the flag and narration to `None` in separate runs and searched the balanced −10.00 EUR bank leg. In all four combinations of field and ID presence, `Reading.errors` was empty. With the ID, projecting the entry raised `ContractError`. Without it, hashing the matching entry raised `TypeError`. Both exceptions identified the unset field (`tests/ledger/test_existing.py:367`, `src/autobook/book/reader.py:882`, `src/autobook/book/identity.py:132`).

The local `nox -s gate` re-run passed formatting, lint, types, licences, spelling and docs. Its test session passed 2,359 tests and hit 100 loopback socket permission errors in `tests/test_paperless.py`. The frozen CI log records a full pass. The reviewer sandbox also denied access to the Docker socket, so image collection is grounded in the frozen log and corroborated by the host collection (`tests/test_paperless.py:115`, `tests/test_paperless.py:787`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-ci.log:133`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — reader-existing-core (iteration 3)

**The evidence.** I re-ran the green leg myself: `tests/ledger/test_existing.py` gives 67 passed against the patched `$PDCA_TARGET`, with beancount 3.2.3 in a scratch venv. For the red leg I read `gate-logs/C4-verify.log`. All 67 tests fail on `AttributeError` (no `contracts.ExistingSearch`, no `Reading.existing`), and they fail inside the test bodies, not at import. So the red→green is real. It runs through the production path, `reader.read()` → `Reading.existing()` → `contracts.parse_existing` (`src/autobook/book/reader.py:220`), not through a copy of it. C4-ci (`nox -s gate`) passes in its log.

**Mutation attack.** On a scratch copy of the target I applied 21 single-line mutations. 18 were killed, including these:
- removing the pad exclusion (`reader.py`, `_existing_rows`);
- summing in the caller's context instead of `_SUM_CONTEXT` (`reader.py:831`);
- dropping the ID pattern;
- strict `<` date bounds in both the search and the screen (the round-2 finding, now covered);
- dropping the screen's zero test;
- excluding every `P`-flagged transaction;
- each of the cross-field parse checks (ids count, screen-in-ids, claim key listed, searched amount, `:` in a component, the ±2^63 bound);
- dropping tags or posting flags.

Three survived.

- NEEDS-HUMAN [impl] — `src/autobook/contracts.py:339` (`ExistingPosting.moves`) and `tests/ledger/test_existing.py:571-588`. Settled 4 says "define it once, here", because child-2's evidence relies on it, but the test does not pin the definition. **Failing case:** change `Decimal(self.units.number) != 0` to `> 0`, and all 67 tests still pass. The only entry under test has both `+100.00` and `-100.00` in `Aktiva:Girokonto`, so the positive leg alone satisfies `found.moves(GIRO)`. An ordinary debit (one `-10.00 EUR` posting in the account) would then report "does not move", and nothing would catch it. **Fix:** in that test (or the A1 one), add an entry with a single negative posting in the searched account and assert `entry.moves(GIRO)`.
- `src/autobook/book/reader.py:911` (`label=cost.label`). Replacing it with `label=None` survives. Settled 3 / A8 require the entry as loaded to carry every field the content hash covers, and the cost label is one of them. The A3b cost leg (`tests/ledger/test_existing.py:225`, `1.5 ACME {64.00 EUR}`) has no label. This is a minor test gap and the code is correct, so I am not tagging it. It could be closed with a one-word change, a `{64.00 EUR, "lot-1"}` cost in that fixture.
- `src/autobook/contracts.py:432` (`Candidate` refuses an account/currency listed twice in `net_movements`). Removing the check survives, because no parse-refusal row exercises it. The brief's A10 list does not require this check, so it is informational only.

**Fix attacks I could not land:**
- **Pad position collision.** A hand-written transaction cannot share a `(filename, lineno)` with a `pad`, since there is one directive per line, and plugin positions are covered by the parametrised `with_plugin` cases.
- **Caller-context dependence.** With a caller context of `prec=3, Emax=5`, `Decimal("1E+10")` construction and the `decimal_cents` comparison are still exact.
- **Snapshot paths.** `ids[].file` could have pointed at a snapshot temp path. It does not: the snapshot is held in memory and `meta["filename"]` is the real path (`reader.py:473-480`).
- **Other `Reading` constructors.** There are none besides `read()` (`reader.py:281`).
- **Round-1 and round-2 carry-forwards** (non-empty `errors`, unrepresentable exponent text, inclusive screen bounds): each now has a refusal or a boundary test, and the mutation probe confirms it is killed.

**Note, not tagged (contrived and plugin-only):**
- **Huge exponents.** `_SUM_CONTEXT` (`reader.py:771`) uses `MAX_PREC`. Summing two postings whose exponents lie far beyond the default context, such as `1E+999999999999999999` and `1E-999999999999999999`, raises `MemoryError` rather than `TypeError`/`ContractError`, and `existing()` aborts for the whole load. No ledger file can spell such a number. A plugin computing under the default context is bounded at about ±10^6 exponent, and I checked that `1E+999999` + `1E-1000026` sums in 3 ms to 2,000,027 characters of exact text. Only a plugin that builds a `Decimal` from text or a tuple can reach this. I do not consider it worth another round, given the protocol's "do not iterate review rounds chasing silence".

**The verdict.** The only reviewer-level claim I would challenge is that the "moves" rule (Settled 4) is proven. It is implemented correctly, but its test cannot tell `!= 0` from `> 0`. Beyond that, I attempted to refute the eligibility rule, exact summation, one-load building, transactions-only counting and the parse refusals, and could not.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): reader-existing-core

**Untrusted inputs this diff touches:** the ledger's own text, as other writers leave it: hand-written entries, `autobook-id` metadata values and `pad` directives (threat model, *Where untrusted input enters* item 4: "The ledger's other writers"). It also touches the entries a plugin named by the main file adds; the threat model trusts that plugin as the user's own configuration. Separately, an `existing` JSON document reaching `parse_existing`/`existing_from_json` is a wire path only: no caller in `src/` uses it yet, and `export` does not print it.

**Verdict: no finding.** The patch only reads. It writes nothing to the ledger, staging or a log, sends nothing to a model, and links no document. Most of the rubric therefore does not apply: ledger writes, documents, model adapter, admission, writer lock. I checked the surfaces this patch does touch:

- **Who owns an ID** (*Idempotency*: "a value that does not match the proposal-ID pattern treated as Autobook's").
  - `src/autobook/book/reader.py:820-822` (`_autobook_id`) accepts only a `str` that `PROPOSAL_ID.fullmatch`es. The pattern `src/autobook/contracts.py:107` is unanchored, so it relies on `fullmatch`. That is used at both call sites (`reader.py:822`, `contracts.py` `_proposal_id`). A value like `AB-…\n` or `xAB-…` is the user's.
  - Synthetic probe: `autobook-id: "AB-01ARZ3NDEKTSV4RRFFQ69G5FAVX"`, 27 characters, is not listed in `ids`, and its claim key is the content hash. Test A4 covers this.
- **IDs on other directives** (A9c). `_existing_rows` (`reader.py:784-795`) keeps only `data.Transaction`. The `Counter` at `reader.py:229` counts over those rows. So an `open` or `custom` directive carrying a copied ID cannot raise an ID's count, or hide or forge an occurrence.
- **Leaving out the loader's pad entries** (`reader.py:790-795`).
  - It is keyed on `(filename, lineno)` equal to a `pad` directive's position. A hand-written transaction cannot share a pad's file and line, so ledger text cannot use this to hide a real entry from matching, which would lead to a duplicate create.
  - Only a plugin can forge a pad's position, and the plugin is trusted.
  - A plugin entry with no position (`None, None`) is never excluded, because every pad has a file.
- **Money exactness** (*Money*).
  - No float appears anywhere in the diff, test file included: amounts in the test are strings or ledger text.
  - Net movements are summed under a fixed `_SUM_CONTEXT` that traps `Inexact`/`Rounded` (`reader.py:762-772`).
  - The search amount is built exactly by `decimal_cents` (`contracts.py` near `_decimal_text`). It is compared to the sum as a `Decimal`, never multiplied or rounded in the caller's context.
  - `bool` is refused as an amount (`_search_amount`, `type(value) is not int`).
  - The ±2^63 bounds are inclusive, matching the OFX parser's range.
- **Matching uses amount *and* currency, on the searched account** (*Double-booking*). `_candidates` keys on `(account, currency)` (`reader.py:836-841`). The parse-side check in `SearchResult.__post_init__` compares account, currency and exact amount together. A candidate set is never narrowed or picked from, so the reader "never guesses".
- **Resource use from ledger text.**
  - The exact sum at `MAX_PREC` grows only with the spread between a number's exponents.
  - Beancount's number grammar has no exponent. A large exponent from arithmetic needs roughly one ledger character per digit, so memory stays proportional to the input. Only a trusted plugin can produce larger exponents.
  - On the wire path, `_decimal_text` refuses text `Decimal` cannot hold, under a fixed trapping context (`contracts.py` `_decimal_text`, the previous round's finding). It caps the quoted text at 40 characters.
- **Privacy.**
  - `existing` carries ledger payee and narration in process only. The threat-model paragraph is updated to say so (`.oss-scanner/threat_model.md:463-465`, the T2 gate passed).
  - No `ContractError` message quotes a payee, narration, tag or link. `_text` reports only the type (`contracts.py:582-587`). The values that are quoted are a currency, an ID, an account component (only on parse) and a truncated number.
  - The test data is synthetic (`Aktiva:Girokonto`, `ACME`, made-up IDs). It contains no IBAN and no real-looking counterparty.
- **Boundary.** `beancount` is imported only in `src/autobook/book/reader.py`. `contracts.py` adds only `decimal` and `collections`, both standard library.
- **Test coverage of the reachable cases.** The test covers the cases ledger text can reach:
  - an invalid-pattern ID (A4);
  - a copied ID (A5, A9);
  - IDs on non-transactions (A9c);
  - a pad producing the exact amount (A6);
  - a currency mismatch (A3);
  - a sub-cent movement that is never a candidate (A7);
  - a load error refusing the build (A10).

  C4-verify passes: 67 of 67 tests fail without the fix and pass with it.

No NEEDS-HUMAN items from the security lens.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Complete the prior-art check for the two changed documentation files and the new test file — the brief records merged, closed and rejected work for the reader, identity and contract sources, and the path-scoped target history contains only the synthetic base (`brief.md:96`, `docs/design/architecture/05-building-block-view.md:120`, `.oss-scanner/threat_model.md:464`, `tests/ledger/test_existing.py:1`).
- [ ] C5 Causal adequacy — Keep matching available for clean plugin loads — a single balanced transaction with an unset flag or narration aborts the entire request, with or without an Autobook ID (`src/autobook/book/reader.py:247`, `src/autobook/book/reader.py:845`, `src/autobook/contracts.py:354`, `src/autobook/book/identity.py:75`).
- [ ] T5 Judgment — Add clean-load regressions with each field unset and assert listing, matching, screening and round-trip behavior — the current plugin fixture always supplies both strings and misses the request-wide failure (`tests/ledger/test_existing.py:367`, `tests/ledger/test_existing.py:397`).
- [ ] Validation — fitness-to-purpose — Confirm that #36 can use the version 1 candidate and screen evidence for safe matching and duplicate prevention once the separate bookmark and settlement prerequisites are in place (`docs/design/architecture/05-building-block-view.md:135`, `docs/design/architecture/05-building-block-view.md:143`, `brief.md:42`).
- [ ] `src/autobook/contracts.py:339` (`ExistingPosting.moves`) and `tests/ledger/test_existing.py:571-588`. Settled 4 says "define it once, here", because child-2's evidence relies on it, but the test does not pin the definition. **Failing case:** change `Decimal(self.units.number) != 0` to `> 0`, and all 67 tests still pass. The only entry under test has both `+100.00` and `-100.00` in `Aktiva:Girokonto`, so the positive leg alone satisfies `found.moves(GIRO)`. An ordinary debit (one `-10.00 EUR` posting in the account) would then report "does not move", and nothing would catch it. **Fix:** in that test (or the A1 one), add an entry with a single negative posting in the searched account and assert `entry.moves(GIRO)`.
- [ ] **Do cannot start, and the dependency that blocks it is not declared.** The brief says "On current main, C4-verify cannot run any test … Pytest exits 4 with 0 tests run … This harness fix must land before Do." The target confirms the premise: `pyproject.toml:158-161` has `--strict-markers` and declares only `live_paperless`, with no `applier`. But the same brief says "this child has no open prerequisite and runs in wave 0." It has no `Depends on` / `Stacks on` id for the harness fix, no issue number, and no owner beyond "human-owned". `engine/scripts/run-verify.sh` is not in the target, so this fix lands in another repo. As written, the bundle is either blocked with nothing tracking the blocker or "wave 0" is false. Name the harness issue/bundle as an explicit prerequisite, or say what Do should do if the gate is still broken.
- [ ] **The tracker record is missing, so the problem statement and the "Settled at Plan (human, 2026-12-15)" block cannot be checked against the thread.** There is no `notes.json` or `sources/` in the inputs. The brief rests on facts only the thread or the parent bundle can confirm: "#26 is closed", three rejected attempts in `results/issue_35/iteration-v1..v3`, "the `*`/`!` eligibility allowlist they used is rejected", and the human-settled eligibility and number rules. I could not confirm or refute any of these. Either the driver failed to stage the inputs, or the brief relies on context the bundle does not carry. A human should confirm the Settled block before Do treats it as binding.
- [ ] **The type of "net movement per account and currency" in a candidate is not defined, and it conflicts with Settled 2.** Settled 2 says "A cash amount is integer cents … Units, cost and price are exact decimal text." The contract says each candidate carries "its net movement per account and currency", meaning every account the entry touches, not just the searched one. That includes non-cash legs: a security leg of 1.5 shares, or a sub-cent FX leg. If the field is cents, those entries cannot be represented, and the reader would either drop a valid candidate (which breaks the invariant "every transaction a person wrote … is visible") or fail. If it is decimal text, the parse check "net movement in the searched account equals the search amount" compares text with an int. No criterion covers a candidate with a non-cash or sub-cent second leg. Pin the type and add a criterion for it.
- [ ] **The success criterion leaves parts of the invariant and Settled 1 untested.**
- [ ] **"Eligible entry" is used for `ids`/`screen` but defined only for transactions.** Settled 1 defines eligibility over transactions (pad position match versus flag). Yet `ids` lists "every eligible entry whose `autobook-id` metadata is a string matching …", and `screen` says "every eligible entry carrying a valid `autobook-id`". Nothing says whether an `autobook-id` on a non-transaction directive (`open`, `balance`, `custom`, `note`) is listed, ignored, or counted in the "ledger-wide count". This changes A5/A9 counts and the parse rule "every screen occurrence's ID appears in `ids`, with the same count". The bookmark slice (#238, `custom "autobook-reconciled"`, `tests/ledger/test_custom_bookmark.py:1-15`) makes `custom` directives in the owned file a realistic case. State "transactions only" (or the opposite) explicitly.
- [ ] **Net-movement arithmetic is not required to be exact.** The reader's own rule is "copy_negate and comparison are exact; arithmetic would round to the context" (`reader.py:667`), and loads run under a 28-digit context (`reader.py:253-262`). The brief requires summing postings per account and currency ("net movement", A3's −100 + 20), but it does not require exact summation. Settled 2 ("never rounded") covers units, cost and price text, not the sum. A sum near the A7 bound with many decimal places could round silently. Add "summed exactly (integer cents or exact Decimal context)" to the scope.
- [ ] **The threat-model citation is off and the scope covers two docs.** The brief cites `.oss-scanner/threat_model.md:451-452`, but the reader paragraph is `:451-457`, and it currently says the reader "emits the chart of accounts and the corpus". The brief also names `docs/design/architecture/14-threat-model.md` as a second file to change. Neither change is behavioural, but two doc files plus docstrings in two modules is review surface outside the "one logical fix". Confirm both doc edits are wanted in this child rather than in #36 (the first consumer).
- [ ] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [ ] C1 Spec — Confirm prior art by path for the two changed documentation files and the new test before sign-off. The brief records searches for the three source modules and three rejected attempts, and the supplied base commit has no history to corroborate coverage of the remaining paths (`brief.md:96`).
- [ ] C1 Spec — Confirm prior-art coverage for the changed architecture, threat model and test paths before freezing the wire format. The brief records merged and closed/rejected work for the three source paths and summarizes the rejected parent attempts. The single-commit target cannot settle the remaining path checks (`brief.md:96`, `docs/design/architecture/05-building-block-view.md:120`, `.oss-scanner/threat_model.md:464`, `tests/ledger/test_existing.py:147`).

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
- Iteration delta (if iterating): Human overrode the size backstop: the slice stays as one; do not re-plan or split it. Fix the two remaining findings in this round: - C5/T5: a clean load where a plugin adds a balanced transaction with an unset flag or narration must not abort the whole `existing` request (reader.py `_existing_entry`, contracts.py ExistingEntry). Add clean-load regressions with each field unset, asserting listing, matching, screening and round-trip. - Pin `ExistingPosting.moves` (contracts.py:339): add an entry with a single negative posting in the searched account and assert it moves, so `!= 0` vs `> 0` is distinguished. Optional, small: give the A3b cost leg a label (e.g. {64.00 EUR, "lot-1"}) so `label=cost.label` is pinned.
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
