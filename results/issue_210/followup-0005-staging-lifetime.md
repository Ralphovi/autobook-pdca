# docs(0005): staging is transient — once a statement's review is complete, the ledger is the source of truth

<!-- Draft for a tracker issue against Ralphovi/autobook, raised at #210's re-plan
(2026-12-14). Not filed yet. -->

## Motivation

The ledger is the user's plain-text file and the record they own. Staging exists to carry a
statement from import through review to the write. Once the user has completed the review
and the batch is written, nothing should depend on staging any more. Every
staging-held fact that outlives the write is a second source of truth. It can drift from the
ledger, and any drift has to be repaired. #204's orphan repair on `applied` rows, and the
hard-hold reach #210 had to settle, are both repairs of this kind.

## Problem

Proposal 0005 sets no retention rule for staging rows, and it relies on `applied` rows
after the batch has completed:

1. Re-import and overlap dedup compares new lines with the rows staging already holds
   (`0005:361-442`).
2. An `applied` row keeps claiming its entry for match selection (`0005:1403-1406`).
3. A proposal ID that staging holds as applied but the ledger lacks is reported (Q19,
   `0005:2942`).
4. Undo reads `applied_entry` from staging (`0005:2280-2292`).
5. The classifier corpus takes `corrected` rows from staging
   (`05-building-block-view.md:131`).
6. An orphaned claim on an `applied` matched row pauses matching in its account until the
   user repairs it (`0005:1420-1424`, `0005:1482-1490`; #204's repair cells).

Items 2, 3 and 6 exist mainly because a hand-written entry has no identity of its own, only
a content hash (`0005:1374-1382`).

## Change (to decide)

- State the principle in 0005: staging is authoritative only until a statement's batch is
  validated. After that, every behaviour derives from the ledger.
- For each of items 1–6, either derive it from the ledger, for example from the
  `autobook-id` and statement provenance metadata on the entries Autobook writes, or record
  why it is an accepted exception.
- Set a retention rule for completed staging rows.
- Re-assess what this means for #204's orphan repair of `applied` rows, and for the
  review-file cells that depend on it.

Refs #210, #205, #204.
