# Build notes: #198 review-file-spec-candidates, iteration 6 (Do)

Withheld from the reviewer; for the human at sign-off.

## What this build is

- **Starting text.** `iteration-v5/patch.diff`, applied unchanged on `eb0a431` in
  `$PDCA_WORKTREE`. Its `v1.md` was byte-identical to `sources/v1-iteration-v5.md`
  (checked with `cmp` before any edit).
- **What changed.** Only the edits of *Settled at re-plan* A–D, plus the forced edits
  they cause. Every other line of v5's `v1.md` is byte-identical. Where an edit
  changed a sentence, I kept v5's line breaks on the lines after it, even where that
  leaves a short line (`v1.md:408`, `:420`, `:596`, `:319`, `:1197`, `:1222`). That
  way no unedited v5 line shows up in the diff. Markdown renders these the same.
- **The other two files are unchanged from v5.** The blobs are identical to v5's:
  - `docs/design/README.md` → `9e388da`;
  - `docs/design/specs/README.md` → `a065113`.
- **`v1.md` result.** Blob `3534253`, 1,324 lines. v5 had 1,226.
- **Test file:** none, as the brief says ("Test file: none"; docs-only). C4-verify will
  report UNVERIFIABLE: autobook-pdca `6e6e302:engine/scripts/run-verify.sh:149`
  classifies `docs/*` / `*.md` as non-behavioural, and `:156` and `:159` exit 77.
- **Citation conventions in this file:**
  - `v1.md:N` means `docs/design/specs/review-file/v1.md` line N in the patched tree
    (`eb0a431` + `patch.diff`; the same blob on `67232fc` + `patch.diff`);
  - `v5:N` means line N of `sources/v1-iteration-v5.md`;
  - `0005:N` means `eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md:N`.

## For the human at sign-off (decide or confirm)

1. **A, the per-candidate reading of 0005, needs your re-confirmation.** The brief
   asks for this. `v1.md:113-138` and OQ 23 (`v1.md:1248-1270`) record it as v1's own
   decision, not as what 0005 says.
2. **One deviation from the brief's wording in A, made under the brief's own rule
   "Where a source and this brief conflict, the source wins and the spec records the
   conflict as an open question" (brief l.13). Please confirm.**
   - **What the brief says.** A says the row half of §7's gate sentence ("the gate
     applied to the postings the row's rule **or classifier** proposes") "holds the
     row itself back. Such a row is an FX-held, no-create row … `fx_confirmation`
     never covers it."
   - **Where 0005 disagrees.** That holds for a *deciding* rule's postings: the row
     is rule-excluded, a no-create row (0005:1198-1206). It does not hold for a
     model's guess or a rule that only proposes. Such a proposal cannot put a row out
     of scope (0005:1198-1200, "Only a rule that decides the row … can put a row out
     of scope"). The gate only queues the row as "possible FX leg" (0005:1209-1213).
     Yet §7 still says "the match becomes a chosen match that needs `m`"
     (0005:1229-1234, "the row's rule **or classifier** proposes … a proposed
     destination that currency validation discarded included").
   - **What the brief text would have produced.** Read literally, such a row is
     neither no-create (Conventions, `v1.md:90-91`, "A row the gate only queues as
     'possible FX leg' is not a no-create row") nor offered `m` on its single-currency
     match. It would fall to `fx_confirmation` with no `fx_offered` line, or to
     `no_chosen_match`. Either way `m` aborts, contrary to 0005:1233-1234.
   - **What I did.** The row's own ground stays row-level, as the brief treats it
     for held-back rows ("§8.2's 'the FX-leg gate holds the row back' is row-level").
     Where the gate holds the row back, the row gets its no-create offer (item 3,
     unchanged). Where the gate only queues it, the row gets `full` (item 4). See
     `v1.md:108-112` and `:123-129`. This is exactly what v5 gave it: v5:108-120,
     "Where such a row is a no-create row, item 3 gives it its offer; every other §7
     FX confirmation is `full`".
   - **What it does not touch.** `fx_confirmation` keeps exactly the brief's two
     candidate kinds: an entry that moves more than one currency, or one whose own
     postings the gate would hold back.
   - **Where it is recorded and pinned.** OQ 23 (`v1.md:1263-1268`) and C107
     (`v1.md:1135`).
   - **Why it does not touch your concern.** You chose the per-candidate reading so
     that "a single-currency candidate [does not] become a chosen match just by
     standing next to an FX one". On such a queued row, the match that §7 makes a
     chosen match is the row's early `match_existing` result (0005:1229-1234). That
     is the one unclaimed entry passing the predicate: §8.2 matches only when the
     search is unambiguous and queues an ambiguous row (0005:1357-1366). So the case
     your concern is about does not arise.
3. **C, the history of E2's first-side entry, needs your confirmation that it is
   possible** (brief). The text is at `v1.md:877-882`: created and applied from the
   Girokonto line before any second-currency statement of `Aktiva:Bank:Waehrungskonto`
   was admitted. It quotes 0005:1133-1135, "such a row still resolves by matching an
   entry that exists (… or the entry Autobook created for its first side …)".
4. **Criterion (6) for `v1.md`'s own links is a §6 NEEDS-HUMAN item** unless C4-ci
   ran with the files tracked (brief). The staged run below covers it: 0 broken, and
   `v1.md` is in the scanned set.

## Region map: v5 → v1.md, each with the settled point it serves

A forced edit names its A–D point and the v5 sentence that point made false.

| # | v5 → v1.md | Point | What and why |
|---|---|---|---|
| 1 | v5:108-121 → v1.md:108-139 | A (offer) | Conventions *Offer*: item 4 `full` loses the candidate-ground §7 FX confirmation. New item 5 `fx_confirmation` comes after `full` and before `no_chosen_match`; it holds the §7 FX confirmation definition, split into the candidate's ground and the row's own ground, what it offers (`a`/`s`/`x`/`?`, `m` only on the line §7 offers), the record pointer and the "decision of this specification" flag. `no_chosen_match` is renumbered 5 → 6. C97's reasoning now follows the ground. The row's-own-ground sentence (`v1.md:123-129`) is the deviation in sign-off item 2. |
| 2 | v5:155 → v1.md:173 | A forced | R1 table row "A §7 FX confirmation". v5:155 "else `full` (C97)" is false under A: C97 is now `fx_confirmation`. |
| 3 | v5:206-207 → v1.md:224-226 | A forced | v5:207 "Whether `m` may be marked on a line of kind `m` is decided by the row's offer" is false under A. Under `fx_confirmation` the line's record (`fx_offered`) decides too (A: "The parser takes which lines those are from the review record"). |
| 4 | v5:296-298 → v1.md:315-319 | A forced | v5:296-298 "So `m` is offered under `full`, under `orphan` (R4) and under the two no-create offers (R6)" lists where `m` is offered. Under A it is also offered under `fx_confirmation`, on `fx_offered` lines only. |
| 5 | after v5:307 → v1.md:329-331 | A | The new abort bullet: `m` on a line with `fx_offered` `false` under `fx_confirmation` (A: "`m` on any other line under an `fx_confirmation` row MUST abort"). |
| 6 | v5:382-383 → v1.md:406-408 | A forced | v5:382-383 "`a` creates over all where the offer is `full` or `no_chosen_match`". Under A, `fx_confirmation` offers `a` (A: "What `full` offers (`a`, `s`, `x`, and `?`…)"), so the list would deny it. |
| 7 | v5:394 → v1.md:419-420 | A forced | v5:393-394 "`a`, where the offer is `full` or `no_chosen_match`, creates over it". Same reason as row 6. |
| 8 | after v5:472 → v1.md:499 | A | The JSON record example shows `"fx_offered": false` (A: "R3's JSON record example shows `fx_offered` on its lines"). The example's line is single-currency, so `false`. |
| 9 | v5:507-508 → v1.md:534-535 | A | The member table: `offer` lists `fx_confirmation` (the forced edit the brief names), and `lines` lists `fx_offered`. |
| 10 | after v5:526 → v1.md:554-563 | A (record) | New paragraph **The match §7 offers**. It defines `fx_offered` (`true` on the candidate-ground lines, `false` otherwise), says it is written on every line of every row so the shape does not vary by offer, that it decides only under `fx_confirmation`, and that the parser takes it from the record, never from the file. |
| 11 | v5:558 → v1.md:595-596 | A forced | v5:557-560 "the offer `full` or `no_chosen_match`, the offers under which `a` creates. Under every other offer `a` aborts" is false under A. |
| 12 | v5:648-649 → v1.md:686-688 | B forced | v5:648-649 "holding the entries of the lines marked `u`" is false under B: kept coverage (C108's P, on a line shown `-`) is recorded too. |
| 13 | v5:660 → v1.md:699-703 | D, plus D forced | D's sentence: `a` beside a `u` that `review-file` wrote aborts (C111); the way out is to clear the `u` or decide with `s`/`x` where allowed; a create ends the deferral anyway. Forced: v5:659-660 "no `u` that `review-file` writes makes the parse abort" is false under D's case, so it now reads "makes the unedited file abort". |
| 14 | v5:662-664 → v1.md:705-713 | B | The rule: `decide` replaces coverage only for the entries on lines where *Syntax* allows `u` as a judgement; every other entry's coverage is kept. "As a judgement" excludes R1's create-`u` on the proposed match's line, which is the C9 line P. One added sentence says where the result is recorded (this review's record, when such a line exists). See the judgement calls below. |
| 15 | v5:682 → v1.md:731-732 | B | v5:681-682 (offer allows `u` on no line) becomes the special case of B: "the replacement (above) has no line to act on". |
| 16 | v5:821 → v1.md:871-873 | C | E2: `c5d6e7` is `out_of_scope` in v1 (§7, transfer touching a multi-currency account), so it is a no-create row with offer `no_create_multi`. |
| 17 | v5:825 → v1.md:877-882 | C | E2: the first-side entry's history, in one sentence (sign-off item 3). |
| 18 | after v5:852 → v1.md:910 | C | E2 file: `#   transfer touches a multi-currency account: no create` directly above `c5d6e7`'s row line. The `#   2 identical entries` comment stays above the candidate line. |
| 19 | v5:968-969 → v1.md:1026-1028 | A forced (named in the brief) | E5's `3a4b5c` candidate gains its balancing, `68,40 GBP @@ 80,00 EUR` on the Pfundkonto posting, with exactly two postings. Its file lines are unchanged. |
| 20 | v5:971 → v1.md:1030-1031 | A forced | v5:970-971 "so the row is a §7 FX confirmation (*Conventions*), and its offer is `full`" is false under A; it is now `fx_confirmation`, on the candidate's ground alone. |
| 21 | v5:1002-1003 → v1.md:1062-1063 | C | C18 also asserts offer `no_create_multi` and the comment. C19 keeps exit 5, and its condition says that `m` is otherwise legal under `no_create_multi` (R6), so only R2 makes it abort. |
| 22 | v5:1065 → v1.md:1125 | A | C97: offer `fx_confirmation`, with `fx_offered` `true` on its one line. |
| 23 | after v5:1070 → v1.md:1131-1140 | A, B, C, D | The new cases C103–C112, listed in the next section. |
| 24 | v5:1108-1109 → v1.md:1178-1180 | B forced | OQ 11. v5:1108-1109 "a listed row's marks replace its judgement where its offer allows `u`" is v5's whole-judgement rule, false under B. It now reads "only on the lines where its offer allows `u` as a judgement". |
| 25 | v5:1125 → v1.md:1196-1197 | A forced | OQ 14. v5:1124-1125 gives the order of the offers, which is false without `fx_confirmation`. |
| 26 | v5:1146-1147 → v1.md:1218-1222 | A forced | OQ 19. v5:1145-1146 "`full` where [§8.2] and [§12] allow `m`" is false under A. |
| 27a | v5:1167 → v1.md:1242-1247 | D forced, plus B | OQ 22. D forced: v5:1166-1167 "no `u` that `review-file` writes makes the parse abort" now reads "…the unedited file abort". B: one added sentence saying B follows from OQ 22's reasoning. |
| 27b | v5:1168-1173 → v1.md:1248-1270 | A | OQ 23 rewritten. It states both readings, cites §7/§8.2/§12 by anchor, and quotes §8.2's row-level exception and §12's "`m` on a candidate line under … a §7 FX confirmation". It says v1 takes the per-candidate reading as its own decision ("not what 0005 states"), and that a 0005 amendment or a maintainer can reverse it before v1 is `stable` (#197). It also records the row's-own-ground handling (sign-off item 2). |
| 28 | after v5:1225 → v1.md:1323 | A | `[i197]` link definition for OQ 23's #197, an external issue link like `[i199]`. |

### The new cases (v1.md:1131-1140)

- **A: C103–C106, on the variant of E1's third file.** The variant is described in
  the case condition, like C70–C73. E1's third file and C87/C88 are unchanged.
  - The FX entry: dated 2026-07-23, with exactly two postings, `Aktiva:Bank:Haushaltskonto
    -12,00 EUR` and `Aktiva:Bank:Pfundkonto 10,20 GBP @@ 12,00 EUR`. Its ID is
    `6a7b8c.m4c6e8a0b2d39`, a new 12-hex value that collides with none of the 22
    existing IDs (grep-checked).
  - The cases: C103 records `fx_confirmation`, with `fx_offered` `true` on the FX line
    only and its two postings; C104 is `m` on `6a7b8c.m2d4f6a8c0e13` → exit 5; C105 is
    `m` on the FX line → chosen match; C106 is `a` → create bound to the shown set.
  - C97 is updated (row 22 of the table above).
- **A, row's own ground: C107** (sign-off item 2). A queued possible-FX-leg row with
  one EUR-only match candidate is `full`, not `fx_confirmation`, and `fx_offered` is
  `false` on its line.
- **B: C108 and C109.** C108: C9's row plus a settlement-evidence entry F, saved as
  written (P `-`, F `u`, row `?`) → P and F are both still covered. C109: F's `u`
  cleared → P only.
- **C: C110.** `a` on `c5d6e7` → exit 5 (R6). C18 and C19 are updated (row 21 above).
- **D: C111 and C112.** C111: E2's `6f2e88` with a judgement covering
  `6f2e88.e40d6b1f8c357`, saved with `a` and that `u` kept → exit 5. C112: the same
  file with the `u` cleared → approved create (positive control).

## Judgement calls, and what I ruled out (with cost)

- **Alternative to sign-off item 2, rejected: give `fx_confirmation` a third
  `fx_offered` kind.** This would mark the early `match_existing` entry on a queued
  possible-FX-leg row.
  - The parse outcome is the same as `full`: on such a row the early result is the
    only unclaimed predicate-passing entry (0005:1357-1366, "Unambiguous" /
    "Ambiguous or absent → queue"), and `m` on any other kind-`m` line fails the
    chosen-match "unclaimed" check anyway (R1 abort bullet, `v1.md:338-340`;
    0005:1465-1468).
  - The cost: about 3 more lines in item 5, about 2 lines in the `fx_offered`
    paragraph to define a row-dependent kind, and C107 asserting `fx_offered` `true`.
  - It also contradicts the brief's "`fx_confirmation` never covers [the row half]",
    and it makes `fx_offered` depend on a propose-time fact (which entry was the early
    result) that `review-file` would have to carry.
  - So I kept the brief's two kinds and routed the row ground to `full` (v5's own
    behaviour).
- **Where B's result is recorded (`v1.md:712-713`).** v5's rule replaced the judgement
  wholesale with this file's marks, so the result implicitly lived in this review's
  record. Under B the result can include entries kept from an older record (C108's P),
  so the spec has to say where it goes. Otherwise the parser has two readings: patch
  the old record, or move the result. I chose this review's record, and only when the
  row has a judgement-`u` line. That keeps C100/C101 exactly as v5 states them: when
  the offer allows `u` on no line, the old record keeps the judgement untouched.
- **"With the row line `?`" became "as a judgement" in B's rule.** v5's `review-file`
  sentence (`v5:655-657`) uses "with the row line `?`" to exclude R1's create-`u`. In
  a `decide` rule that phrase reads as a condition on the saved row line, which is
  wrong for `x`/`s` saves (C80 has `x` with `u`). "As a judgement" excludes exactly
  R1's create-`u` (R5 *Syntax*, `v1.md:652-655`).
- **Sentences checked and left alone, because A–D do not make them false** (so editing
  them would be drive-bys):
  - R3 *Shape* (v5:451-455), "an offer other than `full` and `no_chosen_match`": an
    `fx_confirmation` row always shows a candidate line, so it is keyed anyway;
  - R2's settlement-evidence `a` "where the offer is `full`" (v5:434): a row with
    settlement evidence is never `fx_confirmation` (it is `full` by item 4, as OQ 19
    already says);
  - R5 *Syntax* "A row with the offer `no_chosen_match` carries no `u`" (v5:622-623):
    true, and `fx_confirmation` rows carry none either (they can be created and have
    no settlement evidence), but the sentence claims no exhaustive list;
  - R5 *Evidence-only rows* (v5:636-638): its offer list was already not exhaustive
    in v5 (it omits `no_create_multi`);
  - R6 (v5:695-734): unchanged, as A requires;
  - E5's `2c3d4e` candidate balancing: not named by A. Its prose states no postings
    (only the file lines, which show movements), so nothing there is false.
- **No change to `docs/design/README.md`, to 0004/0005, or to tracker issues** (out of
  scope). ADR-0004's stale "autobook has none yet" (`0004…:51`) is accepted by the
  brief.

## Deterministic checks (outputs)

### Criterion (8), the anchor check. Run from the patched worktree root, twice

```
$ python3 -I …/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <(git show eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md)
11 fragments, 0 unresolved
exit=0
$ python3 -I …/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <(git show 67232fc:docs/design/proposals/draft/0005-beancount-ledger.md)
11 fragments, 0 unresolved
exit=0
$ grep -n -E "0005[^ ]*:[0-9]{2,}" docs/design/specs/review-file/v1.md   # no line citation
grep exit=1
```

### Criteria (1), (2), (3), (5), as grep outputs

- **(1)** The front matter is `type: spec`, `status: draft`, `version: v1`,
  `stability: unstable`, `tracking-issue: 126`. The DRAFT banner and the RFC 2119
  sentence are at `v1.md:14-16`. The sections are at :18 Motivation, :28 Scope,
  :68 Conventions, :151 Requirements, :786 Versioning and compatibility,
  :797 Conformance, :1142 Open questions.
- **(2)** `docs/design/README.md` has 0 matches for "no specification yet", and links
  `specs/README.md` and `specs/review-file/v1.md` (README:23-24). It keeps "That
  format is specified when the ledger writer is built" (README:29).
  `docs/design/specs/README.md:20` indexes "Review file | v1 | draft". Both are
  unchanged from v5.
- **(3)** R1 is at `v1.md:153`, R2 :391, R3 :471, R4 :637 (only "Specified in the next
  revision (#199)." at :639), R5 :641, R6 :741, and R6's `unverified` placeholder is
  at :743.
- **(5)** The scope row naming #32, #194 and #196 is at `v1.md:61`. A grep for
  "architecture/05" or "chapter 5" finds nothing.
- **(7)** The new fixture text uses only accounts already in v5's synthetic fixtures
  (`Aktiva:Bank:Haushaltskonto`, `Aktiva:Bank:Pfundkonto`, `Aktiva:Bank:Waehrungskonto`,
  `Ausgaben:Lebensmittel`, `Aktiva:Bank:Girokonto`). It has no memo, IBAN, creditor
  ID, counterparty, employer or bank name.

### Criterion (6), docs and gate, through the project runner (`./engine/nox.sh`, `PDCA_WORKTREE` set)

**Unstaged** (what C4-ci sees: the new files are untracked). It is red only on the
accepted harness gap; I did not work around it:

```
nox > python3 docs/tools/lint_docs.py
lint_docs: OK (7 ADR(s) checked)
nox > python3 -I -m unittest discover -s .github/docs-check
Ran 6 tests … OK
nox > python3 -I .github/docs-check/docs_links.py
docs/design/README.md:23: broken link: specs/README.md
docs/design/README.md:24: broken link: specs/review-file/v1.md
docs_links: 159 relative links in 42 Markdown files, 2 broken
nox > Session docs failed.
```

**Staged**, the run the brief asks for. I used my own worktree as the scratch
checkout: the patch was already applied there, I ran `git add -N docs/design/specs`,
and afterwards `git reset -q -- docs/design/specs` restored the index.

```
$ git ls-files docs/design/specs
docs/design/specs/README.md
docs/design/specs/review-file/v1.md
$ python3 -I .github/docs-check/docs_links.py
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
```

`docs_links.py` prints only a summary, so a second script listed the scanned set and
`v1.md`'s own links, with the same staging, on the final text. It uses `docs_links`'
own `find_links`/`target_of` with the same resolution rule:

```
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
scanned .md files: 44 | v1.md in scanned set: True
  v1.md:1304 -> ../../proposals/draft/0005-beancount-ledger.md#1-scope : ok
  v1.md:1305 -> ../../proposals/draft/0005-beancount-ledger.md#43-exit-codes : ok
  v1.md:1306 -> ../../proposals/draft/0005-beancount-ledger.md#44-contracts-between-the-ledger-package-and-the-rest : ok
  v1.md:1307 -> ../../proposals/draft/0005-beancount-ledger.md#7-correlation : ok
  v1.md:1308 -> ../../proposals/draft/0005-beancount-ledger.md#81-queue : ok
  v1.md:1309 -> ../../proposals/draft/0005-beancount-ledger.md#82-match_existing : ok
  v1.md:1310 -> ../../proposals/draft/0005-beancount-ledger.md#103-apply : ok
  v1.md:1311 -> ../../proposals/draft/0005-beancount-ledger.md#11-staging : ok
  v1.md:1312 -> ../../proposals/draft/0005-beancount-ledger.md#12-review-file : ok
  v1.md:1313 -> ../../proposals/draft/0005-beancount-ledger.md#16-build-order : ok
  v1.md:1314 -> ../../proposals/draft/0005-beancount-ledger.md#181-s1-the-cash-side-v1 : ok
  v1.md:1315 -> ../../../../AGENTS.md#review-interface-rules-must : ok
  v1.md:1316 -> ../../../../AGENTS.md#hard-rules-for-anything-touching-a-ledger-must : ok
  v1.md:1317 -> ../../adr/0004-proposal-and-spec-process.md : ok
v1.md relative links checked: 14 broken: 0
```

The only reference definition I added is `[i197]` (`v1.md:1323`), an `https:` link
that the checker skips.

**Full `nox -s gate`** on the final text, staged the same way. It exited 0:

```
nox > * gate: success      nox > * fmt: success      nox > * lint: success
nox > * types: success     nox > * test-3.14: success (1969 passed, 1 skipped, 15 deselected)
nox > * licences-3.14: success (14 distributions, 0 problems)
nox > * typos: success     nox > * docs: success (lint_docs OK; docs_links 176 links / 44 files, 0 broken; adr_index 0 problems)
```

All relative links stay links; none became inline code.

### Commit-readiness, the target's own hooks (`.pre-commit-config.yaml`)

- The target's commit hooks are `forbid-machine-local-files` and gitleaks (staged
  blobs). No touched path matches the forbidden-file pattern.
- Local `gitleaks` 8.21.2 run with `stdin --no-banner --redact --ignore-gitleaks-allow`
  on each of the three files: "no leaks found", exit 0. The hook pins v8.30.1 through
  pre-commit; I did not build that hook environment.
- There is no formatter for Markdown in the target. `typos` (a gate session) exits 0
  on the three files.

### The patch

- `patch.diff` was made with `git diff` over the three paths, with the new files
  intent-to-add. It is 95,965 bytes.
- `git apply --check` passes against a fresh index of **`eb0a431`** and of
  **`67232fc`**. Both produce `v1.md` blob `3534253`, the same as the worktree file,
  plus README `9e388da` and specs/README `a065113`.
- Two untracked scratch files sit in `$PDCA_WORKTREE` and are not part of the patch:
  `.git-gate-run.log` (the gate log) and `.tmp-apply-index` (the temporary index for
  the apply check). The harness reclaims the worktree, and I deleted nothing.

## Refuting my own evidence (forced questions)

There is no test file. The brief makes this a docs-only slice whose deterministic
checks are the docs gate, the greps and the anchor check. These answers are about
those checks.

- **(a) Genuine red: yes.**
  - On `main` `67232fc`, and on `eb0a431` too, `docs/design/README.md` has 1 match for
    "no specification yet", and `git ls-tree -r 67232fc docs/design/specs` is empty.
    So criteria (1) and (2) are red without the patch.
  - The anchor check binds. With one fragment mutated in a copy
    (`#7-correlation` → `#7-correlations`) it prints "11 fragments, 1 unresolved /
    missing: 7-correlations" and exits 1.
  - The criterion-8 grep catches an injected `(0005-beancount-ledger.md:1128)` citation.
  - The docs checker is live: the unstaged run is red on the two README links.
- **(b) Production path: yes.** These are the repo's own checkers
  (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`, the full
  `nox -s gate`) run through the project runner on the real files, plus the
  brief-supplied anchor script against the real 0005 of both bases. No checker was
  copied or stubbed. The per-file link listing imports `docs_links` itself.
- **(c) Fixture includes the fault: yes, for links.**
  - The harness gap would leave `v1.md` out of C4-ci's link scan. The staged run puts
    it in (`v1.md in scanned set: True`, 14 relative links, 0 broken).
  - What no mechanical check can prove is criterion (9), that A–D hold as the brief
    states them. That is reviewer-checked by design, and each point's cases are in
    the table: A → C97, C103–C107; B → C108, C109; C → C18, C19, C110; D → C111,
    C112.
  - The A-reading and C-history confirmations (sign-off items 1–3) are yours.
