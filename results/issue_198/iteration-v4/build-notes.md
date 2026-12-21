# Build notes — #198, review-file spec (review part, child A), iteration 4

## Base and files

Base: the lane worktree at `eb0a431` (`67232fc` with #186 folded). Pins:

- `0005:N` means `eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md:N`;
- `v1.md:N` means the patched `docs/design/specs/review-file/v1.md`.

`patch.diff` touches the same three files as before:

| File | Change |
|---|---|
| `docs/design/specs/review-file/v1.md` | new, 1104 lines (967 in iteration 3) |
| `docs/design/specs/README.md` | new, unchanged since iteration 1 |
| `docs/design/README.md:23-31` | replaces `67232fc:docs/design/README.md:23-28`, unchanged since iteration 1 |

There is no test file, as the brief says. The patch is docs only, so C4-verify reports
UNVERIFIABLE.

**Approach.** I applied iteration 3's `patch.diff` to `eb0a431`, checking it with
`git apply --check` first. I then made targeted edits for the sign-off's six items and the
consequential edits they need, listed below. Nothing else is rewritten. `v1.md:1-107` is
byte-identical to iteration 3, and the first edit is at `:108`.

## Carry-forward: what changed and why

### 1. Chosen-match eligibility (R1)

**The finding.** Iteration 3 accepted `m` on any kind-`m` line. 0005 allows `m` only
under four row classes:

- §12 (`0005:2625-2630`);
- §8.2, "An `m` under a row that is not orphaned aborts the parse — except …"
  (`0005:1454-1464`).

So an ordinary single-currency row queued as an ambiguous match ("Ambiguous or absent →
queue. Never guess", `0005:1366`) took `m` under v1 but must exit 5 under 0005.

**The fix.** The parser judges against the offer in the review record and never against
the file (kept from v3). So the record must say whether the row is in one of the four
classes. I added one offer value, `no_chosen_match`:

- **Conventions** (`v1.md:108-113`): `full` now covers only the rows where §8.2/§12 allow
  `m`. `no_chosen_match` covers every other row and offers what `full` offers, except
  `m`.
- **R1 `m`** (`v1.md:282-298`): states the eligibility and adds the abort bullet (C88).
- **R1 kind note** (`v1.md:197-198`): the kind describes the entry, and the offer decides
  `m`. Evidence-only rows already had kind-`m` lines on which `m` aborts, so this note
  makes explicit what was implicit.
- **R1 table** (`v1.md:152`): the catch-all row now has the offer `no_chosen_match`.
- **R3**: `offer` member (`v1.md:497`); Shape sentence (`v1.md:441-445`).
- **Consequential edits**:
  - R2 (`v1.md:373-375`, `:384-386`): `a` creates under `full` or `no_chosen_match`;
  - R5 (`v1.md:597-598`): a `no_chosen_match` row carries no `u`;
  - R5 (`v1.md:613-614`): such a row, rejected earlier, is decided under R4;
  - C84 (`v1.md:953`): its offer `full` becomes `no_chosen_match`.
- **Example and cases**: E1's third file (`v1.md:745-756`, row `6a7b8c` on
  `Aktiva:Bank:Haushaltskonto`); C87 (recording) and C88 (the required `m` → exit 5 case)
  at `v1.md:956-957`.
- **Open questions** 14 (`v1.md:1018-1022`) and 19 (`v1.md:1038-1044`).

**Rejected alternatives, with their cost.**

- **(a) Encode eligibility in the kind letter**: write `e` for every candidate on a row
  that may not take `m`, and leave the offers alone. The diff is no smaller, and the
  meaning gets worse:
  - The kept-from-v3 definition "`m` for an entry that can be the row's match: it passes
    the row's match predicate" (`v1.md:189-192`) would mean two things. On evidence-only
    rows the exact candidates stay kind `m` while `m` aborts (`3e4f5a.m0f5c8b3e6a27`, C41,
    C43).
  - R5's "`u` … on the lines of its exact candidates (kind `m`)" (`v1.md:587-588`) relies
    on the letter meaning "passes the predicate" and would need a second definition.
  - It touches 5 normative places: the Identity bullet, R2 `:391-393` and `:416-418`, the
    R5 syntax bullet, and R6 `:679-681`. Every later reader would also need the row class
    to read the letter.
- **(b) A new member, such as `"chosen_match": true`**: this changes the
  `reviews.baselines` shape. The sign-off said not to change the shape (for the
  trade-match item), and settled point 1 chose an offer value over a member (open question
  15).
- **Chosen: an offer value**, the mechanism settled point 1 used for `no_create_multi`.
  The shape keeps its five members, and `offer` gains one value.

**Folded in: the adversary's lower-severity note** (iteration 3: "exclude, from the
catch-all, no-create rows that have no decision to offer"). The catch-all row now names
"not a no-create row" (`v1.md:152`), and the note under the table says why (`v1.md:156-158`).
§1 shows a no-create row only for a match candidate or for deferring evidence
(`0005:136-140`). The cost is one clause, and it removes a conflict with *Conventions*
(`v1.md:86-87`).

**Readings recorded in open question 19**, for you to confirm:

- **The settlement screen counts among the "trade screens".** §18.1's screen list ends
  "These screens decide only whether a row may be created or matched" (`0005:3360`). So
  every row with settlement evidence is `full`.
- **No-create rows keep `m`.** §1 shows them "whenever it has a match candidate, for `m`"
  (`0005:137-138`; §7 `0005:1204-1206`). This holds even for a line held back only until
  its phase's build step, which §8.2's list (`0005:1455-1458`) does not name.

### 2. One entry hit by two destination legs (R1/R2)

**The finding.** Take a split row of −100 with legs of +60 and +40 into two of the user's
accounts. An entry funded from elsewhere is found by both destination searches. Either
amount and either destination comment satisfied v1.

**The fix.**

- **R1 *One line per entry*** (`v1.md:176-180`) and **R1 *Fields*** (`v1.md:215-216`):
  the searched account is the first of those legs in the row's postings.
- **R2 *Destination-only candidates*** (`v1.md:381-388`): the comment names every
  destination account whose search found the entry, and the approved set holds it under
  each of them.
- **R2 *An entry two destination searches find*** (new, `v1.md:395-409`):
  - the amount column shows the first leg's account and currency (lowest posting number);
  - the comment names all the accounts;
  - `shown.exact` records the entry under each account;
  - the read-only compare binds the line to the amount shown.
- **R2 settlement overlap** (`v1.md:422-424`) is generalised to "each destination
  account", to stay consistent.
- **E2 row `e7f8a9`** (`v1.md:782-792` prose, `:811-819` lines): Girokonto −100,00,
  split +60,00 to Tagesgeld and +40,00 to Bausparkonto. The hand-booked entry is Bargeld
  −100,00, Tagesgeld +60,00, Bausparkonto +40,00.
- **Cases** (`v1.md:958-959`):
  - C89 is the recording case: one kind-`e` line showing `60,00 EUR`, with the entry in
    `shown.exact` under both accounts and Girokonto's list empty;
  - C90 is the parser round trip: `a` is accepted, and `40,00 EUR` typed into the amount
    column exits 5.
- **Open question** 20 (`v1.md:1045-1047`).

**Evidence.**

- §4.4 `existing` holds candidates "for a transfer, each destination leg" (`0005:293`).
- §10.3 sums split postings per account and currency and searches each (`0005:1775-1781`).
- §18.1 binds baselines "per searched account (source and, for a transfer, each
  destination leg)" (`0005:3307`).

**Why the first leg in posting order.**

- Posting numbers are unique, so the rule needs no tie-break.
- The user sees the order on the row's own posting lines (`e7f8a9.1` before `e7f8a9.2`).
- "The larger movement" needs a second rule for equal legs. "Account-name order" is a
  rule the user cannot see in the file.

**E2 geometry.** `e7f8a9` is dated 09-10, with a window of 09-05..09-15. That is 21 days
after `c5d6e7` (08-20). Its entry moves only Bargeld, Tagesgeld and Bausparkonto. So no
other E2 row's screens reach it, and its screens reach no other row's entries:

- the exact search of Girokonto for −100 finds nothing;
- the transfer screen finds nothing, because the hand entry has no `autobook-id`.

### 3. Destination typed over, then `a` (R3)

**The finding** (security review). R3 recorded an approval over `shown` although the
typed-over destination had never been searched. 0005 says the opposite:

- §18.1 *One decision per row*: "A destination the user typed over that changes the row's
  candidates queues it … the approval is not carried forward" (`0005:3355-3358`);
- §7 *A user's edit survives* (`0005:1160-1164`).

**The fix.**

- **R3 *A destination typed over*** (new, `v1.md:547-559`): `approved` stays `null`, and
  the row stays queued with the edit kept. The next review is proposed with that
  destination. The file is not refused, and its other decisions are recorded.
- **R2 pointer** (`v1.md:385-386`).
- **C91** (`v1.md:960`): the reviewer's input, E2 `6f2e88` typed over from Girokonto to
  Tagesgeld. C21 is its control.
- **Open question** 21 (`v1.md:1048-1051`).

**"Changes the row's candidates" made decidable.** The rule applies when the set of the
user's own accounts the saved row moves differs from the destination accounts the review
searched (the accounts in `shown.exact`). An edit between two accounts that are not the
user's own changes no candidate and is recorded as usual. The ordinary classifier
correction (Ausgaben:A to Ausgaben:B) must keep working.

**What I left out.** I did not add the reviewer's extra ledger entry (+200,00 to Tagesgeld)
to E2:

- C91's outcome does not depend on it;
- E2's rule "every entry a row's screens find is shown under that row" (`v1.md:707-710`)
  would then need an exception for an entry that no review searched.

### 4. Hidden occurrence (C85 extended)

**The fix.**

- **R3 *Every shown entry is on a line*** (`v1.md:520-530`) now works per pair and count.
  Each (identity, fingerprint) pair in each list of `shown` must be on exactly one line,
  with a `count` no smaller than the list's. Counts are compared per list and never summed
  across lists. `decide` aborts on `a`/`m` when the record breaks this.
- **Cases** (`v1.md:961-962`):
  - C92 is the reviewer's input: C84's row, the screen claims count 2, the line holds 1,
    `a` → exit 5;
  - C93 is the positive control: count reduced to 1 → accepted.
- **Open question** 16 (`v1.md:1025-1030`).

**Why "no smaller than" and not "equal".** Every screen sees either all occurrences of a
pair or none:

- the date is in the fingerprint, so every occurrence is in a window or none is;
- the occurrences share the identity, so they share their claim state.

So `review-file` always writes equal counts. The guard only needs to block the direction
that hides an occurrence. "Equal" would also be correct; I chose the minimal check that
closes the gap.

### 5. Duplicate candidate ID

**The fix.**

- **C94** (`v1.md:963`): E3 with a second copy of `77b3c5.mc8d21a6f40e9`, one marked `u`
  and one `-` → exit 5.
- **C95** (`v1.md:964`): E1's posting line `8c01d2.m5e0b77c4a912.1` twice → exit 5.
- **One sentence in R1 *Identity*** (`v1.md:184-186`): candidate and posting-line IDs are
  parsed like every ID ([§12], *Parse by ID, never by position*). The two cases therefore
  map to R1.

The sentence refers to §12 and does not restate its rule (`0005:2640-2643`), which keeps
to the brief's binding decision "references, and never restates".

### 6. Proposed automatic trade match not in the record

**The fix.** The `reviews.baselines` shape is unchanged, as the sign-off said.

- **One sentence at R1's automatic-trade-match rule** (`v1.md:323-327`): the record does
  not yet say which line was the proposed match, and the create clears `matched_entry`. So
  what `a`, with or without that `u`, means on a re-read (`decide`, then `apply --from`) is
  R4's (#199). This parallels R1's "R4 says what the same `m` seen again does" (`v1.md:314-315`).
- **A *Left open* entry** (`v1.md:1072-1083`) states the gap and hands both halves to #199:
  - the record must say which line was the proposed match;
  - the revision must say what a changed answer means on a re-read.

**Sources.**

- "switching to the create clears the proposed `matched_entry`" (`0005:3250-3251`);
- "On a row whose proposal is an automatic trade match, `a` confirms that match"
  (`0005:3270-3276`).

### 7. C4-ci `docs` red (harness gap): accepted at sign-off, not worked around

C4-ci will again be red only on `docs/design/README.md:23-24`, the two links into the
untracked `docs/design/specs/`:

- the harness applies new files untracked (autobook-pdca `src/pdca_harness/worktree.py:280`);
- `docs_links.py` reads only `git ls-files` (`eb0a431:.github/docs-check/docs_links.py:291,306`).

Both links stay links. The staged run and the anchor check are below, as the sign-off
asked.

### Not addressed

- The items in `deferred-findings.json` are held for the human by the driver, and none is
  build work. They are:
  - prior art;
  - the bundle/tracker evidence items;
  - the UX question "a file `review-file` wrote aborts after the most natural edit".
- The security review's Low "the payee is not shown" observation: that review asked for no
  action in this patch.

## Please decide at sign-off

Still open from iterations 1–3:

1. **E3 `3e4f5a`'s history** (`v1.md:829-833`): rejected under `full`, and only later held
   back by the FX-leg gate.
2. **The stored shape for other-currency evidence** (open question 13), with the
   `(split)` compare rule.
3. **`units` for a shown line amount that is not whole cents** (open question 18).
4. **The name `no_create_multi`** (open question 15).
5. **Orphan rules are absent until #199.**
6. **Open question 12**: does `review-file` write `m` again? This goes to #199.
7. **The widened point-1 wording for `full` rows** (C80).
8. **Open question 16**: every `shown` entry is on a line, now per occurrence.
9. **Open question 17**: the source wins when the destination search and the settlement
   screen find the same entry.

New in this iteration:

10. **`no_chosen_match`** (item 1). It adds one value to the brief's *Kept from v3* "offer
    values and their precedence", and puts it last. Is that acceptable, and is the name
    right?
11. **The two readings in open question 19**: the settlement screen counts among the
    trade screens, and a no-create row keeps `m` even where its reason is not FX.
12. **Open question 20**: the first-leg rule for an entry two destination searches find.
13. **Open question 21**: the decidable reading of "changes the row's candidates".
14. **The folded-in adversary note**: no-create rows are excluded from R1's catch-all.

## Amendments to v3 (`v3:<line>` → `v1.md:<line>`)

The v3 column refers to `sources/v1-draft-iteration-v3.md`. Every row from iteration 3's
table is kept, with its new line numbers:

| v3 | v1.md now | What |
|---|---|---|
| 95-96, 101 | 101-118 | Point 1: the offer enumeration. **Iteration 4:** `full` narrowed and `no_chosen_match` added at `:108-113` |
| 116-117 | 134-140 | Precedence preamble (iteration 2) |
| 120-129 | 142-158 | Point 1: the R1 offer table. Iteration 3: last row `:152`. **Iteration 4:** its offer `no_chosen_match`, no-create rows excluded, note `:154-158` |
| 132 | 160-165 | Point 1: the no-create comment |
| 166-170, 898 | 200-203, (gone) | The `identity.py` link and clause are dropped |
| 178, 185-191 | 211-263 | Point 4: amount rules and the `(split)` form (`:239-257`) |
| (after 241) | 329-332 | Point 2: exactly one `u` |
| 243 / (after 256) | 334 / 348-352 | Point 3 |
| 360, 361 | 497, 498, 503-515 | Points 1 and 4: R3 `offer` and `lines`, and the line amount. **Iteration 4:** `offer` lists `no_chosen_match` |
| 504-506 | 590-593 | Point 3: the R5 abort clause is limited to `full` |
| 508-510 | 595-604 | Point 1: `s`/`x` "where the row's offer allows them". **Iteration 4:** `:597-598` |
| 539-540 | 631-634 | Point 3: `review-file` writes `-` only under `full` |
| 572-577 | 650-671 | Point 1: the R6 no-create paragraph and the §1 / §18.1 reading |
| 593-594 | 687-689 | Point 1: the R6 observable |
| 610-611 | 704-706 | The parser's tests are owned by #194 |
| 679-682 | 829-833 | Point 1 + E3: backstory only |
| 805-807 | 973-976 | Open question 2 no longer rests on `identity.py` |

New in iteration 4. These are additions answering the sign-off, not v3 amendments:

| v1.md | Addition | Item |
|---|---|---|
| 108-113 | *Conventions*: `full` narrowed, `no_chosen_match` | 1 |
| 152, 154-158 | R1 table: catch-all offer; no-create rows excluded | 1 (+ adversary) |
| 176-180 | R1 *One line per entry*: the first destination leg | 2 |
| 184-186 | R1 *Identity*: §12's parse by ID applies to candidate and posting lines | 5 |
| 197-198 | R1: the kind describes the entry, and the offer decides `m` | 1 |
| 215-216 | R1 *Fields*: the searched account per *One line per entry* | 2 |
| 282-298 | R1 `m`: eligibility and the `no_chosen_match` abort | 1 |
| 323-327 | R1 automatic trade match: pointer to R4 / #199 | 6 |
| 373-375, 381-388 | R2: `a` under `no_chosen_match`; comment and approved set per destination account; typed-over pointer | 1, 2, 3 |
| 395-409 | R2 *An entry two destination searches find* | 2 |
| 422-424 | R2 settlement overlap: each destination account | 2 |
| 441-445 | R3 Shape: `no_chosen_match` | 1 |
| 520-530 | R3 *Every shown entry is on a line*: per-occurrence counts | 4 |
| 547-559 | R3 *A destination typed over* | 3 |
| 597-598, 613-614 | R5: `no_chosen_match` | 1 |
| 745-756 | E1, third file (`6a7b8c`) | 1 |
| 773, 782-792, 811-819 | E2: `c5d6e7` becomes the fourth row; `e7f8a9` added | 2 |
| 953 | C84: offer `no_chosen_match` | 1 |
| 956-964 | C87-C95 | 1-5 |
| 1018-1030 | Open questions 14 and 16 updated | 1, 4 |
| 1038-1051 | Open questions 19-21 | 1, 2, 3 |
| 1072-1083 | *Left open*: the proposed automatic trade match is not in the record | 6 |

## Case coverage (criterion 4)

| Brief item | Cases |
|---|---|
| Point 1: `x` / `s` on `2c3d4e` | C56 / C57 |
| Point 1: `x` on a Waehrungskonto no-create line | C58 (also C59, C60) |
| Point 2: `a` + two `u` | C67 (also C68) |
| Point 3: rejected automatic match, `?` + `u` | C69 |
| Point 4: GBP entry shown as kind `e`, in `shown.settlement`; `m` aborts | C70, C71 |
| Point 4: recording case | C72 (also C73, C81) |
| Offers and precedence | C12, C40, C49, C61, C62, C77, **C87** |
| The parser ignores the comment and the account column | C51, C52, C60 |
| Candidate ID, kinds `m` / `e` | C63, **C94, C95** |
| One line per entry, `m` wins | C10, C82, **C89** |
| Amount column; `(split)` | C11, C64, C73, C81, C82, **C89, C90** |
| Read-only fields compared | C5, C66, C81, **C90** |
| Description not compared | C65 |
| Unknown candidate ID, real line kept | C4 |
| Indistinguishable candidates: one line, a count, `m` aborts | C16-C19 |
| `baselines` shape | C74, C84, **C89** |
| Empty vs none | C22, C23, C75 |
| No float | C76, C86 |
| Rejected FX-held row is `evidence_only` | C40 |
| Rule-excluded row is no-create | C49, C51, C56, C77, C78 |
| **Sign-off item 1:** `m` on an ordinary ambiguous row → exit 5 | **C88** (C87 records its offer) |
| **Sign-off item 2:** two destination legs, recording + round trip | **C89, C90** |
| **Sign-off item 3:** destination typed over, then `a` | **C91** (control C21) |
| **Sign-off item 4:** hidden occurrence + positive control | **C92, C93** |
| **Sign-off item 5:** duplicate candidate ID / posting line | **C94, C95** |

## Criterion 6: link check, untracked and with the new files staged (lane worktree, final text)

```
== untracked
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

**Red control.** I broke one link and one 0005 anchor in the staged `v1.md` with `sed`,
then reverted both with `sed`. The file's sha256 is identical before and after.

```
docs/design/specs/review-file/v1.md:1094: broken link: ../../adr/0004-NOPE.md
docs_links: 176 relative links in 44 Markdown files, 1 broken
exit=1
11 fragments, 1 unresolved
  missing: 81-queu
exit=1
restored-identical
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
11 fragments, 0 unresolved
exit=0
```

The red control ran before the last one-line edit (the R2 pointer, `v1.md:385-386`). The
final runs above and below are on the final text. Afterwards I reset the index
(`git reset -- docs/design/specs`), so the new files are untracked again.

## Criterion 8: anchor check (0005 with #186 folded, `eb0a431`, final text)

```
python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md docs/design/proposals/draft/0005-beancount-ledger.md
11 fragments, 0 unresolved
anchors exit=0
```

The grep `0005[^ ]*:[0-9]+` over `v1.md` finds no match (exit 1). The grep for "no
specification yet", "first specification" and "second candidate" in
`docs/design/README.md` finds no match either.

New references use existing link definitions only (`[s1]`, `[s44]`, `[s7]`, `[s82]`,
`[s103]`, `[s12]`, `[s181]`). Named passages are cited by name, never by line:

- *One decision per row*;
- *A user's edit survives*;
- *Parse by ID, never by position*.

## Gate and hooks

- **`./engine/nox.sh gate`** (the autobook-pdca runner, run on the final tree with
  `PDCA_WORKTREE` set to the lane worktree and the new files `git add -N`'d) exited 0 and
  ran 8 sessions, all successful:
  - gate, fmt, lint, types;
  - test-3.14: 1969 passed, 1 skipped, 15 deselected;
  - licences, typos;
  - docs: 176 links in 44 files, 0 broken.

  The log is `.nox-gate.log` in the worktree. It is untracked and not in the patch.
- **Scratch files left untracked in the worktree.** None of them is in `patch.diff`, and
  none is git-ignored:
  - `.nox-gate.log`;
  - `.nox-docs.log`;
  - `.pdca-check-index`, the throwaway index for the forward-apply check below.
- **`pre-commit run --files`** on the three files: both gitleaks hooks passed, and the
  machine-local-files hook had nothing to check.
- **`patch.diff`**:
  - `git apply -R --check` against the patched tree passed;
  - `git apply --cached --check` against a fresh index of `HEAD` (`eb0a431`) passed;
  - the `v1.md` hunk is byte-identical to the worktree file;
  - sha256 `9686c9de58be72e39ddf41eb5a5d849a92bbd38229d9bdad5521413b0aa038d8`.
- **Criterion (7).** Every new name is synthetic:
  - `Aktiva:Bank:Haushaltskonto`, `Aktiva:Bank:Bausparkonto`, `Aktiva:Bank:Tagesgeld`,
    `Aktiva:Bargeld`;
  - `SPARPLAN`, `Einzahlung Sparen`, `MUSTERMARKT`, `Zeta Markt`;
  - the row IDs `6a7b8c` and `e7f8a9`;
  - the fingerprint prefixes `2d4f6a8c0e13`, `8b0d2f4a6c35` and `1f3a5c7e9b02`;
  - the header `01JZB3C4D5E6F7G8H9J0K1MNPQ`.

  Every row ID and fingerprint prefix is unique in the file. There is no IBAN, bank,
  counterparty or employer.

## Refuting my own checks

- **(a) Genuine red?** Yes, as far as a docs change allows:
  - on the base, `docs/design/specs/` is absent and "no specification yet" is present;
  - with the new files untracked, `docs_links` is red;
  - breaking a link or an anchor inside the new `v1.md` turns both checks red (above).

  None of this proves the *rules* are right; that is for review and sign-off. Each
  sign-off item is pinned by a conformance case that #32 and #194 must implement: C88,
  C89-C90, C91, C92-C93 and C94-C95. Nothing executes them yet.
- **(b) Production path?** Yes. The runs used the target's real `docs_links.py`,
  `lint_docs.py`, nox gate and pre-commit hooks, plus the bundle's anchor script. There is
  no code under test.
- **(c) Fixture includes the fault?** Yes. Each fault sits in the examples and cases
  themselves:
  - the ambiguous ordinary row is E1's third file;
  - the two-leg entry is E2's `e7f8a9`;
  - the typed-over destination is C91 on E2's `6f2e88`;
  - the hidden occurrence is C92's count mismatch;
  - the copied lines are C94 and C95;
  - the red control breaks a link inside the staged `v1.md`, the file the harness gap
    would skip.
