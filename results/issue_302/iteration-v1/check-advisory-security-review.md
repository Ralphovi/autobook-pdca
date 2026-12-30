Attacker-reachable inputs this diff touches: no code path. The patch is a draft specification, and nothing it describes is built. It does set the rules #38 and #39 will build for one untrusted input, **the ledger's other writers** (threat model input 4: saves, permission changes and moved files after a crash). A changed memo on a repeated line also reaches it. The findings below are therefore against the design, rated as if built. None can be reproduced yet, so each gives the crash point or test that would show it.

## Findings

- NEEDS-HUMAN [impl] — **High**, `docs/design/specs/recovery/v1.md:513` (with `:569`, `:579`, `:623`): **the file at `preimage_path` is never required to be a regular file, so recovery can install a symbolic link as the ledger.**
  - Input: another program (backup or sync tool, or the user) that moves the pre-image away after a crash and leaves a link. `apply-in` R6, *The owned path*, already plans for this on the owned path.
  - What goes wrong: only the owned path gets the "not a regular file" rule. Read through the link, the content is *previous* and the metadata is right, so M12 runs. A failed check (M12b) then exchanges the link itself into the owned path. M12d and M16a exchange the file back *because* its metadata or content is wrong, so they do the same. A FIFO there would hang recovery when it is opened.
  - Those exchange backs (M12d, M14a, M16a) also never restate W06, the `lstat` of the owned path immediately before any exchange back.
  - Test: setup J, K4; `mv` the pre-image elsewhere and `ln -s` to it; add a load error to `hand.bean`; `apply --from F`. Require exit 4, nothing exchanged, journal kept, owned path still a regular file. Repeat with a FIFO.
  - Fix: `lstat` the pre-image path, open it with `O_NOFOLLOW | O_NONBLOCK`, and give a non-regular file its own branch that never exchanges.

- NEEDS-HUMAN [impl] — **High**, `docs/design/specs/recovery/v1.md:706` (with `:170`, `:710`): **`removed_hash` is recorded but no rule reads it, so `resolve` of an undo misses the exact entry the undo removed.**
  - Input: a user or editor that puts back an entry which had been edited before the undo.
  - What goes wrong: "still present" and "verified" test only the proposal ID and `rendered_hash`. If the user had edited the entry first, the text the undo removed has `removed_hash`. Put back without its ID, it matches neither. The user gets only the generic "edited copy" question, although the journal can identify the entry. One wrong confirmation returns the row to `pending` while its payment is still in the ledger. With an edited amount, the exact search does not find it either, and the line can be booked twice.
  - Test: J applied; change `c1`'s entry to −11.00; `undo B`, killed at K4; paste the −11.00 entry back without its `autobook-id`; `resolve B --keep-current`. Require `c1` listed as still present, with its status and claim kept.
  - Fix: count `removed_hash` as presence, and make the confirmation name the entries it could not rule out.

- NEEDS-HUMAN [impl] — **High** (test covers only the friendly path), `docs/design/specs/recovery/v1.md:801` (used by T05b, T06b, T12c to T12e, T14b, T16b): **every metadata test is a `chmod`, so an implementation that ignores ACLs, extended attributes and group passes them all.**
  - Input: whoever changes permissions on the owned file or the pre-image after the crash.
  - What goes wrong: `:71` defines the writer's metadata as mode, owner, group, no ACL and no extended attribute, but nothing tests the last three. On a `0640` file, a named-user read ACL leaves `st_mode` at `0640` (checked here with `setfacl -m u:<uid>:r`). A mode-only comparison would then run M12a or M12b instead of M12c, and could exchange an ACL-carrying file in or away unnoticed.
  - Test: repeat T05b, T12c and T12d on a `0640` ledger with a named-user ACL, with a `user.*` extended attribute and with a changed group. Each must give the same result as its `chmod` version.

- NEEDS-HUMAN [impl] — **High** (missing test), `docs/design/specs/recovery/v1.md:631` and `:717`: **no test shows that a relinquished entry survives an undo.**
  - The threat model names this case for a live undo, recovery and undo resolution alike. The specification states the rule twice, but none of T00 to T24, RS1 to RS10 or KP1 to KP4 has a `rejected` row in an undo.
  - Test: setup V; `resolve --reject` of `c1`; `undo B`, killed at K4. Then (a) `undo B` again, and (b) a save followed by `resolve B --keep-current`. Require in both that `c1` stays `rejected` with the same revision, that its entry is still in the owned file, and that `removed` does not list it.

- NEEDS-HUMAN [human] — **High**, `docs/design/specs/recovery/v1.md:715` (with `:491`, and open question 10 at `:940`): **an undo releases the hard hold of an `unverified` match without resolving its conflict.**
  - Input: the user's edit of a hand-written matched entry, followed by `undo`.
  - What goes wrong: R6 lets a hold end on an undo only after the undo "verified that its write is gone". A match has no write, yet R7.1 and R8.2 send every `released` row to `pending` and drop its claim. R8.2 does so even where the undo was never exchanged and every created entry is still there. The lost entry is then no longer held, and its line can be approved as a new create beside it.
  - Test: FP3's state (V, with H edited to −31.00), then `undo B`, then `propose`. The −30.00 line has no candidate and nothing holds it, so an ordinary `a` books the payment again. Second case: setup U, K3, a save into the pre-image, `resolve B --keep-current`. `c1` and `c2` stay `applied`, while `m1` goes to `pending`.
  - Why a human: 0005 pulls both ways. §8.2 says an edit or lost identity never releases the hold; §10.5 says undoing a matched row releases its claim; §10.4 releases it only "whenever the created part of the undo is accepted". Decide whether an `unverified` match whose entry is lost must go through `--reject`, and whether an undo that removed nothing may release matches.

- NEEDS-HUMAN [human] — **High if it happens, normally caught later**, `docs/design/specs/recovery/v1.md:676` (with `:685`): **`resolve` can mark a create `applied` beside a hand-booked duplicate without mentioning it.**
  - Input: a user who books the line by hand while the batch is stuck, which R6 itself tells them to do for a write that is not found.
  - What goes wrong: R8.1 repeats the step 6 checks plus W14 and W19. The duplicate searches for an ordinary create (W29, W30, W32 to W34) run in step 3 only, and R8.1 checks no balance movement or closing balance. The row passes, exit 0, and the payment is in the ledger twice. A later closing-balance check (W70) would report the extra posting, but only where the statement states a balance.
  - Test: FP2's state, where `c1`'s entry has lost its ID. The user adds a hand entry for `c1`'s line, then puts the ID and the amount back as in FP4. `resolve B --keep-current` marks `c1` `applied` and lists nothing.
  - Why a human: 0005 §10.4 says "as the read-back would", so the specification follows it as written. Decide whether `resolve` should run the step 3 searches as well, or at least list the candidates it finds.

## Checked, no finding

- **R7 against the severity scale.** A committed operation is only cleaned up. *Neither* hash touches nothing. The *after* hash validates against the journal's baseline, with undo's own checks for an undo. A missing pre-image keeps the journal. No row is marked applied because its ID is present, and M12b rolls back the whole batch.
- **R1 durability order.** The journal is durable before the scratch file, the pre-image before `published`, and `published` before the exchange. The compare runs again just before the exchange. No crash point leaves an exchange without a journal.
- **R6, what rules an entry out.** The unchanged-file rule is sound for creates and is rightly withheld from matches. Where the evidence lacks the file list, more entries are held, not fewer.
- **R4 and R8.4 group rejection.** Rejected entries stay the user's and count again in every search. The review-file specification's G1 already reports rows rejected without an `x` and refuses a contradicting approval.
- **R5, a changed memo.** It invalidates the approval, and only a new review restores it. The booked destination governs, so counterparty text cannot redirect a write.
- **Privacy.** The journal (`0600` in a `0700` directory) and the evidence stay in the private store. The examples are synthetic, and nothing reaches a model backend.
- **Money.** Amounts are decimal strings or integer cents, with no float.

<!-- pdca:leaf-complete -->
