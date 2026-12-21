# Build notes — #198, review-file spec (review part, child A), iteration 2

Base: the lane worktree at `eb0a431` (`67232fc` + #186 folded). Source pins are
`67232fc:path:line`; `v1.md:N` is the patched `docs/design/specs/review-file/v1.md`.
`patch.diff` touches three files, as before:

- `docs/design/specs/review-file/v1.md` (new, 891 lines)
- `docs/design/specs/README.md` (new, unchanged from iteration 1)
- `docs/design/README.md:23-31` (replaces `67232fc:docs/design/README.md:23-28`; unchanged from iteration 1)

There is no test file, as the brief says: this is docs only, so C4-verify reports UNVERIFIABLE.

Approach: I applied iteration 1's `patch.diff` and made targeted edits for the three
implementation findings in the carry-forward. I did not rewrite anything else.

## Carry-forward: what changed and why

### 1. C5: the R1 offer table disagreed with R6 on the overlap

The finding: a rule-excluded (or FX-held) row with deferring settlement evidence matched
two R1 table rows. One said `no_create` (`v1.md:143`); the other said `full` (iteration
1's `:140`). The preamble only gave `evidence_only` and `orphan` precedence. *Conventions*
already ordered the no-create offers before `full`, but the table did not say so.

The fix removes the cause instead of guarding a symptom:
- **Preamble** (`v1.md:129-135`, replaces `v3:116-117`): a row's offer is always the first
  that applies in *Conventions*. A no-create row gets a no-create offer even where a
  case whose column says `full` shows it, and the overlap is named as the example.
- **Table cells** `v1.md:140` and `v1.md:145`: these were `full` and now read "`full`; a
  no-create offer where it is a no-create row (R6)". The table can no longer be read as
  `full` for that row.
- **R6** `v1.md:544-545`: "whichever case of R1 shows it (deferring settlement evidence
  included)".
- **Overlap example:** E5 gains row `9d0e1f` (`v1.md:696-701` prose, `:714-716` lines).
  It is a rule-excluded row on the single-currency settlement account
  `Aktiva:Broker:Verrechnung`, shown only for a fee entry (settlement evidence, kind `e`).
  This is the reviewer's scenario: 0005 §7 shows such a row for "any evidence that defers
  an assertion (… settlement evidence at any amount …) … create always barred"
  (`67232fc:…/0005-beancount-ledger.md:1086-1094`; on the folded tree `:1204-1208`).
- **Cases:**
  - C77 (`v1.md:783`): the stored offer is `no_create`, not `full`, and the entry is in
    `shown.settlement`.
  - C78 (`:784`): `a` exits 5.
  - C79 (`:785`): the legal evidence-only `u` on the evidence line is accepted and
    recorded under `unrelated`, with nothing created.

  These are the three the reviewer asked for.

### 2. `s`/`x` together with `u` on a `full` row was undetermined

Iteration 1 used the brief's wording, "`?`, or `s`/`x` where R6 allows them". R6 only
grants `s`/`x` on no-create rows, so a `full` row was left undetermined.

- **Fix** (`v1.md:486-493`, replaces `v3:508-510`): `s`/`x` are allowed "where the row's
  offer allows them":
  - both under `full` and `no_create_multi`;
  - `x` only under `evidence_only`, per R5 *Evidence-only rows*, which already said this;
  - neither under `no_create`.
- The fix also says R1 bars `s`/`x` + `u` only on the proposed match's line of an
  automatic trade match. That matches C8 and 0005 §18.1 ("`s` and `x` keep their
  meanings … and do not end it", `67232fc:…/0005:3257`).
- **Case C80** (`v1.md:786`): E2 row `6f2e88` (offer `full`) with `x`, and again with `s`,
  plus `u` on its settlement-evidence line `6f2e88.e40d6b1f8c357` → accepted both times.
- Open question 11 (`v1.md:823-826`) now mentions this.

This goes slightly past the brief's literal point-1 wording, "`?`, or `s`/`x` where R6
allows them". The brief's wording was aimed at no-create rows. Read literally, it
contradicted §18.1 for `full` rows, and the brief says the source wins. The no-create
half of the sentence is unchanged in substance.

### 3. `(split)` in the amount column had no defined line form

- **Fix** (`v1.md:215-233`, in R1 *Settlement evidence in another currency*):
  - `(split)` stands in the amount column **in place of the amount and its currency**,
    and the line has no currency.
  - The account column is `(split)` too. This already followed from R1's split rule,
    since the postings are in more than one currency.
  - An inline example line (`v1.md:222-227`): row `7a8b9c` on the multi-currency
    settlement account `Aktiva:Broker:Devisenkonto`, an entry moving it −50,00 GBP /
    +63,00 USD.
- **One compare rule** (`v1.md:229-233`): `(split)` in the amount column is the value of
  the stored `null` amount and currency. The parser aborts on anything else there, and
  on `(split)` where the record holds an amount. The movements are compared on the
  posting lines.
- **Cases:**
  - C73 (`v1.md:779`) now points at the example;
  - new case C81 (`:787`): a typed-over amount in place of `(split)` → exit 5.
- Open question 13 (`v1.md:835-840`) now mentions the amount-column form.
- I named the account `Devisenkonto` so it does not collide with E5's `Verrechnung`,
  which is single-currency.

### 4. C4-ci red (`nox -s docs`) is environmental, and I did not work around it

- **The failure.** The iteration-1 log (`iteration-v1/gate-logs/C4-ci.log:125-127`) shows
  exactly two broken links: `docs/design/README.md:23-24` → `specs/README.md` and
  `specs/review-file/v1.md`. Both are new files.
- **The cause.** The harness still rebuilds the gate tree with a plain `git apply`
  (autobook-pdca `src/pdca_harness/worktree.py:280`, HEAD `6e6e302`). So the new files
  stay untracked, and `docs_links.py` resolves links only against `git ls-files`
  (`.github/docs-check/docs_links.py:291,306`).
- **I reproduced it on this tree** (below, "untracked"): the same two links, exit 1.
- **The red will recur in this iteration's C4-ci.** The patch cannot fix it without either
  dropping the links criterion (2) requires, or turning them into inline code, which
  criterion (6) forbids. Per the brief, the human fixes the harness or overrides this at
  sign-off.
- **NEEDS-HUMAN:** C4-ci `docs` is red only on the two links into the untracked
  `docs/design/specs/`. Re-run the gate with the new files tracked (`git add -N
  docs/design/specs` after the apply), or override at sign-off. My run with the files
  staged is green (below).

### Not addressed here (deferred to the human by the driver)

`deferred-findings.json` holds the human-judgement items. These are not build work, and I
did not act on them:
- T5 prior-art;
- the #186 fold provenance for the anchor check;
- the security review's "the record does not hold which line was the proposed automatic
  match" design gap. It changes the *Kept from v3* `baselines` shape, which Plan binds.

## Please decide at sign-off (carried from iteration 1, still open)

1. **E3 `3e4f5a`'s new history** (`v1.md:663-670`): rejected under the offer `full`, and
   only later FX-held. Is that possible?
2. **Stored shape for other-currency evidence** (`v1.md:425-432`, open question 13), as
   settled point 4 derives it. It is now also tied to the `(split)` compare rule (item 3
   above).
3. **`units` for a shown line amount** that is not whole cents (`v1.md:430-432`). This is
   my addition beyond point 4. Strike it if you disagree.
4. **Offer name** `no_create_multi` (open question 15).
5. **Orphan rules are absent until #199.** v3's *Orphaned rows* paragraph (`v3:138-145`)
   is now a pointer to R4 (`v1.md:155-156`). #199 must take it from v3.
6. **v3 question 16** (does `review-file` write `m` again?) is kept as open question 12
   (`v1.md:827-832`), for #199.
7. **New in this iteration:** item 2's widening of the brief's point-1 wording for
   `full` rows. Confirm that this is the reading you want.

## Amendments to v3 (`v3:<line>` → `v1.md:<line>`)

Planned by the brief:

| v3 | v1.md | What |
|---|---|---|
| 95-96, 101 | 101-113 | Point 1: the offer enumeration gains `no_create_multi`; `orphan` points to R4; the parser never derives the offer from the file |
| (after 91) | 98-100 | Point 1: defines multi-currency / single-currency source account |
| 116-117 | 129-135 | **Iteration 2:** the precedence preamble covers the no-create offers (C5 finding) |
| 120-129 | 137-146 | Point 1: R1 offer table, no-create rows split; **iteration 2:** the `full` cells at `:140`, `:145` |
| 132 | 149 | Point 1: comment line required for both no-create offers |
| 360 | 419 | Point 1: R3 `offer` member |
| 508-510 | 486-493 | Point 1, **reworded in iteration 2**: "`s` or `x` where the row's offer allows them" |
| 572-577 | 543-559 | Point 1: R6 no-create paragraph, and the one-sentence §1 / §18.1 reading. Evidence: `67232fc:…/0005:137-139`, `:3257`. **Iteration 2:** "whichever case of R1 shows it" |
| 593-594 | 576-578 | Point 1: R6 observable (the `unverified` half removed) |
| 178, 185-191 | 187, 194-239 | Point 4: amount rules for other-currency settlement evidence. **Iteration 2:** `(split)` form, example and compare rule at `:215-233`. Evidence: `67232fc:…/0005:3085-3095` |
| 361 | 420, 425-432 | Point 4: R3 line amount |
| 679-682 | 663-670 | Point 1 + E3: backstory only; the file lines and C40-C43 are unchanged |
| 610-611 | 594-595 | The parser's tests are owned by #194 |
| 24-25 | 24-26 | Motivation names #194 as the parser |
| 166-170, 898 | 176-179, (gone) | The `identity.py` link and clause are dropped (`67232fc:AGENTS.md:15-19`) |
| 805-807 | 796-799 | Open question 2 no longer rests on `identity.py` |

Required by settled points 2, 3 and 9:

| v3 | v1.md | What |
|---|---|---|
| (after 241) | 291-294 | Point 2: exactly one `u` |
| 243 | 296 | Point 3: "with the offer `full`" |
| (after 256) | 310-314 | Point 3: under `evidence_only` the formerly proposed line is ordinary |
| 504-506 | 482-484 | Point 3: the R5 abort clause is limited to `full` |
| 539-540 | 521-523 | Point 3: "`review-file` always writes `-`" is limited to `full` |
| 54-55 | 57-61 | Point 9: owners #32 / #194 / #196; no link to architecture ch. 5; the writer part goes to #129 |

Required by the split (R4, R6 `unverified`, E4 → #199): R4 placeholder `v1.md:466-468`;
R6 `unverified` placeholder `v1.md:537`; Scope note `v1.md:41-42`; E4, C13, C14, C24-C34,
C44-C48 and the R4 open questions removed. Details are as in iteration 1's notes.

## Case coverage (criterion 4)

| Brief item | Cases |
|---|---|
| Point 1: `x` / `s` on `2c3d4e`; `x` on a Waehrungskonto no-create line | C56 / C57; C58 (also C59, C60) |
| Point 2: `a` + two `u` | C67 (also C68) |
| Point 3: rejected auto match, `?` + `u` | C69 |
| Point 4: GBP entry shown as kind `e`, in `shown.settlement`; `m` aborts | C70, C71 |
| Point 4: recording case | C72 (also C73, C81) |
| Offers and precedence; the parser ignores the comment and the account column | C12, C40, C49, C61, C62, **C77**; C51, C52, C60 |
| Candidate ID, kinds `m` / `e` | C63 |
| One line per entry, `m` wins | C10 |
| Amount column; `(split)` | C11, C64, **C73, C81** |
| Read-only fields compared; description not compared | C5, C66, **C81**; C65 |
| Unknown candidate ID, real line kept | C4 |
| Indistinguishable candidates: one line, a count, `m` aborts | C16-C19 |
| `baselines` shape; empty vs none; no float | C74; C22, C23, C75; C76 |
| Rejected FX-held row is `evidence_only` | C40 |
| Rule-excluded row is no-create | C49, C51, C56, **C77, C78** |
| **Carry-forward:** overlap offer / `a` / `u` | **C77 / C78 / C79** |
| **Carry-forward:** `x`/`s` + `u` on a `full` row | **C80** |

## Criterion 6: link check with the new files staged (in the lane worktree)

```
== untracked (as the gate worktree sees it)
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

Red control: I broke one link and one 0005 anchor inside the staged `v1.md`, then restored
the file from a copy.

```
docs/design/specs/review-file/v1.md:885: broken link: ../../adr/0004-NOPE.md
docs_links: 176 relative links in 44 Markdown files, 1 broken
exit=1
11 fragments, 1 unresolved
  missing: 81-queu
exit=1
(restored) docs_links: 176 relative links in 44 Markdown files, 0 broken
```

The two `git ls-files` lines and the red control show that `v1.md` itself is scanned.
Afterwards I reset the index (`git reset -- docs/design/specs`), so the worktree is as the
harness left it, plus the file edits.

## Criterion 8: anchor check (0005 with #186 folded)

```
python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md docs/design/proposals/draft/0005-beancount-ledger.md
11 fragments, 0 unresolved
exit=0
```

The grep `0005[^ ]*:[0-9]+` over `v1.md` finds no match (exit 1). This iteration added no
new 0005 link.

## Gate and hooks

- **`./engine/nox.sh gate`** (autobook-pdca runner, `PDCA_WORKTREE` = the lane worktree,
  new files `git add -N`'d): exit 0. All sessions succeeded:
  - gate, fmt, lint, types;
  - test-3.14: 1969 passed, 1 skipped, 15 deselected;
  - licences, typos, docs: `docs_links` reported 176 links in 44 files, 0 broken.

  The new words (`Devisenkonto`, `Umtausch Pfund Dollar`, …) pass typos. The log is
  `.nox-gate.log` in the worktree, untracked and not in the patch.
- **`pre-commit run --files`** on the three files: both gitleaks hooks passed; the
  machine-local-files hook had nothing to check.
- **Criterion (7):** every new name is synthetic (`7a8b9c`, `9d0e1f`, `Devisenkonto`,
  `MUSTER ENTGELT`, `UEBERTRAG PFUND`, `Entgelt`). There is no IBAN, real bank, real
  counterparty or employer.

## Refuting my own checks

- **(a) Genuine red?** Yes, as far as a docs change allows:
  - On the base, `docs/design/specs/` is absent and the "no specification yet" grep hits.
  - With the files untracked, `docs_links` goes red (above).
  - Breaking a link or an anchor inside the new `v1.md` turns both checks red.

  None of this proves the *rules* are right. That is for review and sign-off. The three
  carry-forward findings are each pinned by a new conformance case (C77-C81). Those cases
  are text for #32 / #194 to implement; nothing executes them yet.
- **(b) Production path?** Yes. The runs used the target's real `docs_links.py`,
  `lint_docs.py`, nox gate and pre-commit hooks, plus the bundle's anchor script. There is
  no code under test.
- **(c) Fixture includes the fault?** Yes. The red control breaks a link inside the new,
  staged `v1.md`, which is the file the harness gap would skip. The overlap fault from the
  C5 finding is now in E5 itself (`9d0e1f`), not curated out.

## Housekeeping

I accidentally created an empty directory `results/issue_198/.tmp` (a stray `mkdir -p`).
It holds nothing; the harness can reclaim it. `.nox-gate.log` in the worktree is untracked
and not in the patch.
