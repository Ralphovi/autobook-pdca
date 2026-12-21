# Design proposal — issue 42 / rules-file-and-precedence

> The Plan artifact for Ralphovi/autobook#42 (build step 8a, scheduled at order 6, "6 + R2",
> of architecture ch.9). The design is already written and merged upstream: proposal 0005
> §6 and §6.1, proposal 0002 §5.1 (the precedence table), proposal 0004 §1 and §4 (rule
> fields), architecture ch.5 *Classifier* and ch.6 §6.3. This file resolves what they leave
> open for implementation. Where they conflict, 0005 wins over 0004/0002, and all of them
> win over this file. Do reads ONLY this file, plus the peer callsites named under
> *Citations expected*.
>
> Decided with the human at Plan (2026-12-10): the rules file is **TOML**. `tomllib` is in
> the standard library, so the gate needs no new dependency and no licence row, and integer
> `cents` cannot silently become a float.

- **Slug:** rules-file-and-precedence
- **Kind:** enhancement (design proposal)
- **Goal:** A user-owned TOML rules file with a strict loader, and a deterministic rule engine that classifies one row through the full precedence order (creditor-ID → document-keyed (an empty seat) → ambiguity flag (forces `?`) → memo pattern → kNN → LLM (an empty seat)). Its result says the proposed account or split postings, the `method`, the `rule_id`, and whether the row **may be pre-marked**. Split templates sum exactly or fail the row. A conflict report shows, over historical rows, where two rules or two tiers disagree. `kind: trade` rules parse and resolve to their settlement source's active clearing account.
- **Success criterion:** On synthetic rules files, corpora and coa contracts, `tests/test_rules.py` shows all of the following:
  - (1) **A flagged merchant is never pre-marked.** With `ambiguity_flags = ["PAYPAL"]`, a row whose token is `PAYPAL .VENDORX` is not pre-markable. This holds when a memo-pattern rule matches it, when only an accepting kNN result would decide it, and when both do; the proposed account may still be shown. A tier-1 creditor-ID rule matching the same row **does** decide it and may pre-mark it (a tier above the flag).
  - (2) **Precedence.** Where a tier-1 and a tier-4 rule both match one row with different targets, tier 1 decides (`method = rule`, its `rule_id`). Where only a tier-4 rule and an accepting kNN result exist, the rule decides. Where no rule matches, an accepting kNN result decides with `method = knn` and no `rule_id`. A rejecting kNN result with no rule yields a queued row with no `method`. **Within one tier, only the matching rules of the highest `priority` present count**: if they disagree on the target, the row is queued and the result names their rule ids, never a memo; lower-priority matches are ignored. A case with two tier-4 rules at the default priority and different targets queues, exactly as `mining.apply_candidates` does (`mining.py:409-413`); a case where the same two rules differ in priority is decided by the higher one.
  - (3) **Splits.** A split template whose fixed postings plus remainder sum to the line's amount yields every posting in integer cents, the source posting first with the ledger sign. A template with only fixed postings that do not sum to the line's amount **fails the row** (queued, reason names the rule id). So does one whose fixed postings exceed the amount (negative remainder). A split template on a kNN or LLM result is impossible by construction.
  - (4) **Cross-tier conflict report.** Over a synthetic corpus, a row matched by a creditor-ID rule targeting A and by a memo-pattern rule targeting B is reported as a conflict between the two rule ids, with counts. The report contains no memo, token, creditor ID or amount.
  - (5) **`auto: false`** proposes but never pre-marks. So does a rule whose id is in the engine's optional **not-`auto` input**, a set of rule ids the caller wants treated as `auto: false` whatever the file says. That input is what #179's staleness feeds, and an empty set changes nothing. A rule whose target is not open on the row's date, or whose currency the account's `open` does not allow, queues the row. So does a rule (or kNN result) whose destination is the row's own source account (0005 §12).
  - (6) **Strict loading.** (`rule_pattern` below means #186's module on the folded base.) Each of these refuses the whole file with an error naming the rule's position and id (`rule[3] (id "rewe")`) and the field, never the pattern text or a creditor ID: an unknown key; a duplicate `id`; `cents` written as a float (`1250.0`) or a string; both `target` and `splits`, or neither (outside `kind = "trade"`); two `remainder` postings; an unknown `created-by`; a `kind = "trade"` rule without `source`, with a `target`, or with a creditor-ID match; a `match` pattern that #186's module refuses (the module's reason is included); a TOML syntax error (the message gives the line tomllib reports).
  - (7) **Trade rules.** A `kind = "trade"` rule matching a line of its source resolves to the active clearing account given for that source, with `method = rule`. With no active clearing account for the source, the line is still recognised as a trade line and queued, never classified by another tier. A trade line that a creditor-ID rule or another memo-pattern rule also matches, with a target other than the clearing account, is queued. **A trade line whose token carries an ambiguity flag is queued** (a flag cannot decide an account; it forces `?`, which for a trade line means queued). A matching kNN result never changes a trade line's result. All of this follows 0005 §6 *trade recognition* (`0005-beancount-ledger.md:836-842`). Ch.6 §6.3 `06-runtime-view.md:232-233` says the trade screens decide instead. Its `:256-257` says 0005 governs where they differ, so 0005's wording is used.
  - (8) **Mined-rule fields load.** A rule written in the test as literal TOML text, with `created-by = "mined"`, `mined_cutoff` (a TOML local date) and `held_out = { coverage = …, correct = … }`, loads with those values. A `held_out` count written as a float, or a `mined_cutoff` written as a string, is refused under (6). **No TOML writer is built here.** `tomllib` only reads, and rendering the text #179 appends is #179's job.
  - (9) **The file is private.** A rules file of mode `0644`, one that is not a regular file (a directory, a FIFO), or one owned by another user (an injected owner lookup) is refused before it is parsed. The message names the path's role ("the rules file") and the reason, never any of its content. A `0600` regular file of the user loads.
- **Falsifiability:** RED is produced on the host by C4-verify (pytest on `tests/test_rules.py` in the per-cycle worktree, synthetic data, no container). The gate reverts the production hunks and keeps the test (`engine/scripts/run-verify.sh:7-9`). Reverted, the rules module does not exist and `classifier.classify` is the `NotImplementedError` stub (`src/autobook/pipeline/classifier.py:447-449`). Each test must therefore import the new module inside its body, never at module level and never in a fixture (a fixture's import error is a setup error, not a failure, and does not count as red; the lesson of #27): a module-level import of a missing module is a collection error that the gate reports UNVERIFIABLE (`run-verify.sh:22-24`), not a red. Imported in the body, every criterion fails as a real test. This posture held for #178.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 186
- **Conflicts with:** none
- **Ordering note:** Wave 2. Do builds on the wave's **folded base**, which carries #186's accepted patch. #186 need not be merged on `main`; if #186 is not accepted, the driver does not schedule this bundle. The PR closes both #42 and #186 (`Closes #42`, `Closes #186`): this bundle is where #186's *Done when* items 2–3 ("in the rule engine", "reported at its rule") are met, through criteria (1)–(2) and (6). It depends on #186 because every `match` pattern compiles through #186's `rule_pattern` module, and the flag matching is #186's. It runs in the same wave as #32 (review render): #32 touches `review_file.py`, `cli.py` and `staging.py`, and this bundle touches `rules.py` (new), `classifier.py` and possibly `mining.py`'s imports. The code sets are disjoint. Both may update architecture ch.5 as built, this bundle only its *Classifier* section and #32 only its review-file section, so the fold applies separate hunks. #179 depends on this bundle (accept appends to this schema; staleness lowers `auto` here).
- **Surfaces:** data
- **Scope:** The rules-file format and its strict loader; the rule engine for tiers 1, 3 and 4 inside the full precedence cascade that also takes a kNN result; split templates; the `kind: trade` variant's schema and resolution; and the cross-tier conflict report as a library function. / out of scope: wiring the cascade into `autobook propose` (disposition, batch gate and staging writes arrive with their own steps; `disposition.py` and `batch_gate.py` stay stubs); document-keyed rules (tier 2, D4 deferred per #182). The seat exists, but a document-keyed `match` key is refused as unknown. Also out of scope: the LLM tail (tier 6, step 8); the trade screens and claims of 0005 §18.1 beyond recognition and resolution (S1, order 7, #127); `autobook rules cluster|test|accept` commands; the candidate file and `trial mine` (#179); rule packs; any change to the kNN index or its thresholds.
- **Difficulty:** high. It is one new module plus the classifier's `classify`, but it fixes a user-facing file format and the single precedence order that the review file, #179 and every later tier inherit. Its correctness turns on several interacting rules: the flag gating, the pre-mark conditions, the sum check and trade recognition. A reviewer has to hold 0005 §6, ch.5's table and ch.6 §6.3 together.
- **External dependencies:** none
- **Test file:** `tests/test_rules.py` (new). The module under test is imported inside test bodies (see *Falsifiability*). **Three existing tests pin the stub this bundle replaces and are edited as part of the change, not as a drive-by:** `tests/test_skeleton.py:22-34` (`IMPLEMENTED`: add the new `autobook.pipeline.rules`, else `:60-71` requires it to be a single `NotImplementedError` stub); `tests/test_knn.py:636-644` (`classifier.__all__` pinned to an exact set: update it to the new truthful set); `tests/test_knn.py:652-654` (`test_the_cascade_entry_point_is_still_the_stub`: delete it, or invert it, if `classify` gains the cascade; keep it if a new function carries the cascade and `classify` stays the stub).
- **Citations expected:** Do must cite path:line on the folded base (`main` plus #186) for every change. `engine/scripts/run-verify.sh` belongs to the PDCA harness repo, not the target: it is cited for the gate's behaviour and is not a target citation. Peer callsites Do MAY open and must reuse, not re-derive:
  - **Creditor ID extraction:** `src/autobook/pipeline/mining.py:154-180` (`_read_creditor_id`, trusted only before `SVWZ+`/`ABWA+`/`ABWE+`, exactly one `CRED+`) and `mining_rows` `:207-218`. The engine MUST take a row's creditor ID from this same function (make it public or move it to a shared place); it must not write a second extractor.
  - **Tier order as the miner applies it:** `mining.apply_candidates` `mining.py:380-421` (tier 1, then flag, then tier-4 agreement). The engine generalises this to rules with `priority`, `auto`, splits and trade; at the default priority, the conflict rule (disagreeing tier-4 matches queue, `mining.py:409-413`) MUST stay the same; `priority` only ever narrows which matches count (criterion (2)).
  - **Pattern compile, match and flags:** #186's `src/autobook/pipeline/rule_pattern.py`, built in wave 1 and present on the folded base this bundle builds on (not yet on `main`). Every `match.pattern` and every flag goes through it. Its function names are #186's Do's choice: read them from the module on the folded base. #186's brief fixes its behaviour (literal form, whitelist compile raising one error type with `<rule id>: <reason>`, match, flag match).
  - **kNN result shape:** `KnnResult` and `KnnIndex.query` at `classifier.py:144-160` and `:356-365` (`accepted`, `account`). The cascade takes the query's result and does not run the query itself.
  - **The coa:** `contracts.CoaAccount` `src/autobook/contracts.py:141-171` (`open`, `close`, `currencies`), for the open-on-date and currency checks.
  - **Strict-config error style:** `src/autobook/config.py:30-34` (the message names section, position and key, never a value). Mirror it.
  - **Design:** proposal 0005 §6 `docs/design/proposals/draft/0005-beancount-ledger.md:823-878` (cascade, trade recognition, split templates, integer cents), §18.1 trade rule `:2922-2945`, §17 money rule `:2772-2776`; architecture ch.5 *Classifier* table `docs/design/architecture/05-building-block-view.md:915-940`; ch.6 §6.3 `docs/design/architecture/06-runtime-view.md:219-282` (cascade order and the pre-mark condition at `:276-279`); proposal 0004 §1 and §4 (fields `created-by`, `mined_cutoff`, held-out score; `auto` default).
- **Prior-art check (triage cycles):** Searched by path. `src/autobook/pipeline/classifier.py` history on `origin/main`: skeleton (`23ce73f`) and the kNN index (`4a94298`); `classify` has stayed a stub. No `rules.py` and no rules file exist. `mining.py` (PR #187, #178) holds the only rule application today, used for candidates. No open or closed PR implements a rules file or engine.
- **Disposition hint:** new-feature

## Motivation

Proposal 0004 makes rules the head of classification: deterministic and auditable, mostly mined, and accepted by a human. R1 measured mined rules at 99.4 % held-out precision on 28 % of rows (#181). Until there is a rules file and an engine, those rules exist only inside the backtest. The review file (#32) cannot show `method = rule`, and #179 has no file to append accepted candidates to.

## Design

**File.** Default path `$XDG_CONFIG_HOME/autobook/rules.toml` (`~/.config/autobook/rules.toml` without it), plus an explicit path argument for tests and callers. No configuration key is added in this slice. The loader refuses a file that is not a regular file of the user, or that has any group or other permission (criterion (9)). Mirror the store's privacy check at `staging.py:306-312` (`_check_private`, owner and mode `& 0o077`): rules are personal data (0004 *Privacy*).

```toml
version = 1
ambiguity_flags = ["AMAZON", "PAYPAL"]            # tier 3; [A-Z0-9]+ words

[[rule]]
id = "rewe"                                       # unique, [a-z0-9][a-z0-9-]*
source = "Aktiva:Bank:Girokonto"                  # optional for user rules; colon form
sign = "out"                                      # optional: out | in
match = { pattern = "^REWE(?!\\w)" }              # tier 4; or { creditor_id = "DE98ZZZ09999999999" } = tier 1
target = "Ausgaben:Lebensmittel"                  # colon form, as in the ledger
priority = 0                                      # optional int; orders within a tier only
auto = true                                       # optional; default true
created-by = "user"                               # user | mined | llm

[[rule]]
id = "versicherung-bundle"
match = { creditor_id = "DE98ZZZ09999999999" }
splits = [
  { account = "Ausgaben:Versicherung:Haftpflicht", type = "fixed", cents = 1250 },
  { account = "Ausgaben:Versicherung:Hausrat", type = "remainder" },
]

[[rule]]                                          # mined, as #179 appends it
id = "mined-0007"
source = "Aktiva:Bank:Girokonto"
sign = "out"
match = { pattern = "^ZETA MARKT(?!\\w)" }
target = "Ausgaben:Lebensmittel"
auto = true
created-by = "mined"
mined_cutoff = 2025-03-31                         # TOML local date
held_out = { coverage = 40, correct = 40 }        # integer counts, never a float

[[rule]]
id = "broker-trade"
kind = "trade"
source = "Aktiva:Broker:Verrechnung"              # required: one settlement source
match = { pattern = "^WERTPAPIERKAUF(?!\\w)" }    # pattern only; no target, no splits
```

The field names above are the proposal. Do may adjust spelling where TOML or the sources demand it, and documents the final schema in the module docstring and in architecture ch.5 *Classifier* ("The rule schema's description covers this variant", #42). Proposal 0005's §6.1 example is YAML. Do also updates that example to TOML, since 0005 is a draft and editable, and says the file is TOML.

**Engine.** Its input is one row (source account, sign, date, amount in cents, currency, normalised token, creditor ID or none), the loaded rules, the coa, an optional `KnnResult`, and the active clearing account per settlement source (typed input; staging's `clearing_accounts` is not read here), and an optional set of rule ids to treat as `auto: false` (criterion (5)). Its output is a frozen result: proposed account or split postings (integer cents, source first, ledger signs), `method` (`rule` | `knn` | none), `rule_id`, `pre_markable: bool`, `trade_line: bool`, and a queue reason when queued. The reason carries ids and enumerated reasons only, never a memo or token, and `repr` carries no personal data (precedent: `normaliser.py:67-78`). Order: trade recognition first (structural, 0005 §6), then tier 1 → tier 2 (empty) → tier 3 flag (sets `pre_markable = False` for everything below) → tier 4 → kNN → tier 6 (empty) → queue. Then the target checks (open on the date, currency allowed, not the source account) and the `auto` rule decide `pre_markable`. The batch gate and the disposition are not part of this result.

**Conflict report.** A function over historical rows (`MiningRow`s and their destinations) and the loaded rules. For each row matched by two or more rules or tiers that disagree, it counts the rows per rule-id pair and per tier pair. Counts only.

## Alternatives considered

- **YAML** (0005 §6.1's example). It needs a non-stdlib parser plus a licence row, and YAML reads `12.50` as a float. Rejected with the human.
- **Wiring the cascade into `propose` now.** That needs disposition and the batch gate, both stubs. It would grow this slice into steps the order puts elsewhere.
- **Flag as a hard queue** (no proposal shown). The cascade (ch.6 §6.3) says the row "stays `?` whatever proposes below": the proposal is shown, never pre-marked.

## Impact & compatibility

New module and file format, with no migration because no rules file exists. `classifier.classify` gains the cascade, or a new function replaces the stub; both work, and Do picks one and keeps `__all__` truthful. Nothing writes to staging or the ledger. Under AGENTS.md this is a classifier change, not a ledger-write or contract change: no NEEDS-HUMAN class applies by default. The pre-mark conditions are a review-safety property, so the reviewer should weigh them closely.

## Open questions

- **Decided with the human at Plan (2026-12-10):** `source` and `sign` are optional for hand-written rules; absent means any. Mined rules always carry both.
- **Decided with the human at Plan (2026-12-10):** a rule's `target` is checked at row time (the row is queued), not at load, as ch.6 says "a rule whose target account no longer exists already fails the row".

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response (revision, 2026-12-10): (1) fixed — #186 is described as built in wave 1 on the folded base, not merged; the driver prepares that base (`engine/scripts/run-verify.sh:10-12`) and holds this bundle if #186 is not accepted; the module's names are read on that base. (2) fixed — criterion (8) is load-only; no TOML writer; rendering the appended text is #179's. (3) fixed — the three stub-pinning tests are named under *Test file*. (4) fixed — the priority rule is stated, and at default priority it equals the miner's conflict rule. (5) fixed — criterion (7) states the flag case outright and cites 0005 over ch.6. (6) fixed — new criterion (9) for the privacy refusal. Also added (for #179): an optional not-`auto` input to the engine, in criterion (5), so #179 never edits this module. (7) fixed — `run-verify.sh` is identified as a harness file.


## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — T5 Judgment — Count disagreements with the existing kNN tier in the historical report and cover them with a regression test — an accepted kNN prediction and a matching memo rule proposed different accounts in a synthetic run, but the report counted zero conflicts (AGENTS.md:497, src/autobook/pipeline/rules.py:830, tests/test_rules.py:484).; `src/autobook/pipeline/rules.py:728`: whether rules disagree is decided on `(rule.target, rule.splits)`, but no test pins the `splits` half. The mutant `len({rule.target for rule in deciding}) > 1` **survives all 159 tests**. Under that mutant, two creditor-ID split rules at the same priority, `s1` (`Expenses:A` fixed 1000 + remainder) and `s2` (`Expenses:A` fixed 2000 + remainder), both have `target=None`. They "agree", and `s1` decides with `pre_markable=True`. That breaks criterion (2), "if they disagree on the target, the row is queued", for split rules. The current code behaves correctly: my direct probe gets `rules-disagree (s1, s2)`. So this is a missing test, not a wrong result. Add a split-vs-split disagreement case (and a split-vs-target one) to the criterion (2) tests.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: - Zero remainder: when a split's fixed postings use up the whole line and the remainder would be 0 cents, queue the row as `split-mismatch` instead of booking a 0-cent posting (something may have changed, e.g. the insurer dropped part of a bundle). Same for a remainder-only template on a 0-cent line. Update the "nothing left over" case in tests/test_rules.py to expect the queue. - Keep everything else as built. In particular the trade-line priority behaviour is accepted: only the highest-priority matching rules of each tier are checked against the clearing account — that is what priority is for. - The forged creditor-ID finding (security, Medium) is accepted as a risk and goes to a follow-up issue; it is not rebuild work. Fitness-to-purpose (library-only milestone) is accepted. - Optional: add the two tests the adversary found missing — a fixed split posting of 0 cents is refused at load, and the first trade rule in file order is named when two match.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  - Zero remainder: when a split's fixed postings use up the whole line and the remainder would be 0 cents, queue the row as `split-mismatch` instead of booking a 0-cent posting (something may have changed, e.g. the insurer dropped part of a bundle). Same for a remainder-only template on a 0-cent line. Update the "nothing left over" case in tests/test_rules.py to expect the queue.
  - Keep everything else as built. In particular the trade-line priority behaviour is accepted: only the highest-priority matching rules of each tier are checked against the clearing account — that is what priority is for.
  - The forged creditor-ID finding (security, Medium) is accepted as a risk and goes to a follow-up issue; it is not rebuild work. Fitness-to-purpose (library-only milestone) is accepted.
  - Optional: add the two tests the adversary found missing — a fixed split posting of 0 cents is refused at load, and the first trade rule in file order is named when two match.
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
