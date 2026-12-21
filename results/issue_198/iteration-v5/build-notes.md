# Build notes — #198, review-file spec (review part, child A), iteration 5

## Base and files

The base is the lane worktree at `eb0a431`, which is `67232fc` with #186 folded in. Pins:

- `0005@67232fc:N` / `0005@eb0a431:N` mean
  `docs/design/proposals/draft/0005-beancount-ledger.md:N` at that commit. In the
  passages cited here, #186 shifts the lines by exactly +115.
- `v1.md:N` means the patched `docs/design/specs/review-file/v1.md`.
- `iter4:N` means the same file as iteration 4 shipped it (`iteration-v4/patch.diff`).

`patch.diff` touches the same three files as in iterations 1–4:

| File | Change |
|---|---|
| `docs/design/specs/review-file/v1.md` | new, 1226 lines (1104 in iteration 4) |
| `docs/design/specs/README.md` | new, unchanged since iteration 1 |
| `docs/design/README.md:23-31` | replaces `67232fc:docs/design/README.md:23-28`, unchanged since iteration 1 |

There is no test file, as the brief says. The patch is docs only, so C4-verify reports
UNVERIFIABLE.

**Approach.** I applied iteration 4's `patch.diff` to `eb0a431`, checking it with
`git apply --check` first. I then made targeted edits for the five round-4 sign-off items,
plus the edits they force, listed below. Nothing else is rewritten.

A mechanical line-level diff of `iter4` against the final `v1.md` shows 12 changed
regions, and all of them belong to the five items:

- `v1.md:111-120`, `:155` (item 3);
- `:394-399` (item 1);
- `:557-583` (items 1 and 5);
- `:656-685` (item 2);
- `:874-882` (item 4);
- `:900-930` (item 2);
- `:963-979` (item 3);
- `:1064-1070` (cases);
- `:1108-1109`, `:1156-1173` (open questions).

Every other line is byte-identical to iteration 4.

## The five items: what changed and why

### 1. C5 — the edited-destination rule compares searches, not account names (R3)

**The finding.** Take E2's `e7f8a9`, whose split is Girokonto −100, Tagesgeld +60 and
Bausparkonto +40. Exchanging the accounts of its two legs keeps the set of named accounts.
Iteration 4's test ("moves another of the user's own accounts … or no longer moves one",
`iter4:547-559`) therefore let `a` through, but both exact destination hits disappear.

**The fix.**

- **R3, *A destination typed over*** (`v1.md:562-583`). Each destination search is fixed by
  its account, its currency and its net movement: the postings summed per account and
  currency, as `0005@eb0a431:1775-1781` (`@67232fc:1660-1666`) does. The rule compares the
  set of searches the shown postings give with the set the saved postings give. A
  different set changes the candidates, so `approved` stays `null` and the row is queued
  with the edit kept. The swap is named in the text (`v1.md:574-576`).
- **One sentence on §7's amount-independent transfer screen** (`v1.md:566-568`). That
  screen looks in the leg's account and currency, with the same sign, so equal exact
  searches imply an equal transfer screen. This answers in advance the objection "you only
  compared the exact searches".
- **R2's pointer** (`v1.md:394-396`) now reads "unless an account the user typed over
  changes the row's searches", so it no longer suggests that any typed-over account blocks
  the create.
- **C96** (`v1.md:1064`): the swap, with `approved` `null`, the row queued and both edits
  kept. C90 is its control, the same file without the edit.
- **Open question 21** (`v1.md:1154-1160`) is reworded to this reading.

**Why the comparison works on the file and staging alone.** §12 lets the user change a
posting's account but never its amount or currency (`0005@eb0a431:2614-2617`). So the
searches the review ran follow from the postings the review showed, which staging holds as
`proposed_splits`. The searches of the saved row follow from the saved lines. No ledger
access is needed at `decide`.

**Rejected alternative: compare results (re-run the searches at `decide` and compare the
hits with `shown`).**

- It is not what the sign-off asked for ("compare the searches the edit affects
  (account+currency exact-hit predicates)").
- It makes `decide` depend on the ledger state, which `shown` already pins at review time.
  An edit that changes a search but happens to find the same thing, for example nothing
  before and nothing after, would pass. The approval would then be bound to a `shown`
  keyed by searches that were never run.
- Cost: one more normative paragraph, defining the result comparison per account and
  claims at `decide`, plus a case for "same result, different search". The chosen text
  adds none of these.

### 2. T5 — a saved `u` whose row's offer stops allowing it (R5)

**The finding.** Take a rule-excluded row (`no_create`) with two exact candidates, one of
them judged `u`. A corrected rule returns it to review as an ordinary ambiguous row with
the offer `no_chosen_match`. R5 then made `review-file` write `u` on the covered line
(`iter4:631-634`), but the parser refuses `u` under `no_chosen_match` (`iter4:598`). An
unedited file therefore aborted, and with it every other decision in the file.

**The fix: kept, in force, not shown.** The sign-off offered "stored-but-not-rendered or
expired", and I chose the first.

- **The render rule** (`v1.md:655-662`). `review-file` writes `u` only on a covered line
  where *Syntax* allows `u` under the row's offer, with the row line `?`. Otherwise it
  writes `-`. So no `u` that `review-file` writes can make the parse abort. R1's existing
  "`-` on the proposed match's line" becomes an instance of this rule, and its wording is
  kept.
- **One clarifying sentence** (`v1.md:660-662`): evidence a judgement covers still counts
  as deferring evidence for *Syntax*. Without it, a reader could take "deferring" in
  *Syntax* to mean "after judgements". The new render rule would then hide every
  judgement, including E3's `u` on `d41e90` and `77b3c5`. E3 already pins the intended
  reading.
- **The replacement rule** (`v1.md:662-668`) now applies to a listed row "whose offer
  allows `u` on at least one of its candidate lines". A listed row whose offer allows `u`
  nowhere keeps its judgement, as an omitted row does.
- **New subsection *A judgement the offer no longer shows*** (`v1.md:670-685`):
  - an offer change alone never ends a judgement;
  - the judgement stays in force for §10.3 step 7;
  - it is not shown while the offer allows no `u`;
  - the unedited review is accepted;
  - a later review whose offer allows `u` shows it again.
- **Example, E3's second and third files** (`v1.md:900-930`). Row `6d7e8f` on Girokonto,
  dated 08-20, is rule-excluded, with two −40,00 EUR exact candidates. The user marks `u`
  on one. The rule is then corrected to `Ausgaben:Haushalt`, and the next review shows the
  row as `no_chosen_match` with both lines `-`.
- **Cases** (`v1.md:1067-1070`):
  - C99 records the judgement;
  - C100: what the next `review-file` writes and records;
  - C101: the fresh unedited file is accepted (exit 0) and the judgement is unchanged. This
    is the "fresh unedited review must parse" case the sign-off asked for;
  - C102: `u` typed under `no_chosen_match` → exit 5.
- **Open question 22** (`v1.md:1161-1167`), and **question 11** adjusted
  (`v1.md:1106-1109`).

**Why "kept" and not "expired". The source wins.**

- 0005 invalidates an "unrelated" judgement only when a later statement repeats the line
  with a changed memo (`0005@eb0a431:3083-3087`, `@67232fc:2968-2972`).
- New or changed evidence is simply not covered (`0005@eb0a431:1920-1925`,
  `@67232fc:1805-1810`).
- A corrected rule changes neither the memo nor the evidence, so the user's statement
  "entry E is not line L" is still exactly as true as when it was made.
- The spec already keeps a judgement in force without showing it: R1's proposed-match line
  (C9, `v1.md:343-355`). Choosing "kept" generalises an existing rule rather than adding a
  second lifecycle.
- The judgement never touches matching or creating (R5 *Effect*, `v1.md:640-644`). Keeping
  it hidden therefore cannot double-book. Its only effect is that one already-judged entry
  stays out of one line's closing-balance candidate check.

**Rejected alternative: expire it. The cost is counted.**

- Expiry needs the same render rule anyway: the fresh file must not show `u`, or it would
  still abort.
- It also needs a new invalidation trigger, which 0005 does not have. That is 1–2 more
  normative sentences saying which command nulls `unrelated` and when.
- At `review-file` time, merely writing a review that is never handed back would end a
  judgement on another record.
- At `decide` time, it is the replacement rule without its "offer allows `u`" guard, plus
  an exception for the R1 proposed-match line.
- Behaviourally, it re-defers the closing balance until the row is decided. That is safe,
  since it is reported and never failed, but the user's explicit decision is lost and
  cannot be re-entered under `no_chosen_match`.

I put the alternative in open question 22 so you can flip it.

### 3. Defining "§7 FX confirmation" (*Conventions* item 4)

**The finding.** `full` was given to "a §7 FX confirmation", which the spec never defined.
No case covered a single-currency, non-settlement row that is `full` only because it is an
FX confirmation. A renderer could record `no_chosen_match` there, and the user's `m` on
their own conversion would then abort, leaving only `a`, a duplicate create.

**The fix.**

- **The definition** (`v1.md:112-120`) follows §8.2's own phrase ("a row §7 offers a
  candidate as its match because the candidate moves more than one currency or the FX-leg
  gate holds the row back", `0005@eb0a431:1455-1458`, `@67232fc:1340-1343`). A §7 FX
  confirmation is either of these:
  - a row with a match candidate (kind `m`) that moves more than one currency, however it
    balances (`0005@eb0a431:1214-1224`, `@67232fc:1099-1109`);
  - a row that the FX-leg gate holds back and that resolves against an existing entry, even
    a single-currency one (`0005@eb0a431:1235-1238`, `@67232fc:1120-1123`). The gate is
    applied to the row's proposed postings and to the entry's: this is the
    provisional-match sentence, `0005@eb0a431:1229-1234`, `@67232fc:1114-1119`.

  Such a row that is a no-create row gets a no-create offer from item 3. Every other one is
  `full`.
- **Consequential: R1 table cell** (`v1.md:155`). It said "where the FX-leg gate holds the
  row back → no-create offer". With the definition's broader §8.2 sense of "holds back",
  which includes the gate applied to the entry's postings and so a row that is **not**
  `out_of_scope`, that cell would give the required case `no_create`. It now says "a
  no-create offer where it is a no-create row (R6) … else `full`", the same wording as the
  table's other rows.
- **Example, E5's second file** (`v1.md:963-979`). Row `3a4b5c` is a Girokonto line of
  −80,00 EUR dated 08-24. No rule decides it, and with no destination proposed it shows
  `(none)` (§8.1, `0005@eb0a431:1341-1346`). Its sole candidate is −80,00 EUR Girokonto /
  +68,40 GBP Pfundkonto. This is the sign-off's row, placed next to `2c3d4e`, which has
  the same candidate shape but is `no_create` because it is rule-excluded.
- **Cases** (`v1.md:1065-1066`):
  - C97: offer `full`, kind `m`, `(split)` with both posting lines, no no-create comment;
  - C98: `m` → `matched_entry`, `match_source` `chosen`, `approved`, nothing created.
- **Open question 23** (`v1.md:1168-1173`) records the reading. The provisional-match
  clause makes the gate's verdict on the **entry's** postings an FX confirmation that is
  not `out_of_scope`, so `a` stays offered: `0005@eb0a431:1225-1228`, "The user may
  instead decline it".

**Why E5 and not E1.**

- E1's first file holds an orphaned claim on Girokonto (`4b7a10`). While it stands, §8.2
  pauses matching for the whole source account (`0005@eb0a431:1416-1423`).
- §18.1 *One decision per row* then queues any row of that account that would match,
  "whatever its saved decision" (`0005@eb0a431:3350-3355`).
- C98's `m` would therefore be queued, not recorded. Iteration 4 avoided this for E1's
  third file by using `Aktiva:Bank:Haushaltskonto`, but the sign-off names a Girokonto row.
- E5's Girokonto holds no orphan, and `2c3d4e` there is the exact contrast.
- Cost: 17 lines.

**Window geometry.** `3a4b5c`'s window runs 08-19..08-29. The first file's rows end at
08-11 (`9d0e1f`, 08-06 + 5). `2c3d4e`'s repeated search for its out-of-scope leg covers
07-29..08-08 only. The candidate is hand-booked, so §7's amount-independent screen, which
looks only for entries Autobook created, does not see it.

### 4. E3's `3e4f5a`: a named source account so that `full` holds

**The fix** (`v1.md:874-882`). `3e4f5a` is now a line of `Aktiva:Zweitbroker:Verrechnung`,
"the single-currency settlement account of a second broker". In the earlier review the
settlement screen had queued it (a non-trade line facing settlement evidence is never
selected automatically, `0005@eb0a431:3225-3229`), so its offer was `full` (open question
19: the settlement screen counts among the trade screens). These stay unchanged:

- its file lines (`v1.md:896-897`);
- its offer `evidence_only`;
- C40–C43 (`v1.md:1013-1016`).

The brief's settled point 1 rewording, "rejected with `x` … while it was shown with the
offer `full`, before the FX-leg gate held it back", is kept word for word.

**Rejected alternatives, with their cost.**

- **`d41e90`'s settlement account, `Aktiva:Broker:Verrechnung`.** `d41e90` (07-25) and
  `3e4f5a` (07-28) have overlapping windows (07-23..07-30). Each settlement screen holds
  every entry of the account in the window (`0005@eb0a431:3200-3207`), so each row would
  have to show the other's entry. That adds two candidate lines and three posting lines to
  E3's file, which breaks "file lines unchanged".
- **A multi-currency source.** C40's contrast is "`evidence_only`, not `no_create`". On a
  multi-currency source the confusable offer would be `no_create_multi`, so C40 would have
  to change.

**Geometry.** Neither `d41e90`'s settlement screen nor its one-hop trade evidence, which
counts only staged lines "of that account" (`0005@eb0a431:3208-3211`), reaches an account
of the second broker. `3e4f5a`'s own settlement evidence is its single exact candidate,
which is already on its line (kind `m`, one line per entry).

**For you to confirm at sign-off** (brief, point 1): the history "rejected under `full`,
later FX-held" is possible, since the gate's result can change between reviews.

### 5. R3's "the file is not refused" scoped to the offers that allow `a`

**The fix** (`v1.md:557-560`). The rule now opens: "This rule applies to a row whose review
record holds the offer `full` or `no_chosen_match`, the offers under which `a` creates.
Under every other offer `a` aborts whatever the account column says, typed over or not
(R4, R5, R6; C51, C52)."

I also tightened "The file is not refused" to "This rule refuses no file", followed by
"The checks §7 and §12 make on an account typed over still abort the parse where they
fail" (`v1.md:579-581`). Without that, the sentence would contradict two rules:

- §7: an account typed over that the gate would put out of scope aborts
  (`0005@eb0a431:1185-1188`);
- §12: an account that is not open aborts.

### C4-ci `docs` red (harness gap): accepted at sign-off, not worked around

C4-ci will again be red only on `docs/design/README.md:23-24`, the two links into the
untracked `docs/design/specs/`:

- the harness applies new files untracked (autobook-pdca `src/pdca_harness/worktree.py:280`);
- `docs_links.py` both resolves against and scans only `git ls-files`
  (`eb0a431:.github/docs-check/docs_links.py:291,306`).

Both links stay links. The staged run and the anchor check are below, as the iteration-3
sign-off asked.

## Please decide at sign-off

Still open from iterations 1–4:

1. **E3 `3e4f5a`'s history** (`v1.md:874-882`): rejected under `full`, later FX-held. Its
   source account is now named.
2. **The stored shape for other-currency evidence** (open question 13), with the `(split)`
   compare rule.
3. **`units` for a shown line amount that is not whole cents** (open question 18).
4. **The name `no_create_multi`** (open question 15).
5. **Orphan rules are absent until #199.**
6. **Open question 12**: does `review-file` write `m` again? This goes to #199.
7. **The widened point-1 wording for `full` rows** (C80).
8. **Open question 16**: every `shown` entry is on a line, per occurrence.
9. **Open question 17**: the source wins when the destination search and the settlement
   screen find the same entry.
10. **`no_chosen_match`**: its name, and that it is placed last.
11. **Open question 19's two readings**: the settlement screen counts among the trade
    screens, and a no-create row keeps `m`.
12. **Open question 20**: the first-leg rule.
13. **No-create rows are excluded from R1's catch-all.**

New in iteration 5:

14. **Open question 21, reworded**: "changes the row's candidates" means a change to the
    searches (account, currency, net movement), not to the accounts named (C96).
15. **Open question 22**: a judgement the offer no longer allows is kept, in force and
    not shown, rather than expired. Flip it here if you prefer expiry. The render rule
    stays either way.
16. **Open question 23**: the reading of §7 FX confirmation, including the gate applied to
    the entry's postings. Such a row that is not `out_of_scope` is `full`.
17. **The new synthetic account names**: `Aktiva:Zweitbroker:Verrechnung` and
    `Ausgaben:Haushalt`.

## Amendments to v3 (`v3:<line>` → `v1.md:<line>`)

The v3 column refers to `sources/v1-draft-iteration-v3.md`. Every row from iteration 4's
table is kept, with its line numbers mapped mechanically (difflib over `iter4` and the
final file):

| v3 | v1.md now | What |
|---|---|---|
| 95-96, 101 | 101-127 | Point 1: the offer enumeration. Iteration 4: `full` narrowed and `no_chosen_match` added. **Iteration 5:** §7 FX confirmation defined at `:112-120` |
| 116-117 | 143-149 | Precedence preamble (iteration 2) |
| 120-129 | 151-167 | Point 1: the R1 offer table. Iteration 4: catch-all row `:161`, note `:163-167`. **Iteration 5:** FX-confirmation row `:155` |
| 132 | 169-174 | Point 1: the no-create comment |
| 166-170, 898 | 209-212, (gone) | The `identity.py` link and clause are dropped |
| 178, 185-191 | 220-272 | Point 4: amount rules and the `(split)` form (`:248-266`) |
| (after 241) | 338-341 | Point 2: exactly one `u` |
| 243 / (after 256) | 343 / 357-361 | Point 3 |
| 360, 361 | 507, 508, 513-525 | Points 1 and 4: R3 `offer` and `lines`, and the line amount |
| 504-506 | 614-617 | Point 3: the R5 abort clause is limited to `full` |
| 508-510 | 619-628 | Point 1: `s`/`x` "where the row's offer allows them" |
| 539-540 | 655-660 | Point 3: `review-file` writes `-` on the proposed match's line under `full`. **Iteration 5:** now an instance of the render rule `:655-660` |
| 572-577 | 695-716 | Point 1: the R6 no-create paragraph and the §1 / §18.1 reading |
| 593-594 | 732-734 | Point 1: the R6 observable |
| 610-611 | 749-751 | The parser's tests are owned by #194 |
| 679-682 | 874-882 | Point 1 + E3: backstory only. **Iteration 5:** the source account is named |
| 805-807 | 1079-1082 | Open question 2 no longer rests on `identity.py` |

The iteration-5 additions are answers to the sign-off, not v3 amendments:

| v1.md | Addition | Item |
|---|---|---|
| 112-120 | *Conventions* item 4: §7 FX confirmation defined | 3 |
| 155 | R1 table: FX-confirmation row says "no-create row", else `full` | 3 |
| 394-399 | R2 pointer: "an account the user typed over changes the row's searches" | 1 |
| 557-560 | R3: the rule is scoped to `full` / `no_chosen_match` | 5 |
| 562-583 | R3: searches compared; the transfer-screen sentence; "refuses no file", §7/§12 checks still abort | 1, 5 |
| 655-668 | R5 *Keeping and replacing it*: the render rule, the clarifier and the guarded replacement | 2 |
| 670-685 | R5 *A judgement the offer no longer shows* | 2 |
| 874-882 | E3: `3e4f5a` on `Aktiva:Zweitbroker:Verrechnung` | 4 |
| 900-930 | E3: second and third files (`6d7e8f`) | 2 |
| 963-979 | E5: second file (`3a4b5c`) | 3 |
| 1064-1070 | C96-C102 | 1, 2, 3 |
| 1106-1109 | Open question 11 adjusted | 2 |
| 1154-1173 | Open questions 21 (reworded), 22 and 23 | 1, 2, 3 |

## Case coverage (criterion 4)

| Brief item | Cases |
|---|---|
| Point 1: `x` / `s` on `2c3d4e` | C56 / C57 |
| Point 1: `x` on a Waehrungskonto no-create line | C58 (also C59, C60) |
| Point 2: `a` + two `u` | C67 (also C68) |
| Point 3: rejected automatic match, `?` + `u` | C69 |
| Point 4: GBP entry shown as kind `e`, in `shown.settlement`; `m` aborts | C70, C71 |
| Point 4: recording case | C72 (also C73, C81) |
| Offers and precedence | C12, C40, C49, C61, C62, C77, C87, **C97** |
| The parser ignores the comment and the account column | C51, C52, C60 |
| Candidate ID, kinds `m` / `e` | C63, C94, C95 |
| One line per entry, `m` wins | C10, C82, C89 |
| Amount column; `(split)` | C11, C64, C73, C81, C82, C89, C90, **C97** |
| Read-only fields compared | C5, C66, C81, C90 |
| Description not compared | C65 |
| Unknown candidate ID, real line kept | C4 |
| Indistinguishable candidates: one line, a count, `m` aborts | C16-C19 |
| `baselines` shape | C74, C84, C89 |
| Empty vs none | C22, C23, C75 |
| No float | C76, C86 |
| Rejected FX-held row is `evidence_only` | C40 |
| Rule-excluded row is no-create | C49, C51, C56, C77, C78, **C99** |
| Iteration-4 sign-off items | C88; C89-C90; C91; C92-C93; C94-C95 |
| **Round 4, item 1:** swapped destination legs queue the row, no approval | **C96** (control: C90) |
| **Round 4, item 2:** a judgement whose offer stops allowing `u`; the fresh unedited file parses | **C99, C100, C101, C102** |
| **Round 4, item 3:** single-currency Girokonto row, multi-currency sole candidate → `full`, `m` → `chosen` | **C97, C98** |
| **Round 4, item 4:** `3e4f5a` backstory, lines and C40–C43 unchanged | C40-C43 (unchanged) |
| **Round 4, item 5:** typed-over rule scoped, no-create abort unaffected | C51, C52 (unchanged), C91, C96 |

## Criterion 6: link check, untracked and with the new files staged (final text)

```
== untracked view (harness gap reproduction)
docs/design/README.md:23: broken link: specs/README.md
docs/design/README.md:24: broken link: specs/review-file/v1.md
docs_links: 159 relative links in 42 Markdown files, 2 broken
exit=1
== staged (intent-to-add)
docs/design/specs/README.md
docs/design/specs/review-file/v1.md
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
lint_docs: OK (7 ADR(s) checked)
lint exit=0
```

The staged run scans 44 files, that is 42 + 2, so it covers `v1.md` and the index.

**Red control** (staged, before the last wording edits). I broke one link and one 0005
anchor in `v1.md` with `sed`, then restored both with `sed`. The sha256 was identical
before and after.

```
docs/design/specs/review-file/v1.md:1216: broken link: ../../adr/0004-NOPE.md
docs_links: 176 relative links in 44 Markdown files, 1 broken
links exit=1
11 fragments, 1 unresolved
  missing: 81-queu
anchors exit=1
restored-identical
docs_links: 176 relative links in 44 Markdown files, 0 broken
links exit=0
11 fragments, 0 unresolved
anchors exit=0
```

## Criterion 8: anchor check (0005 with #186 folded, `eb0a431`, final text)

```
python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md docs/design/proposals/draft/0005-beancount-ledger.md
11 fragments, 0 unresolved
anchors exit=0
```

- The grep `0005[^ ]*:[0-9]+` over `v1.md` finds no match (exit 1).
- The criterion-2 greps ("no specification yet", "first specification", "second
  candidate") find no match in `docs/design/README.md`.
- New references use existing link definitions only: `[s7]`, `[s81]`, `[s82]`, `[s103]`,
  `[s12]`, `[s181]`.
- Named passages are cited by name: *One decision per row*, *A user's edit survives*.
- The one quotation added, "The user may instead decline it", is verbatim from §7
  (`0005@eb0a431:1225`).

## Gate and hooks

- **`./engine/nox.sh gate`** (the autobook-pdca runner, `PDCA_WORKTREE` = the lane
  worktree, new files `git add -N`'d), on the final text, exited 0. All 8 sessions passed:
  - gate, fmt, lint, types;
  - test-3.14: 1969 passed, 1 skipped, 15 deselected;
  - licences, typos;
  - docs: 176 links in 44 files, 0 broken; `lint_docs` OK.

  The log is `.nox-gate.log` in the worktree, untracked and not in the patch.
- **`pre-commit run --files`** on the three files, staged: both gitleaks hooks passed, and
  the machine-local-files hook had nothing to check.
- **`patch.diff`**:
  - made with `git diff --cached HEAD` over exactly the three files;
  - `git apply --cached --check` against a fresh index of `HEAD` (`eb0a431`) passed;
  - `git apply -R --check` against the patched tree passed;
  - the `v1.md` hunk (`@@ -0,0 +1,1226 @@`) is byte-identical to the worktree file (sha256
    `31d30fd019ae0168142935ed78a522b49635888b62da2e2a225e1e227cc38337`);
  - the patch's own sha256 is
    `3632ff67dc5b70b1fa2d2893a9cd8cf9b97ae768ede5159256c13632ac26ef6f`.

  Afterwards I reset the index, so the new files are untracked again, as the harness
  applies them.
- **Scratch left untracked in the worktree** (not in `patch.diff`, not git-ignored):
  - `.nox-gate.log`;
  - `.pdca-scratch/` (`v1-iter4.md`, iteration 4's text, extracted for the mechanical diff;
    `check-index`, the throwaway index for the forward-apply check).
- **Prose wrapping.** No prose line outside tables, code blocks and link definitions
  exceeds 80 characters, the same as iteration 4.
- **Criterion (7).** Every new name is synthetic:
  - `Aktiva:Zweitbroker:Verrechnung`, `Ausgaben:Haushalt`;
  - the row IDs `6d7e8f` and `3a4b5c`;
  - the fingerprint prefixes `6e8a0c2d4f17`, `9c1e3a5b7d28` and `4e6a8c0b2d57`;
  - the headers `01JZD5E6F7G8H9J0K1M2N3PQRS`, `01JZD6F7G8H9J0K1M2N3P4QRST` and
    `01JZF7G8H9J0K1M2N3P4QRSTVW` (26 Crockford characters, no I/L/O/U);
  - the memos and narrations reuse `UEBERWEISUNG`, `Mustermarkt`, `Zeta Markt` and
    `Uebertrag Pfund`.

  A script check confirms that every row ID and every fingerprint prefix is unique per
  entry. The only shared prefixes are the pre-existing shared entries (C2, C55, and §8.2's
  `9de441`). There is no IBAN, bank, counterparty or employer.

## Refuting my own checks

- **(a) Genuine red?** Yes, as far as a docs change allows:
  - on the base, `docs/design/specs/` is absent and `docs/design/README.md:23` says "no
    specification yet";
  - with the new files untracked, `docs_links` is red (above);
  - breaking a link or an anchor inside the staged `v1.md` turns both checks red (red
    control above).

  None of this proves the *rules* right. That is for review and sign-off. Each round-4
  item is pinned by a conformance case that #32 and #194 must implement: C96, C97-C98,
  C99-C102, plus C40-C43 / C51-C52 left unchanged. Nothing executes them yet.
- **(b) Production path?** Yes. The runs used the target's real tools: `docs_links.py`,
  `lint_docs.py`, the nox gate and the pre-commit hooks, plus the bundle's anchor script.
  There is no code under test.
- **(c) Fixture includes the fault?** Yes. Each fault is in the examples and cases
  themselves:
  - the swapped legs are C96 on E2's real `e7f8a9` fixture;
  - the offer change is E3's second → third file, with the unedited third file as C101;
  - the single-currency row whose only candidate moves two currencies is E5's `3a4b5c`,
    next to the rule-excluded `2c3d4e`;
  - the typed-over no-create abort is C51/C52;
  - the red control breaks a link inside the staged `v1.md`, the very file the harness gap
    skips.
