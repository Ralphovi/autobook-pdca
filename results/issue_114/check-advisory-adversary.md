# Adversarial review: issue 114, render-architecture-diagrams

**Summary: I tried to refute the evidence, the fix and the verdict, and could not.** This host has a working `mmdc` 12.2.0 and `/usr/bin/google-chrome`. The renders that were blocked in earlier rounds ran here with a real browser, so this verdict does not depend on someone else's evidence. Nothing below is a NEEDS-HUMAN item.

## The evidence: render red→green, re-run independently

- **Red reproduced on the pre-fix tree.** I rendered the `HEAD` blobs (base `80f10c1`) with `mmdc -p {executablePath:/usr/bin/google-chrome, --no-sandbox, --headless=new}`:
  - `c4-context` exits 0.
  - `c4-container` exits 0.
  - `booking-run-sequence` exits **1** with `Error: Parse error on line 15`. That is the `;` in the old `:17` message; the line number counts from the start of the diagram.
- **Green reproduced on the patched tree.** All three diagrams exit 0, with no parse error on stderr: `docs/design/architecture/diagrams/{c4-context,c4-container,booking-run-sequence}.mermaid`. The test runs the production artefact itself, the `.mermaid` files the chapters link to, not a copy.
- **Text check (criterion 1), including the `foreignObject` labels flagged in rounds 1–2.**
  - For `booking-run-sequence.mermaid:24-90`, all 55 messages and notes are present in full in the SVG's `messageText`/`noteText` elements, after the brief's normalisation (`<br/>` becomes a space, whitespace collapsed). Nothing is cut.
  - For `c4-context.mermaid` (22 labels) and `c4-container.mermaid` (36 labels), every quoted label equals the text of exactly one `foreignObject` after the same normalisation.
  - So the earlier T5 objection, that a check of `text`/`tspan` alone misses HTML labels, does not apply to this result.
- **C4-verify = 77 is not a refutation.** `gate-logs/C4-verify.log:7-10` reports UNVERIFIABLE because the patch is docs-only and ships no test. The brief's *Falsifiability* line predicts exactly this, and the render above is the red→green it names. C4-ci is green (`gate-logs/C4-ci.log`: typos, docs, links 0 broken).

## The fix: attempts to find a contradiction with 0005 or the chapters

Every claim below held when I read the source:

- **propose: argument check before the lock.** `booking-run-sequence.mermaid:26` (argument check, exit 2, before the lock) matches ch.6 `06-runtime-view.md:82-89`.
- **propose: lock, then journal, then pre-images.** `:27-29` matches 0005 `:2203-2207`: a run that cannot take the lock exits 4 and writes nothing. It also matches `:1998-2003` (journal first; `propose` refuses with exit 4 and never recovers) and `:2240-2243` (pre-images re-hashed before the ledger is read).
- **propose: each OFX file read once.** `:30` matches 0005 `:718-720`: read once, after the lock and the pre-image check, before any admission step.
- **apply: review-file check before the lock.** `:53` matches §12 `:2528-2541`: the first step, before the lock, exit 5, nothing recorded. The diagram's "no journal recovered" is also right: `:1999-2001` leaves the journal for the next run.
- **apply: strict parse and FX gate.** `:55` matches §12's second check (`:2550-2560`: a file changed since the first check is exit 5, and a recovery that ran stands) and §4.3 exit 5. The FX-leg gate on the saved review matches `:1045-1046`.
- **apply: version gate and current review.** `:56` matches `:1492-1505` (version gate and current-review header/revision, exit 3, nothing recorded), placed before any decision is recorded.
- **apply: step 1 refusals.** `:59` includes "a kept pre-image changed is exit 4". I suspected this was invented, but 0005 step 1 does require it (`:1562-1564`).
- **apply: FX gate again on the step 1 snapshot.** `:61-62` puts the FX gate on the step 1 snapshot (exit 5) before "record the decisions". That matches `:1046-1048` and ch.6 `:44`. This was the round-1 finding, and it is resolved.
- **The build-step-5 note.** `:57` now sits after the version gate and before any step 1 work, which matches `:1538` (`decide` takes the same lock and refuses while a journal exists). This was the round-2 finding, and it is resolved.
- **Criterion 2(c).** `:16-22` puts A, L and S in a `box Autobook`; D, U, F and PL are outside it. The render confirms this.
- **Criterion 2(d).** `c4-container.mermaid:41` now runs `ofx --> adm --> norm`, with no separate dedup node before admission. The staging node at `:26` lists exactly the nine tables §11 defines (`0005:2312-2438`: `statements`, `proposals`, `correction_holds`, `clearing_accounts`, `transfers_pending`, `statement_lines`, `reviews`, `operations`, `preimages`).
- **The added `resolve` command.** `c4-container.mermaid:7` adds `resolve`; 0005 names `autobook resolve` 4 times.
- **The original checksum.** `c4-context.mermaid:21` adds the original checksum; the driver hands it over (0005 §4.1/§5, the `statements.original_checksum` column).
- **Rubric classes.** None of the money, ledger-write, admission, idempotency or boundary classes applies: the diff is three `.mermaid` files and nothing else.

## Where the verdict could be overstated (observations, not refutations)

- **Lifelines run through message text** (`booking-run-sequence.mermaid:59,64,65,73`). In the real render, the Ledger package's wrapped self-messages ("2 filter…", "3 check each row…", "7 assert…") and step 1's text are crossed by the Staging lifeline, which sits about 200 px to the right. The argument-check, admission and match-search lines (`:26,34,35`) are crossed by the Ledger package lifeline. Every word is still readable, and no label overlaps another label, which is what criterion 1 tests. So this is not a failure.
  - What it affects: the PR body's per-diagram layout statement should say "lifelines cross some message text", not "nothing crosses".
  - The comment at `:10` ("stays inside the Autobook box") is accurate as written.
- **Pre-existing tension outside this diff (follow-up only, not for this PR):**
  - `c4-container.mermaid:52` still labels the staging→writer edge `apply-in: approved rows`, while the patched sequence (`:63`) and 0005 `:296` give `apply-in` the FX-gate results and every check input.
  - The container's single chain at `:41` (`corr --> docs --> cls`) still draws pairing before classification. The Correlator label at `:12` explains this ("transfer pairing … after the FX-leg gate") instead of the edges showing it.
  - Neither line is required by criterion 2. Per the rubric's out-of-scope rule, these get a follow-up reference, not an in-PR change.

**Nothing found that refutes the fix.** I attempted to refute the red→green evidence (real Chrome render, before and after), the label fidelity (`messageText`/`noteText` and `foreignObject`), the propose and apply ordering against 0005 §4.3, §5, §7, §10.3, §10.4, §10.6, §11, §12 and ch.6, the box boundary, and the container pipeline order. I could not.
<!-- pdca:leaf-complete -->
