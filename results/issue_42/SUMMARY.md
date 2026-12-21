# Result — issue 42 / rules-file-and-precedence

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: A user-owned TOML rules file with a strict loader, and a deterministic rule engine that classifies one row through the full precedence order (creditor-ID → document-keyed (an empty seat) → ambiguity flag (forces `?`) → memo pattern → kNN → LLM (an empty seat)). Its result says the proposed account or split postings, the `method`, the `rule_id`, and whether the row **may be pre-marked**. Split templates sum exactly or fail the row. A conflict report shows, over historical rows, where two rules or two tiers disagree. `kind: trade` rules parse and resolve to their settlement source's active clearing account.
- Success criterion: On synthetic rules files, corpora and coa contracts, `tests/test_rules.py` shows all of the following:
  - (1) **A flagged merchant is never pre-marked.** With `ambiguity_flags = ["PAYPAL"]`, a row whose token is `PAYPAL .VENDORX` is not pre-markable. This holds when a memo-pattern rule matches it, when only an accepting kNN result would decide it, and when both do; the proposed account may still be shown. A tier-1 creditor-ID rule matching the same row **does** decide it and may pre-mark it (a tier above the flag).
  - (2) **Precedence.** Where a tier-1 and a tier-4 rule both match one row with different targets, tier 1 decides (`method = rule`, its `rule_id`). Where only a tier-4 rule and an accepting kNN result exist, the rule decides. Where no rule matches, an accepting kNN result decides with `method = knn` and no `rule_id`. A rejecting kNN result with no rule yields a queued row with no `method`. **Within one tier, only the matching rules of the highest `priority` present count**: if they disagree on the target, the row is queued and the result names their rule ids, never a memo; lower-priority matches are ignored. A case with two tier-4 rules at the default priority and different targets queues, exactly as `mining.apply_candidates` does (`mining.py:409-413`); a case where the same two rules differ in priority is decided by the higher one.
  - (3) **Splits.** A split template whose fixed postings plus remainder sum to the line's amount yields every posting in integer cents, the source posting first with the ledger sign. A template with only fixed postings that do not sum to the line's amount **fails the row** (queued, reason names the rule id). So does one whose fixed postings exceed the amount (negative remainder). A split template on a kNN or LLM result is impossible by construction.
  - (4) **Cross-tier conflict report.** Over a synthetic corpus, a row matched by a creditor-ID rule targeting A and by a memo-pattern rule targeting B is reported as a conflict between the two rule ids, with counts. The report contains no memo, token, creditor ID or amount.
  - (5) **`auto: false`** proposes but never pre-marks. So does a rule whose id is in the engine's optional **not-`auto` input**, a set of rule ids the caller wants treated as `auto: false` whatever the file says. That input is what #179's staleness feeds, and an empty set changes nothing. A rule whose target is not open on the row's date, or whose currency the account's `open` does not allow, queues the row. So does a rule (or kNN result) whose destination is the row's own source account (0005 §12).
  - (6) **Strict loading.** (`rule_pattern` below means #186's module on the folded base.) Each of these refuses the whole file with an error naming the rule's position and id (`rule[3] (id "rewe")`) and the field, never the pattern text or a creditor ID: an unknown key; a duplicate `id`; `cents` written as a float (`1250.0`) or a string; both `target` and `splits`, or neither (outside `kind = "trade"`); two `remainder` postings; an unknown `created-by`; a `kind = "trade"` rule without `source`, with a `target`, or with a creditor-ID match; a `match` pattern that #186's module refuses (the module's reason is included); a TOML syntax error (the message gives the line tomllib reports).
  - (7) **Trade rules.** A `kind = "trade"` rule matching a line of its source resolves to the active clearing account given for that source, with `method = rule`. With no active clearing account for the source, the line is still recognised as a trade line and queued, never classified by another tier. A trade line that a creditor-ID rule or another memo-pattern rule also matches, with a target other than the clearing account, is queued. **A trade line whose token carries an ambiguity flag is queued** (a flag cannot decide an account; it forces `?`, which for a trade line means queued). A matching kNN result never changes a trade line's result. All of this follows 0005 §6 *trade recognition* (`0005-beancount-ledger.md:836-842`). Ch.6 §6.3 `06-runtime-view.md:232-233` says the trade screens decide instead. Its `:256-257` says 0005 governs where they differ, so 0005's wording is used.
  - (8) **Mined-rule fields load.** A rule written in the test as literal TOML text, with `created-by = "mined"`, `mined_cutoff` (a TOML local date) and `held_out = { coverage = …, correct = … }`, loads with those values. A `held_out` count written as a float, or a `mined_cutoff` written as a string, is refused under (6). **No TOML writer is built here.** `tomllib` only reads, and rendering the text #179 appends is #179's job.
  - (9) **The file is private.** A rules file of mode `0644`, one that is not a regular file (a directory, a FIFO), or one owned by another user (an injected owner lookup) is refused before it is parsed. The message names the path's role ("the rules file") and the reason, never any of its content. A `0600` regular file of the user loads.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The rules-file format and its strict loader; the rule engine for tiers 1, 3 and 4 inside the full precedence cascade that also takes a kNN result; split templates; the `kind: trade` variant's schema and resolution; and the cross-tier conflict report as a library function. / out of scope: wiring the cascade into `autobook propose` (disposition, batch gate and staging writes arrive with their own steps; `disposition.py` and `batch_gate.py` stay stubs); document-keyed rules (tier 2, D4 deferred per #182). The seat exists, but a document-keyed `match` key is refused as unknown. Also out of scope: the LLM tail (tier 6, step 8); the trade screens and claims of 0005 §18.1 beyond recognition and resolution (S1, order 7, #127); `autobook rules cluster|test|accept` commands; the candidate file and `trial mine` (#179); rule packs; any change to the kNN index or its thresholds.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (175 of 228 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/classifier.py src/autobook/pipeline/
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #42/#186’s private TOML rules engine, including precedence, trade recognition, historical conflicts, and the requirement to queue splits with a zero-cent remainder.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The active criteria distinguish a proposal from permission to pre-mark and specify when an exact sum still requires review. The one-cent and zero-cent boundary cases pin that distinction (`tests/test_rules.py:430`, `tests/test_rules.py:461`, `tests/test_rules.py:493`). |
| C2 Reproduction (red pre-fix) | PASS | With production changes stashed and tests retained, 175 of 228 failed without collection or setup errors. The pre-fix module absence is the expected feature red, not proof of the split edge case (`tests/test_rules.py:45`, `gate-logs/C4-verify.log:7254`). |
| C3 Change | PASS | The rules API supports the future caller without wiring into `propose`, changing kNN thresholds, or writing to staging or the ledger (`docs/design/architecture/05-building-block-view.md:945`, `src/autobook/pipeline/classifier.py:15`). |
| C4 Verification (red→green) | PASS | The independent run went from 175 failed to 228 passed after restoring the patch. Frozen logs also show the pinned CI gate green and 2,161 tests collected in the test image (`gate-logs/C4-verify.log:15`, `gate-logs/C4-verify.log:7254`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Both zero-remainder cases now queue without falling through, while a positive remainder and an exact fixed-only split still balance. Both regression tests failed when I restored zero-remainder acceptance in memory. No present-capability guard was introduced (`src/autobook/pipeline/rules.py:740`, `src/autobook/pipeline/rules.py:767`, `tests/test_rules.py:480`, `tests/test_rules.py:498`). |
| T1 Structure | PASS | Mining and live classification share one creditor-ID extraction policy, so the two callers do not have to maintain separate trust rules (`src/autobook/pipeline/mining.py:193`, `src/autobook/pipeline/mining.py:241`, `src/autobook/pipeline/rules.py:555`). |
| T2 Shape | PASS | The loader refuses nonprivate inputs before parsing, and queue evidence uses codes and rule IDs without echoing row data. The security-relevant change is reflected in the threat model (`src/autobook/pipeline/rules.py:276`, `src/autobook/pipeline/rules.py:575`, `.oss-scanner/threat_model.md:379`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The cascade preserves flag-based abstention below tier 1 without tuning kNN. The historical report was exercised against the real leave-one-out index, not just a stand-in result (`src/autobook/pipeline/rules.py:639`, `tests/test_rules.py:644`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive PR-body and tracker audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the recorded path-based prior-art search covered merged and closed/rejected work before signing off on a new rules API — the brief records the search, but the disposable target has only a synthetic base commit and the GitHub API was unreachable (`brief.md:46`, `src/autobook/pipeline/rules.py:609`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Ratify the previously accepted library-only milestone with the new queue behavior — ambiguous splits stay unapproved, but nothing in this round exercises a user-facing `propose` workflow (`src/autobook/pipeline/rules.py:758`, `docs/design/architecture/05-building-block-view.md:945`). |

Reviewer host caveat. The wider local run passed 2,038 tests. The one failure and 99 setup errors were from blocked Paperless sockets, and local collection lacked Fava and GnuCash. Docker access was denied. Local lint, changed-file formatting, spelling, and docs checks passed. The pinned CI and container results above come from their frozen logs. No patch defect is inferred from these local tool and sandbox limits.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #42, iteration 3 (rules file and precedence)

The scope is this round's delta: the sign-off asked that a 0-cent remainder queue the row as `split-mismatch`, and offered two optional tests. Everything else was accepted as built at iteration 2.

## Re-running the red→green evidence

- `gate-logs/C4-verify.log`: red without the fix (175 of 228 failed), green with it. Production is absent pre-fix, so the red comes from `ModuleNotFoundError` and proves nothing about the zero-remainder change in particular. I closed that gap myself. I ran `tests/test_rules.py` on a scratch copy of `$PDCA_TARGET`, with `sklearn` stubbed because it is not installed here. The result was 171 passed. The one failure was the real-kNN leave-one-out test, which needs real `sklearn`, so it is a stub artefact. I then mutated `_split` at `src/autobook/pipeline/rules.py:769`:
  - Reverting to the iteration-2 condition (`remainder < 0 or (remainder > 0 and not has_remainder)`) fails 3 tests: "nothing left over", "nothing left over for the third", and the remainder-only case on a 0-cent line (`tests/test_rules.py:461-504`).
  - `remainder <= 0` fails 2 tests (the exact fixed-only sum).
  - Dropping the `remainder < 0` arm fails 1 test.
  - Forcing kNN `pre_markable=True` fails 1 test.

  All four mutants are caught, so the new tests do separate iteration 2 from iteration 3.
- `gate-logs/C4-ci.log:127-134`: every nox session succeeded. The only skip is the GnuCash-era `tests/book/test_testenv_book.py:20`, which has nothing to do with this change.

## Attacks on the fix

- `src/autobook/pipeline/rules.py:767-770`: I tried to make a split posting come out at 0 cents. I could not:
  - A fixed posting must be at least 1 cent at load (`rules.py:474`), which is pinned by the "cents zero" case at `tests/test_rules.py:828`.
  - A 0 remainder with a remainder posting present queues.
  - A remainder-only template on a 0-cent line queues.
  - A fixed-only template on a 0-cent line has `remainder < 0`, so it queues.

  The postings still add up to exactly zero (`rules.py:772-783`), and every split destination still goes through `_unusable` (`rules.py:745-748`). **Could not refute.**
- Both optional tests asked for at sign-off are present: a 0-cent fixed posting is refused at load (`tests/test_rules.py:828`), and of two matching trade rules the first in file order is named (`tests/test_rules.py:1049`).
- NEEDS-HUMAN [human] — `src/autobook/pipeline/rules.py:737-755` with `rules.py:539`: the sign-off's reason for the change ("a 0-cent posting … something may have changed") stops at splits. `Row` accepts `amount_cents = 0`. My probe of a creditor-ID rule with a single `target` on a 0-cent line got `method='rule'` and `pre_markable=True`, with no queue reason. So a target rule on a 0-cent line proposes, and may pre-mark, a transaction whose two postings are both 0 cents. Under the same template family, a remainder-only split on that same line now queues. An accepted kNN result takes the same path (`rules.py:651-655`). This is not a defect against the brief, which says nothing about 0-cent lines. A human should decide whether 0-cent lines belong to the engine (queue them), to admission or disposition, or are fine to book. It is not build work until that is decided.

## Docs

- `docs/design/proposals/draft/0005-beancount-ledger.md:994-996` still says only "a computed split must sum exactly … a mismatch fails the row". It does not mention the new 0-cent-remainder queue. The living architecture doc does: ch.5 `docs/design/architecture/05-building-block-view.md:1034-1035`, and so does the module docstring at `rules.py:762-765`. The docs-currency rule is met. One optional sentence in 0005 §6.1 would keep the draft design in step. This is a nit, not a blocker, and I am not raising it as NEEDS-HUMAN.

## Verdict

I tried to refute four things:
- the red→green evidence (now checked against mutants);
- the zero-remainder boundary, including fixed-only, remainder-only and 0-cent lines;
- the posting sum and sign;
- the destination checks on splits.

I could not refute any of them. The one open question is the [human] scope call above: a 0-cent line with a single-target rule or a kNN result is still pre-markable.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue 42, rules file and rule engine

**Attacker-reachable inputs this diff touches:** counterparty memo text, as the normalised token and the creditor ID (`src/autobook/pipeline/rules.py:545-564`, `:660-674`), and the kNN result, untrusted for correctness (`rules.py:651-655`). The rules file itself is trusted by the threat model ("the user's own rules file and config"), but the loader's privacy check and error text are new, so I reviewed them too.

**Verdict:** nothing Critical, High or Medium that is new in this diff. One Low design question for the human and one Low note for the wiring step. No finding needs a rebuild.

## Findings

- NEEDS-HUMAN [human] — **Low** — `src/autobook/pipeline/rules.py:179` (`_SPLIT_KEYS`) and `:758-783` (`_split`): a split template's fixed `cents` has no currency, so it is applied in whatever currency the row has.
  - **Input and who controls it:** the row's currency (the statement) meeting a rule with no `source`. No attacker is needed; a creditor that bills a second account in another currency is enough.
  - **What goes wrong:** a template written for EUR books its fixed part as the same number in USD, and the row is pre-markable. The exact-sum check passes because the remainder absorbs the difference. The destination currency check (`rules.py:717`) only helps when the destination's `open` names currencies.
  - **Shown by:** rule `{ creditor_id = "DE98ZZZ09999999999" }` with `fixed 1250` + `remainder`, no `source`; row `out`, 2000 cents, `USD`, from a USD account, destinations opened without a currency list. Result: postings −2000 / +1250 / +750 USD, `pre_markable=True`.
  - **Why `[human]`:** the schema follows the brief and proposal 0005 §6.1 (`0005-beancount-ledger.md:981-999`), which give a split no currency. Whether to add one, or to require `source` on a split rule, is a file-format decision, and it is cheapest before #179 starts appending to this format. It does not block: the review file still shows every posting with its currency.

- **Low, note for the wiring step, no rebuild asked** — `src/autobook/pipeline/rules.py:615`, `:631`, `:644`: `clearing_accounts` defaults to `None`, and with it the `clearing-account` guard is off.
  - **Shown by:** `classify(row, rules, coa, knn=<accepted, account = the clearing account>)` with the keyword omitted returns `method="knn"`, `pre_markable=True`. So does a memo rule whose `target` is the clearing account. With the mapping passed, both queue as `clearing-account`.
  - **Why it matters:** `.oss-scanner/threat_model.md:389-393` (added by this patch) states the guard without that condition. Nothing calls the engine yet, so nothing is exposed today. A trade line itself fails closed (`no-clearing-account`).
  - **Test cover:** `tests/test_rules.py:1157` covers the guard only with the mapping given.
  - **Suggestion:** when `propose` is wired, make the keyword required so a caller cannot forget it.

## Settled, not re-raised

- **Forged creditor ID** (a `CRED+` the counterparty can place before `SVWZ+`, for example after `EREF+`, reaches tier 1, which stands above the flag). Sign-off of iteration 2 accepted this as a Medium risk for a follow-up issue. I confirmed the diff adds no second extractor: `rules.py:563` calls `mining.read_creditor_id` (`src/autobook/pipeline/mining.py:193-200`), which is the existing `_read_creditor_id` (`mining.py:164-190`) unchanged. `tests/test_rules.py:385-407` covers the smuggled-after-purpose case through the engine.
- **The flag matches a token's start only** (`X PAYPAL .VENDORX` and `PAYPALX …` carry no flag, so a memo rule can pre-mark them). That is `compile_flags` in #186's module (`src/autobook/pipeline/rule_pattern.py:220-240`), fixed by #186's brief and already on the folded base; this diff only calls it (`rules.py:637`). Out of scope here.

## Checked, no finding

- **Flag gate (Medium on the scale).** A flagged token is never pre-markable through a memo rule (also at `priority = 1000`), through kNN, or through both; a flagged trade line is queued. `rules.py:646-657`, `:754`, `:803-804`; tests at `tests/test_rules.py:183-225`, `:1129`.
- **kNN result.** Accepted only when `failed_gates` is empty and `account` is set (`rules.py:651`). An account outside the live tree, not open, in a disallowed currency, or equal to the source account queues the row. A result with a failed gate and an account set is ignored. No split can come from kNN.
- **Money.** Integer cents only: `type(cents) is int` at load (`rules.py:474`), so a float, `inf`, `nan`, `1e2`, a string and a boolean are all refused. Postings sum to zero by construction, with the right signs for `in` and `out`. A zero remainder and fixed postings over the line queue as `split-mismatch`. No float appears in the module or its tests.
- **Rule targets.** Not checked at load, but a target must be an account of the live chart at row time (`rules.py:709-716`), so target text with a newline or a made-up account queues as `account-not-open`.
- **Loader robustness.** About 45 malformed files (wrong types in every field, nested lists, a 5,000-digit integer, 100,000-deep nesting, NUL, BOM, UTF-16, duplicate keys): each is a `RulesError`, none an uncaught exception.
- **Error and `repr` privacy.** No message quoted the pattern or the creditor ID, and none chained tomllib's error, which holds the whole file. `repr` of `Rules`, `Row`, `Classification` and `Posting` shows no account, token, creditor ID or amount (`tests/test_rules.py:1253`).
  - One wording nit: `.oss-scanner/threat_model.md:385-386` says no error quotes "the file's text", but a rule's `id` and an unknown key written in lowercase letters are quoted (`rules.py:354`, `:509`). That matches the `config.py` precedent the brief names, so the sentence overstates slightly; it is not a leak finding.
- **File privacy.** `fstat` and the read use one descriptor (`rules.py:280-293`), so there is no check-then-open race. A directory, a FIFO, a device, a `0644` file and another owner are refused before any parse. A symbolic link is followed and its target is checked, which I take as intended.
- **Side channels.** `rules.py` logs nothing, starts no program, opens no connection, writes nothing, and does not import `beancount`.
- **Fixtures.** Synthetic only: the test creditor ID `DE98ZZZ09999999999`, invented tokens, no IBAN.

One small behaviour worth knowing, not raised: on a trade line, an ordinary rule that agrees with the clearing account but has `auto = false` (or is in `not_auto`) does not hold the row back; only the trade rule's own `auto` counts (`rules.py:815`). Chapter 5's sentence "one such rule is enough to hold it back" (`docs/design/architecture/05-building-block-view.md:1032`) reads as if it would. The destination is the clearing account either way.

## How this was checked

- Read `patch.diff`, `brief.md`, the threat model, and the gate logs (`C4-ci`: gate green, 2141 passed; `C4-verify`: 175 of 228 red without the fix, green with it).
- Ran two probe scripts against the target source, read-only, on the host's Python 3.14.4 with synthetic data. The host has no scikit-learn, so the probes used an import-only stand-in for `TfidfVectorizer`; no kNN index was built, and `KnnResult` values were constructed by hand. Every behaviour quoted above comes from those runs.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm the recorded path-based prior-art search covered merged and closed/rejected work before signing off on a new rules API — the brief records the search, but the disposable target has only a synthetic base commit and the GitHub API was unreachable (`brief.md:46`, `src/autobook/pipeline/rules.py:609`).
- [x] Validation — fitness-to-purpose — Ratify the previously accepted library-only milestone with the new queue behavior — ambiguous splits stay unapproved, but nothing in this round exercises a user-facing `propose` workflow (`src/autobook/pipeline/rules.py:758`, `docs/design/architecture/05-building-block-view.md:945`).
- [x] `src/autobook/pipeline/rules.py:737-755` with `rules.py:539`: the sign-off's reason for the change ("a 0-cent posting … something may have changed") stops at splits. `Row` accepts `amount_cents = 0`. My probe of a creditor-ID rule with a single `target` on a 0-cent line got `method='rule'` and `pre_markable=True`, with no queue reason. So a target rule on a 0-cent line proposes, and may pre-mark, a transaction whose two postings are both 0 cents. Under the same template family, a remainder-only split on that same line now queues. An accepted kNN result takes the same path (`rules.py:651-655`). This is not a defect against the brief, which says nothing about 0-cent lines. A human should decide whether 0-cent lines belong to the engine (queue them), to admission or disposition, or are fine to book. It is not build work until that is decided.
- [x] **Low** — `src/autobook/pipeline/rules.py:179` (`_SPLIT_KEYS`) and `:758-783` (`_split`): a split template's fixed `cents` has no currency, so it is applied in whatever currency the row has.
- [x] **The prerequisite is not merged, but the brief says it is.** Brief :40 reads "#186's `src/autobook/pipeline/rule_pattern.py` (merged in wave 1). Every `match.pattern` and every flag goes through it." `dependency-state.json` lists `"186": {"exists": true, "state": "PLANNED"}`. There is no `rule_pattern.py` on the target (Glob over `src/autobook/**/*.py` finds none, and Grep for `rule_pattern` across `src/` and `tests/` finds nothing). Until #186 lands, Do cannot "cite path:line on `main`" for the pattern module (brief :37). Criterion (6)'s "a `match` pattern that #186's module refuses (the module's reason is included)" cannot be written, and the module's API (its compile and flag functions and how they report errors) is unknown. Today, flag matching is `mining.Exclusions.carries_flag` (`mining.py:262-282`), not #186's. The brief should either say Do waits for #186 to merge and rebases on it, or say what to do if #186's API differs. As written it states a fact that is false on main.
- [x] **Criterion (8) needs a TOML writer, which the stdlib lacks. That is a second deliverable the brief does not admit.** Brief :12-13 justifies TOML with "`tomllib` is in the standard library, so the gate needs no new dependency". But (8) requires "serialising and reloading it is byte-stable". `tomllib` only reads. Meeting (8) means either a hand-written TOML serialiser for the rule schema (inline tables, `splits` arrays, local dates, `held_out`, escaping of regex backslashes as in `"^REWE(?!\\w)"`), or a dependency such as `tomli-w` with a licence row. The second would contradict the decision recorded with the human. The writer is also arguably #179's job ("This is what #179's accept appends", brief :26 and :31). Either scope the writer here explicitly, with its own criteria for escaping and ordering, or move (8) to "loads with these fields" and leave serialisation to #179.
- [x] **Existing tests pin the stub this bundle replaces, and the brief does not mention them.** `tests/test_knn.py:652-654` (`test_the_cascade_entry_point_is_still_the_stub`) asserts that `classifier.classify()` raises `NotImplementedError`. `tests/test_knn.py:636-644` pins `classifier.__all__` to an exact set. `tests/test_skeleton.py:22-34,60-71` requires every pipeline module not listed in `IMPLEMENTED` to export exactly one callable that raises `NotImplementedError`. A new `pipeline/rules.py` with a real API fails `:67` unless it is added to `IMPLEMENTED`. Brief :110 says "`classify` gains the cascade, or a new function replaces the stub; … Do picks one and keeps `__all__` truthful", but it names only `tests/test_rules.py` as the test file (:36). Three edits to existing test files are part of this change. The brief should name them, so that Check does not read them as a drive-by and Do does not "fix" the gate some other way.
- [x] **Criterion (2) contradicts the brief's own "conflict rule MUST stay the same".** Brief :39 says the engine generalises `mining.apply_candidates` and "the conflict rule (disagreeing tier-4 matches) MUST stay the same". On main, any disagreement among matching tier-4 patterns leaves the row undecided (`mining.py:411-413`). Criterion (2) says "Within one tier, the higher `priority` wins" and only an *equal*-priority disagreement queues. So two tier-4 rules with different targets and different priorities decide in the engine, while the miner abstains. The difference may be intended, since mined rules all have the default priority, but the brief must say which rule governs. Otherwise a reviewer can fail the patch against :39 while it passes (2).
- [x] **Criterion (7)'s flag case cannot be falsified as worded.** It says the line is queued "when a trade rule and another rule or an ambiguity flag both match one line and the other would decide differently". A flag never "decides" an account. It only forces `?` (0005 §6 `docs/design/proposals/draft/0005-beancount-ledger.md:832`, :861-862). 0005 :838-840 reads "a creditor-ID rule, another memo-pattern rule or an ambiguity flag that would decide it otherwise queues it". Does a flagged trade line always queue, or never? The criterion should state the flag case outright: for example, "a trade line whose token carries a flag is queued". Note also that ch.6 `06-runtime-view.md:232-233` says a trade line is "decided by the trade screens … not by this cascade; stop", while (7) gives it `method = rule`. 0005 governs per ch.6 :256-257, but the brief should cite that it chose 0005's wording.
- [x] **The design specifies behaviour with no criterion.** Brief :54 says the loader "refuses a file that is not a regular file of the user", mirroring `staging.py:306-312` (`st_uid` and mode `& 0o077`). It also sets a default path under `$XDG_CONFIG_HOME/autobook/rules.toml`. Neither appears in criteria (1)-(8). The privacy refusal is a user-visible failure mode for a file holding personal data (AGENTS.md *User rules are personal data*). Either add a red→green criterion (a 0644 file is refused, a symlink or non-regular file is refused, and the message holds no content) or drop the check from this slice. As it stands, Check cannot hold Do to it.
- [x] **A falsifiability citation does not resolve in the target.** Brief :27 cites `engine/scripts/run-verify.sh:7-9` and `:22-24`, but no `run-verify*` exists anywhere in the target checkout (Glob). It presumably lives in the PDCA instance repo. Worth saying so, so that "Do must cite path:line on `main`" (:37) is not applied to it. The posture itself (import inside test bodies, not in fixtures) is sound.
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] C1 Spec — Confirm the affected-path search covered merged and closed or rejected work — the brief records a classifier/rules/mining search, but the supplied target has only a synthetic base commit and no upstream refs or PR records to verify full coverage (brief.md:46).
- [x] C5 Causal adequacy — Decide whether the structural trade check must honor every conflicting match under criterion (7) or only the highest-priority matches under criterion (2) — a lower-priority fee rule currently disappears behind a clearing-account rule in the same tier, letting the trade pre-mark instead of queue (brief.md:20, brief.md:25, src/autobook/pipeline/rules.py:630, src/autobook/pipeline/rules.py:795).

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
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up from sign-off (issue_42): decide where 0-cent lines belong — a single-target rule or a kNN result on a 0-cent line still proposes and may pre-mark, while a split with a remainder on the same line queues (adversary finding).
- Follow-up from sign-off (issue_42): a split template's fixed `cents` carry no currency — decide whether to add one or require `source` on a split rule, before #179 appends to the format (security finding, Low).
