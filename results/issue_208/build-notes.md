# Build notes: issue 208 / held-match-exception-at-decide (attempt 4)

`0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`, `v1.md` =
`docs/design/specs/review-file/v1.md`, `TM` = `.oss-scanner/threat_model.md`. Line numbers are
on the target branch (`main` at `3e067b0`) unless marked "patched". The patch changes
documentation only: no code, no test, no `v1.md`.

## For you to decide at sign-off

1. **Attempt 3 was wrong about `unverified` rows, and this patch says the opposite.** The case:
   a review holds a match, the row then becomes `unverified`, and the old file is used again
   without that row. Attempt 3 said the file is refused. The specification says it is not: a row
   whose revision has changed "refuses nothing where the file does **not** list it, and is not
   decided" (`v1.md:1373-1379`), and a row that becomes `unverified` always gets a new revision
   (`0005:2346-2348`). The merged parser does the same
   (`src/autobook/pipeline/review_parser.py:963`); `tests/test_decide.py:729` pins it for a
   re-proposed row, and my probe (*Verification*) shows it for an `unverified` one. So round 2 was
   right that §8.2 and §10.3 disagreed, but the fix is to limit §8.2 to rows that still have the
   review's revision.
2. **"An edit of any of them" (criterion 1) is narrower in the text.** If the user edits *one of
   two hand-written copies*, the file is still accepted: the edited entry has a new content hash,
   so it is no longer a copy, and one entry of the identity is left. An edit of metadata alone is
   accepted too, because the fingerprint leaves metadata out. This is `v1.md:952-959`, and round 2
   asked for it. Refused are: a further copy, a changed fingerprint under a kept `autobook-id`,
   and an edit or deletion that leaves no entry of the identity.
3. **"Accepts the match once the copy is gone" (criterion 2) is "checks it, and accepts it if it
   passes".** Round 2 asked for this: on a settlement account, removing the copy itself changes
   the evidence §18.1 compares (`0005:3603-3607`), so the row can be queued again.
4. **There is no executable test** (round 3, C4). The brief names none, C4-verify will report
   UNVERIFIABLE, and a test that searches a document for words would only prove that the words are
   there. *Verification* below lists what evidence there is. Whether it is enough is your call.
5. **The closest call for criterion 6** is `0005:3511-3514`: the one-entry condition "holds for
   every match, confirmed with `a` or `m`". I read it as agreeing. A held match has no mark in the
   file; it was confirmed with `m` while its identity named one entry, and the sentence names
   apply, read-back and recovery, not `decide`. The brief's search terms do not find it, and
   criterion 5 does not allow an edit there.

## What the patch does

§8.2 names the exception where the rule is stated and explains it in its own paragraph, *A held
match*. §10.3, §18.1 and the threat model refer to it.

| Base line | Patched | Change | Rule it mirrors |
|---|---|---|---|
| `0005:1540` | 1540-1542 | Entries with one review fingerprint share a line, whatever their identity; `m` there aborts | `v1.md:422-435` (R2) |
| `0005:1564` | 1566-1567 | Names the exception, at `decide` only | `v1.md:959-962`, `:2573-2576` |
| `0005:1568` (new paragraph after it) | 1574-1590 | When a match is held: one line of kind `m` shows the identity, and that line stands for another entry too | `v1.md:1008-1009`, `:1036-1040`; not held otherwise: `:1014-1028`, C226 |
| | | The file as written, or without the row, keeps the match; `a`, `s`, `x` and another `m` decide as usual | `v1.md:754-764`, C32, C205 |
| | | Only while the row has the review's revision | `v1.md:1373-1379`, C13 |
| | | Refused unless the row is still `approved` with that match; never chosen again | `v1.md:934-945`, C205 |
| | | Not for an applied row, where it is a no-op | `v1.md:948-952`, `:832`, C14, C206 |
| | | Number and fingerprint, counted for the match's identity only | `v1.md:952-959`, `:1055-1058`, C32, C136, C200, C209 |
| | | Exactly one entry everywhere else | `v1.md:959-964` |
| `0005:1754` | 1776-1777 | A kept held match is in the batch, also when the row is left out | `v1.md:756-764`, C32 |
| `0005:1758` | 1781-1783 | Queued at apply while a copy exists, then checked like any chosen match | `v1.md:959-964`, `:2577-2580`, C32 |
| `0005:1762` | 1787-1789 | Neither withdrawal rule applies to it, because the file names the review that held it | `v1.md:1008-1013`, `:1048-1052` |
| `0005:1765` | 1792-1794 | An omitted `unverified` row stays as it is, also after a held match | `v1.md:1373-1379`, C13 |
| `0005:3632` | 3661-3662 | The identical second entry queues the row at apply; the row stays `approved` | `v1.md:2577-2580`, C32 |
| `0005:3634-3636` | 3664-3666 | "The same check" has §8.2's exception | `v1.md:952-962` |
| `0005:3641` | 3671-3672 | "Exactly one entry" excepts a held match at `decide` | `v1.md:952-962` |
| `TM:870` | 870-873 | The same exception in one sentence | as §8.2 |

"A stored approval is never a substitute for the file being applied" is unchanged.

## Findings of the earlier rounds

| Finding | Answer in the patch (patched lines) |
|---|---|
| R3: the refusal also hits `x`, `s`, `a` or a new `m` | The refusal now covers "a file that keeps the match" only, and the sentence before it says that the other marks decide as usual (1579-1582) |
| R3: held although a second line shows the identity | "exactly one line of a match candidate shows an entry of the match's identity" (1575-1576) |
| R3 and R2: is the text comparison enough? | Yours to decide, item 4 above |
| R2: blanket refusal rejects a repeat approval or a metadata edit | A repeat approval changes neither "status or match" (1588). Only an edit that "changes the fingerprint" or leaves no entry counts (1586-1587) |
| R2: `identical copies` broken over a line | It stands on one line (1583) |
| R2: `unverified` row left out | Item 1 above (1577-1578, 1792-1794) |
| R2: "accepts it once the copy is gone" | Item 3 above (1781-1783) |
| R1: one line per entry against a shared line; count by identity | 1540-1542, and "An entry of another identity on that line does not count" (1585) |
| R1: a retry on an applied row was refused | "On a row not yet applied" (1580-1581) |

Failing case 2 of round 3 (the same old file with `x` on the row that is now `unverified`) is
refused, but with exit 3 by the existing revision rule (`0005:1735-1738`), not by §8.2. A new
review is needed to reject the row.

## Criterion 6: every hit on the base

Searched with line breaks, indentation and emphasis allowed between the words. "Changed" means
changed by this patch.

| Term | Line | Verdict |
|---|---|---|
| `exactly one entry` | 1561 | changed (§8.2) |
| | 1830 | agrees: accepting a match at proposal, apply, read-back and recovery; `decide` is not named |
| | 3641 | changed (§18.1) |
| | 3688-3689 | agrees: the batch's own created entries |
| `only entry` | 3631 | changed (§18.1) |
| `chosen match` | 1306, 1317, 1322, 1330, 1341 | agree: §7 says when a match must be chosen |
| | 1554 | agrees: defines the chosen match by its `m` |
| | 1560 | changed (§8.2) |
| | 1753 | changed (§10.3) |
| | 1835 | agrees: apply step 3 |
| | 1953-1954 | agrees: read-back |
| | 3290 | agrees: §17 refers to §8.2 for the conditions |
| | 3456 | agrees: a changed memo gives the row a new revision |
| | 3645 | agrees: refers to §7 |
| `no longer carries` | 1761 | changed (§10.3) |
| `same check` | 408-409, 2785 | agree: "the same checksum" |
| | 1192 | agrees: retiring an account |
| | 2455 | agrees: Fava's compare before writing |
| | 3634 | changed (§18.1) |
| `batch is exactly` | 1742 | changed: the sentence now includes a kept held match |
| `identical` | 176, 406, 758, 825, 2123 | agree: runs, conversions and statement lines, not ledger copies |
| | 2020, 2043 | agree: a copy added later in the closing-balance check |
| | 3631 | changed (§18.1) |
| | 3680 | agrees: a create's candidate set |
| | 4013 | agrees: "byte-identical" ledger files |

The patched file has these hits at shifted lines, plus new ones only in the new text (1567, 1574,
1576, 1583, 1590, 1781, 1782).

Read as well, because they state the rule in other words; all agree: `0005:1429` (a queued row
saved unchanged never blocks the file: about the `(none)` account; a held match's row is
`approved`), `:1520` (a changed entry at apply), `:1556` (the hash prefix binds an `m`, and a held
match has none), `:3511-3514` (item 5 above), `:3757` (leaves shared lines to the specification),
the test list from `:4013`, and `TM:855-856`, `:877`, `:1207-1211`.

## Verification

- **Red to green.** `grep -c 'identical copies'` on 0005: base `0`, with `patch.diff` applied `1`,
  with it reverted `0`. The word "held" in §8.2: base 0, patched 5.
- **Scope.** `git diff --name-only` lists the two files. Every hunk is in §8.2, §10.3's paragraph
  on the batch, or §18.1's *How a queued row is decided*.
- **Gate.** `engine/nox.sh gate` passes on exactly the text in `patch.diff`: format, lint, types,
  tests (3196 passed; the gate itself leaves out the 15 that need a live paperless), licences,
  spelling and docs. Every session ran; none was skipped.
- **Commit hooks.** The hook's `gitleaks` scan finds nothing in either file, and neither name is
  one the other hook forbids. I did not stage or commit anything. The target has no Markdown
  formatter.
- **Text against merged code.** A scratch probe ran the merged renderer, parser and decide table
  on a held match: ten row states times eight file edits, and two checks of when a match is held.
  All 82 agree with the text:

| Row when `decide` reads the file | As written | Left out | `a`, `s`, `x`, `m` on another line | `m` or `u` on the shared line |
|---|---|---|---|---|
| `approved` with the match | kept | kept | as usual | exit 5 |
| `pending`, `skipped`, `rejected`, or `approved` with something else | exit 5 | exit 5 | as usual | exit 5 |
| `applied` with the match | no-op | no-op | exit 5, needs undo | exit 5 |
| `applied` with another match | exit 5, needs undo | exit 5, needs undo | exit 5; that match's own `m` is a no-op | exit 5 |
| new revision (`approved` or `unverified`) | exit 3 | not decided, unchanged | exit 3 | exit 3 |

  The first version of the probe used a row that does not offer `m`, so its `m` cases said nothing;
  each refusal is now checked by its message. The probe passes with or without the patch, so it
  checks the text and is no test of it. It is not shipped.
- **Not covered by the probe:** how many entries the identity names in the ledger, and their
  fingerprints. The ledger half of G2 is not built on `main`, so I checked those statements by
  reading only (`v1.md:952-964`, C32, C136, C200, C209).

## The three questions about the test

- **(a) Genuine red?** Yes for the brief's own check, by applying and reverting `patch.diff` as
  above. It shows that the words are there, not that they are right.
- **(b) Production path?** Not applicable: the patch changes no production code, so no test can
  drive the change. The check reads the real file, not a copy of the wording.
- **(c) Does the fixture include the fault?** There is no shipped fixture. The probe includes the
  failing cases for the row's state, and none for the ledger, as said above.

## Ruled out

- **The whole exception inline, as in attempt 3.** That put 16 lines between the rule and the
  sentences that continue it, and left "An `m` on a candidate line of any other row" right after a
  passage about held rows. Now 2 lines stand there and 17 in a paragraph of their own.
- **One sentence that only points to the specification.** It would save those 17 lines, but
  criterion 1 lists five things the text must say, and each round so far rejected a text that left
  out one condition. This is why §8.2 is longer than the "sentence or two" the brief asks for.
- **Refusing the file for an omitted `unverified` row in both sections** (attempt 3): contradicts
  the specification, the parser and a pinned test (item 1).

## Seen, not changed

- §10.3 withdraws any `approved` row the file omits (`0005:1758-1760`), while the specification
  does not decide an omitted row that has a new revision (`v1.md:1378-1379`). This concerns every
  approval, not only held matches, so it is outside this brief.
- The renderer also holds the match of an `unverified` row
  (`src/autobook/pipeline/review_file.py:374`). The specification holds only `approved` rows
  (`v1.md:1036-1038`); whether a review marks the match of an `unverified` one comes with #211
  (`v1.md:1031-1032`). The patch follows the specification.

## What I read and left behind

Besides the brief and the passages it cites, I read `iteration-v3/patch.diff`, the start of its
`build-notes.md` and `iteration-v2/check-advisory-adversary.md`, because the findings cite their
lines, and the merged review-file code and its tests as a check on the wording. I did not open
`deferred-findings.json`. Scratch files are in `.nox/scratch-208/` in the worktree (git-ignored),
and one stray copy of the search script is at `/tmp/claude-1000/hits.py`. Both required tools
(`nox`, `typos`) were present; no dependency was missing.
