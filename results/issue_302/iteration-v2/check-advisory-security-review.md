Attacker-reachable inputs this diff touches: (a) ledger, owned-file and pre-image content and metadata as left by an editor, Fava or a crash (threat model, untrusted input 4); (b) counterparty memo text, which reaches `resolve`'s listings and questions through the owned file and the journal's `previous_content` (input 1). The patch is a design document only, so each finding is against the design that #38 and #39 will build. None could be reproduced by running code.

## Findings

- NEEDS-HUMAN [impl] — **High**, `docs/design/specs/recovery/v1.md:740`: **the file `resolve` writes from `previous_content` has no specified name, and one permitted reading overwrites a saved version.**
  - **Input and who controls it:** the file at `preimage_path`, changed by any editor that still has the old ledger open.
  - **What goes wrong:** the content is "written first to such a file ... and renamed", where "such a file" is any `.autobook-preimage-<batch>-*`. The journal's own `preimage_path` fits that pattern. An implementation that renames onto it replaces the version the user saved there. The threat model rates overwriting or deleting a displaced version High, and 0005 §10.6 says one is never deleted.
  - **Shown by:** setup J, killed at K4, a save into both the owned file and the pre-image (M24), then `resolve B --keep-current`. No file holds the previous content, so it must be written while `preimage_path` holds the user's save. KP5 (`:1068`) covers only a *deleted* pre-image, where reusing the path does no harm. RS4 (`:1047`) saves into the pre-image, but the owned file still holds the previous content, so nothing is written.
  - **Fix:** require a new ULID in the name and a rename that fails if the target exists (`RENAME_NOREPLACE`). Add the M24 case and require that the saved version is still there, byte-identical, and that both versions are recorded.

- NEEDS-HUMAN [impl] — **High**, `docs/design/specs/recovery/v1.md:742`: **the same file is a full copy of the ledger, and no permissions are specified for it.**
  - **Input and who controls it:** the process umask, or a default ACL on the ledger's directory. No attacker is needed.
  - **What goes wrong:** the journal holding this content is `0600` in a `0700` directory (`:91`). Here the content is copied out beside the ledger, and the text says only "prepared at `scratch_path`, `fsync`ed and renamed". R1 step 3 (`:219`) invokes 0005's *File modes* for the exchange, but this step does not. With umask `022` a plain create gives `0644`, and the copy is kept indefinitely. The threat model rates a journal readable by others High, and says the umask must never decide who reads the ledger.
  - **Shown by:** KP5 with an owned file of mode `0600`, umask `022`, and again with a default named-user ACL on the directory. KP5 as written passes with a world-readable copy.
  - **Fix:** create it with `O_CREAT | O_EXCL | O_NOFOLLOW` and mode `0600`, never widen it, and refuse or strip an inherited ACL. Assert the mode and the absence of an ACL in KP5.

- NEEDS-HUMAN [impl] — **High**, `docs/design/specs/recovery/v1.md:813`: **`resolve` shows counterparty text in a safety question without requiring that control characters be made visible.**
  - **Input and who controls it:** a memo or payee name, written by whoever sends the payment.
  - **What goes wrong:** the question "MUST show the row and the text that was removed (from `previous_content`...)" and list the likely copies. The entry format writes every control character except seven as it is, ESC and the bidi controls included (`docs/design/specs/entry-format/v1.md:183-186`). The review file bars these categories (`docs/design/specs/review-file/v1.md:1357-1361`), but this output has no such rule. A memo can therefore clear the screen or hide the listed copy. The user then confirms a removal that did not happen, the row returns to `pending`, and its claim is released. If the copy has another amount, the exact duplicate search does not find it and the line can be booked twice. This needs the user to be misled into confirming, so it is less direct than the two findings above.
  - **Also affected:** the R8.1 listing (`:766`) and the R8.4 confirmation (`:848`), where they show payee or narration.
  - **Shown by:** RS17 (`:1060`) with `c1`'s synthetic memo `SHOP\x1b[2J\x1b[Hno entry found`. Applying the entry format's seven escapes to that string leaves both ESC sequences intact. RS17 uses only friendly text.
  - **Fix:** require every ledger or statement text that `resolve` prints to show characters of category Cc, Cf, Cs, Zl and Zp as visible escapes, with the entry's own line breaks produced by Autobook. Add the RS17 variant.

## Checked, no finding

- **The four High findings of the previous round are addressed.**
  - A pre-image that is not a regular file is never exchanged in (`lstat`, `O_NOFOLLOW`, a second look before any exchange back; BT6, BT7, T08-link, T12i, T16d).
  - `removed_hash` is now used in R8.2 (RS16).
  - Metadata tests cover ACL, extended attribute and group as well as mode.
  - An entry relinquished to the user survives an undo, in recovery and in `resolve` (T12a-kept, RS18).
- **Automatic recovery (M00 to M24):** compared with 0005 §10.4 and the threat model. A committed operation is only cleaned up; an owned file with neither hash is never touched; a missing or foreign pre-image never leads to `applied`; an undo uses its own checks and never marks a row applied.
- **Double booking through `resolve`:** R8.1 now repeats W29, W30 and W32 to W34 on the current ledger (RS11 to RS13), and the last comparison catches an edit made during the run (RS14, RS15).
- **Holds:** an edit, a removed ID or a lost entry releases none, and the file rule applies to creates only.
- **Privacy and money:** the journal is `0600` in a `0700` directory. Postings are integer cents and balances are decimal strings. No model backend, network access or new dependency is involved. The examples are synthetic.
- **Gates:** `C4-ci` has two failures: the README link to `recovery/v1.md`, and one test, `tests/test_review_file.py::test_the_command_writes_the_pending_queue_and_records_the_review` (`gate-logs/C4-ci.log:339`). The patch changes no code or test. I raise neither as a security finding and did not re-run the gate.

<!-- pdca:leaf-complete -->
