# Build notes — issue 114 / render-architecture-diagrams (iteration 2)

Target: Ralphovi/autobook @ main `80f10c1`. "Before" line numbers are `80f10c1`; "after" line
numbers are the patched file. Only `docs/design/architecture/diagrams/` changes: 3 files, +47/−31
(`patch.diff`). Test file: none (the brief's *Test file*: docs-only, C4-verify reports
UNVERIFIABLE 77). The check is the render, run red→green below.

Evidence that can be re-run is in `render-evidence/` in this bundle: `results.txt` (all output quoted
here), `layoutcheck.cjs` (geometry check), `extract.cjs` + `textcheck.py` (criterion 1 text
comparison), and `pp.json` / `svgtext.json` (mmdc configs). The scripts are scratch tooling and are
not part of the patch.

## Carry-forward: what each finding got

1. **C4 "obtain a real browser-backed render".** Chrome launches on this host, unlike in the
   reviewer's sandbox. `mmdc` 12.2.0 with Google Chrome 158.0.8127.107
   (`pp.json` = `{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--headless=new"]}`):

   | file | before (`80f10c1`) | after |
   |---|---|---|
   | `c4-context.mermaid` | exit 0 | exit 0, no error line |
   | `c4-container.mermaid` | exit 0 | exit 0, no error line |
   | `booking-run-sequence.mermaid` | **exit 1**: `Parse error on line 15: …not at all (identity, currencies, dedup, … got ','` (source `:17`, the `;`) | exit 0, no error line |

   The red was run on files extracted with `git show HEAD:` from the unpatched base. The cause was
   `;` in message text at before `:17`, `:25` and `:44`. All three were reworded (", then",
   ", and", "then … and run"), with no `#59;`.

2. **C5 "apply records decisions before the step 1 snapshot / FX-leg gate / version gate".**
   Fixed. The apply branch now runs in 0005's order, citing 0005 `:1490-1495` ("first opens and checks
   the review file (§12), then takes the writer lock, then recovers any journal and checks the kept
   pre-images, and only then parses … Before it records any decision it checks the version gate …
   exit 3, nothing recorded") and `:1044-1048` (FX-leg gate "once more at apply on the step 1
   snapshot … before any decision of the file is recorded, so a refusal there (exit 5) changes nothing
   in staging"). It also follows ch.6 `06-runtime-view.md:44` (step 5) and §12 `:2528-2534` / `:2549-2556`.
   The after lines are:
   - `:48` review-file check before the lock (exit 5, nothing recorded, no journal recovered). §12 `:2528`.
   - `:49` lock, journal recovery, pre-image check (exit 4, staging unchanged). 0005 `:1490`, `:1536-1537`.
   - `:50` strict parse of the copy read under the lock. A parse error, or a file changed since the
     first check, is exit 5, nothing recorded, and a recovery that ran stands. §12 `:2549-2556`, §4.3 exit 5 row `:279`.
   - `:51` version gate and current review (tuple, header, row revisions), exit 3, nothing recorded.
     0005 `:1492-1505`.
   - `:52-54` `apply-in` → `1 read into a snapshot …` (exit 4 cases from step 1, `:1541-1564`) → the snapshot back.
   - `:55` FX-leg gate on the step 1 snapshot, exit 5, nothing recorded. 0005 `:1044-1048`.
   - `:56` **only then** "record the decisions: approve / correct / reject". Before this patch it was
     at `:37`, right after the parse.
   - `:57` the build-step-5 `decide` note, moved with it. Then steps 2–7 as before.

3. **T5 "the text comparison must cover real labels (foreignObject)".** It now does, on two renders.
   Per source message/label: decode `#59;` → `;` and `<br/>` → space, then collapse whitespace. Per
   rendered element: all of its text, with `<br>` replaced by a space in a `foreignObject` and the
   lines of one message joined with a space. Each source label must equal one rendered element
   (multiset match).
   - **Default render**, which is what the brief's `mmdc -i … -o x.svg` produces and what readers
     see. Flowchart labels are HTML in `foreignObject`. Context **22/22** equal, container **36/36**,
     sequence **70/70** (messages, notes, alt/else conditions including `sectionTitle`, participants,
     box label).
   - **SVG-native render** (`-c svgtext.json`, `htmlLabels:false`), which is the brief's literal
     `<text>/<tspan>` wording. Sequence 70/70. Context 21+1, container 34+2: no character is lost, but
     Mermaid breaks a word wider than its wrapping width across two lines, with no hyphen:
     "OpenAI-compati|ble" (pre-existing), "transfers_pendin|g" (pre-existing in Correlator) and
     "clearing_account|s" (new in the staging list). I tried explicit `<br/>` before these words and
     it did not help, because the words themselves exceed the width. This happens only in the
     non-default mode, so I'm recording it, not working around it.
   - **Negative controls**: a one-word change in the source ("step 1" → "step one"; an extra
     "· extra") is reported MISSING. The comparison is binding.

4. **"The by-eye layout condition is not fully met."** I added a measured check
   (`layoutcheck.cjs`). It loads each SVG in headless Chrome and, from the text line boxes in screen
   coordinates, reports these as **defects**:
   - text overlapping other text;
   - text clipped by, or outside, its foreignObject, node shape, actor box or note;
   - message text leaving the innermost alt frame of its arrow;
   - text of a message between two box members leaving the Autobook box.

   Line crossings (a stroke through a text box) are reported separately. **Calibration**: on the
   iteration-1 sequence diagram it flags 26 defects. These include exactly the adversary's finding,
   `OUTSIDE-FRAME [only matched rows] "skip render, journal and exchange, then load again and run
   steps 6 and…"`, plus the two actor labels wider than their boxes and 23 self-messages running out
   of the Autobook box.

   Results after the patch: **0 defects in all three diagrams.** I also looked at 4×/large PNG crops
   by eye. Per diagram, for the PR body:
   - `c4-context`: no label overlaps another or is clipped. 1 line crossing: the rule-pack edge
     runs through the "Autobook" subgraph title. This is the same as before (also 1).
   - `c4-container`: no label overlaps another or is clipped. 5 line crossings, against 4 before:
     each edge that enters a subgraph runs through its title. The new one is `driver --> cli`
     through "Autobook — one process, one virtual environment". It appeared because removing the
     misplaced Line-keys node re-centred the cli→ofx→adm chain. Cause: dagre centres both the title
     and the node an edge enters. Measured from the SVG, the entered node's x lies inside the title's
     x-span in all 5 clusters (e.g. autobook title 317–662 with cli at 588; inp 461–715 with ofx at 588).
     What I tried: ELK layout (`config: layout: elk`) is not bundled with this mmdc and falls back
     to dagre with an identical output. Mermaid has no option for the title's horizontal alignment;
     `subGraphTitleMargin` only adds vertical space. I did not use a `themeCSS` hack. These crossings
     are lines through titles, not label overlaps, and every title stays legible.
   - `booking-run-sequence`: no label overlaps another or is clipped. Layout changes, made only to
     meet this:
     - (a) front matter `config.sequence.messageAlign: left` (after `:1-5`), so each step's text
       starts at its own lifeline instead of being centred over it;
     - (b) box order A, L, S instead of A, S, L (after `:13-15`), so neither self-messaging
       participant is the box's last, which would put its text over the box's right border;
     - (c) `<br/>` in the two actor names (after `:11`, `:13`), which were wider than their actor
       boxes;
     - (d) narrower `<br/>` wraps on L's self-steps (≤ 33 characters: L sits 300 px from the box's
       right border) and on L→F messages.

     What is left are 67 line crossings, against 73 in iteration 1, plus 26 defects there:
     - 7 where the box border runs through a message that crosses the boundary (A→D replies, the
       decide note, centred alt-section titles);
     - 43 lifelines through text: A's left-aligned steps cross L's lifeline, L's cross S's, and
       centred alt-section titles cross lifelines;
     - 17 lifelines strictly between a message's endpoints, which the arrow itself also crosses.

     Mermaid sizes the D–A gap to the widest D↔A message and draws the box border about 100 px left
     of A. A D↔A message therefore always crosses that border. I tried wrapping them: the gap shrank
     with the text and the crossing stayed, so I reverted that.

   Rejected: turning internal steps into `Note right of A` / `Note left of L` (the fills would hide the
   lines). Mermaid 12.2.0 sizes a note narrower than its multi-line text, so the text spilled out of
   the note box, which is actual clipping (seen in `trial/sn-0.png`). That is worse than lines through
   text.

5. **Minor (adversary): "before anything is read or locked".** It now reads "before any file is read
   and before the lock" (after `:22`), matching ch.6 `:89`.

## All changes, with what each follows

`booking-run-sequence.mermaid`
- `:4-10` → after `:10-18`. `box Autobook` around A, L, S, with U, D, F, PL outside (2(c)). `PL` moved
  out of the run of participants. Box order A, L, S for layout (see 4b).
- `:13-14` propose → after `:21-27`, in this order:
  - argument check, exit 2, before any file is read and before the lock (ch.6 `:82-89`, 0005 §4.2);
  - writer lock (exit 4; 0005 §10.6 `:2201-2207`, §17 `:2788`);
  - journal check: propose never recovers, exit 4 while one exists (0005 §10.4 `:1998-2003`);
  - kept pre-image check, exit 4 (0005 §10.6 `:2240-2243`);
  - each OFX file read once into memory (0005 §5 `:718-720`);
  - only then `read coa, corpus, existing`.

  This mirrors the apply peer at before `:35`.
- `:17` → after `:30`: `;` → ", then"; "line keys" added to admission (keys are assigned in admission, 2(d)).
- `:22`, `:25`, `:28` → after `:35`, `:38`, `:41`: wrapped with `<br/>`. `:25` `;` → ", and".
- `:34-38` apply → after `:47-57`, see carry-forward 2.
- `:41-50` → after `:58-67`: wraps only. `:44` `;` → ", then … and run". The text is otherwise unchanged.
- `:52`, `:55` → after `:69`, `:72`: wraps only.
- Exit codes: 2 (args), 3 (gates / version gate), 4 (lock, journal, pre-images, step 1, step 5,
  conflict), 5 (review file, parse, FX-leg gate), 6 (read-back/assert), 7 (admission). Each is placed
  where 0005 §4.3 `:270-281` puts it.

`c4-container.mermaid`
- `:11`, `:16`, `:42` → after `:11`, `:41` (2(d)). Removed the separate `dedup` "Line keys" node,
  which sat in the Pipeline subgraph and was chained *before* admission. Admission now reads "line
  keys, dedup, overlap rule, then balance check; line key = bank ID | statement checksum + ordinal".
  The chain is `ofx --> adm --> norm`. This follows 0005 §5 `:519` and ch.5 §5.2 *Admission and
  dedup* `05-building-block-view.md:207`.
- `:27` → after `:26`: staging lists all nine 0005 §11 tables: `statements` `:2312`, `proposals`
  `:2354`, `correction_holds` `:2388`, `clearing_accounts` `:2401`, `transfers_pending` `:2406`,
  `statement_lines` `:2412`, `reviews` `:2418`, `operations` `:2430`, `preimages` `:2438`.
- `:31` → after `:30`: writer "atomic replace" → "checked atomic exchange" (0005 §10.6 `:2215`,
  `renameat2` `RENAME_EXCHANGE`; §10.3 step 5 `:1706`; "Never a plain rename").
- `:7` → after `:7`: `resolve` added to the command line. 0005 §4.2 `:240` lists
  `autobook resolve BATCH --keep-current`. ch.5 §5.5's table (`05-building-block-view.md:1245-1261`)
  omits it. Following 0005 per the brief's Scope; the chapter is not edited, and this goes in the PR body.

`c4-context.mermaid`
- `:21`: the driver→system edge now carries "and original checksum" (ch.3 `03-context-and-scope.md:53`,
  "optionally a producer string and an original statement checksum per file"; 0005 §4.1).

## For the PR body (criterion 4)

- Render command per diagram: `mmdc -p pp.json -i docs/design/architecture/diagrams/<name>.mermaid -o "$tmp/<name>.svg"`,
  with `mmdc` 12.2.0 and Chrome 158. Results as in table 1 (before 0/0/1, after 0/0/0, no parse error).
- Text: default render 22/22, 36/36, 70/70 equal. SVG-native render: no character lost, with 3
  over-wide words broken mid-word by Mermaid (listed in 3).
- Layout per diagram: the three bullets in 4.
- Every change with its 0005 / chapter section: the list above.
- **Discrepancy for a text follow-up, not edited** (2(d)): 0005 §3 sketch `:189` ("normalise → dedup →
  correlate") and ch.5 `05-building-block-view.md:51` ("normalise, dedup, correlate") contradict
  0005 §5 `:519` and ch.5 §5.2 `:207`, which put dedup and the overlap rule in admission. The
  diagrams follow §5.
- **Chapter omission, not edited**: ch.5 §5.5 command table `:1245-1261` lacks `autobook resolve`
  (0005 §4.2 `:240`). The container diagram follows 0005.
- **Not added**: a Mermaid check in CI or `nox -s gate`. This was a human decision at Plan: `mmdc`
  needs Node and a headless Chrome, and the docs checks are standard-library Python
  (`noxfile.py:127-139`).
- Gate: `nox -s gate` passes all 8 sessions, including typos and docs (153 relative links, 0 broken).
  There is no formatter hook; the repo's pre-commit runs only secret guards (gitleaks, forbidden
  machine-local files), and the diagrams hold no secrets.

## Residual risks for sign-off

- **Front matter `config:` in the sequence diagram.** Renderers on Mermaid ≥ 10.5 honour it,
  including GitHub's current one and mmdc 12. A renderer that ignores it falls back to centred text:
  the diagram is still valid and complete, just with the iteration-1 look (text over the box
  border). A Mermaid older than front-matter support would not parse the `---` block. "Render with
  any Mermaid renderer" (`:7`) holds for current renderers. I did not test GitHub's rendering from
  here.
- The decide note (`:57`) now sits after the decisions are recorded, which is where `decide`
  stops. It does not claim that `decide` runs the step 1 snapshot or the FX-leg gate at apply.

## Refute my own test (forced)

There is no committed test; the check is the `mmdc` render plus the two scripted comparisons.
- **(a) Genuine red? Yes.** The unpatched `booking-run-sequence.mermaid` (`git show HEAD:…`) exits 1
  with the parse error. Patched, it exits 0. For the content items the red is the base text: before
  `:13-14` (no lock / journal / pre-image before `read coa`) and before `:36-39` (decisions recorded
  before step 1 and the FX-leg gate). Both are gone after. The layout check is red on the iteration-1
  file (26 defects, including the adversary's frame overflow) and on the unpatched-layout variant
  (`trial/seq-c.svg`, 33 defects), and green (0) on the patch. The text comparison is red on both
  negative controls.
- **(b) Production path? Yes.** The real `mmdc` 12.2.0 with real Chrome renders the committed
  `.mermaid` files. The checks read those SVGs in the same Chrome, with no DOM stubs and no grammar-only
  parse.
- **(c) Fixture includes the fault? Yes.** The input is the real base file containing the `;`
  fault and the real iteration-1 file containing the frame overflow. Nothing is curated out.

C4-verify still reports UNVERIFIABLE (77) by design (brief *Falsifiability*), and that goes to §6.
The layout judgement is the criterion's "by eye", backed by the measured check.
