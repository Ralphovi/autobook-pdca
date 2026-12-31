# Build notes: issue 169, diagrams agree with 0005

Base: `origin/main` at `3e067b0`. `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. Line numbers below are in
the patched tree. Docs only, three files, no test file (the brief names none).

## Changes, each beside the 0005 text it follows

### 1. `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71` (step 6)

Changed line, added part (`<br/>` removed):

> every matched entry still the only candidate (a chosen match instead: still
> passes the match predicate, no other row claims it, same review fingerprint
> as shown, other candidates may remain), trade-screen rows by the counts of
> 0005 §18.1

0005 §10.3 step 6 (`:1951-1956`):

> Its search, run again on the reloaded ledger, must still find exactly one
> candidate, and it must be the row's `matched_entry` (for a chosen match, §8.2:
> the chosen-match conditions instead; other candidates may remain). For a row
> the trade screens of §18.1 govern, the counts of §18.1 apply

0005 §8.2 (`:1560-1564`):

> A chosen match's recorded identity must resolve to exactly one entry that
> passes the match predicate, is unclaimed by another row and still has the
> review fingerprint the review showed, [...] in the read-back [...]; other
> candidates may remain.

"Resolves to exactly one entry" is not spelled out in the message. The brief
lists the three conditions, and the message follows that list.

### 2. `docs/design/architecture/diagrams/c4-container.mermaid:16,20,21,43`

The one Correlator node is now two, with the FX-leg gate between classifier and
pairing:

`normaliser → Correlator: match_existing search → Bill matcher → Classifier →
FX-leg gate → Correlator: transfer pairing → Disposition → Batch gate → staging`

| Line | Changed text | 0005 sentence |
|---|---|---|
| `:16` | "Correlator: match_existing search (in the source account, provisional until the FX-leg gate; payment providers per mode)" | `:1140` "Runs **before** classification. Every transfer line first goes through a `match_existing` search in its own source account." `:1313` "An early `match_existing` result is **provisional** until this gate has run". `:1406` "**Payment providers** follow their configured `mode`" |
| `:20` | "FX-leg gate (on the proposed postings and a match's; decides who may be paired)" | `:1265` "The gate runs once the row's postings are known, after classification". `:1314-1315` "the gate is applied both to the matched entry's postings and to the postings the row's rule or classifier proposes". `:1249-1250` "a row they put out of scope or queue is never chosen as the canonical side" |
| `:21` | "Correlator: transfer pairing (side choice and reservations, incl. transfers_pending)" | `:1147` "**Both sides are classified first**". `:1361` "The reservation belongs to the **side the pairing keeps**." |
| `:43` | `... --> cls --> fxgate --> pair --> disp --> ...` | the same, and `06-runtime-view.md:41` |

`reader -->|"existing"| corr` (`:53`) is unchanged and still points at the part
that searches.

I did not add a `coa` edge into the new gate node. The gate reads `open`
directives, but the old diagram drew no such edge into the Correlator either,
and the brief limits changes to what the changed flow needs. A possible
follow-up if you want it drawn.

### 3. `docs/design/architecture/06-runtime-view.md:370-374` (§6.5 intro) and `:389-395` (step 1)

Intro, order now: lock, recovery and pre-image check, strict parse, version gate
and current review, step 1 read, FX-leg gate on the snapshot, record decisions,
steps 2 to 8.

- 0005 §10.3 (`:1725-1727`): "then takes the writer lock (§10.6), then recovers
  any journal and checks the kept pre-images (§10.4, §10.6), and only then
  parses the review file and records decisions. Before it records any decision
  it checks the **version gate** (§9.3) again"
- 0005 §7 (`:1266-1269`): "once more at apply on the step 1 snapshot (§10.3), the
  ledger the batch is written against — before any decision of the file is
  recorded, so a refusal there (exit 5) changes nothing in staging."

The brief's list for criterion 3 does not name the version gate. I added it
because 0005 puts it before the recording and the diagram already draws it
there (`booking-run-sequence.mermaid:56`). Leaving it out would have kept text
and diagram different.

Step 1:

- "hands the commands the `coa` and `existing` contracts, `existing` with every
  loaded file's SHA-256": 0005 §4.4 (`:303-304`), "`coa` | Per account: [...]"
  and "Every loaded file with its SHA-256."
- "a refusal there is exit code 5, with nothing recorded": `:1266-1269` above.
- "the writer gets the gate's per-leg results in `apply-in`": `:307`, "the
  per-leg FX gate results and the gate's inputs (§7)".
- "the ledger's text stays in the ledger package": the boundary rule, and the
  diagram's message (`booking-run-sequence.mermaid:60`), which is unchanged.

I found no 0005 sentence that contradicts the mid-apply return.

## Follow-up, not edited (out of scope)

Chapter 5's Writer row (`docs/design/architecture/05-building-block-view.md:2254`)
lists apply's work from "(1) *read*" to the end. It does not say that the read
hands anything back. #37 and #38 rewrite it when they build the writer.

## Criteria results

1. `grep -c 'still the only candidate'` prints `1` (base: `1`). The line found
   is `:71`, which now names both exceptions, as the criterion allows.
2. `grep -cE 'corr --> docs --> cls --> disp'` prints `0` (base: `1`).
3. Judged by reading, see above.
4. `mmdc -q -p <config> -i <file> -o <file>.svg` exits 0 for both (mermaid-cli).
5. `git diff --name-only` lists the two diagrams and `06-runtime-view.md`.
6. `nox -s gate` passes on the final tree (3196 passed, 15 deselected; fmt,
   lint, types, licences, typos, docs all succeed).

Also: `git diff --check` is clean, and `gitleaks stdin` on the diff finds no
leaks (the repo's pre-commit hook is a secret guard). I did not run the hook
itself, because nothing was staged or committed.

## Rendering: one difference from the brief's config

`/usr/bin/google-chrome` did not start in the build sandbox:

```
open /home/eddie/.config/google-chrome/Crash Reports/settings.dat: Read-only file system (30)
FATAL:chrome/browser/process_singleton_posix.cc:297] Check failed: . socket() failed: Operation not permitted (1)
```

I used the headless shell already in the local cache (nothing downloaded):

```json
{"executablePath":"/home/eddie/.cache/puppeteer/chrome-headless-shell/linux-151.0.7922.47/chrome-headless-shell-linux64/chrome-headless-shell","args":["--no-sandbox"]}
```

I also looked at PNG renders of both diagrams. The longer step 6 message stays
inside the Autobook box, and the new c4 chain reads top to bottom. The renders
are in `render/` in the Do output directory, not in the patch.

One stray file: my first render attempt wrote `pptr.json` to `$TMPDIR`
(`/tmp/claude-1000/pptr.json`), outside the two roots. It holds only the Chrome
path and flag. I left it there.

## Refuting the checks

There is no test to refute: the patch changes `docs/` only, and the brief names
no test file. C4-verify is expected to report UNVERIFIABLE (exit 77).

- (a) Genuine red? Run on the base files (`git show HEAD:<file>`, which leaves
  the worktree as it is): C1 = `1`, and the line (`:71`) names no exception;
  C2 = `1`; step 1 (`06-runtime-view.md:380-385` on the base) says nothing about
  a return. As the brief says, neither grep is evidence on its own.
- (b) Production path? Not applicable, no code changes. The render check does
  run the real Mermaid renderer on the changed files.
- (c) Fixture includes the fault? Not applicable, no fixture.

Whether the pictures say the right thing (criteria 1 to 3) is for the reviewer
and the sign-off, by reading.
