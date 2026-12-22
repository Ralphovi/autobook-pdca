# Design proposal — issue 33 / review-file-parse-and-decide

> The Plan artifact for Ralphovi/autobook#33 (build step 6b, order 6 of architecture ch.9).
> **This parent is to be SPLIT** (decided with the human at Plan, 2026-12-10) into the two
> children described under *Split* below. This brief states the whole slice so the splitter
> and the children inherit one design. The design is already upstream: proposal 0005 §12
> and §4.2/§4.3, AGENTS.md *Review interface rules*, the threat model's open abuse-case item,
> and the review-file specification `docs/design/specs/review-file/v1.md` (#126, wave 1,
> draft). **The spec is the contract.** Where this brief and the spec differ on syntax, the
> spec wins, and Do records the difference.
>
> Also decided with the human: the parser is a **pure function over the file text plus typed
> staging/review facts**, so it implements every row kind the spec defines (split posting
> lines, candidate lines and `m`, trade lines, `unverified` rows, the evidence-only
> "unrelated" decision). It is tested with synthetic input, even where staging cannot yet
> hold that row kind's data (correlation is order 7).

- **Slug:** review-file-parse-and-decide
- **Kind:** enhancement (design proposal)
- **Goal:** `autobook decide --from FILE` checks that the handed-back review file is private, parses it strictly by ID against the review it names and against staging, validates every edited destination account against the live chart of accounts, and records the decisions to staging in one transaction. On any error it aborts with a line number or reason and records nothing. `--check` parses only. Nothing is written to the ledger.
- **Success criterion:** Together, the two children's test files show all of the following on synthetic data:
  - (A1) Reordered rows and deleted rows parse to the same decisions by ID. An implicit withdrawal (a row the file omits) applies only to `approved` rows.
  - (A2) A typo'd account aborts with exit 5 and its line number. So do: an unknown ID, a duplicate ID or posting line, an unknown status, a date, amount or currency differing from staging, a split posting line whose amount or source account differs, a posting line with no parent or a parent missing a posting, an edit of a trade line's clearing destination, and two `m` on one entry in one account and currency. On every abort, staging is byte-identical (no decision recorded).
  - (A3) A file naming an unknown or stale review, listing a re-proposed row, or containing a row not in its review exits 3 and records nothing.
  - (A4) `a` records `approved` with `approved_account`, and `approved_splits` for a split. `s` records `skipped`. `x` records `rejected`. The difference between proposed and saved is recorded per row (`human_correction`). A decision on an `unverified` row follows the spec (staging-only reapproval or group-aware rejection; `s` a no-op). The corrected rows are readable back as `corrected` index rows.
  - (A5) The threat model's parser abuse cases each abort with exit 5 and record nothing: an oversized file, a malformed ID, a posting number out of range, an account not in the chart, invalid UTF-8, a NUL or control character, and the spec's encoding tricks. No error message quotes a memo, description or account typed.
  - (B1) `decide` refuses with exit 5, recording no decision and naming the reason: a review file of mode `0640`; one owned by another user (injected, see B's falsifiability); a `0600` file carrying a named-user POSIX ACL entry, including one the mask disables; a symbolic link to a `0600` file; a FIFO, which must not block; a file on a file-system type outside the list; and a file changed or replaced between the first check and the read. It accepts a `0600` regular file owned by the user with no ACL on an accepted file system. One synthetic test per case.
- **Falsifiability:** See each child. Both get a genuine red on the host through C4-verify: the `decide` subcommand and the new names do not exist once the production hunks are reverted, and the tests import new names inside test bodies, never at module level (a collection error is UNVERIFIABLE, `engine/scripts/run-verify.sh:22-24`).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 32
- **Conflicts with:** none
- **Ordering note:** Wave 3, after #32 (it parses what #32 writes and edits `cli.py` and `review_file.py` after it) and #126 (reached through #32). The children: 33A depends on 32. 33B depends on 33A, because both edit the `decide` command in `cli.py` and B wraps A's entry point. #179 depends on both children.
- **Surfaces:** data
- **Scope:** The strict review-file parser, `autobook decide` with `--check`, recording decisions to staging, and the hand-back privacy check of 0005 §12 for `decide`. / out of scope: `autobook apply` (the writer, order 8); the writer lock (#38; where 0005 §12 says "under the lock", this slice runs the second check directly after the first, before parsing); the version gate (§9.3) beyond what the spec's header binding requires; producing candidates or evidence (order 7); `resolve`; the rule-candidate file (#179, which reuses the strictness rules).
- **Difficulty:** high. The parser decides what gets approved: a misread row means a wrong booking once the writer exists. The slice touches the CLI, staging writes, the ledger reader (for the CoA) and an OS-level file check, which is why it is split.
- **External dependencies:** Environment shape only, nothing to install: child B's tests need pytest's temporary directory on a local file system that supports POSIX ACLs and is of an accepted type (tmpfs, ext2/3/4, xfs or btrfs). No command detects this ahead of the run, so it has no doctor row. Verified at Plan on this host: /tmp and the user runtime directory are tmpfs, and a named-user ACL with mask 0, set through os.setxattr on system.posix_acl_access, succeeds and leaves the mode at 0600.
- **Test file:** child A `tests/test_decide.py` (new); child B `tests/test_review_file_privacy.py` (new).
- **Citations expected:** Do must cite path:line on `main` for every change. Peer callsites:
  - **Ledger read for the live CoA:** `_read_ledger` `src/autobook/cli.py:167-189`, which loads the configured main ledger the way `export` does (`:200-206`). `decide` gets the main ledger from the configuration (`src/autobook/config.py`, `[ledger] main`) like `propose` (`cli.py:317`).
  - **One transaction per call, rollback on exception:** `Store.transaction` `src/autobook/staging.py:360-375`. Every decision of one file goes in one transaction, after the whole parse has succeeded.
  - **Staging row columns:** `staging.py:132-145` (`approved_account`, `approved_splits`, `human_correction`, `revision`, …), `reviews` `:163-170`.
  - **Exit codes:** `cli.py:51-66` (`_EXIT_USAGE` 2, `_EXIT_GATE` 3, `_EXIT_REJECTED` 7). Add 5 per 0005 §4.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:270-283`). Error printing goes through `_fail` `cli.py:155`.
  - **Design:** 0005 §12 `:2477-2596` (parser rules and the hand-back check); the binding of the batch to the review and `unverified` decisions, `:1522-1540`; AGENTS.md `:468-476`, `:585-604`; threat model `docs/design/architecture/14-threat-model.md:154-155`, `:161-166`.
- **Prior-art check (triage cycles):** Searched by path. No parser, `decide` command, or exit-5 handling exists on `origin/main` (`cli.py` has `export`, `propose`, `trial`). `review_file.py` has only the skeleton commit `23ce73f`. No open or closed PR implements any of it. The issue's amendments cite PR #101 (proposal 0005, docs) and PR #158 (driver contract and review-file privacy, docs), both merged design text.
- **Disposition hint:** new-feature

## Split

**33A: strict parser and `decide` to staging.** Criteria A1–A5. Test file `tests/test_decide.py`. It adds the parser (in `review_file.py` or a sibling module) and the `decide` subcommand (`--from FILE`, `--check`, `--config`), which reads the file plainly (B replaces the read), loads the CoA, parses against the review and staging, and records in one transaction. It owns the content abuse cases from the threat model. Depends on 32.

**33B: hand-back privacy check.** Criterion B1. Test file `tests/test_review_file_privacy.py`. Before the parse, `decide` runs:

1. `lstat` the path and refuse anything but a regular file, without opening it.
2. Open once with `O_NOFOLLOW | O_NONBLOCK`.
3. On the descriptor, `fstat` (owner equals the user running Autobook; `mode & 0o077 == 0`), check for any access ACL (`system.posix_acl_access` with entries beyond the three base ones, or `system.nfs4_acl`; other xattrs such as a security label are allowed), and check the file-system type against tmpfs, ext2/3/4, xfs and btrfs.
4. Read the whole file through that descriptor, `fstat` again and compare owner, mode, size, mtime and ctime, and re-resolve the path without following a final symlink to confirm the same device and inode.

Any failure is exit 5, records nothing, and names the reason. Python's standard library has no `fstatfs` (checked at Plan: `os.fstatfs` is absent), so how the type is read is Do's choice; it must be by the descriptor or its device, never by the path again. The tests set ACLs with `os.setxattr`, never by shelling out to `setfacl`. "Another owner" and "refused file-system type" are exercised through a narrow seam (the owner and type lookups injected), because a test cannot chown or mount. Depends on 33A.

## Motivation

Saving the review file is the approval (AGENTS.md). A parser that misaligns rows, accepts a typo'd account, or reads a file another user could have written turns an approval into a wrong booking once `apply` exists. The parser and `decide` close order 6's loop: decisions are recorded, and they form the correction corpus during shadow mode.

## Design

- **Parse in full before recording anything.** Parse the whole file into typed decisions, check them all against the review (IDs, revisions), staging (date, amount, currency, split postings, source account, trade destination) and the CoA (open on the row's date, currency allowed, not the source account; only on rows marked `a`, and per spec for `m`). Then record everything in one transaction. On any failure, exit with the code and the line, and record nothing.
- **Errors** name the line number and the reason kind (`line 12: unknown account`). They do not quote the typed account, memo or description (stderr reaches logs, ch.8 §8.5), except where the spec states otherwise.
- **Recorded per row:** status; `approved_account` / `approved_splits`; `human_correction` (proposed against saved); the `m` choice (`matched_entry`, `match_source = chosen` where the spec says); the "unrelated" evidence judgement per spec. Approved candidate sets are stored with the review (spec R10).
- **Corrected rows:** a staging reader yields the decided rows whose saved destination differs from the proposal as `corrected` index rows (`classifier.IndexRow`, provenance `corrected`), so kNN and mining can use them. It produces no `corpus` contract rows: per `contracts.py:75-77`, corrected rows never travel over that contract.

## Alternatives considered

- **One slice.** Rejected with the human: the OS-level check is independent, testable on its own, and doubles the reviewer's load.
- **The privacy check in A, the abuse tests in B.** Rejected: the parser's abuse cases test the parser, so they ship with it. B holds the file-system cases.

## Impact & compatibility

New command and exit code 5. Staging gets its first decision writes. The ledger is never written. Under AGENTS.md's human-only items this does not write the ledger, but it decides what a later `apply` books. The reviewer should flag anything in the parser that could let a row through unchecked.

## Open questions

- Spec items "chosen for v1, to confirm" that the parser had to fix. Do lists them in build-notes.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
