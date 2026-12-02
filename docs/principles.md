# Planning Principles — solution-design discipline for briefs

> **Status:** living document. **Owner:** Eduard Ralph.
> **Counterpart:** [`fork-discipline.md`](fork-discipline.md) — the **Check**-closing /
> contribution discipline; this file governs **Plan**-time solution design. The two are
> a deliberate pair, one per PDCA beat (doc map below).
> **Why this exists.** A brief that names a *solution mechanism* (a probe, a guard, a
> helper) instead of the *property the fix must restore* seats the fix shape before Do
> reasons about it — and no downstream gate can recover the right shape from a wrong
> success criterion. This document gives Plan the rules and a sourced invariant
> catalogue so it states the right success property before Do ever runs. It was born
> from a real cycle where a symptom-guard shipped where cause-removal was the correct,
> comparably small fix — caught only at human review, one rework round-trip too late.
>
> **Two layers.** This reference layer is the *library*: document a principle here
> freely (near-zero cost). The *active layer* — the brief-template `Invariant to
> restore` field, the planner's minimalism qualifier, and the Plan-exit gate — is the
> small set the brief actually asks about, on the matching defect category (§6). The
> reference layer holds knowledge; the active layer is the few questions worth
> interrupting planning to ask every relevant time. Graduate a principle from reference
> to active only on evidence it is being missed (§8).

**Doc map — the generic-doctrine pair and its instance answers:**

| Doc | PDCA beat | Layer |
|---|---|---|
| [`principles.md`](principles.md) (this file) | **Plan** — solution-design discipline | generic doctrine (templated) |
| [`fork-discipline.md`](fork-discipline.md) | **Check** — closing / contribution discipline | generic doctrine (templated) |
| [`INTEGRATION.md`](INTEGRATION.md) | all — the concrete per-project answers | instance |

---

## 1. Process principle — minimalism is scoped to behavioural bug fixes

- **1.1** In bug-fixing, the target is the smallest reviewable, low-risk delta against
  code you do not own.
- **1.2** The maxim does **not** apply when a fix touches *structure* — what runs at
  load/import, object lifetime, where work happens. There the target is the smallest
  change that **restores the invariant** (§5), not the smallest diff. A named invariant
  takes precedence over diff size.
- **1.3** New-feature work is not governed by minimalism at all.

> Why: when "minimal" is the only *named* currency in the room, it wins by default —
> even on a structural fix where it is out of scope per 1.2. Name the invariant so it
> has something to lose to.

## 2. Process principle — a cost used to reject an alternative must be checkable

- **2.1** Rejecting an alternative on cost requires a **verifiable basis** — a diff
  sketch or a concrete line count someone can check — never an adjective ("heavier",
  "larger", "touches every reader").
- **2.2** A precise estimate of the *wrong* comparison is still wrong. If a named
  invariant is in play, cost-vs-minimalism is not the deciding axis (1.2 governs).
  Estimation is the **backstop**, not the decision.

> Why: an unquantified "heavier" is exactly how a cheaper, better fix gets discarded.
> Make the cost claim checkable and the false ones fall away.

## 3. Process principle — a brief states the invariant, not a solution

- **3.1** Scope names the **defect to remove**. It must **not** name a probe, guard, or
  helper (a capability check, a `hasattr`, a `try/except import`). Naming a mechanism
  seats the fix shape before Do reasons about it.
- **3.2** The invariant is **quantified over the defect category**, not the repro file.
  **Self-test:** *could Do satisfy this by guarding a single module?* If yes, it is the
  narrow symptom-sentence — widen it until a one-module patch visibly fails it.
- **3.3** Mechanism is left to Do; Do prefers removing the cause over guarding the
  symptom.

> The self-test is the load-bearing rule: a success criterion narrow enough to be met
> by guarding one module is narrow enough to let the wrong fix pass. Widen it until only
> the real requirement satisfies it.

## 4. Sourcing principle — invariants come from named, citable sources

- **4.1** Domain invariants live in the catalogue (§5), each with a source and a
  provenance tier.
- **4.2** When Plan classifies a brief into a defect category (§6 mapping), it pulls the
  matching invariant **and its citation** into the brief's `Invariant to restore` field.
- **4.3** A sourced invariant can override "minimal" in a Do/Check argument; an
  unsourced intuition cannot. This is the content Principles 1–3 operate on — without
  it, "state the invariant" (3) just produces a plausible-sounding guess, which lands
  back on the narrow sentence.

---

## 5. The invariant catalogue (sourced) — **project-provided**

> **Scaffold — the template ships the structure; your project fills the content.** Each
> entry is one invariant: a one-line property the fix must make true, a **citable
> source**, and a **provenance tier**. A planner reading this must be able to see *which
> family* an invariant draws its authority from, so keep the tiers separate. Mark an
> entry `[ACTIVE]` when it also appears in the §6 mapping. Tag each citation
> authoritative / corroborating / illustrative per §7.

The target repo is **Autobook** (`../autobook`). Its two written rule sources are
[`AGENTS.md`](../../autobook/AGENTS.md) (§*The ledger-package boundary is load-bearing*,
§*Hard rules for anything touching a ledger*, §*Classification rules*, §*Privacy rules*,
§*Documents*, §*Review interface rules*, §*Dependencies and licence*) and the design:
**proposal 0005** (`docs/design/proposals/draft/0005-beancount-ledger.md`, OFX
statements into a Beancount v3 ledger), with proposals 0002 (bills from paperless) and
0004 (rules first) applying as 0005's *Relation to the other proposals* lists, described
in `docs/design/architecture/`. Proposals 0001 and 0003 are the earlier GnuCash design;
0005 replaces them, and nothing here cites them (Ralphovi/autobook#112). Entries below
cite those sources by section; `[ACTIVE]` marks the ones that also appear in §6.

### Tier A — language / platform canon

Rules that hold for any Python code, with a standards-level source. Tier A supplies the
*prohibition* only; the exact type Autobook actually uses is Tier B.

- **A1 `[ACTIVE]` — A monetary value must never be held in binary floating point.**
  IEEE-754 binary64 cannot represent most decimal fractions exactly, so arithmetic on it
  is not value-preserving and errors accumulate silently rather than raising.
  *Source:* Python Tutorial, *Floating Point Arithmetic: Issues and Limitations*
  (`docs.python.org/3/tutorial/floatingpoint.html`) — **authoritative**; `decimal` module
  rationale (`docs.python.org/3/library/decimal.html`) — **authoritative**.
- **A2 `[ACTIVE]` — A resource acquired for a run is released in a `finally`,
  unconditionally.**
  `finally` is the only construct that runs on every exit path including an unhandled
  exception; any other placement leaks the resource on the path that matters (the writer
  lock, a downloaded document, a scratch file).
  *Source:* Python Language Reference, *The `try` statement*
  (`docs.python.org/3/reference/compound_stmts.html#the-try-statement`) —
  **authoritative**.
- **A3 — A file is replaced by an atomic exchange, never a plain rename, and durability
  is ordered by `fsync`.** `renameat2(…, RENAME_EXCHANGE)` swaps two paths atomically, so
  what was at the target an instant before survives at the other path and can be checked;
  a plain `rename` overwrites a save that got in after the last hash. A rename is durable
  only after its directory is `fsync`ed. Linux-only; where the exchange is unavailable
  Autobook refuses rather than fall back.
  *Source:* `renameat2(2)`, `fsync(2)` (Linux man-pages) — **authoritative**; proposal
  0005 §10.6 — **corroborating**.

### Tier B — framework / library canon

**Version pinned: Beancount v3 (`beancount>=3.2,<4` in Autobook's `pyproject.toml`);
Fava `>=1.30,<2` is a test-only tool (`noxfile.py` `TEST_DEPS`), never a runtime
dependency.** Where a citation names Beancount behaviour, the B0 spike tests under
`../autobook/tests/ledger/` are the checkable artifact; re-run them before a brief leans
on a behaviour across a Beancount upgrade.

- **B1 `[ACTIVE]` — Money is `Decimal` built from integer cents, printed with exactly two
  decimals, and every posting carries an explicit amount whose sum Autobook checks
  itself.** The hazard is `Decimal(float)`, which accepts a float without complaint.
  Beancount infers a tolerance of half the last printed digit, so two-decimal postings
  that are off by half a cent load without error — the loader is not the sum check. A
  posting left for Beancount to fill in is never written. This is A1's positive form.
  *Source:* Beancount documentation, *Precision & Tolerances* (v3) — **authoritative** for
  the tolerance; AGENTS.md §*Hard rules* (*Money is exact*, *Every posting has an
  explicit amount*) — **authoritative** as the project rule; proposal 0005 §10.2 —
  **corroborating**.
- **B2 `[ACTIVE]` — The loader's arithmetic depends on the `Decimal` context, so a load is
  run under an explicit one.** Beancount divides a `@@` total or a `{{…}}` total cost into
  a per-unit number while loading; under the caller's context (or the process's
  `DefaultContext`) that number, and every hash over it, changes with precision. The
  reader loads under a fixed 28-digit, round-half-even context with every setting given.
  A total loads exactly only when total ÷ units terminates within 28 significant digits;
  that is necessary, not sufficient, so the writer checks every cost and price row's
  loaded weight exactly.
  *Source:* `decimal` module, *Context objects* (`docs.python.org/3/library/decimal.html`)
  — **authoritative**; proposal 0005 §18.4 and `tests/ledger/test_cost_price.py`
  (Ralphovi/autobook#138, B0 spike 5) — **corroborating** (measured).
- **B3 — Beancount has no lock, and Fava and editors write to the same files.** Fava
  reloads only when a watched path's mtime exceeds the highest it has seen; until then a
  Fava write uses line numbers from the old content, and a Fava write that read the file
  before Autobook's exchange can rewrite it afterwards. vim and nano warn before saving
  over a replaced file. Only compare-before-replace, the checked exchange (A3) and the
  read-back guard against them; dating the replacement after every ledger file is best
  effort.
  *Source:* proposal 0005 §10.6; `tests/ledger/test_fava.py` (Fava 1.31) and the
  editor results in architecture ch.10 (Ralphovi/autobook#138, B0 spike 4) —
  **corroborating** (measured).
- **B4 — An included file does not inherit the main file's root-name options.** The
  parser rejects renamed roots in an include that does not repeat the five
  `name_assets` … `name_expenses` options, so `autobook init` copies them into the owned
  file's header and every run compares them with the main file's.
  *Source:* proposal 0005 §10.1 (verified in B0, Ralphovi/autobook#133) —
  **corroborating**.

### Tier C — internal project invariants

Autobook's own written rules. No external canon is claimed for any of them; the backing
is the rule itself, and for C1 and C17 a gate.

- **C1 `[GATED]` — The ledger-package boundary.** Only the ledger package imports
  `beancount`; nothing imports `ofxstatement`; nothing imports `gnucash` except the export
  half of the one-off conversion; nothing outside the ledger package parses ledger text;
  everything else reaches the ledger through the typed contracts (`corpus`, `coa`,
  `existing`, `apply-in`, `apply-out`). *Rationale:* it keeps input, pipeline and staging
  testable against fixtures with no ledger on disk, and every rule about writing in one
  place. *Mechanically enforced* by ruff `flake8-tidy-imports.banned-api` (`gnucash`,
  `ofxstatement`) and the AST test `tests/test_import_boundary.py` (`beancount`), both in
  `nox -s gate`, so it is deliberately **not** in §6 — see the note there. *Source:*
  AGENTS.md §*The ledger-package boundary is load-bearing*; proposal 0005 §3.
- **C2 `[ACTIVE]` — Autobook writes only transactions, only to the owned file, and never
  changes an entry it did not create.** Never `open`, `close`, `balance`, `pad`, `price`,
  `commodity`, `plugin` or `include` (the owned file's root-name header, B4, is the one
  exception); never edit another file; never write to a matched entry; never regenerate
  the owned file — append, and on undo remove exact spans. *Rationale:* an account under
  the wrong root does not error, it misreports forever; balance assertions are the user's
  only independent audit; the user and Fava edit the owned file too. *Source:* AGENTS.md
  §*Hard rules* (*Write only to the owned file*, *Never create accounts*, *Never write
  `balance` or `pad`*, *Never change an entry*, *Never regenerate*); proposal 0005 §10.1.
- **C3 `[ACTIVE]` — A batch is booked whole or not at all, and a row counts as applied
  only after the read-back and every assertion.** One Autobook writer at a time (the
  writer lock, taken before the review file is parsed or the ledger read); compare every
  ledger file and the resolved include set before replacing, loading from a snapshot;
  replace by the checked exchange (A3), keeping every displaced version as a recorded
  pre-image and never deleting one; the journal durable before the exchange; a failed
  read-back or assertion restores the previous content and marks nothing applied; a
  refusal leaves every ledger file byte-identical. *Rationale:* Beancount has no lock
  (B3) and there is no distributed transaction between ledger and staging, so each of
  these closes a window in which a save is lost or a batch is half-counted. *Source:*
  AGENTS.md §*Hard rules* (*A batch is booked whole*, *Compare before replacing*, *One
  Autobook writer*, *Read back, then report*, *The assertions*, *Writes are durable in
  order*, *A refusal writes nothing*); proposal 0005 §10.3, §10.6.
- **C4 `[ACTIVE]` — Every row is written at most once, and only what was written is
  undone.** The proposal ID (`AB-` + a ULID, `^AB-[0-9A-HJKMNP-TV-Z]{26}$`) goes in
  `autobook-id` **only on entries Autobook creates**; a matched entry gets nothing, and
  staging records it (`matched_entry`, copied to `applied_entry` only once validated). A
  re-run drops created rows found by `autobook-id` and matched rows by their recorded hash;
  an interrupted batch is validated against its journal's baseline, never because its
  IDs are present; a missing entry is reported, never re-created. Undo removes an entry
  only when it is a staged `create`/`create_split` of that batch **and** in the owned file.
  *Source:* AGENTS.md §*Hard rules* (*The proposal ID*, *`autobook-id` only on entries
  Autobook creates*, *An interrupted batch is validated*, *Idempotency on re-run*, *A
  missing entry is reported*, *Undo is narrow*); proposal 0005 §10.4, §10.5.
- **C5 `[ACTIVE]` — One economic event is booked once.** Every transfer row goes through a
  `match_existing` search **in the row's source account** before classification, on net
  movement **and currency**; candidates exclude entries already claimed for that source
  account, and a pending match claims too; an ambiguous or absent match queues, never
  guesses; an orphaned claim pauses matching for the whole source account; a created row
  never posts back to its source account; a matched hand-written entry is identified by
  Autobook's field-delimited content hash, never by file and line nor by Beancount's
  `hash_entry`. *Rationale:* an applier that only creates double-books every transfer,
  and balances then drift with no error. *Source:* AGENTS.md §*Hard rules* (*A transfer
  is booked once*, *`match_existing` searches the row's source account*, *A pending match
  claims too*, *A claim outlives an edit*, *A created row never posts back*); proposal
  0005 §7, §8.2.
- **C6 `[ACTIVE]` — A statement is admitted whole or not at all, and is never repaired.**
  Any admission failure (parse, a correction record, a line missing date/amount/currency,
  an unknown account ID, an undeclared currency, lines that do not add up to the stated
  balances, an unresolvable overlap, an inconsistent repeated bank ID) rejects the whole
  statement with its reason recorded and stages no line; only an admitted statement is
  skipped on its checksum. Lines and amounts come from the OFX file only. *Rationale:* a
  partly admitted statement makes every later balance check lie. *Source:* AGENTS.md
  §*Hard rules* (*A statement is admitted whole*, *Only an admitted statement is
  skipped*, *Autobook does not second-guess*), §*Documents*; proposal 0005 §2, §5.
- **C7 `[ACTIVE]` — No price, cost, rate or currency Autobook did not read.** Never fetch
  a quote or exchange rate, never apply a rate taken from one amount to another, never
  round to make a sum work — queue the line. The currency comes from the statement and is
  checked against the accounts' `open` directives; no hard-coded `EUR`. An account not
  open on the row's date queues the row. Lots are reduced as the ledger's own booking
  method selects them, named explicitly; an ambiguous reduction queues; Autobook never
  chooses a booking method. *Source:* AGENTS.md §*Hard rules* (*No price or cost*, *The
  currency is read*, *Accounts must be open*); proposal 0005 §18; ADR-0006 (Proposed).
- **C8 `[ACTIVE]` — A threshold moves on backtest evidence across the corpus, never to
  fix one miss.** Both abstention gates — nearest-neighbour distance and vote margin —
  must pass; failing either falls through and does not lower a threshold. Thresholds are
  calibrated with a **rolling-origin** backtest on the **novel-memo** stratum, never
  leave-one-out. *Rationale:* a unanimous vote among distant neighbours is a sparse
  region, not confidence; widening to capture one annoying transaction degrades precision
  everywhere and silently. *Source:* AGENTS.md §*Classification rules*; proposal 0005
  §6.2; proposal 0004.
- **C9 — Splits are rules-tier only.** kNN and the LLM return a single destination
  account; the corpus stays two-posting-only. A computed split that does not sum to the
  line's amount fails the row loudly. *Source:* AGENTS.md §*Classification rules*,
  §*Hard rules*; proposal 0005 §6.1.
- **C10 — One precedence table governs classification.** Creditor-ID rule → confirmed,
  shadow-passed document-keyed rule → ambiguity flag (forces `?`) → memo-pattern rule →
  kNN → LLM; a rule's `priority` orders rules within a tier only. Trade recognition and
  the FX-leg gate are structural checks outside the table. *Source:* AGENTS.md
  §*Classification rules*; proposal 0002 §5.1; proposal 0005 §6, §7, §18.1.
- **C11 — The LLM's label space is the live chart of accounts, and its rows are never
  pre-marked** until shadow mode has measured `method=llm` precision. Output is validated
  against accounts open on the row's date, allowing its currency, outside the Equity root;
  temperature 0; the model ID is in the version tuple. *Source:* AGENTS.md
  §*Classification rules*; proposal 0005 §6.3, §9.3.
- **C12 — `out_of_scope` rows are excluded from the review queue and from coverage and
  drift metrics.** *Rationale:* left in the queue they are permanent phantom work; left
  in the metrics they hold coverage low until the drift detector's threshold is lowered
  past usefulness. *Source:* AGENTS.md §*Review rubric* (*Out-of-scope rows*); proposal
  0005 §1, §8.
- **C13 — Corpus provenance is structural.** Every row is `observed` (the ledger reader)
  or `corrected` (staging); synthetic rows cannot enter the index. *Source:* AGENTS.md
  §*Classification rules*; proposal 0005 §4.4, §6.2.
- **C14 — Normalisation lives in the pipeline, and the normaliser version is part of the
  gate tuple.** Never in an ofxstatement plugin or the driver. *Source:* AGENTS.md
  §*Classification rules*; proposal 0005 §6.4.
- **C15 — Redaction happens at the model-adapter boundary, and transactions are never
  collected or committed.** The adapter sends normalised merchant token, amount and sign
  — never the raw memo or document content. Local backend by default; a remote one
  receives only pack/allowlist tokens (otherwise the LLM abstains) and accounts as numeric
  indices, never names. Counterparty IBANs are local-only; credentials live in the Secret
  Service. *Source:* AGENTS.md §*Privacy rules*; proposal 0005 §15.
- **C16 — Approval is the saved review file, parsed by ID and strictly.** Nothing reaches
  the ledger that was not marked `a` in the review file being applied, with exactly the
  account, amount, currency and date shown. An unknown or repeated ID, an unknown status
  char, an unparseable account, or a mismatch aborts the whole batch with a line number
  and applies nothing; accounts are validated against the live CoA at parse time; a stale
  review is refused by the version gate. *Source:* AGENTS.md §*Review interface rules*,
  §*Hard rules* (*A refusal writes nothing*); proposal 0005 §9.3, §12.
- **C17 `[GATED]` — A library Autobook imports is compatible with GPLv2.** Beancount is
  GPL-2.0-only; Apache-2.0, GPL-3.0 and LGPL-3.0 are not compatible. *Mechanically
  enforced* by `nox -s licences` inside `nox -s gate` (ADR-0007); an exception is never
  written for a library Autobook's own code imports. *Source:* AGENTS.md §*Dependencies
  and licence*; ADR-0005, ADR-0007; proposal 0005 §13.
- **C18 — Documents are evidence, never the reference.** A link changes no amount, date
  or account and creates no posting; it is written only on created entries
  (`autobook-doc`), recorded in staging for a matched one; the paperless stamp is never
  read back; a document feeds a rule only with a confirmed correspondent association.
  *Source:* AGENTS.md §*Documents*, §*Classification rules*; proposal 0002 §4–5 as
  changed by proposal 0005 *Relation to the other proposals*.
- **C19 — Document content stays out of staging, logs and models.** Only IDs, checksums,
  amounts and dates; downloads live under `$XDG_RUNTIME_DIR/autobook/`, mode 0600,
  removed in `finally` (A2). *Source:* AGENTS.md §*Documents*, §*Privacy rules*; proposal
  0002 §7.
- **C20 — Autobook is not the driver.** It starts no editor or other program and fetches
  no statement; a separate driver calls its commands and reads exit codes and `--json`.
  *Source:* AGENTS.md §*The ledger-package boundary is load-bearing*; proposal 0005 §3,
  §4.
- **C21 — Unattended runs touch only synthetic ledgers.** CI and the PDCA driver run
  ledger, conversion and paperless tests only against ledgers and books the tests build;
  a real ledger or GnuCash book is opened only by a human, attended. *Source:* AGENTS.md
  §*Required PR gates* (*Unattended runs only touch synthetic ledgers*).

## 6. Category → invariant mapping (the active layer) — **project-provided**

> **Scaffold.** When Plan classifies a brief into one of these categories, it MUST pull
> the invariant **and its citation** into the brief's `Invariant to restore` field
> (Principle 4.2). Fill this with the categories that have a **real shipped failure**
> behind them (§8) — keep it short; enforcement is rationed, not exhaustive.

**Deviation from §8, stated deliberately.** Autobook's first four cycles (build steps
2a–2d) were pipeline-only, and nothing has yet written to a ledger, so on a literal
reading of §8 this table would be empty until a cycle shows a miss. The five rows below
are seeded anyway, on the rationale AGENTS.md gives for its own hard rules: *"Every rule
below that looks pedantic is there because the failure it prevents is invisible."* Each
row's violation produces a **wrong ledger rather than an error** — so "wait for evidence
of a miss" would mean waiting for a corrupted ledger, and the evidence bar §8 protects
against checklist growth is the wrong instrument here. Nothing else is seeded; the rest
of §5 stays reference-layer and graduates on evidence.

| Defect category | Invariant Plan must state | Cite |
|---|---|---|
| **Monetary representation** — any code path carrying an amount, unit, cost or price, including tests and fixtures | Amounts are exact: `Decimal` from integer cents, printed with two decimals; no `float` anywhere (`Decimal(float)` converts silently); integer `cents` in rule files; every posting has an explicit amount and Autobook checks the zero sum itself, not Beancount's tolerance; the load runs under an explicit `Decimal` context and cost/price weights are checked exactly; no rate, price or currency Autobook did not read. | A1, B1, B2, C7 |
| **Ledger write** — anything that writes, replaces, recovers or undoes in the owned file | Only transactions, only in the owned file, never touching an entry Autobook did not create, appended never regenerated; under the writer lock, compare-before-replace by checked atomic exchange with every displaced version kept; whole batch or nothing; applied only after read-back and assertions; a refusal writes nothing; resources released in `finally`. | A2, A3, C2, C3 |
| **Idempotency / double-booking** — apply paths, recovery, undo, correlation, `match_existing` | One economic event is booked once — transfers across batches included, matched in the source account on amount and currency with per-account claims — and a batch is re-runnable after any crash and reversible only by its own `autobook-id` in the owned file. | C4, C5 |
| **Statement admission / document linking** — any code path that admits a statement, pairs a bill with a row, or writes a document link | The OFX statement is the reference and is admitted whole or not at all, never repaired; a link is used only when confirmed and unambiguous, changes nothing else, is written only on created entries, and carries no document content anywhere. | C6, C18, C19 |
| **Classifier accuracy complaint** — "it mis-booked X" | Thresholds move on backtest evidence across the corpus, not on the reported transaction; both abstention gates must pass, and falling through is the correct outcome, not a failure to fix. | C8 |

**Why C1 and C17 are not here.** The ledger-package boundary and the licence rule are
already mechanical gates inside `nox -s gate` (ruff `banned-api`, the import-boundary
test, `nox -s licences`). Per AGENTS.md's own rubric — *"when a defect class recurs, it
graduates to a gate and drops out of review scope"* — a gated class does not also need
Plan to restate it. Adding it would be the checklist growth §8 warns about.

The last row is the one that earns its place on §3 grounds rather than corruption: a
brief reading *"fix the misclassification of X"* invites Do to widen a threshold, which is
precisely the symptom-guard-instead-of-cause fork this document exists to prevent, and it
is the single most likely brief Autobook will receive once the backtest runs on real
history.

Everything not in this table stays reference-layer (§5); promote a category here only on
evidence (§8).

---

## 7. Provenance honesty rules (keep the catalogue citable)

- **Cite for what the source says, not an inflated ruling.** If a source documents a
  hazard while adding a feature, it does not necessarily *forbid* the thing — cite the
  standing rule for the prohibition and the newer source as corroboration.
- **Check a standard's status and target version.** Draft/Rejected ranks below
  Final/Accepted; a rule accepted for a runtime version you do not yet ship is
  corroborating, not yet enforceable. Note status and version beside each citation.
- **Authoritative vs illustrative.** Official specs and vendor docs are authoritative;
  blog posts and war-stories are illustrative — tag them so, and cite the rule from the
  page that actually *states* it, not a tutorial that only demonstrates it.
- **Pin the version you target; note where a newer major differs.**
- **Internal invariants don't borrow external authority** — state the rationale.

## 8. Evidence basis & promotion rule

Promote a principle from reference to active (or to a hard gate) only on evidence — the
same bar the act-log applies to process deltas:

- **Active / template-asked:** the symptom-vs-cause fork **recurs** in a category (a
  real failure plus repeated decision-points across cycles). One war-story is enough to
  document a principle in §5; a recurring miss is what graduates it to §6.
- **Hard gate:** reserve for a category with a **real shipped failure**. Everything else
  stays reference until a cycle shows it was missed.

Resist a growing checklist. The discipline that keeps minimalism valuable is the same
one that keeps this set small: knowledge is documented freely (§5); enforcement is
rationed (§6).
