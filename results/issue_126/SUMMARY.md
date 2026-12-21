# Result — issue 126 / review-file-spec-review-part

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: A normative draft spec of the review file's review part exists at `docs/design/specs/review-file/v1.md` (`type: spec`, `status: draft`, `version: v1`, `stability: unstable`, `tracking-issue: 126`), from ADR-0004's template. It settles #126's six topics precisely enough that #32 can render them and #194 can parse and record them, and it references everything else to where it is already defined.
- Success criterion: In the patched tree:
  - (1) `v1.md` exists with the front matter above, the template's sections (Motivation, Scope, Conventions, Requirements, Versioning and compatibility, Conformance, Open questions) and the DRAFT banner with RFC 2119 keywords.
  - (2) `docs/design/specs/README.md` indexes it with its status. `docs/design/README.md` no longer says "Autobook has **no specification yet**", names the review-file spec as the first, and keeps the note that the ledger entry format is specified with the writer.
  - (3) Requirements has six numbered normative subsections, R1–R6, one per topic (*Design*). Each states at least one observable input → outcome (accepted and what is recorded, or exit 5 / exit 3 with nothing recorded).
  - (4) Conformance gives synthetic example files inline and a case table mapping every case to an R-number. It includes **every** case named under *Settled at Plan* and *Kept from v3*. A case named there and missing from the table fails this criterion.
  - (5) Scope names each part of the file the spec does not define, with its owner. No Requirements subsection restates the row format, split lines, statuses in general, the header or the stale-review refusal. The framing/encoding/row-ID-form/escaping row names **#32, #194 and #196** and does **not** link architecture chapter 5.
  - (6) `nox -s gate` passes, including `nox -s docs` (`docs/tools/lint_docs.py`, `.github/docs-check/docs_links.py`). Every relative link in the new files resolves, and links stay links: no relative link is turned into inline code to get past the checker.
  - (7) Every fixture is visibly synthetic (`MUSTERMARKT`, `ZETA MARKT`, `Ausgaben:Lebensmittel`, …): no real memo, IBAN, creditor ID, counterparty, employer or bank name.
  - (8) The spec cites proposal 0005 by **section anchor only**, never by line number.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The review part of the review-file spec, limited to #126's six topics, starting from `sources/v1-draft-iteration-v3.md`, plus the specs index and the one paragraph of `docs/design/README.md`. / out of scope:
  - the writer part: `apply-in`, the batch journal, recovery's use of the approved set, and how apply queues a row (0005 §18.1 assigns it to order 8, #129). Where a review-side rule has an apply-side consequence, the spec states it in one sentence and points to the writer part;
  - framing and encoding limits, the displayed row-ID form, layout and the escaping of echoed text: #32 (renderer) and #194 (parser) build them, and #196 writes them into the spec;
  - everything 0005 §12, §10.3 and AGENTS.md define (row format, split lines, statuses in general, header, stale refusal, hand-back privacy check);
  - any code; any edit to proposal 0005 or 0004; making the spec `stable` (#197); editing tracker issues.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — N/A — close disposition (no patch to verify)
- C3 Change: none — patch.diff
- C4 Verification (red→green): none — N/A — close disposition (no patch to verify)
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — N/A — close disposition (no patch to verify)
- T2 Shape: none — N/A — close disposition (no patch to verify)
- T3 Runtime: none — N/A — close disposition (no patch to verify)
- T4 Contribution: none — N/A — close disposition (no patch to verify)
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — SKIPPED (close disposition)

The reviewer leaf was skipped: this bundle's Plan concluded a close / no-fix disposition (split), so there is no patch to review.

- NEEDS-HUMAN — Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.


## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Confirm the close disposition 'split' (no patch was built). Override to a fix path (iterate-to-Do) if the close is wrong.
- [x] C3 Change — Confirm or accept the brief’s affected-path prior-art search for merged and closed/rejected work — the patch is confined to the three planned docs, but the disposable target has only a synthetic base commit and no remote, so the claimed #123/#158 comparison cannot be independently corroborated here (`brief.md:60`, `docs/design/specs/README.md:17`).
- [x] **Open question 12 (`v1.md:586-588`) has a high cost and should be a deliberate sign-off decision, not a default.** "`review-file` never writes `m`" combines with R4 (`v1.md:328-340`). Every routine re-review saved without re-marking would then silently withdraw each recorded chosen match. For a rebound orphan, it would also restore the orphaned claim and **pause matching for the whole account again** (C17's behaviour, triggered by accident). 0005 §8.2 (`:1338`, `:1349-1351`: "The candidate line stays in the review file regenerated from it … the same rebind seen again") at least suggests the choice is expected to reappear. The spec lists this as "chosen for v1, to confirm", and the human should confirm it explicitly.
- [x] **R1 cites a threat-model line that does not exist, and the threat model's real review-file entries are left out.** The brief says R1 enforces "the threat model's 'oversized files'". The word "oversized" appears in no `*.md` in the target. Meanwhile the threat models that do exist name review-file threats that no R-item covers. `.oss-scanner/threat_model.md:439` lists the attack "a memo with a newline and a fake review row". `:490-492` says "the file also echoes memo text, so its structure (row boundaries, IDs, status characters) must come from the parser, not from what the text looks like". `docs/design/architecture/14-threat-model.md:76` says "the parser checks that all postings, the source posting included, sum to exactly zero". R4 calls the description the free-text last column but never says how the **renderer** escapes or neutralises newlines, `#`, tabs and control characters in a memo. R1 only covers the parser refusing control characters, so a memo containing one would make every file that holds it unparseable. Fix: add the threat models to *Citations expected*, give R4 (or a new item) a renderer-side escaping rule, add "memo with a newline and a fake row" to the Conformance abuse list, and either add the split sum-to-zero check to R8 or drop it on purpose. Do the same for the size limit: cite a real source or mark it "chosen for v1".
- [x] **R3 leaves "shortest-unique prefix" open, but the ID generator makes a prefix useless.** `src/autobook/staging.py:713-722` builds the ULID with the 48-bit millisecond time first, and `:715-716` increments only the random tail within one millisecond. Rows proposed in one run therefore share a long timestamp prefix, and same-millisecond IDs differ only in their last characters. A "shortest-unique prefix of at least N" would grow to nearly all 26 characters for exactly the rows a review lists. The §12 example's 6-hex form (`0005:2484`) cannot be a prefix of `AB-<ULID>` either. The brief should rule the prefix option out now and choose between the full ID and a suffix or per-review index. Otherwise Do may spec a scheme that #32's tests will break.
- [x] **Three requirements rest on tracker text that is not in the bundle.** R9's "two `m` … abort", R11's "implicit withdrawal only for `approved`" and R12's `s`-is-a-no-op are each credited to a "#33 amendment". The Ordering note also says #32/#33 "defer 'the exact representation'" to this spec. But `notes.json` holds only #126, and `sources/` has neither #32's nor #33's body. Do "reads ONLY this file", and the reviewer has no source to check those paraphrases against. A wrong summary would go straight into the contract. Either add the #32/#33 bodies (with their amendment comments) to `sources/`, or quote each amendment's text in the brief.
- [x] **The issue's *Done when* is deliberately left unmet, and the brief does not handle closing the issue.** `notes.json` says: "Done when: The specification is stable, and #32 and #33 point to it." The brief chooses `status: draft` and leaves pointing #32/#33 at the spec out of scope, with the human's sign-off. But it never says the PR must use `Refs #126` rather than `Closes #126`. It also names no tracker item for "made stable in a later change, once #33 has merged". As written, merging could close #126 with neither condition met, and the stabilising step would have no issue to track it. The brief should state the PR keyword and name, or ask for, a follow-up issue.
- [x] **Scope goes well beyond the issue's list, and the success criterion cannot verify the extra.** The issue's *Scope* lists six §18.1 topics: candidate lines, indistinguishable/destination-only candidates, the approved set, replacement/withdrawal, "unrelated", and statuses on unverified/FX/multi-currency rows. The brief adds the whole grammar: R1 framing and encoding, R2 header, R3 IDs, R4 columns, R5 annotations, R7 pre-marking, R8 splits, plus an unnumbered *Errors* requirement. Many of these are new normative inventions (line and size limits, CRLF policy, NFC, bidi) with no source. Decision (b) covers row *kinds*, not file framing, so this is arguably a second, larger change than the one the issue scoped. It may be the right call, since a candidate line cannot be specified without a row grammar, but the human should approve it as such. Separately, criterion (3) "concrete enough to write a test against" can only be checked by judgement. *Errors* sits outside R1–R14, so criterion (3) does not cover it at all. Give it a number (R15) so it falls under the criterion.
- [x] **The line citations will drift when #186 lands in the same wave.** The brief pins sources at `67232fc` and says #186 "amends proposal 0005 §6.1". §6.1 starts at `0005:847`, before §11, §12 and §18.1. Whichever of the two merges second will find every `0005:NNNN` in `build-notes.md` and the brief off by #186's line delta. The file sets are disjoint, so this is not a merge conflict, but Do's rule to "cite path:line on `main`" becomes ambiguous. Pin the citations to `67232fc` explicitly, or cite only section anchors in the spec.
- [x] C1 Spec — Confirm prior-art coverage for the changed design map before sign-off. The six acceptance topics are checkable, and the brief records a path search for `docs/design/specs/` and a topic search of closed PRs, but not closed or rejected work by the design-map path. The snapshot contains only the synthetic base commit (`brief.md:24`, `brief.md:60`, `docs/design/README.md:23`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
