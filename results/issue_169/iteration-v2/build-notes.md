# Build notes: issue 169, diagrams agree with 0005 (iteration 2)

Base: `origin/main` at `3e067b0`. `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. Unless marked "base", line
numbers in changed files are in the patched tree. Docs only, three files, no test
file (the brief names none).

## What changed since iteration 1

| Finding | Answer |
|---|---|
| "no other row claims it" reads as entry-wide | `booking-run-sequence.mermaid:71` now scopes the claim to the row's source account, and to its currency where the account has several |
| The gate and the pairing lost their ledger input | `c4-container.mermaid:54-55`: `reader -->\|"coa, existing"\| fxgate` and `reader -->\|"existing"\| pair` |
| Step 1 gave the gate two outcomes for the whole file only | `06-runtime-view.md:393-398` now also gives the per-row outcomes |
| Criterion 4 not confirmed by the reviewer | Both final diagrams rendered here (below). The reviewer's sandbox could not start Chrome, so one look at sign-off is still useful |

The rest of iteration 1 is kept: the findings did not dispute it.

## Changes, each beside the 0005 text it follows

### 1. `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71` (step 6)

Added after "still the only candidate" (`<br/>` removed):

> (a chosen match instead: still one entry that passes the match predicate, no
> other row of its source account claims it (in its currency, if that account has
> several), same review fingerprint as shown, other candidates may remain),
> trade-screen rows by the counts of 0005 §18.1

- 0005 §10.3 step 6 (`:1951-1956`): "must still find exactly one candidate, and it
  must be the row's `matched_entry` (for a chosen match, §8.2: the chosen-match
  conditions instead; other candidates may remain). For a row the trade screens of
  §18.1 govern, the counts of §18.1 apply".
- 0005 §8.2 (`:1560-1564`): "must resolve to exactly one entry that passes the match
  predicate, is unclaimed by another row and still has the review fingerprint the
  review showed [...] other candidates may remain."
- Scope of the claim, 0005 §8.2 (`:1488-1491`): "Claims are per source account — and,
  on a source account whose statements carry more than one currency, per account and
  currency of the movement (§7), in candidate selection, chosen-match validation and
  the closing-balance candidate check alike." The same in §7 (`:1347-1350`).

### 2. `docs/design/architecture/diagrams/c4-container.mermaid`

Drawn order: normaliser, Correlator: match_existing search, bill matcher, classifier,
FX-leg gate, Correlator: transfer pairing, disposition, batch gate, staging.

| Line | Change | 0005 sentence |
|---|---|---|
| `:16` | The Correlator node keeps the search and the payment providers | `:1313` "An early `match_existing` result is **provisional** until this gate has run" |
| `:20` | New node "FX-leg gate" | `:1265` "The gate runs once the row's postings are known, after classification". `:1314-1315` "applied both to the matched entry's postings and to the postings the row's rule or classifier proposes". `:1249-1250` "a row they put out of scope or queue is never chosen as the canonical side" |
| `:21` | New node "Correlator: transfer pairing" | `:1361` "The reservation belongs to the **side the pairing keeps**." |
| `:43` | `cls --> fxgate --> pair --> disp` | as above, and `06-runtime-view.md:41` |
| `:54` | `coa` and `existing` into the gate | `:1224-1225` "Its `open` directive decides" (`coa`, §4.4 `:303`). `:1314` "the matched entry's postings" (`existing`, §4.4 `:304-306`) |
| `:55` | `existing` into the pairing | `:1377-1386`, a booked side whose amount differs is "checked **amount-independently** [...] against booked entries". Its raw material is in `existing` (§4.4, `:304`) |

`reader -->|"existing"| corr` (`:53`) is unchanged and points at the search. The two new
edges replace what the old single node received through it, plus the `coa` that chapter 6
step 1 says the gate uses.

### 3. `docs/design/architecture/06-runtime-view.md:370-374` (§6.5 intro) and `:389-400` (step 1)

Order in the intro: lock, recovery and pre-image check, strict parse, version gate and
current review, step 1 read, FX-leg gate on the snapshot, decisions recorded, steps 2 to 8.

- 0005 §10.3 (`:1725-1728`): "then takes the writer lock (§10.6), then recovers any
  journal and checks the kept pre-images (§10.4, §10.6), and only then parses the review
  file and records decisions. Before it records any decision it checks the **version
  gate**".
- 0005 §7 (`:1267-1269`): "once more at apply on the step 1 snapshot (§10.3), the ledger
  the batch is written against — before any decision of the file is recorded".

The brief's list for criterion 3 does not name the version gate. 0005 puts it before the
recording and the diagram already draws it there (`booking-run-sequence.mermaid:56`), so
the intro names it.

Step 1:

- The hand-over of `coa` and `existing` with every file's SHA-256: 0005 §4.4 (`:303-306`),
  "Every loaded file with its SHA-256."
- File refused, exit 5: 0005 §7 (`:1278-1281`), "A row with any typed-over posting that the
  gate excludes [...] aborts the parse [...] a file with such a row records no decision."
- Row left out: 0005 §7 (`:1273-1276`), "a row none of whose postings was typed over and
  that the gate now excludes [...] is left out and reported, and the rest of the batch
  goes on".
- Row queued: 0005 §7 (`:1237-1241`), a result "that only the saved postings produce
  ("destination currency unknown" from an edit) queues the row with the edit preserved".
- Per-leg results in `apply-in`: 0005 §4.4 (`:307`).

The step 1 text covers the outcomes of a changed gate result, not every case of §7. One
not spelled out: `a` on a "possible FX leg" row with the account unchanged also aborts
(`:1293-1297`).

I found no 0005 sentence that contradicts the mid-apply return. The diagram's message at
`:60` is unchanged and says the same as the text.

## Left alone, for you to know

- `booking-run-sequence.mermaid:61` still says only "a refusal is exit 5, nothing
  recorded". That is true of a refused file, but it does not show the per-row outcomes.
  The brief puts other messages out of scope, so I did not change it.
- Chapter 5's Writer row (`docs/design/architecture/05-building-block-view.md:2254`) does
  not say that the read hands anything back. This is the follow-up the brief names, for
  #37 and #38.

## Criteria results

1. `grep -c 'still the only candidate'` prints `1`. The line is `:71`, and it names both
   exceptions, which the criterion allows.
2. `grep -cE 'corr --> docs --> cls --> disp'` prints `0` (base: `1`).
3. By reading, see above.
4. Both diagrams render, `mmdc` exit 0, with the headless shell below and not with the
   brief's Chrome.
5. `git diff --name-only` lists only the two diagrams and `06-runtime-view.md`.
6. `nox -s gate` passes on the final tree: 3196 passed, 15 deselected, all sessions
   successful.

`git diff --check` is clean. I ran `gitleaks stdin` on the patch, not the pre-commit hook
itself, because nothing was staged or committed.

## Rendering

With the brief's config, `/usr/bin/google-chrome` does not start in the build sandbox
(`mmdc` exits 1 for both files):

```
Error: Failed to launch the browser process:  Code: null
open /home/eddie/.config/google-chrome/Crash Reports/settings.dat: Read-only file system (30)
```

I used the headless shell already in the local cache. Nothing was downloaded:

```json
{"executablePath":"/home/eddie/.cache/puppeteer/chrome-headless-shell/linux-151.0.7922.47/chrome-headless-shell-linux64/chrome-headless-shell","args":["--no-sandbox"]}
```

I looked at PNG renders of both. The step 6 message (14 lines) is fully visible inside the
Autobook box; as with its neighbours, the Staging lifeline runs through the text. The
container flow reads top to bottom, with both new edges visible. The renders and helper
files (`render/`, `pptr*.json`, `edit*.py`, `gate.log`) are in the Do output directory, not
in the patch.

## Refuting the checks

No test exists to refute, so C4-verify is expected to report UNVERIFIABLE (exit 77).

- (a) Genuine red? There is no test, only the greps. On the base files both print `1`, and
  the step 6 line names no exception. After the patch, criterion 1's grep still prints `1`,
  so only reading shows that fix. Neither grep is evidence on its own.
- (b) Production path? Not applicable, no code changes. The render ran the real Mermaid
  renderer on the changed files.
- (c) Fixture includes the fault? Not applicable, no fixture.
