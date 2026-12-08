## Summary
**User impact:** Anyone who opens the runtime chapter (ch.6) to see how a booking run works gets a Mermaid error box where the run diagram should be. The diagram does not render. The other two architecture diagrams render, but they and the source of the third show steps in an order the design forbids. In those drawings `propose` reads the ledger before taking the lock and running its safety checks, and `apply` records decisions before the check that must be able to refuse with nothing recorded. A reader who learns the run from the pictures learns the wrong order.

This PR makes all three diagrams render cleanly and changes what they show to match proposal 0005 and chapters 3, 5 and 6. Only the three `.mermaid` files change; no text, code or rendered images.

Reported in [#114](https://github.com/Ralphovi/autobook/issues/114).

## Motivation
These diagrams are the first thing a new contributor reads, and the run diagram is the only picture of the safety order the ledger writer depends on: lock, journal, pre-images, then read. A picture that fails to render, or that shows the checks after the read, undercuts the text it illustrates. Until now the diagrams had only been checked by reading the source, never rendered.

## What to look at
- **The run diagram** (`booking-run-sequence.mermaid`). The `propose` branch now opens with five steps before anything is read: check the arguments, take the lock, refuse while a batch journal exists, check the kept pre-images, then read each OFX file once. The `apply` branch now opens with the review-file check, before the lock. A new box labelled *Autobook* separates what Autobook does from the driver, the user, paperless and the ledger files.
- **The container diagram.** Dedup now sits inside admission rather than in front of it, and the correlator label says which half of its work runs before classification and which after the FX-leg gate.
- **Try it:** view the three files in this PR's "Files changed" (GitHub renders Mermaid), or render them locally:
  ```sh
  echo '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--headless=new"]}' > pp.json
  for n in c4-context c4-container booking-run-sequence; do
    mmdc -p pp.json -i docs/design/architecture/diagrams/$n.mermaid -o "/tmp/$n.svg"; echo "$n: $?"
  done
  ```
  On `main` this prints `0 0 1` (the run diagram fails to parse); on this branch it prints `0 0 0`.

## Root cause
Mermaid's sequence grammar ends a statement at `;`, so the message `parse OFX; admit each statement…` (`booking-run-sequence.mermaid:17` on `main`) split into a broken second statement. Separately, the diagrams were rewritten for the ledger design in e9983e330831169b1a685a51aa1ef9bb1fbdf235 (#101) and edited in #152, #153 and 3a6b648f63a838d21230ce9074afb808c2f76ff4 (#155). None of those changes rendered them, and none added the precondition steps 0005 later spelled out for `propose` and `apply`.

## Fix
**`booking-run-sequence.mermaid`**
- Front matter sets `fontFamily` and `sequence.messageFontFamily` to `sans-serif`, with `messageAlign: left`. Mermaid measures a message in one font and draws it in another. When the two differ, each extra line of a long message loses about 1.7 px, until the arrow runs through the last line. Using the same font for both keeps the arrow-to-text gap constant (28.5–30.8 px for 1 to 8 lines). A `%%` comment in the file explains this.
- `box Autobook` around the commands, the ledger package and staging. The driver, the user, the ledger files and paperless-ngx are outside it, so `paperless-ngx` moves to the end of the participant list.
- **Propose:** argument check, exit 2, before the lock (ch.6 `06-runtime-view.md:82-89`). Then the writer lock (0005 §10.6 `:2201-2207`) and the journal check, which refuses with exit 4 because propose never recovers (0005 §10.4 `:1998-2003`). Then the kept pre-images, exit 4 (0005 §10.6 `:2240-2243`), and each OFX file read once (0005 §5). Only after that comes the ledger read. This follows the same shape as the existing `apply` precondition step.
- **Propose pipeline:** first the `match_existing` search, provisional until the FX-leg gate. Then bill linking, classification and the FX-leg gate. Transfer pairing, side choice and reservations come after the gate (ch.6 `:41`; ch.5 `05-building-block-view.md:440`). Admission now names line keys. `;` replaced by ", then" / ", and".
- **Apply:** the review-file check comes before the lock, and a refusal is exit 5 with nothing recorded (0005 `:1490`, §12 `:2528`). Then the lock, recovery and pre-images (exit 4), and the strict parse with the FX-leg gate on the saved rows (exit 5). Then the version gate and the current-review check (exit 3, 0005 `:1492-1505`). After that: the step 1 read, the FX-leg gate again on the step 1 snapshot (exit 5, nothing recorded; 0005 `:1044-1048`), recording the decisions, and finally the complete `apply-in` carrying the gate results (0005 §4.4 `:296`). Steps 2–7 are unchanged apart from line wrapping.
- The note "until build step 5 the driver calls `autobook decide` instead" now sits right after the version gate, before anything that needs the writer (ch.6 `:66-68`; 0005 `:1538-1539`).
- Long messages are wrapped with `<br/>`; no wording was cut.

**`c4-container.mermaid`**
- The separate dedup node and the `ofx --> dedup --> adm` chain are gone. Admission now holds line keys, dedup and the overlap rule, then the balance check (0005 §5 `:519`; ch.5 §5.2 `:207`).
- Correlator label: "match_existing search before classification; transfer pairing incl. transfers_pending after the FX-leg gate".
- `resolve` added to the command list (0005 §4.2 `:240`).
- Staging lists all nine tables 0005 §11 defines.
- Writer: "checked atomic exchange" (0005 §10.6 `:2215`, §10.3 step 5).

**`c4-context.mermaid`**
- The driver also hands over the "original checksum" (ch.3 `03-context-and-scope.md:53`, 0005 §4.1).

**Not in this PR:** there is no Mermaid render check in CI or `nox -s gate`. The docs checks are standard-library Python (`noxfile.py:127-139`), and `mmdc` needs Node and a headless Chrome, so that is a separate decision. No rendered SVG/PNG is committed, because diagrams stay Mermaid source (`02-constraints.md:68`).

### Follow-ups for the text (not edited here)
- 0005 §3's sketch (`0005-beancount-ledger.md:189`, "normalise → dedup → correlate") and ch.5 `:51` contradict 0005 §5 `:519` and ch.5 `:207`, which put dedup inside admission. The diagrams follow §5.
- ch.5 §5.5's command table (`05-building-block-view.md:1245-1261`) lacks `autobook resolve`.
- 0005 §4.4 `:296` defines only `apply-in` / `apply-out` for the writer. But §7 `:1044-1048` and §18 need the step 1 snapshot *before* `apply-in` is complete, and §4.4 names no hand-off that returns it. The diagram draws one reading that fits both: a "step 1 read" that returns the reader contracts, then the full `apply-in`. 0005 should name that hand-off, or the diagram should change to match whatever it settles on.
- Sequence step 6 says "every matched entry still the only candidate". For a user-chosen match, 0005 `:1719-1723` lets other candidates remain, so that label should carry the chosen-match exception.
- The container diagram shows the FX-gated transfer pairing only in the Correlator label. The edges still run correlator → bill matcher → classifier. Splitting the correlator node would show the order in the flow itself.

## Verification
All `path:line` references are to `main` at 80f10c1f4861d25805ffd1cb98cec835aa978e55 for the design text, and to this branch for the diagrams.

- **Claim: each diagram renders without errors.**
  - **Checked:** `mmdc -p pp.json -i docs/design/architecture/diagrams/<name>.mermaid -o "$tmp/<name>.svg"`, with mermaid-cli 12.2.0 (mermaid 12.4.1) and Google Chrome 158.
  - **Results:**

    | diagram | `main` | this branch |
    |---|---|---|
    | `c4-context` | exit 0 | exit 0, no error output |
    | `c4-container` | exit 0 | exit 0, no error output |
    | `booking-run-sequence` | **exit 1**: `Parse error on line 15 … got ','` | exit 0, no error output |
- **Claim: no message or label is lost.** For each label, the source text (with `#59;` decoded to `;`, `<br/>` read as a space and whitespace collapsed) was compared with the rendered SVG text. That covers the HTML labels inside `foreignObject` for the flowcharts and `<text>`/`<tspan>` for the sequence. Results: context 22/22, container 36/36, sequence 72/72 equal. The sequence count covers messages, notes, alt/else conditions, participants and the box label. **Negative control:** changing one word ("step 1" → "step one") makes the comparison report it missing.
- **Claim: no label overlaps another or is clipped (judged by eye on the rendered SVGs, plus a scripted overlap check).**
  - `c4-context`: no overlap or clipping. One edge passes through the "Autobook" subgraph title, as on `main`.
  - `c4-container`: no overlap or clipping. Five edges each pass through the title of the subgraph they enter. Dagre centres both the title and the node the edge enters, and Mermaid has no option to move the title.
  - `booking-run-sequence`: no overlap or clipping. No arrow or self-loop runs through its own message text: 2 such crossings without the font lines, 0 with them. Lifelines still cross message text where a message spans other participants, which is inherent to the layout.
- **Claim: propose takes the lock and runs its checks before any read.** The order is in `booking-run-sequence.mermaid:26-31`: arguments, lock, journal, pre-images, OFX read, then `read coa, corpus, existing`. Checked against 0005 `:1998-2003`, `:2201-2207`, `:2240-2243` and ch.6 `06-runtime-view.md:82-89`. On `main`, `:13-14` went straight from `autobook propose FILE…` to the ledger read.
- **Claim: apply checks the review file first and records nothing before the snapshot's FX-leg gate.** In `booking-run-sequence.mermaid:52-63`, the review-file check (`:53`) comes before the lock (`:54`). The FX-leg gate on the step 1 snapshot (`:61`) comes before the decisions are recorded (`:62`) and before `apply-in` (`:63`). Checked against 0005 `:1044-1048`, `:1490`, `:2528-2530`. On `main`, `:34-35` went straight to the lock, and the decisions were recorded (`:37`) before step 1.
- **Claim: the driver is outside Autobook's boundary.** In `booking-run-sequence.mermaid:15-22`, the driver, the ledger files and paperless-ngx sit outside `box Autobook` (`:16-20`). The context and container diagrams already kept the driver outside the `autobook` subgraph.
- **Claim: dedup is part of admission.** `c4-container.mermaid:11` and `:41` (`ofx --> adm --> norm`), checked against 0005 `:519` and ch.5 `:207`.
- **Claim: the docs gate passes.** `nox -s gate` passes: typos, the docs lint, and relative links (153 checked, 0 broken).
- **Test:** none applies. This is a docs-only change with no code path to exercise. The regression check is the render above: it fails on `main` (exit 1) and passes on this branch (exit 0). The order checks are the line comparisons listed.

https://claude.ai/code/session_01Kp2ALffcA9YA8HdnHdWrS7

Fixes #114
