Bash was unavailable in this run (every command failed with `apply-seccomp: … Permission denied`); this review was done with Read, Grep and Glob only.

# Plan review — issue 32 / review-file-render

I checked every citation the brief tells Do to read against the target source. The brief also says Do reads "ONLY" those ranges (brief:27-31). That makes a wrong range a defect in the plan, not a style issue: Do would ground its work on the wrong text.

- NEEDS-HUMAN — **Most of the proposal-0005 line ranges are off by about 119 lines.** They point at other sections, so Do's required reading list is wrong. On the target:
  - §12 *Review file* starts at `0005-beancount-ledger.md:2596`; its example is at `:2600-2608`. The brief cites `:2477-2530` and `:2484-2489` (brief:6, :73, :87).
  - The header `# autobook-review <ULID>` is at `0005:1638-1640`. The brief cites `:1519-1521` and `:1520` (brief:7, :51, :72).
  - The §11 `reviews.gate_results` definition is at `0005:2565-2567`. The brief cites `:2446-2448` (brief:46).
  - Only `0005:236`, the command table, is right.
  - The planner should re-derive every 0005 citation on the base Do will build on.

- NEEDS-HUMAN — **The ch.5 citations point at the ledger writer, not the review file.**
  - `05-building-block-view.md:1625-1635` is the writer's "Why the writer checks the sum itself" text. `:1631` is "Beancount's own balance check is tolerant", not a command-table row.
  - The real ch.5 *Review file* section is `05-building-block-view.md:1236-1261`. The `autobook review-file | … | read (account list)` row is at `:1743`.
  - The brief cites the wrong range as both the "review-file section" and the command-table row it tells Do to rewrite (brief:31, :64). A Do that follows it could edit the wrong lines.

- NEEDS-HUMAN — **The threat-model citations that ground criterion (7) do not say what the brief claims.**
  - `.oss-scanner/threat_model.md:439` is the *Undo* entry ("that row is not `rejected`…").
  - `:490-492` is about Beancount plugins named in the main file.
  - The relevant lines are:
    - `:401-408`: the *Review file* component entry.
    - `:452`: "a memo with a newline and a fake review row".
    - `:503-505`: "its structure (row boundaries, IDs, status characters) must come from the parser, not from what the text looks like".
  - The brief cites the wrong lines at brief:29, :54, :73 and :88. Criterion (7) and the escaping design say they rest on these lines, so the citations must be fixed or the criterion has no source.

- NEEDS-HUMAN — **`reviews.gate_results` is defined more narrowly than its source, and that drops the column's purpose.**
  - 0005 §11 (`0005:2565-2567`) defines it as "per row and leg: account, currency and the FX-leg gate result shown (§7), so a warning shown for one destination never authorises another". ch.5:1511 says the same.
  - The brief records only "the list of FX-leg gate results the file showed for that row" (brief:46), with no account or currency per leg. Criterion (4) then locks `[]` in for every row.
  - That shape cannot bind a gate result to a destination once #194 or #33 start reading it. The human should decide whether the per-leg account and currency shape is fixed now, since the spec says it does not change `gate_results` (`v1.md:474-475`), or explicitly deferred with a named owner.

- NEEDS-HUMAN — **The spec makes `review-file` compute a per-row *offer* and record `reviews.baselines`, and the brief mentions neither.**
  - `v1.md:101-102`: "**Offer** … `review-file` MUST give a row the first of these that applies" (`evidence_only`, `orphan`, `no_create`/`no_create_multi`, `full`, `fx_confirmation`, `no_chosen_match`).
  - R3 (`v1.md:473-480`): "`baselines` MUST hold one JSON object, keyed by the proposal ID…". The parser "judges a file against the offer the review record holds" (`v1.md:142-145`).
  - The brief's *Goal* lists the recorded fields (review ID, revisions, timestamp, gate results, `version_tuple`) without `baselines`. Criterion (4) asserts nothing about it, and criterion (3) never checks the offer that goes with the rendered candidate lines.
  - The brief says "the spec wins" (brief:23-24), so Do will run into this mid-build. It is review surface the brief does not size: computing the offer, the shape of `baselines`, and what to record when there are no candidates (`{}` or NULL).

- NEEDS-HUMAN — **The out_of_scope exclusion in criterion (4) may contradict the spec's no-create rows.**
  - The spec defines a **no-create row** as "a row the review shows whose disposition is `out_of_scope`" and says §7 shows it "only for `m` (on a multi-currency source also for `s` and `x`)" (`v1.md:81-87`).
  - Criterion (4) asserts that an `out_of_scope` row "is never listed" because of `staging.pending_queue`'s filter (`staging.py:672`). The brief covers only the rule-excluded case that needs a candidate (brief:51).
  - It does not cover an FX-held `out_of_scope` row on a multi-currency source, which the spec shows for `s`/`x` without a candidate. Staging can already hold `disposition = 'out_of_scope'` (`staging.py:125-127`).
  - The human should decide whether "never listed" is right for this slice or a spec deviation that belongs in build-notes.

- NEEDS-HUMAN — **Minor citation drift in `staging.py`.** The brief puts the classification columns at `staging.py:128-133` (brief:44). On the target, `proposed_account`, `confidence`, `method` and `rule_id` are at `:129-135`, with `queue_reason` at `:128`. Every other `staging.py` and `cli.py` citation checks out: `:163-170`, `:252-264`, `:361-375`, `:665-678`, `:706-724`, `cli.py:200`, `:490`, `:558`, `:602`.

## What I tried to fault and could not

- **Target and dependency.** `Depends on: 205` resolves. `dependency-state.json` shows `exists: true` and `state: PLANNED`. The brief already says the driver will not schedule this bundle until #205 is accepted (brief:19-22), so it does not strand the run.
- **The root problem.** It matches the issue body (pre-mark only where gates passed; stdout; no editor; method, kNN and document hint; colon form; currency; split lines; FX-held, `m` and "unrelated" rows per the spec).
- **The stub claim.** `review_file.py:16-18` confirms it.
- **The writer-rule exception.** It is real: `AGENTS.md:211-215`, `:471-476`. It was explicitly decided by the human.
- **The NULL `version_tuple` deferral.** It is honest, with #46 named.
- **The success criteria.** They are concrete and red→green testable.
- **Scope.** It is broad (renderer, command, `new_ulid`, AGENTS.md, ch.5, spec corrections), but each part is declared and was decided at Plan. I found no undeclared second change.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
