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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (71 of 71 failed), green with it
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

Review Autobook’s read-only `existing` v1 contract, which supplies the ledger evidence future statement matching needs to avoid duplicate bookings.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by path for the new regression file and both documentation edits — the brief records merged and closed/rejected work for the three source files, while the supplied one-commit target cannot settle the remaining paths (`brief.md:96`, `tests/ledger/test_existing.py:1`, `.oss-scanner/threat_model.md:461`, `docs/design/architecture/05-building-block-view.md:120`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, all 71 cases collected and failed at the missing public API, establishing the expected pre-fix failure for this new contract (`tests/ledger/test_existing.py:81`, `tests/ledger/test_existing.py:98`, `gate-logs/C4-verify.log:3553`). |
| C3 Change | PASS | The patch stays within the approved reader and wire-contract slice and documents the shipped boundary. Claim handling, settlement evidence, bookmarks, CLI export and ledger writes are outside this slice (`src/autobook/book/reader.py:220`, `docs/design/architecture/05-building-block-view.md:174`, `brief.md:73`). |
| C4 Verification (red→green) | PASS | The independent stash/pop run went from 71 failures to 71 passes, and all 336 selected tests passed with the patch restored. Frozen CI passed 2,463 tests and the container collected 2,475 (`tests/ledger/test_existing.py:142`, `gate-logs/C4-verify.log:3554`, `gate-logs/C4-ci.log:103`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve matching evidence for clean plugin loads — a posting with a `CostSpec` aborts the entire request, and one zero posting with a sufficiently fine scale exhausts memory while summing an exact one-cent movement (`src/autobook/book/reader.py:831`, `src/autobook/book/reader.py:899`, `src/autobook/book/identity.py:109`). |
| T1 Structure | PASS | The reader retains ownership of the Beancount snapshot, while the pipeline-facing types are usable without importing the ledger backend (`src/autobook/book/reader.py:207`, `src/autobook/contracts.py:27`, `tests/test_import_boundary.py:1`). |
| T2 Shape | PASS | The explicit wire version and shape checks protect IDs, fingerprints and exact amount text, and the threat model records the in-process flow of payee and narration (`src/autobook/contracts.py:428`, `src/autobook/contracts.py:887`, `.oss-scanner/threat_model.md:461`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The rerun confirmed that two requests still see the original transaction after the ledger file changes, and a failed load remains diagnosable while contract creation refuses it (`tests/ledger/test_existing.py:693`, `tests/ledger/test_existing.py:825`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive PR opener and tracker checks run at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Cover both clean-load failures through the public API — the plugin tests use postings without a cost, and the large-exponent test puts its finest values in accounts that do not sum them with cash (`tests/ledger/test_existing.py:366`, `tests/ledger/test_existing.py:401`, `tests/ledger/test_existing.py:555`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the v1 evidence is sufficient for the downstream matcher’s duplicate-booking decisions — #36 will rely on these identities and occurrences when it adopts the contract (`brief.md:8`, `brief.md:44`, `docs/design/architecture/05-building-block-view.md:135`). |

## Observed clean-load failures

- A plugin added a balanced transaction with a valid Autobook ID, `-10.00 EUR` in the searched account, and a `+10.00 EUR` posting with `CostSpec(Decimal("1"), None, "EUR", None, None, False)`. Beancount 3.2.3 returned `Reading.errors == ()`. `Reading.existing` raised `TypeError: cost: expected a booked Cost, got CostSpec`. The same fixture with a booked `Cost` returned one ID, one candidate and one screen occurrence (`src/autobook/book/reader.py:241`, `src/autobook/book/reader.py:899`).
- A plugin added `-0.01 EUR` in the searched account, `+0.01 EUR` in the offset account and an automatically marked zero posting in the searched account. With a 128 MiB memory limit, `0E-100` produced one candidate and one debit occurrence. With `0E-10000000000`, the load still reported no errors, but `Reading.existing` raised `MemoryError`. The units and the exact net of `-0.01 EUR` are each representable (`src/autobook/book/reader.py:758`, `src/autobook/book/reader.py:820`).

The local reruns used Python 3.13 and Beancount 3.2.3. Whitespace, changed-file lint and formatting, typos, documentation checks, licence-checker tests and the threat-model path check were rerun locally. The pinned full CI, installed-distribution licence scan and container collection are supported by the frozen outputs. Docker socket access was denied in the review sandbox (`gate-logs/C4-ci.log:103`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:133`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: reader-existing-core (iteration 4)

I attacked three things: the red→green evidence, the fix itself (with probes and single mutations), and the reviewer's claims. Only one finding needs a human. The rest are refutation attempts that failed, listed so the human can see what was tried.

## Finding a human must adjudicate

- NEEDS-HUMAN [impl] — `src/autobook/book/reader.py:241-247` and `:922-926` → `src/autobook/contracts.py:301` (`ExistingAmount.__post_init__` → `_currency`, regex at `contracts.py:147`).
  - **What breaks.** A clean load can still abort the whole `existing` request because of one plugin transaction. That is the class the human ruled on in iteration 3: a plugin's balanced transaction, with a value Beancount's types allow, must not abort the request.
  - **Why.** `ids` is built for every eligible transaction that has a valid ID, whatever the request asks. Each posting goes through `ExistingAmount`, and its currency must match the hand-written-ledger regex `_CURRENCY`. Beancount's `Amount.currency` accepts any `str`, and the load does not check a plugin's currency spelling.
  - **Failing case** (reproduced against `$PDCA_TARGET` src with Beancount 3.2.3):
    - A plugin adds a balanced transaction dated `2025-01-02` with `autobook-id: "AB-0123456789ABCDEFGHJKMNPQRS"` and postings `Aktiva:Girokonto -5.00 eur` / `Ausgaben:Lebensmittel 5.00 eur`.
    - The ledger also has a hand-written `2026-03-02` entry, `Aktiva:Girokonto -10.00 EUR`.
    - `reader.read(...)` is clean (`errors == ()`, and `coa()` builds).
    - `reading.existing(ExistingRequest((ExistingSearch(GIRO, "EUR", -1000, 2026-03-01, 2026-03-31),), ()))` raises `ContractError("currency: not a currency name: 'eur'")`. The March hand-written match is therefore never offered, even though the plugin entry is outside the window and in another currency.
  - **Same class elsewhere.** The other contract checks on carried values can do the same. One is a plugin account component that `_account` refuses (see `contracts.py:625-633`).
  - **Fix.** The previous round's fix for flag and narration is the precedent: carry the entry as loaded. Either check an entry's currency as non-empty text rather than against `_CURRENCY` (the request's own `ExistingSearch.currency` can stay strict), or decide explicitly that a refusal is wanted and document it in ch.5 §5.1. Add a clean-load plugin regression either way.
  - **Likelihood.** Low, since a plugin writing a lowercase commodity is unusual. If the human considers the iteration-3 ruling limited to flag and narration, re-tag this `[human]`.

## Refutation attempts that did not land (no action needed)

- **Red→green evidence holds.** I built a sandbox venv with Beancount 3.2.3 and pytest and re-ran `tests/ledger/test_existing.py`:
  - Patched target: 71 passed.
  - Pre-fix `reader.py`, `identity.py` and `contracts.py` (taken from `HEAD`): 71 failed. Every failure is `AttributeError` for a missing `ExistingSearch`, `ScreenWindow` or `Reading.existing`, as the brief's Falsifiability section expects.
  - The test module imports only modules that already exist and calls `Reading.existing`, the production path. It is not a re-implementation. `gate-logs/C4-verify.log` matches.
- **Mutation probes** (on a sandbox copy):
  - These mutants were each killed by at least one test:
    - dropping the pad filter (`reader.py:783`);
    - a plain `+` instead of `_SUM_CONTEXT.add` (`:820`);
    - a strict candidate window;
    - unsorted tags;
    - claim key always the hash;
    - removing the claim-key-listed check, the screen-count check or the fingerprint check;
    - `* 100` instead of the exact compare;
    - `< 2**63` as the upper bound;
    - removing the `:` check;
    - removing the screen's `moved == 0` skip.
  - Two mutants survived, both trivial and not raised:
    - `type(value) is int` → `isinstance` in `_meta_line` (`reader.py:808`), which only matters for a `bool` line number;
    - removing the duplicate-`net_movements` refusal (`contracts.py:439`), which the reader cannot produce because it builds from a dict.
- **Exact sum at extreme exponents** (`reader.py:763`). `_SUM_CONTEXT.add(1E+999999999999999999, 1)` raises `MemoryError`. But a plugin carrying such a number, or one tiny enough to need that many digits (`1E-999999999999999999`), never yields a clean load: Beancount's own `infer_tolerances` raises `InvalidOperation` inside `reader._load` (`reader.py:348`). That behaviour is pre-existing, not from this diff. Exponents that do load (about ±10^6) sum in milliseconds. Not a refutation.
- **Screen sign.** `debit` means a negative posting. That is stated at `contracts.py` (`ScreenSign` comment) and in ch.5 §5.1, and pinned by `test_only_a_non_zero_posting_moves_an_account`, so it is consistent.
- **Identity change** (`identity.py`, flag/narration may be null). No other `src/` caller of `content_hash`/`encode` relies on it raising. Every previously hashable entry encodes byte-identically, so not bumping `ENCODING` is warranted.
- **Rubric surfaces touched:**
  - *Double-booking*: searches are keyed by currency, candidates carry no file or line, and the result is claim-blind.
  - *Idempotency*: the ID pattern matches `review_file.py:60`.
  - *Boundary*: `beancount` is imported only in `book/`.
  - *Privacy*: the threat model now names payee and narration crossing in process.
  - I found no violations.
- **Verdict claims.** `check-gates.json` reports C4 pass on green evidence I could reproduce. I found no claim there that is unwarranted.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — reader-existing-core

**Attacker-reachable inputs this diff touches:** the ledger as loaded (untrusted-input item 4: other writers and plugin-added entries, plus counterparty memo text that ends up in ledger payee/narration) reaches the new `Reading.existing()` (`src/autobook/book/reader.py:220`). The `existing` wire document reaches `parse_existing` (`src/autobook/contracts.py`). Nothing reads that document yet: the patch adds no CLI flag, no `--json` output and no pipeline caller. There is no OFX, review-file, paperless, model-adapter or staging surface, and nothing is written.

## Findings

No finding at any severity on the threat model's scale. What I checked, and why it holds:

- **Double booking through a missed candidate (High class), `reader.py:783-795`.** Eligibility leaves out a transaction only when a `pad` in the same load has its exact `(filename, lineno)`. Every other transaction is listed whatever its flag, including ones a plugin adds. A hand-written entry cannot share a pad's line, and a pad that carries an `autobook-id` does not leak its generated `P` entry into `ids` or `screen` (test at `tests/ledger/test_existing.py:316`). The one way to hide an entry is a user plugin that adds a `pad` and transactions at the same synthetic position. That plugin is trusted configuration (threat model, item 4), so this is not a finding.
- **A value that is not Autobook's ID treated as Autobook's (Idempotency class), `reader.py:815`.** The check is `isinstance(str)` plus `PROPOSAL_ID.fullmatch`, so a trailing newline, a lowercase ID, a prefix, an excluded letter `I` and an integer value all fall to the user. Each case is tested (`test_existing.py:251-274`). On the wire side, `ExistingContract.__post_init__` refuses a candidate whose `claim_key` is an ID unless `ids` lists that same entry under it (`contracts.py:546`). So a parsed document cannot give a hand-written entry an ID it does not carry. The opposite case (an ID-bearing entry sent with a hash claim key) cannot be refused at parse: a hand-written copy of an Autobook entry without its metadata legitimately has the same `ExistingEntry` and hash. I confirmed with a synthetic document that parse accepts it, and judged that correct.
- **Money through a float, or rounding (High class).** Numbers travel as decimal text checked by `_DECIMAL_TEXT` and built under a fixed trapping context (`contracts.py:660`). Search amounts are integers with `bool` refused. Comparisons go through `decimal_cents`, which is exact in any context. The net sum uses `_SUM_CONTEXT` with `Inexact` and `Rounded` trapped (`reader.py:763`). No float appears anywhere.
- **Resource exhaustion from the ledger, `reader.py:763`.** `_SUM_CONTEXT` has `prec=MAX_PREC`. The worst sum a clean load allows is bounded by the load context (`Emax=999999`, `reader.py:321`): `1E+999999` plus a subnormal near `1E-1000026`. That sum is about 2,000,027 digits, and I measured it at 3 ms. It is bounded, and it needs a deliberately pathological trusted ledger. Not a finding.
- **Incomplete contract (load-errors rule).** `existing()` refuses unless the load was clean (`reader.py:220`), and parse refuses a non-empty `errors` (`contracts.py:530`). A plugin entry that cannot be encoded (a `CostSpec`, `reader.py:905`; missing units; a currency of `None`) raises for the whole request. It fails closed, so no section is silently missing an entry.
- **Privacy.** `existing` carries ledger payee and narration in process only, and the threat-model paragraph is updated to say so (`.oss-scanner/threat_model.md:462-464`). The new error messages quote only types, field names, IDs, currencies and decimal text truncated to 40 characters (`contracts.py:660`). None quotes a payee or narration. The fixtures in `tests/ledger/test_existing.py` are synthetic: German placeholder narrations, and no IBAN, real merchant or credential.
- **Boundary.** `beancount` is imported only under `src/autobook/book/`. `contracts.py` stays standard-library only (I imported it without Beancount installed). No program is started.
- **Tests cover the adversarial cases.** Malformed IDs, padding entries carrying an ID, plugin entries with no flag or narration, out-of-range and zero search amounts, exponents `Decimal` cannot hold (with traps on and off), and parse refusals are all covered. The round's C4-verify log shows 71 of 71 tests red without the fix and green with it.

No `NEEDS-HUMAN` items.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by path for the new regression file and both documentation edits — the brief records merged and closed/rejected work for the three source files, while the supplied one-commit target cannot settle the remaining paths (`brief.md:96`, `tests/ledger/test_existing.py:1`, `.oss-scanner/threat_model.md:461`, `docs/design/architecture/05-building-block-view.md:120`).
- [ ] C5 Causal adequacy — Preserve matching evidence for clean plugin loads — a posting with a `CostSpec` aborts the entire request, and one zero posting with a sufficiently fine scale exhausts memory while summing an exact one-cent movement (`src/autobook/book/reader.py:831`, `src/autobook/book/reader.py:899`, `src/autobook/book/identity.py:109`).
- [ ] T5 Judgment — Cover both clean-load failures through the public API — the plugin tests use postings without a cost, and the large-exponent test puts its finest values in accounts that do not sum them with cash (`tests/ledger/test_existing.py:366`, `tests/ledger/test_existing.py:401`, `tests/ledger/test_existing.py:555`).
- [ ] Validation — fitness-to-purpose — Confirm that the v1 evidence is sufficient for the downstream matcher’s duplicate-booking decisions — #36 will rely on these identities and occurrences when it adopts the contract (`brief.md:8`, `brief.md:44`, `docs/design/architecture/05-building-block-view.md:135`).
- [ ] `src/autobook/book/reader.py:241-247` and `:922-926` → `src/autobook/contracts.py:301` (`ExistingAmount.__post_init__` → `_currency`, regex at `contracts.py:147`).
- [ ] **Do cannot start, and the dependency that blocks it is not declared.** The brief says "On current main, C4-verify cannot run any test … Pytest exits 4 with 0 tests run … This harness fix must land before Do." The target confirms the premise: `pyproject.toml:158-161` has `--strict-markers` and declares only `live_paperless`, with no `applier`. But the same brief says "this child has no open prerequisite and runs in wave 0." It has no `Depends on` / `Stacks on` id for the harness fix, no issue number, and no owner beyond "human-owned". `engine/scripts/run-verify.sh` is not in the target, so this fix lands in another repo. As written, the bundle is either blocked with nothing tracking the blocker or "wave 0" is false. Name the harness issue/bundle as an explicit prerequisite, or say what Do should do if the gate is still broken.
- [ ] **The tracker record is missing, so the problem statement and the "Settled at Plan (human, 2026-12-15)" block cannot be checked against the thread.** There is no `notes.json` or `sources/` in the inputs. The brief rests on facts only the thread or the parent bundle can confirm: "#26 is closed", three rejected attempts in `results/issue_35/iteration-v1..v3`, "the `*`/`!` eligibility allowlist they used is rejected", and the human-settled eligibility and number rules. I could not confirm or refute any of these. Either the driver failed to stage the inputs, or the brief relies on context the bundle does not carry. A human should confirm the Settled block before Do treats it as binding.
- [ ] **The type of "net movement per account and currency" in a candidate is not defined, and it conflicts with Settled 2.** Settled 2 says "A cash amount is integer cents … Units, cost and price are exact decimal text." The contract says each candidate carries "its net movement per account and currency", meaning every account the entry touches, not just the searched one. That includes non-cash legs: a security leg of 1.5 shares, or a sub-cent FX leg. If the field is cents, those entries cannot be represented, and the reader would either drop a valid candidate (which breaks the invariant "every transaction a person wrote … is visible") or fail. If it is decimal text, the parse check "net movement in the searched account equals the search amount" compares text with an int. No criterion covers a candidate with a non-cash or sub-cent second leg. Pin the type and add a criterion for it.
- [ ] **The success criterion leaves parts of the invariant and Settled 1 untested.**
- [ ] **"Eligible entry" is used for `ids`/`screen` but defined only for transactions.** Settled 1 defines eligibility over transactions (pad position match versus flag). Yet `ids` lists "every eligible entry whose `autobook-id` metadata is a string matching …", and `screen` says "every eligible entry carrying a valid `autobook-id`". Nothing says whether an `autobook-id` on a non-transaction directive (`open`, `balance`, `custom`, `note`) is listed, ignored, or counted in the "ledger-wide count". This changes A5/A9 counts and the parse rule "every screen occurrence's ID appears in `ids`, with the same count". The bookmark slice (#238, `custom "autobook-reconciled"`, `tests/ledger/test_custom_bookmark.py:1-15`) makes `custom` directives in the owned file a realistic case. State "transactions only" (or the opposite) explicitly.
- [ ] **Net-movement arithmetic is not required to be exact.** The reader's own rule is "copy_negate and comparison are exact; arithmetic would round to the context" (`reader.py:667`), and loads run under a 28-digit context (`reader.py:253-262`). The brief requires summing postings per account and currency ("net movement", A3's −100 + 20), but it does not require exact summation. Settled 2 ("never rounded") covers units, cost and price text, not the sum. A sum near the A7 bound with many decimal places could round silently. Add "summed exactly (integer cents or exact Decimal context)" to the scope.
- [ ] **The threat-model citation is off and the scope covers two docs.** The brief cites `.oss-scanner/threat_model.md:451-452`, but the reader paragraph is `:451-457`, and it currently says the reader "emits the chart of accounts and the corpus". The brief also names `docs/design/architecture/14-threat-model.md` as a second file to change. Neither change is behavioural, but two doc files plus docstrings in two modules is review surface outside the "one logical fix". Confirm both doc edits are wanted in this child rather than in #36 (the first consumer).
- [ ] size backstop — this slice is behaving oversized: 3 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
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
- Iteration delta (if iterating): Human keeps the slice as one (size backstop override from round 3 stands; do not split, do not switch to beanquery — BQL would not fix the conversion-side failures and its sum() rounds at 28 digits). Fix only the round-4 clean-load findings, all the same class as the round-3 ruling (a plugin's balanced transaction on a clean load must not abort the whole `existing` request): 1. Carry plugin values as Beancount loaded them: an entry's currency (and account components) are checked as non-empty text, not against the hand-written `_CURRENCY`/`_account` rules (contracts.py:147, :301, :625-633); the request's own `ExistingSearch.currency` stays strict. Regression: plugin entry with `eur` outside the window/currency does not hide a matching hand-written EUR entry. 2. Bound the exact-sum context (reader.py `_SUM_CONTEXT`, ~:763/:820): a finite precision (e.g. 100 digits) with Inexact/Rounded trapped, so a pathological exponent (zero posting `0E-10000000000` in the searched account) yields a clean error or exact result, never MemoryError. Regression through the public API with the fine-scale value summed with cash in the same account. 3. CostSpec on a plugin posting (reader.py ~:899-926): either carry it (or omit the unbooked cost) so the request still succeeds, or refuse it deliberately and document that in ch.5 §5.1 — Do picks, states which in build-notes, and adds a clean-load regression with a CostSpec posting either way. No other scope changes.
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
