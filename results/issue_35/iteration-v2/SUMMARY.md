# Result — issue 35 / reader-existing-contract

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The reader emits a versioned `existing` contract (proposal 0005 §4.4). From one load of the ledger, the pipeline gets: every Autobook ID with its file, line and entry; claim-blind exact-amount match candidates for each search it asks for; the raw evidence the §7 amount-independent screen and the §18.1 settlement screen need; the root-name options, the loaded files with their SHA-256, and the load errors. The reader decides no claims and no origins.
- Success criterion: A new test module builds synthetic ledgers in `tmp_path` and proves all of the following through the reader's public API on the target branch: (1) a ledger with one hand-written entry and one entry carrying a valid `autobook-id` (`^AB-[0-9A-HJKMNP-TV-Z]{26}$`), both moving the source account by the same amount and currency inside the window, yields both as candidates for that search. The Autobook entry's claim key is its `autobook-id`; the hand-written entry's is its content hash (`autobook.book.identity.content_hash`). Each candidate carries its content hash and review fingerprint. The Autobook ID is listed once, with its file, line and entry. (2) Adding unrelated lines above both entries changes the Autobook entry's `line` in `ids`, and changes neither entry's content hash nor claim key. Candidates carry no position (§4.4 gives file and line to `ids` only). (3) An entry with the same number in another currency, or outside the window, or whose *net* movement in the account differs (−100 and +20 in the account), is not a candidate. (4) An `autobook-id` value that does not match the pattern is the user's: the entry's claim key is its content hash and it is not in the ID list. (5) Two entries carrying the same valid `autobook-id` both appear, each with a ledger-wide count of 2. (6) The trade-evidence flag is set by each of §18.1's five branches on its own: a posting moving a passed-in clearing account (one active, one retired); three or more postings with one on a passed-in settlement account; a posting held at cost; a posting, with no cost or price, in a commodity the ledger declares as a security (`isin:`, `ofx-secid:` or `security: TRUE`); a priced posting whose two currencies are not both passed-in known currencies. It is clear for a plain two-posting cash entry, for a three-posting entry on no settlement account, and for a priced posting between two known currencies. (7) Settlement-window evidence for a passed-in settlement account includes an entry at a different amount. (8) `parse(serialise(c)) == c` holds for the contract, and parse refuses an unknown version and a float amount. (9) A ledger with a load error still reports its errors, files and root names, and refuses to build the contract, as `coa`/`corpus` do. (10) The `screen` section for a window `(account, currency, sign, from, to)`: two entries carrying the same valid `autobook-id` that both move the account in that sign and currency appear as two occurrences, each with count 2. A movement of the opposite sign, one in another currency, one outside the window, and one in an entry with no valid `autobook-id` are absent. An occurrence at an amount unequal to any search is present (the screen is amount-independent). (11) Eligibility: a loader-generated transaction (a `pad` producing a `P` entry that moves the account by exactly the search amount) is no candidate and is absent from `screen` and `settlement`. A `!` entry the user wrote is a candidate, with flag `!` carried.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The `existing` contract in `src/autobook/contracts.py` (dataclasses, `parse_existing`/`serialise_existing`/JSON helpers, same rules as `coa`/`corpus`: no float, no bool for numbers, no missing or unknown field, a version constant). The reader in `src/autobook/book/reader.py` builds it from the same single load that `read()` performs, for a typed request the caller passes in (see Design). Module docstrings that say "`existing` arrives with the matcher" are updated. / out of scope: any pipeline use of the contract (the `match_existing` search and claims are #36; the correlator is #7; trade and settlement screens are #127); `autobook export --contract existing` (no command-line source of search windows exists yet; see Open questions); bookmarks (`custom "autobook-reconciled"`, §11.3), which the reader does not yet collect and which only the writer (step 5) creates; staging; any write.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — 0 tests ran with the fix applied (pytest exit 1), so the green leg asserted nothing — the test is skipped, deselected (a
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: docs/design/architecture/14-threat-model.md src/autobook/b
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #35’s version 1 `existing` contract, which supplies the pipeline with ledger IDs, match candidates, and transfer and settlement evidence from one Beancount load.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the merged and closed/rejected history for the changed documentation and new test path so earlier decisions carry forward. The brief records the reader and contract path search, and the supplied target has one base commit (`brief.md:21`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed and test module retained, all 76 cases collected and failed at call time on missing feature APIs (`tests/ledger/test_existing.py:19`, `tests/ledger/test_existing.py:101`). |
| C3 Change | NEEDS-HUMAN | Approve the version 1 contract for its downstream consumers and decide whether the ID entry projection is sufficient for idempotency. Tags, links, and posting flags affect the fingerprint but are unavailable as fields in the projected entry (`src/autobook/book/reader.py:898`, `src/autobook/book/identity.py:70`, `src/autobook/book/identity.py:85`). |
| C4 Verification (red→green) | PASS | Direct pytest on real Beancount 3.2.3 confirmed 76 red → 76 green. The frozen verifier ran zero tests because its selector used an undefined `applier` marker, so the wrapper has yet to produce red→green evidence (`pyproject.toml:155`, `gate-logs/C4-verify.log:11`). |
| C5 Causal adequacy | PASS | On reader-generated output, exact net amount and currency constrain matches while both independent screens retain evidence at other amounts and copied IDs remain visible, so matching does not consume evidence that another line needs (`src/autobook/book/reader.py:780`, `src/autobook/book/reader.py:811`, `tests/ledger/test_existing.py:469`, `tests/ledger/test_existing.py:535`). |
| T1 Structure | PASS | Existing callers retain the same constructor requirements, equality, and repr. The new request uses the snapshot already acquired by the reader and keeps the ledger library behind the existing boundary (`src/autobook/book/reader.py:207`, `src/autobook/book/reader.py:223`, `tests/ledger/test_existing.py:760`). |
| T2 Shape | PASS | Both threat models cover private ledger text, and the new evidence stays in process with no path to CLI output or a remote model in this patch (`.oss-scanner/threat_model.md:458`, `docs/design/architecture/14-threat-model.md:102`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Real loader tests exercised error refusal, included-file attribution, and reuse of the loaded snapshot after the ledger file changed, covering the runtime risks introduced by the reader change (`tests/ledger/test_existing.py:313`, `tests/ledger/test_existing.py:749`, `tests/ledger/test_existing.py:760`). |
| T4 Contribution | N/A | Check intentionally runs before the PR description and commit message are drafted. The contribution gate records the deferral and re-runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Reject internally inconsistent evidence and noncanonical account paths so consumers can rely on the same entry and account across sections. The parser accepted an unrelated screen fingerprint and a candidate at the wrong amount, and the reader accepted a joined account as a single component (`src/autobook/contracts.py:489`, `src/autobook/contracts.py:584`, `src/autobook/contracts.py:721`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether version 1 supplies enough evidence for #36, #7, and #127, and assign and link bookmark validation to #36 and #38 before the first bookmark can be written. Otherwise a reconciled entry could be offered to match again (`docs/design/architecture/05-building-block-view.md:166`, `AGENTS.md:339`, `brief.md:71`). |

### Verification evidence

- The independent diff check confirmed the supplied target carried the bundle. I retained the untracked test module and ran `python3 -m pytest -q tests/ledger/test_existing.py` with the production patch stashed, then with it restored. The red leg reached missing symbols including `Search` and `Reading.existing`. With the patch restored, I separately reproduced pytest exit 4 with `-m 'not applier'`. The wrapper’s summary says exit 1, but its captured host output says exit 4 and shows the marker error. The patch was restored and passed the reverse-apply check (`tests/ledger/test_existing.py:101`, `tests/ledger/test_existing.py:127`, `gate-logs/C4-verify.log:10`).
- The frozen `nox` gate reported 2,408 passes. My rerun passed format, lint, types, licences, spelling, and docs. Its test session passed 2,308 cases and recorded one failure and 99 setup errors, all in the unchanged Paperless tests when opening loopback sockets. The same socket error reproduced before the fix. The supplied brief names no external dependency for this contract (`gate-logs/C4-ci.log:101`, `tests/test_paperless.py:115`, `brief.md:18`).
- Host collection found 2,423 tests. Docker access was unavailable locally. The frozen test-environment gate built the book image and collected 2,420 tests successfully (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- I independently checked the reader and both threat-model files in the patch. The frozen scanner gate confirms the architectural threat-model update. The scanner-facing summary also records in-process use and the transaction eligibility rule (`.oss-scanner/threat_model.md:458`, `gate-logs/T2-threat-model.log:10`).

### Contract probes

- From a synthetic reader-generated document, changing the screen occurrence fingerprint to 64 zeroes while keeping its ID entry intact still parsed. Changing the echoed search from −4,290 to −4,291 cents also parsed and retained the −4,290-cent candidate. These contradictions can pass through fixtures into matching or approval tests (`src/autobook/contracts.py:489`, `src/autobook/contracts.py:589`, `tests/ledger/test_existing.py:576`).
- A typed search with `("Aktiva:Girokonto",)` returned both expected candidates, but its echoed account differed from their movement account `("Aktiva", "Girokonto")`. A consumer joining on the typed path could miss the movement. The architecture requires path components (`src/autobook/book/reader.py:804`, `src/autobook/contracts.py:721`, `docs/design/architecture/05-building-block-view.md:97`).
- A synthetic ID-bearing transaction loaded with tag `paid`, link `ticket`, and posting flag `!`. All three affect the content hash, and the ID entry’s serialized fields omit them. That is the concrete scope decision behind C3 (`src/autobook/book/identity.py:70`, `src/autobook/book/identity.py:85`, `src/autobook/contracts.py:1111`).

### Prior art

The brief records the merged work (#133, #138, #139, #26) and the absence of closed-unmerged work for the reader, contracts, and identity paths. I inspected the supplied base by all six affected paths. Its single synthetic commit and lack of remote history leave the closed/rejected check independently unconfirmed. The brief’s recorded search does not cover `.oss-scanner/threat_model.md`, the two changed architecture chapters, or `tests/ledger/test_existing.py` (`brief.md:21`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 35, reader `existing` contract (iteration 2)

**Evidence re-run.** The frozen C4-verify gate is `unverifiable`. Its log (`gate-logs/C4-verify.log`) shows pytest exit 4: `Unknown marker(s) in '-m' expression: applier`. The harness passes `-m 'not applier'`, but the target registers only `live_paperless` under `--strict-markers` (`target/pyproject.toml:158-161`). That is a harness/config mismatch, not a defect in the fix.

I re-ran the proof myself in a venv in my sandbox (beancount 3.2.3, Python 3.14):
- **Green:** `tests/ledger/test_existing.py` gives 76 passed against `$PDCA_TARGET`.
- **Red:** I reverted `src/autobook/book/reader.py` and `src/autobook/contracts.py` to `HEAD` in a sandbox copy. All 76 tests fail, each with `AttributeError` at call time (`contracts.Search`, `serialise_existing`, `Reading.existing`, …), not with an import or collection error.
- **Production path:** the tests go through `reader.read(...).existing(...)`, not a re-implementation.
- **CI:** `gate-logs/C4-ci.log:46` shows the module ran inside the full gate (2408 passed).

The red→green claim stands.

**Iteration-1 findings rechecked; all four are fixed:**
- A zero-amount search is refused (`contracts.py` `Search.__post_init__`).
- A zero clearing posting no longer sets the flag (`src/autobook/book/reader.py:878`).
- A fingerprint that differs from the content hash is refused.
- Large whole-cent amounts round-trip through `line_cents`.

The `.oss-scanner/threat_model.md:458-467` entry now describes `existing`.

## Findings

- NEEDS-HUMAN [human] — A user-written transaction with a flag other than `*` or `!` is invisible to every section (`src/autobook/book/reader.py:783`, `src/autobook/contracts.py:112`). Beancount accepts `?`, `#`, `%` and `&` as transaction flags, and its loader never generates any of them (`beancount/core/flags.py` lists only P/S/T/C/M plus `*`/`!`).
  - **Reproduced:** the ledger holds `*` entry `AB-01JZ8M3Q6T5W9X2C4V7B1N0PKD` plus a copy with the same ID flagged `?` (and again with `#`, `%`, `&`). It loads with no errors. The contract lists the ID with `count == 1`, and the screen occurrence also has count 1.
  - **Consequences:** a copied entry looks like the only one, which is the property `contracts.py:585` says must never happen (§18.1). If the user flags the *only* Autobook entry `?`, its ID disappears from `ids`. That is the rubric's *Idempotency* "missing entry silently re-created" path once #36/#38 consume `ids`. A hand-written `?` entry for the same bank movement is also no candidate, so the line gets classified and created a second time (*Double-booking*).
  - **Why `[human]`:** the brief settles eligibility as "flag `*` or `!`". The builder followed it, but the brief's own stated intent is "transactions someone wrote in a ledger file", and that intent is better served by excluding the loader's flags (P, S, T, C, U, M) than by allowing two. At minimum, `ids`/`count` arguably should count every transaction that carries the ID, whatever its flag.
- NEEDS-HUMAN [impl] — The settlement branch of the trade-evidence flag still counts a posting that moves nothing (`src/autobook/book/reader.py:880`). Iteration 1 fixed exactly this for the clearing branch (`:878`, `_moves`) but not here.
  - **Reproduced:** an ordinary −42.90 EUR split to Lebensmittel 30.00 and Gebühren 12.90, plus `Aktiva:Broker:Verrechnung 0.00 EUR`, gets `trade_evidence=True`. That sends a valid match to manual review.
  - **Fix:** require `_moves(posting)` on the settlement posting (or decide in a test that a zero leg counts), and add the case next to the zero-clearing test.
- Not a refutation: two non-zero clearing postings that cancel out (+5/−5 EUR) set the flag, and a sub-account of a clearing account (`Aktiva:Broker:Clearing:Sub`) does not. Both match a literal reading of §18.1 ("a posting moves a passed-in clearing account", exact account names), so I don't raise them.
- Unwarranted gate claim: `check-gates.json` reports `"overall": "pass"` while the gating C4-verify row is `unverifiable`. The harness, not the reviewer, produced that, and my re-run supplies the missing red→green. I score it as an evidence gap that is now closed, not as a defect in the fix. The `applier` marker mismatch in the verify script should be fixed separately.

I also tried and failed to break:
- the exact-sum net movement (`_EXACT` context, no zero-start exponent drift)
- currency-scoped matching
- inclusive windows
- the loader-`P` exclusion
- ledger-wide counts within `*`/`!`
- `NetMovement.amount_cents` coherence on parse
- `ExistingContract` count cross-checks
- the `_entries` field mirroring `_loaded` (`reader.py:211`)
- refusal on a load error (`reader.py:223-227`)
- `@@` total-priced postings between known currencies (correctly clear)
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 35 / reader-existing-contract

**Attacker-reachable inputs this diff touches:** ledger file content, through the reader's clean load (threat model, *Where untrusted input enters* item 4: the ledger's other writers and accidental edits, plus counterparty text that is already in payee and narration); and the typed `ExistingRequest`, which a future pipeline will fill from OFX amounts, currencies and dates (item 1, indirectly). Nothing in the pipeline calls `Reading.existing` yet, and no command prints or parses the contract (`.oss-scanner/threat_model.md:458-467`, as patched). So every finding below can only happen once #36/#7/#127 use the contract.

## Findings

- NEEDS-HUMAN [human] — **High once consumed (double-booking / identity uniqueness); accident, not attacker; unconfirmed, because Beancount is not installed in this sandbox.**
  - **Where:** `src/autobook/book/reader.py` `_existing` (patch hunk `@@ -685,6 +720,231 @@`, the `written = [...] if ... entry.flag in ENTRY_FLAGS` filter) together with `src/autobook/contracts.py` `ENTRY_FLAGS = ("*", "!")`.
  - **The rule:** eligibility treats every flag other than `*`/`!` as loader-generated. As far as I know, Beancount's lexer also accepts other flags that a user can write by hand: `#`, `?`, `%`, `&` and the capital letters `P S T C U R M`. Beancount books such an entry like any other transaction.
  - **Who controls the input:** the user, or any of the ledger's other writers, by writing or changing a flag in a ledger file.
  - **What goes wrong:**
    - (a) A hand-written entry `2026-03-04 ? "synthetic shop"` with `Aktiva:Girokonto -42.90 EUR` is in no `candidates`, `screen` or `settlement` section. The −42.90 EUR line from the bank statement then finds no match and is proposed as a create, so the movement is booked twice.
    - (b) A copy of an Autobook entry whose flag was edited to `#` keeps its `autobook-id` but is left out of `counts`. The surviving entry then reports `count == 1`. That defeats "a copied entry must never look like the only one" (`contracts.py` `ExistingContract.__post_init__`) and the threat model's "identity must resolve to exactly one entry in the whole ledger" (`.oss-scanner/threat_model.md:713-717`).
  - **Why this needs a decision:** the brief settled `*`/`!` eligibility at Plan, so changing the rule moves a decided boundary. One option is to tell loader-generated entries apart by their origin (a `meta["filename"]` that is one of `Reading.files`) instead of by their flag. Another is to count IDs ledger-wide over every `data.Transaction` even where the other sections filter.
  - **Reproducer** (needs Beancount): add `spend("odd", flag="?")` and `spend("copy", autobook_id=ID_A, flag="#")` next to `spend("booked", autobook_id=ID_A)` in `tests/ledger/test_existing.py`. Then assert that the `?` entry is no candidate and that `ids` reports `count == 1` for `ID_A`, while the ledger holds two entries carrying that ID.

## Checked, no finding

- **Money:** sums use an exact context (`_EXACT`, Inexact trapped). `line_cents` gates on exponent before any arithmetic, and the line range matches the statement source. Units, cost and price are carried as `str(Decimal)` text, and parse refuses floats and bools (test `int-flag`; round-trip tests). No float on any path.
- **Zero search (carry-forward):** `Search.__post_init__` refuses `amount_cents == 0`. Test `test_a_line_of_zero_cannot_claim_an_entry_that_cancels_out` covers it, together with the `zero-amount` and `zero-search` parse cases.
- **Clearing leg of zero (carry-forward):** `_trade_evidence` now requires `_moves(posting)`. This is pinned by the `clearing-leg-of-zero` case.
- **Currency:** both candidates and screen key on `(account, currency)`, so there is no match on the number alone. Test (3) covers another currency.
- **`autobook-id`:** only a string that fully matches `PROPOSAL_ID` counts. Any other value is the user's, and the claim key falls back to the content hash (test `test_another_value_of_autobook_id_is_the_users`). Memo or narration text cannot forge an ID, because the ID is read from metadata only.
- **Identity:** `identity.content_hash` is used, not `hash_entry`. Candidates carry no file or line. Test `test_lines_added_above_move_the_entry_but_not_its_identity` pins that adding lines above an entry changes neither hash nor claim key.
- **Load errors:** `existing()` refuses when the load reported errors. `_entries` is only set on a clean load and is `repr=False`/`compare=False`.
- **Privacy:**
  - Payee and narration stay in process. No `ContractError` message quotes payee, narration or file text (`_text` names only the type).
  - `LedgerEntry`'s default `repr` does include payee and narration. That matches the existing `CorpusRow.raw_memo`, so it is not new debt.
  - The threat-model update now covers the contract (`.oss-scanner/threat_model.md:458-467`, chapter 14 row).
  - The fixtures are synthetic: placeholder ISIN `XS0000000000`, made-up IDs and accounts.
- **Boundary:** `beancount` imports are added only in `src/autobook/book/reader.py`. `contracts.py` stays standard-library only.
- **Resource use:**
  - Parse bounds the exponent (`_MAX_EXPONENT`) before any `scaleb`, so `"0E-999999999"` is refused cheaply.
  - The reader scans each window over the entries posting to its account: O(searches × entries in that account), with no date index. That is bounded by input size and is not a finding today.
- **Gates:** C4-ci shows `tests/ledger/test_existing.py` passing (2408 passed). C4-verify is UNVERIFIABLE because of an unknown `applier` marker in the harness's `-m` expression (`gate-logs/C4-verify.log`). That is a harness configuration issue, not a security finding, and the red leg is unproven.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the merged and closed/rejected history for the changed documentation and new test path so earlier decisions carry forward. The brief records the reader and contract path search, and the supplied target has one base commit (`brief.md:21`).
- [ ] C3 Change — Approve the version 1 contract for its downstream consumers and decide whether the ID entry projection is sufficient for idempotency. Tags, links, and posting flags affect the fingerprint but are unavailable as fields in the projected entry (`src/autobook/book/reader.py:898`, `src/autobook/book/identity.py:70`, `src/autobook/book/identity.py:85`).
- [ ] T5 Judgment — Reject internally inconsistent evidence and noncanonical account paths so consumers can rely on the same entry and account across sections. The parser accepted an unrelated screen fingerprint and a candidate at the wrong amount, and the reader accepted a joined account as a single component (`src/autobook/contracts.py:489`, `src/autobook/contracts.py:584`, `src/autobook/contracts.py:721`).
- [ ] Validation — fitness-to-purpose — Decide whether version 1 supplies enough evidence for #36, #7, and #127, and assign and link bookmark validation to #36 and #38 before the first bookmark can be written. Otherwise a reconciled entry could be offered to match again (`docs/design/architecture/05-building-block-view.md:166`, `AGENTS.md:339`, `brief.md:71`).
- [ ] A user-written transaction with a flag other than `*` or `!` is invisible to every section (`src/autobook/book/reader.py:783`, `src/autobook/contracts.py:112`). Beancount accepts `?`, `#`, `%` and `&` as transaction flags, and its loader never generates any of them (`beancount/core/flags.py` lists only P/S/T/C/M plus `*`/`!`).
- [ ] The settlement branch of the trade-evidence flag still counts a posting that moves nothing (`src/autobook/book/reader.py:880`). Iteration 1 fixed exactly this for the clearing branch (`:878`, `_moves`) but not here.
- [ ] **High once consumed (double-booking / identity uniqueness); accident, not attacker; unconfirmed, because Beancount is not installed in this sandbox.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — 0 tests ran with the fix applied (pytest exit 1), so the green leg asserted nothing — the test is skipped, deselected (a
- [ ] external dependency: verify-markers — C4-verify's pytest selector names a marker this target does not register, so C4 ran 0 tests; the red→green evidence below comes from the target's own nox runner
- [ ] **Criterion (2) cannot be tested against the contract as designed.** It says "Adding unrelated lines above the hand-written entry changes its reported line". The design gives file and line only to `ids` entries, which are Autobook entries carrying a valid `autobook-id`. The candidate field list (brief, Design, `candidates`: claim key, content hash, fingerprint, date, flag, payee, narration, postings, net movement, trade flag) has no file or line. So the hand-written entry has no "reported line" anywhere in the contract. Do will either invent a line field on candidates, which is unplanned contract surface, or weaken the assertion. The planner should pick one: add `file`/`line` to candidates, or rewrite (2) as "content hash and claim key unchanged", which is what the issue's *Done when* asks for.
- [ ] **No criterion covers the `screen` section, and its request cannot express "own sign".** Criteria (1)–(9) cover `ids`, `candidates`, `settlement`, the round trip and load errors. None of them checks `screen`. That is the whole §7 amount-independent payload, which the issue's update calls out ("the raw movements per searched account, in that account's sign and currency, as a list of occurrences with each ID's ledger-wide count"). Also, the screen request is `(account, currency, date_from, date_to)`, with no sign. Yet the contract promises "every movement in that account's own sign" (brief, Design `screen`; 0005 §4.4 at `sources/0005-beancount-ledger.md:303`, "in each searched account's own sign and currency … a credit in the destination of a debit line"). The reader cannot filter by a sign it is never given. The brief should either add a sign (or the line's direction) to the screen request, or state that the reader returns both signs. It should also add a criterion with red→green coverage: two occurrences of one copied ID are not collapsed, a wrong-sign or non-Autobook entry is excluded, and the ledger-wide count is right. As written, a Do that ships an empty or wrong `screen` passes every gate.
- [ ] **The trade-evidence flag is promised "exactly as §18.1 defines it", but the stated inputs cannot compute §18.1, and criterion (6) tests only 2 of its 5 branches.** §18.1 *What other lines may not take* (`sources/0005-beancount-ledger.md:3556-3567`) also needs:
- [ ] **The brief never says which transactions are eligible to be candidates.** It says "every transaction whose net movement … equals the amount" and never defines the flag scope. Beancount's loader produces transactions nobody booked: padding `P`, summarisation `S`, transfers `T`, conversions `C` and unrealised `U` (the reader's own comment at `reader.py:101-104`). There are also unconfirmed `!` entries. A pad-generated `P` transaction moving the source account by exactly the line amount would become a match candidate. Matching against it would leave the bank movement booked nowhere. The brief should either state the rule (for example, exclude loader-generated flags, and decide on `!`) or record it as an Open question. A criterion should pin whichever choice is made.
- [ ] **The brief freezes v1 of the contract without the bookmark rule that §8.2 makes part of candidate eligibility.** §8.2 says candidates are "dated after the source account's **bookmark** in that currency … An entry on or before the bookmark … is never a new candidate" (`sources/0005-beancount-ledger.md:1430-1432`; also AGENTS.md *Ledger leads*). The brief puts bookmarks out of scope. That is fine today, because only the writer (step 5) creates them. But it also records "the request shape above … is version 1" as *Settled at Plan*. That leaves #36 with no way to apply the bookmark rule: neither the reader nor the contract carries bookmarks. The brief should either list a follow-up, with an issue id, that adds bookmarks to `existing` (with the version bump it implies), or say explicitly that #36 must not ship without it. Otherwise #36, which depends on this bundle, inherits the gap silently.
- [ ] **A small hidden change to the shape of the `Reading` type.** The design keeps the loaded entries privately on `Reading`, which is `@dataclass(frozen=True)` at `reader.py:163`, "the way it keeps `_loaded`". The brief says the shape of `read()` is unchanged. That holds only if the new field has a default, `repr=False` and `compare=False` like `_loaded` (`reader.py:183`). Otherwise `Reading` equality and repr start covering the whole entry list. Today only `read()` builds `Reading` (`reader.py:214`), so the risk is low. It is still worth naming in the brief, so that Check can confirm the field is not a positional field without a default.
- [ ] **A transaction the user wrote with a flag other than `*` or `!` is silently left out of every section, so its movement can be booked twice.** The cause is the allowlist at `src/autobook/book/reader.py:769`, together with `src/autobook/contracts.py:111-112`. Beancount's lexer accepts any of `! & # ? % P S T C U R M` as a transaction flag. I probed the reader with a ledger holding `2026-03-02 # "x"` (and in turn `?`, `%`, `&`, `M`, `R`), moving `Aktiva:Girokonto` by `-42.90 EUR`:
- [ ] **High once #36 consumes it (double-booking); latent today.** `src/autobook/contracts.py:112` (`ENTRY_FLAGS = ("*", "!")`), used at `src/autobook/book/reader.py:770-774`. The rule decides "someone wrote this" by the entry's flag, and a hand-written flag can say otherwise. The ledger's other writers (the user, an editor, Fava) control the flag. Beancount 3.2.3 loads hand-written transactions with flags such as `#`, `?` and `P` without error. I checked this with a synthetic ledger: `2024-01-05 # "Shop" "x"` / `Assets:Bank -10.00 EUR` / `Expenses:Food 10.00 EUR`. That load succeeds, and the entry is then missing from `ids`, `candidates`, `screen` and `settlement`. Once #36 runs `match_existing` on this contract, a statement line for that movement finds no candidate and is created again: the movement is booked twice. The same goes for an Autobook-created entry the user re-flags `#` or `?` (Fava lets users flag entries freely): it drops out of `ids`, which the idempotency and read-back steps will look up by ID. Going the other way, a pad's `P` entry carries the pad directive's own `filename`/`lineno` (checked), so the flag is the only marker. A hand-written `P` therefore cannot be told apart from a loader entry. A transaction a plugin generates with flag `*` (forecast-style) is eligible, although nobody wrote it. The brief settles eligibility as `*`/`!`, so this needs a human decision. Options:
- [ ] external dependency: a C4 verify script that runs against this target's pytest config. `engine/scripts/run-verify.sh:209` passes `-m "not applier and not live_paperless"`. The target registers only `live_paperless` and sets `--strict-markers` (`pyproject.toml`, `[tool.pytest.ini_options]`). So pytest stops with `Unknown marker(s) in '-m' expression: applier`, and the gate reports `PDCA-UNVERIFIABLE: 0 tests ran`. **C4 gave no evidence for this bundle.** It would fail the same way for any bundle on this base.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Reject internally inconsistent evidence and noncanonical account paths so consumers can rely on the same entry and account across sections. The parser accepted an unrelated screen fingerprint and a candidate at the wrong amount, and the reader accepted a joined account as a single component (`src/autobook/contracts.py:489`, `src/autobook/contracts.py:584`, `src/autobook/contracts.py:721`).; The settlement branch of the trade-evidence flag still counts a posting that moves nothing (`src/autobook/book/reader.py:880`). Iteration 1 fixed exactly this for the clearing branch (`:878`, `_moves`) but not here.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
