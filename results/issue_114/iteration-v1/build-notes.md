# Build notes — issue 114 / render-architecture-diagrams

Target: Ralphovi/autobook @ main `80f10c1`. All "before" line numbers below are
`origin/main` `80f10c1`. Files: `docs/design/architecture/diagrams/` only (3 files, +27/−20).
No test file: docs-only patch, C4-verify reports UNVERIFIABLE (77) by design (brief *Falsifiability*).

## Render evidence (criterion 1)

Command, for each file (puppeteer config `{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--headless=new"]}`):
`mmdc -p <cfg> -i docs/design/architecture/diagrams/<name>.mermaid -o <scratch>/<name>.svg`, `mmdc` 12.2.0.

| file | before (`80f10c1`, unpatched) | after |
|---|---|---|
| `c4-context.mermaid` | exit 0 | exit 0 |
| `c4-container.mermaid` | exit 0 | exit 0 |
| `booking-run-sequence.mermaid` | **exit 1**, `Parse error on line 15 … (identity, currencies, dedup,` (source `:17`) | exit 0 |

The "before" was run on the unpatched worktree before I made any edit (this is the red). The
cause is the `;` in message text at `:17`, `:25`, `:44`; I reworded all three (comma / "and" /
"then … and run"), no `#59;`.

Text comparison (criterion 1, "no message or label silently cut"): scripted, scratch only, not
committed. Per source label: decode `<br/>` → space and `#59;` → `;`, collapse whitespace; per SVG
element, concatenate its `<text>`/`<tspan>` (sequence: the adjacent `messageText` lines of one
wrapped message; flowcharts: the `foreignObject` text), collapse whitespace; require equality.
Result after: context 22/22, container 36/36, sequence 67/67 labels found verbatim.

Layout, judged by eye on PNGs at 4× (sequence in six crops):
- `c4-context`: no label overlaps another or is clipped. Edge lines run beside, not through, labels.
- `c4-container`: no label overlaps another or is clipped. Pre-existing: the driver→cli edge and
  other edges cross the subgraph titles ("Autobook — one process…", "Input…", "Pipeline…"); I did
  not change the layout (brief: layout changes only to meet the criterion, and no label is
  overlapped or clipped).
- `booking-run-sequence`: no label overlaps another or is clipped. Pre-existing and left:
  long self-message labels are centred on the actor, so the driver's lifeline and the new
  Autobook box border pass through the text. I wrapped the longest labels with `<br/>`
  (lines 16-18 and 22 below; 5, 6, 7 of the apply steps) so none now runs past the `alt` frame.

## Changes, with the text each follows (line numbers: `80f10c1`)

`booking-run-sequence.mermaid`
- `:4-10` participants → `box Autobook` around `A`, `S`, `L`; `F` and `PL` after the box (`PL`
  moved out of the participant run). Follows brief 2(c); ch.6 §6.1 / 0005 §3 system boundary
  (the driver, user, paperless, ledger files are outside).
- `:13-14` propose: inserted, in this order, before `read coa, corpus, existing`: argument check
  (exit 2, before lock; ch.6 `06-runtime-view.md:82-89`, step 0, 0005 §4.2); writer lock (exit 4
  if not taken; 0005 §10.6 `:2201-2207`, §17 `:2788`); journal check, propose never recovers
  (0005 §10.4 `:1998-2003`); kept pre-image check (exit 4; §10.6 `:2240-2243`); read each OFX
  file once into memory (0005 §5 `:718-720`). Shape mirrors the apply peer line (`:35`).
- `:17` `;` → ", then"; added "line keys" to the admission list (keys are assigned in
  admission, 0005 §5 / ch.6 §6.2 step 4); `:25` `;` → ", and"; `:44` `;` → ", then … and run".
- `:34-36` apply: new first step "check the review file before the lock (anything but a private
  regular file is exit 5, nothing recorded, no journal recovered)" — 0005 §12 `:2528-2534`,
  `:1490`, §4.3 exit 5. The strict-parse step now also says a journal recovery that ran stands
  (§4.3 exit 5 row). Lock, recovery, pre-image, exchange (step 5), read-back/asserts (6-7) and
  exit 4/5/6 placement were already as 0005 §4.3 puts them; unchanged.
- `<br/>` wraps on `:17`, `:22`, `:25`, `:41`, `:42`, `:47`, `:48`, `:50` plus the new lines;
  text identical after decoding.

`c4-container.mermaid`
- `:40,:45,:71` (2(d)): removed the separate "Line keys" node and the edge `ofx --> dedup --> adm`;
  now `ofx --> adm --> norm`, and the Admission label (`:40`) reads "line keys, dedup, overlap rule,
  then balance check; line key = bank ID | statement checksum + ordinal". Reason: the old chain
  drew dedup *before* admission, and in the pipeline subgraph; 0005 §5 (`:519`) and ch.5 §5.2
  *Admission and dedup* (`:207`) put dedup and the overlap rule in admission, before its balance
  check, and line keys are assigned in admission.
- `:56` staging lists all nine tables of 0005 §11 (`:2312-2438`): statements, proposals,
  correction_holds, clearing_accounts, transfers_pending, statement_lines, reviews, operations,
  preimages (was four).
- `:60` writer "atomic replace" → "checked atomic exchange" (0005 §10.6 "The swap"; a plain
  replace is a listed defect class).

`c4-context.mermaid`
- `:21` driver→system edge: added "and original checksum" (ch.3 `03-context-and-scope.md` §3.2,
  0005 §4.1 "Optionally, an original checksum per file").

## For the PR body (brief criterion 4 / 2(d))

- Discrepancy to follow up in the text, not edited: 0005 §3 sketch `:189` ("normalise → dedup →
  correlate") and ch.5 `05-building-block-view.md:51` ("normalise, dedup, correlate") contradict
  §5 (`:519`) and ch.5 §5.2 (`:207`). Diagrams follow §5.
- Observation, not acted on: 0005 §4.2 lists `autobook resolve`; ch.5 §5.5 command table and the
  container diagram's `cli` node omit it. Left alone (omission, not a contradiction; chapter text
  out of scope).
- Not added: a Mermaid check in CI / `nox -s gate` (human decision at Plan: `mmdc` needs Node and
  a headless Chrome; the docs checks are standard-library Python, `noxfile.py:127-139`).
- Gate: `./engine/nox.sh gate` (typos, docs lint, links) all sessions green with the patch.

## Refute my own test (forced)

There is no committed test; the check is the render. 
- (a) Genuine red? Yes: unpatched `booking-run-sequence.mermaid` exits 1 with the parse error
  (log kept in the scratch dir; same as Plan's finding). Patched: exit 0. The other two render
  before and after, so their red→green rests on criterion 2 (content), as the brief says.
- (b) Production path? Yes: `mmdc` 12.2.0 on the committed `.mermaid` files themselves.
- (c) Fixture includes the fault? Yes: the input is the real file containing the `;` fault; no
  curated copy. The text-comparison script is scratch-only and checks the real SVGs.

Residual for sign-off (§6): C4-verify reports UNVERIFIABLE (77), by design. The layout judgement
is by eye; the PR body must state it per diagram (I give the wording above).
