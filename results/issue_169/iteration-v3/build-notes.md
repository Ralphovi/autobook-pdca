# Build notes: issue 169, diagrams agree with 0005 (iteration 3)

Base: `origin/main` at `3e067b0`. `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. Line numbers in changed files are
in the patched tree. Docs only, three files. No test file, because the brief names none.

## What changed since iteration 2

| Finding | Answer |
|---|---|
| A matched identity must be unique in the whole ledger | `booking-run-sequence.mermaid:71` now says "every matched row's recorded identity on just one entry in the whole ledger". It stands before the chosen-match exception, because 0005 asks it of ordinary and chosen matches alike |
| Step 1 left out a gate result that changed without excluding the row | `06-runtime-view.md:389-404`: a row is left out if its result on the proposed postings is not the one the review showed, "whether the gate now excludes it or only finds its destination currency unknown" |
| Renders not confirmed by the reviewer | Rendered again here, exit 0, see *Rendering* |

I also added the second case that refuses the whole file (`a` on an unchanged "possible FX
leg" row, 0005 `:1293-1297`). Iteration 2 had left it out of the text. The passage now names
0005 §7 as the rule, so it does not read as a second definition.

The rest of iteration 2 is kept, including the answers to iteration 1: the claim scoped to
the source account and currency, and the reader edges into the gate and the pairing.

## Changes, each beside the 0005 text it follows

### 1. `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71` (step 6)

New text after "exactly once as approved" (`<br/>` removed):

> every matched row's recorded identity on just one entry in the whole ledger, that entry
> still the only candidate (a chosen match instead: it still passes the match predicate, no
> other row of its source account claims it (in its currency, if that account has several),
> same review fingerprint as shown, other candidates may remain), trade-screen rows by the
> counts of 0005 §18.1

- Identity, 0005 §10.3 step 3 (`:1829-1832`): "to **accept** the match, its canonical
  identity must also resolve to exactly one entry in the whole ledger (not just the
  window), at proposal, apply, read-back and recovery alike". For a chosen match also
  §18.1 (`:3630-3631`): "be the only entry with that identity".
- Candidate, chosen match and trade screens, 0005 §10.3 step 6 (`:1951-1956`): "must still
  find exactly one candidate, and it must be the row's `matched_entry` (for a chosen
  match, §8.2: the chosen-match conditions instead; other candidates may remain). For a
  row the trade screens of §18.1 govern, the counts of §18.1 apply".
- Chosen-match conditions, 0005 §8.2 (`:1560-1564`): "exactly one entry that passes the
  match predicate, is unclaimed by another row and still has the review fingerprint the
  review showed [...] other candidates may remain."
- Scope of a claim, 0005 §8.2 (`:1488-1491`): "Claims are per source account — and, on a
  source account whose statements carry more than one currency, per account **and
  currency** of the movement".

### 2. `docs/design/architecture/diagrams/c4-container.mermaid`

Drawn order: normaliser, match_existing search, bill matcher, classifier, FX-leg gate,
transfer pairing, disposition, batch gate, staging.

| Line | Change | 0005 passage |
|---|---|---|
| `:16` | The Correlator node keeps the search and the payment providers | `:1313` "An early `match_existing` result is **provisional** until this gate has run" |
| `:20` | New node "FX-leg gate" | `:1265` "The gate runs once the row's postings are known, after classification"; `:1314-1315` "applied both to the matched entry's postings and to the postings the row's rule or classifier proposes"; `:1249-1250` "a row they put out of scope or queue is never chosen as the canonical side" |
| `:21` | New node "Correlator: transfer pairing" | `:1361` "The reservation belongs to the **side the pairing keeps**." |
| `:43` | `cls --> fxgate --> pair --> disp` | as above, and `06-runtime-view.md:41` |
| `:54` | `coa` and `existing` into the gate | `:1224-1225` "Its `open` directive decides" (`coa`, `:303`); `:1314` "the matched entry's postings" (`existing`, `:304`) |
| `:55` | `existing` into the pairing | `:1377-1386`, the amount-independent check "against booked entries"; its raw material is in `existing` (`:304`) |

`reader -->|"existing"| corr` (`:53`) is unchanged and points at the search.

### 3. `docs/design/architecture/06-runtime-view.md:370-374` (§6.5 intro) and `:389-404` (step 1)

Intro order: lock, recovery and pre-image check, strict parse, version gate and current
review, step 1 read, FX-leg gate on the snapshot, decisions recorded, steps 2 to 8.

- 0005 §10.3 (`:1725-1728`): "then takes the writer lock (§10.6), then recovers any
  journal and checks the kept pre-images (§10.4, §10.6), and only then parses the review
  file and records decisions. Before it records any decision it checks the **version
  gate**". The brief's order does not name the version gate. I named it because 0005 and
  the diagram (`booking-run-sequence.mermaid:56`) both put it here.
- 0005 §7 (`:1267-1269`): "once more at apply on the step 1 snapshot (§10.3), the ledger
  the batch is written against — before any decision of the file is recorded".

Step 1:

| Text | 0005 passage |
|---|---|
| hands over `coa` and `existing`, with every file's SHA-256 | §4.4 `:303-306` "Every loaded file with its SHA-256." |
| file refused: typed-over posting, row excluded | §7 `:1278-1281` "A row with any typed-over posting that the gate excludes [...] aborts the parse" |
| file refused: `a` on an unchanged "possible FX leg" row | §7 `:1293-1297` "`a` on it with the account unchanged aborts the parse (exit 5)" |
| row left out: result is not the one the review showed | §7 `:1234-1237` "a result that differs from the one the review showed leaves the row out, reported, until a new review shows it"; `:1273-1276` for an exclusion |
| "destination currency unknown" is a result, not an exclusion | §7 `:1227-1229` "no currency (any allowed) or several including the line's, and the row is queued" |
| row queued with the edit kept | §7 `:1237-1241` a result "that only the saved postings produce [...] queues the row with the edit preserved" |
| per-leg results in `apply-in` | §4.4 `:307` |

I found no 0005 sentence that contradicts the mid-apply return. The diagram's message at
`:60` is unchanged and says the same as the text.

## Left alone, for you to know

- **Open question from the last review, for you.** The strict parse needs some ledger facts
  too: whether a typed account is open, and the match predicate for an `m` (0005
  `:1554-1557`). The brief fixes "parse, then step 1's read", and the diagram already drew
  it so. I kept that order. Whether 0005 should say where those checks fall is your call.
- `booking-run-sequence.mermaid:61` still says only "a refusal is exit 5, nothing
  recorded". That is true for a refused file, but it does not show the per-row outcomes.
  The brief puts other messages out of scope.
- `06-runtime-view.md` step 6 does not state the whole-ledger identity rule either. The
  brief limits this file to the §6.5 intro and step 1.
- Chapter 5's Writer row (`docs/design/architecture/05-building-block-view.md:2254`) does
  not say that the read hands anything back. This is the follow-up the brief names, for
  #37 and #38.

## Criteria results

1. `grep -c 'still the only candidate'` prints `1`: line `:71`, which names both
   exceptions, as the criterion allows.
2. `grep -cE 'corr --> docs --> cls --> disp'` prints `0` (base: `1`).
3. By reading, see above.
4. Both diagrams render, `mmdc` exit 0, with the headless shell below and not with the
   brief's Chrome.
5. `git diff --name-only` lists only the two diagrams and `06-runtime-view.md`.
6. `nox -s gate`: passes on the final tree (3196 passed, 15 deselected, all sessions successful).

`git diff --check` is clean and `gitleaks stdin` finds nothing in the patch. I did not run
the pre-commit hook itself, because nothing was staged or committed.

## Rendering

With the brief's config, `/usr/bin/google-chrome` does not start in the build sandbox
(`mmdc` exits 1 for both files):

```
FATAL:chrome/browser/process_singleton_posix.cc:297] Check failed: . socket() failed: Operation not permitted (1)
```

The headless shell already in the local cache does start. Nothing was downloaded:

```json
{"executablePath":"/home/eddie/.cache/puppeteer/chrome-headless-shell/linux-151.0.7922.47/chrome-headless-shell-linux64/chrome-headless-shell","args":["--no-sandbox"]}
```

I looked at PNG renders of both. The step 6 message is 16 lines long and fully visible
inside the Autobook box. The Staging lifeline runs through its longer lines, as it does
through step 7's. The container flow reads top to bottom, and the edges into the gate and
the pairing are visible. The renders are in `render/` in the Do output directory, not in
the patch. The reviewer's sandbox could not start a browser, so a look at sign-off is
still useful.

## Refuting the checks

No test exists to refute, so C4-verify is expected to report UNVERIFIABLE (exit 77).

- (a) Genuine red? There is no test, only the greps. On the base both print `1`, and the
  step 6 line names no exception. After the patch criterion 1's grep still prints `1`, so
  only reading shows that fix.
- (b) Production path? Not applicable, no code changes. The render ran the real Mermaid
  renderer on the changed files.
- (c) Fixture includes the fault? Not applicable, no fixture.
