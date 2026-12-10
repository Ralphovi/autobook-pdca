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

# Act review — 2026-12-06 — cycles considered: issue_22, issue_23, issue_24, issue_25, issue_26, issue_27, issue_28, issue_29, issue_30, issue_31, issue_113, issue_114, issue_145, issue_160, issue_161

New since the 2026-12-02 review: issue_27..31, issue_113, 114, 145, 160, 161.

## What the cycles' records exposed
- **T5 prior art is still NEEDS-HUMAN in every new cycle with a patch** (e.g. issue_113,
  114, 161, 31). Expected: the agreed move to Plan has not landed upstream yet
  (eduralph/pdca-harness#575 is open, and the instance is still on template v0.59.0).
- **Briefs were written against prerequisites that had not landed** in 6 cycles (issue_24,
  25, 29, 31, 160, 161). `dependency-state.json` showed `PLANNED` while the brief targeted
  `@ main` and cited `path:line` on a base that did not exist. The plan reviewer flagged
  it every time.
- **Plan decisions not on the tracker** (item D2 from the last review) recurred in
  issue_160 and 161: the bundle has no `notes.json` or `sources/`, and binding decisions
  D1/D3/D4/D5 have no D2 and cannot be traced.
- **The size backstop fired in 9 of the 10 new cycles**, including docs-only slices of
  13–40 KB that tripped on the round count alone. The 30 → 160/161 split still left
  issue_160 at 9 rounds and 390 KB. This is already tracked upstream
  (eduralph/pdca-harness#719).
- **C4-verify was "unverifiable — patch ships no test" on 3 docs-only bundles**
  (issue_113, 114, 145). This is correct: a human has to judge docs. No delta.
- **§10 follow-ups again never reached the tracker** (about 12 items across issue_28,
  31, 113, 114, 145, 160, 161). The placeholder problem (D3) did not recur: the open PR
  bodies #162–#167 contain no `FOLLOW-UP-ISSUE`.

## Process deltas
All three are harness-owned. They are filed upstream and not patched locally; they reach
this instance on the next `copier update`.
- Agent role prompts: Plan must not brief against an unmerged dependency unless the brief
  declares "Stacks on #N" with that branch as its base. The plan reviewer treats
  `PLANNED` plus `@ main` as blocking. (`.claude/agents/planner.md`,
  `.claude/agents/plan-reviewer.md`)
  https://github.com/eduralph/pdca-harness/issues/1093. Status: routed, pending upstream.
- Spec template: D2 is now decided. Add the brief fields "Plan decisions on record"
  (a tracker comment link per binding decision) and "Docs currency".
  (`templates/brief.md.tpl`, `.claude/agents/plan-reviewer.md`)
  https://github.com/eduralph/pdca-harness/issues/1094. Status: routed, pending upstream.
- Agent role prompts: move filing of §10 follow-ups from Act into the **publish** leaf.
  On accept, publish drafts one issue per follow-up (filed with the human's approval)
  and links each one in `pr-description.md`.
  https://github.com/eduralph/pdca-harness/issues/1095. Status: routed, pending upstream.
- No delta: size backstop (already tracked as #719; the human decided no further action),
  docs-only C4 unverifiable (correct behaviour), T5 (already routed as #575).

## Follow-ups routed (not process deltas — work handed to an owner)
- Bugs in Autobook (filed in Ralphovi/autobook, approved by the human):
  - (a) `sev:critical` wording lacks a lockless-run case and a failed-read-back case
    (issue_113): https://github.com/Ralphovi/autobook/issues/168
  - (b) diagram contradictions: step 6 chosen match, FX-gated pairing, mid-apply return
    (issue_114): https://github.com/Ralphovi/autobook/issues/169
  - (c) threat model missing the "hold every source it could belong to" rule
    (issue_145): https://github.com/Ralphovi/autobook/issues/170
  - (d) superlinear refusal cost on Python ≤3.13; same-card-ID issuers cross their
    holds (issue_160): https://github.com/Ralphovi/autobook/issues/171
  - (e) pair scan depends on order within a call; every vs nearest; malformed-file
    attribution; test gaps (issue_161): https://github.com/Ralphovi/autobook/issues/172
  - (f) memo-format diagnosis lost in a carried currency (issue_31):
    https://github.com/Ralphovi/autobook/issues/173
  - (g) hash-seed flake at `tests/test_balance_chain.py:320` (issue_31):
    https://github.com/Ralphovi/autobook/issues/174
  - (h) bill matcher known gaps; **blocks #41** (issue_28):
    https://github.com/Ralphovi/autobook/issues/175
  - (i) malformed paperless metadata aborts the batch; vacuous permutation test
    (issue_28): https://github.com/Ralphovi/autobook/issues/176
- Still open from 2026-12-02: #140–#143 are filed but not yet scheduled. D3 (placeholders)
  did not recur, so it is closed with no delta.

## How effectiveness will be judged
- After harness #1093 lands: no plan-reviewer finding of the form "base does not exist /
  dependency PLANNED" in the next 3 cycles.
- After #1094 lands: every brief links its binding decisions, and no Check §6 item says
  "decisions not in the tracker record".
- After #1095 lands: the next Act review finds no unfiled §10 follow-up.
- Still open from last review: T5 should leave Check §6 once #575 lands.

# Act review — 2026-12-09 — cycles considered: issue_92, issue_141, issue_174, issue_178, issue_181

New since the 2026-12-06 review: issue_92, 141, 174, 178, 181. (The index lists all 20 frozen
cycles; the earlier 15 were reviewed on 12-02 and 12-06.)

## What the cycles' records exposed
- **Already-routed problems still recur, as expected while upstream is pending:**
  - T5/C1 prior art is NEEDS-HUMAN in issue_141, 178, 181 and 92 (#575 still open).
  - issue_92 was briefed as if #181 had recorded its decision while
    `dependency-state.json` still said `PLANNED`, the 7th occurrence (#1093 open).
  - §10 follow-ups went unfiled for the 3rd review in a row: 8 items across issue_141,
    178 and 181; PRs #184/#187/#188 link none of them (#1095 open).
  - The size backstop fired on issue_141 at 13 KB / 4 files / 2 rounds (#719).
- **New: the Plan advisory reviewer has never had a working shell.** All 23
  plan-reviewer runs, in 19 of the 20 cycles, record "Bash was unavailable"
  (`apply-seccomp … setgroups: Permission denied`), including every 12-09 cycle, so each
  brief was reviewed by reading only. The Check reviewers are not affected: they reran
  the tests (issue_174's reviewer reproduced the 13 red seeds). The host side is installed
  (`/etc/apparmor.d/pdca-harness-bwrap`, 2026-12-03), but the harness code that uses it
  (eduralph/pdca-harness#950, fixed by #1022) is only on upstream `main`. It ships in
  0.60.0 and is not in v0.59.1; the instance is on v0.59.0.
- **New: the gate worktree does not track files a patch adds or renames** (issue_92). The
  harness applies `patch.diff` without `--index`, so the target's `git ls-files`-based docs
  link checker reported 11 false broken links. The same red repeated for 3 auto-iterate
  rounds. Upstream `main` is unchanged (`template/src/pdca_harness/worktree.py:492-501`), so
  0.60.0 will not fix it.
- **Seen once, no delta:**
  - In issue_178, mutations that removed tier-4 gates survived the tests.
  - Plan advisory caught criteria that over-promise (issue_141) or contradict the scope
    (issue_181, criterion 5); catching that is plan review working.
  - The C4 test-only exit 77 in issue_174 is the expected result for a test-only patch.

## Process deltas
- No new process delta. The recurring signals are each already routed (#575, #719, #1093,
  #1094, #1095) and repeating the request adds nothing. The two new findings are a harness
  bug and an instance upgrade, routed below.

## Follow-ups routed (not process deltas — work handed to an owner)
- Harness issue, upstream: the gate worktree applies `patch.diff` without `--index`
  (issue_92 §6/§10): https://github.com/eduralph/pdca-harness/issues/1119
- Bugs in Autobook, §10 follow-ups (filed in Ralphovi/autobook, human approved):
  - (a) no guard that a space-split SEPA tag stays unrecognised (issue_141):
    https://github.com/Ralphovi/autobook/issues/190
  - (b) untested tier-4 gates and creditor-ID extraction edges, two items before
    #42/#179 (issue_178): https://github.com/Ralphovi/autobook/issues/191
  - (c) two over-strong claims in 0004's R1 result, to fix before #92 freezes it
    (issue_181): https://github.com/Ralphovi/autobook/issues/192
- Open Act item, owner Eduard: run `copier update` to v0.59.1 now (P1 fixes; a sandbox
  that fails to start is recorded as `sandbox-empty`, #934), then to 0.60.0 when it is
  released (#950/#1022, a working plan-reviewer shell). Next step: the upgrade, then confirm at
  the next review.
- Still open from earlier reviews: #140–#143 and #168–#176 are not yet scheduled.

## How effectiveness will be judged
- After the 0.60.0 update: no "Bash was unavailable" in any plan-reviewer output of the
  next 3 cycles.
- After #1119 is fixed: a patch that adds or renames files gets no false C4-ci red. Watch
  the next bundle that moves a file.
- Earlier criteria still stand for #575, #1093, #1094 and #1095.
