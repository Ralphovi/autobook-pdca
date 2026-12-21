- **Slug:** review-file-spec-candidates
- **Kind:** enhancement (design proposal), documentation only
- **Defect / goal:** Autobook has no specification yet (`docs/design/README.md:23` says so). The renderer (#32) and the parser (#194) have no contract for candidate lines, the approved candidate set or the "unrelated" decision, so each would invent its own semantics. 0005 §18.1 ("What the review-file specification must settle") and the #32/#33 amendments defer "the exact representation" to this spec. **Goal:** a normative draft spec of the review part exists at `docs/design/specs/review-file/v1.md` (`type: spec`, `status: draft`, `version: v1`, `stability: unstable`, `tracking-issue: 126`), from ADR-0004's template `docs/design/templates/spec.md`. It fully specifies R1, R2, R3, R5 and R6's FX-held / no-create / multi-currency part. It holds R4 and R6's `unverified` part as headed placeholders, which #199 fills.

  **Starting text (re-plan, iteration 6): iteration 5's patch, not v3.** Five Do/Check rounds have refined v3's draft, and every fix they made holds. Do applies `/home/eddie/development/autobook/autobook-pdca/results/issue_198/iteration-v5/patch.diff` (absolute path, outside the target checkout; it applies cleanly with `git apply --check` on `eb0a431` and on `67232fc`, re-checked at this Plan) and makes **only** the edits listed under *Design → Settled at re-plan* below, plus the forced edits *Scope* defines. Every other line of v5's `v1.md` stays byte-identical. Do lists each changed region in `build-notes.md` as `v5:<line> → v1.md:<line>`, with the settled point it serves. In this brief, `v5:N` means line N of `docs/design/specs/review-file/v1.md` as `iteration-v5/patch.diff` creates it. A copy of that file is in the bundle as `sources/v1-iteration-v5.md` (1,226 lines, byte-identical to the patch's result on `eb0a431`), so every `v5:N` here can be checked at Plan review.

  **Decided with the human at Plan (binding):**
  - The spec lands as `status: draft`.
  - It covers exactly #126's six topics.
  - It references, and never restates, what 0005 §12/§10.3 and AGENTS.md already define.
  - **No split.** The human rules that a slice is split only at 150K or more of production code. This is about 87 KB of docs, so #198 stays one slice. Ignore any size-backstop recommendation to split.

  Where a source and this brief conflict, the source wins and the spec records the conflict as an open question.

  **Tracker and decision record.** #198 is a child of #126, filed by `split --accept`. It has no comments (checked again 2026-12-11). The binding decisions live in the Plan record: the parent brief, copied as `sources/parent-brief-126.md` (decisions (a)–(f), *Settled at Plan* 1–10), and this brief. **The parser is #194** (#33's split child "review-file-parser-and-decide").
- **Success criterion:** In the patched tree:
  - **(1)** `v1.md` exists with the front matter above, the template's sections (Motivation, Scope, Conventions, Requirements, Versioning and compatibility, Conformance, Open questions) and the DRAFT banner with the RFC 2119 keywords.
  - **(2)** `docs/design/specs/README.md` indexes the spec with its status. In `docs/design/README.md`, the paragraph at `:23-28` is reworded. Keep the class table. Grep-checked:
    - it no longer contains "no specification yet";
    - it links `specs/README.md` and names the review-file spec as the first spec.

    Reviewer-checked:
    - it still says the ledger entry format is specified when the ledger writer is built;
    - it drops the ordinals the new spec makes false: "gets the first specification" and "the second candidate".

    v5 already meets (2) and the README edit stays as built. ADR-0004 still says "autobook has none yet" (`adr/0004-proposal-and-spec-process.md:51`). This patch makes no edit to 0004, so that stale sentence is **accepted**. A reviewer finding on it is not a defect of this patch.
  - **(3)** Requirements has six numbered subsections, R1–R6. R1, R2, R3, R5 and R6's FX-held / no-create / multi-currency part are normative. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
    - R4 is a headed subsection that says only "specified in the next revision (#199)" and holds no normative text.
    - R6 has an `unverified` sub-part with the same placeholder.
  - **(4)** Conformance gives E1–E3 and E5 inline as synthetic example files, then a case table that maps every case to an R-number. The table includes **every** case named under *Design → Settled at re-plan* and *Design → Settled points*, and every A-side item under *Design → Kept*. A case named there and missing from the table fails this criterion. v5's cases C1–C102 stay; new cases take the next free numbers.
  - **(5)** Scope lists all six topics. It names each part of the file the spec does not define, with that part's owner. No Requirements subsection restates the row format, split lines, statuses in general, the header or the stale-review refusal. The framing / encoding / row-ID-form / escaping row names **#32, #194 and #196** and does **not** link architecture chapter 5.
  - **(6)** `nox -s gate` passes, including `nox -s docs` (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`). Every relative link resolves. Links stay links: no relative link is turned into inline code to get past the checker.
    - **While the harness gap is open, the gate never scans `v1.md`'s own links.** `docs_links.py` scans only tracked `.md` files (`eb0a431:.github/docs-check/docs_links.py:291`, `:306`), so an untracked `v1.md` is never checked (see *Falsifiability*).
    - Do runs `docs_links.py` in its own scratch checkout, with the patch applied and the new files staged (`git apply`, then `git add -N docs/design/specs`). Do pastes the output into `build-notes.md`. It must list `v1.md` among the files checked and report zero broken links.
    - At Check, (6) for `v1.md` is a §6 NEEDS-HUMAN item unless C4-ci ran with the files tracked.
  - **(7)** Every fixture is visibly synthetic (`MUSTERMARKT`, `ZETA MARKT`, `Ausgaben:Lebensmittel`, …). No real memo, IBAN, creditor ID, counterparty, employer or bank name appears.
  - **(8)** The spec cites proposal 0005 by **section anchor only**, never by line number. Two checks:
    - **Grep-checked:** no `0005…:NNN` line citation appears.
    - **Anchor check:** `python3 -I /home/eddie/development/autobook/autobook-pdca/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <0005>` exits 0. Run it from the root of Do's patched target checkout; the script is an absolute path into the autobook-pdca bundle, never into the target. It computes GitHub heading slugs. It runs **twice**, with `<0005>` taken from each base: `git show eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md` (the folded base, with #186) and `git show 67232fc:…` (`main`, without #186), each written to a scratch file. Both runs must exit 0, so the anchors hold whether or not #186's 0005 edit lands first. On v5's `v1.md` both report "11 fragments, 0 unresolved" (re-run against both at this Plan). Do pastes both outputs into build-notes.
  - **(9)** Each point under *Design → Settled at re-plan* (A–E) holds in the spec text as that point states it, with its named cases in the table.
- **Falsifiability:** C4-verify cannot give red→green. Every touched path is `docs/*` / `*.md`, which the harness's `engine/scripts/run-verify.sh:149` (autobook-pdca @ `6e6e302`) classifies as non-behavioural, so the run exits UNVERIFIABLE (77, `:156`/`:159`) into §6, as in rounds 1–5. The deterministic checks are:
  - C4-ci's `nox -s docs`, which goes red on a broken relative link;
  - the greps of criteria (1), (2) and (8), which are red on `main` today (`docs/design/specs/` does not exist, and `docs/design/README.md:23` says "no specification yet");
  - the anchor check of criterion (8), which goes red on any fragment that is not a 0005 heading slug.

  Criterion (9) is reviewer-checked against the spec text and the case table. Each settled point names its cases, so a missing case is a mechanical red under (4).

  **Harness gap (still open, accepted at sign-off).** The gate worktree is rebuilt with a plain `git apply` (autobook-pdca `src/pdca_harness/worktree.py:280`; re-checked at `6e6e302`). New files stay untracked, and `docs_links.py` both resolves links against **and scans only** `git ls-files`. So:
  - C4-ci goes red only on `docs/design/README.md`'s two links into `docs/design/specs/`. That is environmental, as in rounds 1–5, and the human has accepted it;
  - C4-ci never checks `v1.md`'s own links, so criterion (6)'s staged run covers them.

  Do MUST NOT work around either.

  The human judges at sign-off, with the reviewers' help, whether R1/R2/R3/R5/R6-FX are settled implementably.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a (new specification). On `main` (`67232fc`), `docs/design/specs/` does not exist and `docs/design/README.md:23` reads "no specification yet".
- **Scope (one logical fix) / out of scope:**
  - The three files v5 touches, and no others:
    - `docs/design/specs/review-file/v1.md` (new);
    - `docs/design/specs/README.md` (new, unchanged from v5);
    - `docs/design/README.md:23-28` (unchanged from v5).
  - In `v1.md`: v5's text, plus the edits of *Settled at re-plan* A–D and the **forced edits** they cause. A forced edit is only one of these:
    - a sentence elsewhere in `v1.md` that names the rule, offer, record member or fixture A–D changed, and would be false or contradict A–D's text if left as it is;
    - the offer enumeration in R3's member table (`v5:507`) and R3's JSON record example;
    - rows of the case table;
    - Open questions 22 and 23, as A and B direct.

    In `build-notes.md`, each forced edit names the A–D point **and** the specific v5 sentence (`v5:N`) that A–D made false. A changed region with no such link is out of scope. The reviewer treats it as a drive-by edit, which is a defect of this patch.

  Out of scope:
  - R4, R6's `unverified` part and E4 (#199);
  - the proposed automatic trade match in the review record ("trade booked twice"; point E): deferred to #199;
  - the writer part: `apply-in`, the batch journal, recovery's use of the approved set, and apply's queueing (#129). Where a review-side rule has an apply-side consequence, the spec states it in one sentence and points to the writer part;
  - framing and encoding limits, the displayed row-ID form, layout and the escaping of echoed text (#32, #194, #196);
  - everything 0005 §12, §10.3 and AGENTS.md define;
  - any code;
  - any edit to 0005 or 0004;
  - making the spec `stable` (#197);
  - editing tracker issues;
  - re-opening anything rounds 1–5 settled. The fixes their carry-forwards asked for (`iteration-v1/` … `iteration-v5/session-carry-forward`) all stay.
- **External dependencies:** none
- **Test file:** none. This is a docs-only patch: C4-verify reports UNVERIFIABLE to §6 (`engine/scripts/run-verify.sh:149`, `:156`). C4-ci's docs checks, the greps of criteria (1), (2) and (8), and the anchor check are the deterministic checks.
- **Difficulty:** high. The patch is docs only, in three files, but `v1.md` is a 1,200-line normative contract whose rules, offer table, fixtures and case table cross-reference each other. Every one of rounds 1–5 found that one local fix moved another rule, and a reviewer must keep the whole spec and 0005 §7/§8.2/§18.1 in view.
- **Surfaces:** data
- **Ordering note:** Wave 1. Built on `eb0a431` (#186 folded onto `67232fc`; the bundle's `stack-base`). This bundle deliberately does **not** declare `Depends on: 186`. #186 (PR #200, open, not merged at this Plan) shares no file with this patch: it touches 0005, `mining.py`, `rule_pattern.py` and two tests. v5's patch applies to both `eb0a431` and `67232fc`, and the spec's anchors resolve against both 0005s (criterion (8) checks both). So the PR is correct whether #186 merges first, later, changed or not at all. Its only effect on this spec is 0005's headings, which both anchor-check runs cover. #199 declares `Depends on: 198`. #32 depends on #199, not on this child. Closing: the PR says `Closes #198` and `Refs #126`.
- **Citations expected:** In the spec, section anchors only (criterion 8). In `build-notes.md`, `path:line` pinned to a commit, and `v5:N` for v5's text. The 0005 passages this re-plan rests on (`eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md`):
  - §7, FX-leg gate, "a transfer that touches an account whose statements carry more than one currency … is `out_of_scope` in v1": `:1128-1136`;
  - §7, chosen match for an FX candidate, "Where a candidate both passes the trade predicate … and moves more than one currency, this rule governs: it is a chosen match", and the gate applied to the matched entry's postings: `:1229-1247`;
  - §7, "The user may instead decline it: `a`": `:1225-1228`;
  - §7, multi-currency source accounts: `:1248-1262`;
  - §7, any candidate with movements in more than one currency, balanced "with a price, or through currency trading accounts", shown with every movement and confirmed with `m`: `:1214-1224`;
  - §12, status `m` "on a candidate line under … a §7 FX confirmation": `:2626-2629`;
  - §8.2, which rows take `m` ("a row §7 offers a candidate as its match because the candidate moves more than one currency or the FX-leg gate holds the row back"): `:1454-1468`;
  - §18.1, "a candidate with movements in more than one currency … is never one: §7 makes it a chosen match": `:3271-3276`.
- **Prior-art check (triage cycles):** Re-run at this Plan. No commit on any ref of the target touches `docs/design/specs` (`git log --all -- docs/design/specs` is empty). The "no specification yet" paragraph (`docs/design/README.md:23-28`) came in with `e9983e3` (#101) and is unchanged at `eb0a431`. `efb7111` (#92) touched the file only at `:48-51`. No PR, open or closed, touches `docs/design/specs`. Adjacent merged work: PR #86 (ADR-0004 and the template), PR #82 (docs immutability; spec index files stay editable), PR #158 (review-file privacy) and PR #123. #126's iterations v1–v3 and this bundle's iterations v1–v5 were not accepted; v5's text is the starting point.
- **Disposition hint:** new-feature

## Design

### Settled at re-plan (iteration 6; binding, decided with the human 2026-12-11)

**A. `m` on a row whose `m` rests only on an FX candidate: per candidate. This is a decision this spec takes on an ambiguous source, not something 0005 states (R1, *Conventions*, R3).**

**0005 can be read two ways, and the human chose one at re-plan.** The decision is binding, and the spec records that it is an interpretation.
- *Per-candidate reading (chosen).* §7's FX passage is about the candidate: "**any** candidate with movements in more than one currency … the user confirms it with `m`" (`eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md:1214-1224`). So is its precedence sentence, though only for a candidate that is also a trade: "Where a candidate both passes the trade predicate (§18.1) and moves more than one currency, this rule governs: it is a chosen match, confirmed with `m`" (`:1244-1246`). §8.2 names "a row §7 offers **a candidate** as its match because **the candidate** moves more than one currency". A single-currency candidate next to it is then still the ordinary ambiguous case (§8.2: "Ambiguous or absent → queue. Never guess").
- *Row-level reading (v5's).* §8.2 grants the exception for the whole row: "An `m` under a row that is not orphaned aborts the parse — except under … a row §7 offers a candidate as its match …, where the user's choice of a candidate is that row's match decision" (`:1454-1462`). §12 reads the same way: "`m` on a candidate line under … a §7 FX confirmation" (`:2626-2629`). So does the row half of §7's gate sentence: "the gate is applied both to the matched entry's postings **and to the postings the row's rule or classifier proposes** … if either would hold the row back" (`:1229-1234`).

v5 takes the row-level reading: it makes the whole row `full` (`v5:108-120`), so `m` is legal on every kind-`m` line (`v5:291-299`). The human chose the per-candidate reading because it does not let a single-currency candidate become a chosen match just by standing next to an FX one. **The human re-confirms this at sign-off.** It adds an offer value (`fx_confirmation`) and a record member (`fx_offered`) to the contract #32 and #194 build against, and that contract change rests on this reading.

- **Offer.** Add the offer `fx_confirmation`. In *Conventions* (`v5:101-127`) it comes after `full` and before `no_chosen_match`, and goes to a row whose only ground for `m` is a §7 FX confirmation. A row the trade screens queued, or a line of a multi-currency source, stays `full`, and `m` stays legal on all its kind-`m` lines; 0005 grants those rows `m` on other grounds. A no-create row keeps its no-create offer: R6 is unchanged, and §8.2's "the FX-leg gate holds the row back" is row-level. So the §7-FX-confirmation ground moves **out of** item 4's `full` (`v5:108-120`) into this new item, and C97's reasoning follows it.
- **What it offers.** What `full` offers (`a`, `s`, `x`, and `?`; §7: "The user may instead decline it: `a` …"), except that `m` is legal only on a kind-`m` line §7 offers as the match. That is an entry that moves more than one currency, or one whose own postings the FX-leg gate would hold back. That second kind is the **candidate half** of §7's gate sentence (`:1229-1234`). Its **row half** (the gate applied to the postings the row's rule or classifier proposes) holds the row itself back. Such a row is an FX-held, no-create row, and item 3 gives it its no-create offer with `m` on every line, as above. `fx_confirmation` never covers it. `m` on any other line under an `fx_confirmation` row MUST abort.
- **Record.** The parser takes which lines those are from the review record, never from the file. Each element of `lines` (R3, `v5:508`) gains one boolean member, `fx_offered`. It is `true` on a line §7 offers as the match and `false` otherwise, and it is written for every row so that the shape does not vary by offer. R3's `offer` member (`v5:507`) lists `fx_confirmation`. R3's JSON record example shows `fx_offered` on its lines.
- **Cases.** These use a **variant** of E1's third file. E1's third file itself (`v5:790-803`) and C87/C88 stay unchanged, still `no_chosen_match`. The variant is the same review with a third entry in `6a7b8c`'s window, described in the case condition (as C70–C73 describe theirs). It is not a new inline file.
  - **The third entry.** It is a hand-written entry dated 2026-07-23 with exactly two postings: `Aktiva:Bank:Haushaltskonto  -12,00 EUR` and `Aktiva:Bank:Pfundkonto  10,20 GBP @@ 12,00 EUR`. A total price balances it (0005 §7, `:1215-1217`: "with a price, or through currency trading accounts"). There are no trading-account postings. A price is not a movement, so the review shows one kind-`m` line in `(split)` form with exactly two posting lines, `.0` (−12,00 EUR, `Aktiva:Bank:Haushaltskonto`) and `.1` (10,20 GBP, `Aktiva:Bank:Pfundkonto`), like `3a4b5c`. Its amount column shows −12,00 EUR, the movement in the searched account and currency. Do picks its 12-hex candidate ID.
  - the variant: what `review-file` records → offer `fx_confirmation`, `fx_offered` `true` on the FX line only, and `postings` holds exactly the two postings above;
  - the variant with `m` on the plain line `6a7b8c.m2d4f6a8c0e13` → exit 5;
  - the variant with `m` on the FX line → accepted, a chosen match (`match_source` `chosen`);
  - the variant with `a` on the row, every line `-` → accepted, a create bound to the shown candidates;
  - C97 (E5's `3a4b5c`) now records `fx_confirmation`, not `full`, with `fx_offered` `true` on its one line.
  - E5's prose for `3a4b5c`'s candidate (`v5:968-969`) gains the same balancing, `68,40 GBP @@ 80,00 EUR` on the `Aktiva:Bank:Pfundkonto` posting. This is a forced edit under A, so that both FX fixtures are valid Beancount and show the same two-posting shape. Its file lines stay unchanged.
- **Open question 23** (`v5:1168-1173`) is rewritten to record **both** readings above. It cites §7, §8.2 and §12 by anchor, quotes §8.2's row-level exception and §12's "`m` on a candidate line under … a §7 FX confirmation", and states that v1 takes the per-candidate reading as its own decision. A 0005 amendment or the human can reverse it before the spec is `stable` (#197). It must not present the per-candidate reading as what 0005 says.

**B. R5: a saved file replaces a judgement only where it shows `u` (R5).**

v5 contradicts itself. `v5:662-665` makes `decide` replace the whole judgement with the file's `u` marks on any row whose offer allows `u` on at least one line. `v5:670-689` says "A change of offer alone never ends a judgement", and C101 relies on that. On a C9 row (the proposed match's line P is covered by a judgement, and `review-file` always writes `-` there, `v5:655-660`) that also has a settlement-evidence line F, saving the file unedited silently ends P's coverage.

- **Rule.** For a listed row, `decide` replaces the judgement's coverage **only for the entries on lines where the row's offer allows `u`** (*Syntax*), with the lines marked `u` there. Coverage of entries on every other line is kept unchanged. The row whose offer allows `u` on no line (`v5:681-682`) becomes the special case of this rule. Reword `v5:662-665` and keep `v5:670-689` consistent with it.
- **Cases:**
  - a C9 row with a second settlement-evidence line F, a judgement covering P and F, and the file saved as `review-file` wrote it (P `-`, F `u`, row `?`) → accepted. The judgement still covers P and F;
  - the same file with F's `u` cleared → accepted. The judgement covers P only;
  - OQ 22 (`v5:1161-1167`) gets one sentence that B follows from it.

**C. E2's `c5d6e7` made reachable (R2, R6, E2).**

`c5d6e7` is a transfer from the multi-currency source `Aktiva:Bank:Waehrungskonto`. 0005 §7 makes such a transfer `out_of_scope` in v1 ("a transfer that touches an account whose statements carry more than one currency, on either side, is `out_of_scope`"). So it is a no-create row, and E2's text (`v5:818-826`), its file (`v5:853-855`) and C18/C19 (`v5:1002-1003`) get it wrong.

- **Fixture.** Keep the row, its two candidates and their identities. Its offer is `no_create_multi`, and `review-file` writes the no-create comment directly above its row line (`v5:169-174`). Its wording is free, e.g. `#   transfer touches a multi-currency account: no create`. The `#   2 identical entries` comment stays above the candidate line.
- **History of the first-side entry.** Autobook created it from the matching line of the `Aktiva:Bank:Girokonto` statement, and applied it, **before any statement of `Aktiva:Bank:Waehrungskonto` carrying a second currency was admitted to staging**. At that point the gate did not hold the transfer back. An applied row is history. §7 lets such a row still resolve "by matching an entry that exists (… or the entry Autobook created for its first side)". E2's prose says this in one or two sentences. The human confirms at sign-off that this history is possible.
- **Cases:**
  - C18 also asserts offer `no_create_multi` and the comment;
  - C19 keeps exit 5 for R2's reason (equal fingerprints, different identities). `m` is otherwise legal under `no_create_multi` (R6), so the abort is attributable to R2. Its condition text says so;
  - new: E2 with `a` on `c5d6e7` → exit 5, nothing recorded (no-create, R6).

**D. A `u` that `review-file` wrote, then `a`: the abort stays, and is pinned (R5, R1).**

`review-file` writes `u` on a line a judgement in force covers (`v5:655-660`), and `a` with `u` aborts outside R1's automatic-match case (`v5:627-628`). So a file `review-file` wrote aborts after the most natural edit, `a` on the row, until the user clears the `u` they never typed. **Decision: keep the abort.** It is loud and consistent, and the parser never ignores a visible mark.

- **Text.** One sentence in R5 *Keeping and replacing it* states this consequence, and that clearing the `u` (or deciding with `s`/`x` where allowed) is the user's way out. A create ends the deferral anyway (§18.1).
- **Case:** E2's `6f2e88` (offer `full`), with a judgement in force covering `6f2e88.e40d6b1f8c357`, so `review-file` writes `u` there. Saved with `a` on the row and that `u` kept → exit 5, nothing recorded. The positive control: the same file with that `u` cleared → approved create.

**E. "Trade booked twice": explicitly deferred to #199, accepted.**

The review record does not say which line was the proposed automatic trade match. So re-reading one saved file (`decide`, then `apply --from`) can refuse the create, or read a create where the user meant the match. v5 already states the gap in Open questions (`v5:1194-1206`) and points to R4/#199 from R1. That stays as built. No `reviews.baselines` member is added for it here. A reviewer finding on it is not a defect of this patch.

### Kept (from v3 and rounds 1–5; keep these, with their conformance cases)

- The offer values and their precedence (as extended by A). The parser judges against the offer in the review record, never against the comment or the account column.
- The candidate ID `<row>.<kind><first 12 hex of the review fingerprint>`, with kinds `m` and `e`.
- One line per entry across all screens (kind `m` wins).
- The amount column in the searched account and currency, and `(split)` with posting lines.
- Read-only fields are compared; the description is not compared.
- An unknown candidate ID aborts. The real line is kept in the case.
- Indistinguishable candidates appear as one line with a count. `m` on that line aborts, even if the canonical identities differ.
- The `reviews.baselines` shape (`offer`, `lines`, `shown`, `approved`, `unrelated`), with A's one added line member. Empty is distinct from none, and money is never a float.
- A rejected FX-held row is `evidence_only`.
- A rule-excluded row is a no-create row.

### Settled points (from the parent's Plan; already met by v5, keep them)

1. **`s`/`x` on a no-create row (R6).** Legal only under `no_create_multi`. Cases: E5 with `x` on `2c3d4e` → exit 5; E5 with `s` on `2c3d4e` → exit 5; `x` on a no-create line of `Aktiva:Bank:Waehrungskonto` → accepted.
2. **`a` with `u` (R1/R5).** On an automatic-trade-match row, `a` plus exactly one `u`, on the proposed match's line. Case: `a`, with `u` on the proposed match's line and on another settlement-evidence line → exit 5.
3. **Evidence-only `u` on a rejected automatic match (R5).** Case: saved as `?` with `u` on the formerly proposed line → exit 0, recorded under `unrelated`, row stays `rejected`.
4. **Settlement evidence in another currency (R1/R3).** Shown in the row's currency, else the one other currency, else `(split)`. Stored as shown. Cases: the GBP-only entry on a EUR row is kind `e`, in `shown.settlement`, and `m` → exit 5; the recording case for `lines` with `currency` `GBP`.
9. **Owners of what v1 leaves out (Scope):** #32, #194, #196. No link to architecture chapter 5.
10. **Closing.** `Closes #198`, `Refs #126`. Stabilisation is #197.

Points 5–8 belong to #199.

### Settled at sign-off in earlier rounds (do not re-raise)

- The C4-ci docs red is the untracked-file harness gap (rounds 3–5).
- E3's `3e4f5a` history (round 4): its source account is named so that `full` held, with its lines and C40–C43 unchanged.
- The `identity.py` link is dropped; whether the content hash and the review fingerprint are one value stays in Open questions.
- The plan-advisory items from the first Plan (`notes.json`, the falsifiability of criteria 6 and 8, the E3 history, the `identity.py` link, criterion 2's wording) are handled in this brief. They are stale and are not findings of this patch.

Plan-review response (iteration 6, `plan-advisory-plan-reviewer.md`): all six findings were taken into the brief.
- (1) Point A now states both readings of 0005 (§7, §8.2, §12, and §7's row half). It treats the per-candidate reading as a decision this spec takes, flagged for the human to re-confirm at sign-off. OQ 23 records both readings. The elided trade-predicate clause in §7's precedence sentence is now quoted in full.
- (2) A's FX entry is pinned as two postings balanced by `@@ 12,00 EUR`, with no trading accounts. It is a variant of E1's third file, so C87/C88 stay unchanged. E5's `3a4b5c` prose gets the same balancing.
- (3) The anchor-check script and v5's patch are given as absolute bundle paths.
- (4) v5's `v1.md` is copied to `sources/v1-iteration-v5.md`. Every `v5:N` in this brief was re-checked against it.
- (5) The brief declares no dependency on #186, and the ordering note says why. Criterion (8) now runs the anchor check against both `eb0a431`'s and `67232fc`'s 0005; both give "11 fragments, 0 unresolved" today.
- (6) "Forced edits" is a closed list now. Each one must name its A–D point and the `v5:N` sentence it corrects, and an edit without that link is a defect.

## Iteration 6 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the full gate on a commit tracking both new files and the 0005 fragments against main. The documentation probes went red→green, the tracked-docs scan passed, and the frozen CI red reproduced only with the files untracked. No behavioral test ran for this docs-only change (`gate-logs/C4-ci.log:253–267`, `gate-logs/C4-verify.log:7–10`, `docs/design/specs/review-file/v1.md:1304–1314`).; T5 Judgment — Make the R5 storage trigger unambiguous. “Such a line” can refer to the just-mentioned automatic-trade line that cannot carry a judgement, which would leave an ordinary valid `u` like C99 without a persistence rule (`docs/design/specs/review-file/v1.md:705–715`, `:1127`).; **R5's replacement rule has an ambiguous pronoun that can be implemented wrongly.**; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v6/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 7 — carry-forward (from the previous attempt)
- Sign-off rationale: Human accepted the design decisions at sign-off (keep them; do not reopen): (1) when the only currency-exchange (FX) reason comes from one candidate, the `m` approval belongs to that candidate, not the whole row; (2) point A as built is accepted: a §7 FX confirmation on the row's own ground stays inside `full` when the row's postings come from a model guess or a proposing-only rule (OQ 23, C107), and `m` is offered on every kind-`m` line; (3) E2's first-side history and requiring the user to clear a pre-filled `u` before creating are accepted as fit for #32/#194; (4) the iteration-5 carry-forward and the prior-art check are confirmed. Rebuild = the patch as it stands plus ONLY these three small spec fixes; every other line stays byte-identical: - T5: add conformance cases for (a) a same-currency candidate held back by its own postings: start from C103, use a balanced EUR→EUR entry into an admitted multi-currency account, expect `fx_confirmation` with `fx_offered: true` on that line and `m` accepted; and (b) saving `m` in C107: expect a chosen match with nothing created despite `fx_offered: false`. - E2 (v1.md ~:875-877): add the clause that a deciding rule books `c5d6e7` to `Aktiva:Bank:Girokonto`, so the no-create (`no_create_multi`) status follows from the fixture. - C112 (~:1144): add to the outcome "the judgement no longer covers that entry; `unrelated` is `null` in both records". Optional: a one-line pointer in C107 to §7's "`a` with account unchanged aborts" gate. The docs-gate red (two README links to the new, untracked spec files) is the known harness gap, not a defect.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Human accepted the design decisions at sign-off (keep them; do not reopen): (1) when the only currency-exchange (FX) reason comes from one candidate, the `m` approval belongs to that candidate, not the whole row; (2) point A as built is accepted: a §7 FX confirmation on the row's own ground stays inside `full` when the row's postings come from a model guess or a proposing-only rule (OQ 23, C107), and `m` is offered on every kind-`m` line; (3) E2's first-side history and requiring the user to clear a pre-filled `u` before creating are accepted as fit for #32/#194; (4) the iteration-5 carry-forward and the prior-art check are confirmed.
  Rebuild = the patch as it stands plus ONLY these three small spec fixes; every other line stays byte-identical:
  - T5: add conformance cases for (a) a same-currency candidate held back by its own postings: start from C103, use a balanced EUR→EUR entry into an admitted multi-currency account, expect `fx_confirmation` with `fx_offered: true` on that line and `m` accepted; and (b) saving `m` in C107: expect a chosen match with nothing created despite `fx_offered: false`.
  - E2 (v1.md ~:875-877): add the clause that a deciding rule books `c5d6e7` to `Aktiva:Bank:Girokonto`, so the no-create (`no_create_multi`) status follows from the fixture.
  - C112 (~:1144): add to the outcome "the judgement no longer covers that entry; `unrelated` is `null` in both records".
  Optional: a one-line pointer in C107 to §7's "`a` with account unchanged aborts" gate.
  The docs-gate red (two README links to the new, untracked spec files) is the known harness gap, not a defect.
- Failing gate: C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) — nox > * docs: failed, took a second
- Full previous attempt preserved in `iteration-v7/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
