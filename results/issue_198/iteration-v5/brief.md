- **Slug:** review-file-spec-candidates
- **Kind:** enhancement (design proposal), documentation only
- **Defect / goal:** Autobook has no specification yet (`docs/design/README.md:23` says so). The renderer (#32) and the parser (#194) have no contract for candidate lines, the approved candidate set or the "unrelated" decision, so each would invent its own semantics. 0005 §18.1 ("What the review-file specification must settle") and the #32/#33 amendments defer "the exact representation" to this spec. **Goal:** a normative draft spec of the review part exists at `docs/design/specs/review-file/v1.md` (`type: spec`, `status: draft`, `version: v1`, `stability: unstable`, `tracking-issue: 126`), from ADR-0004's template `docs/design/templates/spec.md`. It fully specifies R1, R2, R3, R5 and R6's FX-held / no-create / multi-currency part. It holds R4 and R6's `unverified` part as headed placeholders, which child-2 fills. The starting text is v3's draft, `sources/v1-draft-iteration-v3.md`. It survived three adversarial reviews: keep it, do not rewrite it.

  **Decided with the human at Plan (binding):**
  - The spec lands as `status: draft`.
  - It covers exactly #126's six topics.
  - It references, and never restates, what 0005 §12/§10.3 and AGENTS.md already define.

  Where a source and this brief conflict, the source wins and the spec records the conflict as an open question.

  **Tracker and decision record.** #198 is a child of #126, filed by `split --accept`. It has no comments (checked 2026-12-11), and #126's own thread holds no design decisions, only the body and the triage comment. The binding decisions live in the Plan record: the parent brief, copied as `sources/parent-brief-126.md` (decisions (a)–(f), *Settled at Plan* 1–10). **The parser is #194**: it is #33's child "review-file-parser-and-decide", filed by #33's `split --accept`. Where v3 names #33 as the owner of the parser's tests (`v3:610-611`), the spec names #194 (child of #33).
- **Success criterion:** In the patched tree:
  - **(1)** `v1.md` exists with the front matter above, the template's sections (Motivation, Scope, Conventions, Requirements, Versioning and compatibility, Conformance, Open questions) and the DRAFT banner with the RFC 2119 keywords.
  - **(2)** `docs/design/specs/README.md` indexes the spec with its status. In `docs/design/README.md`, the paragraph at `:23-28` is reworded. Keep the class table. Grep-checked:
    - it no longer contains "no specification yet";
    - it links `specs/README.md` and names the review-file spec as the first spec.

    Reviewer-checked:
    - it still says the ledger entry format is specified when the ledger writer is built;
    - it drops the ordinals the new spec makes false: "gets the **first** specification" and "the second candidate". The rule-pack format may stay as a later candidate.

    ADR-0004 still says "autobook has none yet" (`adr/0004-proposal-and-spec-process.md:51`). It is an ADR, it is out of scope (no edit to 0004), and the stale sentence is **accepted**. A reviewer finding on it is not a defect of this patch.
  - **(3)** Requirements has six numbered subsections, R1–R6. R1, R2, R3, R5 and R6's FX-held / no-create / multi-currency part are normative. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
    - R4 is a headed subsection that says only "specified in the next revision (#199)" and holds no normative text.
    - R6 has an `unverified` sub-part with the same placeholder.
  - **(4)** Conformance gives E1–E3 and E5 inline as synthetic example files, then a case table that maps every case to an R-number. The table includes **every** case named under *Design → Settled points* below and every A-side item under *Design → Kept from v3*. A case named there and missing from the table fails this criterion.
  - **(5)** Scope lists all six topics. It names each part of the file the spec does not define, with that part's owner. No Requirements subsection restates the row format, split lines, statuses in general, the header or the stale-review refusal. The framing / encoding / row-ID-form / escaping row names **#32, #194 and #196** and does **not** link architecture chapter 5.
  - **(6)** `nox -s gate` passes, including `nox -s docs` (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`). Every relative link resolves. Links stay links: no relative link is turned into inline code to get past the checker.
    - **The gate does not see `v1.md`'s own links while the harness gap is open.** `docs_links.py` scans only tracked `.md` files (`:291`, `:306`), so an untracked `v1.md` is never scanned (see *Falsifiability*).
    - Until the harness fix lands, Do runs `docs_links.py` in its own scratch checkout, with the patch applied and the new files staged (`git apply` then `git add -N docs/design/specs`). Do pastes the output into `build-notes.md`. That output must list `v1.md` among the files checked and report zero broken links.
    - At Check, (6) for `v1.md` is a §6 NEEDS-HUMAN item unless C4-ci ran with the files tracked.
  - **(7)** Every fixture is visibly synthetic (`MUSTERMARKT`, `ZETA MARKT`, `Ausgaben:Lebensmittel`, …). No real memo, IBAN, creditor ID, counterparty, employer or bank name appears.
  - **(8)** The spec cites proposal 0005 by **section anchor only**, never by line number. #186 moves 0005's line numbers in the same wave. Two checks:
    - **Grep-checked:** no `0005…:NNN` line citation appears.
    - **Anchor check:** every anchor must resolve. `docs_links.py` does not check fragments (`:40`), so this bundle ships the check: `python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md docs/design/proposals/draft/0005-beancount-ledger.md` (run from the target root; the script path is in autobook-pdca). It must exit 0. It computes GitHub heading slugs. It passes on v3's 11 fragments at `67232fc` and fails on a mangled one.

      Do runs it and pastes the output into build-notes. Check re-runs it on the **folded** tree after #186, because #186 edits 0005 in the same wave.
- **Falsifiability:** C4-verify cannot give red→green. Every touched path is `docs/*` / `*.md`, which the harness's `engine/scripts/run-verify.sh:149` (repo autobook-pdca @ `6e6e302`, not the target) classifies as non-behavioural, so the run exits UNVERIFIABLE (77, `:156`/`:159`) into §6, as with #145, #181, #92 and #182. The deterministic checks are:
  - C4-ci's `nox -s docs`, which goes red on a broken relative link;
  - the greps of criteria (1), (2) and (8), which are red on `main` today (`docs/design/specs/` does not exist, and `docs/design/README.md:23` says "no specification yet");
  - the anchor check of criterion (8), which goes red on any fragment that is not a 0005 heading slug.

  **Harness gap (the human fixes it before Check):** the gate worktree is rebuilt with a plain `git apply` (autobook-pdca `src/pdca_harness/worktree.py:280`; still plain at `6e6e302`). New files stay untracked, and `docs_links.py` both resolves links against and **scans only** `git ls-files` (`:291`, `:306`). That has two consequences:
  - a C4-ci red that names only links *to* `docs/design/specs/` is environmental;
  - C4-ci never checks `v1.md`'s *own* links, so its green is vacuous for them.

  Criterion (6)'s manual run covers the second. Do MUST NOT work around either.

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
  - **v3 passages the settled points amend.** These are the planned edits, an exception to "keep v3". Every other v3 sentence is kept. Do lists each amendment in build-notes as `v3:<line> → v1.md:<line>`.
    - **Point 1:**
      - the offer enumeration in *Conventions*;
      - R1's offer table (`v3:120-129`), whose no-create rows split into multi-currency and other;
      - R3's `offer` member (`v3:360`);
      - R5's "The row line of a row carrying `u` may be `?`, `s` or `x`" (`v3:508`), which becomes "`?`, or `s`/`x` where R6 allows them";
      - R6's no-create paragraph, "Legal are `?`, `s` and `x`" (`v3:576`).
    - **Point 4:**
      - R1's "Every screen finds an entry through a movement in the searched account and currency … so the column always has a value" and its MUST NOT (`v3:185-191`);
      - R3's `lines[]` note "`amount_cents` and `currency` are R1's searched account and currency" (`v3:361`).
    - **Point 1 + E3:** the backstory of E3's row `3e4f5a` (`v3:679-682`), see point 1.
    - **Conformance owner:** v3's "[#33]'s for what `decide` accepts" (`v3:610-611`) names #194 (child of #33).
    - **identity.py link:** drop the `[identity]` link to `src/autobook/book/identity.py` (`v3:898`) and the clause that rests on it (`v3:166-168`, "the reader computes them as one value"). AGENTS.md `:15-19` marks `src/autobook/book/` as GnuCash-era stubs not to extend, so normative text must not rest on them. The rule itself stays: the ID uses the review fingerprint. Whether the content hash and the review fingerprint are one value stays in Open questions (v3's question 2).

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
- **Ordering note:** Wave 1, alongside #186 (disjoint files). #199 (child-2) depends on this child. #32 depends on #199, not on this child. Closing: the PR says `Closes #198` and `Refs #126`.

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

1. **`s`/`x` on a no-create row (R6).** On a row with the offer `no_create`, `s` and `x` are legal **only if the row's source account is multi-currency** (0005 §1, §7). Elsewhere, a no-create row takes `?`, `m` on a kind-`m` line, and `u` per R5; `s` or `x` aborts. The review record MUST hold what the parser needs to tell the two cases apart, for example a distinct offer value; the parser never derives it from the file. Fix v3's contradiction between *Conventions* and R6. The v3 passages this amends are listed under *Scope*.
   - **Which 0005 passage governs** (both are 0005, so "the source wins" cannot decide between them). §1 (`0005:137-139`, "on a multi-currency source for `m`, `s` or `x`") governs whether `s`/`x` are **legal** on a no-create row. §18.1's "`s` and `x` keep their meanings (skip, reject) and do not end it" (`0005:3257`) governs what `s`/`x` **do** to a deferral wherever they are legal. It grants no legality of its own. Read this way, the two do not contradict each other. The spec says so in one sentence.
   - **E3's `3e4f5a`.** v3 says the row was "rejected with `x` in an earlier review" while FX-held on a single-currency source, which point 1 now forbids. Reword only that backstory: the row was rejected with `x` in an earlier review **while it was shown with the offer `full`, before the FX-leg gate held it back**. Its file lines, its offer `evidence_only` and cases C40–C43 stay unchanged. Do lists the reword in build-notes. The human confirms at sign-off that this history is possible (the gate's result can change between reviews).

   **Cases:**
   - E5 with `x` on `2c3d4e` → exit 5;
   - E5 with `s` on `2c3d4e` → exit 5;
   - `x` on a no-create line of `Aktiva:Bank:Waehrungskonto` → accepted.
2. **`a` with `u` (R1/R5).** On a row whose proposal is an automatic trade match, the create over the shown candidate is `a` on the row line plus **exactly one** `u`, on the proposed match's line. `a` with any other `u` on that row aborts. **Case:** `a`, with `u` on the proposed match's line and `u` on another settlement-evidence line → exit 5, nothing recorded.
3. **Evidence-only `u` on a rejected automatic match (R5).** Under the offer `evidence_only`, `u` is legal on every line R5 allows, including the line of the formerly proposed automatic match. R1's rule ("`u` on the proposed match's line only with `a`") applies only under `full`. **Case:** a rejected automatic-trade-match row saved as `?` with `u` on the formerly proposed line → exit 0. The judgement is recorded under `unrelated`, the row stays `rejected`, nothing is created and no match is restored.
4. **Settlement evidence in another currency (R1/R3).** The settlement screen holds every entry that moves the settlement account in the window, at any amount and in any currency. Such an entry is a kind-`e` line, is in `shown.settlement`, and is never kind `m`. Its amount column shows:
   - its net movement in the searched account **in the row's currency**, where it has one;
   - otherwise, its movement in the one other currency it moves that account in;
   - otherwise (several currencies, none of them the row's), `(split)` with posting lines.

   This replaces v3's "an entry with no movement in the searched currency is not a candidate". Such an entry is still not a *match* candidate.

   **Stored shape (derived at this revision; the human confirms at sign-off).** R3 already says `lines[]` holds "the read-only fields as shown". So a line's `amount_cents` and `currency` are **the amount and currency the column shows** (row currency, else the one other currency). A `(split)` line in several non-row currencies stores `amount_cents`/`currency` as `null` and its per-currency movements in `postings`, as for any split line. R3's member text (`v3:361`) changes to say so. R5's `unrelated` binds to these same stored lines.

   **Cases:**
   - a EUR row on a multi-currency settlement account, with a GBP-only entry in the window → the entry is shown in GBP as kind `e` and is in `shown.settlement`; `m` on it → exit 5;
   - for the same review, the review record that `review-file` writes (R3) holds that line in `lines` with `currency` `GBP` and its GBP `amount_cents`. This is a recording case for `review-file`. It does not depend on whether `u` is legal on that line.
9. **Owners of what v1 leaves out (Scope).** Framing / encoding limits, the displayed row-ID form, layout and the escaping of echoed text: #32 (renderer: row-ID form, escaping), #194 (parser: framing, encoding) and #196 (writes them into the spec). No link to architecture chapter 5.
10. **Closing.** `Closes #198`, `Refs #126`. Stabilisation is #197.

The numbers match the parent brief's *Settled at Plan* list. Points 5–8 belong to child-2.

Plan-review response (revision, 2026-12-11):
- (1) Addressed. The *Tracker and decision record* paragraph is new:
  - #198 has no comments, and #126's thread holds no decisions;
  - the decisions are the parent brief's, now in `sources/parent-brief-126.md`;
  - #194 is confirmed as the parser (#33's split child), and Conformance names it.
- (2) Addressed. Criterion (6) now admits that the gate never scans an untracked `v1.md`. It requires a manual `docs_links.py` run with the files staged, and it is NEEDS-HUMAN at Check until the harness fix.
- (3) Addressed. Criterion (8) now ships an anchor check (`check-0005-anchors.py`). It is verified green on v3 at `67232fc` and red on a mangled fragment, and it is re-run on the folded tree after #186.
- (4) Addressed. E3's `3e4f5a` backstory is reworded to a history that point 1 permits. Its lines and cases are unchanged.
- (5) Addressed. *Scope* lists every v3 passage that points 1 and 4 amend. Point 1 now names which 0005 passage governs: §1 for legality, §18.1 `:3257` for effect.
- (6) Addressed. Point 4 states the stored shape: the displayed currency, and `null` plus `postings` for a multi-currency `(split)`. It adds a recording case. The human confirms the shape at sign-off.
- (7) Addressed. The `identity.py` link and its clause are dropped. The question stays in Open questions.
- (8) Addressed. Criterion (2) splits into grep-checked and reviewer-checked parts and drops the false ordinals. ADR-0004's stale sentence is accepted explicitly.
- Also: the `run-verify.sh` pins now name the harness repo (autobook-pdca @ `6e6e302`).

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm C4-ci goes green with the new files indexed — both frozen attempts failed only on the two untracked link targets, while the independent indexed docs/typos run passed with 176 links in 44 files and zero broken. The behavioral verifier did not run a test (`gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Make the R1 offer table agree with R6 when an FX-held or rule-excluded row also has deferring settlement evidence, and add an overlap case — the renderer can otherwise record `full` where the parser needs a no-create offer to refuse `a` (`docs/design/specs/review-file/v1.md:138`, `docs/design/specs/review-file/v1.md:140`, `docs/design/specs/review-file/v1.md:509`).; **`s`/`x` together with `u` on a `full` row is now undetermined.** `docs/design/specs/review-file/v1.md:461-462` says the row line of a row carrying `u` "may be `?`, or `s` or `x` where R6 allows them". R6 (`:505-547`) only grants `s`/`x` on no-create rows; it says nothing about a `full` row. Read literally, this makes `s`/`x` + `u` on any `full` row an abort. That contradicts 0005 §18.1 (`0005-beancount-ledger.md:3372`, "`s` and `x` keep their meanings … and do not end it"), and it contradicts the implication of R1 `:277-278` and C8 that only the proposed-match line is special. **Concrete case:** take E2, row `6f2e88` (offer `full`, with deferring settlement evidence `6f2e88.e40d6b1f8c357`). Save it with `x` on the row line and `u` on `6f2e88.e40d6b1f8c357`. Under v1 this could be either accepted or exit 5, and no case in the table pins it. The point-1 rewording was aimed only at no-create rows. **Fix:** say "where the row's offer allows them (R5 *Evidence-only rows*, R6)" and add an accept case for `x` + `u` on a `full` settlement-evidence row.; **`(split)` in the amount column has no defined line form.** `v1.md:207-208` (settled point 4, third bullet) and C73 (`:741`) put `(split)` in the **amount** column. 0005 §12's row format (`0005-beancount-ledger.md:2597-2604`) only shows `(split)` in the **account** column, after an `amount currency` pair. v1 says it does not define the row format (`:48`), yet it introduces a new amount-column token without an example line. It also does not say what the read-only compare (`:222-226`) checks when the stored `amount_cents`/`currency` are `null` (`:403-405`). The #32 renderer and the #194 parser would each have to invent the layout. For example, is it `(split) (split) desc`, and is the currency column empty? That is the divergence this spec exists to prevent (Motivation, `:24-26`). **Fix:** add the C73 line as an inline example and one sentence on how `(split)` is compared on the amount column.; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Require a green harness run with both new files indexed and confirm anchors on the #186 fold — both frozen attempts failed only on unindexed link targets, while the independent indexed docs and spelling run passed with 176 links in 44 files and zero broken. The anchor check passed on the supplied tree, but the behavioral gate ran no test (`.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:253`, `gate-logs/C4-verify.log:10`, `brief.md:38`).; C5 Causal adequacy — Define one displayed movement and one `u` outcome when a transfer’s destination search and the settlement screen find the same entry but the source exact search does not — the current rules can show different amounts and both require and forbid accepting the mark, so renderer and parser can disagree and a closing balance can stay deferred (`docs/design/specs/review-file/v1.md:191`, `docs/design/specs/review-file/v1.md:205`, `docs/design/specs/review-file/v1.md:339`, `docs/design/specs/review-file/v1.md:475`).; T5 Judgment — Make E2 and C21 consistent with the duplicate screen — the two July 31 entries for `c5d6e7` also match `6f2e88`’s +200 EUR Girokonto leg on July 30, so an independent renderer cannot produce the file used to test the approved set (`docs/design/specs/review-file/v1.md:633`, `docs/design/specs/review-file/v1.md:652`, `docs/design/specs/review-file/v1.md:656`, `docs/design/specs/review-file/v1.md:743`, `docs/design/proposals/draft/0005-beancount-ledger.md:1766`).; **R2 and R5 contradict each other on an entry that is both destination-only and settlement evidence.**; **E3 does not say whether the source accounts are single-currency, yet C49 checks the offer that `review-file` derives from that.**; **High (design): an approval can bind to an entry the file never showed, which lets a transfer be booked twice.** `v1.md:445-447` makes the approved candidate set "this record's `shown`: what the user saw", and `a` on a `full` row records a create over all of it. Nothing in v1 requires every entry in `shown` to be on a candidate line.; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Fix the five spec findings below; keep everything else as built (the earlier rounds' fixes hold). - Chosen-match eligibility (R1): `m` must abort on a row outside the four row classes proposal 0005 §12 / §8.2 allow it on (orphaned row, a row the trade screens queued, a §7 FX confirmation, a line of a multi-currency source). Add a conformance case: an ordinary single-currency row queued with two exact candidates, `m` on one of them → exit 5, nothing recorded. - One entry hit by two destination legs (R1/R2): say which account and movement its single line shows, keep the entry in both destination baselines, and add a recording case and a parser round-trip case. - Destination typed over, then `a` (R3): add the rule from 0005 §18.1 *One decision per row* by section anchor — `approved` stays `null` and the row is queued with the edit kept, the approval is not carried forward. Add a conformance case (E2 row `6f2e88` saved with `a` and its account typed over). - Hidden occurrence (C85): add a case where the visible line stands for one occurrence and the screen claims two, `a` → exit 5, with the count reduced to one as the positive control. - Duplicate candidate ID: add two case rows — the same candidate ID twice with different marks → exit 5, and the same posting line twice → exit 5. - Proposed automatic trade match not in the record (R1/R3, the round-1 "trade booked twice" finding): whether `a` means "confirm the match" or (with `u`) "create" depends on which line was the proposed match, but the review record does not store it and recording the create clears it from staging, so re-reading the same saved file (`decide`, then `apply --from`) can refuse the create or read a create where the user meant the match. Do not change the `reviews.baselines` shape. Instead add an Open questions entry stating the gap (the record must say which line was the proposed match; what a changed answer means on re-read) and hand both halves to #199, and add one sentence at R1's automatic-trade-match rule pointing to R4 (#199), as the spec already does for `m` seen again. Cite 0005 by section anchor only. - The C4-ci docs red on the two links into the new `docs/design/specs/` is the harness gap (new files are applied untracked); it is accepted at sign-off. Do not work around it, and keep pasting the staged link run and the anchor check into build-notes.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Fix the five spec findings below; keep everything else as built (the earlier rounds' fixes hold).
  - Chosen-match eligibility (R1): `m` must abort on a row outside the four row classes proposal 0005 §12 / §8.2 allow it on (orphaned row, a row the trade screens queued, a §7 FX confirmation, a line of a multi-currency source). Add a conformance case: an ordinary single-currency row queued with two exact candidates, `m` on one of them → exit 5, nothing recorded.
  - One entry hit by two destination legs (R1/R2): say which account and movement its single line shows, keep the entry in both destination baselines, and add a recording case and a parser round-trip case.
  - Destination typed over, then `a` (R3): add the rule from 0005 §18.1 *One decision per row* by section anchor — `approved` stays `null` and the row is queued with the edit kept, the approval is not carried forward. Add a conformance case (E2 row `6f2e88` saved with `a` and its account typed over).
  - Hidden occurrence (C85): add a case where the visible line stands for one occurrence and the screen claims two, `a` → exit 5, with the count reduced to one as the positive control.
  - Duplicate candidate ID: add two case rows — the same candidate ID twice with different marks → exit 5, and the same posting line twice → exit 5.
  - Proposed automatic trade match not in the record (R1/R3, the round-1 "trade booked twice" finding): whether `a` means "confirm the match" or (with `u`) "create" depends on which line was the proposed match, but the review record does not store it and recording the create clears it from staging, so re-reading the same saved file (`decide`, then `apply --from`) can refuse the create or read a create where the user meant the match. Do not change the `reviews.baselines` shape. Instead add an Open questions entry stating the gap (the record must say which line was the proposed match; what a changed answer means on re-read) and hand both halves to #199, and add one sentence at R1's automatic-trade-match rule pointing to R4 (#199), as the spec already does for `m` seen again. Cite 0005 by section anchor only.
  - The C4-ci docs red on the two links into the new `docs/design/specs/` is the harness gap (new files are applied untracked); it is accepted at sign-off. Do not work around it, and keep pasting the staged link run and the anchor check into build-notes.
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Fix the five spec findings from round 4; keep everything else as built (earlier rounds' fixes hold). Human chose iterate-do over the size-backstop's iterate-plan. - C5 / R3 edited destination: compare the searches the edit affects (account+currency exact-hit predicates), not just the set of named accounts. Swapping E2 row e7f8a9's +60/+40 EUR destination accounts must queue the row with no approval carried forward; add a case. - T5 / R5 unrelated judgement: specify what happens to a saved `u` when the row's offer stops allowing `u` (e.g. rule fix turns an E5-style row into ordinary no_chosen_match): stored-but-not-rendered or expired. A fresh unedited review must parse; add a case. - Define "§7 FX confirmation" in Conventions item 4: any candidate with movements in more than one currency, or a gate-held row resolving against an existing entry. Add a case: single-currency Girokonto row −80,00 EUR whose sole candidate is −80,00 EUR Girokonto / +68,40 GBP Pfundkonto → offer `full`, `m` recorded with match_source `chosen`. - E3 row 3e4f5a backstory: name its source account so that offer `full` actually holds (e.g. a settlement account); file lines and C40–C43 unchanged. - R3 typed-over "the file is not refused": scope it to rows whose offer allows `a` (full, no_chosen_match), so it no longer reads against R6's no-create abort (C51/C52).
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Fix the five spec findings from round 4; keep everything else as built (earlier rounds' fixes hold). Human chose iterate-do over the size-backstop's iterate-plan.
  - C5 / R3 edited destination: compare the searches the edit affects (account+currency exact-hit predicates), not just the set of named accounts. Swapping E2 row e7f8a9's +60/+40 EUR destination accounts must queue the row with no approval carried forward; add a case.
  - T5 / R5 unrelated judgement: specify what happens to a saved `u` when the row's offer stops allowing `u` (e.g. rule fix turns an E5-style row into ordinary no_chosen_match): stored-but-not-rendered or expired. A fresh unedited review must parse; add a case.
  - Define "§7 FX confirmation" in Conventions item 4: any candidate with movements in more than one currency, or a gate-held row resolving against an existing entry. Add a case: single-currency Girokonto row −80,00 EUR whose sole candidate is −80,00 EUR Girokonto / +68,40 GBP Pfundkonto → offer `full`, `m` recorded with match_source `chosen`.
  - E3 row 3e4f5a backstory: name its source account so that offer `full` actually holds (e.g. a settlement account); file lines and C40–C43 unchanged.
  - R3 typed-over "the file is not refused": scope it to rows whose offer allows `a` (full, no_chosen_match), so it no longer reads against R6's no-create abort (C51/C52).
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: NO SPLIT. The human rules that a slice is split only at 150K or more of production code. This patch is ~87 KB of docs only, so keep #198 as one slice and revise the brief in place. Ignore the size-backstop recommendation to split. Re-plan to settle in the brief, so Do is not left guessing: - R5 contradicts itself (v1.md:663-665 vs :673-683): "replace judgement with u marks" wipes a judgement on a line where u is not offered, contradicting "a change of offer never ends a judgement" and C101. Decide the rule (scope the replacement to lines that show u, or state the drop explicitly) and require a case for it. - Human decision needed at Plan: on a row made `full` by one FX candidate, is `m` limited to the multi-currency candidate? Pin it in the brief and require a case plus Open question 23 coverage. - E2 row c5d6e7 cannot be reached as written: it touches multi-currency source Waehrungskonto, so it needs no_create_multi plus the no-create comment, and the first-side autobook-id entry needs a reachable history. - Address or explicitly defer the two carried deferred findings: "trade booked twice" (v1.md:258-283 / :394-398) and "a file review-file wrote aborts after the most natural edit". - Drop the stale plan-advisory items the revised brief already handles (notes.json, criteria 6/8 falsifiability, E3 history, identity.py link, criterion 2 wording). - C4 docs-gate red is only the untracked-file harness gap. The anchor check passed on the #186 fold (eb0a431).
- Sign-off session carry-forward (captured live, before §9 flattened it):
  NO SPLIT. The human rules that a slice is split only at 150K or more of production code. This patch is ~87 KB of docs only, so keep #198 as one slice and revise the brief in place. Ignore the size-backstop recommendation to split.
  Re-plan to settle in the brief, so Do is not left guessing:
  - R5 contradicts itself (v1.md:663-665 vs :673-683): "replace judgement with u marks" wipes a judgement on a line where u is not offered, contradicting "a change of offer never ends a judgement" and C101. Decide the rule (scope the replacement to lines that show u, or state the drop explicitly) and require a case for it.
  - Human decision needed at Plan: on a row made `full` by one FX candidate, is `m` limited to the multi-currency candidate? Pin it in the brief and require a case plus Open question 23 coverage.
  - E2 row c5d6e7 cannot be reached as written: it touches multi-currency source Waehrungskonto, so it needs no_create_multi plus the no-create comment, and the first-side autobook-id entry needs a reachable history.
  - Address or explicitly defer the two carried deferred findings: "trade booked twice" (v1.md:258-283 / :394-398) and "a file review-file wrote aborts after the most natural edit".
  - Drop the stale plan-advisory items the revised brief already handles (notes.json, criteria 6/8 falsifiability, E3 history, identity.py link, criterion 2 wording).
  - C4 docs-gate red is only the untracked-file harness gap. The anchor check passed on the #186 fold (eb0a431).
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
