**Attacker-reachable inputs this diff touches:** none in code, since the patch changes `docs/` only. The new specification decides how #38 and #39 will handle three untrusted inputs of the threat model: the ledger's other writers (saves, permission changes and links at the owned path and the pre-image path; item 4), counterparty text shown by `resolve` (item 1), and a crash at any step. I reviewed the rules as the code that will be written from them.

## Findings

- NEEDS-HUMAN [impl] — **High** (nearest scale entry: on a conflict, a row is marked applied while the user's save is outside the ledger; nothing is deleted, so the harm is a silent omission), `docs/design/specs/recovery/v1.md:876-890`, `:958-959`, test RS24 at `:1354`: **`resolve` can accept a displaced user save as the pre-image baseline without telling the user.**
  - **Input, and who controls it:** a save by an editor or Fava into the file at `preimage_path`, through a handle opened before the exchange. No attacker is needed.
  - **What goes wrong:** `resolve` records that file as `conflict` with the hash it has *now*, and the save "is a version held and fails nothing". The rows become `applied`, the journal goes, exit 0. The text requires a report only for a missing file and for a path that is not a regular file (`:887-890`). It never requires one for a recorded version that differs from the previous content. From then on the recorded hash matches, so neither `autobook status` nor the pre-image check of `propose`, `apply` and `undo` raises it again. R1 warns of this effect itself: "a later hash would make that save the baseline" (`:278`). Proposal 0005 lets `resolve` record the version (`0005-beancount-ledger.md:2360-2364`), so the recording is right and only the notice is missing. The same save into a pre-image that is already recorded is named and makes every row `unverified` (KP6).
  - **Concrete case:** setup J, killed at K4. An editor saves a hand-booked −5.00 entry into the pre-image, and another program saves a comment into the owned file (M24). `resolve B --keep-current` marks `c1`, `c2` and `m1` `applied`. The −5.00 entry is in no ledger file, and no output has to say so. RS24 is this case, but it checks only the records and the bytes, so a silent implementation passes.
  - **Fix:** require `resolve`, with `--dry-run` too, to name every version it records and to say which ones hold neither the previous nor the new content, "a save that the ledger does not contain". Do this for R8.1 and R8.2. Assert that output in RS24, and add an undo variant.

- **Low** (no tag, for the builder's or the human's discretion), `docs/design/specs/recovery/v1.md:914-927`: **the rule that makes control characters visible binds `resolve` only.** Recovery inside `apply` and `undo` (R7, M12b) also reports failed checks and new load errors, and a Beancount error message can quote ledger text.
  - **Input, and who controls it:** a payee or narration, written by a counterparty.
  - **Concrete case:** setup J with the synthetic narration `SHOP`, ESC, `[2J` on `c1`, killed at K4, then the T12b-read plugin edit. If the exit 6 report prints the entry, the escape can clear the message that the batch was rolled back. No approval is asked there and nothing wrong is booked, hence Low.
  - **Fix:** extend the sentence at `:916` to "wherever recovery or `resolve` prints such text".

## Checked, no finding

- **Exchange back:** a link, a FIFO or a swapped file at either path is refused (R7, M12i, M16d; BT6, BT7, path-edit with a same-bytes replacement). An owned file that matches neither hash is never touched (M17 to M24).
- **An `other` pre-image exchanged in with its own mode (M16a):** this could change who can read the ledger, but 0005 §10.4 requires the exchange back, so I raise nothing against this diff.
- **Applied without validation:** a committed operation is only cleaned up (M00). Recovery uses the journal's baseline, now tested by edits that only a read-back can detect (T12b-balance, T12b-error, T12b-read). A changed kept pre-image fails the batch (T12b-kept, RS33). `resolve` syncs the owned file and its directory and compares everything again before it commits (DT5, DT6, RS14, RS15).
- **Booked twice:** `resolve` repeats the duplicate searches (RS11, RS12, RS34), and an edited sibling keeps counting on later runs (RT7).
- **Undo:** its own checks are used, never apply's. A relinquished entry survives (T12a-kept, RS18). Either text put back counts as present (RS16, RS23), and an identical hand-written entry does not (RS27 to RS29).
- **Privacy:** the journal and the version file have mode `0600`, never widened, in a `0700` directory (JT1, DT1, KP5). An unreadable journal's message repeats no value from it (BT8). The examples and fixtures are synthetic, with no IBAN.
- **Path fields in the journal:** a path not named as R1 says makes the journal unreadable, so recovery cannot be made to remove another file (BT2).
- **Money:** journal amounts are integer cents or decimal strings, never JSON floats.

The specification's own *Open questions* (the wide hold of a lost match, an unreadable journal, SQLite durability, the `preimages.kind` CHECK) are disclosed there, and I do not raise them again. I ran no reproducer: there is no implementation to run.

<!-- pdca:leaf-complete -->
