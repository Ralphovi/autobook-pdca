# Build notes: #198 review-file-spec-candidates, iteration 8 (Do)

Withheld from the reviewer; for the human at sign-off.

## What this build is

- **Starting text.** The iteration-7 carry-forward says: "Rebuild = the patch as it stands
  plus ONLY these three small spec fixes; every other line stays byte-identical". So this
  build starts from `iteration-v7/patch.diff`.
  - I applied it on `eb0a431` in `$PDCA_WORKTREE`. Its blobs matched what v7 recorded:
    `v1.md` `e69b29f`, `docs/design/README.md` `9e388da`, `docs/design/specs/README.md`
    `a065113`.
  - I did not rebuild from v5. v7's text carries the decisions you accepted at sign-off
    (carry-forward items (1)–(4)), and re-deriving it would reopen them.
- **What changed in this iteration.** Four regions of `v1.md`, and nothing else:
  1. E2's prose on `c5d6e7`, `v1.md:875-879` (was v7 `:875-877`);
  2. C107's outcome, `v1.md:1141`: the optional pointer;
  3. C112's outcome, `v1.md:1146`;
  4. three new cases, C113–C115, `v1.md:1147-1149`.

  Every other byte of the three files is identical to v7. The full delta is under *The
  delta against v7* below.
- **Result blobs.**
  - `docs/design/specs/review-file/v1.md` → `ea595ed`, 1,333 lines (v5 1,226; v7 1,328);
  - `docs/design/README.md` → `9e388da`, unchanged from v5 and v7;
  - `docs/design/specs/README.md` → `a065113`, unchanged from v5 and v7.
- **Test file:** none, as the brief says ("Test file: none"; docs only). C4-verify will
  report UNVERIFIABLE: autobook-pdca `6e6e302:engine/scripts/run-verify.sh:149` classifies
  `docs/*` and `*.md` as non-behavioural, and `:156`/`:159` exit 77.
- **Citation conventions in this file:**
  - `v1.md:N` means `docs/design/specs/review-file/v1.md` line N in the patched tree. The
    blob is the same on `eb0a431` + `patch.diff` and on `67232fc` + `patch.diff`.
  - `v5:N` means line N of `sources/v1-iteration-v5.md`.
  - `0005:N` means `eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md:N`.

## The carry-forward, item by item

### 1. T5 (a): a same-currency candidate held back by its own postings → C113, C114

**The gap.** The reviewer found that nothing pinned the second half of the candidate's
ground. *Conventions* item 5 (`v1.md:119-122`) and R3 *The match §7 offers*
(`v1.md:554-558`) make `fx_offered` `true` on a line whose entry moves more than one
currency **or** whose own postings the FX-leg gate would hold back. Every existing
`fx_confirmation` case (C97, C103–C106) uses an entry that moves two currencies. So a
renderer that sets `fx_offered` only for multi-currency entries passed every case.

**The fix: C113 (what `review-file` writes and records) and C114 (`m` accepted).**
- **Built from C103, as asked.** E1's third file in a second variant whose ledger also holds a
  third hand-written entry in `6a7b8c`'s window. It is dated 2026-07-23, like C103's entry. It
  has exactly two postings in one currency: `Aktiva:Bank:Haushaltskonto -12,00 EUR` and
  `Aktiva:Bank:Waehrungskonto 12,00 EUR`. It balances with no price.
- **The account it moves into.** `Aktiva:Bank:Waehrungskonto` is E1's own multi-currency
  source (E1 at `v1.md:815-817`; its EUR and GBP rows `8c01d2`/`e93f05` at `v1.md:824-831`).
  The case states that its statements admitted to staging carry EUR and GBP, so the gate's
  condition does not depend on reading E1 as one staging.
- **The row's own postings stay as they are.** The case says that the postings proposed
  for the row, to `Ausgaben:Lebensmittel`, are unchanged. That is what makes the
  candidate's ground the row's only one, so the offer is item 5's `fx_confirmation` and
  not item 4's `full`.
- **C113's outcome, each part derived from the spec as it stands:**
  - three lines of kind `m`: all three entries pass the match predicate in
    `Aktiva:Bank:Haushaltskonto`, EUR, at −12,00, in the window (R1, `v1.md:216-219`);
  - the new line shows `-12,00 EUR` and `Aktiva:Bank:Waehrungskonto` in its account column,
    with no posting lines. It has two postings in one currency, so it is not `(split)` (R1,
    `v1.md:240`, `:293-297`). Its `postings` is `null` (R3 member table, `v1.md:535`);
  - the offer is `fx_confirmation`. The entry moves one currency, but the gate would hold its
    own postings back (0005:1128-1136, "a transfer that touches an account whose statements
    carry more than one currency, on either side, is `out_of_scope` in v1"; 0005:1229-1234,
    the gate is applied "to the matched entry's postings"; 0005:1235-1238, "also one that
    moves a single currency (a EUR transfer into a multi-currency account the user booked by
    hand)");
  - `fx_offered` is `true` on that line and `false` on the other two (R3, `v1.md:554-558`).
- **C114:** `m` on the new line, the row line `?`, is accepted as a chosen match, with
  nothing created. This mirrors C105 (`v1.md:1139`), and §7 makes such a match "confirmed
  with `m` as a chosen match" (0005:1237-1238).
- **The candidate ID `6a7b8c.m1b3d5f7a9c26` is my pick.** The brief let Do pick C103's ID,
  and I did the same here. It is unique under the row: its first 12 hex digits differ from
  `2d4f6a8c0e13` and `8b0d2f4a6c35`.
- **No other row in E1 picks the entry up**, so the variant changes only `6a7b8c`. For E1's
  first-file rows on `Aktiva:Bank:Waehrungskonto` (2026-07-20; their windows include
  2026-07-23), I checked each screen:
  - the exact search looks for −115,20 EUR or 100,00 GBP, not +12,00 EUR;
  - `Aktiva:Bank:Waehrungskonto` is not a settlement account;
  - the rows show `(none)`, so they have no destination search;
  - §7's amount-independent transfer screen sees only entries "carrying an `autobook-id`"
    (0005:293), and this one is hand-written.

### 2. T5 (b): saving `m` in C107 → C115

**The gap.** C107 (`v1.md:1141`) pinned only what `review-file` records for the
row's-own-ground case: `full`, with `fx_offered` `false`. A parser that also demands
`fx_offered` `true` under `full` would still pass.

**The fix: C115.** "C107's row, in the file as `review-file` wrote it, saved with `m` on its
candidate line, the row line `?`", which is accepted as a chosen match with nothing created.
The case adds: "The line's `fx_offered` is `false`, which decides nothing under the offer
`full` (R3)". This follows from R3, "Only under the offer `fx_confirmation` does it decide
anything" (`v1.md:559-561`), and from §7's rule that the early match "becomes a chosen match
that needs `m`" where the gate would hold back the row's proposed postings (0005:1229-1234).

### 3. E2: a deciding rule books `c5d6e7` into `Aktiva:Bank:Girokonto` (`v1.md:875-879`)

**The gap (adversary, [impl]).** E2 asserted that `c5d6e7` is a no-create row but never said
what put the transfer's destination there. By the spec's own C107 logic, a destination that
came from the kNN is only queued as a possible FX leg. The row would then be `full`, and C18
would fail. C110 would still exit 5, but under §7's possible-FX-leg rule instead of R6.

**The fix.** One clause, worded like E3's `6d7e8f` (`v1.md:966-968`, "A deciding rule books
it into …, so the FX-leg gate holds the rule's postings back: it is rule-excluded"). It now
reads: "A deciding rule books it into `Aktiva:Bank:Girokonto`, and a transfer that touches a
multi-currency account is `out_of_scope` in v1 ([§7][s7]), so the FX-leg gate holds the
rule's postings back: `c5d6e7` is rule-excluded, a no-create row, with the offer
`no_create_multi` (R6)."
- **The sources.**
  - Only a deciding rule can put a row out of scope through its postings (0005:1198-1200).
  - The transfer touches a multi-currency account, so the gate excludes it (0005:1128-1136).
  - A line of a multi-currency source stays in the review, and `out_of_scope` there "only
    bars a create … `m`, `s` and `x` stay available" (0005:1259-1262).
  - The spec defines "rule-excluded" at `v1.md:84-85` and gives such a line
    `no_create_multi` (R1 table, `v1.md:174`; R6, `v1.md:772-776`).
- **What is unchanged.** The row line already shows `Aktiva:Bank:Girokonto` (`v1.md:917`),
  and the comment, the first-side history (`v1.md:883-888`), C18, C19 and C110 all stand.
  - C110 (`v1.md:1144`) now exits 5 only for R6's reason: a no-create row takes no `a`.
  - C19's condition ("The offer `no_create_multi` allows `m` …, so only R2 can make it
    abort", `v1.md:1069`) now follows from the fixture.
- **The line breaks.** I kept the paragraph's breaks so that `v1.md:880` onward ("entries
  with the same content, …") stays byte-identical to v7 `:878`. That is why `v1.md:879` is
  short.

### 4. C112: the judgement ends on the create (`v1.md:1146`)

**The gap (adversary, [impl]).** C112 only said "an approved create, as in C21". An
implementation that replaces judgements only when the row line is `?`, `s` or `x` passed
C108, C109 and C112 alike.

**The fix.** I added the human's text verbatim, "the judgement no longer covers that entry;
`unrelated` is `null` in both records", and then ", the one the file's header names and the
earlier one that held the judgement".
- **Why the extra half-sentence.** Neither C111 nor C112 names the two records. v6 was sent
  back for a pronoun without a clear antecedent ("such a line"), so I named them, in C108's
  own terms (`v1.md:1142`). Sign-off item 3 is about this.
- **How it follows from R5** (`v1.md:705-717`):
  - `6f2e88` has the offer `full`. Its one judgement line is the settlement-evidence line
    `6f2e88.e40d6b1f8c357`. `u` on the destination-only line aborts (R2, `v1.md:423-425`),
    so that line is not a judgement line.
  - That line is now `-`, so the judgement no longer covers its entry. C111's judgement
    covered only that entry, so nothing on another line is kept.
  - The judgement left covers no entry. So it is `null` in the file's record, and `decide`
    MUST set `null` in every other record (`v1.md:712-716`).
  - The create ends the deferral anyway (§18.1, `v1.md:702-703`).

### 5. Optional: the pointer in C107 (`v1.md:1141`)

I added the pointer. The carry-forward offers it ("Optional: a one-line pointer in C107 to
§7's "`a` with account unchanged aborts" gate"), and it keeps #194 from reading `full` as "`a`
always accepted". It is one sentence at the end of C107's outcome:

> The offer does not lift [§7][s7]'s rule for a possible FX leg: `a` on the row with its
> account unchanged aborts

- **Source.** 0005:1209-1213: "A kNN or LLM proposal … that the gate would exclude is queued
  instead ("possible FX leg") …; `a` on it with the account unchanged aborts the parse (exit
  5)." C107's row is exactly that: "a model proposes `Aktiva:Bank:Waehrungskonto`".
- **It agrees with the existing text.** *Conventions* already says: "A row the gate only
  queues as "possible FX leg" is not a no-create row; [§7][s7] says when `a` is legal on it"
  (`v1.md:90-91`).
- **To drop it:** delete that one sentence. No other line depends on it.

### 6. Not acted on (as the carry-forward says)

- **The docs-gate red** is the known harness gap: two links in `docs/design/README.md` point
  into the untracked `docs/design/specs/`. I did not work around it (outputs below).
- **Your sign-off decisions (1)–(4)** are kept. No line that carries them changed:
  - (1) and (2): *Conventions* items 4–5 (`v1.md:108-138`) and OQ 23 (`v1.md:1257-1279`);
  - (3): E2's history (`v1.md:883-888`) and R5's `u` clearing (`v1.md:699-703`);
  - (4): the iteration-5 carry-forward and the prior-art check.
- **`deferred-findings.json`**: untouched. Those findings are for the human at handover.

## For the human at sign-off (confirm or decide)

1. **C113's fixture.** It rests on `Aktiva:Bank:Waehrungskonto` being multi-currency in
   E1's staging. The case says so outright ("whose statements admitted to staging carry EUR
   and GBP"), so it holds even if the three E1 files are read as separate stagings. Please
   confirm that wording is acceptable.
2. **The optional C107 pointer is in** (item 5). Drop the sentence if you would rather keep
   C107 to what `review-file` records. That is a one-sentence deletion at `v1.md:1141`.
3. **C112 says more than the quoted text** (item 4): it adds "the one the file's header
   names and the earlier one that held the judgement". The quoted text is kept verbatim.
4. **Criterion (6) for `v1.md`** is a §6 NEEDS-HUMAN item unless C4-ci ran with the files
   tracked (brief). The tracked runs below show:
   - 0 broken links on both bases, with `v1.md` in the scanned set;
   - a seeded broken link in `v1.md` turns the same check red;
   - the full `nox -s gate` passes on the tracked tree (`9234c14`).

## Region map: v5 → v1.md, each with the settled point it serves

This was regenerated with `diff sources/v1-iteration-v5.md v1.md`, and every hunk is listed.
- **Rows that are v7's.** Rows 1–15 and 24–28 are v7's text, unchanged. Rows 17–22 are v7's
  text too, with line numbers moved by the E2 edit (+2). Rows 24–28 also moved: by +5, the
  E2 edit plus the three new cases.
- **Rows that changed this iteration.** Row 16 (E2) and row 23 (C107, C112, C113–C115) are
  in **bold**.

A forced edit names its A–D point and the v5 sentence that point made false.

| # | v5 → v1.md | Point | What and why |
|---|---|---|---|
| 1 | v5:108-121 → v1.md:108-139 | A (offer) | Conventions *Offer*: item 4 `full` loses the candidate-ground §7 FX confirmation. New item 5, `fx_confirmation`, comes after `full` and before `no_chosen_match`. It holds the §7 FX confirmation definition, split into the candidate's ground and the row's own ground (the latter accepted at sign-off, decision (2)). `no_chosen_match` is renumbered 5 → 6. |
| 2 | v5:155 → v1.md:173 | A forced | R1 table row "A §7 FX confirmation". v5:155 "else `full` (C97)" is false under A: C97 is now `fx_confirmation`. |
| 3 | v5:207 → v1.md:225-226 | A forced | v5:206-207 "Whether `m` may be marked on a line of kind `m` is decided by the row's offer" is false under A: under `fx_confirmation` the line's record (`fx_offered`) decides too. |
| 4 | v5:298 → v1.md:317-319 | A forced | v5:296-298 lists where `m` is offered. Under A, `m` is also offered under `fx_confirmation`, on `fx_offered` lines only. |
| 5 | after v5:307 → v1.md:329-331 | A | The new abort bullet: `m` on a line whose `fx_offered` is `false` under `fx_confirmation`. |
| 6 | v5:382-383 → v1.md:406-408 | A forced | v5:382-383 "`a` creates over all where the offer is `full` or `no_chosen_match`". Under A, `fx_confirmation` offers `a` too. |
| 7 | v5:394 → v1.md:419-420 | A forced | v5:393-394 "`a`, where the offer is `full` or `no_chosen_match`, creates over it". Same reason as row 6. |
| 8 | after v5:472 → v1.md:499 | A | The JSON record example shows `"fx_offered": false`. |
| 9 | v5:507-508 → v1.md:534-535 | A | Member table: `offer` lists `fx_confirmation`, and `lines` lists `fx_offered`. |
| 10 | after v5:526 → v1.md:554-563 | A (record) | New paragraph, **The match §7 offers**, which defines `fx_offered`. |
| 11 | v5:558 → v1.md:595-596 | A forced | v5:557-560 "the offer `full` or `no_chosen_match`, the offers under which `a` creates" is false under A. |
| 12 | v5:648-649 → v1.md:686-688 | B forced | v5:648-649 "holding the entries of the lines marked `u`" is false under B: kept coverage is recorded too. |
| 13 | v5:660 → v1.md:699-703 | D, plus D forced | D's sentence (C111). Forced: v5:659-660 "no `u` that `review-file` writes makes the parse abort" is false under D's case, so it now reads "makes the unedited file abort". |
| 14 | v5:662-664 → v1.md:705-717 | B | B's rule with the defined term **judgement lines**, the storage trigger and the nulling of every other record (v7's fix of the v6 carry-forward). |
| 15 | v5:682 → v1.md:735-736 | B | v5:681-682 becomes the special case of B: "the replacement (above) has no line to act on". |
| **16** | **v5:821 → v1.md:875-879** | **C** | E2: `c5d6e7` is `out_of_scope` in v1, a no-create row with the offer `no_create_multi`. **This iteration adds the clause "A deciding rule books it into `Aktiva:Bank:Girokonto`", so the gate holds the rule's postings back and `c5d6e7` is rule-excluded** (carry-forward, E2; item 3 above). |
| 17 | v5:825 → v1.md:883-888 | C | E2: the first-side entry's history (accepted at sign-off, decision (3)). |
| 18 | after v5:852 → v1.md:916 | C | E2 file: `#   transfer touches a multi-currency account: no create`, directly above `c5d6e7`'s row line. |
| 19 | v5:968-969 → v1.md:1032-1034 | A forced (named in the brief) | E5's `3a4b5c` candidate gains its balancing, `68,40 GBP @@ 80,00 EUR`. Its file lines are unchanged. |
| 20 | v5:971 → v1.md:1036-1037 | A forced | v5:970-971 "and its offer is `full`" is false under A. It is now `fx_confirmation`, on the candidate's ground alone. |
| 21 | v5:1002-1003 → v1.md:1068-1069 | C | C18 also asserts offer `no_create_multi` and the comment. C19 keeps exit 5 for R2's reason. |
| 22 | v5:1065 → v1.md:1131 | A | C97: offer `fx_confirmation`, with `fx_offered` `true` on its one line. |
| **23** | **after v5:1070 → v1.md:1137-1149** | **A, B, C, D** | New cases C103–C115. C103–C112 are v7's. **Changed this iteration:** **C107** (`v1.md:1141`) gains the optional pointer to §7's possible-FX-leg rule (A, row's own ground; carry-forward "Optional"); **C112** (`v1.md:1146`) gains "the judgement no longer covers that entry; `unrelated` is `null` in both records, …" (D's positive control, B's rule; carry-forward C112); **C113–C115** (`v1.md:1147-1149`) are new (A; carry-forward T5 (a) and (b)). |
| 24 | v5:1108-1109 → v1.md:1187-1189 | B forced | OQ 11. v5:1108-1109 is v5's whole-judgement rule, false under B. |
| 25 | v5:1125 → v1.md:1205-1206 | A forced | OQ 14: the order of the offers, which is false without `fx_confirmation`. |
| 26 | v5:1146-1147 → v1.md:1227-1231 | A forced | OQ 19. v5:1145-1146 "`full` where [§8.2] and [§12] allow `m`" is false under A. |
| 27 | v5:1167-1173 → v1.md:1251-1279 | D forced, B, A | OQ 22 (`v1.md:1251-1256`): D forced ("…the unedited file abort") plus B's one sentence. OQ 23 (`v1.md:1257-1279`): A's rewrite, with both readings and v1's per-candidate decision. |
| 28 | after v5:1225 → v1.md:1332 | A | The `[i197]` link definition for OQ 23's #197. |

### The cases by point (all of them)

- **A:** C97, C103–C107, and **C113–C115** (new). C107 now also points to §7's `a`
  rule.
- **B:** C108, C109; C112's new outcome also pins B on a create.
- **C:** C18, C19, C110. E2's new clause makes all three follow from the fixture.
- **D:** C111, C112.

## The delta against v7 (all of it)

```
$ diff <(v1.md from iteration-v7/patch.diff on eb0a431) <(this build's v1.md)
875,877c875,879   E2: + "A deciding rule books it into `Aktiva:Bank:Girokonto`, and"
                  … "so the FX-leg gate holds the rule's postings back: `c5d6e7` is
                  rule-excluded, a no-create row, with the offer `no_create_multi` (R6)."
1139c1141         C107: + ". The offer does not lift [§7][s7]'s rule for a possible FX leg:
                  `a` on the row with its account unchanged aborts"
1144c1146,1149    C112: + "; the judgement no longer covers that entry; `unrelated` is `null`
                  in both records, the one the file's header names and the earlier one that
                  held the judgement"; then the new rows C113, C114, C115
```

`docs/design/README.md` (`9e388da`) and `docs/design/specs/README.md` (`a065113`) are
byte-identical to v7 and v5.

## Deterministic checks (outputs)

### Criterion (8): the anchor check, run against both bases, plus the line-citation grep

I ran these from the patched worktree root, with the brief's script path. Each base's 0005
was written to a scratch file with `git show <base>:docs/design/proposals/draft/0005-beancount-ledger.md`.

```
$ python3 -I …/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md .pdca-0005-eb0a431.md
11 fragments, 0 unresolved
exit=0
$ python3 -I …/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md .pdca-0005-67232fc.md
11 fragments, 0 unresolved
exit=0
$ grep -n -E "0005[^ ]*:[0-9]{2,}" docs/design/specs/review-file/v1.md
grep exit=1        # no 0005 line citation
```

I ran it again in the standalone `main` scratch, against that tree's own 0005 (blob `9176c76`,
equal to `67232fc:…0005-beancount-ledger.md`):

```
11 fragments, 0 unresolved
anchors exit=0
```

This iteration adds no link and no fragment. The new text uses the existing `[§7][s7]`
reference only.

### Criteria (1), (2), (3), (4), (5), (7)

- **(1)** The front matter at `v1.md:3-7` is `type: spec`, `status: draft`, `version: v1`,
  `stability: unstable`, `tracking-issue: 126`. The DRAFT banner and the RFC 2119 sentence
  are at `v1.md:14-16`. The sections are:
  - `:18` Motivation, `:28` Scope, `:68` Conventions, `:151` Requirements;
  - `:790` Versioning and compatibility, `:801` Conformance, `:1151` Open questions.
- **(2)** `docs/design/README.md` is unchanged from v5 and v7:
  - "no specification yet" has 0 matches, against 1 on both `67232fc` and `eb0a431`;
  - it links `specs/README.md` (`:23`) and names "the first one … the [review-file
    specification](specs/review-file/v1.md)" (`:23-24`);
  - it keeps "That format is specified when the ledger writer is built" (`:29`);
  - `docs/design/specs/README.md:20` indexes "Review file | v1 | draft".
- **(3)** R1 is at `v1.md:153`, R2 at `:391`, R3 at `:471`, R4 at `:637`, R5 at `:641` and R6
  at `:745`. R4 holds only "Specified in the next revision (#199)." (`:639`), and R6's
  `unverified` placeholder is at `:747`. None of these changed.
- **(4)** The case table (`v1.md:1051-1149`) has 97 rows, each with exactly 4 cells (checked
  with awk), and each maps to an R-number. The new rows are C113–C115, the next free numbers
  after v7's C112.
- **(5)** The scope row naming #32, #194 and #196 is at `v1.md:61`, unchanged.
- **(7)** The new text uses only the synthetic names already in the spec
  (`Aktiva:Bank:Haushaltskonto`, `Aktiva:Bank:Waehrungskonto`, `Aktiva:Bank:Girokonto`,
  `Ausgaben:Lebensmittel`). I ran a privacy grep over every line this iteration changed: an
  IBAN pattern, bank names, `GmbH`, creditor and employer words. It found nothing (exit 1).

### Criterion (6) and the gate, through the project runner (`./engine/nox.sh`, `PDCA_WORKTREE` set)

**Untracked new files** (what C4-ci builds). This is red only on the accepted harness gap,
and I did not work around it:

```
nox > python3 docs/tools/lint_docs.py
lint_docs: OK (7 ADR(s) checked)
nox > python3 -I -m unittest discover -s .github/docs-check
Ran 6 tests in 1.516s
OK
nox > python3 -I .github/docs-check/docs_links.py
docs/design/README.md:23: broken link: specs/README.md
docs/design/README.md:24: broken link: specs/review-file/v1.md
docs_links: 159 relative links in 42 Markdown files, 2 broken
nox > Session docs failed.
exit=1
```

**Staged, the run the brief asks for.** I used my worktree as the scratch checkout, with the
patch applied, then ran `git add -N docs/design/specs` and `./engine/nox.sh docs`:

```
$ git ls-files docs/design/specs
docs/design/specs/README.md
docs/design/specs/review-file/v1.md
nox > python3 docs/tools/lint_docs.py
lint_docs: OK (7 ADR(s) checked)
nox > python3 -I -m unittest discover -s .github/docs-check
Ran 6 tests in 1.525s
OK
nox > python3 -I .github/docs-check/docs_links.py
docs_links: 176 relative links in 44 Markdown files, 0 broken
nox > python3 -I .github/docs-check/adr_index.py
adr_index: 7 ADRs, 0 problems
nox > Session docs was successful in a second.
exit=0
```

`docs_links.py` prints only a summary. With the same staging, I listed the scanned set and
`v1.md`'s own links with a scratch script (`.pdca-list-links.py`). It imports `docs_links` and
uses its own `git`, `find_links` and `target_of` and its resolution rule:

```
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
scanned .md files: 44 | v1.md in scanned set: True
  v1.md:1313 -> ../../proposals/draft/0005-beancount-ledger.md#1-scope : ok
  v1.md:1314 -> ../../proposals/draft/0005-beancount-ledger.md#43-exit-codes : ok
  v1.md:1315 -> ../../proposals/draft/0005-beancount-ledger.md#44-contracts-between-the-ledger-package-and-the-rest : ok
  v1.md:1316 -> ../../proposals/draft/0005-beancount-ledger.md#7-correlation : ok
  v1.md:1317 -> ../../proposals/draft/0005-beancount-ledger.md#81-queue : ok
  v1.md:1318 -> ../../proposals/draft/0005-beancount-ledger.md#82-match_existing : ok
  v1.md:1319 -> ../../proposals/draft/0005-beancount-ledger.md#103-apply : ok
  v1.md:1320 -> ../../proposals/draft/0005-beancount-ledger.md#11-staging : ok
  v1.md:1321 -> ../../proposals/draft/0005-beancount-ledger.md#12-review-file : ok
  v1.md:1322 -> ../../proposals/draft/0005-beancount-ledger.md#16-build-order : ok
  v1.md:1323 -> ../../proposals/draft/0005-beancount-ledger.md#181-s1-the-cash-side-v1 : ok
  v1.md:1324 -> ../../../../AGENTS.md#review-interface-rules-must : ok
  v1.md:1325 -> ../../../../AGENTS.md#hard-rules-for-anything-touching-a-ledger-must : ok
  v1.md:1326 -> ../../adr/0004-proposal-and-spec-process.md : ok
docs/design/specs/review-file/v1.md: relative links checked: 14 broken: 0
docs/design/specs/README.md: relative links checked: 3 broken: 0
docs/design/README.md: relative links checked: 24 broken: 0
```

**Full `nox -s gate`, files tracked.** The three paths were staged with `git add`; the worktree
index tree is `9234c14`, which equals `eb0a431` + `patch.diff`. The full log is in
`.pdca-gate-run.log`.

```
nox > * gate: success
nox > * fmt: success                  (70 files already formatted)
nox > * lint: success                 (All checks passed!)
nox > * types: success                (no issues found in 69 source files)
nox > * test-3.14: success            (1969 passed, 1 skipped, 15 deselected)
nox > * licences-3.14: success
nox > * typos: success
nox > * docs: success                 (docs_links 176 links / 44 files, 0 broken; adr_index 7 ADRs, 0 problems)
gate exit=0
```

**`main` + patch, files tracked.** This is a standalone scratch repo at
`$PDCA_WORKTREE/.pdca-scratch-main`, made with `git archive 67232fc | tar -x`, then `git init`,
`git apply patch.diff` and `git add -A`. It has 161 tracked files, 44 of them `.md`, including
`v1.md` and `specs/README.md`. Its tree is `97bdc0d`, which equals the tree from
`git apply --cached` of `patch.diff` on `67232fc`. I ran each session with
`PDCA_WORKTREE=<scratch> ./engine/nox.sh <session>`, with no `GIT_DIR`, `GIT_WORK_TREE` or
`GIT_INDEX_FILE` in the environment:

```
docs_links: 176 relative links in 44 Markdown files, 0 broken
adr_index: 7 ADRs, 0 problems
nox > Session docs was successful in a second.
docs exit=0
nox > Session typos was successful.
typos exit=0
```

- **Why the full gate on `main` + patch was not run.** Between the bases, only 0005,
  `mining.py`, `rule_pattern.py` and two tests differ (`git diff --stat 67232fc eb0a431`).
  None of the patched paths differ, and neither do `AGENTS.md` and `docs/design/adr`.
  fmt, lint, types, test and licences read only code, and the patch touches none of it.
- **What does depend on the base** is the docs session, typos and the 0005 fragments. All
  three ran on `main` + patch and are green.

All relative links stay links; none became inline code.

### Commit-readiness: the target's own hooks (`.pre-commit-config.yaml`)

With the three files staged, `pre-commit run --files` (pre-commit 4.7.0, gitleaks at the
pinned rev `83d9cd6`, v8.30.1):

```
forbid machine-local files (Claude local settings, credentials)...(no files to check)Skipped
Detect hardcoded secrets..............................................................Passed
Detect hardcoded secrets (staged blobs, git attributes ignored).......................Passed
pre-commit exit=0
```

- `git diff --cached --check` is clean (no whitespace errors).
- There are no CR characters, and `v1.md` ends with a newline.
- `typos` on the three files exits 0. A seeded `teh` in a probe file makes it exit 2, so the
  checker is live.
- The target has no Markdown formatter.

### The patch

- `patch.diff` (98,299 bytes) is `git diff --cached` over the three paths, and `cmp` confirms
  it equals the staged diff.
- On a fresh temporary index of each base, `git apply --cached --check` and then
  `git apply --cached` both pass:
  - **`eb0a431`** gives tree `9234c14`;
  - **`67232fc`** gives tree `97bdc0d`.

  Both give `v1.md` blob `ea595ed`.

## Refuting my own evidence (forced questions)

There is no test file. The brief makes this a docs-only slice whose deterministic checks are
the docs gate, the greps and the anchor check. The answers below are about those checks.

- **(a) Genuine red? Yes.**
  - **The base is red.** On `67232fc` and on `eb0a431`, `docs/design/README.md` has 1 match for
    "no specification yet", and `docs/design/specs/` does not exist.
  - **The link check binds on `v1.md`'s own links.** In the staged worktree I seeded one
    broken target (`[s7]` → `0005-beancount-ledgerX.md`):
    - the check printed `docs/design/specs/review-file/v1.md:1316: broken link: …` and
      "1 broken", exit 1;
    - I restored the file from a byte copy (`cmp` equal), and it went back to 0 broken, exit 0.
  - **The anchor check binds.** With `#7-correlation` → `#7-correlations` in a copy, it
    prints "11 fragments, 1 unresolved / missing: 7-correlations", exit 1.
  - **The criterion-8 grep binds.** It matches an injected `(0005-beancount-ledger.md:1128)`.
  - **The untracked run is red** on the two README links, so the checker is live.
  - **This iteration's four fixes, as textual probes.** The count is 0 in v7's `v1.md` and 1
    in this one for each of:
    - "rule's postings back: `c5d6e7` is rule-excluded";
    - "The offer does not lift [§7][s7]'s rule for a possible FX leg";
    - "`unrelated` is `null` in both records";
    - `| C113 | R1 |`, `| C114 | R1 |` and `| C115 | R1 |`;
    - "the entry moves one currency, but the FX-leg gate would hold its own postings back";
    - "which decides nothing under the offer `full`".

    These probes show only that the text changed. Whether the new text is right is
    reviewer-checked (T5 and criterion 9). My evidence for that is the derivation in items
    1–5 above.
- **(b) Production path? Yes.** Everything ran against the real files:
  - the repo's own checkers (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`,
    `adr_index.py` and their unit tests), through the project runner;
  - the full `nox -s gate`;
  - the target's own pre-commit hooks;
  - the brief's anchor script, against the real 0005 of both bases.

  No checker was copied or stubbed. The per-file link listing imports `docs_links` itself.
- **(c) Fixture includes the fault? Yes.**
  - Because of the harness gap, the C4-ci link scan leaves `v1.md` out. The tracked runs put
    it in on both bases (`v1.md in scanned set: True`; 44 `.md` files tracked in the `main`
    scratch).
  - The seeded-fault run shows that `v1.md`'s own links really are checked there.
  - No mechanical check can prove criterion (9) or T5, that the cases pin the behaviour. They
    are reviewer-checked by design. Each fix has its case: T5 (a) → C113/C114, T5 (b) → C115,
    E2 → C18/C19/C110 now following from the fixture, C112 → B on a create.

## Scratch files left in `$PDCA_WORKTREE`

All of these are untracked. The harness reclaims them (its `reset --hard` + `clean -ffdxq`
before the gate read), and I deleted nothing:

- `.pdca-gate-run.log`, the full gate log;
- `.pdca-0005-eb0a431.md` and `.pdca-0005-67232fc.md`, each base's 0005 for the anchor check;
- `.pdca-v1-v7.md`, v7's `v1.md` for the delta;
- `.pdca-v1.md.bak`, the byte copy used to restore `v1.md` after the seeded-link probe;
- `.pdca-probe-v1.md`, the anchor-mutation copy;
- `.pdca-typos-probe.md`, the typos probe;
- `.pdca-list-links.py`, the link-listing script;
- `.pdca-apply-index-eb0a431`, `.pdca-apply-index-67232fc` and `.pdca-apply-index-v7`, the
  temporary indexes for the apply checks;
- `.pdca-scratch-main/`, the standalone repo of `67232fc` + patch.

No side effects outside the worktree:
- the worktree's `HEAD` is still `eb0a431`;
- `git -C ../autobook config --get core.worktree` prints nothing (exit 1);
- the primary checkout shows only the `uv.lock` that was already untracked.

I leave the worktree with the patch applied and the new files unstaged, as the harness's
plain `git apply` would.
