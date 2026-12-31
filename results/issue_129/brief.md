# Brief — issue 129 / writer-specifications (parent of a split)

> Not built as one slice. The human approved the split of this issue into three
> specifications on 2026-12-24. See `split-proposal.md`; each child has its own brief.

- **Slug:** writer-specifications
- **Kind:** enhancement
- **Defect / goal:** Goal: the specifications the ledger writer (#37, #38, #39) is built against: the entry format, `apply-in`/`apply-out` with the writer part of the review-file specification, and recovery.
- **Success criterion:** `docs/design/specs/entry-format/v1.md`, `docs/design/specs/apply-in/v1.md` and `docs/design/specs/recovery/v1.md` exist, each as its child's brief requires, and the index lists all three as drafts.
- **Falsifiability:** Red on the base: none of the three files exists at `3e067b0`.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Scope:** the three documents and their index rows, one per child. / out of scope: code (#37, #38, #39); deciding #106 and #107; making the specifications stable, which is one later step for all three.
- **Difficulty:** high
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; each child names its checks)
- **Prior-art check (triage cycles):** `docs/design/specs/` holds the review-file specification only.
- **Disposition hint:** new-feature
