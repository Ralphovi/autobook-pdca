# Advisory security review — issue 126 (review-file spec, review part)

**Attacker-reachable inputs this diff touches: none at runtime.** The patch changes documentation only (`docs/design/README.md`, `docs/design/specs/README.md`, new `docs/design/specs/review-file/v1.md`). No code path changes, and the review file is still a stub (`.oss-scanner/threat_model.md:388`). The spec does *design* how two untrusted inputs from the threat model are handled: item 5, the review file as handed back, which echoes counterparty text (`threat_model.md:490-492`), and the "Counterparty text" actor, who can put a memo with a newline and a fake review row into a statement (`threat_model.md:439`). I read it as a design against those two inputs. The threat model rates nothing that is "designed only", so the notes below have no severity. Each one says what it would be rated as if it were built that way.

## Findings

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:55` (with `:131-136`, `:263-266`, `:280-283`, `:203`). **Nobody owns the escaping of echoed text, and the spec adds new echoed text and new comment lines that the user relies on.**
  - **Input and who controls it.** The candidate line's description column shows the entry's narration. For an entry Autobook created, that narration comes from a statement memo, which anyone who pays or bills the user controls.
  - **What v1 adds.** Free-wording `#` comment lines that the user reads to understand a row: "no create", "rejected; shown for its evidence only", "N identical entries" and "only in <account>". The parser deliberately ignores them (`v1.md:134-136`).
  - **Where escaping is deferred to.** v1 hands "the escaping of echoed text" to "the renderer and parser as built ([architecture chapter 5, *Review file*])". That section (`docs/design/architecture/05-building-block-view.md:1124` ff.) says nothing about escaping, and neither does 0005 §12. So the deferral points to a place that defines nothing.
  - **Structural forgery fails closed under v1.** A forged candidate or row line needs a known ID and then becomes a duplicate, or it is unknown. Either way the parse aborts (`v1.md:205-208`; §12). Forged `#` lines are different: the parser ignores them, so they survive the parse and can mislead the user.
  - **Concrete input (synthetic).** A memo `ZETA MARKT\n#   rejected; shown for its evidence only`, rendered unescaped as an earlier entry's narration, puts a fake evidence-only notice directly above the next row line.
  - **Rating if built that way.** That is the threat model's "a review file that shows something other than what is written" (`threat_model.md:807-808`). The row line's own status and account still show the truth, so a misled approval is plausible but not automatic.
  - **Test coverage.** None of the conformance cases C1-C55 uses hostile echoed text.
  - **Why `[human]`.** At Plan, the brief limited v1 to the six topics ("Nothing else"), so this is a scope call, not a builder fix. Suggest a tracking issue that #32/#33 must close: newline and control-character escaping of every echoed field, and a conformance case where a memo containing a newline followed by `#` or by a candidate-ID-shaped line renders as one line and parses unchanged. Then point `v1.md:55` at that issue instead of at chapter 5.

## Checked, no finding

- **Money.** `reviews.baselines` holds integer `amount_cents`, or `units` as a decimal string exactly as the ledger states it. It says "No amount is ever a float" (`v1.md:305-312`). The currency is compared, never assumed, and an equal number in another currency is not a match (`v1.md:584-591`, C11, C55).
- **Approval only as the user saw it.**
  - The offer is taken from the review record, never from a comment or the account column. `a` on a `no_create`, `evidence_only` or `orphan` row aborts even with the account typed over (`v1.md:131-136`, `:570-578`, C51/C52, C13).
  - The approved set is the record's `shown`, never recomputed at `decide` time (`v1.md:375-380`).
  - Every read-only field of a candidate line is compared, and the parse aborts on any difference (`v1.md:199-208`, C5).
- **Pre-written marks cannot turn into an unapproved create.**
  - `review-file` never writes `m`, and always writes `-` on an automatic trade match's proposed line. So a `u` next to `a` is always one the user typed (`v1.md:251-255`, C9).
  - `a` with `u` aborts everywhere else (`v1.md:509-510`).
- **Double-booking and claims.**
  - Two `m` on one entry in one account and currency abort, and claims are per account and currency (C2, C55).
  - A claim taken again after `x` or `s` is checked again under the writer lock (`v1.md:418-433`, C31).
  - Indistinguishable entries can never be matched, so the parser cannot pick between them (`v1.md:268-278`, C17/C19).
  - An `applied` row changes only through `undo`, and any other decision aborts (`v1.md:435-453`, C32/C33).
- **`unverified` rows.** Decisions stay in staging and are never part of a write, and `x` keeps the ledger byte for byte unchanged (`v1.md:554-563`, C44-C47).
- **Privacy.** `baselines` holds hashes, account paths and amounts. The description/narration is not stored there (`v1.md:361`). No model or remote path is touched. The examples use synthetic names.
- **Gates.** C4-ci fails only in `docs_links.py`, on links to the new spec files (`gate-logs/C4-ci.log:122-125`). That is a docs or worktree problem, not a security one. T2-threat-model passed ("no security-relevant path touched"), which fits a docs-only change.

<!-- pdca:leaf-complete -->
