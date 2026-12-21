# Adversarial review — issue 198 (review-file spec, review part)

Scope: `docs/design/specs/review-file/v1.md`, `docs/design/specs/README.md` and `docs/design/README.md:23-31`, checked against the target tree at `$PDCA_TARGET`. This is a docs-only patch, so no test can go red→green (`gate-logs/C4-verify.log:10`, UNVERIFIABLE 77, as the brief expects).

## Attacks on the evidence

- **The C4-ci red is environmental, not a defect. I could not refute the docs gate.** Both frozen attempts fail only on `docs/design/README.md:23` → `specs/README.md` and `:24` → `specs/review-file/v1.md` (`gate-logs/C4-ci.log:125-126`, `:254-255`). Those are links to the two new, untracked files. I re-ran the gate in a scratch copy of the target with the new files staged (`git add -N docs/design/specs`):
  - `docs_links.py` reported `176 relative links in 44 Markdown files, 0 broken`, exit 0. This time it scanned `v1.md`'s own links too.
  - `lint_docs.py` passed.
  - `typos` was clean.
- **The criterion (8) anchors hold. I could not refute them.**
  - No `0005…:NNN` line citation appears in `v1.md`.
  - I computed the GitHub slugs of 0005's headings by hand: `#1-scope`, `#43-exit-codes`, `#44-contracts-…`, `#7-correlation`, `#81-queue`, `#82-match_existing`, `#103-apply`, `#11-staging`, `#12-review-file`, `#16-build-order` and `#181-s1-the-cash-side-v1`. Each matches a heading in `docs/design/proposals/draft/0005-beancount-ledger.md` (lines 94, 270, 285, 1051, 1336, 1352, 1610, 2424, 2592, 2837, 3026).
  - The two AGENTS.md fragments also resolve (`v1.md:959-960`).
  - I did **not** run the shipped `check-0005-anchors.py`, because it lives in autobook-pdca and not in this sandbox.
- NEEDS-HUMAN [human] — Criterion (6) for `v1.md`'s own links is, by the brief's rule, a §6 item. The reason is that C4-ci did not run with the files tracked (`brief.md:32`; `.github/docs-check/docs_links.py:291`, `:306`). My staged re-run above came out green, so the evidence supports accepting it. Still, the harness gap (a plain `git apply` in the worktree) is the human's to close. The criterion (8) anchor re-check on the tree after the #186 fold also still has to happen: the 0005 in this target may be from before #186.

## Attacks on the fix (the spec's content)

- NEEDS-HUMAN [impl] — **v1 makes `m` legal on rows where 0005 says `m` aborts, and it does not record the conflict.**
  - **What 0005 says.** 0005 §12 (`0005-beancount-ledger.md:2626-2630`) and §8.2 (`:1454-1464`) allow `m` only in four cases:
    - under an orphaned row;
    - under a row the trade screens queued;
    - on a §7 FX confirmation;
    - on a line of a multi-currency source.
  - §8.2 says "An `m` under a row that is not orphaned aborts the parse — except …" those cases.
  - **What v1 says.** The catch-all row of v1's R1 table (`v1.md:147`, "Any other row whose screens found an entry: an exact candidate …", added for open question 16) now lists *every* queued row that has candidates. R1's `m` rule (`v1.md:267-270`) accepts `m` on any kind-`m` line. Nowhere does it limit `m` to 0005's four row classes.
  - **Concrete failing case:** a row on `Aktiva:Bank:Girokonto` (single-currency, not a settlement account, no FX), `-18,50 EUR`. Two distinct hand-written `-18,50 EUR` entries lie within ±5 days, so the row is queued as "ambiguous match" (§8.2 "Ambiguous or absent → queue. Never guess", `:1366`).
    - Under v1, `review-file` writes two kind-`m` lines with the offer `full`.
    - `m` on one of them is accepted and recorded as `match_source` `chosen`.
    - Under 0005 §12/§8.2 the same file must exit 5.
  - **Why this matters:** the #32 renderer and the #194 parser, each following one of the two documents, would disagree on whether this file parses. Preventing that disagreement is the spec's stated purpose (`v1.md:24-26`).
  - **Why it breaks the brief:** the brief's rule is "the source wins and the spec records the conflict as an open question" (`brief.md:10`). The spec does neither. Its "Left open" list (`v1.md:928-946`) does not mention this conflict.
  - **Fix (the builder can do it):** in R1, make `m` abort on a row outside 0005's four classes, and add a conformance case for the ambiguous ordinary row. Or, if the human wants to widen `m`, record this as an open question instead.
- **Lower severity, not a §6 item: the same catch-all row lists a no-create row that can take no decision at all.**
  - **The case:** a rule-excluded row on a single-currency source, whose only screen hit is a destination-search or §7 amount-independent-transfer entry (kind `e`). It falls through table rows 5 and 6 (`v1.md:143-144`, which need "a match candidate or deferring evidence") into the catch-all (`:147`) with the offer `no_create`.
  - **What the user can do:** only `?`.
    - `m` aborts on kind `e` (`:273`).
    - `u` aborts on a destination-only line (`:357`), and it is not settlement evidence or an exact candidate either (R5, `:514-521`).
    - `a` aborts under R6 (`:589`).
    - `s` and `x` abort under `no_create` (`:597`).
  - **Why it conflicts:** *Conventions* quotes §7: such a row is shown "only for `m` … or for an evidence-only decision" (`v1.md:86-87`). Showing it is harmless, but it contradicts that sentence. This could be folded into the fix above: exclude, from the catch-all, no-create rows that have no decision to offer.

## Attempted and not refuted

- **Settled point 1** (`s`/`x` on no-create rows) is consistent across the documents: *Conventions* `v1.md:105-107`, R5 `:528-531` and R6 `:595-602` agree, the offer comes from the record, and cases C56–C60 cover it. The FX-held + rejected → `evidence_only` precedence holds (C40). Rule-excluded rows with deferring evidence → `no_create` holds (C77, C78).
- **Settled points 2–4** each have their case:
  - point 2: C67;
  - point 3: C69;
  - point 4: C70–C72, with C73 and C81 pinning the `(split)` amount-column form and its compare.
- **The E2 date geometry:** I recomputed the ±5-day windows for the destination search and the settlement screen, including §18.1's one-hop trade-evidence rule (`0005:3200-3215`), for `a07c31` (07-22), `6f2e88` (07-30), `b1c2d3` (08-12) and `c5d6e7` (08-20). No row's screens reach another row's entries, so the iteration-2 T5 inconsistency is gone.
- **The iteration-2 R2/R5 conflict** (an entry found both by the destination search and by the settlement screen) is now settled one way, in R2 at `v1.md:364-380` with C82 and C83.
- **R5 `units` example** (`v1.md:465`): 0.125 + 0.0010 = 0.1260, correct. No float appears in the JSON shape (`:403-445`).
- **Brief criteria (2), (5) and (7):**
  - (2): the README drops "no specification yet", "first specification" and "second candidate", and keeps the sentence that the ledger format is specified when the ledger writer is built.
  - (5): the framing row names #32, #194 and #196 and does not link architecture chapter 5 (`v1.md:61`; no "architecture" in the file).
  - (7): the fixtures are synthetic.
<!-- pdca:leaf-complete -->
