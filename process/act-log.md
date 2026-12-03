# Act log — Autobook PDCA

> Append-only, cross-cycle (docs 02 §ACT). Each entry records which frozen
> bundles an Act review considered, what their records exposed, the concrete
> process deltas applied (each located by a path / rule ID / template field), and
> how the next review will judge whether the delta worked. Act never re-decides a
> contribution's disposition. New entries are appended at the end of this file —
> never prepended, never inserted between existing entries.

<!-- Template for a new entry:

# Act review — <date> — cycles considered: <issue_ids>

## What the cycles' records exposed
- <pattern across one or more cycles, citing SUMMARY §6/§7/§10>

## Process deltas
- Spec template: <field added/clarified/removed>            (path)
- Ruleset: <rule added/retired/relaxed/tightened>           (path:line)
- Gates: <check added/promoted/moved>                       (path:line)
- Agent role prompts: <agents/*.md / skill adjustment>      (path:line)

## Follow-ups routed (not process deltas — work handed to an owner)
- Another bug (project/component): filed <tracker> #NNNN    (link)
- Design issue: <name> → dedicated design phase, owner <who>
- Harness/driver issue: this repo's tracker | template feedback upstream  (link)
- Other open Act item: <item> → owner <who>, next step <…>

## How effectiveness will be judged
- The next Do phases should not recreate <specific issue>. Watch the next K cycles.
-->

(no Act reviews yet)

# Act review — 2026-12-02 — cycles considered: issue_22, issue_23, issue_24, issue_25, issue_26

## What the cycles' records exposed
- **T5 prior art is NEEDS-HUMAN in 5/5 cycles** (3–6 items per SUMMARY §6, so the
  index's "2×" undercounts). Every time for the same reason: the reviewer's
  disposable target has one synthetic commit, no remote, and no GitHub access, so
  Check cannot settle what Plan already searched. This comes from the harness setup,
  not from any slice.
- **The size backstop fired in 3/5** (issue_22, issue_25, issue_26 — 6 rounds) and the
  slices were iterated through Do. All 5 cycles needed ≥3 builder attempts
  (`loop-telemetry.json`). §9 records no reason for the override.
- **The Plan advisory needed a brief revision in 5/5.** Recurring content:
  maintainer decisions taken at Plan are not on the issue thread (issue_22, 23, 24),
  and design docs are left contradicting the new behaviour (issue_23, issue_24).
- **§10 follow-ups never reached the tracker.** Merged PR Ralphovi/autobook#51
  (issue_24) still contains the literal placeholder `FOLLOW-UP-ISSUE`. The
  threat-model update that sign-off attached to it (T2 deferral in issue_22 and
  issue_24, plus the accepted kNN repeated-word dilution) was never filed.

## Process deltas
- Agreed: **move T5 prior art from Check to Plan.** The brief must record the
  path-filtered history and open/closed PR evidence, and Check stops re-running it.
  All four locations are harness-owned (rendered from eduralph/pdca-harness v0.59.0):
  `templates/brief.md.tpl:88`, `.claude/agents/planner.md:37`,
  `.claude/agents/plan-reviewer.md` (new check), `.claude/agents/reviewer.md:160-161`.
  Not patched locally, to avoid diverging from the template. Routed upstream; it lands
  here on the next `copier update`.
  Status: routed, pending upstream.
- Dropped: §9 "backstop override reason" field. The size override is manual today, and
  a harness item is already scheduled to remove the need for it
  (https://github.com/eduralph/pdca-harness/issues/719). No instance delta.

## Follow-ups routed (not process deltas — work handed to an owner)
- Harness issue (T5 → Plan): commented on upstream
  https://github.com/eduralph/pdca-harness/issues/575#issuecomment-7376484450.
  This supersedes the approach in eduralph/pdca-harness#913.
- Open Act item, owner Eduard. The human has not decided these yet; revisit at the
  next review:
  - D2 — brief fields "Plan decisions on record" (tracker comment link per decision)
    and "docs currency" (every contradicted design doc, updated or excused). Lives in
    harness-owned `templates/brief.md.tpl`, so it would go upstream.
  - D3 — publish must not leave placeholders (`FOLLOW-UP-ISSUE`, `<…>`) in
    `pr-description.md`. Harness publish leaf; would go upstream.
- Bugs in Autobook: filed in Ralphovi/autobook (human approved):
  - (a) kNN repeated-word dilution plus the threat-model update (issue_24 §6/§10;
    T2 deferrals from issue_22/issue_24):
    https://github.com/Ralphovi/autobook/issues/140. Linked from PR #51's
    `FOLLOW-UP-ISSUE` placeholder:
    https://github.com/Ralphovi/autobook/pull/51#issuecomment-7376529941
  - (b) SEPA tag split by a line break, and tags matching mid-word (issue_23 §10):
    https://github.com/Ralphovi/autobook/issues/141
  - (c) backtest builds an index for empty months (issue_25 §10):
    https://github.com/Ralphovi/autobook/issues/142
  - (d) U+2028/U+2029/U+0085 vs "one document per line" (issue_26 §10):
    https://github.com/Ralphovi/autobook/issues/143

## How effectiveness will be judged
- Once the upstream T5 change lands, the next 3 cycles should raise no T5 NEEDS-HUMAN
  in Check §6, and every brief should carry path-based prior-art evidence.
- At the next review, check whether D2/D3 were decided and whether #140–#143 were
  scheduled. #140 in particular carries an accepted risk.
