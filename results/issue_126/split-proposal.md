<!-- pdca:split-proposal v1 -->
# Split proposal — issue 126

<!-- Authored by the splitter from results/issue_126/brief.md (the re-plan after iteration 3).
     It follows the split the human decided at Plan on 2026-12-11 (brief, *Split*, decision (e)).
     Each child is a complete brief. The parent's Motivation, *Kept from v3* list and binding
     sources bind both children. -->

## Why this slice is oversized

Three builds of the parent did not converge. Each round fixed the previous findings and surfaced new ones, and the patch grew from 36 to 50 to 58 KB. The re-planned brief is 20 KB because it has to carry ten settled points as well as the v3 baseline. The document is one file, but it specifies two different groups of behaviour, and each group is reviewed against different sections of 0005:

1. **Candidates and their decisions, judged within one review file.** These are R1 (candidate lines and `m`), R2 (indistinguishable and destination-only candidates), R3 (the approved candidate set in `reviews.baselines`), R5 (the evidence-only "unrelated" decision) and the FX-held / no-create / multi-currency half of R6. They are all judged against 0005 §1, §7, §11 and §18.1's settlement screen, and they need settled points 1–4 and 9. This group also creates the document: front matter, Motivation, Scope, Conventions (the offer values and their precedence), Versioning, the specs index and the `docs/design/README.md` paragraph. Shipped alone, it is a usable draft. #194 can parse candidate lines, `m`, `u` and the baselines from it, and #32 can render candidate lines.
2. **Decisions over time, judged across reviews and staging state.** These are R4 (replacement, implicit withdrawal, a withdrawn `m`, a claim taken again, `applied` rows, orphaned rows with rebind, the applied repair and the paused account, and re-review pre-marking) and the `unverified` half of R6. They are judged against 0005 §8.2 (claims, orphans, rebind) and §10.3 (stale refusal, provisional rebind, `decide` semantics), and they need settled points 5–8. Almost every v3 review finding that kept the loop open came from here: re-pre-marking, the paused account, the applied-orphan repair and the S2 group vector.

The seam is clean because the first group needs nothing from the second. Conventions defines the `orphan` offer value and its precedence, and points to R4 for its decision rules. R4 and R6-`unverified` stay in the document as headed subsections that say "specified in the next revision" and hold no normative text. So child-1 lands a coherent draft with a declared gap. Child-2 then fills the gap without rewriting anything child-1 settled.

**Seams I considered and did not take.**
- **A third child for R3 (the baselines record).** R1's `shown.settlement`, R2's counted lines and R5's `unrelated` all record into R3's shape, and their conformance cases assert what lands there. On its own, R3 would be a data shape with no decision that uses it, and it would cost a third cycle.
- **Splitting by settled point into parallel children.** Every point edits `v1.md` (Requirements and the shared case table), so every pair would `Conflict with` every other. The convergence report counts that as a split that separated nothing.
- **Two spec files, so that the children could run in parallel.** ADR-0004 gives one spec document per domain version, and both halves share Conventions and the offer values. Two files would put a cross-reference contract inside the spec to save one wave.

## Wave sketch

- **Wave 1: child-1, together with #186.** child-1 creates `docs/design/specs/review-file/v1.md`, `docs/design/specs/README.md` and the `docs/design/README.md` paragraph. #186 amends 0005 §6.1 only, so the two file sets do not overlap and they can run in parallel (parent *Ordering note*). #186 does move 0005's line numbers. That is why both children cite 0005 by section anchor only.
- **Wave 2: child-2, `Depends on: child-1`.** It edits the `v1.md` that child-1 creates: it fills child-1's R4 and R6-`unverified` placeholders, adds E4, and adds rows to child-1's case table. It cannot build until that file exists on the folded base, so this is a true dependency and not just a shared file. The dependency already keeps them in separate waves, so **no `Conflicts with` is declared** on top of it. With two children, a sibling conflict edge would make the convergence report read the split as NOT CONVERGED.
- **Downstream, to fix by hand after `--accept`.** The flow does not re-point a dependent from a split parent to its children (autobook-pdca `src/pdca_harness/flow.py:1615-1620`).
  - **#32** now says `Depends on: 126`. Re-point it to **child-2's id**: #32 renders the pre-marked `m` (point 5) and the pause comment (point 6), which only child-2 specifies. child-1 reaches #32 through child-2.
  - **#197** (stabilisation) should depend on child-2. Again, child-1 comes in through it.
  - #194 → #32 and #196 → #32/#194 stay as they are.
- **Harness gap, unchanged by the split.** The gate worktree is rebuilt with a plain `git apply` (autobook-pdca `src/pdca_harness/worktree.py:280`), which leaves new files untracked and invisible to `docs_links.py`. This hits **child-1** because child-1 creates the files. child-2 only edits `v1.md`, which is tracked on the folded base by then. Fix the gap (`git apply --intent-to-add`) before child-1 reaches Check.
- **Sources are not copied by `--accept`.** Both children start from the parent bundle's `results/issue_126/sources/` (`v1-draft-iteration-v3.md`, `0005-beancount-ledger.md`, `AGENTS.md`, `issue-32.md`, `issue-33.md`). Each child brief points there by path. Copy the files into each child bundle's `sources/` if the builder must not read outside its bundle.

<!-- pdca:child child-1 -->
- **Slug:** review-file-spec-candidates
- **Kind:** enhancement (design proposal), documentation only
- **Defect / goal:** Autobook has no specification yet (`docs/design/README.md:23` says so). The renderer (#32) and the parser (#194) have no contract for candidate lines, the approved candidate set or the "unrelated" decision, so each would invent its own semantics. 0005 §18.1 ("What the review-file specification must settle") and the #32/#33 amendments defer "the exact representation" to this spec. **Goal:** a normative draft spec of the review part exists at `docs/design/specs/review-file/v1.md` (`type: spec`, `status: draft`, `version: v1`, `stability: unstable`, `tracking-issue: 126`), from ADR-0004's template `docs/design/templates/spec.md`. It fully specifies R1, R2, R3, R5 and R6's FX-held / no-create / multi-currency part. It holds R4 and R6's `unverified` part as headed placeholders, which child-2 fills. The starting text is v3's draft, `sources/v1-draft-iteration-v3.md`. It survived three adversarial reviews: keep it, do not rewrite it.

  **Decided with the human at Plan (binding):**
  - The spec lands as `status: draft`.
  - It covers exactly #126's six topics.
  - It references, and never restates, what 0005 §12/§10.3 and AGENTS.md already define.

  Where a source and this brief conflict, the source wins and the spec records the conflict as an open question.
- **Success criterion:** In the patched tree:
  - **(1)** `v1.md` exists with the front matter above, the template's sections (Motivation, Scope, Conventions, Requirements, Versioning and compatibility, Conformance, Open questions) and the DRAFT banner with the RFC 2119 keywords.
  - **(2)** `docs/design/specs/README.md` indexes the spec with its status. `docs/design/README.md` no longer says "Autobook has **no specification yet**". It names the review-file spec as the first spec, and it keeps the note that the ledger entry format is specified with the writer. Keep the class table.
  - **(3)** Requirements has six numbered subsections, R1–R6. R1, R2, R3, R5 and R6's FX-held / no-create / multi-currency part are normative. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
    - R4 is a headed subsection that says only "specified in the next revision (#<child-2 issue>)" and holds no normative text.
    - R6 has an `unverified` sub-part with the same placeholder.
  - **(4)** Conformance gives E1–E3 and E5 inline as synthetic example files, then a case table that maps every case to an R-number. The table includes **every** case named under *Design → Settled points* below and every A-side item under *Design → Kept from v3*. A case named there and missing from the table fails this criterion.
  - **(5)** Scope lists all six topics. It names each part of the file the spec does not define, with that part's owner. No Requirements subsection restates the row format, split lines, statuses in general, the header or the stale-review refusal. The framing / encoding / row-ID-form / escaping row names **#32, #194 and #196** and does **not** link architecture chapter 5.
  - **(6)** `nox -s gate` passes, including `nox -s docs` (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`). Every relative link resolves. Links stay links: no relative link is turned into inline code to get past the checker.
  - **(7)** Every fixture is visibly synthetic (`MUSTERMARKT`, `ZETA MARKT`, `Ausgaben:Lebensmittel`, …). No real memo, IBAN, creditor ID, counterparty, employer or bank name appears.
  - **(8)** The spec cites proposal 0005 by **section anchor only**, never by line number. #186 moves 0005's line numbers in the same wave.
- **Falsifiability:** C4-verify cannot give red→green. Every touched path is `docs/*` / `*.md`, which `engine/scripts/run-verify.sh:149` classifies as non-behavioural, so the run exits UNVERIFIABLE (77, `:156`/`:159`) into §6, as with #145, #181, #92 and #182. The deterministic checks are:
  - C4-ci's `nox -s docs`, which goes red on a broken relative link;
  - the greps of criteria (1), (2) and (8), which are red on `main` today (`docs/design/specs/` does not exist, and `docs/design/README.md:23` says "no specification yet").

  **Harness gap (the human fixes it before Check):** the gate worktree is rebuilt with a plain `git apply` (autobook-pdca `src/pdca_harness/worktree.py:280`). New files stay untracked, and `docs_links.py` resolves links only against `git ls-files`. Until `--intent-to-add` lands, a C4-ci red that names only links to `docs/design/specs/` is environmental. Do MUST NOT work around it.

  The human judges at sign-off, with the reviewers' help, whether R1/R2/R3/R5/R6-FX are settled implementably.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a (new specification). On `main`, `docs/design/specs/` does not exist and `docs/design/README.md:23` reads "no specification yet".
- **Scope (one logical fix) / out of scope:**
  - Create `docs/design/specs/review-file/v1.md` from `docs/design/templates/spec.md`.
  - Create `docs/design/specs/README.md`: a table of domain, version, status and link. ADR-0004: "the first one creates the folder and its `README.md` index".
  - Replace the paragraph at `docs/design/README.md:23-29` as criterion (2) says.
  - In `v1.md`, write:
    - Motivation;
    - Scope (all six topics, plus settled point 9);
    - Conventions, with every offer value and its precedence (`evidence_only`, then `orphan`, then `no_create`, then `full`, plus whatever settled point 1 adds). The `orphan` value's decision rules point to R4;
    - R1, R2, R3 and R5;
    - R6's FX-held / no-create / multi-currency part;
    - the R4 and R6-`unverified` placeholders;
    - Versioning;
    - E1–E3 and E5 with their cases;
    - Open questions.

  Out of scope:
  - R4 and R6's `unverified` part, and E4 (child-2);
  - the writer part: `apply-in`, the batch journal, recovery's use of the approved set, and apply's queueing (#129). Where a review-side rule has an apply-side consequence, the spec states it in one sentence and points to the writer part;
  - framing and encoding limits, the displayed row-ID form, layout and the escaping of echoed text (#32, #194, #196);
  - everything 0005 §12, §10.3 and AGENTS.md define;
  - any code;
  - any edit to 0005 or 0004;
  - making the spec `stable` (#197);
  - editing tracker issues.
- **External dependencies:** none
- **Test file:** none. This is a docs-only patch: C4-verify reports UNVERIFIABLE to §6 (`engine/scripts/run-verify.sh:149`, `:156`). C4-ci's docs checks and the greps of criteria (1), (2) and (8) are the deterministic checks.
- **Difficulty:** medium
- **Surfaces:** data
- **Citations expected:** In the spec, section anchors only (criterion 8). In `build-notes.md`, `path:line` pinned as `67232fc:path:line`. Sources at `67232fc`, all in `docs/design/proposals/draft/0005-beancount-ledger.md` unless named otherwise:
  - 0005 §1, no-create visibility: `:128-141`;
  - §7, rule-excluded row: `:1086-1094`;
  - §7, multi-currency sources: `:1140-1150`;
  - §11 `reviews`: `:2443-2454`;
  - §12: `:2477-2596`;
  - §18.1, settlement screen: `:3085-3125`;
  - §18.1, evidence-only decision: `:3245-3266`;
  - §18.1, the list to settle: `:3268-3281`;
  - AGENTS.md *Hard rules* `:135` and *Review interface rules* `:585`;
  - `sources/issue-32.md`, `sources/issue-33.md` and `sources/v1-draft-iteration-v3.md` (copied into this bundle from #126's).
- **Prior-art check (triage cycles):** `docs/design/specs/` has no history on `origin/main` at `67232fc`. The "no specification yet" paragraph came in with `e9983e3` (#101) and has not changed since. No PR concerns a review-file spec. Adjacent work, all merged: PR #86 (ADR-0004 and the template), PR #82 (docs immutability; spec index files stay editable), PR #158 (review-file privacy) and PR #123. Iterations v1–v3 of #126 were rejected to Plan; this child keeps v3's A-side text.
- **Disposition hint:** new-feature
- **Ordering note:** Wave 1, alongside #186 (disjoint files). child-2 depends on this child. #32 is re-pointed at child-2, not at this child. Closing: the PR says `Closes #<this child's issue>` and `Refs #126`.

## Design

### Kept from v3 (keep these, with their conformance cases)

- The offer values and their precedence. The parser judges against the offer in the review record, never against the comment or the account column.
- The candidate ID `<row>.<kind><first 12 hex of the review fingerprint>`, with kinds `m` and `e`.
- One line per entry across all screens (kind `m` wins).
- The amount column in the searched account and currency, and `(split)` with posting lines.
- Read-only fields are compared; the description is not compared.
- An unknown candidate ID aborts. The real line is kept in the case.
- Indistinguishable candidates appear as one line with a count. `m` on that line aborts, even if the canonical identities differ.
- The `reviews.baselines` shape (`offer`, `lines`, `shown`, `approved`, `unrelated`). Empty is distinct from none, and money is never a float.
- A rejected FX-held row is `evidence_only`.
- A rule-excluded row is a no-create row.

### Settled points (binding; each needs its conformance case)

1. **`s`/`x` on a no-create row (R6).** On a row with the offer `no_create`, `s` and `x` are legal **only if the row's source account is multi-currency** (0005 §1, §7). Elsewhere, a no-create row takes `?`, `m` on a kind-`m` line, and `u` per R5; `s` or `x` aborts. The review record MUST hold what the parser needs to tell the two cases apart, for example a distinct offer value; the parser never derives it from the file. Fix v3's contradiction between *Conventions* and R6. **Cases:**
   - E5 with `x` on `2c3d4e` → exit 5;
   - E5 with `s` on `2c3d4e` → exit 5;
   - `x` on a no-create line of `Aktiva:Bank:Waehrungskonto` → accepted.
2. **`a` with `u` (R1/R5).** On a row whose proposal is an automatic trade match, the create over the shown candidate is `a` on the row line plus **exactly one** `u`, on the proposed match's line. `a` with any other `u` on that row aborts. **Case:** `a`, with `u` on the proposed match's line and `u` on another settlement-evidence line → exit 5, nothing recorded.
3. **Evidence-only `u` on a rejected automatic match (R5).** Under the offer `evidence_only`, `u` is legal on every line R5 allows, including the line of the formerly proposed automatic match. R1's rule ("`u` on the proposed match's line only with `a`") applies only under `full`. **Case:** a rejected automatic-trade-match row saved as `?` with `u` on the formerly proposed line → exit 0. The judgement is recorded under `unrelated`, the row stays `rejected`, nothing is created and no match is restored.
4. **Settlement evidence in another currency (R1/R3).** The settlement screen holds every entry that moves the settlement account in the window, at any amount and in any currency. Such an entry is a kind-`e` line, is in `shown.settlement`, and is never kind `m`. Its amount column shows:
   - its net movement in the searched account **in the row's currency**, where it has one;
   - otherwise, its movement in the one other currency it moves that account in;
   - otherwise (several currencies, none of them the row's), `(split)` with posting lines.

   This replaces v3's "an entry with no movement in the searched currency is not a candidate". Such an entry is still not a *match* candidate. **Case:** a EUR row on a multi-currency settlement account, with a GBP-only entry in the window → the entry is shown in GBP as kind `e` and is in `shown.settlement`; `m` on it → exit 5.
9. **Owners of what v1 leaves out (Scope).** Framing / encoding limits, the displayed row-ID form, layout and the escaping of echoed text: #32 (renderer: row-ID form, escaping), #194 (parser: framing, encoding) and #196 (writes them into the spec). No link to architecture chapter 5.
10. **Closing.** `Closes #<this child's issue>`, `Refs #126`. Stabilisation is #197.

The numbers match the parent brief's *Settled at Plan* list. Points 5–8 belong to child-2.
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
- **Slug:** review-file-spec-decisions-over-time
- **Kind:** enhancement (design proposal), documentation only
- **Defect / goal:** After child-1, `docs/design/specs/review-file/v1.md` leaves R4 (replacement and withdrawal) and R6's `unverified` part as "specified in the next revision" placeholders. Without them, neither #32 nor #194 knows what happens across reviews:
  - what a re-review pre-marks;
  - when an omitted or changed `m` withdraws a claim;
  - how `applied` and orphaned rows are decided, including the rebind and the applied repair;
  - what `decide` does in an account paused by an orphaned claim;
  - how `m`/`s`/`x`/`a` act on `unverified` rows and their S2 groups.

  These were the findings that kept v1–v3 of #126 from converging. **Goal:** fill R4 and R6-`unverified` normatively, add E4 and their cases, and leave no "specified in the next revision" placeholder in the spec. Start from v3's R4, R6 and E4 text in `sources/v1-draft-iteration-v3.md`, corrected by settled points 5–8 below. The spec stays `status: draft`. It references, and never restates, what 0005 §12/§10.3 and AGENTS.md define. Where a source and this brief conflict, the source wins and the spec records it as an open question.
- **Success criterion:** In the patched tree:
  - **(3)** R4 and R6's `unverified` part are normative subsections. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
  - **(4)** Conformance adds E4 inline and extends child-1's case table. Every case named under *Design* below maps to R4 or R6. A case named there and missing from the table fails this criterion.
  - **(P)** `grep -n "specified in the next revision" docs/design/specs/review-file/v1.md` finds nothing.
  - **(5)** No R4/R6 text restates the row format, split lines, statuses in general, the header or the stale-review refusal. Apply-side consequences, such as queueing in a paused account, get one sentence and a pointer to the writer part.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** 0005 is cited by section anchor only.
  - child-1's R1, R2, R3, R5, R6-FX, Conventions and cases are unchanged, except where a point below explicitly amends them. Any such amendment is listed in `build-notes.md`.
- **Falsifiability:** C4-verify cannot give red→green. The patch is `docs/*` only, so `engine/scripts/run-verify.sh:149` exits UNVERIFIABLE (77, `:156`/`:159`) into §6. The deterministic checks are:
  - C4-ci's `nox -s docs`;
  - the grep of criterion (P), which is red on the folded base (child-1 applied) and green after the patch;
  - the grep of criterion (8).

  `v1.md` is already tracked on the folded base, so the untracked-file harness gap that affects child-1 does not apply here. The human judges at sign-off, with the reviewers' help, whether R4 and R6-`unverified` are settled implementably.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** On the folded base (child-1 applied), `grep -n "specified in the next revision" docs/design/specs/review-file/v1.md` matches the R4 and R6-`unverified` placeholders.
- **Scope (one logical fix) / out of scope:**
  - `docs/design/specs/review-file/v1.md` only:
    - R4: replacement, implicit withdrawal, a withdrawn `m`, a claim taken again, `applied` rows, and orphaned rows (rebind, applied repair, paused account);
    - re-review pre-marking;
    - R6's `unverified` part;
    - E4;
    - case-table rows;
    - the Open questions entry for v3's question 16, which closes;
    - a `docs/design/specs/README.md` row edit only if the status text changes.

  Out of scope:
  - child-1's sections, except an explicit amendment that a point below requires;
  - the writer part (`apply-in`, the batch journal, apply's queueing; #129);
  - framing, encoding, row-ID form and escaping (#32, #194, #196);
  - everything 0005 §12, §10.3 and AGENTS.md define;
  - any code;
  - any edit to 0005 or 0004;
  - `stable` (#197);
  - editing tracker issues.
- **External dependencies:** none
- **Test file:** none. This is a docs-only patch: C4-verify reports UNVERIFIABLE to §6 (`engine/scripts/run-verify.sh:149`, `:156`). C4-ci's docs checks and the greps of criteria (P) and (8) are the deterministic checks.
- **Difficulty:** medium
- **Surfaces:** data
- **Citations expected:** In the spec, section anchors only. In `build-notes.md`, `path:line` pinned as `67232fc:path:line` for sources, and on the folded base for `v1.md`. Sources at `67232fc`, all in `docs/design/proposals/draft/0005-beancount-ledger.md` unless named otherwise:
  - 0005 §8.2, claims, orphans and rebind: `:1237-1372` (regenerated file `:1338-1339`; same choice seen again `:1343-1346`);
  - §10.3, stale refusal and `decide` semantics: `:1515-1556`;
  - §12, pre-marking: `:2518`;
  - §18.1 *One decision per row*: `:3235-3242`;
  - §18.1, the list to settle: `:3268-3281`;
  - AGENTS.md *Review interface rules* `:585`;
  - `sources/v1-draft-iteration-v3.md`: R4, R6, E4 and open question 16.
- **Prior-art check (triage cycles):** v1–v3 of #126 each drafted R4 and R6-`unverified`. The human rejected v3 to Plan on 2026-12-10, and points 5–8 below settle what those rounds left open. No other PR touches the review-file spec.
- **Disposition hint:** new-feature
- **Ordering note:** Builds on child-1, because it fills the placeholders in the `v1.md` that child-1 creates. After `split --accept`, re-point #32 (now `Depends on: 126`) and #197 at this child's id. Closing: `Closes #<this child's issue>`, `Refs #126`.
- **Depends on:** child-1

## Design

### Kept from v3 (keep these, with their conformance cases)

- Orphaned `a`/`s`/`u` → abort.
- `x` → `a` re-checks the claim under the writer lock.
- A listed `applied` row: its recorded decision is a no-op; anything else aborts, except the orphan repair (point 7).
- `unverified`:
  - `a` reapproves;
  - `x` is a group-aware rejection with a new revision;
  - `s` is a no-op.

### Settled points (binding; each needs its conformance case)

The numbers match the parent brief's *Settled at Plan* list.

5. **Re-review pre-marking (v3 open question 16; R4).** Where a review lists a row that is `approved` or `unverified` and has a recorded **chosen or rebound** match (`match_source` `chosen` / `rebound`), `review-file` writes `m` on that match's candidate line. This follows 0005 §8.2: "the candidate line stays in the review file regenerated from it"; "the same choice seen again is a no-op or that row's approval".
   - Saving the line unchanged is that row's approval.
   - Changing it to `-` with the row at `?` is an explicit withdrawal.
   - An automatic match (`search`) is unaffected.

   **Cases:**
   - decide F1 with `m`, regenerate F2, decide F2 unchanged → the match is kept and the row stays `approved`;
   - the same for a rebound orphan → no orphaned claim is restored, and the pause is unchanged;
   - F2 with the `m` removed → the match is withdrawn as R4 says.
6. **Account paused by an orphaned claim (R4).** While matching is paused in a source account, "a row that would match is queued, whatever its saved decision" (0005 §18.1). A rebind that `decide` records is provisional and keeps the pause until apply validates it (§10.3).
   - **`decide` records** the decisions of that account's other rows as for any row; it does not abort. Apply queues them while the pause holds. State this in one sentence and point to the writer part.
   - Every orphaned row of the account is decided under the orphan rules, so two orphans can both be rebound in one file.
   - `review-file` writes a `#` comment above such a row naming the pause.

   **Cases:**
   - an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded;
   - two orphans of one account, both rebound in one file → exit 0.
7. **Applied-orphan repair (R4).** The repair must be operative (0005 §18.1: "except §8.2's orphan repair"). An `applied` row whose matched hand-written entry was edited afterwards has an orphaned claim. The review shows it with the offer `orphan`, which takes precedence over the applied-row rule.
   - `m` on a candidate rebinds it:
     - `matched_entry` becomes the chosen entry's canonical identity;
     - the old value goes to `human_correction`;
     - `match_source` becomes `rebound`;
     - `applied_entry` is cleared;
     - the status becomes `approved`;
     - nothing is written to the ledger.
   - `x` releases the claim and rejects the row.

   **Cases:**
   - an applied match whose entry narration was edited → `m` → the rebind is recorded with `applied_entry` cleared;
   - the same with `x` → `rejected`, the claim is released, and the ledger is byte-identical.
8. **S2 group-rejection vector (R6 `unverified`).** An S2 trade group has an unresolved units sibling. File F1 marks `x` on one `unverified` leg and omits the sibling. A second current review, F2, marks the sibling `a`. Expected:
   - F1 → exit 0; every group member becomes `rejected` with a new revision, and its claim is released;
   - F2 → exit 3;
   - the ledger is byte-identical throughout.
10. **Closing.** `Closes #<this child's issue>`, `Refs #126`. Stabilisation is #197.
<!-- pdca:end child-2 -->
