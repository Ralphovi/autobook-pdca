# Adversarial review: issue_210 (unverified cells, G1, E4)

Lens: try to show that the red→green evidence is wrong and that the reviewer was misled. All `path:line` citations are against the patched target at `$PDCA_TARGET` (`docs/design/specs/review-file/v1.md`, shortened to `v1.md`; 0005 is `docs/design/proposals/draft/0005-beancount-ledger.md`).

## Evidence

- NEEDS-HUMAN [human] — **The binding red→green proof could not be reproduced here, so this verdict is provisional.** The fix is docs-only. `gate-logs/C4-verify.log` is `exit 77 / unverifiable` because the patch ships no test. `gate-logs/C4-ci.log` shows only that `nox -s gate` passed, `docs` included. The checks that actually bind the outcome are (T), (R), (K) and (8). They are harness scripts, and neither they nor `checker-outputs.txt` are in this sandbox. So the claims "(T) 3360 cells, 0 uncovered" and "(K) 9/9" cannot be checked here. That a gate is missing is not evidence that the fix is wrong. The human's deterministic re-run at sign-off is the only proof. What I could re-run on the patched tree passed:
  - the (P) grep prints `0`;
  - `#211`/`i211` appears only at `v1.md:1073`, `v1.md:1538`, `v1.md:1728` and the link definition `v1.md:2342`, which is the brief's allowed set;
  - the `[s182]` anchor resolves to the heading at 0005:3402.

## Fix: concrete cases tried

- NEEDS-HUMAN [impl] — **Nothing the spec names records the posting accounts of Y, so C184's exit 0 lacks a source.**
  - **What G1 promises.** G1's reach for an entry that can no longer be located (`v1.md:973-976`) is every row whose source account is one the entry posted to "when its row wrote or matched it, as the approval evidence and check inputs that staging keeps with that row record it ([§10.4])". In 0005 those are the evidence and inputs "the journal held" (0005:2219-2221), recorded when the batch was applied.
  - **Where that fails.** In C184 (`v1.md:1899`), `1c3e5a`'s claim on Y comes from C181's **staging-only rebind**, recorded *after* `resolve` left the row `unverified`. The journal never held Y. The rebind cell (`v1.md:856`) records only `matched_entry`, `match_source`, `human_correction` and the approval, not Y's postings. Question 35 (`v1.md:2226-2237`) assumes only that the *claim* survives.
  - **Failing case.** Take C184, but at the time of the rebind Y's other posting is to `Aktiva:Bank:Haushaltskonto` rather than `Ausgaben:Lebensmittel`. Y' then reaches `0b1c2d` and `2d4f6a`, and `x` must exit 5. As written, the spec cannot tell this case apart from C184, because the data that decides it is recorded nowhere the spec names. Under the spec's own "never guess" rule (0005:1370), the result should be a refusal, not the exit 0 C184 gives.
  - **Fix.** Make question 35 (or the rebind cell) state that the evidence kept with an `unverified` row also records the posting accounts of an entry rebound while the row is `unverified`, as a v1 assumption the recovery specification can revise. Alternatively, have G1's reach cite the review record that showed Y's line. This is a wording fix and changes no outcome.

- NEEDS-HUMAN [impl] — **U1 drops candidate lines that both the *Conformance* rule and the C172 chain variant require.**
  - **The rule.** *Conformance* says "within an example, every entry a row's screens find is shown under that row" (`v1.md:1316-1317`). E4 itself says that the entry each of `0b1c2d` and `2d4f6a` wrote "is a candidate of the other" (`v1.md:1521`).
  - **The gap.** U1 (`v1.md:1535-1538` and its block) shows no candidate line under either row. It says it shows "only the candidate lines the cases mark".
  - **The contradiction.** The C172 chain variant (`v1.md:1887`) uses a review "written as U1 is" that *does* show the unmarked `-` lines of the same kind. C13 (`v1.md:1728`) also shows R under an `unverified` row. So, within one example, the spec both shows and hides these lines, and the chain and C13 make claims about rendering an `unverified` row, which U1 calls #211's.
  - **Effect.** No `decide` outcome changes, because G1 judges the live ledger (`v1.md:936-938`).
  - **Fix.** Either add the two mutual candidate lines to U1, or narrow the *Conformance* sentence for `unverified` rows and phrase the chain's and C13's lines as case data.

## Refutations tried that did not hold

- **C179, stale confirm (`v1.md:1894`).** I tried to make W1 exit 3 instead of 5. That would need U1's reapproval to bump the row's revision. In 0005 the revision moves only on a re-proposal, a rejection or `resolve` (0005:1640-1641, 2229-2232), so W1 stays current. The cell for `chosen` / `confirm` / `Same = no` (`v1.md:852`) then gives exit 5. **Holds.**
- **C172's one-way and both-edited variants against G1's edited-entry rule (`v1.md:960-963`).**
  - "An edit never releases a hard hold" means the edited entries still hold each other.
  - The pairing clause (`v1.md:935-936`) excludes edited entries from pairing.
  - Refusal bullet 2 (`v1.md:944-945`) then gives exit 5.

  The variants are consistent, and so is removing an `autobook-id` instead of editing (the unlocatable class gives exit 5 the same way). **Holds.**
- **C184 with a second row (`v1.md:1899`).** `5e7a9c` (−12,00 EUR, 2026-09-20) is held by X' and Y' only through the unlocatable reach. Its own entry is no hard hold on `1c3e5a`, which is a match row and does not screen it. So the one-way refusal applies, and it does not overreach. **Holds.**
- **Trade-with-settlement groups.** I asked whether C173's `x` on `3b5d7f` alone breaks §10.4's "a trade with its settlement rows" (0005:2234). Trade groups are S2 (0005:3476-3479), and E4 has no S2 row. **Not a defect** within this scope.
- **Table spot-checks.** I walked the cells for the orphan offer, `Same` and `Edited` (`v1.md:842-858`) through C13, C171, C175, C180, C183, C185 and C186. Each case lands on exactly one cell, and the outcomes match. I found no overlap or gap by hand (full coverage is (T)'s job; see the first bullet).
- **Rubric surfaces.** No decision on an `unverified` row reaches the write batch. Every case leaves the ledger byte-identical or "as the user left it". No refusal records anything. No write, ID or document surface is touched. **Nothing found.**
- **Minor, not escalated.** The brief asks that G1 and the precedence sentence call G1 the "step-4" override. The spec has no step numbering: it places G1 in stage 2 and calls it "the one rule here that overrides an outcome of the decide table" (`v1.md:719-722`), which carries the same meaning.

<!-- pdca:leaf-complete -->
