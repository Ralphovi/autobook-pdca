# Result — issue 169 / diagrams-agree-with-0005

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Two architecture diagrams disagree with proposal 0005 in three places.
  1. `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71` (step 6) says that every matched entry must be "still the only candidate". A match the user chose with `m` is kept while other candidates remain (0005 §10.3 step 6, `:1951-1955`; §8.2, `:1560-1564`; `docs/design/architecture/06-runtime-view.md:429-433` already says it).
  2. `docs/design/architecture/diagrams/c4-container.mermaid:41` draws `norm --> corr --> docs --> cls --> disp --> gate`. The transfer pairing after the FX-leg gate is only words in the Correlator's label (`:16`), so the drawn flow has all of the correlator's work before the classifier.
  3. `booking-run-sequence.mermaid:60` draws a return from the ledger package to the commands in the middle of apply (`L-->>A: step 1 contracts (coa, existing, file hashes)`). The text of apply's step 1 (`06-runtime-view.md:380-385`) does not say that anything is handed over there.
- Success criterion: In the patched tree:
  1. `grep -c 'still the only candidate' docs/design/architecture/diagrams/booking-run-sequence.mermaid` prints `0`, or every line it finds also names the exceptions. The step 6 message says all three parts of 0005 §10.3 step 6 (`:1951-1964`), in few words: a matched entry is still the only candidate; a **chosen match** still meets the chosen-match conditions instead (§8.2, `:1560-1564`: it passes the match predicate, no other row claims it, and it still has the review fingerprint the review showed), and other candidates may remain; rows the trade screens govern are read back by §18.1's counts. "Still there" is not enough for a chosen match, because it would accept an edited entry.
  2. `grep -cE 'corr --> docs --> cls --> disp' docs/design/architecture/diagrams/c4-container.mermaid` prints `0`. Following the arrows from the normaliser, the order is: the `match_existing` search, the bill matcher, the classifier, the FX-leg gate, the transfer pairing, the disposition, the batch gate, staging. The FX-leg gate and the pairing are each visible as a node or as an edge of the flow, not only inside a label of a node that stands before the classifier.
  3. The diagram and the text agree on the mid-apply return. The intro of chapter 6 §6.5 (`06-runtime-view.md:367-372`) no longer reads as if decisions were recorded before steps 0 and 1. It gives the order of 0005 §7 (`:1265-1269`) and §6.1 step 5: lock, recovery and pre-image check, strict parse of the saved file, step 1's read, the FX-leg gate on that snapshot, then the decisions are recorded, then the rest of the steps. Step 1 says what the ledger package hands back after the read (the `coa` and `existing` contracts, the latter with every file's SHA-256), what it is for (the FX-leg gate on the step 1 snapshot, before any decision is recorded), and that the ledger's text stays in the ledger package. The diagram's message keeps saying the same.
  4. Both changed diagrams render: `mmdc -q -p <config> -i <file> -o <file>.svg` exits 0 for each (see *Notes for Do* for `<config>`). The output files are not part of the patch.
  5. `git diff --name-only` lists only the two diagrams and `docs/design/architecture/06-runtime-view.md`.
  6. `nox -s gate` passes.

  Neither `grep` is evidence on its own. The message at `:71` is wrapped with `<br/>`, and the chain at `:41` could be split into two statements, so both can print `0` without the fix. The required meaning of criteria 1, 2 and 3 is judged by reading, and `build-notes.md` quotes the changed lines beside the 0005 sentence each one follows.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: make the two diagrams and chapter 6 §6.5 (its intro and step 1) agree with proposal 0005 in the three places above. / out of scope: any edit to 0005 or to chapter 5; `c4-context.mermaid`; every other message or node of the two diagrams, except what a changed flow needs to stay readable; drawing blocks that are not in 0005; any claim that a drawn block is already built (these are design diagrams).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/06-runtime-view.md docs/design/architecture/diagrams/booking-run-
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of issue #169, aligning the booking sequence, container flow, and apply documentation with Beancount proposal 0005.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the read-back exceptions, proposal order, and apply handoff separately, with explicit render and scope checks (brief.md:12). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the sole-candidate rule had no exception, the container flow went straight from classification to disposition, and step 1 ended without returning contracts (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/architecture/diagrams/c4-container.mermaid:43, docs/design/architecture/06-runtime-view.md:388). |
| C3 Change | PASS | The restored patch matches the supplied diff and changes exactly the three authorized documentation paths, including the step 1 handoff (brief.md:17, docs/design/architecture/06-runtime-view.md:389). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm both SVG renders on a browser-capable host — Chrome and Chrome Headless Shell were denied at startup, so the comparison reaches Mermaid source only. Local spelling and docs checks passed, frozen CI completed all eight sessions, and the bundle verifier found no pytest test (gate-logs/C4-ci.log:148, gate-logs/C4-verify.log:10). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the chosen match's recorded identity unique across the whole ledger — one predicate-passing entry can coexist with a second entry carrying the same ID outside the match window, and proposal 0005 refuses that ambiguous identity (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/proposals/draft/0005-beancount-ledger.md:1827). |
| T1 Structure | PASS | The container diagram keeps ledger text behind the ledger package and gives the search, FX-leg gate, and transfer pairing their required reader inputs (docs/design/architecture/diagrams/c4-container.mermaid:53, docs/design/architecture/06-runtime-view.md:389). |
| T2 Shape | PASS | The proposal arrows expose gate eligibility before pairing and show both steps before disposition. The threat-model gate found no security-relevant path touched (docs/design/architecture/diagrams/c4-container.mermaid:43, gate-logs/T2-threat-model.log:10). |
| T3 Runtime | PASS | The documented apply order puts the snapshot-based gate before recording decisions and distinguishes a whole-file refusal from rows left out or queued while the batch continues (docs/design/architecture/06-runtime-view.md:369, docs/design/architecture/06-runtime-view.md:392, docs/design/proposals/draft/0005-beancount-ledger.md:1265). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path search covered merged and closed or rejected work — the brief records the search and merged PR #163, and the supplied synthetic target has one base commit and no PR history to corroborate it (brief.md:32). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams and chapter 6 give implementers a clear, consistent account of match read-back, pairing eligibility, and when apply may record decisions (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/architecture/diagrams/c4-container.mermaid:43, docs/design/architecture/06-runtime-view.md:389). |

The patch was restored after the base check. The sequence grep still returns one line, now with the chosen-match exception and trade-screen counts on that same line. The old container chain went from one match to zero, and tracing the new arrows confirms that classification precedes the FX-leg gate, which precedes pairing. The prose now places the step 1 return before the gate and staging decisions. Git's whitespace and reverse-apply checks passed. The added lines are documentation and contain no capability probe.

The local full `nox -s gate` run could not install dependencies because PyPI DNS was unavailable. The frozen CI log records 3,196 passing tests, plus successful format, lint, type, licence, spelling, and docs sessions (gate-logs/C4-ci.log:118, gate-logs/C4-ci.log:148). The testenv collection gate took its no-change path because the patch touches no dependency, test module, or testenv file (gate-logs/C4-testenv-collect.log:10).

For the remaining render check, run this from the patched checkout on a host where Mermaid CLI can launch Chrome. Open both SVGs. Check that the step 6 message is fully visible and clear of the arrows, that the step 1 return precedes the gate and staging messages, and that the flow and reader edges into the FX-leg gate and transfer pairing are readable.

```bash
set -e
render_dir=$(mktemp -d ../mermaid-review.XXXXXX)
printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > "$render_dir/chrome.json"
for name in booking-run-sequence c4-container; do
  mmdc -q -p "$render_dir/chrome.json" \
    -i "docs/design/architecture/diagrams/$name.mermaid" \
    -o "$render_dir/$name.svg"
done
printf 'SVGs written to %s\n' "$render_dir"
```

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 169, diagrams-agree-with-0005

**Result:** one gap in the new step 1 text, one ordering question for the human, and one check I could not finish (rendering). The two diagram corrections held up. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/06-runtime-view.md:393-398`: the new list of gate outcomes leaves out an untouched row whose gate result *changed* without the row being *excluded*. **Failing case:** the review showed a row to an unimported account declared `open Assets:Savings EUR`, pre-marked `a`. Before apply, the directive becomes `open Assets:Savings` (any currency). The gate now returns "destination currency unknown", which 0005 `:1227-1229` queues; it is not an `out_of_scope` exclusion. The user typed nothing, so none of the three outcomes in the text applies, and read literally the row falls under "the rest of the batch goes on" and is booked. 0005 `:1234-1237` says any result on the proposed postings that differs from the one the review showed leaves the row out, reported, until a new review shows it. Suggested fix: replace "A row it now excludes with no posting typed over" with wording that covers both, such as "A row with no posting typed over that the gate now excludes, or whose gate result differs from the one the review showed".
- NEEDS-HUMAN [human] — `docs/design/architecture/06-runtime-view.md:370-374` and `:391-393`: the text puts the strict parse before the step 1 read and says the returned contracts are "for the FX-leg gate". 0005 also needs ledger facts for the parse itself. The strict parser aborts on an account "not open in the ledger" (`:3049-3050`), and for an `m`, `decide` re-runs the match predicate "on the loaded ledger" and aborts with exit 5 if it fails (`:1554-1557`). **Case:** the user types over a destination with an account the ledger never opens. That must be exit 5 with nothing recorded, but the described order has no ledger loaded at the parse, and the later use of `coa` is stated as the gate only. The brief's criterion 3 prescribes this order, and the unchanged diagram line `docs/design/architecture/diagrams/booking-run-sequence.mermaid:55` already had it, so this is not a builder slip. Decide whether these checks belong after step 1 (and the text should say so) or whether 0005 needs a follow-up.
- NEEDS-HUMAN [human] — `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`: criterion 4 (both diagrams render) is not confirmed here. `mmdc` with the brief's config exits 1 for both files because the sandbox blocks Chrome's startup (`socket() failed: Operation not permitted`). This is an environment limit, not evidence against the patch. Both patched files do parse with the installed Mermaid library (sanitizer and DOM stubbed), and a deliberately broken copy of each fails. Still open: layout, especially the 14-line message at `:71`. Run the two `mmdc` commands on a host with a browser and look at the pictures.

## Evidence

- **No red→green test exists.** `gate-logs/C4-verify.log` reports exit 77, "patch ships no test", as the brief expects for a docs-only change. The passing `gate-logs/C4-ci.log` covers lint, links, typos and the unchanged code; nothing in it checks what the diagrams say.
- **The greps are weak, as the brief admits.** `still the only candidate` counts 1 before and 1 after the patch; it passes only through the "names the exceptions" alternative, which I confirmed by reading. The `corr --> docs --> cls --> disp` count goes from 1 to 0.

## Attempted to refute, could not

- **Step 6 message** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`): it carries all three parts of 0005 `:1951-1957`. The claim is now scoped to the source account, and to its currency where the account has several, matching 0005 `:1488-1491`. A second leg of the same entry is no longer ruled out.
- **Flow order** (`docs/design/architecture/diagrams/c4-container.mermaid:43`): search, bills, classifier, FX-leg gate, pairing, disposition, batch gate, staging, as criterion 2 asks. The gate and the pairing are separate nodes.
- **Ledger inputs lost in the split** (`docs/design/architecture/diagrams/c4-container.mermaid:53-55`): the search, the gate and the pairing each have their edge from the reader again.
- **Typed-over rows** (`docs/design/architecture/06-runtime-view.md:393-398`): exit 5 for an excluded row with a typed-over posting, and queueing with the edit kept for an edit that alone makes the currency unknown, agree with 0005 `:1273-1281` and `:1237-1241`.
- **Scope:** only the three files named in criterion 5 changed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none.** The patch changes one architecture chapter and two Mermaid diagrams. No code, parser, configuration, fixture or dependency changes, and the writer, the FX-leg gate and the correlator they describe are designed only (`.oss-scanner/threat_model.md`: `correlator` is a stub). No finding is exploitable today.

I still read the changed text as the specification a later builder will follow. One gap came out of that.

- NEEDS-HUMAN [impl] — **No severity on the threat model's scale today (design text, nothing built).** `docs/design/architecture/06-runtime-view.md:393-399`: the new list of what the step 1 gate can do omits one per-row outcome, a gate result that **changed since the review without excluding the row**.
  - **Input and who controls it:** the ledger's `open` directives, which the user or another ledger editor can save between review and apply (threat model, untrusted input 4). No attacker is needed.
  - **What goes wrong:** the text covers a row the gate excludes (typed over: exit 5; not typed over: left out) and a row "whose edit alone" makes the currency unknown (queued), then says "the rest of the batch goes on". Read literally, a row outside those cases is booked. Proposal 0005 §7 (`docs/design/proposals/draft/0005-beancount-ledger.md:1231-1237`) says that a result differing from the one the review showed leaves the row out, reported, until a new review shows it.
  - **Concrete case (synthetic):** the review shows a EUR row to an unimported account `Assets:Other` opened with `EUR`, so there is no warning. The user marks it `a` and edits nothing. Before apply, the directive becomes `open Assets:Other EUR,GBP`. The gate now returns "destination currency unknown", which queues but does not exclude, and no edit caused it. 0005 leaves the row out; the new text would book it without the user having seen the warning.
  - **Mitigation already present:** the passage cites §7, and step 3 sends rows the gate touches back to 0005, so a careful builder would still find the rule.
  - **Suggested fix:** widen the "left out and reported" clause to "a row with no posting typed over that it now excludes, or any row whose result on the proposed postings differs from the one the review showed".

Checked, no finding:

- **Order in the §6.5 intro** (`06-runtime-view.md:367-377`): lock, recovery, pre-images, strict parse, version gate, ledger read, gate, and only then the recorded decisions. This matches 0005 §7 (`:1265-1269`) and the threat model's rule that a refusal records nothing.
- **Ledger-package boundary** (`06-runtime-view.md:389-392`): only the existing `coa` and `existing` contracts of 0005 §4.4 cross it, and ledger text stays inside. There is no new data flow to the model adapter, a log or a backend.
- **Chosen-match wording in the read-back** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`): it keeps exactly one entry, the match predicate, the claim per source account (and per currency where the account has several) and the review fingerprint. Ordinary matches still need a single candidate, so the match rule is not loosened.
- **Flow in the container diagram** (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `:53-55`): pairing now follows the FX-leg gate, both new nodes have their reader inputs, and both sit in the "never imports beancount" subgraph. The edge from the classifier to the model adapter is unchanged.
- **Tests:** the patch ships none, which fits a docs-only change. `C4-verify` is unverifiable for that reason, not because of a security gap.
- **Not checked:** I did not render the diagrams.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm both SVG renders on a browser-capable host — Chrome and Chrome Headless Shell were denied at startup, so the comparison reaches Mermaid source only. Local spelling and docs checks passed, frozen CI completed all eight sessions, and the bundle verifier found no pytest test (gate-logs/C4-ci.log:148, gate-logs/C4-verify.log:10).
- [ ] C5 Causal adequacy — Make the chosen match's recorded identity unique across the whole ledger — one predicate-passing entry can coexist with a second entry carrying the same ID outside the match window, and proposal 0005 refuses that ambiguous identity (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/proposals/draft/0005-beancount-ledger.md:1827).
- [ ] T5 Judgment — Confirm the affected-path search covered merged and closed or rejected work — the brief records the search and merged PR #163, and the supplied synthetic target has one base commit and no PR history to corroborate it (brief.md:32).
- [ ] Validation — fitness-to-purpose — Decide whether the rendered diagrams and chapter 6 give implementers a clear, consistent account of match read-back, pairing eligibility, and when apply may record decisions (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/architecture/diagrams/c4-container.mermaid:43, docs/design/architecture/06-runtime-view.md:389).
- [ ] `docs/design/architecture/06-runtime-view.md:393-398`: the new list of gate outcomes leaves out an untouched row whose gate result *changed* without the row being *excluded*. **Failing case:** the review showed a row to an unimported account declared `open Assets:Savings EUR`, pre-marked `a`. Before apply, the directive becomes `open Assets:Savings` (any currency). The gate now returns "destination currency unknown", which 0005 `:1227-1229` queues; it is not an `out_of_scope` exclusion. The user typed nothing, so none of the three outcomes in the text applies, and read literally the row falls under "the rest of the batch goes on" and is booked. 0005 `:1234-1237` says any result on the proposed postings that differs from the one the review showed leaves the row out, reported, until a new review shows it. Suggested fix: replace "A row it now excludes with no posting typed over" with wording that covers both, such as "A row with no posting typed over that the gate now excludes, or whose gate result differs from the one the review showed".
- [ ] `docs/design/architecture/06-runtime-view.md:370-374` and `:391-393`: the text puts the strict parse before the step 1 read and says the returned contracts are "for the FX-leg gate". 0005 also needs ledger facts for the parse itself. The strict parser aborts on an account "not open in the ledger" (`:3049-3050`), and for an `m`, `decide` re-runs the match predicate "on the loaded ledger" and aborts with exit 5 if it fails (`:1554-1557`). **Case:** the user types over a destination with an account the ledger never opens. That must be exit 5 with nothing recorded, but the described order has no ledger loaded at the parse, and the later use of `coa` is stated as the gate only. The brief's criterion 3 prescribes this order, and the unchanged diagram line `docs/design/architecture/diagrams/booking-run-sequence.mermaid:55` already had it, so this is not a builder slip. Decide whether these checks belong after step 1 (and the text should say so) or whether 0005 needs a follow-up.
- [ ] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`: criterion 4 (both diagrams render) is not confirmed here. `mmdc` with the brief's config exits 1 for both files because the sandbox blocks Chrome's startup (`socket() failed: Operation not permitted`). This is an environment limit, not evidence against the patch. Both patched files do parse with the installed Mermaid library (sanitizer and DOM stubbed), and a deliberately broken copy of each fails. Still open: layout, especially the 14-line message at `:71`. Run the two `mmdc` commands on a host with a browser and look at the pictures.
- [ ] **No severity on the threat model's scale today (design text, nothing built).** `docs/design/architecture/06-runtime-view.md:393-399`: the new list of what the step 1 gate can do omits one per-row outcome, a gate result that **changed since the review without excluding the row**.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/06-runtime-view.md docs/design/architecture/diagrams/booking-run-
- [ ] **Point 3's edit is scoped too narrowly to make chapter 6 §6.5 consistent.** The brief changes only §6.5 step 1 so that it hands contracts back "for the FX-leg gate … before any decision is recorded". The §6.5 intro (`06-runtime-view.md:367-372`) says `apply` takes the lock, recovers, checks pre-images, "and only then does what `decide` does (6.1, step 5) and books the approved rows", and the numbered list starting at `0. **Lock.**` (`:376-380`) follows. That reads as decisions recorded before steps 0 and 1. A patched step 1 would then say the opposite of the intro. Revise the scope and criterion 3 so the intro may be changed too, saying where the step 1 read, the gate and the recording of decisions fall.
- [ ] **Point 3 leaves the writer's one-call description unaddressed.** The issue says the return is undefined by "0005's writer contract". The brief answers with the reader's contracts (0005 §4.4), which define what `coa` and `existing` contain, not that *apply* hands them back midway. Chapter 5's Writer row (`05-building-block-view.md:2254`) describes "**Apply**, for a batch of approved rows: (1) *read* … (2) *filter*", with the approved rows as input before the read and no pipeline step between. `apply-in` is described as approved rows going into the ledger package (`:209`). The diagram instead has a read, a return, a gate, the decisions and only then `apply-in` (`booking-run-sequence.mermaid:58-63`). Chapter 5 is out of scope. The brief should say why that row is compatible with a two-phase apply (the lock and the step 1 hashes must survive between the two calls), or record it as a follow-up. As written, its stop rule only watches for a contradicting sentence in 0005.
- [ ] **Criterion 1 prescribes wording that is incomplete against the source it follows.** "A matched entry is still the only candidate, except a chosen match" leaves out the other exception in the same step. 0005 `:1955-1964` says that for a row the §18.1 trade screens govern, "the counts of §18.1 apply", and entries the batch just created count as claimed. Chapter 6 step 6 says the same ("Rows the trade screens govern are read back as proposal 0005 §18.1 says"). "Whose entry must still be there" is also weaker than §8.2 (`:1560-1564`): the entry must still pass the match predicate, be unclaimed by another row and keep the review fingerprint the review showed. "Still there" would accept a changed entry. Reword the required message, for example "a chosen match still meets the chosen-match conditions (other candidates may remain)", and either name the trade-screen case or say the line covers only untouched v1 matches.
- [ ] **The commands in criteria 1 and 2 can pass without the fix.** Both are single-line greps. Criterion 1 prints `0` if "still the only" and "candidate" are split by `<br/>` or reworded (the message at `:71` is already wrapped with `<br/>`). Criterion 2 prints `0` if the chain at `c4-container.mermaid:41` is merely split into two statements. The brief leaves only criterion 2's order and criterion 3's agreement to reading. State that criterion 1's required meaning is also judged by reading, and that neither grep is evidence on its own.
- [ ] T5 Judgment — Confirm the reported search covered merged and closed or rejected work for each of the three paths — the disposable target has one synthetic commit and no remote, so the brief's prior-art result could not be corroborated (`brief.md:32`).
- [ ] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `c4-container.mermaid:43` — criterion 4 (both diagrams render) is not verified here. `mmdc` with the brief's config exits 1 for both files because Chrome cannot start in my sandbox (`socket() failed: Operation not permitted`). A parse without a browser was also inconclusive, since Mermaid needs a DOM. This is a toolchain limit, not evidence of a broken diagram. No gate renders Mermaid either: the `docs` session in `gate-logs/C4-ci.log` runs only the docs lint, the link check and the ADR index. Please render both once at sign-off, and check that the step 6 message, now ten lines long, is still readable.
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took 2 seconds

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm both SVG renders on a browser-capable host — Chrome and Chrome Headless Shell were denied at startup, so the comparison reaches Mermaid source only. Local spelling and docs checks passed, frozen CI completed all eight sessions, and the bundle verifier found no pytest test (gate-logs/C4-ci.log:148, gate-logs/C4-verify.log:10).; C5 Causal adequacy — Make the chosen match's recorded identity unique across the whole ledger — one predicate-passing entry can coexist with a second entry carrying the same ID outside the match window, and proposal 0005 refuses that ambiguous identity (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/proposals/draft/0005-beancount-ledger.md:1827).; `docs/design/architecture/06-runtime-view.md:393-398`: the new list of gate outcomes leaves out an untouched row whose gate result *changed* without the row being *excluded*. **Failing case:** the review showed a row to an unimported account declared `open Assets:Savings EUR`, pre-marked `a`. Before apply, the directive becomes `open Assets:Savings` (any currency). The gate now returns "destination currency unknown", which 0005 `:1227-1229` queues; it is not an `out_of_scope` exclusion. The user typed nothing, so none of the three outcomes in the text applies, and read literally the row falls under "the rest of the batch goes on" and is booked. 0005 `:1234-1237` says any result on the proposed postings that differs from the one the review showed leaves the row out, reported, until a new review shows it. Suggested fix: replace "A row it now excludes with no posting typed over" with wording that covers both, such as "A row with no posting typed over that the gate now excludes, or whose gate result differs from the one the review showed".; **No severity on the threat model's scale today (design text, nothing built).** `docs/design/architecture/06-runtime-view.md:393-399`: the new list of what the step 1 gate can do omits one per-row outcome, a gate result that **changed since the review without excluding the row**.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
