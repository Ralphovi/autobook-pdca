# Security review (advisory): recovery R7 and R8

**Attacker-reachable inputs this diff touches:** none in running code (one specification file changes). The behaviour it prescribes for #38 and #39 handles two untrusted inputs: other programs' saves to the ledger and to displaced files at any moment (threat model, *Where untrusted input enters*, item 4), and counterparty text (payees, narrations) shown again by recovery and `resolve` (item 1). Findings are rated as if the text were implemented as written. Nothing was executed; there is no code to run.

## Findings

- NEEDS-HUMAN [impl] — **High if implemented as written** (*the previous content is overwritten or deleted on a conflict*; narrow timing). `docs/design/specs/recovery/v1.md:1017` (the restore), `:953` (M12b). A recovered **undo** can destroy the only copy of the entries it removed.
  - **Input, and who controls it:** a save into the file at `preimage_path` while the checks of M12 run, by an editor or Fava that still has the old file open. No attacker is needed.
  - **What goes wrong:** the save replaces the previous content in that file, W75 fails, and the restore puts the save at the owned path. M12b then removes the journal, which held the last copy of `previous_content`. The text says the save "is at the owned path and not lost", but says nothing about the previous content. For an apply, the `rejected` file still contains it (previous content plus the batch). For an undo, the `rejected` file is the content *without* the removed entries, so their text is gone, including any edits the user made to them. The rows also stay `applied`, although the ledger no longer has their entries. That breaks the brief's invariant.
  - **Why it is inconsistent:** the same save made just before recovery reads the file is M16a, which keeps the journal. M12h also requires `previous_content` to be written to a file when neither path holds it.
  - **Concrete case:** setup U, with `c1`'s narration edited by the user before `undo B`. Kill at K4 and run `undo B`. After recovery has read the pre-image and before W75, a program writes its older copy, from before B was applied, into `preimage_path` in place. Result: exit 6, no journal, `c1` and `c2` `applied`, neither entry in the ledger, and the edited `c1` in no file.
  - **The test misses it:** T12b-own (`:1680`) uses a "save", defined as writing a comment line, so the previous content survives in it.
  - **Possible fix:** where the file that came back does not hold `previous_content`, write that content beside the journal as M12h does, record it and name it, before the journal is removed. Or keep the journal. Add the case above to T12b-own.

- **Low** (no exact entry in the scale; for the builder to take along, not a reason for a round on its own). `docs/design/specs/recovery/v1.md:973`: the file that M12h writes is a whole copy of the ledger, and it is recorded only if `resolve` ends the operation.
  - **Concrete case:** T12h-b, second variant (`:1688`), which leaves a foreign file at the owned path, the new content at `preimage_path`, and the previous content in a file beside the journal. The user copies the previous content back over the owned file and runs `apply` again. That is M06a, which records only `preimage_path` and removes the journal.
  - **What goes wrong:** the copy stays in the state directory, and `autobook status`, which lists recorded pre-images, never shows it. It is private (`0600`), so nothing is exposed, but the user is not told that a full copy of their ledger remains.

## Checked, no finding

- **Round 2's two High findings are closed.**
  - A *verified* removal now requires every question asked about the row to be confirmed (`:1313`), and RS47 covers declined questions, the S1 dependency included.
  - Standard error is covered by a rule for every `resolve` test (`:1736`), with RS26a, RS42 and RS48 supplying text to find.
- **Booking twice:** M00 never validates again. The commit and the row updates are one transaction. `resolve` repeats the duplicate searches (R8.1). I tried to defeat the "put back" count with a hand-written twin that is deleted while the removed entry is restored. The ledger has then changed, so the user is asked.
- **Recovery's baseline:** M12 uses the journal's hashes, errors and balances, and undo's own checks for an undo. Recovery of an undo marks no row `applied`. A `rejected` row is not touched.
- **Exchanges:** nothing is exchanged where the owned file has *neither* hash or changed metadata. Links, FIFOs and swapped files are refused by type, device and inode (M12i, M16d; BT6, BT7, T12i-*).
- **Journal as input:** `scratch_path` is removed only after the journal's tables are checked, so a journal that names `hand.bean` deletes nothing (BT2). Messages repeat no value from it (BT8).
- **Counterparty text:** the escaped categories (Cc, Cf, Cs, Zl, Zp) are those the review-file specification bars. Line marks and Autobook's own wrapping stop a narration from passing for a prompt (RS26a, RS26b). File names are covered (T12b-text).
- **Privacy in recovery:** neither stream shows a payee, narration, memo, account, amount or load-error text (T12a-match, T12b-balance, T12b-error, T12b-failed, T12b-text).
- **Stale confirmation:** the last comparison runs after every answer and also finds a replacement with the same bytes (RS14, RS15, RS45).
- **Version files:** created `0600` in the state directory, never widened, and never written over an existing name (KP5, RS24).

The three decisions the brief reserves for sign-off (durability, versions named, matched rows in an undo) are not raised again here. I found no security objection to them.

<!-- pdca:leaf-complete -->
