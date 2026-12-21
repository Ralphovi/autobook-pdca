# Build notes: #198 review-file-spec-candidates, iteration 7 (Do)

Withheld from the reviewer; for the human at sign-off.

## What this build is

- **Starting text.** This build starts from `iteration-v6/patch.diff`, the previous
  attempt the carry-forward names. That patch is v5 plus *Settled at re-plan* A–D
  plus their forced edits, built from this same brief.
  - I applied it on `eb0a431` in `$PDCA_WORKTREE`. Its blobs matched what v6
    recorded: `v1.md` `3534253`, `docs/design/README.md` `9e388da`,
    `docs/design/specs/README.md` `a065113`.
  - `diff sources/v1-iteration-v5.md v1.md` reproduced v6's region map hunk for
    hunk.
  - **Why I did not rebuild A–D from v5.** The carry-forward rejects one part of v6
    only: R5's storage trigger and the nulling it leaves unsaid. The adversary tried
    to break B, C, D and A's fixtures and reported "Could not refute" for each.
    Re-deriving A–D would re-open text the reviews accepted. This build changes
    exactly the rejected part, so it is not the rejected approach re-submitted
    unchanged.
- **What changed in this iteration.** Two regions, both under point B:
  - R5 *Keeping and replacing it*, `v1.md:705-717` (was v6 `v1.md:705-713`);
  - C108's outcome, `v1.md:1140`.

  Every other byte of the three files is identical to v6. The full delta against v6
  is under *The delta against v6* below.
- **Result blobs.**
  - `docs/design/specs/review-file/v1.md` → `e69b29f`, 1,328 lines (v5 1,226; v6 1,324);
  - `docs/design/README.md` → `9e388da`, unchanged from v5;
  - `docs/design/specs/README.md` → `a065113`, unchanged from v5.
- **Test file:** none, as the brief says ("Test file: none"; docs only). C4-verify
  will report UNVERIFIABLE: autobook-pdca `6e6e302:engine/scripts/run-verify.sh:149`
  classifies `docs/*` and `*.md` as non-behavioural, and `:156`/`:159` exit 77.
- **Citation conventions in this file:**
  - `v1.md:N` means `docs/design/specs/review-file/v1.md` line N in the patched tree.
    The blob is the same on `eb0a431` + `patch.diff` and on `67232fc` + `patch.diff`.
  - `v5:N` means line N of `sources/v1-iteration-v5.md`.
  - `0005:N` means `eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md:N`.

## The carry-forward, item by item

### 1. T5 / adversary [impl]: "R5's replacement rule has an ambiguous pronoun"

**The defect.** v6's `v1.md:712-713` read "Where the row has such a line, `decide`
records the result in this review's record". The nearest antecedent of "such a line"
was the line just before it: the proposed match's line of an automatic trade match,
"whose line allows only the `u` of R1's create". Read by the grammar, a row like C99's
(`no_create`, a judgement `u`, no trade match) has no such line, so nothing would be
stored, which contradicts C99. The adversary also found that nothing *said* that
`decide` nulls the earlier record's `unrelated`. Only the invariant "at most one
review record holds a non-null `unrelated`" implied it.

**The fix (`v1.md:705-717`, region 14 below).**
- **The antecedent is now a defined term.** The row's **judgement lines** are "the
  candidate lines on which *Syntax* allows `u` as a judgement under the row's offer"
  (`v1.md:706-707`). Every later sentence uses that term, so no pronoun is left to
  resolve.
- **The rule itself is B's rule, unchanged in substance.**
  - "the judgement then covers an entry on a judgement line exactly where its line is
    marked `u` in this file" (`v1.md:708-709`);
  - "The coverage of every entry on no judgement line is kept unchanged"
    (`v1.md:709-710`), with the trade-match line P as the example, as before.

  I dropped v6's "and no longer the others" as well. "The others" was a second
  pronoun, and "exactly where" says it without one.
- **The storage trigger names its condition, and the nulling is explicit**
  (`v1.md:712-717`):
  - "Where the row has at least one judgement line, `decide` MUST record the resulting
    judgement as the row's `unrelated` in the review record the file's header names
    (`null` where it covers no entry: no judgement), and MUST set the row's
    `unrelated` to `null` in every other review record (C99, C108)."
  - "Where the row has no judgement line, `decide` changes no review record's
    `unrelated` (C101)."

  The nulling sentence mirrors R3's rule for `approved` word for word, "`decide` MUST
  set it to `null` in every other record when it records a new one" (`v1.md:590-592`).
  So the two "at most one record" members now work the same way.
- **The case table pins the nulling.** C108's outcome (`v1.md:1140`) now reads: "the
  review record the file's header names holds it as the row's `unrelated`, and the
  earlier record that held it now holds `null` there". C108 is B's own new case. I left
  C99 unchanged: it is v5 text (`v5:1067` → `v1.md:1131`), the fix does not make it
  false, and editing it would be a drive-by.

**The R5 cases under the new text** (each checked by hand):
- **C99** (`v1.md:1131`). The `no_create` row `6d7e8f` has two kind-`m` lines, both
  judgement lines (*Syntax*, `v1.md:649-650`). `u` on one of them is recorded in the
  second file's review record, which is what C99 asserts. The wrong reading the
  reviewer found is no longer possible.
- **C100** (`v1.md:1132`). `review-file` records the new review with `unrelated`
  `null` (R3, `v1.md:579-580`). C99's record is untouched, because no `decide` has run
  on the third file.
- **C101** (`v1.md:1133`). Under `no_chosen_match` the row has no judgement line, so
  `decide` changes no record. C99's judgement stays in C99's record, unchanged and in
  force. This agrees with *A judgement the offer no longer shows* (`v1.md:723-740`).
- **C102** (`v1.md:1134`). `u` on a line that is not a judgement line aborts under
  *Syntax*, and nothing is recorded.
- **C108** (`v1.md:1140`). F's line is a judgement line marked `u`; P's line is not a
  judgement line, so P's coverage is kept. {P, F} goes into this file's record, and
  the earlier record is nulled.
- **C109** (`v1.md:1141`). F is not marked `u`, so F is dropped and P is kept: {P}.
- **R1's create** (C7, `v1.md:1057`). The create's `u` on P's line is not a judgement
  `u`, so it adds no coverage. That agrees with R1, "That `u` … records nothing under
  `unrelated`" (`v1.md:355-356`).
- **Re-reading one saved file** with `decide` twice gives the same result. The second
  run's "judgement in force" is the one the first run wrote into this file's record,
  and "every other review record" already holds `null`.

### 2. C4 Verification (NEEDS-HUMAN): "Confirm the full gate on a commit tracking both new files and the 0005 fragments against main"

I cannot change what C4-ci sees: its tree is rebuilt with a plain `git apply`, which
is the harness gap (brief: "Do MUST NOT work around either"). What I can give you is
the evidence, run on trees where both new files are **tracked**, identified by their
tree hashes. That way anyone can reproduce them: apply `patch.diff` to the base,
`git add` the three paths, then `git write-tree`.

| Tree | Base | Files tracked | What ran | Result |
|---|---|---|---|---|
| `f9b745e` | `eb0a431` (folded base) | yes (`git add` of all three paths) | full `nox -s gate` through `./engine/nox.sh gate` | **exit 0**: fmt, lint, types, test-3.14 (1969 passed, 1 skipped, 15 deselected), licences-3.14, typos, docs (176 links, 44 files, 0 broken) |
| `ccd3e80` | `67232fc` (`main`) | yes (standalone scratch repo, `git add -A`; its tree equals `67232fc` + `patch.diff`) | `./engine/nox.sh docs`, `./engine/nox.sh typos`, the anchor check against that tree's own 0005 (blob `9176c76` = `67232fc`'s) | **exit 0** each; docs 176 links in 44 files, 0 broken; anchors "11 fragments, 0 unresolved" |

- **Why the full gate on `main` + patch was not run.** fmt, lint, types, test and
  licences read only `src`, `tests`, `tools`, `noxfile.py` and `pyproject.toml`
  (`noxfile.py:58`, `:119-123`), and `patch.diff` touches none of them (`git diff
  --stat`: three `docs/` paths). Their result on `main` + patch is therefore `main`'s
  own, which Autobook's CI reports.
- **What does depend on `main`.** The docs session (links, ADR index), typos and the
  0005 fragments. Those ran on `main` + patch, and all are green.

### 3. C4 Autobook gate (gating): `nox -s gate` docs red

This is the accepted harness gap (brief, *Harness gap*), and I did not work around it.
On the tree C4-ci builds (new files untracked) the docs session is red on
`docs/design/README.md:23` and `:24` only, the two links into `docs/design/specs/`
(output below). Every relative link stays a link.

### 4. The deferred findings (`deferred-findings.json`)

I did not act on these. They need human judgement, and the carry-forward says they
are "not build work". One of them touches the text, so I restate it here (sign-off
item 2).

## For the human at sign-off (decide or confirm)

1. **A, the per-candidate reading of 0005, needs your re-confirmation** (the brief
   asks for this). The text is at `v1.md:113-138`, and OQ 23 at `v1.md:1252-1274`
   records it as v1's own decision, not as what 0005 says.
2. **A, the row's own ground. This is the adversary's deferred `[human]` finding,
   "Point A is only partly carried out", and the text is unchanged from v6.**
   - **What the text does.** A row the FX-leg gate only *queues* as a "possible FX leg"
     gets `full`, with `m` on every kind-`m` line (`v1.md:123-129`, C107 at
     `v1.md:1139`, OQ 23).
   - **The case for it.** The postings proposed for such a row are a model's guess or
     come from a rule that only proposes. Such a proposal cannot put the row out of
     scope (0005:1198-1200), and the gate only queues it (0005:1209-1213). Yet §7
     still makes its early match "a chosen match that needs `m`" (0005:1229-1234).
     Brief A's literal text gives such a row neither a no-create offer nor an
     `fx_offered` line, so `m` would abort, against 0005:1233-1234. v6 kept v5's
     behaviour for it under the brief's rule "the source wins and the spec records the
     conflict" (brief l.13).
   - **The adversary's concern.** A model's guess at the destination then decides
     whether `m` is legal on an ordinary ambiguous row (E1's third file with a model
     proposing `Aktiva:Bank:Waehrungskonto`).
   - **Why the early match is unique on such a row.** The match §7 makes a chosen
     match is the row's *early* `match_existing` result, which exists only where the
     search is unambiguous (0005:1357-1366, "Ambiguous or absent → queue").
   - **Your decision.** Keep `full` there, or make it `no_chosen_match` with `m` only
     where 0005's early result applies.
3. **C, the history of E2's first-side entry: please confirm it is possible** (the
   brief asks for this). The text is at `v1.md:875-886`. It rests on 0005:1133-1135:
   "such a row still resolves by matching an entry that exists (… or the entry
   Autobook created for its first side, §8.2)".
4. **Criterion (6) for `v1.md` is a §6 NEEDS-HUMAN item unless C4-ci ran with the
   files tracked** (brief). The tracked runs on both bases are below: 0 broken, with
   `v1.md` in the scanned set. A seeded broken link in `v1.md` turns the same check
   red.
5. **A side effect during this build. It is fully undone, but please check it.**
   - **What happened.** For the `main` check I first used a temporary index with
     `GIT_DIR`/`GIT_WORK_TREE`/`GIT_INDEX_FILE` exported. I did not foresee that
     `nox -s docs` runs `.github/docs-check`'s unit tests, whose fixtures run
     `git init`/`add`/`commit` with `{**os.environ, …}`
     (`.github/docs-check/test_adr_index.py:174-200`). Those fixtures inherited my
     variables, and two things happened:
     - `git init` wrote `core.worktree = …/autobook.pdca-wt-l0/.pdca-scratch-main`
       into the **primary repo's shared config** (`../autobook/.git/config`). It was
       there from about 16:04:52 to 16:07:09.
     - One fixture commit, `faa8c0a` ("fixture", author `adr-index test`), moved this
       worktree's detached HEAD off `eb0a431`. The fixtures' later commits failed.
   - **What I did.**
     - `git config --file ../autobook/.git/config --unset core.worktree`. The `[core]`
       section now holds only `repositoryformatversion`, `filemode`, `bare` and
       `logallrefupdates`.
     - `git reset --soft eb0a431` in this worktree, which keeps the index and the
       working tree.
   - **What I verified afterwards.**
     - No ref points at `faa8c0a`, and no branch contains it. It stays an unreferenced
       object, reachable only from this worktree's reflog, until gc.
     - No other checkout's `HEAD` or index was written in that window: the primary
       checkout's `.git/index` is from 14:30 and `HEAD` from 10:53. The other
       worktrees (`autobook.pdca-wt`, `autobook.pdca-wt-l1`, `autobook.pdca-wt-l2`,
       `autobook.pdca-integ-main`) last wrote theirs at 12:15 or earlier.
     - The primary checkout resolves its own top level again (`git -C ../autobook
       rev-parse --show-toplevel`), and its status shows only the `uv.lock` that was
       already there (mtime 10:53).
     - I then re-ran the `main` check in a **standalone** scratch repo (`git init`
       inside the scratch directory, with no `GIT_*` overrides). Its results are the
       ones reported above.
   - **What to check.** `git -C ../autobook config --get core.worktree` should print
     nothing (exit 1). A read-only git command run in `../autobook` during those ~2
     minutes would have seen the scratch directory as its work tree.

## Region map: v5 → v1.md, each with the settled point it serves

A forced edit names its A–D point and the v5 sentence that point made false. Rows
1–13 and 15–28 are v6's, with line numbers moved by the four lines this iteration
added at `v1.md:705-717`. Row 14 and row 23's C108 are this iteration's changes.

| # | v5 → v1.md | Point | What and why |
|---|---|---|---|
| 1 | v5:108-121 → v1.md:108-139 | A (offer) | Conventions *Offer*: item 4 `full` loses the candidate-ground §7 FX confirmation. New item 5, `fx_confirmation`, comes after `full` and before `no_chosen_match`. It holds the §7 FX confirmation definition, split into the candidate's ground and the row's own ground. It says what the offer gives (`a`/`s`/`x`/`?`, and `m` only on the line §7 offers), points to the record, and flags the reading as this spec's decision. `no_chosen_match` is renumbered 5 → 6. The row's-own-ground sentence (`v1.md:123-129`) is sign-off item 2. |
| 2 | v5:155 → v1.md:173 | A forced | R1 table row "A §7 FX confirmation". v5:155 "else `full` (C97)" is false under A: C97 is now `fx_confirmation`. |
| 3 | v5:207 → v1.md:225-226 (sentence from v5:206 / v1.md:224) | A forced | v5:206-207 "Whether `m` may be marked on a line of kind `m` is decided by the row's offer" is false under A: under `fx_confirmation` the line's record (`fx_offered`) decides too. |
| 4 | v5:298 → v1.md:317-319 (sentence from v5:296 / v1.md:315) | A forced | v5:296-298 "So `m` is offered under `full`, under `orphan` (R4) and under the two no-create offers (R6)" lists where `m` is offered. Under A, `m` is also offered under `fx_confirmation`, on `fx_offered` lines only. |
| 5 | after v5:307 → v1.md:329-331 | A | The new abort bullet: `m` on a line whose `fx_offered` is `false` under `fx_confirmation` (A: "`m` on any other line under an `fx_confirmation` row MUST abort"). |
| 6 | v5:382-383 → v1.md:406-408 | A forced | v5:382-383 "`a` creates over all where the offer is `full` or `no_chosen_match`". Under A, `fx_confirmation` offers `a` too, so that list would deny it. |
| 7 | v5:394 → v1.md:419-420 | A forced | v5:393-394 "`a`, where the offer is `full` or `no_chosen_match`, creates over it". Same reason as row 6. |
| 8 | after v5:472 → v1.md:499 | A | The JSON record example shows `"fx_offered": false` (A: "R3's JSON record example shows `fx_offered` on its lines"). |
| 9 | v5:507-508 → v1.md:534-535 | A | Member table: `offer` lists `fx_confirmation` (the forced edit the brief names), and `lines` lists `fx_offered`. |
| 10 | after v5:526 → v1.md:554-563 | A (record) | New paragraph, **The match §7 offers**. It defines `fx_offered`, says it is written on every line of every row, that it decides only under `fx_confirmation`, and that the parser takes it from the record, never from the file. |
| 11 | v5:558 → v1.md:595-596 | A forced | v5:557-560 "the offer `full` or `no_chosen_match`, the offers under which `a` creates" is false under A. |
| 12 | v5:648-649 → v1.md:686-688 | B forced | v5:648-649 "holding the entries of the lines marked `u`" is false under B: kept coverage (C108's P, on a line shown `-`) is recorded too. |
| 13 | v5:660 → v1.md:699-703 | D, plus D forced | D's sentence: `a` beside a `u` that `review-file` wrote aborts (C111); the way out is to clear the `u`, or to decide with `s`/`x` where allowed; a create ends the deferral anyway. Forced: v5:659-660 "no `u` that `review-file` writes makes the parse abort" is false under D's case, so it now reads "makes the unedited file abort". |
| **14** | **v5:662-664 → v1.md:705-717** | **B** | **B's rule, rewritten this iteration (carry-forward item 1).** It defines the row's **judgement lines** (the lines on which *Syntax* allows `u` as a judgement under the row's offer). `decide` replaces the judgement's coverage only for the entries on judgement lines, covering an entry there exactly where its line is marked `u`. The coverage of every entry on no judgement line is kept (P of C9; C108, C109). Where the row has at least one judgement line, `decide` MUST record the resulting judgement as the row's `unrelated` in the file's review record and MUST set the row's `unrelated` to `null` in every other review record (C99, C108). Where it has none, `decide` changes no record (C101). This replaces v6's "Where the row has such a line …" (v6 `v1.md:712-713`). |
| 15 | v5:682 → v1.md:735-736 | B | v5:681-682 (an offer that allows `u` on no line) becomes the special case of B: "the replacement (above) has no line to act on". |
| 16 | v5:821 → v1.md:875-877 | C | E2: `c5d6e7` is `out_of_scope` in v1 (§7, a transfer touching a multi-currency account), so it is a no-create row with the offer `no_create_multi`. |
| 17 | v5:825 → v1.md:881-886 | C | E2: the first-side entry's history (sign-off item 3). |
| 18 | after v5:852 → v1.md:914 | C | E2 file: `#   transfer touches a multi-currency account: no create`, directly above `c5d6e7`'s row line. The `#   2 identical entries` comment stays above the candidate line. |
| 19 | v5:968-969 → v1.md:1030-1032 | A forced (named in the brief) | E5's `3a4b5c` candidate gains its balancing, `68,40 GBP @@ 80,00 EUR` on the Pfundkonto posting, with exactly two postings. Its file lines are unchanged. |
| 20 | v5:971 → v1.md:1034-1035 | A forced | v5:970-971 "so the row is a §7 FX confirmation (*Conventions*), and its offer is `full`" is false under A. It is now `fx_confirmation`, on the candidate's ground alone. |
| 21 | v5:1002-1003 → v1.md:1066-1067 | C | C18 also asserts offer `no_create_multi` and the comment. C19 keeps exit 5, and its condition says that `m` is otherwise legal under `no_create_multi` (R6), so only R2 makes it abort. |
| 22 | v5:1065 → v1.md:1129 | A | C97: offer `fx_confirmation`, with `fx_offered` `true` on its one line. |
| 23 | after v5:1070 → v1.md:1135-1144 | A, B, C, D | New cases C103–C112. **C108's outcome was extended this iteration** (`v1.md:1140`): the file's review record holds the judgement, and the earlier record now holds `null`. |
| 24 | v5:1108-1109 → v1.md:1182-1184 | B forced | OQ 11. v5:1108-1109 "a listed row's marks replace its judgement where its offer allows `u`" is v5's whole-judgement rule, false under B. |
| 25 | v5:1125 → v1.md:1200-1201 | A forced | OQ 14. v5:1124-1125 gives the order of the offers, which is false without `fx_confirmation`. |
| 26 | v5:1146-1147 → v1.md:1222-1226 | A forced | OQ 19. v5:1145-1146 "`full` where [§8.2] and [§12] allow `m`" is false under A. |
| 27a | v5:1167 → v1.md:1246-1251 | D forced, plus B | OQ 22. D forced: v5:1166-1167 "no `u` that `review-file` writes makes the parse abort" now reads "…the unedited file abort". B: one added sentence, B follows from OQ 22's reasoning. |
| 27b | v5:1168-1173 → v1.md:1252-1274 | A | OQ 23 rewritten: both readings, §7/§8.2/§12 cited by anchor, §8.2's row-level exception and §12's "`m` on a candidate line under … a §7 FX confirmation" quoted, and v1's per-candidate reading stated as its own decision, reversible before `stable` (#197). |
| 28 | after v5:1225 → v1.md:1327 | A | The `[i197]` link definition for OQ 23's #197. |

### The new cases (v1.md:1135-1144), by point

- **A:**
  - C103–C106, on the variant of E1's third file. The FX entry is dated 2026-07-23 and
    has exactly two postings, `Aktiva:Bank:Haushaltskonto -12,00 EUR` and
    `Aktiva:Bank:Pfundkonto 10,20 GBP @@ 12,00 EUR`. Its line ID is
    `6a7b8c.m4c6e8a0b2d39`.
  - C97 is updated (row 22).
  - C107 covers the row's own ground (sign-off item 2).
- **B:** C108 and C109. C108 now also pins the record and the nulling.
- **C:** C110. C18 and C19 are updated (row 21).
- **D:** C111 and C112.

## The delta against v6 (all of it)

```
$ diff <(v6 patch's added v1.md lines) <(this patch's added v1.md lines)
707,714c707,718   R5 Keeping and replacing it: v6's 8 lines → 12 lines (shown in item 1 above)
1137c1141         C108's outcome: "…covers P and F" + "; the review record the file's header
                  names holds it as the row's `unrelated`, and the earlier record that held
                  it now holds `null` there"
```

`docs/design/README.md` and `docs/design/specs/README.md` are byte-identical to v6
(and to v5).

## Deterministic checks (outputs)

### Criterion (8): the anchor check, run three times, plus the line-citation grep

Run from the patched worktree root, with the brief's script path:

```
$ python3 -I …/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <(git show eb0a431:docs/design/proposals/draft/0005-beancount-ledger.md)
11 fragments, 0 unresolved
exit=0
$ python3 -I …/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <(git show 67232fc:docs/design/proposals/draft/0005-beancount-ledger.md)
11 fragments, 0 unresolved
exit=0
$ grep -n -E "0005[^ ]*:[0-9]{2,}" docs/design/specs/review-file/v1.md
grep exit=1        # no 0005 line citation
```

And in the standalone `main` scratch, against that tree's own 0005 (blob `9176c76`,
equal to `67232fc:…0005-beancount-ledger.md`):

```
11 fragments, 0 unresolved
exit=0
```

### Criteria (1), (2), (3), (5), (7)

- **(1)** The front matter at `v1.md:3-7` is `type: spec`, `status: draft`,
  `version: v1`, `stability: unstable`, `tracking-issue: 126`. The DRAFT banner and
  the RFC 2119 sentence are at `v1.md:14-16`. The sections are:
  - `:18` Motivation, `:28` Scope, `:68` Conventions, `:151` Requirements;
  - `:790` Versioning and compatibility, `:801` Conformance, `:1146` Open questions.
- **(2)** `docs/design/README.md`:
  - It has 0 matches for "no specification yet", and its base has 1 on both
    `67232fc` and `eb0a431`.
  - It links `specs/README.md` (`:23`) and names "the first one … the
    [review-file specification](specs/review-file/v1.md)" (`:23-24`).
  - It keeps "That format is specified when the ledger writer is built" (`:29`), and
    "gets the first specification" and "the second candidate" are gone.
  - `docs/design/specs/README.md:20` indexes "Review file | v1 | draft".
  - Both files are unchanged from v5.
- **(3)** R1 is at `v1.md:153`, R2 at `:391`, R3 at `:471`, R4 at `:637`, R5 at
  `:641` and R6 at `:745`. R4 holds only "Specified in the next revision (#199)."
  (`:639`), and R6's `unverified` placeholder is at `:747`.
- **(5)** The scope row naming #32, #194 and #196 is at `v1.md:61`. A grep for
  "architecture/05" or "chapter 5" finds nothing.
- **(7)** This iteration's changed text contains no fixture data at all. A privacy
  grep (IBAN pattern, bank, employer and creditor terms) over `v1.md:705-717` finds
  nothing. The fixtures are v6's synthetic ones.

### Criterion (6) and the gate, through the project runner (`./engine/nox.sh`, `PDCA_WORKTREE` set)

**Untracked new files** (what C4-ci builds). This is red only on the accepted harness
gap, and I did not work around it:

```
nox > python3 docs/tools/lint_docs.py
lint_docs: OK (7 ADR(s) checked)
nox > python3 -I -m unittest discover -s .github/docs-check
Ran 6 tests in 1.597s
OK
nox > python3 -I .github/docs-check/docs_links.py
docs/design/README.md:23: broken link: specs/README.md
docs/design/README.md:24: broken link: specs/review-file/v1.md
docs_links: 159 relative links in 42 Markdown files, 2 broken
nox > Session docs failed.
```

**Staged, the run the brief asks for**, in my worktree as the scratch checkout with
the patch applied: `git add -N docs/design/specs`, then `./engine/nox.sh docs`.

```
$ git ls-files docs/design/specs
docs/design/specs/README.md
docs/design/specs/review-file/v1.md
nox > python3 docs/tools/lint_docs.py
lint_docs: OK (7 ADR(s) checked)
nox > python3 -I -m unittest discover -s .github/docs-check
Ran 6 tests in 1.582s
OK
nox > python3 -I .github/docs-check/docs_links.py
docs_links: 176 relative links in 44 Markdown files, 0 broken
nox > python3 -I .github/docs-check/adr_index.py
adr_index: 7 ADRs, 0 problems
nox > Session docs was successful in a second.
```

`docs_links.py` prints only a summary. With the same staging, I listed the scanned
set and `v1.md`'s own links by importing `docs_links` and using its own `find_links`
and `target_of`, with its resolution rule:

```
docs_links: 176 relative links in 44 Markdown files, 0 broken
exit=0
scanned .md files: 44 | v1.md in scanned set: True
  v1.md:1308 -> ../../proposals/draft/0005-beancount-ledger.md#1-scope : ok
  v1.md:1309 -> ../../proposals/draft/0005-beancount-ledger.md#43-exit-codes : ok
  v1.md:1310 -> ../../proposals/draft/0005-beancount-ledger.md#44-contracts-between-the-ledger-package-and-the-rest : ok
  v1.md:1311 -> ../../proposals/draft/0005-beancount-ledger.md#7-correlation : ok
  v1.md:1312 -> ../../proposals/draft/0005-beancount-ledger.md#81-queue : ok
  v1.md:1313 -> ../../proposals/draft/0005-beancount-ledger.md#82-match_existing : ok
  v1.md:1314 -> ../../proposals/draft/0005-beancount-ledger.md#103-apply : ok
  v1.md:1315 -> ../../proposals/draft/0005-beancount-ledger.md#11-staging : ok
  v1.md:1316 -> ../../proposals/draft/0005-beancount-ledger.md#12-review-file : ok
  v1.md:1317 -> ../../proposals/draft/0005-beancount-ledger.md#16-build-order : ok
  v1.md:1318 -> ../../proposals/draft/0005-beancount-ledger.md#181-s1-the-cash-side-v1 : ok
  v1.md:1319 -> ../../../../AGENTS.md#review-interface-rules-must : ok
  v1.md:1320 -> ../../../../AGENTS.md#hard-rules-for-anything-touching-a-ledger-must : ok
  v1.md:1321 -> ../../adr/0004-proposal-and-spec-process.md : ok
docs/design/specs/review-file/v1.md: relative links checked: 14 broken: 0
docs/design/specs/README.md: relative links checked: 3 broken: 0
docs/design/README.md: relative links checked: 24 broken: 0
```

**Full `nox -s gate`, files tracked** (`git add` of the three paths; tree `f9b745e`):

```
nox > * gate: success
nox > * fmt: success
nox > * lint: success                 (All checks passed!)
nox > * types: success
nox > * test-3.14: success            (1969 passed, 1 skipped, 15 deselected)
nox > * licences-3.14: success        (14 distributions, 3 by reviewed exception, 0 problems)
nox > * typos: success
nox > * docs: success                 (lint_docs OK; docs_links 176 links / 44 files, 0 broken; adr_index 7 ADRs, 0 problems)
exit=0
```

**`main` + patch, files tracked** (standalone scratch repo, tree `ccd3e80`,
161 tracked files, 44 of them `.md` with `v1.md` and `specs/README.md` among them):

```
nox > Running session docs
lint_docs: OK (7 ADR(s) checked)
Ran 6 tests … OK
docs_links: 176 relative links in 44 Markdown files, 0 broken
adr_index: 7 ADRs, 0 problems
nox > Session docs was successful in a second.
exit=0
nox > Running session typos
nox > Session typos was successful.
exit=0
```

All relative links stay links; none became inline code.

### Commit-readiness: the target's own hooks (`.pre-commit-config.yaml`)

I ran `pre-commit run --files` on the three files with them staged. pre-commit used
its cached hook environment for gitleaks at the pinned rev `83d9cd6` (v8.30.1):

```
forbid machine-local files (Claude local settings, credentials)...(no files to check)Skipped
Detect hardcoded secrets..............................................................Passed
Detect hardcoded secrets (staged blobs, git attributes ignored).......................Passed
exit=0
```

- `git diff --cached --check` is clean (no trailing whitespace).
- There are no CR characters, and the file ends with a newline.
- There is no Markdown formatter in the target. `typos` (a gate session) passed on
  both bases.

### The patch

- `patch.diff` is `git diff --cached` over the three paths (96,451 bytes), and `cmp`
  confirms it equals the staged diff.
- `git apply --cached --check`, then `git apply --cached`, passes on a fresh index of
  both bases:
  - **`eb0a431`** gives tree `f9b745e`;
  - **`67232fc`** gives tree `ccd3e80`.

  Both give `v1.md` blob `e69b29f`.

## Refuting my own evidence (forced questions)

There is no test file. The brief makes this a docs-only slice whose deterministic
checks are the docs gate, the greps and the anchor check. The answers below are about
those checks.

- **(a) Genuine red? Yes.**
  - **The base is red.** On `67232fc` and on `eb0a431`, `docs/design/README.md` has 1
    match for "no specification yet", and `git ls-tree -r <base> docs/design/specs`
    is empty.
  - **The link check binds on `v1.md`'s own links.** In the tracked `main` scratch I
    seeded one broken target in `v1.md` (`[s7]` → `0005-beancount-ledgerX.md`). The
    check printed `docs/design/specs/review-file/v1.md:1311: broken link: …` and
    "1 broken", exit 1. After `git checkout` of the file: 0 broken, exit 0.
  - **The anchor check binds.** With `#7-correlation` → `#7-correlations` in a copy it
    prints "11 fragments, 1 unresolved / missing: 7-correlations", exit 1.
  - **The criterion-8 grep binds.** It matches an injected
    `(0005-beancount-ledger.md:1128)`.
  - **The untracked run is red** on the two README links, so the checker is live.
  - **This iteration's defect, as a textual probe:**
    - the ambiguous trigger "Where the row has such a line" occurs once in v6's patch
      and not in this one;
    - the defined term "**judgement lines**" occurs 0 times in v6's patch and once in
      this one;
    - the explicit nulling "in every other review record" occurs 0 times and 1 time.

    That probe shows only that the text changed. Whether the new text is unambiguous
    is reviewer-checked (T5), like criterion (9). The case-by-case walk-through in
    item 1 is my evidence for that.
- **(b) Production path? Yes.** Everything ran against the real files:
  - the repo's own checkers (`docs/tools/lint_docs.py`,
    `.github/docs-check/docs_links.py`, `adr_index.py` and their unit tests), through
    the project runner;
  - the full `nox -s gate`;
  - the target's own pre-commit hooks;
  - the brief's anchor script, against the real 0005 of both bases.

  No checker was copied or stubbed. The per-file link listing imports `docs_links`
  itself.
- **(c) Fixture includes the fault? Yes.**
  - The harness gap would leave `v1.md` out of the link scan. The tracked runs put it
    in on both bases (`v1.md in scanned set: True`).
  - The seeded-fault run shows that `v1.md`'s own links really are checked there.
  - What no mechanical check can prove is criterion (9), that A–D hold as the brief
    states them. That is reviewer-checked by design, and each point's cases are in
    the table: A → C97, C103–C107; B → C108, C109; C → C18, C19, C110; D → C111,
    C112.

## Scratch files left in `$PDCA_WORKTREE`

All of these are untracked. The harness's `reset --hard` + `clean -ffdxq` before the
gate read reclaims them (autobook-pdca `src/pdca_harness/worktree.py`), and I deleted
nothing:

- `.pdca-gate-run.log`, the full gate log;
- `.pdca-apply-index-eb0a431`, `.pdca-apply-index-67232fc` and
  `.pdca-apply-index-final`, the temporary indexes for the apply checks (the last one
  re-checked the final `patch.diff` → tree `f9b745e` on `eb0a431`);
- `.pdca-scratch-main.index`, the first, abandoned attempt (sign-off item 5);
- `.pdca-scratch-main/`, the standalone repo of `67232fc` + patch;
- `.pdca-probe-v1.md`, the anchor-mutation copy;
- `.pdca-0005-eb0a431.md`, a copy of the base's 0005 for checking citations.

I leave the worktree with the patch applied and the new files unstaged, as the
harness's plain `git apply` would.
