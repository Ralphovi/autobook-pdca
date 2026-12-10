Bash was unavailable in this run (sandbox failed to start: `apply-seccomp: … Permission denied`); the review used Read, Grep and Glob only.

# Plan advisory — plan-reviewer — #182 record-d0-d2-and-the-d3-d4-decision

What I checked: every `path:line` the brief cites against the target, and every number in the blocks. The citations are all correct: 0002 `:533`, `:575-577`, `:591-600`, `:650-655`, `:717-725`; ch.9 `:12`, `:46`, `:47`, `:55`; 0004 `:236`/`:281`; and `lint_docs.py:14` ("NOT checked: … line length"). The blocks are internally consistent:
- 253+408+20,667 = 21,328.
- The period rows sum to 21,328 / 716 / 13,438 / 163 / 30 / 94 / 39.
- Every share and percentage rounds correctly, and the 2024–2026 aggregate row checks out.

So the transcription and the edit sites are sound. The findings below are about what the plan records and leaves out, not about mechanics.

- NEEDS-HUMAN — **The tracker has no record of the decision or the figures; the brief is the only source for them.** `notes.json` has `"comments":[]`. The issue body asks for one of "build D3 and D4 as planned, revise, or drop" and contains no figures. Everything in the blocks rests on the brief's own claims:
  - the D0 answers;
  - all counts;
  - "They decided: **keep D3, defer D4**".

  Check can only grep the patch against the brief (criterion 1, *Falsifiability*: "The human's report … are not an input to Do or Check"). So the transcription check is circular, and nothing reviewable shows that the human actually made this decision. Suggested revision: before sign-off, the human posts a counts-only comment on #182 stating the decision (and ideally the headline figures), and the brief cites it. Alternatively, the brief states explicitly that sign-off is where the human confirms the decision and figures.

- NEEDS-HUMAN — **The decision contradicts 0002's own pre-registered stopping rule, and the recorded text does not say so.** 0002 `:575-576`: "If that last share is small, this proposal stops at D1 and is revised." The result block shows the share is small: 1.2 % overall, 4.6 % at best. It also says D4 would "reach a few percent of the residual at most". Yet the block says "keep D3". D1 has been dropped (ch.9 `:65`), so "stops at D1" no longer means anything, and keeping D3 is a real departure from the rule. The *Decision* paragraph and the ch.9 order-4 text should say so in one clause, e.g. "the share is small, so per §8 D2 the proposal is revised: D3 is kept because…". Otherwise a reader holding `:575-576` next to the new section sees two statements that disagree. That breaks the brief's own *Invariant* ("they do not disagree"), and the brief even lists `:575-577` among that invariant's sources.

- NEEDS-HUMAN — **Order 4 is marked `done.`, but its stated outcome has not happened.** The order-4 *Proves* cell (ch.9 `:47`) says "**proposal 0002 is accepted or revised on this report.**" The order-3 row the brief takes as its model (`:46`) closes with "**Decision: proceed**; proposal 0004 is accepted." This bundle sets order 4 to `done.` but explicitly does neither:
  - it does not accept 0002 (front matter stays `draft`; out of scope);
  - it does not revise 0002 (§8's order line, Graduation criterion 4 and D4's "Stopping point: yes — the proposal graduates here" (`:600`) all stay).

  The brief also says "no issue tracks [acceptance] yet". The result is a `done` row whose decision-point consequence has no owner. Two possible fixes:
  - (a) write the status as `done, apart from accepting or revising proposal 0002 (#NNN)` and open that issue;
  - (b) state in the ch.9 block that the D4 status bullet is the revision.

  Either way, the human should choose this at sign-off rather than leave it implicit.

- NEEDS-HUMAN — **A deferred D4 leaves 0002 with no way to graduate, and the patch adds that contradiction itself.** The new D4 bullet "**Status:** deferred until there is meaningful demand" (criterion 2) sits directly under `:600` "Stopping point: yes — the proposal graduates here". Graduation criterion 4 (`:659-661`) still requires D4's shadow-mode precision. Criterion 5 freezes `:650-663`. So after this patch, 0002 contradicts itself in two adjacent lines: it graduates at a milestone that is deferred with no end date. The brief defers this to "acceptance is the human's separate step". That is defensible only if the step exists, which ties back to the previous finding. At minimum, the D4 status bullet could add "graduation is settled when 0002 is accepted or revised".

- NEEDS-HUMAN — **The stale-text sweep stops at *Open questions*, but §5.2 and *Risks* make the same claim D0 just refuted.** The new *[OPEN] Tag provenance* bullet says "§5.2's actor test does not work as written". But §5.2 `:431-436` ("AI-suggestion workflows are recorded as `System`") and *Risks* `:677-678` ("audit-log provenance adds a structural one") still state it as fact, and criterion 5 freezes §5.2. That is defensible as "D4 deferred, revisit then", but the *Invariant* says neither document may "still say 'open' or 'answered' against what D0 found". §5.2 now does exactly that. Either narrow the invariant to the sites the brief touches, or accept that §5.2 and Risks are left stale on purpose and say so in *out of scope*.

- NEEDS-HUMAN — **Some figures have no stated source.** *Falsifiability* says "Every figure in the blocks was re-derived at Plan from the two local linkage reports … and the D0 answers file." These two figures do not plausibly come from either:
  - the exact-amount sample: "On a sample of 133 bills, 85 of the 122 in euros … Four independent readings of the 37 … same total for 36";
  - "The 2,319 documents that had none were given one before the run".

  The issue's scope is the D0 checks plus the linkage report. A side analysis that re-reads bill totals with a model four times is extra work the thread does not ask for, and the brief's provenance claim does not cover it. Also, "in euros" and "the AI filing on this instance runs outside paperless" describe the author's setup. They break no listed privacy class, but they go beyond "counts only". The human should confirm that these figures are theirs and that they want them in the record, or drop that bullet.

- NEEDS-HUMAN — **(minor) "Keep D3, links wherever one exists" sits uneasily with §4.2/§4.4.** Under §4.2 (`:309-317`), a bill whose correspondent has no *confirmed* association is only a `weak` match ("a hint only"). The new block itself reports that agreement is poor ("83 against 13 since 2024 … Few associations would be confirmed"). So the case for D3 ("links a booking to its bill wherever one exists") needs §4.2/§4.4 to allow writing document links for weak matches. Otherwise D3's reach is just as limited as D4's. This is worth one sentence in the *Decision* paragraph, or a human check, before it becomes the recorded rationale.

I tried to fault the target, the dependencies and the mechanical criteria, and could not:
- `Ralphovi/autobook @ main` is consistent with the bundle.
- The issue declares no `Depends on` / `Stacks on` ids as scheduling fields, and the issue's prerequisites (#27/#28/#29) are listed as built.
- The greps in criteria 1–4 are deterministic, and their RED state matches the current target.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
