# Security review: recovery R7 and R8 (`docs/design/specs/recovery/v1.md`)

**Attacker-reachable inputs this diff touches:** counterparty text (payee, narration, memo) that recovery and `resolve` print; saves by the ledger's other writers (an editor, Fava, a plugin) to the owned file, the pre-image and other ledger files; and a crash or power loss at any point. The change is a specification only, so each finding is about what an implementation that follows the text would do. No code was run.

## Findings

- NEEDS-HUMAN [impl] — **High if implemented as defined** (*a row is booked twice*). `docs/design/specs/recovery/v1.md:1274`: the definition of a *verified* removal leaves out the user's confirmation.
  - **Input and who controls it:** an edit by the user or another program after an interrupted undo, then a declined question in `resolve`.
  - **What goes wrong:** a removal is "verified" where the proposal ID is absent and neither known text was put back. A row whose question the user **declines** still meets that. It then fits both row 1 of the table (`:1269`, goes to `pending`) and row 3 (`:1271`, keeps its status), and R8.2 does not say which wins. By row 1 the claim is released while the edited copy is in the ledger. With another amount, the source-account search does not find that copy, so the next `apply` can book the payment again. The matched-row rule (`:1308-1310`) uses the same word, so `m1` could be released although the user accepted no removal. 0005 §10.4 puts the confirmation inside the definition: "where an edited copy cannot be ruled out, the user confirms".
  - **What the tests cover:** RS17 (`:1698`) fixes the result for a declined created row, but it confirms `c2`, so `m1` follows either way. No test declines every question.
  - **Test that shows it:** setup U, K4; put the entries of `c1` and `c2` back without their `autobook-id` and with changed amounts; `resolve B --keep-current`, both questions declined. Required: `c1`, `c2` **and `m1`** stay `applied` with their claims.
  - **Fix:** say that a removal is verified only where, in addition, every question asked about the row was confirmed. State whether that includes the S1 dependency question (`:1272`). Add the test.

- NEEDS-HUMAN [impl] — **High** (*personal data reaches a log*), a gap in the tests. `docs/design/specs/recovery/v1.md:1211`: no test checks the rule that `resolve` shows no payee, narration, memo, account or amount on standard error.
  - **Input and who controls it:** a narration or payee, written by a counterparty.
  - **What goes wrong:** the tests that check the output for personal text, T12a-match (`:1618`) and T12b-text (`:1629`), run automatic recovery only. RS26a and RS26b (`:1707-1708`) check escapes and line width in "the output", and do not separate the two streams. An implementation that prints the listing, or Beancount's load error with the entry's text, on standard error passes every test. A caller that logs standard error then stores the narration.
  - **Test that shows it:** J, K4; add to `hand.bean` an entry with the synthetic narration `Praxis Dr. Muster` that does not balance; `resolve B --keep-current`. Also RS26a's V variant, and one exit-4 run such as RS42's first. Each requires that standard error holds no narration, account or amount.
  - **Fix:** add that assertion to these tests, and name them in the R8 row of *Requirements to tests* (`:1484`).

## Checked, no finding

- **Displaced versions.** M01 to M24 and the M12, M14 and M16 branches keep a saved version in every case. Nothing is exchanged in through a link, a FIFO or a replaced inode (M12i, M16d, T12i-*, T16d).
- **Validation.** Recovery validates against the journal's baseline and uses undo's own checks for an undo. A committed operation is only cleaned up (M00). No branch marks a row of an undo `applied`.
- **Relinquished entries.** An undo leaves them alone in recovery and in `resolve` (T12a-kept, RS18).
- **File removal through the journal.** `scratch_path` is removed only after the journal's shape, path names and store ID pass (BT2, BT3).
- **Privacy of version files.** The copy of `previous_content` goes beside the journal with mode `0600`, never widened and never over an existing name (KP5, RS24).
- **Text on the terminal.** Control, format and bidirectional characters are escaped, and long text is broken and marked (RS26a, RS26b). Automatic recovery prints no personal text on either stream.
- **Races and power loss in `resolve`.** The last comparison comes after the confirmations and the `fsync`s. Versions and new parent directories are now made durable first (DT5 to DT7b, RS14, RS15). The remaining exposure, a save not on disk at step 1, is listed under *Open questions* and is not made worse here.

The three decisions for sign-off (criteria 2, 3 and 7) are already in the brief, so they are not raised again here.

<!-- pdca:leaf-complete -->
