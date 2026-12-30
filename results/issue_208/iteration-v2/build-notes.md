# Build notes: issue 208, held-match exception at `decide` (iteration 2)

Base: `origin/main` at `3e067b0`. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`,
`v1.md` is `docs/design/specs/review-file/v1.md`. Files changed: `0005` and
`.oss-scanner/threat_model.md`. There is no test file: the brief names none (docs only), so
C4-verify is expected to report UNVERIFIABLE.

## Changes

| Passage | Base | Patched | Mirrors |
|---|---|---|---|
| §8.2, how candidates are shown: entries with one review fingerprint share a line; `m` on it aborts | `0005:1537-1541` | `0005:1537-1543` | `v1.md:422-437` (R2) |
| §8.2, the exception | `0005:1560-1564` | `0005:1566-1581` | `v1.md:934-963` (G2), `:1008-1064` (R4) |
| §10.3, what the batch is | `0005:1753-1758` | `0005:1770-1779` | `v1.md:1050-1055`, C32 |
| §10.3, both withdrawal clauses | `0005:1758-1762` | `0005:1779-1784` | `v1.md:1008-1013`, C32 |
| §18.1, identical second entry | `0005:3631-3632` | `0005:3653-3654` | `v1.md:959-963`, C32 |
| §18.1, "`decide` runs the same check" | `0005:3634-3635` | `0005:3657-3659` | `v1.md:952-957` |
| §18.1, "must still resolve to exactly one entry" | `0005:3640-3641` | `0005:3664-3666` | `v1.md:959-963` |
| Threat model, chosen match | `.oss-scanner/threat_model.md:864-873` | `:873-876` | as §8.2 |

## The two carry-forward findings

1. **One line per entry, and what is counted.** §8.2 now says that entries with the same review
   fingerprint share one line. The exception says that a match is held also where the line is shared
   with an entry of another identity (C209), and that only entries of the held identity count,
   "whatever else shares the line".
2. **The retry on an applied row.** The conditions are now under "Unless the row is already `applied`
   (below)". "Below" is the unchanged sentence that the same choice seen again is a no-op on an
   applied row, so the `apply`, then same file again, case is accepted (`v1.md:832`, `:948-952`, C14,
   C206). Neither the count nor the fingerprint is checked there either.

## For sign-off: one deliberate difference from the brief's wording

Criterion 1 says that "an edit of any of them (also one that keeps its `autobook-id`)" refuses the
file. That is not true of a hand-written copy: the edit changes its content hash, so it is another
entry, and if one unedited copy is left the held identity still resolves to one entry, no more than
shown. `v1.md:957-959` accepts that file: it refuses "an edit or a deletion that leaves no entry of
it, or an entry of it with another fingerprint". It also follows from the brief's own count rule. The
text therefore names the edits that refuse (one that keeps the `autobook-id`, or edits or deletions
that leave no entry of that identity) and says that an edited hand-written copy is a copy no more.
The literal wording would have made 0005 contradict v1 again.

## Considered and ruled out

- **Reasoning about `unverified` rows in the text.** A row that became `unverified` after the review
  is neither `applied` nor `approved`, so a file that keeps its held match is refused, as in v1 (G2
  requires `approved`; the table's `unverified`/`match` cell records). §10.3's "an `unverified` row
  omitted from the file keeps its match" stays true, since a refused file changes nothing.
- **Only a reference in §10.3, with the withdrawal clauses unchanged** (4 lines fewer): the clauses
  would still say the opposite, which criterion 2 names.
- **Changing v1 (open question 31), "an orphan rebind" in the threat model, the per-candidate `m`:**
  out of scope in the brief.

## Criterion 6: every hit in 0005

Searched on the patched file with whitespace (line breaks) and emphasis marks normalised.
Line numbers are of the patched file.

- `exactly one entry`
  - 1563: the general rule; the exception follows it directly. Agrees.
  - 1580: new text.
  - 1852 (§10.3 step 3): "at proposal, apply, read-back and recovery"; does not name `decide`. Agrees.
  - 3665: changed (§18.1).
  - 3713: an `autobook-id` count for entries this batch created. Unrelated, agrees.
- `only entry`
  - 3653: "at apply, in the read-back and in recovery"; the parenthesis changed. Agrees.
- `chosen match`
  - 1306, 1317, 1322, 1330, 1341 (§7): which matches need `m`, rechecked at apply, read-back and
    recovery. Agree.
  - 1556: definition by `m`; a held match was chosen so by an earlier file. Agrees.
  - 1562, 1566: the rule and the exception.
  - 1770, 1779: changed (§10.3).
  - 1857 (step 3, apply), 1975 (read-back), 3312 (§17: proposal, apply, read-back, refers to §8.2).
    Agree.
  - 3478: a changed memo gives the row a new revision, so an older file is refused before this rule.
    Agrees.
  - 3670: what is never an automatic match. Agrees.
- `no longer carries`
  - 1783: changed.
- `same check`
  - 3657: changed.
  - 408 ("same checksum"), 1192, 2477, 2807 ("same checksum"): other checks. Agree.
- `batch is exactly`
  - 1759: the sentence is extended at 1770-1771.
- `identical`
  - 1568, 1573, 1778: new text. 3653: changed.
  - 176, 406, 758, 825, 2145, 4038: determinism, statement lines, bytes. Unrelated, agree.
  - 2042, 2065: copies against an "unrelated" judgement in the closing-balance check. Agree.
  - 3705: another `autobook-id` is a new candidate; the same view of identity. Agrees.

## Checks

- Gate: `engine/nox.sh gate` on the patched worktree, rc 0. fmt, lint, types, test-3.14 (3196
  passed, 15 deselected), licences, typos (installed, it ran) and docs all succeeded.
- `git diff --name-only`: the two files above. The hunks in 0005 are in §8.2 (two), §10.3's batch
  paragraph and §18.1's *How a queued row is decided*. `git diff --check` is clean.

## Refute your own test

There is no test, so these are answered for the reading checks, which are not a proof of the wording.

- **(a) Genuine red?** Yes for the presence check: `grep -c 'identical copies'` on the base prints
  `0`. On its own it says nothing about correctness.
- **(b) Production path?** Not applicable: no code changes. The gate does not judge the wording.
- **(c) Fixture includes the fault?** By reading, the text was walked through C14, C32, C136, C200,
  C205, C206 and C209, and gives v1's outcome in each.
