# Result — issue 196 / review-file-spec-base-grammar

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The review-file specification covers only its "review part" (R1–R6). It hands framing and encoding, the row-ID form, layout and the escaping of echoed text to #32, #194 and this issue (`v1.md:58`). The renderer and the parser have since settled all of it, but it is written down only in ch.5, as a description of what was built (`:1432-1463`, `:1543-1555`). So the two are tested against each other and not against one contract, and #197 cannot make the specification stable.
- Success criterion: In the patched tree:
  1. `v1.md` has seven new requirements after R6, with exactly these headings: `### R7. Framing and encoding`, `### R8. Header`, `### R9. Line identity`, `### R10. Columns and layout`, `### R11. Echoed text`, `### R12. Annotation lines`, `### R13. Errors`. So `grep -cE '^### R(7|8|9|10|11|12|13)\. ' v1.md` prints 7.
  2. Every item of *What each requirement states* below is there in RFC 2119 words. Each says what `review-file` writes, what the parser accepts, or both, wherever the two differ. Each requirement ends with an *Observable* paragraph (input, then outcome), as R1–R6 do.
  3. Each statement is either what the code does, or is recorded under *Open questions* as a difference. The differences known at Plan are in *Known differences*; each is recorded where that list says.
  4. *Conformance* has a case for every row of *Cases* below, numbered from **C300**, and the example E7 that *Example E7* describes.
  5. Nothing in `v1.md` hands anything to #196 any more: `grep -cE '#196|i196' v1.md` prints 0. The title, *Motivation*, *Scope*, *Conventions* and *Versioning* fit a specification of the whole file (see *Edits outside the new requirements*).
  6. Ch.5's *Review file* section points to R7–R13 and no longer restates them: `grep -cE '^- \*\*(Row ID|Layout|Comment lines|Echoed text)\b|^\*\*Framing and encoding\*\*' ch.5` prints 0. What ch.5 says there about how the code is built stays.
  7. R1–R6 and their cases keep their meaning. From the PDCA project root, each of these exits 0, with BASE the file before the patch:
     - `python3 -I results/issue_199/check-decision-table.py PATCHED`
     - `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md PATCHED`
     - `python3 -I results/issue_199/check-table-ownership.py --diff BASE PATCHED --own Status=pending`, and the same with `--own Status=unverified`
     - `python3 -I results/issue_198/check-0005-anchors.py PATCHED 0005`
  8. The front matter still says `status: draft` and `stability: unstable`.
  9. `nox -s gate` passes, and every example is visibly synthetic.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Write the review file's base grammar, as built, into `v1.md`; reduce ch.5's copy of it to a pointer; name the specification for the whole file in `docs/design/specs/README.md`. / out of scope: any code or test; any new semantics; what R1–R6 decide; the writer part (#129); the hand-back privacy check (0005 §12, #195); making the specification stable (#197); editing 0005, 0002 or AGENTS.md; the tracker.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/README.md docs/design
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

Issue #196 moves Autobook’s review-file base grammar into the draft v1 specification so the renderer and parser can be checked against one contract.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable documentation gap, gives precedence to the code for built behavior, and explicitly reserves the future D3 hint format. `brief.md:8`, `brief.md:22`, `brief.md:28`, `brief.md:36`. |
| C2 Reproduction (red pre-fix) | PASS | The stashed base reproduced all three expected counts, 0 grammar headings, 2 references handing work to #196, and 5 duplicate architecture labels. `brief.md:22`. |
| C3 Change | PASS | The changed files are the draft spec, its index, and the architecture chapter. R1–R6, E1–E6, and all 196 existing case rows match the base byte for byte. `docs/design/specs/review-file/v1.md:4`, `docs/design/specs/README.md:20`, `docs/design/architecture/05-building-block-view.md:1432`. |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the reproduced documentation red→green and direct parity checks suffice, or obtain the criterion 7 validator results. The docs-only pytest oracle exited 77 and the instance validators have no Check logs. `brief.md:15`, `gate-logs/C4-verify.log:10`. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Correct the contract for edited split amounts, kNN annotation order, and refusal precedence so independent implementations agree with the reference behavior. `docs/design/specs/review-file/v1.md:1498`, `docs/design/specs/review-file/v1.md:1516`, `docs/design/specs/review-file/v1.md:1578`. |
| T1 Structure | PASS | The draft spec gives readers one place to find the grammar and conformance cases, while the architecture chapter retains the staging record and shared constants. `docs/design/specs/review-file/v1.md:1312`, `docs/design/specs/review-file/v1.md:2257`, `docs/design/architecture/05-building-block-view.md:1439`, `docs/design/architecture/05-building-block-view.md:1518`. |
| T2 Shape | PASS | The framing limits, escaping, and privacy boundary align with the threat model’s requirements. The path scanner found no security-relevant file modification. `docs/design/specs/review-file/v1.md:1314`, `docs/design/specs/review-file/v1.md:1479`, `docs/design/specs/review-file/v1.md:1559`, `.oss-scanner/threat_model.md:556`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | N/A | The documentation-only diff changes no runtime path, dependency, test module, or test environment file. Test-environment collection was inapplicable. `gate-logs/C4-testenv-collect.log:10`. |
| T4 Contribution | N/A | The PR description and commit message are drafted after Check. The contribution gate deferred its substantive audit to the required publish rerun. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by all three changed paths, including closed or rejected work, to avoid duplicating a settled decision. The brief records searches for the spec and architecture chapter. The index and rejected-work coverage remain unverified in the one-commit target. `brief.md:33`, `docs/design/specs/README.md:20`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the corrected draft lets an independent implementer reproduce the file and refusal behavior, with the approved D3 hint and #231 exception pending. `docs/design/specs/review-file/v1.md:1544`, `docs/design/specs/review-file/v1.md:1617`, `docs/design/specs/review-file/v1.md:2653`. |

### Contract findings

- **R11, split account interpretation.** An unchanged displayed account maps back to staging for the proposed split. After a user changes the split amounts, the parser validates each destination from the saved account text against the chart. In a synthetic review with an account that displayed a space as U+FFFD, the unchanged split retained the staged account. Changing only the two amounts from 4,00 and 6,00 to 4,01 and 5,99 preserved the sum and produced “no such account in the ledger” on line 6. Qualify R11’s staged-account rule to distinguish the two paths so a conforming parser does not accept a split the reference refuses. `docs/design/specs/review-file/v1.md:1498`, `src/autobook/pipeline/review_parser.py:492`, `src/autobook/pipeline/review_parser.py:564`, `src/autobook/pipeline/review_parser.py:595`.
- **R12, kNN annotation order.** The renderer preserves the supplied candidate order. A synthetic typed row with scores .07 and .81 in that order was rendered with .07 first. Specify the order as supplied, or state the ranking precondition on the input, so independent renderers produce the same annotation. `docs/design/specs/review-file/v1.md:1516`, `src/autobook/pipeline/review_file.py:492`.
- **R13, refusal precedence.** The parser stops at the first error it detects in its validation phases. A three-line synthetic input with a valid header, a malformed row on line 2, and a tab in a comment on line 3 reported line 3. R8 already describes framing before header checks. Clarify that R13’s first error is determined by validation order, so an implementation that checks each row as it reads it does not choose a different diagnostic. `docs/design/specs/review-file/v1.md:1356`, `docs/design/specs/review-file/v1.md:1578`, `src/autobook/pipeline/review_parser.py:245`, `src/autobook/pipeline/review_parser.py:949`.

### Verification evidence

- The stash and restore checks reproduced **0 / 2 / 5 → 7 / 0 / 0**. The restored target matches the supplied patch, and `git diff --check` passed. The existing 14 proposal 0005 anchor definitions were also identical to base. These comparisons cover the existing text directly. The criterion 7 decision-table, pinned-cell, ownership, and anchor scripts and the issue #205 pin input are outside the review bundle. `brief.md:15`, `brief.md:22`.
- Re-created E7 using `write_review_file` with synthetic typed rows. The output matched the fenced example byte for byte. The parser returned three creates and one keep against the corresponding synthetic facts. Fifty selected existing renderer tests passed. The R11 example correctly uses the staged payee name, which the renderer reads from `pending.name`. The OFX adapter reads `NAME` and `MEMO` separately. `docs/design/specs/review-file/v1.md:2022`, `src/autobook/pipeline/review_file.py:774`, `src/autobook/pipeline/statement_source.py:1479`.
- The local docs and spelling sessions passed, including six docs-check tests and 187 relative links. The full local nox run could not install dependencies because PyPI DNS resolution failed. The frozen run completed all eight sessions and recorded 3,192 tests passed, with 15 deselected. The verification wrapper recorded exit 77 because the documentation patch ships no test. `gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 196

I tried to refute R7–R13 by reading them against the renderer and the parser, and by running `write_review_file` and `parse_review_file` from the target on synthetic rows. One MUST in R11 is false for the code and is not recorded as a difference. One sentence next to it is incomplete. The rest held.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1498-1500` (R11) says the parser MUST take an account column left as written, "on a row line or a posting line of a split", to mean the staged account, "never the shown text read back". **The code does not do this once the user changes an amount of a proposed split.** `_destinations` then goes to `_written_split` (`src/autobook/pipeline/review_parser.py:492-495`), which reads every part's account with `_parsed(posting.account)` (`:564`) and never uses `_typed` (`:445-459`).
  - Reproduced with a rule split whose first part is `Ausgaben:Zero<U+200B>Width`, shown as `Ausgaben:Zero<U+FFFD>Width`. Only the two amounts were edited, the row was marked `a`, and both account columns were left as written.
  - Result: exit-5 error "no such account in the ledger". If the chart also holds an account with the shown name, the file is accepted as a create to **that** account, so the shown text is read back.
  - With the amounts untouched, the staged account is kept, as R11 says. `tests/test_decide.py:900` covers only that case.
  - Beancount cannot open such an account, so no money is at risk today. But R11 and C316/C317 specify exactly these accounts, and success criterion 3 wants every such difference under *Open questions*, where questions 37–42 do not have it.
  - Fix in this patch: limit the sentence to a split whose amounts and parts are as proposed, or keep the MUST and add an open question naming the parser's behaviour. No code change is in scope.
  - The same sentence also fails for a staged destination that is literally `(split)`: the unchanged file is refused with "a split row is missing a posting line" (`review_parser.py:483`). R11 itself considers destinations that read as a placeholder (`v1.md:1492-1496`), so the same edit should cover it.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1500-1501` (R11) says the parser MUST abort on a typed-over account the ledger does not have, and gives `(none)` as the only other value. `(split)` typed over an ordinary row's account is also legal: it starts a split the user writes (`review_parser.py:483`, `:495`; 0005 §12, *A split the user writes*). Reproduced: `(split)` typed over `Ausgaben:Rest`, with `.0`, `.1` and `.2` added, is accepted as a create. An independent parser built from R11 alone would refuse that file. Name `(split)` beside `(none)` and link 0005 §12.

## Minor, no action needed from the human

- `v1.md:1334-1336` (R7) lets a row or candidate line with no description end in `…` when its columns alone are over 4096 bytes. `v1.md:1436-1437` (R10) says such a line ends with its account. The renderer does the former (`review_file.py:631-642`). An "except as R7 allows" in R10 would settle it.
- `v1.md:1626-1628` says C300 to C322 all belong to #32 and #194, but C320 (`v1.md:2277`) applies only from D3 (#41) on.

## Attempted to refute, could not

- **Greps of criteria 1, 5 and 6:** 7, 0 and 0 on the patched tree.
- **R1–R6 unchanged:** their text is byte-identical to the base, and the patch removes or edits no existing case row. The four scripts of criterion 7 are not among the inputs and no row of `check-gates.json` runs them, so their exit codes are not confirmed here.
- **E7:** regenerated from synthetic rows, it equals the block in `v1.md` byte for byte.
- **R7:** cuts of ASCII, multi-byte and spaced names stay within 4096 bytes and between characters. Question 37 (`…` on a long posting line) reproduces.
- **R8, R9:** the header, ID form, look-up and the split between exit 3 and exit 5 match `review_parser.py:62-68` and `:333-396`.
- **R11 white space:** in this Python, `str.isspace` beyond R7's categories is exactly category Zs, as stated. "OFX `NAME`, the memo is not shown" is right (`statement_source.py:1479`), and corrects the brief's "payee and memo text".
- **R12:** the comment order, and no `FX gate:` line under a no-create offer, match the output.
- **R13:** the exit codes match `cli.py:510-594`, including exit 2 with the review already recorded when standard output fails.
- **Links:** every reference in `v1.md` is defined, and every relative anchor resolves.

## On the gate evidence

- `C4-ci` passing says nothing about whether the specification is true: no gate compares R7–R13 with the code. `C4-verify` is unverifiable, as the brief expects for a docs-only patch, so criteria 2 and 3 rest on review alone. The first finding is a miss of criterion 3.
- I did not re-run the test suite, because `beancount` is not installed here. The frozen `C4-ci` log shows 3192 passed. My probes needed only the renderer and the parser, which import without it.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review: issue 196 (advisory)

**Attacker-reachable inputs:** no code changes, so no input reaches new behaviour. The patch is docs only, but it turns the handling of counterparty text (OFX `NAME`), the saved review file and (from D3) paperless correspondent and tag text into normative requirements, so I checked R7–R13 as a security contract.

- NEEDS-HUMAN [impl] — **Low** (specification wording; no code leaks today), `docs/design/specs/review-file/v1.md:1564-1566`. Input: correspondent names and tags, written by document authors or by paperless's model. R12 says they "MUST NOT reach staging, a log or an error message" and leaves out the **model backend**. `AGENTS.md:615-616` says they "never reach staging, logs or a model backend", and the threat model's "Nothing personal leaves the machine" says the same. An implementation that follows only this specification could read them back from the review file or the renderer and send them to a backend without breaking R12. The brief's wording ("never in staging, a log or an error message") has the same gap. Fix: add "or a model backend" (a shared pack and a fixture could be named too).

- NEEDS-HUMAN [impl] — **Low** (availability; reachable only once D3 builds the hint line), `docs/design/specs/review-file/v1.md:1330` and `:1336-1337`, with the hint line at `:1544`. Input: the number and length of a linked document's tags and the correspondent name, set by a document author or a model. R7 forbids cutting any `#` comment line, R12 puts no bound on the hint line, and a line over 8192 bytes makes `review-file` write nothing and exit 2. Example: one synthetic pending row whose document has 100 tags of 100 characters each blocks the review of **every** pending row. None of open questions 38–42 covers the length. Fix: add it as one more "Not decided" question for D3, without choosing an answer.

- **Low** (conformance coverage, optional), `docs/design/specs/review-file/v1.md:2257` and `:2271`. No case names U+0085, U+2028 or U+2029, the characters that some editors show as a line break. C300 and C314 would pass an implementation that rejects only ASCII controls and bidi controls, against R7's Cc/Cf/Cs/Zl/Zp rule. The code is correct (`src/autobook/pipeline/review_file.py`, `_UNSHOWABLE`; `review_parser.py`, `_decode`). Adding U+2028 to C300 and naming it in C314 would pin it.

**Checked against the code, no finding:**
- R7: limits, forbidden categories and cutting match `_decode`, `_fitted` and `write_review_file`. The posting-line cut is recorded as #231.
- R8 and R9: header, ID forms and the exit 3 / exit 5 split match `_HEADER`, `_ID` and `_proposal`.
- R10: accepted spacing, comment skipping and strict amount and date comparison match the parser.
- R11: account and currency escaping covers columns and comments (`_comments`), and the description is never parsed. An unchanged escaped column means the staged account, which the threat model already states.
- R13: the no-quoting rule matches `Refusal`, `UnshowableRowError`, `ReviewTooLargeError` and `_review_file`.
- R7 and R11 do not contradict the threat model's review-file paragraph.
- E7 and the new cases use synthetic names.

I ran no tests or reproducers. These results come from reading the source and the diff.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether the reproduced documentation red→green and direct parity checks suffice, or obtain the criterion 7 validator results. The docs-only pytest oracle exited 77 and the instance validators have no Check logs. `brief.md:15`, `gate-logs/C4-verify.log:10`.
- [ ] C5 Causal adequacy — Correct the contract for edited split amounts, kNN annotation order, and refusal precedence so independent implementations agree with the reference behavior. `docs/design/specs/review-file/v1.md:1498`, `docs/design/specs/review-file/v1.md:1516`, `docs/design/specs/review-file/v1.md:1578`.
- [ ] T5 Judgment — Confirm prior art by all three changed paths, including closed or rejected work, to avoid duplicating a settled decision. The brief records searches for the spec and architecture chapter. The index and rejected-work coverage remain unverified in the one-commit target. `brief.md:33`, `docs/design/specs/README.md:20`.
- [ ] Validation — fitness-to-purpose — Decide whether the corrected draft lets an independent implementer reproduce the file and refusal behavior, with the approved D3 hint and #231 exception pending. `docs/design/specs/review-file/v1.md:1544`, `docs/design/specs/review-file/v1.md:1617`, `docs/design/specs/review-file/v1.md:2653`.
- [ ] `docs/design/specs/review-file/v1.md:1498-1500` (R11) says the parser MUST take an account column left as written, "on a row line or a posting line of a split", to mean the staged account, "never the shown text read back". **The code does not do this once the user changes an amount of a proposed split.** `_destinations` then goes to `_written_split` (`src/autobook/pipeline/review_parser.py:492-495`), which reads every part's account with `_parsed(posting.account)` (`:564`) and never uses `_typed` (`:445-459`).
- [ ] `docs/design/specs/review-file/v1.md:1500-1501` (R11) says the parser MUST abort on a typed-over account the ledger does not have, and gives `(none)` as the only other value. `(split)` typed over an ordinary row's account is also legal: it starts a split the user writes (`review_parser.py:483`, `:495`; 0005 §12, *A split the user writes*). Reproduced: `(split)` typed over `Ausgaben:Rest`, with `.0`, `.1` and `.2` added, is accepted as a create. An independent parser built from R11 alone would refuse that file. Name `(split)` beside `(none)` and link 0005 §12.
- [ ] **Low** (specification wording; no code leaks today), `docs/design/specs/review-file/v1.md:1564-1566`. Input: correspondent names and tags, written by document authors or by paperless's model. R12 says they "MUST NOT reach staging, a log or an error message" and leaves out the **model backend**. `AGENTS.md:615-616` says they "never reach staging, logs or a model backend", and the threat model's "Nothing personal leaves the machine" says the same. An implementation that follows only this specification could read them back from the review file or the renderer and send them to a backend without breaking R12. The brief's wording ("never in staging, a log or an error message") has the same gap. Fix: add "or a model backend" (a shared pack and a fixture could be named too).
- [ ] **Low** (availability; reachable only once D3 builds the hint line), `docs/design/specs/review-file/v1.md:1330` and `:1336-1337`, with the hint line at `:1544`. Input: the number and length of a linked document's tags and the correspondent name, set by a document author or a model. R7 forbids cutting any `#` comment line, R12 puts no bound on the hint line, and a line over 8192 bytes makes `review-file` write nothing and exit 2. Example: one synthetic pending row whose document has 100 tags of 100 characters each blocks the review of **every** pending row. None of open questions 38–42 covers the length. Fix: add it as one more "Not decided" question for D3, without choosing an answer.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/05-building-block-view.md docs/design/specs/README.md docs/design
- [ ] **R12 drops rules that criterion 6 then deletes from ch.5.** The brief's "Order above a row" (brief line 80) omits two things that ch.5 `:1449-1456` states and line 136 says to replace with a pointer. (a) A candidate line's count and destination-only notes are one `#` line directly above it (`review_file.py:565-570`; only one line, joined by `; `). (b) On a no-create row there is no `FX gate:` line, and the gate results go inside the `out of scope (…): no create` comment (`review_file.py:513-515`, `:528-529`). As written, "FX gate result, each where it applies" is wrong for no-create rows. Add both to R12, and give the real tail order: pause, held match, then either no-create or evidence-only (`:520-531`), not "R4, R5, R1 and R6".
- [ ] **R11's white-space rule is narrower than the code.** Brief line 73 says white space becomes U+FFFD "in a column before the description". The renderer also does this to echoed text inside comment lines: kNN accounts (`review_file.py:494`), FX-gate account and currency (`:510`), and destination-only accounts (`:568`). All three use `_column`, not `_shown`. An implementer following R11 would keep the spaces there. ch.5 `:1461` has the same narrow wording, so this falls under line 103 (record it, do not choose silently), but the brief neither lists it nor states the true rule.
- [ ] **R10 "accepts no other spelling" is false for the amount's separator.** The parser splits on runs of U+0020 (`review_parser.py:69`, `:357`) and rebuilds the amount as `f"{tokens[3]} {tokens[4]}"` (`:330`, `:304`). So `-42,90    EUR`, with several spaces, is accepted, and so are several spaces inside `(orphaned match)` (`:328`). Brief lines 64-65 should say that "one space" is what is written and that one or more are accepted there too. Otherwise criterion 3 (each statement is what the code does) fails.
- [ ] **The hint line brings in new semantics that the brief's own scope bans and the maintainer did not ask for.** Line 28 puts "any new semantics" out of scope. Lines 100-101 then have Do write undecided behaviour into a normative spec: where `weak` stands, tag order and separator, keeping `doc candidates: <n>` (not in the decision's field list), and, when paperless is unreachable, showing `doc <id>` and still writing the review. The 2026-12-13 comment fixes the fields and says "No open question is needed". Either limit R12 to what was decided and leave these explicitly unspecified (open questions with no chosen MUST), or have the maintainer confirm the suggestions before Do. "Chosen for v1, to confirm" is a design choice made at Plan.
- [ ] **The conformance cases barely test what `review-file` writes, which is half of the goal.** The issue wants renderer and parser tested against one contract. Criterion 4 covers only "every row of *Cases*", and nearly all rows are parser refusals or acceptances; the writer side has only the long name, the oversized queue, longer IDs and the forged row. No case covers the header and column-comment lines, padding and right alignment, row and candidate order, comment-line order, U+FFFD substitution in a column, the pre-mark ban on a changed account (R11), or the hint-line form. Criterion 4 also requires an example E7, but the brief never says what E7 must show (only that its IDs have R9's form). Add writer-side rows and state E7's content.
- [ ] **The list of edits outside the new requirements misses *Motivation*.** `v1.md:18-26` presents the document only as what §18.1 leaves to it (candidate lines, approved set, replacement, "unrelated"). After the title and *Scope* change to cover the whole file, this is stale. Neither criterion 5 (title, *Scope*, *Conventions*, *Versioning*) nor lines 129-137 name it, so Do may leave it. Add it to both.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the reproduced documentation red→green and direct parity checks suffice, or obtain the criterion 7 validator results. The docs-only pytest oracle exited 77 and the instance validators have no Check logs. `brief.md:15`, `gate-logs/C4-verify.log:10`.; C5 Causal adequacy — Correct the contract for edited split amounts, kNN annotation order, and refusal precedence so independent implementations agree with the reference behavior. `docs/design/specs/review-file/v1.md:1498`, `docs/design/specs/review-file/v1.md:1516`, `docs/design/specs/review-file/v1.md:1578`.; `docs/design/specs/review-file/v1.md:1498-1500` (R11) says the parser MUST take an account column left as written, "on a row line or a posting line of a split", to mean the staged account, "never the shown text read back". **The code does not do this once the user changes an amount of a proposed split.** `_destinations` then goes to `_written_split` (`src/autobook/pipeline/review_parser.py:492-495`), which reads every part's account with `_parsed(posting.account)` (`:564`) and never uses `_typed` (`:445-459`).; `docs/design/specs/review-file/v1.md:1500-1501` (R11) says the parser MUST abort on a typed-over account the ledger does not have, and gives `(none)` as the only other value. `(split)` typed over an ordinary row's account is also legal: it starts a split the user writes (`review_parser.py:483`, `:495`; 0005 §12, *A split the user writes*). Reproduced: `(split)` typed over `Ausgaben:Rest`, with `.0`, `.1` and `.2` added, is accepted as a create. An independent parser built from R11 alone would refuse that file. Name `(split)` beside `(none)` and link 0005 §12.; **Low** (specification wording; no code leaks today), `docs/design/specs/review-file/v1.md:1564-1566`. Input: correspondent names and tags, written by document authors or by paperless's model. R12 says they "MUST NOT reach staging, a log or an error message" and leaves out the **model backend**. `AGENTS.md:615-616` says they "never reach staging, logs or a model backend", and the threat model's "Nothing personal leaves the machine" says the same. An implementation that follows only this specification could read them back from the review file or the renderer and send them to a backend without breaking R12. The brief's wording ("never in staging, a log or an error message") has the same gap. Fix: add "or a model backend" (a shared pack and a fixture could be named too).; **Low** (availability; reachable only once D3 builds the hint line), `docs/design/specs/review-file/v1.md:1330` and `:1336-1337`, with the hint line at `:1544`. Input: the number and length of a linked document's tags and the correspondent name, set by a document author or a model. R7 forbids cutting any `#` comment line, R12 puts no bound on the hint line, and a line over 8192 bytes makes `review-file` write nothing and exit 2. Example: one synthetic pending row whose document has 100 tags of 100 characters each blocks the review of **every** pending row. None of open questions 38–42 covers the length. Fix: add it as one more "Not decided" question for D3, without choosing an answer.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-23

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
