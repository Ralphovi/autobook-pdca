# Design proposal — issue 126 / review-file-spec-review-part (re-plan after iteration 3)

> The Plan artifact for Ralphovi/autobook#126 (build step 6c). The deliverable is a
> **specification document**, not code: `docs/design/specs/review-file/v1.md`, the review
> part of the review-file specification that proposal 0005 §18.1 ("What the review-file
> specification must settle") leaves to it. Binding sources: proposal 0005 (§1, §7, §8.2,
> §10.3, §11, §12, §18.1), AGENTS.md *Review interface rules* and *Hard rules*, ADR-0004,
> `docs/design/templates/spec.md`. Where a source and this brief conflict, the source wins
> and the spec records it as an open question.
>
> **Why this is a re-plan.** Three builds (iterations v1–v3) each fixed the previous
> round's findings and surfaced new ones, and the patch grew from 36 to 50 to 58 KB. The
> human rejected v3 to Plan (2026-12-10) with a list of points to settle here, not in Do.
> This brief settles every one of them (*Settled at Plan* below) and **splits the work in
> two** (*Split* below). The v3 text is the starting point, not something to rewrite:
> `sources/v1-draft-iteration-v3.md` is v3's `v1.md` verbatim. Most of it survived three
> adversarial reviews.
>
> **Decided with the human at Plan.** On 2026-12-10: (a) the spec lands as `status: draft`;
> (b) it covers exactly #126's six topics; (c) it references, never restates, what 0005
> §12/§10.3 and AGENTS.md already define. On 2026-12-11: (d) every point under *Settled at
> Plan*; (e) the split; (f) a stabilisation issue, **#197** ("6f — Review-file
> specification: make it stable"), now carries #126's *Done when* ("stable, and #32 and #33
> point to it"). So the children close their own issues, and #126 closes when they do.

- **Slug:** review-file-spec-review-part
- **Kind:** enhancement (design proposal) — documentation only
- **Goal:** A normative draft spec of the review file's review part exists at `docs/design/specs/review-file/v1.md` (`type: spec`, `status: draft`, `version: v1`, `stability: unstable`, `tracking-issue: 126`), from ADR-0004's template. It settles #126's six topics precisely enough that #32 can render them and #194 can parse and record them, and it references everything else to where it is already defined.
- **Success criterion:** In the patched tree:
  - (1) `v1.md` exists with the front matter above, the template's sections (Motivation, Scope, Conventions, Requirements, Versioning and compatibility, Conformance, Open questions) and the DRAFT banner with RFC 2119 keywords.
  - (2) `docs/design/specs/README.md` indexes it with its status. `docs/design/README.md` no longer says "Autobook has **no specification yet**", names the review-file spec as the first, and keeps the note that the ledger entry format is specified with the writer.
  - (3) Requirements has six numbered normative subsections, R1–R6, one per topic (*Design*). Each states at least one observable input → outcome (accepted and what is recorded, or exit 5 / exit 3 with nothing recorded).
  - (4) Conformance gives synthetic example files inline and a case table mapping every case to an R-number. It includes **every** case named under *Settled at Plan* and *Kept from v3*. A case named there and missing from the table fails this criterion.
  - (5) Scope names each part of the file the spec does not define, with its owner. No Requirements subsection restates the row format, split lines, statuses in general, the header or the stale-review refusal. The framing/encoding/row-ID-form/escaping row names **#32, #194 and #196** and does **not** link architecture chapter 5.
  - (6) `nox -s gate` passes, including `nox -s docs` (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`). Every relative link in the new files resolves, and links stay links: no relative link is turned into inline code to get past the checker.
  - (7) Every fixture is visibly synthetic (`MUSTERMARKT`, `ZETA MARKT`, `Ausgaben:Lebensmittel`, …): no real memo, IBAN, creditor ID, counterparty, employer or bank name.
  - (8) The spec cites proposal 0005 by **section anchor only**, never by line number.
- **Falsifiability:** C4-verify cannot give red→green here. Every touched path is `docs/*` / `*.md`, which `engine/scripts/run-verify.sh:149` classifies as non-behavioural, so it exits UNVERIFIABLE (77, `:156`/`:159`) into §6, as for the earlier docs-only bundles #145, #181, #92 and #182. The deterministic checks are:
  - C4-ci's `nox -s docs`, which is red on a broken relative link;
  - the greps of criteria (1), (2) and (8), which are red on `main` today (`docs/design/specs/` does not exist; `docs/design/README.md:23` says "no specification yet").

  **Plan-blocking harness gap, which the human must fix before Check.** The gate worktree is rebuilt with a plain `git apply` (autobook-pdca `src/pdca_harness/worktree.py:280`). That leaves the new files untracked, and `.github/docs-check/docs_links.py` resolves links only against `git ls-files`. So C4-ci went red in all three rounds on links to the new files, and the new files' own links were never scanned. `git apply --intent-to-add` fixes it; tried at Plan, the new file then appears in `git ls-files`. This is a harness change, not Do's. Until it lands, a C4-ci red that names only links to `docs/design/specs/` is environmental. Do MUST NOT work around it, for example by turning links into inline code as round 2 did.

  Whether the six topics are settled implementably is judged by the human at sign-off, aided by the reviewers.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** none
- **Conflicts with:** none
- **Ordering note:** This parent is split (*Split*): child A, then child B, which depends on A because both write `v1.md`. Downstream: #32 currently says `Depends on: 126`. The flow does **not** re-point a dependent at a split parent's children (autobook-pdca `src/pdca_harness/flow.py:1615-1620`), so after `split --accept`, #32's brief is re-pointed at child B; A comes in through B. #194 → #32, #196 → #32/#194, and #197 → all of them. #186 runs in the first wave too. It amends 0005 §6.1 and touches neither `docs/design/specs/` nor `docs/design/README.md`, so the file sets are disjoint. #186 does shift 0005's line numbers, hence criterion (8).
- **Surfaces:** data
- **Scope:** The review part of the review-file spec, limited to #126's six topics, starting from `sources/v1-draft-iteration-v3.md`, plus the specs index and the one paragraph of `docs/design/README.md`. / out of scope:
  - the writer part: `apply-in`, the batch journal, recovery's use of the approved set, and how apply queues a row (0005 §18.1 assigns it to order 8, #129). Where a review-side rule has an apply-side consequence, the spec states it in one sentence and points to the writer part;
  - framing and encoding limits, the displayed row-ID form, layout and the escaping of echoed text: #32 (renderer) and #194 (parser) build them, and #196 writes them into the spec;
  - everything 0005 §12, §10.3 and AGENTS.md define (row format, split lines, statuses in general, header, stale refusal, hand-back privacy check);
  - any code; any edit to proposal 0005 or 0004; making the spec `stable` (#197); editing tracker issues.
- **Difficulty:** high for the parent: one document, but the contract for the candidate, withdrawal, orphan and `unverified` semantics of two code slices, reviewed against five sections of 0005. Each child is medium.
- **External dependencies:** none
- **Test file:** none: a docs-only patch. C4-verify reports it UNVERIFIABLE to §6 (`engine/scripts/run-verify.sh:149`, `:156`). C4-ci's docs checks and the greps of criteria (1), (2) and (8) are the deterministic checks.
- **Citations expected:** In the spec, section anchors only (criterion 8). In `build-notes.md`, `path:line` pinned as `67232fc:path:line`. Sources at `67232fc`:
  - 0005 §1 no-create visibility, `docs/design/proposals/draft/0005-beancount-ledger.md:128-141`;
  - §7: a rule-excluded row `:1086-1094`; multi-currency sources `:1140-1150`;
  - §8.2 claims, orphans and rebind, `:1237-1372` (regenerated file `:1338-1339`, same choice seen again `:1343-1346`);
  - §10.3 stale refusal and `decide` semantics, `:1515-1556`;
  - §11 `reviews`, `:2443-2454`;
  - §12, `:2477-2596` (pre-marking `:2518`);
  - §18.1: settlement screen `:3085-3125`; *One decision per row* `:3235-3242`; evidence-only decision `:3245-3266`; the list to settle `:3268-3281`;
  - AGENTS.md *Hard rules* `:135`, *Review interface rules* `:585`;
  - #32 and #33 bodies with amendments, `sources/issue-32.md` and `sources/issue-33.md`;
  - v3's draft, `sources/v1-draft-iteration-v3.md`.
- **Prior-art check (triage cycles):** By path: `docs/design/specs/` has no history on `origin/main` at `67232fc` (it never existed). `docs/design/README.md`'s "no specification yet" paragraph came in with `e9983e3` (#101) and is unchanged since (`git log -S`). No open or closed PR on Ralphovi/autobook concerns a review-file spec. Adjacent work: PR #86 (ADR-0004, the spec process and template, merged), PR #82 (docs-immutability, merged; spec index files stay editable), PR #158 (review-file privacy, merged; now 0005 §12's hand-back check) and PR #123 (0005 trim). Related open issues: #196 (base grammar, after #32/#194) and #197 (stabilisation). No conflicting prior work.
- **Disposition hint:** new-feature

## Motivation

0005 §12 fixes the review file's format; §18.1 hands the details of candidates, the approved set, replacement and withdrawal, and "unrelated" to this spec. The #32 and #33 amendments defer "the exact representation" to it. Without it, the renderer and the parser each invent the semantics.

## Design

### Where

- `docs/design/specs/review-file/v1.md`, from `docs/design/templates/spec.md`.
- `docs/design/specs/README.md`: a table of domain, version, status and link (ADR-0004: "the first one creates the folder and its `README.md` index").
- `docs/design/README.md:23-29`: replace the "no specification yet" paragraph as criterion (2) says, and keep the class table.

### The six requirements, and who writes which (see *Split*)

| R | Topic (#126 *Scope*) | Child |
|---|---|---|
| R1 | Candidate lines: which rows show them, identity, fields, read-only fields, `m`, the create over an automatic trade match | A |
| R2 | Indistinguishable and destination-only candidates | A |
| R3 | The approved candidate set (`reviews.baselines`) | A |
| R4 | Replacement and withdrawal: applied rows, orphaned rows (rebind, applied repair, paused account), re-review pre-marking | B |
| R5 | The evidence-only "unrelated" decision | A |
| R6 | `m`/`s`/`x`/`a` on FX-held, other no-create and multi-currency rows (A); on `unverified` rows (B) | A + B |

### Kept from v3

These are resolved in `sources/v1-draft-iteration-v3.md` and survived review. Keep them, with their conformance cases:
- the offer values and their precedence (`evidence_only`, then `orphan`, then `no_create`, then `full`), and the parser judging against the offer in the review record, never the comment or the account column;
- the candidate ID `<row>.<kind><first 12 hex of the review fingerprint>`, kinds `m` and `e`;
- one line per entry across all screens (kind `m` wins);
- the amount column in the searched account and currency, and `(split)` with posting lines;
- read-only fields compared, the description not compared;
- unknown candidate ID → abort, with the real line kept in the case;
- indistinguishable candidates as one line with a count; `m` on it aborts even with different canonical identities;
- the `reviews.baselines` shape (`offer`, `lines`, `shown`, `approved`, `unrelated`), with empty distinct from none and money never a float;
- orphaned `a`/`s`/`u` → abort;
- a rejected FX-held row is `evidence_only`;
- `x` → `a` re-checks the claim under the writer lock;
- a listed `applied` row: its recorded decision is a no-op, anything else aborts (except the orphan repair below);
- a rule-excluded row is a no-create row;
- `unverified`: `a` reapproves, `x` is a group-aware rejection with a new revision, `s` is a no-op.

### Settled at Plan (binding; each needs its conformance case)

1. **`s`/`x` on a no-create row (R6, A).** On a row with the offer `no_create`, `s` and `x` are legal **only if the row's source account is multi-currency**. This matches 0005 §1 ("on a multi-currency source for `m`, `s` or `x`, and on any source whenever it has a match candidate, for `m`") and §7 (`m`, `s`, `x` "stay available" on a multi-currency source). Elsewhere a no-create row takes `?`, `m` on a kind-`m` line, and `u` per R5; `s` or `x` aborts. The review record MUST hold what the parser needs to tell the two apart (for example a distinct offer value). The parser never derives it from the file. Fix v3's *Conventions*/R6 contradiction. **Cases:** E5 with `x` on `2c3d4e` → exit 5; with `s` on `2c3d4e` → exit 5; `x` on a no-create line of `Aktiva:Bank:Waehrungskonto` → accepted.
2. **`a` with `u` (R1/R5, A).** On a row whose proposal is an automatic trade match, the create over the shown candidate is `a` on the row line plus **exactly one** `u`, on the proposed match's line. `a` with any other `u` on that row aborts. The create already binds to every entry shown, which ends the deferral (0005 §18.1), so a second `u` has nothing to record. **Case:** `a`, `u` on the proposed match's line, and `u` on another settlement-evidence line → exit 5, nothing recorded.
3. **Evidence-only `u` on a rejected automatic match (R5, A).** A rejected row shown again for its evidence has the offer `evidence_only`. On it, `u` is legal on every line R5 allows, **including the line of the formerly proposed automatic match**. R1's rule ("`u` on the proposed match's line only with `a`") applies only under the offer `full`. **Case:** a rejected automatic-trade-match row saved as `?` with `u` on the formerly proposed line → exit 0; the judgement is recorded under `unrelated`; the row stays `rejected`; nothing is created and no match is restored.
4. **Settlement evidence in another currency (R1/R3, A).** The settlement screen holds every entry moving the settlement account in the window, at any amount (0005 §18.1 *The settlement screen*), whatever its currency. Such an entry is shown as a kind-`e` line, is in `shown.settlement`, and is never kind `m`.
   - Its amount column shows its net movement in the searched account **in the row's currency** where it has one.
   - Otherwise it shows the movement in the one other currency it moves that account in.
   - Where it moves that account in several currencies, none of them the row's, the line is `(split)` with posting lines.

   Replace v3's "an entry with no movement in the searched currency is not a candidate". It is still not a *match* candidate. **Case:** a EUR row on a multi-currency settlement account with a GBP-only entry in the window → the line is shown in GBP as kind `e` and is in `shown.settlement`; `m` on it → exit 5.
5. **Re-review pre-marking, v3 open question 16 (R4, B).** Decided: where a review lists a row that is `approved` or `unverified` with a recorded **chosen or rebound** match (`match_source` `chosen` / `rebound`), `review-file` writes `m` on that match's candidate line. Saving it unchanged is "the same choice seen again", that row's approval (0005 §8.2: "the candidate line stays in the review file regenerated from it"; "the same choice seen again is a no-op or that row's approval"). Changing it to `-` with the row at `?` is an explicit withdrawal (R4). An automatic match (`search`) is unaffected. **Cases:**
   - decide F1 with `m`, regenerate F2, decide F2 unchanged → the match is kept and the row stays `approved`;
   - the same for a rebound orphan → no orphaned claim is restored, and the pause is unchanged;
   - F2 with the `m` removed → the match is withdrawn as R4 says.
6. **Account paused by an orphaned claim (R4, B).** 0005 §18.1 *One decision per row*: while matching is paused in a source account, "a row that would match is queued, whatever its saved decision"; a rebind `decide` records is provisional and keeps the pause until apply validates it (0005 §10.3). Decided: **`decide` records** the decisions of that account's other rows as for any row (no abort). Apply queues them while the pause holds (one sentence plus a pointer to the writer part). Every orphaned row of the account is decided under the orphan rules, so two orphans can both be rebound in one file. `review-file` writes a `#` comment above such a row naming the pause. **Cases:**
   - an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded;
   - two orphans of one account, both rebound in one file → exit 0.
7. **Applied-orphan repair (R4, B).** It must be operative, as 0005 §18.1 says ("except §8.2's orphan repair"). An `applied` row whose matched hand-written entry was edited afterwards has an orphaned claim, and the review shows it with the offer `orphan`, which takes precedence over the applied-row rule.
   - `m` on a candidate rebinds it: `matched_entry` is the chosen entry's canonical identity, the old value goes to `human_correction`, `match_source` becomes `rebound`, `applied_entry` is cleared and the status is `approved`. No ledger write.
   - `x` releases the claim and rejects the row.

   **Cases:** applied match, entry narration edited → `m` → rebind recorded with `applied_entry` cleared; the same with `x` → `rejected`, claim released, ledger byte-identical.
8. **S2 group-rejection vector (R6 `unverified`, B).** An S2 trade group with an unresolved units sibling. File F1 marks `x` on one `unverified` leg and omits the sibling; a second current review F2 marks the sibling `a`. Expected:
   - F1 → exit 0, every group member `rejected` with a new revision and its claim released;
   - F2 → exit 3;
   - the ledger byte-identical throughout.
9. **Owners of what v1 leaves out (Scope, A).** The Scope row for framing/encoding limits, the displayed row-ID form, layout and the escaping of echoed text names #32 (renderer: row-ID form, escaping), #194 (parser: framing, encoding) and #196 (writes them into the spec). No architecture chapter 5 link.
10. **Closing.** Each child PR says `Closes #<its child issue>` and `Refs #126`. Stabilisation is #197.

### Conformance section

As v3 (E1–E5 inline, then the case table), with the cases above added. Vectors stay prose and fenced examples, not files.

## Split

The human decided to split. Two children, both writing `docs/design/specs/review-file/v1.md`:

- **Child A — candidates and their decisions.** Creates `v1.md`, `docs/design/specs/README.md` and the `docs/design/README.md` paragraph. Writes Motivation; Scope (all six topics listed; settled point 9); Conventions with all four offer values (the `orphan` value's decision rules point to R4); R1, R2, R3, R5; R6's FX-held/no-create/multi-currency part; Versioning; and E1–E3 and E5 with their cases. R4 and R6's `unverified` part are present as headed subsections that say "specified in the next revision (#<child B>)" and carry no normative text. Settled points 1–4 and 9–10. Criteria (1), (2), (5)–(8) in full; (3) and (4) for R1, R2, R3, R5 and R6-FX.
- **Child B — decisions over time.** Depends on A. Fills R4 (replacement, implicit withdrawal, a withdrawn `m`, a claim taken again, applied rows, orphaned rows including rebind, applied repair and the paused account, re-review pre-marking) and R6's `unverified` part, plus E4 and their cases. Settled points 5–8 and 10. Criteria (3) and (4) for R4 and R6, and the whole spec has no "specified in the next revision" placeholder left.

## Alternatives considered

- **One more single build from this brief.** Rejected: three rounds show the surface is too large for one review cycle to converge on.
- **`review-file` never writes `m`** (v3's default). Rejected at Plan: a routine re-review saved unchanged would silently withdraw chosen matches and re-pause whole accounts.
- **`decide` aborts in a paused account.** Rejected: 0005 says such a row is queued "whatever its saved decision". Queuing is apply's, and an abort would block a file that also rebinds the orphan.
- **Land it `stable`, or specify the whole grammar.** Rejected on 2026-12-10 (#197, #196).

## Impact & compatibility

Docs only. #32 renders against the spec, and #194 parses and records against it. Draft until #197.

## STOP discipline

Draft only until Check sign-off. A draft PR MAY be opened; it MUST NOT be marked ready before sign-off accepts.
