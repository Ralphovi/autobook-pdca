# Adversarial review: issue 198, review-file spec v1 (review part)

This is a docs-only patch, so there is no red→green test to re-run. C4-verify returned UNVERIFIABLE (exit 77, `gate-logs/C4-verify.log`). I tried to break the deterministic checks and the spec text itself. All `path:line` citations refer to the patched tree at `$PDCA_TARGET`.

## Evidence

- **C4-ci red (`gate-logs/C4-ci.log:125-127`) is environmental. It is not a refutation.** The log has only two broken links: `docs/design/README.md:23-24` → `specs/README.md` and `specs/review-file/v1.md`. It scanned 42 files, so `v1.md` was never checked (the harness gap the brief names). I copied the target into my scratch directory, ran `git add -N docs/design/specs` and re-ran both checks. `docs_links.py` reported "176 relative links in 44 Markdown files, 0 broken" (exit 0), and `lint_docs.py` returned OK. So criterion (6) holds for `v1.md`'s own links, and no link was turned into inline code: `v1.md:827-846` are all real reference links. The `check-gates.json` row is still `fail` with `overall: fail`.
- NEEDS-HUMAN [human] — The gate row C4-ci is red only because the harness applies new files untracked. Clearing it needs a gate re-run with the files tracked, or a human override at sign-off. I confirmed the green in a scratch copy, but that run is not the gate.
- **Criterion (8), anchors.** I could not use the bundle's `check-0005-anchors.py` because it lives in autobook-pdca, so I recomputed the GitHub slugs myself. All 11 0005 fragments at `docs/design/specs/review-file/v1.md:827-837` and the 2 AGENTS.md fragments at `:838-839` resolve against this tree. `grep '0005…:NNN'` finds no line citations.
- NEEDS-HUMAN [human] — Nothing in the target tells me whether #186's edits to 0005 are folded in. The brief requires the anchor check to be re-run on the folded tree after #186, and that re-run is still open.
- **Criteria (1) and (2) hold.** The front matter and all seven template sections are present (`v1.md:1-16`, `:18`, `:28`, `:68`, `:119`, `:549`, `:560`, `:746`). `docs/design/README.md:23-31` drops "no specification yet", "first specification" and "the second candidate", links `specs/README.md` and the spec, and keeps "specified when the ledger writer is built".
- **Criteria (4) and (7) hold.** Every case the settled points require is in the table: point 1 → C56, C57, C58 (plus C59, C60); point 2 → C67; point 3 → C69; point 4 → C70, C71, C72. I also checked each "Kept from v3" item against a case: C4, C5, C10, C11, C16, C18, C19, C22, C23, C40, C49, C51, C60, C63-C66, C74, C76. None is missing. The fixtures use synthetic names only.
- **The `identity.py` drop holds.** `v1.md:171-174` now rests only on §8.2. 0005 §8.2 (`0005-beancount-ledger.md:1372-1374`, "the same fields as the review fingerprint") supports "built from the same fields".

## Spec text (attempts to break the contract)

- NEEDS-HUMAN [impl] — **`s`/`x` together with `u` on a `full` row is now undetermined.** `docs/design/specs/review-file/v1.md:461-462` says the row line of a row carrying `u` "may be `?`, or `s` or `x` where R6 allows them". R6 (`:505-547`) only grants `s`/`x` on no-create rows; it says nothing about a `full` row. Read literally, this makes `s`/`x` + `u` on any `full` row an abort. That contradicts 0005 §18.1 (`0005-beancount-ledger.md:3372`, "`s` and `x` keep their meanings … and do not end it"), and it contradicts the implication of R1 `:277-278` and C8 that only the proposed-match line is special. **Concrete case:** take E2, row `6f2e88` (offer `full`, with deferring settlement evidence `6f2e88.e40d6b1f8c357`). Save it with `x` on the row line and `u` on `6f2e88.e40d6b1f8c357`. Under v1 this could be either accepted or exit 5, and no case in the table pins it. The point-1 rewording was aimed only at no-create rows. **Fix:** say "where the row's offer allows them (R5 *Evidence-only rows*, R6)" and add an accept case for `x` + `u` on a `full` settlement-evidence row.
- NEEDS-HUMAN [impl] — **`(split)` in the amount column has no defined line form.** `v1.md:207-208` (settled point 4, third bullet) and C73 (`:741`) put `(split)` in the **amount** column. 0005 §12's row format (`0005-beancount-ledger.md:2597-2604`) only shows `(split)` in the **account** column, after an `amount currency` pair. v1 says it does not define the row format (`:48`), yet it introduces a new amount-column token without an example line. It also does not say what the read-only compare (`:222-226`) checks when the stored `amount_cents`/`currency` are `null` (`:403-405`). The #32 renderer and the #194 parser would each have to invent the layout. For example, is it `(split)  (split)  desc`, and is the currency column empty? That is the divergence this spec exists to prevent (Motivation, `:24-26`). **Fix:** add the C73 line as an inline example and one sentence on how `(split)` is compared on the amount column.
- **The R1 and R5 cases rely on the R4 placeholder (informational, inherited from v3).** E1's main fixture rows `4b7a10`, `1a2b3c` and `4d5e6f` are orphaned (`:577`, `:594-597`). Yet R1 `:150-151` gives "the decisions on a row whose review record holds the offer `orphan`" to R4, which is empty (`:441-443`). R1 `:249-250` also requires an abort on "an `m` that R4 does not allow". So C1, C2, C3, C15 and C65 cannot be fully conformance-tested against this revision alone, until #199 lands. This is within the brief's split and the v3 text the brief says to keep, so I am not raising it as a defect. #194 should not treat v1 alone as enough to cover orphan rows.

## Attempted and not refuted

I tried to break the following and could not:

- offer precedence: C40, C61, C62, and `:101-113` against the R1 table at `:132-141`;
- the point-1 legality split: R6 `:522-529` against Conventions `:86-87` and the R1 table rows `:136-139`;
- the E3 `3e4f5a` reword (`:635-639`): only the backstory changed, and its lines and C40-C43 are unchanged;
- the point-4 stored shape (`:395`, `:400-407`) against C72 and C73;
- the exactly-one-`u` create: `:266-269` with C67 and C68;
- the evidence-only `u` on the formerly proposed line: `:285-289` with C69;
- the owner row for framing and encoding (`:61`): it names #32, #194 and #196 and does not link architecture chapter 5;
- money: `amount_cents` is an integer and `units` is a string (`:342-346`, C76), so no float can appear.

<!-- pdca:leaf-complete -->
