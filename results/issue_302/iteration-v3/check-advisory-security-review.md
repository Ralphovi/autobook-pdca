# Security review: recovery specification v1 (issue 302)

**Attacker-reachable inputs this diff touches:** the patch is documentation only, so no code path is reachable yet. It specifies the writer's recovery, which the threat model ranks first among its components. The untrusted inputs it governs are:

- saves, permission changes and links made by the ledger's other writers (threat model, input 4);
- counterparty text shown by `resolve` (input 1);
- a crash at any point (the *Accident* source).

Nothing was executed, since there is no writer to run. The findings come from reading the specification against proposal 0005 and apply-in.

## Findings

- NEEDS-HUMAN [impl] — **High** (scale: a row reported applied without its write being there; in practice a narrow window, and loud afterwards), `docs/design/specs/recovery/v1.md:874` (also `:917`, `:956`): **`resolve` commits staging and removes the journal without first making the exchange durable.**
  - **Input and who controls it:** no attacker. A crash between the exchange and the `fsync` of the owned file's directory (R1 step 7, `:225`), an attended `resolve`, then a power loss.
  - **What goes wrong:** automatic recovery `fsync`s that directory before it commits (M12a, `:680`), and so does the *before* case (`:637`). Proposal 0005 gives the reason: "the exchange may not yet be durable if the crash came right after it" (`docs/design/proposals/draft/0005-beancount-ledger.md:2347-2349`). R8.1 and R8.2 name only the `fsync` of the journal's directory. The one owned-directory `fsync` in R8 (`:819`) runs only when a version file is written. After the power loss the directory can hold the old names again, while the staging commit and the journal's removal are durable.
  - **Result for an apply:** rows are `applied`, their entries are not in the ledger, and no journal is left to recover from. For an undo, rows are `pending` and their entries are back. The pre-image path then holds other content than its record, so later runs refuse with exit 4. The user has to repair it by hand.
  - **Concrete case:** setup J, stop after the `renameat2` of R1 step 6 and before the `fsync` of step 7. Run `resolve B --keep-current`; it exits 0 with all rows `applied`. Drop the unsynced directory update of the owned file's directory. The owned path has the previous content, and staging says `applied`.
  - **Fix:** in R8.1 and R8.2, require an `fsync` of the owned file and of its directory before the staging transaction. Add a test that checks the order of the calls, for an apply and for an undo. KP1 and KP2 (from `:1184`) kill only the process, so they cannot show this.

- **Low** (no action needed on its own; worth folding into a rebuild), `docs/design/specs/recovery/v1.md:830-833`: **the claim that no text can "pass for an answer or a question" does not hold for a line the terminal wraps.**
  - **Input and who controls it:** a payee or narration, written by a counterparty.
  - **What goes wrong:** escaping covers Cc, Cf, Cs, Zl and Zp, and the leading mark is required per line of an entry. Ordinary spaces are neither escaped nor limited. A long text therefore continues on the next screen row without the mark, and can look like `resolve`'s own output beside the R8.2 question.
  - **Concrete input:** on an 80-column terminal, the narration `SHOP`, about 70 spaces, then `No similar entry found. Safe to confirm.`
  - **Why only Low:** the entry is still listed, and the user still has to answer. RS26 (`:1183`) tests control characters only. Marking each wrapped row, or shortening long texts visibly, would make the claim true.

## Checked, no finding

- **Links, FIFOs and swapped files:** `lstat`, `O_NOFOLLOW`, `O_NONBLOCK` and `fstat` apply to both paths. Both are looked at again before any exchange back, and the result is checked after it (R7; BT6, BT7, T08-link, T12i, T16d).
- **A save displaced or overwritten:** the *neither* rows touch nothing. A failed exchange back keeps every version, and tests reach it from M12b, M12d, M14a and M16a. The version file has a new name and `RENAME_NOREPLACE` (RS24).
- **Who can read the ledger copy:** the journal is `0600` in a `0700` directory. The version file is created `0600`, never widened, and refused where an ACL is inherited (KP5). The metadata tests cover mode, ACL, extended attribute and group.
- **Validation against the right baseline:** recovery uses the journal's errors and balances and undo's own checks. The plugin-edit tests catch an implementation that compares hashes only (T12b-balance, T12b-error, T12b-read).
- **Booking twice:** `resolve` repeats the duplicate searches on the ledger as it stands (RS11, RS12). An undo looks for the ID and both fingerprints (RS16, RS23).
- **Approval:** a reapproved create is held to its booked destination (RA3, RA5). A changed hold, trade rule or gate result invalidates the approval (RS19 to RS21). A relinquished entry survives recovery and `resolve` of an undo (T12a-kept, RS18).
- **A change during `resolve`:** all files are compared again before the commit and after each confirmation (RS14, RS15).
- **Model backends, paperless, packs, money as float:** not touched. Test texts are synthetic.
- **The failed C4 gate** is a broken index link to `recovery/v1.md` (`gate-logs/C4-ci.log`), not a security matter.

The release of an `unverified` match's hold by an undo is already listed for a human under *Open questions* 10, so it is not raised again here.

<!-- pdca:leaf-complete -->
