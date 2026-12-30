**Attacker-reachable inputs this diff touches:** (1) counterparty text (payee, narration, memo) from the ledger, the journal or a statement, shown by recovery and `resolve`; (2) saves, replacements and permission changes by the ledger's other writers, at the owned path, the pre-image path and included files; (3) load errors and entries that a plugin produces. The patch is docs only (`docs/design/specs/recovery/v1.md`), so this rates the design that #38 and #39 will build. Nothing was executed; there is no code to run.

## Findings

- NEEDS-HUMAN [human] — **High if that output is logged** (*personal data reaches a log*); reachable only when `resolve` runs without a terminal. `docs/design/specs/recovery/v1.md:1094`, `:1391`, `:1295`.
  - **Input and who controls it:** the payee and narration of an entry, written by a counterparty.
  - **What goes wrong:** R7 keeps personal text off both output streams, because a driver may log them (`:838`). R8 protects standard error only, and justifies standard output with "for the user who attends it" (`:1295`). But a `--dry-run` "asks nothing, so it needs no terminal" (`:1094`), and it shows "what the question would show". For an undo that is the full text of the removed entry (`:1391`) and the candidate entries. So an unattended run is allowed to print names, accounts and amounts to a stream that a driver or a timer may keep. 0005 §12 gives the driver explicit duties for the one other output of this kind, the review file (private, `0600`, short-lived). Nothing gives such a duty for this output.
  - **Concrete input:** RS50's U (`:1841`) with `c1`'s synthetic narration `Praxis Dr. Muster`, run without a terminal as `resolve B --keep-current --dry-run > run.log`. By R8 the narration must be in `run.log`, and the test passes. RS35 (`:1826`) and the no-terminal run of RS48 (`:1839`) also leave open what standard output may hold when a run refuses for want of a terminal.
  - **Decision needed:** either show proposal IDs and paths only where standard output is no terminal, or accept the output and state the driver's duty, as 0005 §12 does. *Open questions* 24 (`:1994`) records the rule for standard error but not this exception.

## Checked, no finding

- **Terminal forgery.** The escaped categories (Cc, Cf, Cs, Zl, Zp) are the set that the review-file specification bars. Autobook wraps long lines itself and marks each piece. T12a-match, T12b-text, RS26a and RS26b use hostile text and not only friendly text.
- **Text in recovery's messages.** Accounts, amounts and load-error messages are withheld on both streams. The cases with no row or file to name now have a required message (T12b-balance, T12b-error, T12b-failed).
- **Losing a version on a conflict.** I followed M12b, M12d, M12h, M12i, M14 and M16 with a save before, during and after the exchange back. Each version stays at one of the two paths, in the journal, or in a `0600` file beside it. The loss reported in round 3, an older copy saved into the pre-image during a recovered undo, is closed by R7.1 and T12b-own. The same gap in a live undo is listed in *Open questions* for #39.
- **Links, FIFOs and swapped files.** Both paths are read with `lstat`, `O_NOFOLLOW` and `O_NONBLOCK`. The pre-image's device and inode are compared again before an exchange back. A crafted `scratch_path` makes the journal unreadable before anything is removed (BT2).
- **Applied or released without validation.** Recovery uses the journal's baseline and undo's own checks. `resolve` repeats the duplicate searches (W29, W30, W32 to W34), so a payment booked by hand meanwhile leaves the row `unverified` (RS11, RS12, RS34).
- **Booking twice after an undo.** A declined question means the removal is not verified, so the row keeps its claim and no matched row follows (RS47). This closes the round 2 finding. A confirmation that is wrong is the user's own decision.
- **Changes while `resolve` runs.** The last comparison covers content, include set, device, inode and `ctime` (RS14, RS15, RS45). The two cases it cannot see are stated in *Open questions* 21.
- **Privacy of files.** Version files go into the `0700` state directory with mode `0600`, never widened (KP5).
- **Model backends, paperless and money as floats:** not touched.

The three decisions the brief already sends to sign-off (criteria 2, 3 and 7) are not repeated here. I found no security reason against the text's choice in any of them.

<!-- pdca:leaf-complete -->
