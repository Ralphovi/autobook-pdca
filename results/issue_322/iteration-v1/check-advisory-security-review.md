**Inputs touched:** the diff changes one design document and no code. It specifies how recovery and `resolve` treat three untrusted inputs: counterparty text (payee, narration) that is printed; saves by the ledger's other writers (owned file, pre-image, other included files); and crash or power-loss points. Findings are against the design, as the threat model's *Known gaps* allows while the writer is not built.

## Findings

- NEEDS-HUMAN [impl] — **Medium** (my placing: the scale has no exact entry). `docs/design/specs/recovery/v1.md:1113`: `resolve` can tell the user that a version holds no save the ledger lacks when it does.
  - **Input, and who controls it:** a stale save of the owned file by an editor or Fava. No attacker is needed.
  - **What goes wrong:** the *Naming them* rule says "holds none" for any file whose bytes equal the journal's `previous_content` (also for a path recorded `before` that still has its recorded hash). That shows only that Autobook knew the version, not that the ledger now contains it. The user is told the file is safe to ignore, and it may be the only copy of their bookings. This also contradicts open question 27 (`v1.md:1818`), which says that where `resolve` cannot tell, it reports such a save, and it misses the brief's criterion 3.
  - **Concrete case:** an editor opens the owned file. The user then adds a hand-written entry E to it through Fava. `apply` of J runs and is killed at K4, so `previous_content` holds E. The editor saves its old buffer, without E, over the owned file. `resolve B --keep-current` names the previous content as "holding none", although the ledger has lost E. The same happens under `--dry-run`, and for an undo.
  - **Test gap:** RS24 and RS39 (`v1.md:1650`, `v1.md:1666`) assert "holding none" only where the live file still contains the previous content.
  - **Fix:** say "none" for `previous_content` or a `before` file only where the owned file is shown to contain it. Otherwise name it as the content before the batch, which the ledger may lack. Add the case above as a test.

- NEEDS-HUMAN [impl] — **High** (*personal data reaches a log*). `docs/design/specs/recovery/v1.md:838` and `v1.md:1565`: automatic recovery may print payees and narrations, and nothing keeps them off standard error.
  - **Input, and who controls it:** the narration of an entry, taken from a bank memo that a counterparty wrote.
  - **What goes wrong:** R7 puts recovery's messages under *Text that is shown* (`v1.md:1152`), which only escapes characters. T12a-match requires the narration to appear in the output of `apply --from F`, since it wants the ESC and U+202E "shown as an escape". A driver runs `apply` and may capture its output, unlike the attended `resolve`. The sibling specifications forbid this: `docs/design/specs/apply-in/v1.md:1209` says a message must not repeat a value, "since a payee, a narration or an amount would then reach a log", and the review-file specification (`docs/design/specs/review-file/v1.md:1829`) keeps memos, names, accounts and amounts off standard error.
  - **Concrete case:** T12a-match with the synthetic narration `Praxis Dr. Muster`. The re-run of `apply` lists `m1` with that text, and a driver that logs standard error stores it.
  - **Fix:** have automatic recovery name rows by proposal ID, with fixed reasons and paths, and state that no payee, narration, account or amount goes to standard error. If a listing must show the text, say on which stream. Assert it in T12a-match and in an M12b test. Keep the escaping rule for whatever is still shown.

## Checked, no finding

- **Approval and validation:** M12 validates against the journal's baseline. An undo uses its own checks and never marks a row applied. A committed operation (M00) is only cleaned up. A failed check fails the whole batch (exit 6), except in the attended `resolve`.
- **Saved versions:** M01 to M24 against 0005 §10.4 and §10.6. No row deletes a version or restores over an owned file that has neither hash. Every exchange back looks at both paths first (device and inode for the pre-image) and is checked afterwards. Symbolic links and FIFOs are covered by T08-link, T16d, BT6, BT7 and RS36.
- **Tampered journal:** `scratch_path` is removed only after the journal's shape and `store_id` have been checked, so it cannot name another file (BT2). The message repeats no journal value (BT8).
- **Privacy of files:** the copy of `previous_content` is created `0600`, never widened, and kept in the state directory (KP5).
- **Double booking:** `resolve` repeats the duplicate searches of a create (RS11, RS12, RS34). An edited or lost match keeps its claim after an undo (RS41, T12a-match). Relinquished entries are never removed (T12a-kept, RS18).
- **Terminal forgery in `resolve`:** control, format and separator characters are escaped, and long text is broken by Autobook with a mark on each piece (RS26a, RS26b).
- **Already listed in *Open questions*, so not raised:** a save not yet on disk at step 1, an unreadable journal with no command to clear it, and SQLite's durability settings. The three decisions beyond 0005 are already set for sign-off by the brief. The first finding is about the wording of one of them, not about whether to take it.

This was a reading of the text. No test was run, since the patch ships none and the writer does not exist yet. `C4-verify` is unverifiable for the same reason.

<!-- pdca:leaf-complete -->
