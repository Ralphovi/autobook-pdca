# Build notes — issue 114 / render-architecture-diagrams (iteration 3)

Target: Ralphovi/autobook @ main `80f10c1`, worktree `$PDCA_WORKTREE`. "Before" line numbers are
`80f10c1`; "after" line numbers are the patched file. Only `docs/design/architecture/diagrams/`
changes: 3 files, +56/−34 (`patch.diff`). Test file: none (the brief's *Test file*: docs-only, and
C4-verify reports UNVERIFIABLE 77). The check is the render, run red→green below.

The patch builds on iteration 2's (still the base of every change listed below) and changes it in
four places: the propose pipeline order, the apply hand-offs around step 1, the decide note, and
the font config that stops arrows running through long messages. One Correlator label in the
container diagram also changes.

Evidence for this iteration is in `render-evidence/iter3/` in this bundle:
- `results.txt` holds every output quoted here.
- `before/` and `after/` hold the SVGs, the logs and the PNG crops I judged by eye.
- `trial/` holds the calibration inputs (`base`, `v2`, `nofont`, `neg-seq`).
- `gap.py` is the arrow-to-text gap measurement.
- `gate.log` is the gate run.

The scripts `../extract.cjs`, `../textcheck.py` and `../layoutcheck.cjs` are scratch tooling and
are not part of the patch. `layoutcheck.cjs` was extended in this iteration (see 4).

## Carry-forward (iteration 2): what each finding got

### 1. C4 "Confirm the browser-backed renders and full label text on a Chrome-capable host"

Chrome launches on this host. The reviewer's sandbox blocks it (`setsockopt`), which is an
environment difference and not a patch defect. Setup: `mmdc` 12.2.0, which bundles mermaid 12.4.1,
with Google Chrome 158.0.8127.107; `pp.json` =
`{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--headless=new"]}`.

| file | before (`80f10c1`, `git show HEAD:`) | after |
|---|---|---|
| `c4-context.mermaid` | exit 0 | exit 0, 0 error lines |
| `c4-container.mermaid` | exit 0 | exit 0, 0 error lines |
| `booking-run-sequence.mermaid` | **exit 1**: `Parse error on line 15: …not at all (identity, currencies, dedup, … got ','` (source `:17`, the `;`) | exit 0, 0 error lines |

**Text, on the default render.** Flowchart labels render as HTML in `foreignObject`, and
`extract.cjs` reads that with `<br>` replaced by a space. Sequence text renders as `<text>`, and the
lines of one message are joined with a space. Results: context **22/22** equal, container
**36/36**, sequence **72/72**. The 72 cover messages, notes, alt/else conditions, participants and
the box label.

**Negative control.** I changed one word in the source ("step 1" → "step one"). The comparison
reports it MISSING, so it is binding.

The rendered SVGs are in `iter3/after/`, so a reviewer without Chrome can inspect the
`foreignObject` and `<text>` content directly.

### 2. C5 "match search vs FX-gated pairing; snapshot request vs final `apply-in`"

**Propose path.** Before (iteration 2's `:31-33`), "normalise, correlate (transfers, match_existing)"
came before classification, which put transfer pairing before the FX decision. After:
- `:35`: normalise, recognise trade lines, search existing entries, "match_existing in the source
  account, provisional until the FX-leg gate".
- `:36`: bill metadata.
- `:37`: "link bills, classify, FX-leg gate, then pair transfers, choose sides and reserve,
  disposition".
- `:38`: batch gate, version gate.

This follows ch.6 `06-runtime-view.md:41` ("the match search and bill linking before
classification, pairing, side choice and reservations after the gate") and ch.6 `:233-242`
(`match_existing` is **provisional** until the FX-leg gate). It also follows ch.5
`05-building-block-view.md:440` ("Every transfer row first goes through a `match_existing`
search … before classification").

**Apply path.** Iteration 2 sent `apply-in` (`:52`) before the step-1 FX gate (`:55`), but 0005
§4.4 `:296` says `apply-in` already carries "the per-leg FX gate results and the gate's inputs".
After:
- `:58` `A->>L: step 1 read, under the lock`. This requests the snapshot and is not the contract.
- `:59` step 1, unchanged.
- `:60` `L-->>A: step 1 contracts (coa, existing, file hashes), the ledger text stays in the ledger
  package`. This answers the adversary's boundary point: what crosses the boundary is the typed
  reader contracts of §4.4, never ledger bytes.
- `:61` the FX-leg gate again, on the step 1 snapshot (exit 5, nothing recorded; 0005 `:1046-1048`).
- `:62` record the decisions.
- `:63` `A->>L: apply-in: the approved rows, the FX-leg gate results and every check input`
  (0005 `:296`).
- Steps 2–7 follow, unchanged.

**For the PR body: a follow-up on 0005's text, which I did not edit.** 0005 §4.4 `:296` defines
only `apply-in` / `apply-out` for the writer. Yet §7 `:1046-1048` and §18 `:2873-2878` require work
on the step 1 snapshot *before* `apply-in` can be complete, and before any decision is recorded.
§4.4 names no channel that returns step 1's load to the commands. The diagram draws the reading
consistent with both: a step-1 read that returns contracts, then the complete `apply-in`. 0005
should name that hand-off. The adversary raised the same tension as a human item.

### 3. The build-step-5 `decide` note was in the wrong place

It now sits right after the version gate (after `:57`), before anything that needs the writer. It
reads: "until build step 5 the driver calls autobook decide instead (same lock, it refuses while a
journal exists): it stops here, records the decisions and writes nothing to the ledger". Sources:
- ch.6 `:66-68`: the run "ends after the review file", and `decide` "records the decisions to
  staging and writes nothing to the ledger".
- 0005 `:1538-1539`: `decide` "takes the same lock, and refuses while a batch journal exists". So
  `decide` never recovers, unlike `apply`'s `:54`.

For `decide`'s own FX check, 0005 `:1044-1046` runs the gate "again on the saved review, under
the configuration in force when the file is parsed". The parse step `:55` now says "strict parse by
ID, FX-leg gate on the saved rows". That gate sits before the note, so `decide` runs it, and the
note no longer implies that `decide` runs `apply-in` or step 1.

### 4. Layout (adversary, deferred to the human, but it was the iteration-1 send-back too): arrows and self-loops through text

I reproduced it. At 2× scale, the arrow of every message with 4 or more lines ran through its last
line: "the owned file", "the fresh load", "kept pre-images unchanged)" and others.

**Cause, measured** (`iter3/gap.py`: the arrow's y minus the last text line's y):
- In mermaid 12.4.1, `boundMessage` (`sequenceDiagram-*.mjs`, `calculateTextDimensions(message,
  messageFont(conf))`) sizes a message with `messageFontFamily`.
- `drawText` draws it in the theme's CSS `fontFamily`, with each line advanced by its real bbox
  height.
- With the defaults the two fonts differ: about 17.8 px reserved per line against 19.5 px drawn.
  So each extra line costs about 1.7 px, and the gap shrank from 31 (1 line) to 18.8 (8 lines).

**Fix (removes the cause, does not pad the symptom).** Front matter `fontFamily: sans-serif` and
`sequence.messageFontFamily: sans-serif` (after `:3`, `:5`), with a `%%` comment explaining it
(after `:11-12`). Now measurement and drawing use the same font, and the gap is a constant
28.5–30.8 px for 1 to 8 lines (min 28.5 overall, 28.8 for the 8-line step 5). This holds on any
renderer that honours front matter, because both sides resolve the same generic family there too.

**Rejected:**
- `sequence.boxMargin: 20` only adds slack: the gap still falls with line count (40.7 at 1 line,
  28.8 at 8), so a longer message would cross again. That config is a two-line change, the same
  size as the fix, so I rejected it on correctness, not on cost.
- Cutting every message to ≤ 2 lines would mean rewording or deleting the content of 9 messages.
  That loses detail the base diagram carries, and it still leaves the drift in place.
- Notes: rejected in iteration 2, because Mermaid sizes notes narrower than their text.

**Check extended.** `layoutcheck.cjs` used to *skip* a message's own arrow (`if (m && s ===
m.arrow) continue;`). That is why iteration 2 reported 0 defects while the adversary saw overlaps.
It now reports `OWN-ARROW-THROUGH-TEXT`. Calibration (red):
- iteration-2 sequence: 2 defects;
- this patch without the two font lines: 2 defects;
- this patch: **0**.

**Per diagram, for the PR body (criterion 1, layout):**
- `c4-context`: no label overlaps another or is clipped (0 defects). One edge runs through the
  "Autobook" subgraph title, as before.
- `c4-container`: no label overlaps another or is clipped (0 defects). The Correlator node is
  taller but clean (crop `iter3/after/cont-crop.png`). Five edges each run through the title of
  the subgraph they enter. Dagre centres both the title and the entered node, and Mermaid has no
  title-alignment option (iteration 2 tried ELK, which isn't bundled).
- `booking-run-sequence`: no label overlaps another or is clipped, and no arrow or self-loop runs
  through its own text (0 defects, checked by eye on `iter3/after/seq-crop0..3.png`). Line
  crossings fell from 67 (iteration 2) to 33, because sans-serif is narrower:
  - 6 where the box border crosses a message that leaves the box;
  - 22 lifelines through text;
  - 5 lifelines between a message's endpoints.

  Layout changes made only to meet the criterion:
  - `messageAlign: left`;
  - box order A, L, S;
  - `<br/>` in the two actor names and in long messages;
  - the font pair (new).

## Container diagram: Correlator label (new this iteration)

Before `:17` (iteration 2's `:16`) read "Correlator (transfers incl. transfers_pending,
match_existing, payment providers per mode)". After `:16` reads "(match_existing search before
classification; transfer pairing incl. transfers_pending after the FX-leg gate; payment providers
per mode)".

The chain `norm --> corr --> docs --> cls` otherwise reads as if pairing ran before classification,
which is the same contradiction as finding 2, here in the container view. Sources: ch.5 `:440`,
ch.6 `:41`. I left the edges alone: the correlator's first job does come before the bill matcher
and the classifier.

## All changes, with what each follows (full list for criterion 4)

`booking-run-sequence.mermaid`
- Front matter after `:1-7` (layout, see 4). `box Autobook` around A, L and S, with U, D, F and PL
  outside (2(c)). `PL` moved out of the participant run.
- Propose, before `:13-14` → after `:26-33`, in this order:
  - the argument check, exit 2, before any file is read and before the lock (ch.6 `:82-89`);
  - the lock (0005 §10.6 `:2201-2207`, §17 `:2788`);
  - the journal check: propose never recovers, exit 4 (0005 §10.4 `:1998-2003`);
  - the kept pre-images, exit 4 (0005 §10.6 `:2240-2243`);
  - each OFX file read once into memory (0005 §5 `:718-720`);
  - then the ledger read.

  This mirrors the apply peer at before `:35`.
- Before `:17` → after `:34`: `;` → ", then", and "line keys" added (keys are assigned in admission).
- Before `:18-20` → after `:35-38`: see 2.
- Before `:22`, `:25`, `:28` → after `:40`, `:43`, `:46`: wraps. In `:25`, `;` → ", and".
- Apply, before `:34-40` → after `:52-63`, each step as in 0005 `:1490-1505`:
  - `:53` review file, exit 5 (§12 `:2528`);
  - `:54` lock, recovery, pre-images, exit 4;
  - `:55` strict parse plus the FX gate on the saved rows, exit 5 (§12 `:2549-2556`, `:1044-1046`);
  - `:56` version gate and current review, exit 3 (`:1492-1505`);
  - `:57` the decide note;
  - `:58-63` see 2.
- Before `:41-50` → after `:64-73`: wraps. In `:44`, `;` → ", then … and run".
- Exit codes: 2 for arguments; 3 for the gates and the version gate; 4 for the lock, journal,
  pre-images, step 1, step 5 and the conflict; 5 for the review file, the parse and the FX-leg gate;
  6 for read-back and assertions; 7 for admission. Each is placed where 0005 §4.3 `:270-281` puts it.

`c4-container.mermaid`
- `:7`: `resolve` added (0005 §4.2 `:240`; ch.5 §5.5's table `:1245-1261` omits it, so this goes
  in the PR body).
- `:11`: Admission now holds line keys, dedup, overlap, then the balance check. The separate `dedup`
  node (before `:16`) and the `ofx --> dedup --> adm` chain are gone, giving `ofx --> adm --> norm`
  (0005 §5 `:519`, ch.5 `:207`).
- `:16`: Correlator, see above.
- `:26`: staging lists all nine §11 tables (`:2312`–`:2438`).
- `:30`: "checked atomic exchange" (0005 §10.6 `:2215`, §10.3 step 5 `:1706`).

`c4-context.mermaid`
- `:21`: "and original checksum" (ch.3 `03-context-and-scope.md:53`, 0005 §4.1).

## For the PR body (criterion 4)

- Render command per diagram: `mmdc -p pp.json -i docs/design/architecture/diagrams/<name>.mermaid
  -o "$tmp/<name>.svg"`, with `mmdc` 12.2.0 (mermaid 12.4.1) and Chrome 158. Before: exit 0/0/1.
  After: 0/0/0, no parse error.
- Text: 22/22, 36/36, 72/72 equal, with a binding negative control. Layout per diagram as in 4.
- Every change with its section: the list above.
- **Follow-ups for the text, not edited:**
  - 2(d): 0005 §3 `:189` and ch.5 `:51` ("normalise → dedup → correlate") contradict 0005 §5
    `:519` / ch.5 `:207`. The diagrams follow §5.
  - ch.5 §5.5 `:1245-1261` lacks `autobook resolve`.
  - **New:** 0005 §4.4 `:296` names no hand-off that returns step 1's results before the complete
    `apply-in` (see 2).
- **Not added:** a Mermaid check in CI or `nox -s gate`. This was a human decision at Plan: `mmdc`
  needs Node and a headless Chrome (`noxfile.py:127-139`).
- Gate: `./engine/nox.sh gate` passes all 8 sessions (typos; docs: 153 relative links, 0 broken;
  `iter3/gate.log`). Pre-commit passes: `forbid-machine-local-files` was skipped (no matching
  files), and both gitleaks hooks passed. There is no formatter hook.

## Residual risks for sign-off

- Front-matter `config:` needs Mermaid ≥ 10.5, which GitHub's current renderer and mmdc 12 both
  meet. A renderer that ignores it falls back to the defaults: the diagram is still valid and
  complete, but it has iteration 1's look and the arrow-through-text drift. I did not check
  GitHub's rendering from here.
- `sans-serif` resolves to the reader's system font, so the exact widths vary by machine. The
  measurement and the drawing still agree on each machine, which is what removes the drift.
- The step-1 hand-off (2) is my reading of an underspecified 0005 §4.4. The human may prefer to
  settle 0005's text first.

## Refute my own test (forced)

There is no committed test. The check is the real `mmdc` render plus three scripted checks: text,
layout and gap.
- **(a) Genuine red? Yes.**
  - Render: the unpatched sequence diagram (`git show HEAD:`) exits 1 with the parse error, and
    the patch exits 0.
  - Content: the red is the base text and iteration 2's text. Before `:13-14` had no lock, journal
    or pre-image check before `read coa`. Iteration 2 had `apply-in` before the FX gate (`:52-55`),
    the decide note after step 1 (`:57`), and correlation before classification (`:31-33`). All
    are gone.
  - Layout: the new `OWN-ARROW-THROUGH-TEXT` check is red (2 defects) on iteration 2 and on this
    patch with the two font lines reverted (`trial/nofont`), and 0 with them. The gap drops to
    18.8 without the fix and stays ≥ 28.5 with it.
  - Text: the one-word negative control is red.
- **(b) Production path? Yes.** The real `mmdc` with real Chrome renders the committed `.mermaid`
  files. The checks read those SVGs in the same Chrome, with no DOM stubs.
- **(c) Fixture includes the fault? Yes.** The inputs are the real base file with the `;` fault
  and the real iteration-2 file with the arrow overlap. Nothing is curated out.

C4-verify still reports UNVERIFIABLE (77) by design (brief *Falsifiability*), and that goes to §6.
The layout judgement is the criterion's "by eye", backed by the measured checks.
