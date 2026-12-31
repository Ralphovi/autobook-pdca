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

# Act review — 2026-12-14 — cycles considered: issue_32, issue_35, issue_42, issue_126, issue_179, issue_182, issue_186, issue_194, issue_195, issue_198, issue_199, issue_203, issue_204, issue_205, issue_210, issue_239, issue_240, issue_242, issue_243, issue_245, issue_246

New since the 2026-12-09 review: the 21 cycles above. The index lists 41 frozen cycles; the
other 20 were reviewed on 12-02, 12-06 and 12-09.

## What the cycles' records exposed
- **Problems already routed keep recurring, as expected while upstream is pending:**
  - T5/C1 prior art is NEEDS-HUMAN in every cycle with a patch (#575 open).
  - Briefs were written against unmerged prerequisites (`PLANNED` while targeting
    `@ main`) in issue_195, 199, 205, 240, 42 and 243. In issue_205, Do also ran without
    `PDCA_VERIFY_BASE` and built anyway (#1093 open).
  - The size backstop fired in 10 cycles. The human overrode it for the 5th time in
    issue_243 (183 KB) (upstream #719, local Ralphovi/autobook-pdca#43).
  - §10 follow-ups went unfiled for the 4th review in a row: about 25 items, only
    issue_203's reached the tracker (#1095 open). Filed below.
  - The plan reviewer still has no shell, because the instance is still on v0.59.0.
- **Split children are planned without the tracker record** (7 cycles):
  - issue_194, 195, 239 and 245 have no `notes.json` at all.
  - issue_203, 205 and 210 got `notes.json` and `sources/` only *after* the first plan
    review (file timestamps, e.g. issue_205: review 12-13T17:57, notes 12-14T00:40).
  - The copy in the harness is correct (`src/pdca_harness/leaves.py:4146-4150`); the inputs
    simply do not exist yet when the review runs. Already upstream as
    eduralph/pdca-harness#761 (and #641), so no new filing. A stale plan finding about it
    is carried into the final §6 (issue_210), which is local Ralphovi/autobook-pdca#42.
- **New, local, already filed at sign-off (issue_195):**
  - Ralphovi/autobook-pdca#40: C4-verify runs 0 tests because `run-verify.sh` filters on
    the removed `applier` marker under `--strict-markers`. Seen in issue_195, 35, 239 and
    240. The fix is in progress in the working tree (`engine/scripts/run-verify.sh`).
  - #41: the headline reads "pass" over an unverifiable row.
  - #42: resolved plan findings come back as open §6 items.
  - #43: the size backstop counts test-design rounds.
- **New, a gate gap: binding checker scripts no gate runs** (issue_198, 203, 210). The
  docs-only review-file spec slices named scripts under `results/` as their binding
  red→green proof: `check-decision-table.py`, `check-table-ownership.py`,
  `check-pinned-cells.py` and `check-0005-anchors.py`. C4-verify said "unverifiable,
  ships no test". The reviewer could not run the scripts and re-implemented them, so its
  verdict was provisional. Each bundle therefore needed a human to re-run them at sign-off.
- **Design work run through PDCA.** The review-file spec took 8 bundles (126 → 198/199 →
  203/204/205 → 210/211), several with 3–6 rejected rounds. At issue_210 the human noted
  "this topic will be reworked", and Ralphovi/autobook#214/#215 now change the design.
- **Seen once, no delta:** issue_42's and issue_199's briefs cite `engine/scripts/run-verify.sh`
  as if it were in the target. issue_32 had citations drifting about 119 lines on a stacked
  base, which is #1093's cause.

## Process deltas
- Gate (harness-owned, filed upstream, not patched locally): a brief can declare check
  commands. The driver runs each on BASE (red) and on BASE + patch (green) and records it as
  a gate row with its log in `gate-logs/`. A declared check that cannot run is
  UNVERIFIABLE, never dropped. (`templates/brief.md.tpl`, the C4 gate runner,
  `.claude/agents/planner.md`, `.claude/agents/reviewer.md`)
  https://github.com/eduralph/pdca-harness/issues/1241. Status: routed, pending upstream.
- No delta for the recurring signals already routed (#575, #719/#43, #761, #1093, #1095)
  or filed locally at sign-off (#40–#43). Asking again adds nothing.

## Follow-ups routed (not process deltas — work handed to an owner)
- Design issue, for the human to schedule outside the PDCA cycle: the review-file spec and
  the 0005 "ledger leads" redesign (#214/#215). It needs architecture decisions settled in
  a design phase before more slices are briefed; 8 bundles of spec iteration show PDCA is
  the wrong tool for it. Owner: Eduard. No brief authored.
- Bugs in Autobook, §10 follow-ups, one issue per cycle (filed in Ralphovi/autobook,
  human approved):
  - (a) issue_182: ch.14/ch.7 out of line with D0's result; D0 leftovers for D3:
    https://github.com/Ralphovi/autobook/issues/252
  - (b) issue_186: bound capturing-group memory (cap memo length or drop the groups):
    https://github.com/Ralphovi/autobook/issues/253
  - (c) issue_194: a clearing-account currency change approves the rest of the file; L2
    not enforced: https://github.com/Ralphovi/autobook/issues/254
  - (d) issue_239: `_exact_sum` depends on input order; cancellation overclaim; the #36
    refusal decision: https://github.com/Ralphovi/autobook/issues/255
  - (e) issue_240: settlement window outside `settlement_accounts`; order #238 after #240:
    https://github.com/Ralphovi/autobook/issues/256
  - (f) issue_243: five rule-staleness gaps: https://github.com/Ralphovi/autobook/issues/257
  - (g) issue_245: four `trial mine` gaps: https://github.com/Ralphovi/autobook/issues/258
  - (h) issue_246: three `rules accept` writer gaps:
    https://github.com/Ralphovi/autobook/issues/259
  - (i) issue_32: `may_premark` pre-marks on an empty currency or a shown FX hold:
    https://github.com/Ralphovi/autobook/issues/260
  - (j) issue_42: 0-cent lines; fixed split cents carry no currency:
    https://github.com/Ralphovi/autobook/issues/261
- Deliberately not filed (human decision): the review-file spec rulings in §10 of
  issue_194 (the own-account `a` baseline, `human_correction` for rebinds), issue_203
  (L1 FX-leg wording, the `s`/`x` reading of §10.3), issue_204 (a per-row decision counter)
  and issue_210 (G1 reach, one-way holds). The redesign above replaces them. issue_195's
  writer-lock item was already noted against Ralphovi/autobook#38 at sign-off.
- Open Act item, owner Eduard, carried from 12-09: v0.60.0 is now released (2026-12-14).
  Next step: run `copier update` to v0.60.0 and confirm it at the next review.
- Open Act item, owner Eduard: land the Ralphovi/autobook-pdca#40 fix (uncommitted
  `run-verify.sh` change) so C4-verify runs tests again.

## How effectiveness will be judged
- After #40 lands: no C4-verify "0 tests ran" or "Unknown marker" in the next 3 cycles.
- After #1241 lands: a docs-only bundle with a declared checker has a gate row for it, and
  no §6 item asks a human to re-run a brief's binding script.
- After the 0.60.0 update: no "Bash was unavailable" in plan-reviewer output.
- The next Act review finds issues #252–#261 triaged. Any §10 follow-up still unfiled
  counts against #1095.
- Earlier criteria still stand for #575, #719, #761, #1093, #1094 and #1095.

# Act review — 2026-12-21 — cycles considered: issue_33, issue_137, issue_140, issue_171, issue_172, issue_262, issue_263

New since the 2026-12-14 review: the 7 cycles above. The index lists 48 frozen cycles; the
other 41 were reviewed on 12-02, 12-06, 12-09 and 12-14.

## What the cycles' records exposed
- **Earlier fixes held:**
  - The v0.60.0 update (Ralphovi/autobook-pdca#46) landed. None of the 5 plan-reviewer
    runs reports "Bash was unavailable".
  - The fix for C4-verify running 0 tests (#40) landed. Every bundle with a test shows a
    real red→green, e.g. issue_171: 7 of 662 tests failed without the fix, green with it.
  - The size backstop now judges production code only (6e5055b). It fired on none of the 7.
  - The two `split` closes (issue_33, issue_137) were confirmed by the human.
- **Problems already routed keep recurring, as expected while upstream is pending:**
  - T5/C1 prior art is NEEDS-HUMAN in every cycle with a patch (#575 open).
  - issue_262, a split child, had no `notes.json`/`sources/` (#761 open).
  - §10 follow-ups went unfiled for the 5th review in a row: 6 items across issue_140,
    172, 262 and 263 (#1095 open). Filed below.
- **New: the codex Check reviewer can abort with no verdict** (issue_171). `codex exec`
  exited 1 after about 3 minutes, and the cause is not known
  (`results/issue_171/check-review.error.log`). The log shows a startup warning, printed
  before the review began: "This thread is configured to ask a human for approval.
  `codex exec` runs non-interactively and immediately rejects approval requests". The
  reviewer argv never set `approval_policy`. The run then went on; the last memory sample,
  11 s before exit, still shows `python3.13 -m pytest … tests/test_admission.py
  tests/test_ofx.py` running. No line ties the exit to a rejected approval request. That
  an escalated command ended the review is a hypothesis, not a finding. The bundle had to
  be signed off with "no advisory review" in §6. (Corrected 2026-12-22, #55: this entry
  first stated the approval rejection as the cause.)
  The same log shows the codex reviewer loads the user's personal MCP servers
  (`sparkyfitness`), the codex version of what 0dd6155 fixed for the claude leaves.
- **New, already being handled locally:** issue_171's `<=3.13`-only defect can go red only
  when `python3.13` exists on the host. The doctor check is Ralphovi/autobook-pdca#50,
  committed in 0fb7848 (PR #51). Its test's interpreter probe is Ralphovi/autobook#266.

## Process deltas
- Agent-skill/config (instance config value, so this repo): the codex reviewer runs with
  `-c approval_policy="never"`. This is a precaution, not a confirmed fix. It removes the
  startup warning, and if an approval request did end the run, that command now fails
  inside the review instead. It does not explain the issue_171 exit if the cause was
  something else. `pdca.toml:246` (`[leaves.reviewer]` argv, with a comment at
  `:237-239`). Status: committed in c6a7a83 (PR #51, merged 2026-12-22).
- No delta for the recurring signals already routed (#575, #761, #1093, #1095, #1241).
  Asking again adds nothing.

## Follow-ups routed (not process deltas — work handed to an owner)
- Bugs in Autobook, §10 follow-ups, one issue per cycle (filed in Ralphovi/autobook,
  human approved):
  - (a) issue_140: near-duplicate words still dilute the kNN distance; backtest
    `max_distance` on real history: https://github.com/Ralphovi/autobook/issues/270
  - (b) issue_172: test that a statement withdrawn by `_all_or_none` raises no hold:
    https://github.com/Ralphovi/autobook/issues/271
  - (c) issue_262: tie the owned-file check to the open descriptor:
    https://github.com/Ralphovi/autobook/issues/272
  - (d) issue_263: threat model §14.4 (f) and (b) wording gaps:
    https://github.com/Ralphovi/autobook/issues/273
  - issue_171's §10 item (missing `</FI>` attribution) was already carried into #172.
- Open Act item, owner Eduard: keep personal MCP servers out of the codex reviewer, as
  0dd6155 did for claude leaves. Next step: confirm which codex config override disables
  `mcp_servers` for one run, then add it to the reviewer argv. Revisit at the next review.
- Done: the `python3.13` doctor check (#50) and the reviewer argv change were committed
  together in PR #51 (0fb7848, c6a7a83).
- Still open from earlier reviews: #252–#261 are filed and not yet triaged. The review-file
  redesign (#214/#215) is still a design phase for the human to schedule.

## How effectiveness will be judged
- After the `approval_policy` change: in the next 3 cycles, no §6 item says "leaf produced
  no usable verdict" for the codex reviewer, and no codex reviewer exits non-zero without a
  cause shown in its `check-review.error.log`. The approval warning alone does not count:
  "never" removes it whatever the cause was. If an unexplained exit recurs, diagnose the
  cause before applying another delta. (Replaced 2026-12-22, #55: the first criterion,
  no "rejects approval requests" in the log, was met by the setting itself.)
- The next Act review finds #270–#273 triaged. Any §10 follow-up still unfiled counts
  against #1095.
- Criteria from earlier reviews still stand for #575, #719, #761, #1093, #1094, #1095,
  #1119 and #1241. The 0.60.0 and #40 criteria are met (above).

# Act review — 2026-12-22 — cycles considered: issue_176, issue_177, issue_183, issue_191, issue_234, issue_235, issue_236

New since the 2026-12-21 review: the 7 cycles above. The index lists 55 frozen cycles; the
other 48 were reviewed on 12-02, 12-06, 12-09, 12-14 and 12-21.

## What the cycles' records exposed
- **Earlier fixes held:**
  - The codex Check reviewer gave a verdict in all 7 cycles. None has a
    `check-review.error.log`, and no §6 item says "leaf produced no usable verdict".
  - #252–#261 and #270–#273 are all triaged (severity, area and priority labels).
  - The size backstop did not fire, and every slice's size estimate held (score 3).
- **Problems already routed keep recurring, as expected while upstream is pending:**
  - T5/C1 prior art is NEEDS-HUMAN in all 7 (#575 open).
  - Plan-review findings the revised brief had already answered still show up as open §6
    items in all 7 (upstream #692/#642, local Ralphovi/autobook-pdca#42, parked).
  - A new example of #642 (issue_177): round v1's C4-ci was confirmed FLAKY. The final §6
    carries that item forward as "both runs in gate-logs/C4-ci.log". The final round's
    re-gate overwrote that log with a single pass, and the current `check-gates.json` row
    has no `flaky` flag. The failed sample is now only in `iteration-v1/gate-logs/C4-ci.log`.
  - §10 follow-ups went unfiled for the 6th review in a row: 9 items across issue_177,
    183, 191, 234 and 236 (#1095 open). Filed below.
- **New, recurring: the T2 path list misses security-relevant modules** (issue_183, 234,
  235). `engine/scripts/check-threat-model-touch.sh` matched a fixed list of name patterns:
  - It reported "no security-relevant path touched" for `pipeline/handback.py`, the
    ACL/privacy check (issue_234, 235). issue_234's own §10 flagged this.
  - It said the same for `pipeline/profiles/*.toml`, which keep IBANs out of the output
    (issue_183, criterion "leaks no account number").
  - The list also missed `normaliser`, `mining`, `decide`, `contracts`, `batch_gate`,
    `cli` and every `rule_*` module. `*rules*` does not match `rule_pattern.py`, the module
    of issue_186's memory finding.
- **Seen once, no delta:** issue_235's brief states the build order after #234 in prose and
  declares only `Conflicts`. #1093's planner rule covers it.

## Process deltas
- Ruleset rule (instance config, so this repo): T2 now fails safe. Every file under
  `src/autobook/**` counts as security-relevant, except `__init__.py`. `AGENTS.md`,
  `SECURITY.md` and ch.14 are still covered. A new module is now covered by default instead
  of being missed. `engine/scripts/check-threat-model-touch.sh:19-25`.
  - Replayed on the bundles: issue_183, 235 and 236 now give UNVERIFIABLE (a §6 item),
    because each touched a security-relevant path without a threat-model update.
    issue_176 and 234 pass, because they updated the threat model.
  - Status: set aside on 2026-12-24 (local branch `wip/t2-fail-safe-threat-model`): it breaks
    `test_unrelated_change_passes` and its `__init__.py` exemption drops coverage. Tracked in
    Ralphovi/autobook-pdca#65.
- No delta for the recurring signals already routed (#575, #642/#692/#42, #761, #1093,
  #1095, #1241). Asking again adds nothing.

## Follow-ups routed (not process deltas — work handed to an owner)
- Bugs in Autobook, §10 follow-ups, one issue per cycle (filed in Ralphovi/autobook,
  human approved):
  - (a) issue_177: a refused `propose` still upgrades an unbound v4 store to v5:
    https://github.com/Ralphovi/autobook/issues/285
  - (b) issue_183: the `sepa-separated` leak text understates a wrong mapping; NFD marks at
    the tag boundary: https://github.com/Ralphovi/autobook/issues/286
  - (c) issue_191: pin tier-4 (iii), creditor-ID limits, refuse `EREF+` IDs, invalid-rule
    hint: https://github.com/Ralphovi/autobook/issues/287
  - (d) issue_234: an `EIO` on the descriptor close escapes `cli.main` as a traceback:
    https://github.com/Ralphovi/autobook/issues/288
  - (e) issue_236: put the `0700` directory step before the umask command; qualify the
    `0600` claim: https://github.com/Ralphovi/autobook/issues/289
  - issue_234's second §10 item (the T2 path list) is the process delta above.
- Harness evidence (upstream, human approved): commented the issue_177 example of a
  carried-forward §6 item citing an overwritten gate log on eduralph/pdca-harness#642:
  https://github.com/eduralph/pdca-harness/issues/642#issuecomment-7974594343
- Open Act item, owner Eduard, carried from 12-21: keep personal MCP servers out of the
  codex reviewer. `pdca.toml:246` still has no `mcp_servers` override. Next step unchanged.
- Open Act item, owner Eduard: fix and land the T2 change (#65); commit this entry and the 7
  new bundles.
- Still open from earlier reviews: the review-file redesign (#214/#215) is still a design
  phase for the human to schedule.

## How effectiveness will be judged
- After the T2 change: in the next cycles, no bundle that touches `src/autobook/**`
  without a threat-model update reports "no security-relevant path touched". If T2
  items for trivial changes show up in at least half of the next 5 cycles' §6, narrow the
  rule with explicit exemptions rather than going back to a name list.
- The next Act review finds #285–#289 triaged. Any §10 follow-up still unfiled counts
  against #1095.
- The `approval_policy` criterion is met (7 cycles, no codex no-verdict), and so is the
  #252–#273 triage criterion. Criteria from earlier reviews still stand for #575, #642,
  #692, #719, #761, #1093, #1094, #1095, #1119 and #1241.

# Act review — 2026-12-26 — cycles considered: issue_36, issue_128, issue_129, issue_169, issue_196, issue_197, issue_206, issue_208, issue_211, issue_215, issue_224, issue_230, issue_231, issue_232, issue_237, issue_238, issue_279, issue_292, issue_293, issue_294, issue_297, issue_298, issue_299, issue_300, issue_301, issue_302, issue_303, issue_309, issue_317, issue_318, issue_319, issue_320, issue_321, issue_322, issue_341, issue_342, issue_343

New since the 2026-12-22 review: the 37 cycles above. The index lists 92 frozen cycles; the
other 55 were reviewed on 12-02, 12-06, 12-09, 12-14, 12-21 and 12-22. The session ran on
2026-12-30. For issue_294 and every cycle after it in the index, only §7, §10 and the sizing
were read in full; §6 was skimmed.

## What the cycles' records exposed
- **New spec files turned C4-ci red in every round of 4 cycles** (issue_300, 301, 302, 321;
  24 of 24 gate results, each red in the first run and in the confirming one).
  `docs_links.py` reads `git ls-files`, and the driver leaves a file the patch adds untracked
  (upstream #1119, open, no milestone; first seen in issue_92). The red was among the findings
  handed to auto-iterate, and each of the 4 used all 3 of its automatic rounds, although no
  rebuild can clear it.
- **§10 follow-ups went unfiled for the 7th review in a row** (#1095 open): 62 notes in 32
  cycles. Checked against the newest stacked tree (`a271932`, PR #347), many were already
  fixed by a later slice.
- **One flake in 5 cycles** (issue_169, 196, 301 and 302, and issue_177 from the last review). A traceback of a local test
  server on 127.0.0.1 lands in the standard error another test captures, in
  `tests/test_review_file.py` or `test_review_file_privacy.py`. The source is the server in
  `tests/test_paperless.py`: in its "timeout" cases the handler writes after the client has
  gone. Reproduced 3 times out of 3 with a probe test.
- **Problems already routed keep recurring, as expected while upstream is pending:**
  - T5/C1 prior art (#575) and carried-forward §6 items (#642) are closed upstream for
    0.61.0, which is not released. The instance is on v0.60.0.
  - 12 cycles have no `notes.json` or `sources/` (#761), all of them split children.
  - Briefs depended on work that was only `PLANNED` or had no bundle (issue_36, 197, 299,
    317, 321, 322, 342) (#1093), and on rulings with no link (issue_230, 279, 342) (#1094).
  - An expected exit 77 on a docs-only patch triggered an auto-iterate (issue_206); upstream
    #691 covers it.
- **T2's path list (#65)** is still open. It hid nothing this time: every cycle that changed
  `src/autobook/**` also updated the threat model.
- **Host:** a full `/tmp` broke one round each of issue_196 and issue_215 (#62 open). One
  leaf was killed at the 6G cap (issue_343); seen once, no delta.

## Process deltas
- Gate (instance wrapper, so this repo): before it runs nox, `engine/nox.sh` marks the
  untracked files of the driver's own worktree as intent-to-add, so `git ls-files` lists them.
  It never does so in a human's checkout. Remove it once #1119 is fixed.
  `engine/nox.sh:56-76`; tests in `engine/tests/test_nox_wrapper.py`. The new test fails on
  the old script. On issue_301's base and patch the link check goes from 1 broken link to 0.
  Status: agreed by the human, committed in beb69f3 and its follow-up on
  `chore/seventh-act-review`, not merged.
- No delta for the recurring signals already routed (#575, #642, #691, #761, #1093, #1094,
  #1095). Asking again adds nothing.

## Follow-ups routed (not process deltas — work handed to an owner)
- Bugs and open points in Autobook, §10 follow-ups grouped by the issue they block (filed in
  Ralphovi/autobook, human approved):
  - (a) blocks #38 (writer), also #39 and #274: https://github.com/Ralphovi/autobook/issues/348
  - (b) blocks #37, `apply-in` spec: https://github.com/Ralphovi/autobook/issues/349
  - (c) blocks #344, code against the review-file spec:
    https://github.com/Ralphovi/autobook/issues/350
  - (d) blocks #344, the tests the case audit left over:
    https://github.com/Ralphovi/autobook/issues/351
  - (e) blocks #344, points to settle in the spec text:
    https://github.com/Ralphovi/autobook/issues/352
  - (f) blocks #127, an account typed over a trade line:
    https://github.com/Ralphovi/autobook/issues/353
  - (g) blocks #344, the previous split is not built:
    https://github.com/Ralphovi/autobook/issues/354
  - (h) blocks nothing: the first-statement check https://github.com/Ralphovi/autobook/issues/355,
    the FX-leg gate https://github.com/Ralphovi/autobook/issues/356, the 4 MiB review file
    https://github.com/Ralphovi/autobook/issues/357, the withdrawn orphan code
    https://github.com/Ralphovi/autobook/issues/358, stale design docs
    https://github.com/Ralphovi/autobook/issues/359
  - #308 widened to the in-transit exception (issue_36):
    https://github.com/Ralphovi/autobook/issues/308#issuecomment-8232408547
- Not filed, with the reason:
  - Already tracked: the date-window overflow (issue_36) is #316; linking the spec from #32
    and #33 (issue_197) is in #197's scope.
  - Fixed by a later slice, by reading the newest tree: the rest of the notes of issue_196,
    206, 208, 211, 215, 224, 230, 292, 293, 297, 298, 301 and 341; the notes on #299 and #279
    in issue_128; issue_319's hold, which #128's gate replaced.
  - issue_238's Python 3.11 failure: Autobook's CI passes that leg (PR #307).
  - Merge-order notes, for the human: close #302 once PRs #326 and #328 merge (issue_302);
    merge PR #339 before #340 (issue_309) and #333 before #338 (issue_299).
- Closed without action (human decision): the review-file design phase, open since 12-14.
- Bug in Autobook, the flake above (filed, human approved):
  https://github.com/Ralphovi/autobook/issues/360
- Harness evidence (upstream, human approved): commented the four cycles and the workaround on
  eduralph/pdca-harness#1119:
  https://github.com/eduralph/pdca-harness/issues/1119#issuecomment-8232473337
- Open Act item, owner Eduard: merge `chore/seventh-act-review` (the `engine/nox.sh` change,
  this entry and the 37 bundles). Also carried: the codex reviewer still loads personal MCP servers (from 12-21), and
  T2 (#65).

## How effectiveness will be judged
- After the `engine/nox.sh` change: in the next cycles whose patch adds a file under `docs/`,
  C4-ci reports no broken link to that file, and no auto-iterate round names one.
- The next Act review finds #348–#360 triaged. Any §10 follow-up still unfiled counts against
  #1095.
- After the 0.61.0 update: no T5/C1 prior-art item in §6 that only repeats the missing history.
- The #285–#289 criterion is met: all five carry severity, area and priority labels. Criteria
  from earlier reviews still stand for #575, #642, #692, #719, #761, #1093, #1094, #1095,
  #1119 and #1241, and for T2 (#65).
