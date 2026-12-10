# Adversarial review — issue 182 / record-d0-d2-and-the-d3-d4-decision

Scope: a docs-only record slice, two files. C4-verify exits UNVERIFIABLE (77) by design (`gate-logs/C4-verify.log`). That is the docs-only posture the brief planned for, not a refutation. I attacked the brief's substitute red→green (the greps), the transcription, the arithmetic and the invariant.

## Refutation attempts that landed

- NEEDS-HUMAN [human] — **The invariant is still broken elsewhere in the repo. The patch makes the contradiction sharper.** The brief's *Invariant* says that no place stating D0's outcome may say "open" or "answered" against what D0 found, and its self-test says it "binds every place that states order 4's outcome". After this patch, two other documents state the opposite of what 0002 now records:
  - `docs/design/architecture/14-threat-model.md:149-151` (§14.5 *Gaps*) still says "Tag provenance through the paperless audit log: answered … which D0 confirms". But 0002 now reopens it as `**[OPEN] Tag provenance.**`, and its *D2 result* says §5.2's actor test "cannot tell a machine-set tag from a human-set one here".
  - `14-threat-model.md:152-153` and `:108` still carry "**[OPEN]** Paperless permissions … checked in D0". 0002 now says `**Paperless permissions — answered.**`.
  - `docs/design/architecture/07-deployment-view.md:81-84` still says "**[OPEN]** until D0 … D0 checks this as a setup step".

  Criterion 5 ("the patch touches only those two files") stops Do from fixing these, so this is a brief-scope gap, not a builder defect. It matters most in the threat model: the security-gap register now says a provenance control is "answered" that the project's own record says does not work on the instance. T2 passed only because no security-relevant *path* was touched (`gate-logs/T2-threat-model.log`). The human either widens scope to ch.7/ch.14 or opens a follow-up issue before sign-off.
- NEEDS-HUMAN [human] — **The table contradicts the "Coverage limits the share" bullet** (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md`, `:710-711`).
  - The bullet says "Even in 2025, the best year, there are about 8 bills per 100 rows". That reads as though 2025 had the densest bill coverage.
  - The table says otherwise. 2026 has 214 bills over 1,881 rows (≈ 11.4 per 100), against 2025's 189 / 2,447 (≈ 7.7). Yet 2026's share is 2.4 %, not 4.6 %.
  - So higher coverage did *not* raise the share in 2026. One possible cause: bills dated after the corpus cut-off at November, with no rows to pair against.
  - The text is the human's, copied verbatim (the brief forbids Do to edit it), so only the human can qualify it (sign-off item (b)/(d)). Either "best year" means best *share*, or 2026's bills need a caveat.
- NEEDS-HUMAN [human] — **Ch.9 order 4 says "done." (`docs/design/architecture/09-build-order-and-roadmap.md:47`), but D0 is not fully answered.**
  - 0002's D0 *Done when* (`0002…:541-547`) lists "original download (by version)". The *D2 result* (`:661-663`) records that version selection is "unproven".
  - The same *Done when* asks for "the Python bindings' call for setting a transaction's document link" and the statement form. The result answers neither.
  - "done." holds only if order 4 is read as ch.9's narrower "Paperless spikes for bills". The human should confirm that reading. Otherwise give D0's leftover items a home, e.g. D1/D3.
  - Related, already on the brief's sign-off list as item (d): §8 D2's rule (`0002…:575-576`) says a small share means "this proposal stops at D1". Keeping D3 goes past that stop, and only the "revised" framing covers it.

## Refutation attempts that failed (evidence holds)

- **Red→green greps.** I ran them on `HEAD` (the pre-fix base `c63d642`) and on the patched worktree at `$PDCA_TARGET`.
  - The eight table lines, `**Decision: keep D3; defer D4.**`, `**Status:** deferred until there is meaningful demand`, `**[OPEN] Tag provenance.**` and `**Paperless permissions — answered.**` each go from 0 to 1 hit.
  - "Tag provenance — answered" and "D0 checks this; open until it does" go from 1 to 0.
  - `^## D2 result$` gives exactly one hit, at `0002…:653`, immediately before `## Graduation criteria`.
  - In ch.9, "no such report is recorded, so the decision is open" goes to 0. "Decision: keep D3; defer D4" hits only `:47`, and "D4 is deferred until there is meaningful demand" hits only `:55`.
- **Transcription.** Each of the 5 brief blocks matches the inserted text token for token (whitespace-normalised), so there is no figure drift. The table lines match byte for byte.
- **Internal arithmetic.**
  - The period rows add up to every total: 21,328 rows, 716 bills, 13,438 abstained, 163 linked, 30/94/39. The 2024–2026 row adds up from its three years.
  - 253 + 408 + 20,667 = 21,328, and the percentages are correct to 0.1 %.
  - 716 + 46 = 762, 192/253 = 75.9 %, 7/253 = 2.8 %, 122 − 85 = 37.
- **Table structure.** Ch.9 rows `:47` and `:55` keep 7 `|` separators before and after, so no `|` was added inside a cell.
- **Front matter and links.** 0002 stays `status: draft` in `draft/`. The `#d2-result` fragment matches the only `## D2 result` heading.
- **Gate and privacy.** `nox -s gate` is green, docs and typos included (`gate-logs/C4-ci.log:120-128`). A scan of the added lines found no local paths, file names, currency amounts or names.

<!-- pdca:leaf-complete -->
