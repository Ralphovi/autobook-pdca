# Build notes: issue 208 / held-match-exception-at-decide

Base: `origin/main` at `3e067b0`. Docs only. No test file, as the brief says.

## Read this first: two places where the wording differs from the brief

The brief's words would have made 0005 disagree with `v1.md`. I followed `v1.md`.

1. **"An edit of any of them refuses the file" (criterion 1) is not true for hand-written
   copies.** A hand-written entry's identity is its content hash. With Q and one copy,
   editing one of them leaves one entry of the held identity, with the held fingerprint.
   `v1.md:952-959` (G2) accepts that: it refuses "an edit or a deletion that leaves no entry
   of it". C200 (`v1.md:2323`) removes the copy before it edits Q.
   The patch says: "an edit of any of them that keeps its `autobook-id`, or an edit or a
   deletion that leaves none of them refuses the file".
2. **"Held, because it shows the entry on one line with an identical copy" is too narrow.**
   A match is also held where the identical entry on the line has another identity (C209,
   `v1.md:2327`; C18, `v1.md:2196`; "identical entry" at `v1.md:1008-1009`, `:1036-1038`).
   Defining "held" by a same-identity copy would leave C209's match out of the exception,
   and §10.3 would then withdraw it. The patch says "with an identical entry, such as a copy
   of it". "Copy" keeps the brief's sense (same identity and fingerprint) where it counts.

If you want the brief's literal rule in item 1, that is a change to `v1.md` G2, not only
to 0005.

## Changes (base line numbers) and the `v1.md` rule each mirrors

`docs/design/proposals/draft/0005-beancount-ledger.md`

| Base | Change | Mirrors |
|---|---|---|
| after `:1564` (§8.2) | new paragraph naming the exception | see below |
| | held: identical entry on the line, no line can carry `m` | `v1.md:1008-1013`, `:1036-1045` |
| | row unchanged or left out keeps the match, same choice seen again | `:1011-1012`, `:1048-1052`; open question 31 `:2560-2562` |
| | row still `approved` with the match, else exit 5 | `:941-946`, `:1061-1064`, C205 `:2325` |
| | identity resolves to at least one, no more than shown, each with the fingerprint | `:950-956`, `:1052-1055` |
| | further copy, edit or deletion refuses (exit 5) | `:957-959`, C32 `:2207`, C136 `:2303`, C200 `:2323` |
| | exactly one still at apply, read-back, recovery, `resolve` | `:959-962` |
| `:1754-1758` (§10.3) | the batch includes a held match; `apply` queues it while a copy exists | C32 `:2207`, `:961-962` |
| `:1762-1766` (§10.3) | neither withdrawal clause withdraws a kept held match | `:1048-1051`, `:2560-2580` |
| `:3632` (§18.1) | the second entry queues the row at apply; it stays `approved` | `:961-962`, `:2578-2580` |
| `:3635-3636` (§18.1) | "`decide` runs the same check" excepts a held match by reference to §8.2 | `:959-960` |
| `:3641` (§18.1) | "exactly one entry (§8.2)" excepts a held match at `decide` | `:959-960` |

`.oss-scanner/threat_model.md:873`: one sentence at the end of the chosen-match item
(same rule, `v1.md:950-960`).

"A stored approval is never a substitute for the file being applied" is unchanged. The new
sentence before it says the file's header names the review that recorded the match as held,
so it is the file that decides.

## Criterion 6: search of 0005 (patched line numbers, terms split over lines included)

Terms: `exactly one entry`, `only entry`, `chosen match` (and `chosen-match`),
`no longer carries`, `same check`, `batch is exactly`, `identical`.

| Line | Term | Verdict |
|---|---|---|
| 176 | identical | agrees (unrelated: same result on every run) |
| 406 | identical | agrees (unrelated: converter re-run) |
| 408-409 | same check(sum) | agrees (unrelated: converter checksum) |
| 758 | identical | agrees (unrelated: admission, two identical payments) |
| 825 | identical | agrees (unrelated: synthesised line IDs) |
| 1192 | same check(s) | agrees (unrelated to matching) |
| 1306 | chosen match | agrees (§7: rechecked at apply, read-back, recovery; says nothing about `decide`) |
| 1317, 1322, 1330, 1341 | chosen match | agrees (how a match comes to need `m`) |
| 1490 | chosen-match | agrees (claims per account; the exception keeps the claim check) |
| 1554 | chosen match | agrees (`m` on a candidate line; a held match has no `m`) |
| 1560-1561 | chosen match, exactly one entry | agrees: the rule, followed by the new exception |
| 1566, 1567, 1573, 1579 | new text | the exception |
| 1759 | batch is exactly | **changed** (the sentence now includes held, at 1770-1771) |
| 1770 | chosen match | **changed** |
| 1780 | no longer carries | **changed** (followed by the held-match sentence) |
| 1852 | exactly one entry | agrees (accepting a match at proposal, apply, read-back, recovery; `decide` not listed) |
| 1857 | chosen match | agrees (§10.3 step 3, apply) |
| 1975-1976 | chosen match / chosen-match | agrees (read-back) |
| 2042, 2065 | identical | agrees (step 7: an added copy defers the assertion) |
| 2145 | identical | agrees (unrelated: two payments) |
| 2477 | same check | agrees (unrelated: Fava's save check) |
| 2807 | same check(sum) | agrees (unrelated: admission) |
| 3312-3314 | chosen match | agrees (§17: the search at proposal, apply, read-back; defers to §8.2) |
| 3478 | chosen match | agrees (a changed memo re-proposes with a new revision, so an old held-match file is refused) |
| 3653 | only entry, identical | **changed** |
| 3657 | same check | **changed** |
| 3659 | identical | new text |
| 3665 | exactly one entry | **changed** |
| 3670 | chosen match | agrees (how a row becomes a chosen match) |
| 3705 | identical | agrees (step-7 evidence counts) |
| 3713-3714 | exactly one entry | agrees (S1 trade entry left out of the closing-balance check) |
| 4038 | byte-identical | agrees (unrelated) |

I also read the hits for `decide`, `withdraw`, `omits` and `left out`. None states the
opposite. §8.2's *A matched entry that changes* describes what apply does with an edited
entry and does not say that `decide` accepts one.

In the threat model, `:879-881` (exactly one entry at proposal, apply, read-back, recovery)
and the severity item near `:1208-1212` (a matched row **applied** although its identity
resolves to more than one entry) do not mention `decide`, so they agree.

## Ruled out

- Editing the `decide` / apply list inside the §8.2 sentence (dropping "at `decide`"): that
  would relax `decide` for every chosen match, not only held ones.
- Restating G2 in full in 0005: the brief wants a sentence or two per passage. The §8.2
  paragraph is longer than that because criterion 1 lists five conditions.
- `v1.md`, code, "an orphan rebind" in the same threat-model item: out of scope.

## Checks

- Gate: `engine/nox.sh gate` with `PDCA_WORKTREE` set. Exit 0, sessions fmt, lint, types,
  test-3.14 (3196 passed, 15 `live_paperless` deselected), licences, typos, docs. None
  skipped.
- `git diff --name-only`: the two files of criterion 5 only. `git diff --check` is clean.
- Commit hooks: the target's pre-commit config holds only the secret guard (local-file
  names and gitleaks), with no formatter or Markdown linter. I did not run it, because I
  made no commit.
- `patch.diff` reverse-applies cleanly to the patched worktree.

## Refuting the evidence (no test file, so answered for the brief's falsifiability check)

- **(a) Genuine red?** `grep -c 'identical copies'` on 0005 prints 0 on `HEAD` and 2
  patched. §8.2 has 0 lines with the word "held" on `HEAD` and 2 patched. This shows only
  that the text is there, not that it is correct.
- **(b) Production path?** Not applicable: no code changes. The checked files are the ones
  the patch changes.
- **(c) Fixture includes the fault?** Not applicable: no fixture. Correctness rests on
  reading the text against `v1.md`, which is the reviewer's and your part. C4-verify is
  expected to report UNVERIFIABLE (exit 77).
