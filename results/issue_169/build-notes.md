# Build notes: issue 169, diagrams agree with 0005 (iteration 4)

Base: `origin/main` at `3e067b0`. `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. Line numbers of the three changed
files are in the patched tree. Docs only, three files. There is no test file, because the
brief names none.

## What changed since iteration 3

The round 3 finding was right. The new text let `apply` record the decisions after the
FX-leg gate alone, without the checks that need the ledger. Now:

- **Intro** (`06-runtime-view.md:370-375`): the base's "does what `decide` does" is back,
  because 0005 §4.2 (`:248`) defines `apply` that way. The order follows it, and names the
  check of the saved decisions between the gate and the recording.
- **Step 1** (`:390-405`): the returned contracts serve the gate and the checks of the
  saved decisions. Both failing cases of the finding are in the text as refusals of the
  whole file: the edited entry of a chosen match, and the closed destination of an
  ordinary created row.
- **No full list of outcomes any more.** Rounds 1 to 3 each found a case missing from such
  a list. The text now gives the two kinds of result, with examples, and names the sections
  of 0005 that decide. A full list would copy at least nine rules into chapter 6
  (`:1235`, `:1239`, `:1274`, `:1278`, `:1296`, `:1554`, `:3049`, `:3475`, `:3636`), and
  the copy could go stale: #206 and #208 also edit 0005.

I also shortened the step 6 message (same conditions, no nested parentheses). The container
diagram is the same as in iteration 3.

## The changes, beside the 0005 text they follow

### 1. `diagrams/booking-run-sequence.mermaid:71`, step 6

| New text (`<br/>` removed) | 0005 |
|---|---|
| "every matched entry still the only candidate" (unchanged) | §10.3 step 6, `:1952-1953`: "must still find exactly one candidate, and it must be the row's `matched_entry`" |
| "(a chosen match: still passes the match predicate, still has the review fingerprint shown, [...] other candidates may remain)" | `:1953-1955`: "for a chosen match, §8.2: the chosen-match conditions instead; other candidates may remain"; §8.2, `:1560-1564`: "passes the match predicate, is unclaimed by another row and still has the review fingerprint the review showed" |
| "no other row of its source account and currency claims it" | §8.2, `:1488-1490`: "Claims are per source account — and, on a source account whose statements carry more than one currency, per account **and currency**" |
| "and, chosen or not, the only entry in the whole ledger with its identity" | §10.3 step 3, `:1829-1832`: "must also resolve to exactly one entry in the whole ledger (not just the window), at proposal, apply, read-back and recovery alike"; for a chosen match also §18.1, `:3630-3631` |
| "trade-screen rows by the counts of 0005 §18.1" | `:1955-1956`: "For a row the trade screens of §18.1 govern, the counts of §18.1 apply" |

### 2. `diagrams/c4-container.mermaid`

| Line | Change | 0005 |
|---|---|---|
| `:16` | The first Correlator node keeps the search and the payment providers | `:1313` "An early `match_existing` result is **provisional** until this gate has run" |
| `:20` | New node "FX-leg gate" | `:1265` "The gate runs once the row's postings are known, after classification"; `:1314-1315` "applied both to the matched entry's postings and to the postings the row's rule or classifier proposes"; `:1249-1250` "a row they put out of scope or queue is never chosen as the canonical side" |
| `:21` | New node "Correlator: transfer pairing" | `:1361` "The reservation belongs to the **side the pairing keeps**" |
| `:43` | `cls --> fxgate --> pair --> disp` | as above; also `06-runtime-view.md:41` |
| `:54` | `coa` and `existing` into the gate | `:1224-1225` "Its `open` directive decides" (`coa`, `:303`); the matched entry's postings (`existing`, `:304`) |
| `:55` | `existing` into the pairing | `:1377-1386`: "also checked **amount-independently** [...] against booked entries" (`existing`, `:304`) |

`reader -->|"existing"| corr` (`:53`) is unchanged and points at the search.

### 3. `06-runtime-view.md`, §6.5 intro (`:370-375`) and step 1 (`:390-405`)

| New text | 0005 |
|---|---|
| "does what `decide` does [...]. The remaining steps book the approved rows" | §4.2, `:248`: "`decide`, then book the approved rows: write, read back, assert" |
| strict parse, version gate, current review | §10.3, `:1725-1732`: "only then parses the review file and records decisions. Before it records any decision it checks the **version gate** [...] **The file must be the current review.**" |
| "runs the FX-leg gate once more on that snapshot", before any decision is recorded | §7, `:1267-1269`: "once more at apply on the step 1 snapshot (§10.3), the ledger the batch is written against — before any decision of the file is recorded" |
| the gate first, then the saved decisions | §7, `:1277`: "the gate is decided before §12's currency check" |
| returns `coa` and `existing`, with every file's SHA-256 | §4.4, `:303-306`: "Every loaded file with its SHA-256." |
| "the ledger's text stays in the ledger package" | §17, `:3282-3283`: "Nothing outside the ledger package parses ledger text." |
| "a created row's accounts (§12)" | `:2985-2986`: "checks each account against the live chart of accounts: open on the row's date, currency allowed" |
| "a chosen match (§8.2, §18.1)" | `:1554-1557`: "runs the predicate again on the loaded ledger [...] otherwise the parse aborts (exit 5) and nothing is recorded" |
| `apply-in` with the gate's results and every other check input | §4.4, `:307` |
| refused: the entry of a chosen match was edited | §18.1, `:3635-3636`: "a candidate edited since the review aborts the parse" |
| refused: an ordinary created row's destination is not open | §12, `:3049-3054`. "Ordinary", because a trade line's untouched clearing account only queues its row (`:3478`) |
| left out: the gate result is not the one shown | §7, `:1235-1237` and `:1274-1276`. "Created", because a changed result on a matched entry queues the row instead (`:1323-1328`) |

I found no 0005 sentence that contradicts the mid-apply return. The diagram's own message
(`booking-run-sequence.mermaid:60`) is unchanged and says the same as the text.

## Left alone, for you to know

- **Where the ledger checks fall.** 0005 counts them as part of "the parse". The brief and
  the diagram put the parse before step 1's read. The text places them after the read,
  since they need it. 0005 does not say where in `apply` they run, so you may want to
  settle it there.
- `booking-run-sequence.mermaid:61` still shows only the gate between the return and the
  recording: not the check of the saved decisions, and not that some results hold back
  single rows. The brief puts other messages out of scope.
- `06-runtime-view.md` step 6 does not state the whole-ledger identity rule that the
  diagram now shows. Only the §6.5 intro and step 1 are in scope.
- Chapter 5's Writer row (`05-building-block-view.md:2254`) does not say that the read
  hands anything back. This is the follow-up the brief names, for #37 and #38.
- I did not open `deferred-findings.json`. The brief says it is not build work.

## Criteria

1. `grep -c 'still the only candidate'` prints `1` on the base and `1` now. The line it
   finds (`:71`) now names both exceptions, which the criterion allows.
2. `grep -cE 'corr --> docs --> cls --> disp'` prints `1` on the base and `0` now.
   Following the arrows from `norm`: base `corr, docs, cls, disp, gate, staging`; now
   `corr, docs, cls, fxgate, pair, disp, gate, staging`.
3. By reading, see the table above.
4. Both diagrams render, `mmdc` exit 0. See below for the browser.
5. `git diff --name-only` lists the two diagrams and `06-runtime-view.md`.
6. `nox -s gate` passes on the final tree: 8 of 8 sessions, 3196 tests passed, 15
   deselected.

The two gitleaks scans of the commit hook pass on this change, run with the revision the
hook pins. I did not run the hook itself, because nothing is committed.

## Rendering

With the brief's config, `/usr/bin/google-chrome` does not start in the build sandbox:

```
FATAL:chrome/browser/process_singleton_posix.cc:297] Check failed: . socket() failed: Operation not permitted (1)
```

The headless Chrome in the local cache does start, and that is what I rendered with.
Nothing was downloaded:

```json
{"executablePath":"/home/eddie/.cache/puppeteer/chrome-headless-shell/linux-151.0.7922.47/chrome-headless-shell-linux64/chrome-headless-shell","args":["--no-sandbox"]}
```

I looked at both pictures. The step 6 message has 15 short lines, stays inside the Autobook
box and is narrower than steps 3 and 7. The container flow reads top to bottom, and the
edges into the gate and the pairing are visible.

The reviewer could not start a browser in any earlier round, so expect that item again. No
patch can close it. The brief's Chrome config should settle it on your desktop:

```
mmdc -q -p <config> -i docs/design/architecture/diagrams/booking-run-sequence.mermaid -o seq.svg
mmdc -q -p <config> -i docs/design/architecture/diagrams/c4-container.mermaid -o c4.svg
```

## Refuting the checks

No test exists to refute. C4-verify should report UNVERIFIABLE (exit 77), as the brief says.

- (a) Genuine red? Partly. The flow order and criterion 2's grep differ between base and
  patch. Criterion 1's grep prints `1` both times, so only reading shows that fix, and
  criterion 3 is reading alone.
- (b) Production path? Not applicable, no code changes. The renders ran the real Mermaid
  CLI on the changed files.
- (c) Fixture includes the fault? Not applicable, there is no fixture.
