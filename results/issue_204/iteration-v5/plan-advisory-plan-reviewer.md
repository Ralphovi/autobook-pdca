Bash was unavailable in this run (apply-seccomp failed before any command started); this review used Read, Grep and Glob only.

# Plan review — #204 re-plan v4 (review-file applied rows, repair, pre-marking)

Grounded on the target at `$PDCA_TARGET`, which holds the folded base: it has #203's decide table at `docs/design/specs/review-file/v1.md:740-792`, with interim cells at `:775-792`. `dependency-state.json` shows that `203` exists and is `COMPLETE`, so the target and dependency resolve. The cited BASE anchors `:543`, `:677-684`, `:686-690`, `:807-810`, `:814-832`, `:762` and `:775` are where the brief says they are.

- NEEDS-HUMAN — **Decision 1 / A9 conflicts with 0005, and 0005 is out of scope.** The brief lets G2 accept a held match whose identity "may resolve to the entry plus the identical copies the review showed on that line" (brief, Decision 1 › G2). 0005 says the opposite in two places, both outside this patch's reach:
  - §8.2 (`0005-beancount-ledger.md:1468-1472`): a chosen match's "recorded identity must resolve to exactly one entry … at `decide`, at apply, in the read-back, in recovery and in `autobook resolve`".
  - §18.1 (`:3262-3264`): a chosen match must "be the only entry with that identity (an identical second entry makes the choice ambiguous and queues the row)".

  So C32's "saved unchanged → accepted, `c9e2d5` stays `approved` with Q and its claim" is a `decide` outcome that 0005's apply, read-back and recovery checks would still refuse or queue. The spec would then disagree with its own source. The plan-session record confirms the G2 relaxation, but not that 0005 is overridden. Either the brief names this divergence as an Open question / follow-up against 0005, or it narrows the decision. (8) checks anchors only, so no gate catches this.

- NEEDS-HUMAN — **The held record is self-contradictory about which line it names.** The brief says the record names no line: "`held_match` names no line (A1 widened again)". Two other rules in the brief need a line:
  - G2 is bounded by "the identical copies the review showed on **that line** (the line's `count`)".
  - Stage 1 decodes `?`/omitted to "`match` on the held entry". But `match`'s entry is "the line's" (`v1.md:683`), and stage 1 "reads the file and the review record … and nothing else" (`:673-675`).

  With no line, the brief does not say where the held entry's identity and the shown count come from. Do will have to invent a record member, which is A1 surface the brief never specifies. The brief should state exactly what the held form stores, for example `{"line": null, "entry": …, "count": …}` or the line id plus a `held` flag.

- NEEDS-HUMAN — **A9 silently changes #203 outcomes that the brief says are frozen, and (R) cannot see it.** The brief claims "Every cell outside `applied`/`repaired` keeps #203's outcome" and "#203's cells are frozen". That holds for the table rows, but A9 changes which row a held `approved` `chosen`/`rebound` row reaches. Example: a held row whose claim is orphaned after the review, saved with `?`.
  - Under #203 it decodes `keep` and lands on `:746` (no-op; the claim is not dropped).
  - Under A9 it decodes `match`/Offer `other`/Orphaned `yes` and lands on `:760` (exit 5).

  Omitted held rows move in the same way, from the withdrawal at `:744` to the approval at `:753`/`:756`; that move is intended. The orphaned-after-review case has no case and no pin, and the falsifiability section puts decision 1 "left to judgement". Ask for a case per #203 row that A9 reroutes, or an explicit statement that the change from no-op to exit 5 is intended.

- NEEDS-HUMAN — **`applied`, `Same = yes`, under the offer `orphan` is decided against #203's analogue and is not pinned.** S2 says "`Same = yes` → `no-op` (§8.2's retry, also while orphaned)". Every K3 retry pin fixes `Offer=other`, so `Status=applied; Orphaned=yes; Offer=orphan; Decision=match; Same=yes` is covered by no pin. #203 decides the `approved` twin of that cell as exit 5, because "the marked entry is the row's own orphaned entry, edited since the review" (`v1.md:763`). 0005 §8.2 says "nothing else is accepted for an orphaned row" (`:1442-1443`). Either pin the applied cell and justify the no-op against `:763`, or align it with exit 5. As written, the S2 wording and the #203 precedent disagree, and (K) cannot tell which one is right.

- NEEDS-HUMAN — **Most of what this iteration changes has no red→green.** The brief's own dry-run says that on the v3 table (K) fails on one pin only, decision 2 under the offer `orphan`. Decisions 1 and 3, C5 (*Changes* item 6) and T5/C34 (item 7) are all "left to judgement" (brief, Falsifiability). In practice, the criterion for whether v4 fixed the v3 rejection is one table cell plus reviewer reading. That gap matters because decision 1 and L3 are what v3 was rejected for. Consider extra pins that (K) can express, for example the `approved` `chosen`/`rebound` `match`/`Same=yes` cells that held decoding now relies on. Also consider a binding list of case IDs with expected exits, which a reviewer can tick off mechanically.

- NEEDS-HUMAN — **Changes item 6 (C5) adds behaviour beyond the five decisions and reaches the writer.** "If Q resolves and passes again … the claim is live, and the pause clears unless another claim or a provisional rebind causes it." Clearing the pause is the writer's or apply's concern. The brief's own scope limits that to "one sentence and a pointer to #129", and the base says the pause "is not a column … `apply` queues what it bars (… [#129])" (`v1.md:735-738`). This is a second semantic change, a live-state-dependent restore, inside a cell that (R) only checks as `record`. The brief should either confine it to the `decide` record and leave pause clearing to #129, or list it as an amendment in (A).

- NEEDS-HUMAN — **A citation range is off, and it feeds the (A)/(C) line lists in `build-notes.md`.** The brief cites "the decide table `:740-796`", but the table ends at `v1.md:792`. Lines `:794-796` are the *Live checks* preamble. Minor, but Do is told to list every amendment "with its lines on the base tree", so the brief should give `:740-792`.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
