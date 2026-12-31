# Build notes: issue 208 / held-match-exception-at-decide

`0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`, `v1.md` =
`docs/design/specs/review-file/v1.md`, `TM` = `.oss-scanner/threat_model.md`. Line numbers are
on the base (`3e067b0`) unless marked "patched". Documentation only; no code, no `v1.md`.

## Decide at sign-off

1. **"An edit of any of them" is narrowed.** Criterion 1 says an edit of any of the copies
   refuses the file. The patch refuses three things: another fingerprint on an entry that still
   has the held identity (an edit that keeps its `autobook-id`), an edit or deletion that leaves
   no entry of the identity, and a further copy. So editing *one of two hand-written copies* is
   accepted: its content hash changes, it is no longer a copy, and one entry of the identity is
   left. That is `v1.md:952-963`, and iteration 2's carry-forward asked for it. An edit of
   metadata alone is accepted too, because the fingerprint leaves metadata out (`0005:3520`).
2. **An `unverified` row.** The file is refused when a held match's row has become `unverified`,
   also when the file leaves the row out. This follows `v1.md:934-943` (only a row still
   `approved` with that match) and `v1.md:748` (a left-out held row decodes to `match`). §10.3's
   promise still holds, because a refusal changes nothing: the row keeps match, claim and state.
   No `v1.md` case shows this combination (held, `unverified`, left out). It is my reading of
   G2 and stage 1; #197 or #211 could add the case.
3. **No executable test.** The brief names none and C4-verify will report UNVERIFIABLE. The
   evidence is the text comparison below, plus reading.

## Changes, with the rule each one mirrors

| Base line | Change | Mirrors |
|---|---|---|
| `0005:1537-1540` (§8.2) | Entries with one review fingerprint share a line, whatever their identity; an `m` there names none | `v1.md` R2, first two paragraphs |
| `0005:1560-1564` (§8.2) | The held-match exception, right after "other candidates may remain" | `v1.md:934-943` and C205 (row still holds it); `:948-952` and C14, C206 (applied row); `:952-963` and C32, C136, C200, C209 (count, fingerprint) |
| `0005:1753-1757` (§10.3) | A held match the file keeps is in the batch; queued while a copy exists, then checked like any chosen match | `v1.md:1036-1064`, C32; settlement screen `0005:3625-3629` |
| `0005:1758-1763` (§10.3) | Neither withdrawal clause applies to it; the file names the review that held it | `v1.md:1008-1013` |
| `0005:1764-1765` (§10.3) | The `unverified` sentence also covers the refused file | `v1.md:934-943` |
| `0005:3630-3632` (§18.1) | The identical second entry queues the row at apply; it stays `approved` | C32 |
| `0005:3634-3635` (§18.1) | "the same check" has §8.2's exception | `v1.md:952-963` |
| `0005:3640-3641` (§18.1) | "exactly one entry" excepts a held match at `decide` | `v1.md:952-963` |
| `TM:864-870` | Same exception, short | as above |

Some neighbouring words in these paragraphs moved only because lines were reflowed.

## Carry-forward

**Iteration 1**
- One line per entry against a shared line: the display rule is now stated apart from the count,
  and the count is limited to the held identity ("An entry of another identity on that line does
  not count").
- Retry on an applied row: the refusals bind "a row not yet applied". The existing next sentence
  ("The same choice seen again is a no-op on an applied row") decides the rest.

**Iteration 2**
- Refusal too broad: it is now a closed list. A repeat approval of the same match passes, since
  the test is "no longer `approved` with that match", not "a later decision".
- `grep -c 'identical copies'`: base 0, patched 1. The phrase stands on one line.
- `unverified` row left out: settled in both §8.2 and §10.3 (item 2 above).
- "Accepts it once the copy is gone": now "checked like any other chosen match, §18.1's screens
  included, and accepted if it passes", so a changed settlement count still queues the row.
- Red to green evidence: a human judgement (item 3 above).

I did not open `iteration-v1/` or `iteration-v2/`; the wording was written from the brief.

## Criterion 6: search of the patched 0005

Searched without case and across line breaks. Line numbers are patched.

| Term | Line | Result |
|---|---|---|
| exactly one entry | 1563 | the rule itself; the exception follows it |
| | 1580 | new: still required after `decide` |
| | 1852 | agrees: proposal, apply, read-back and recovery; `decide` is not named |
| | 3664 | changed: excepts a held match at `decide` |
| | 3712 | agrees: entries the batch created, not matches |
| only entry | 3653 | changed: queues at apply, row stays `approved` |
| chosen match | 1306, 1317, 1322, 1330, 1341 | agree: §7, when a match needs `m`; rechecks named are after `decide` |
| | 1556, 1562 | agree: definition and the general rule |
| | 1567 | new: the exception |
| | 1770, 1777 | changed or new: the batch includes a kept held match |
| | 1857, 1975 | agree: apply and read-back |
| | 3312 | agrees: proposal, apply, read-back |
| | 3478 | agrees: a changed memo proposes the row again with a new revision |
| | 3669 | agrees: which matches are chosen ones |
| no longer carries | 1780 | changed: the clause does not reach a kept held match |
| same check | 408, 1192, 2477, 2807 | agree: "same checksum", "same checks", Fava's check |
| | 3657 | changed: with §8.2's exception |
| batch is exactly | 1759 | changed in the same sentence, at 1770 |
| identical | 176, 406, 758, 825, 2145, 4037 | agree: runs, files, payments; not entries of a match |
| | 1568, 1572, 1776 | new |
| | 2042, 2065 | agree: closing-balance evidence |
| | 3653 | changed (above) |
| | 3704 | agrees: a create's bound candidates |

I also looked at `marked a`, `omits`, `withdraw` and `not marked`; nothing else contradicts the
exception.

## Rejected

- **Exempting an `unverified` row as a no-op.** It would read more simply in §10.3, but it
  contradicts `v1.md`'s G2, which is out of scope here.
- **Putting the whole rule in §10.3 and §18.1 as well.** The §8.2 rule is about 16 lines; two
  more copies would add about 32 and could drift. Both sections refer to §8.2 instead.
- **Only a pointer to `v1.md`.** Criterion 1 asks for the conditions in 0005 itself.

## Checks

- `engine/nox.sh gate`: all 8 sessions passed (3196 tests passed, 15 deselected). After that run
  only line breaks changed (compared word for word); `typos` and `docs` were run again and passed.
- `git diff --check` is clean, and `gitleaks`, the content scanner of the target's commit hook,
  found nothing in the patch.
- `git diff --name-only`: 0005 and `TM` only. The hunks are in §8.2, §10.3's batch paragraph and
  §18.1's *How a queued row is decided*.

## Refuting the evidence

- **(a) Genuine red?** Yes, for the text check: on the unpatched `HEAD` version
  `grep -c 'identical copies'` prints 0 and "held match" does not occur; patched, it prints 1.
  It shows that the text is there, not that it is right.
- **(b) Production path?** Yes, in the only sense available: the check reads the document that
  changed. There is no code to drive.
- **(c) Fixture includes the fault?** Not applicable: no fixture. I walked these cases through
  the new text instead: C32, C136, C200, C205, C206 and C209, the applied retry, an `unverified`
  row left out, a metadata-only edit, and a settlement row whose count changed.
