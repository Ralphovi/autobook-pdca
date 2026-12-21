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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (162 of 215 failed), green with it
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

Review of #42/#186 — add a private TOML rules file and a deterministic classification cascade with exact-cent splits, trade handling, and historical conflict reporting.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the affected-path search covered merged and closed or rejected work — the brief records a classifier/rules/mining search, but the supplied target has only a synthetic base commit and no upstream refs or PR records to verify full coverage (brief.md:46). |
| C2 Reproduction (red pre-fix) | PASS | With production changes stashed and test changes retained, 162 of 215 tests failed in test bodies and none failed at setup or collection, establishing that the pre-fix tree lacks the rules contract (tests/test_rules.py:45, gate-logs/C4-verify.log:6660). |
| C3 Change | PASS | The new booking proposals stay inside the library, so this slice does not change who authorizes ledger writes or wire in any deferred tier (docs/design/architecture/05-building-block-view.md:945, src/autobook/pipeline/rules.py:635). |
| C4 Verification (red→green) | PASS | All 215 bundle tests passed after restoring the patch. The frozen CI run passed the pinned checks and 2,128 tests, and the frozen container run collected 2,148 tests (gate-logs/C4-verify.log:14, gate-logs/C4-ci.log:96, gate-logs/C4-testenv-collect.log:41). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether the structural trade check must honor every conflicting match under criterion (7) or only the highest-priority matches under criterion (2) — a lower-priority fee rule currently disappears behind a clearing-account rule in the same tier, letting the trade pre-mark instead of queue (brief.md:20, brief.md:25, src/autobook/pipeline/rules.py:630, src/autobook/pipeline/rules.py:795). |
| T1 Structure | PASS | Live classification and historical mining share the same trust rule for creditor IDs, so the two paths cannot diverge by extracting the same memo differently (src/autobook/pipeline/mining.py:193, src/autobook/pipeline/mining.py:239, src/autobook/pipeline/rules.py:552). |
| T2 Shape | PASS | The threat model covers the changed classification surface, and the file ownership, mode and type checks apply to the same descriptor that supplies the bytes (gate-logs/T2-threat-model.log:10, .oss-scanner/threat_model.md:379, src/autobook/pipeline/rules.py:272). |
| T3 Runtime | PASS | The private-file tests passed, including FIFO refusal without a writer, and the new runtime path has no new package or service dependency (tests/test_rules.py:1116, tests/test_rules.py:1136, src/autobook/pipeline/rules.py:78). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The contribution gate reruns the substantive audit at publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN [impl] | Count disagreements with the existing kNN tier in the historical report and cover them with a regression test — an accepted kNN prediction and a matching memo rule proposed different accounts in a synthetic run, but the report counted zero conflicts (AGENTS.md:497, src/autobook/pipeline/rules.py:830, tests/test_rules.py:484). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the TOML authoring workflow and the proposal-versus-pre-mark distinction are fit for the downstream review workflow — this slice verifies eligibility in the library, not what a user will see in a saved review (docs/design/architecture/05-building-block-view.md:945, src/autobook/pipeline/rules.py:579). |

**Verification notes.** The disposable target matched the patch after stash/pop. Another 192 pattern, mining and import-boundary tests passed. Docs, typos and formatting/lint on the changed Python files passed locally. The broader local run passed 2,025 tests, but Paperless socket tests were blocked by sandbox permissions, and Docker was unavailable to the reviewer. The frozen logs cover the pinned CI checks and container collection. Collection is not an end-to-end application test.

**Trade probe.** With a trade rule and two matching memo rules, one for clearing and one for fees, equal memo priorities queued the row with `trade-conflict`. Raising the clearing rule's priority made the same row pre-markable. The existing trade test varies the trade rule's priority with only one ordinary match, so it does not exercise this decision (tests/test_rules.py:917).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 42 / rules-file-and-precedence

Scope: `patch.diff` against `$PDCA_TARGET` (the patch is applied there). How I attacked it: I re-ran the
bundle tests from a sandbox copy of the target. I ran 33 hand-written mutants of
`src/autobook/pipeline/rules.py` against `tests/test_rules.py`. I also ran direct engine probes on split edge cases.

## Evidence (red → green)

- **Red is real but blunt; the mutants make up for it.** `gate-logs/C4-verify.log`: all 159
  `tests/test_rules.py` tests fail in the red leg, every one with `ModuleNotFoundError` (the module does not exist yet). So
  red only proves the tests import the module inside their bodies, as the brief requires. It does not prove any single
  behaviour. To check behaviour I mutated the production engine in place (not a copy). 31 of 33 mutants were killed,
  including all of these:
  - the flag bypass for kNN, memo and trade lines;
  - a flag above tier 1;
  - no priority narrowing, and conflicting rules accepted;
  - a negative remainder, or a fixed-only mismatch, let through;
  - no currency, open-date, close-date or destination-is-source check;
  - `not_auto` ignored;
  - the mode and owner checks dropped;
  - the split sign flipped;
  - the clearing-account reservation dropped;
  - the source and sign filters dropped;
  - the conflict report ignoring creditor IDs;
  - unknown keys echoed in errors.

  I could not show that the green leg passes for the wrong reason.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/rules.py:728`: whether rules disagree is decided on
  `(rule.target, rule.splits)`, but no test pins the `splits` half. The mutant
  `len({rule.target for rule in deciding}) > 1` **survives all 159 tests**. Under that mutant, two creditor-ID split rules at the same priority, `s1`
  (`Expenses:A` fixed 1000 + remainder) and `s2` (`Expenses:A` fixed 2000 + remainder), both have
  `target=None`. They "agree", and `s1` decides with `pre_markable=True`. That breaks criterion (2), "if they disagree on the
  target, the row is queued", for split rules. The current code behaves correctly: my direct probe gets
  `rules-disagree (s1, s2)`. So this is a missing test, not a wrong result. Add a split-vs-split
  disagreement case (and a split-vs-target one) to the criterion (2) tests.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/rules.py:757-773` (pinned by
  `tests/test_rules.py:410`, id "nothing left over"): when the fixed postings use up the whole line, the
  `remainder` posting is booked as **0 cents**, and the row stays `pre_markable=True`. Probe: a 4000-cent debit with
  `{A fixed 4000, B remainder}` gives `[(Giro, -4000), (A, 4000), (B, 0)]`, pre-markable. In practice this is the
  insurer dropping one part of a bundle: the template no longer fits the line, yet a zero-amount posting to
  `Hausrat` is pre-marked `a` instead of reaching a human. Proposal 0005 §6.1
  (`0005-beancount-ledger.md:994-996`) and the brief only require an exact sum, which holds, so this is not a defect
  against the spec. The choice needs a human: keep a zero remainder, drop it, or queue the row (`split-mismatch`)?
  The same path lets a 0-cent line with a remainder-only template produce two 0-cent postings, pre-marked.
- `src/autobook/pipeline/rules.py:495`: `held_out = { coverage = true, correct = true }` is refused
  today (`type(count) is not int`). But the mutant that swaps in `isinstance` survives, so nothing pins the refusal of a
  boolean. It is low value, and the brief's criterion (8) only asks for floats to be refused. I note it but do not raise it.

## Refutation attempts that failed

- **Ambiguity flag (criterion 1).** A flagged row can be pre-marked only by tier 1 (`rules.py:642-651`). A flagged
  trade line is queued (`:793-794`). A flagged kNN-only row proposes with `pre_markable=False`. Every bypass mutant
  was killed.
- **Priority reordering tiers.** `_top` is applied to each tier separately (`rules.py:630-632`), so `priority` can never lift a tier-4
  rule above tier 1. At the default priority, the queue-on-disagreement rule is the same as `mining.apply_candidates`
  (`mining.py:422-424`).
- **Trade lines (criterion 7).**
  - kNN is never consulted, because the trade branch returns before it (`rules.py:635-639`).
  - A conflicting creditor-ID, memo or split rule queues the line, since a split rule's target is `None`, which is not the clearing account.
  - With no clearing account, the line is still marked a trade line and queued.
  - A trade rule's `others` is narrowed by priority, which matches 0005 §6's wording "would decide it otherwise"
    (`0005-beancount-ledger.md:838-840`).
- **Leaking personal data.**
  - TOML errors keep only the line number (`rules.py:298-309`).
  - An unknown key is shown only if it has no digit (`:154`).
  - Flag errors carry the index, not the word.
  - `OSError` messages carry `strerror`, not the path.
  - `repr` hides account, amount, token and creditor ID.
  - `ConflictReport` holds only ids and tiers.
- **Privacy check (criterion 9).** One descriptor plus `fstat` (no time-of-check/time-of-use race). `O_NONBLOCK` stops a FIFO from blocking. The owner and `& 0o077` mode checks
  run before parsing, and both mutants were killed.
- **Money.** `type(...) is int` refuses floats and bools in `cents`. Postings are integer and sum to zero for both
  `out` and `in` (the sign-flip mutant was killed). Fixed postings above the amount are refused.
- **The second creditor-ID extractor the brief bans.** There isn't one. `read_creditor_id` wraps the existing `_read_creditor_id`
  (`mining.py:193-200`), and `mining_rows` now calls it.
- **Removing `classifier.classify`.** Nothing in the target imports or calls it. The edits to `tests/test_knn.py` and
  `tests/test_skeleton.py` are the ones the brief allows.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the **raw memo** of a statement line (counterparty text; threat model *Where untrusted input enters* item 1), which reaches the new engine as the normalised token and as the creditor ID (`src/autobook/pipeline/rules.py:541-560`). The rules file itself is trusted (the user's own file in `$XDG_CONFIG_HOME`), and the kNN result is the caller's. Nothing calls the engine from a command yet (`.oss-scanner/threat_model.md:381`), so nothing below reaches staging, the review file or the ledger today.

One finding needs a human decision; one Low note needs none.

## Findings

- NEEDS-HUMAN [human] — **Medium: counterparty text can supply the creditor ID on a memo with no purpose tag, and tier 1 then pre-marks a flagged row.** `src/autobook/pipeline/rules.py:559` (decided at `rules.py:642-643`; the extractor is `src/autobook/pipeline/mining.py:181-183`, made public at `mining.py:193-200`).
  - **Input and who controls it:** the raw memo, written by anyone who pays or bills the user.
  - **What goes wrong:** `read_creditor_id` refuses a `CRED+` tag only when a `SVWZ+`, `ABWA+` or `ABWE+` tag stands before it. A memo with no purpose tag at all is entirely counterparty text (a card or payment-provider source, or a bank export that does not tag the purpose), and a `CRED+<id>` written in it is believed. Tier 1 then decides the row with `flagged=False`, so the counterparty picks a tier-1 rule's target and gets the row pre-markable past the ambiguity flag.
  - **Reproducer (run here, synthetic data):** a rules file with `ambiguity_flags = ["PAYPAL"]`, a tier-1 rule `strom` on `DE98ZZZ09999999999` targeting `Ausgaben:Strom` with no `source` (user rules may omit it), and a memo rule `vendorx` on `^PAYPAL(?!\w)`.
    - `row_from_memo("PAYPAL .VENDORX CRED+DE98ZZZ09999999999", …)` gives `rule_id="strom"`, `pre_markable=True`, although the token carries the flag.
    - The same result comes from `cred+de98 zzz0 9999 9999 99` (the extractor upper-cases and drops spaces), from the tag glued to the text (`VENDORXCRED+…`), with `EREF+THANKS` after it, and on a card source with sign `in`.
    - Control: `"PAYPAL .VENDORX"` alone gives `rule_id="vendorx"`, `pre_markable=False`.
    - Control: with `SVWZ+` before the text, the ID is refused and the row is queued.
  - **Test coverage:** `tests/test_rules.py:376-383` covers only the tagged case (`SVWZ+ … CRED+`). The untagged case is the attacker-reachable one and has no test.
  - **Rating:** the threat model's Medium line is "an ambiguity-flagged merchant is pre-marked `a` by a decision below the flag". Its exemption for creditor-ID rules assumes the ID is the bank's; here it is not. The harm is a wrong account shown as confident, not a write without approval.
  - **Why a human:** the brief required reusing this extractor unchanged, and the threat model already records the ordering assumption (`threat_model.md:343-349`, "it cannot substitute one"). The patch's new text extends that rule to the engine (`threat_model.md:387-389`) without saying it fails on untagged memos. The options are a trust-boundary choice: trust a creditor ID only on sources whose memos are SEPA-tagged, require a purpose tag after the `CRED+`, require `source` on tier-1 rules, or accept it and say so in the threat model. It should be settled before `propose` calls the engine.

- **Low, no action required:** `src/autobook/pipeline/rules.py:502-506`. An unknown key is echoed when it is 1–32 characters of `a-z`, `_` and `-`, so `match = { arztpraxis-mueller = 1 }` yields `rule[1] (id "a"): match: unknown key arztpraxis-mueller`. The input is the user's own file and the text goes to the user's own run. This is narrower than the precedent the brief told Do to mirror (`src/autobook/config.py:30-34` names any unknown key), and a creditor ID or pattern can never have that shape. The only gap is wording: `threat_model.md:385-386` says no error quotes "the file's text", which is slightly wider than what the code does.

## Checked, no finding

- **Flag gating** (`rules.py:633-653`, `:750`, `:793-794`): a flagged token is never pre-markable through a memo rule, kNN or both; a flagged trade line is queued. Tests cover each case (`tests/test_rules.py:180-224`, `:964-970`).
- **Precedence** (`rules.py:673-677`): `priority` only narrows within one tier and cannot reorder tiers; disagreeing rules of one tier queue the row (`rules.py:728-729`).
- **Money** (`rules.py:470`, `:535`, `:754-773`): `cents`, `priority`, the held-out counts and the row amount are checked with `type(...) is int`, so a float, a string or a boolean is refused. Split arithmetic is integer only, and the postings sum to zero by construction. A 5,000-digit `cents` is refused as invalid TOML with nothing chained.
- **Destinations fail closed** (`rules.py:694-715`): an account absent from the coa, not open on the date, not allowing the currency, equal to the source, or a clearing account reached without a trade rule queues the row. This applies to every split posting and to a kNN account. A rule account that is not in the live tree can therefore never be proposed.
- **File privacy** (`rules.py:272-295`): type, owner and mode are checked on the same descriptor the content is read from, before parsing. A FIFO does not block. A symbolic link to a private file of the user loads, which matches the staging check the brief names (`src/autobook/staging.py:306-312`).
- **Error and `repr` leakage** (`rules.py:298-309`, `:336-343`, `:422-427`): refusals are raised outside the `except`, so tomllib's error (which holds the file) is neither cause nor context. I confirmed this for a syntax error, an over-long integer and 100,000 nested brackets. `repr(Rules)` shows rule ids, flags and counts only; patterns, accounts, creditor IDs, tokens and amounts are hidden. A missing file's error keeps the `OSError` as suppressed context, which holds only the path.
- **Resource use:** each row is matched once against each rule, and every pattern is bounded by the rule-pattern module's step limit, so a long memo costs time in proportion to its length.
- **Boundary:** no `beancount`, `gnucash` or `ofxstatement` import, no new dependency (`tomllib` is standard library), no subprocess, no network, no write.
- **Gates:** C4-ci and C4-verify pass (red on 162 of 215 without the fix, green with it), and T2 confirms the threat model was updated. I did not re-run them.

Reproducers ran on the host's Python 3.14 with empty stand-ins for `numpy` and `scikit-learn`, which are not installed here; the engine and loader use neither.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the affected-path search covered merged and closed or rejected work — the brief records a classifier/rules/mining search, but the supplied target has only a synthetic base commit and no upstream refs or PR records to verify full coverage (brief.md:46).
- [ ] C5 Causal adequacy — Decide whether the structural trade check must honor every conflicting match under criterion (7) or only the highest-priority matches under criterion (2) — a lower-priority fee rule currently disappears behind a clearing-account rule in the same tier, letting the trade pre-mark instead of queue (brief.md:20, brief.md:25, src/autobook/pipeline/rules.py:630, src/autobook/pipeline/rules.py:795).
- [ ] T5 Judgment — Count disagreements with the existing kNN tier in the historical report and cover them with a regression test — an accepted kNN prediction and a matching memo rule proposed different accounts in a synthetic run, but the report counted zero conflicts (AGENTS.md:497, src/autobook/pipeline/rules.py:830, tests/test_rules.py:484).
- [ ] Validation — fitness-to-purpose — Decide whether the TOML authoring workflow and the proposal-versus-pre-mark distinction are fit for the downstream review workflow — this slice verifies eligibility in the library, not what a user will see in a saved review (docs/design/architecture/05-building-block-view.md:945, src/autobook/pipeline/rules.py:579).
- [ ] `src/autobook/pipeline/rules.py:728`: whether rules disagree is decided on `(rule.target, rule.splits)`, but no test pins the `splits` half. The mutant `len({rule.target for rule in deciding}) > 1` **survives all 159 tests**. Under that mutant, two creditor-ID split rules at the same priority, `s1` (`Expenses:A` fixed 1000 + remainder) and `s2` (`Expenses:A` fixed 2000 + remainder), both have `target=None`. They "agree", and `s1` decides with `pre_markable=True`. That breaks criterion (2), "if they disagree on the target, the row is queued", for split rules. The current code behaves correctly: my direct probe gets `rules-disagree (s1, s2)`. So this is a missing test, not a wrong result. Add a split-vs-split disagreement case (and a split-vs-target one) to the criterion (2) tests.
- [ ] `src/autobook/pipeline/rules.py:757-773` (pinned by `tests/test_rules.py:410`, id "nothing left over"): when the fixed postings use up the whole line, the `remainder` posting is booked as **0 cents**, and the row stays `pre_markable=True`. Probe: a 4000-cent debit with `{A fixed 4000, B remainder}` gives `[(Giro, -4000), (A, 4000), (B, 0)]`, pre-markable. In practice this is the insurer dropping one part of a bundle: the template no longer fits the line, yet a zero-amount posting to `Hausrat` is pre-marked `a` instead of reaching a human. Proposal 0005 §6.1 (`0005-beancount-ledger.md:994-996`) and the brief only require an exact sum, which holds, so this is not a defect against the spec. The choice needs a human: keep a zero remainder, drop it, or queue the row (`split-mismatch`)? The same path lets a 0-cent line with a remainder-only template produce two 0-cent postings, pre-marked.
- [ ] **Medium: counterparty text can supply the creditor ID on a memo with no purpose tag, and tier 1 then pre-marks a flagged row.** `src/autobook/pipeline/rules.py:559` (decided at `rules.py:642-643`; the extractor is `src/autobook/pipeline/mining.py:181-183`, made public at `mining.py:193-200`).
- [ ] **The prerequisite is not merged, but the brief says it is.** Brief :40 reads "#186's `src/autobook/pipeline/rule_pattern.py` (merged in wave 1). Every `match.pattern` and every flag goes through it." `dependency-state.json` lists `"186": {"exists": true, "state": "PLANNED"}`. There is no `rule_pattern.py` on the target (Glob over `src/autobook/**/*.py` finds none, and Grep for `rule_pattern` across `src/` and `tests/` finds nothing). Until #186 lands, Do cannot "cite path:line on `main`" for the pattern module (brief :37). Criterion (6)'s "a `match` pattern that #186's module refuses (the module's reason is included)" cannot be written, and the module's API (its compile and flag functions and how they report errors) is unknown. Today, flag matching is `mining.Exclusions.carries_flag` (`mining.py:262-282`), not #186's. The brief should either say Do waits for #186 to merge and rebases on it, or say what to do if #186's API differs. As written it states a fact that is false on main.
- [ ] **Criterion (8) needs a TOML writer, which the stdlib lacks. That is a second deliverable the brief does not admit.** Brief :12-13 justifies TOML with "`tomllib` is in the standard library, so the gate needs no new dependency". But (8) requires "serialising and reloading it is byte-stable". `tomllib` only reads. Meeting (8) means either a hand-written TOML serialiser for the rule schema (inline tables, `splits` arrays, local dates, `held_out`, escaping of regex backslashes as in `"^REWE(?!\\w)"`), or a dependency such as `tomli-w` with a licence row. The second would contradict the decision recorded with the human. The writer is also arguably #179's job ("This is what #179's accept appends", brief :26 and :31). Either scope the writer here explicitly, with its own criteria for escaping and ordering, or move (8) to "loads with these fields" and leave serialisation to #179.
- [ ] **Existing tests pin the stub this bundle replaces, and the brief does not mention them.** `tests/test_knn.py:652-654` (`test_the_cascade_entry_point_is_still_the_stub`) asserts that `classifier.classify()` raises `NotImplementedError`. `tests/test_knn.py:636-644` pins `classifier.__all__` to an exact set. `tests/test_skeleton.py:22-34,60-71` requires every pipeline module not listed in `IMPLEMENTED` to export exactly one callable that raises `NotImplementedError`. A new `pipeline/rules.py` with a real API fails `:67` unless it is added to `IMPLEMENTED`. Brief :110 says "`classify` gains the cascade, or a new function replaces the stub; … Do picks one and keeps `__all__` truthful", but it names only `tests/test_rules.py` as the test file (:36). Three edits to existing test files are part of this change. The brief should name them, so that Check does not read them as a drive-by and Do does not "fix" the gate some other way.
- [ ] **Criterion (2) contradicts the brief's own "conflict rule MUST stay the same".** Brief :39 says the engine generalises `mining.apply_candidates` and "the conflict rule (disagreeing tier-4 matches) MUST stay the same". On main, any disagreement among matching tier-4 patterns leaves the row undecided (`mining.py:411-413`). Criterion (2) says "Within one tier, the higher `priority` wins" and only an *equal*-priority disagreement queues. So two tier-4 rules with different targets and different priorities decide in the engine, while the miner abstains. The difference may be intended, since mined rules all have the default priority, but the brief must say which rule governs. Otherwise a reviewer can fail the patch against :39 while it passes (2).
- [ ] **Criterion (7)'s flag case cannot be falsified as worded.** It says the line is queued "when a trade rule and another rule or an ambiguity flag both match one line and the other would decide differently". A flag never "decides" an account. It only forces `?` (0005 §6 `docs/design/proposals/draft/0005-beancount-ledger.md:832`, :861-862). 0005 :838-840 reads "a creditor-ID rule, another memo-pattern rule or an ambiguity flag that would decide it otherwise queues it". Does a flagged trade line always queue, or never? The criterion should state the flag case outright: for example, "a trade line whose token carries a flag is queued". Note also that ch.6 `06-runtime-view.md:232-233` says a trade line is "decided by the trade screens … not by this cascade; stop", while (7) gives it `method = rule`. 0005 governs per ch.6 :256-257, but the brief should cite that it chose 0005's wording.
- [ ] **The design specifies behaviour with no criterion.** Brief :54 says the loader "refuses a file that is not a regular file of the user", mirroring `staging.py:306-312` (`st_uid` and mode `& 0o077`). It also sets a default path under `$XDG_CONFIG_HOME/autobook/rules.toml`. Neither appears in criteria (1)-(8). The privacy refusal is a user-visible failure mode for a file holding personal data (AGENTS.md *User rules are personal data*). Either add a red→green criterion (a 0644 file is refused, a symlink or non-regular file is refused, and the message holds no content) or drop the check from this slice. As it stands, Check cannot hold Do to it.
- [ ] **A falsifiability citation does not resolve in the target.** Brief :27 cites `engine/scripts/run-verify.sh:7-9` and `:22-24`, but no `run-verify*` exists anywhere in the target checkout (Glob). It presumably lives in the PDCA instance repo. Worth saying so, so that "Do must cite path:line on `main`" (:37) is not applied to it. The posture itself (import inside test bodies, not in fixtures) is sound.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T5 Judgment — Count disagreements with the existing kNN tier in the historical report and cover them with a regression test — an accepted kNN prediction and a matching memo rule proposed different accounts in a synthetic run, but the report counted zero conflicts (AGENTS.md:497, src/autobook/pipeline/rules.py:830, tests/test_rules.py:484).; `src/autobook/pipeline/rules.py:728`: whether rules disagree is decided on `(rule.target, rule.splits)`, but no test pins the `splits` half. The mutant `len({rule.target for rule in deciding}) > 1` **survives all 159 tests**. Under that mutant, two creditor-ID split rules at the same priority, `s1` (`Expenses:A` fixed 1000 + remainder) and `s2` (`Expenses:A` fixed 2000 + remainder), both have `target=None`. They "agree", and `s1` decides with `pre_markable=True`. That breaks criterion (2), "if they disagree on the target, the row is queued", for split rules. The current code behaves correctly: my direct probe gets `rules-disagree (s1, s2)`. So this is a missing test, not a wrong result. Add a split-vs-split disagreement case (and a split-vs-target one) to the criterion (2) tests.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
