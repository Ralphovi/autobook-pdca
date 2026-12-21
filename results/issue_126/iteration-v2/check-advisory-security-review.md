# Security review: issue 126, review-file spec (review part), draft v1

**Attacker-reachable inputs this diff touches:** no code. The patch is documentation only: `docs/design/README.md`, `docs/design/specs/README.md` and the new `docs/design/specs/review-file/v1.md`. It prescribes how two untrusted surfaces in the threat model (`.oss-scanner/threat_model.md`, *Where untrusted input enters*) will be handled once built:
- item 5, the review file as handed back, including echoed memo and narration text;
- item 4, ledger entries written by other writers, shown as candidates.

I therefore reviewed the spec as the future contract for those inputs. Severities use the threat model's scale.

## Findings

- NEEDS-HUMAN [impl] — **High if reachable (a create booked over an entry that already exists, i.e. a double booking).** `docs/design/specs/review-file/v1.md:212-219` (R1, *An automatic trade match*) conflicts with `:434-440` and `:471-479` (R5, `u` legality and *Keeping and replacing it*).
  - **Input:** the review file the user hands back. The user controls it, but the conflicting mark is written by `review-file` itself.
  - **The two meanings of `u`:**
    - Under R1, `a` on the row line plus `u` on the proposed match's line means "create over the shown match": `decide` clears `matched_entry` and records a create.
    - Under R5, `u` is also a stored judgement. `review-file` MUST re-render it on any line whose entries the judgement in force covers, and R5 makes `u` legal on the lines of a row's settlement evidence.
    - Under R1's one-line-per-entry rule (`:149-154`, C8), an entry can be both the kind-`m` proposed trade match and part of that row's settlement evidence.
  - **Sequence that shows it (synthetic data):**
    1. File 1: trade row `a07c31` (offer `full`, automatic trade match on `a07c31.mb44d0e91f2a6`, the same entry also in its settlement evidence) is saved as `s` with `u` on that line. Under R5 this is legal and records `unrelated`. The row stays unbooked.
    2. The next review shows the row again. Because the judgement covers the line, R5 obliges the renderer to write `u` on `a07c31.mb44d0e91f2a6`.
    3. The user types `a` meaning "confirm the match". The parser reads `a` + `u` as R1's create-over: `matched_entry` is cleared and the hand-written entry gets a second booking at apply.
  - **Ambiguity:** in step 1 the spec does not say whether `u` on that line under `s` is an R5 judgement or invalid (R1 only aborts the `?` + `u` case).
  - **Suggested fix:** either `review-file` never renders a stored judgement as `u` on an automatic trade match's proposed-match line, or `u` on that line is legal only as R1's create-over (so it aborts with `s`/`x`). Add a conformance case for the sequence above.
  - **Not confirmed:** I could not establish that settlement evidence can contain the exact-amount proposed match. R1 calls settlement evidence "at another amount" at `:161-163`, but R5's legality rule does not require it. If it cannot overlap, a single sentence in the spec saying so settles this finding.

## Checked, no finding

- **Echoed text / forged rows (threat model item 5).**
  - The spec bases every decision on IDs and marks only. Candidate IDs must match the review record exactly. Read-only fields are compared and any difference aborts (`:176-186`). A missing or extra candidate line aborts. A description (narration) is never compared or used (`:180`).
  - A forged line injected through narration therefore either duplicates an ID or adds an unknown one. Both abort (exit 5, nothing recorded), so it fails closed.
  - Escaping of echoed text is explicitly out of v1 (`:55`), and the brief routes it to #32/#194/#196. That deferral is tracked, so I did not raise it.
- **Truncated 12-hex candidate IDs.** A prefix collision gives a duplicate ID, which aborts under §12 (Open questions, last bullet). Worst case is a blocked review for that row, not a wrong booking.
- **Approval binding (R3).**
  - `approved` binds to the record's `shown` with per-entry identity, fingerprint and count. It is never recomputed at `decide`.
  - An empty set is distinct from no set (`:345-354`), so an entry that appears later is a difference.
  - At most one record per row holds an approval. `m` is re-checked under the writer lock.
- **Money in `reviews.baselines`.** Amounts are integer `amount_cents`, and non-cent units are decimal strings. "No amount is ever a float" (`:264-271`).
- **Double-booking and claims.**
  - Claims are per account and currency (R6, C42).
  - `m` on an indistinguishable line or a destination-only candidate aborts (R2).
  - Two `m` on one entry in one account and currency aborts (C2).
  - A decision on an applied row is a no-op or aborts (R4, C23/C24). This blocks a re-run of `apply --from` from booking twice.
- **No-create rows.** `a` aborts against the recorded offer whatever the account column says (C38/C39). The `#` comment is informational only, never parsed (`:131-133`).
- **`unverified` rows.** Decisions are staging-only. `x` is group-aware and bumps revisions, so a stale `a` elsewhere is refused (exit 3, C34).
- **Privacy.** `baselines` holds identities, fingerprints, dates, amounts and accounts, never narration or memo. All examples use synthetic names. The only account name added to the file is the destination-account comment, which stays local.
- **Tests.** The patch ships no tests, which is expected for a spec (gate C4-verify is "unverifiable: patch ships no test"). The conformance table includes attacker-relevant abort cases (C4 unknown ID, C5 edited read-only field, C37–C39 `a` on no-create). The gap in the finding above is the one sequence it lacks.

<!-- pdca:leaf-complete -->
