<!-- pdca:split-proposal v1 -->
# Split proposal — issue 33

<!-- Authored by the splitter from results/issue_33/brief.md, following the split the human
     decided at Plan (2026-12-10). Each child is a complete brief. The parent's Goal,
     Design, Motivation and "the spec is the contract" rule bind both children. -->

## Why this slice is oversized

#33 has two outcomes, and each can ship alone with its own defect, test and PR.

1. **A review file becomes recorded decisions.** This covers the strict parser for every row kind in `docs/design/specs/review-file/v1.md`, `autobook decide --from FILE [--check]`, the checks against the review, staging and the live chart of accounts, and the single-transaction write of decisions to staging, including `human_correction` and the `corrected` index rows. Criteria A1–A5 belong here. The surfaces are the CLI, the ledger reader (for the CoA), staging writes and a new parser. The parser decides what gets approved, so its review is the expensive part of the slice.
2. **Only a private file is believed.** This is 0005 §12's hand-back check: `lstat`, one `O_NOFOLLOW | O_NONBLOCK` open, owner, mode, ACL and file-system type checked on the descriptor, then a read and a re-check for a swap. Criterion B1 belongs here. It is OS-level code with its own failure modes (blocking FIFOs, ACLs that the mask disables, TOCTOU, no `os.fstatfs`). It has its own test seam (injected owner and file-system-type lookups) and its own environment needs (an ACL-capable tmpfs/ext*/xfs/btrfs `tmp_path`). It is reviewed for different things than the parser is.

The seam is clean because child 1 works without child 2. It reads the file with a plain open, and every outcome it promises stays true. Child 2 then swaps that read for the checked read and adds refusals. Nothing in child 1 has to be rewritten, and no content-abuse case moves between them. The parser's abuse cases (A5) test the parser and ship with it. Child 2 holds only the file-system cases.

**A seam I considered and did not take.** Child 1 could be split again into "parse and `--check`" (exit codes only) and "record to staging" (A4 plus the `corrected` reader). I am not proposing it. Every abort criterion in A2, A3 and A5 asserts "staging byte-identical, nothing recorded", and that only means something once recording exists. A third child would also be a third full cycle. If the convergence report at `split --accept` still estimates child-1 as oversized, take that seam then. The recording half would depend on the parse half.

## Wave sketch

- **#32 → child-1 → child-2.** No child runs in parallel with another.
- **child-1 waits for #32.** It parses what #32 writes, and it edits `src/autobook/cli.py` and `src/autobook/pipeline/review_file.py` after #32 has. The spec (#126) comes in through #32. The split format accepts only sibling labels in `Depends on`, so add `32` to child-1's materialised brief after `--accept`. Its *Ordering note* says this.
- **child-2 depends on child-1.** Child 2 wraps child 1's `decide` entry point: it replaces the plain read in the `decide` handler in `cli.py`, and its tests call `autobook decide`. Without child 1's command there is nothing to guard and no red/green to show. That edge already puts them in separate waves, so no `Conflicts with` is declared on top of it. Both edit `cli.py`, but the dependency covers that.
- **An alternative I rejected:** building child 2 first as a free-standing "open a private file" helper, in parallel with child 1. B1 is stated as "`decide` refuses with exit 5, records nothing". A helper tested on its own would not show that, and wiring it in would be a third change to `decide`.
- **#179 (rule-candidate file)** depends on the parent today. After `--accept`, retarget it to depend on **both** children's ids: it reuses the parser's strictness rules from child 1 and the hand-back check from child 2.

<!-- pdca:child child-1 -->
- **Slug:** review-file-parser-and-decide
- **Defect / goal:** This is missing functionality. Autobook cannot take a review file back. On `origin/main`, `autobook` has `export`, `propose` and `trial`, but no `decide` (`src/autobook/cli.py:88-150`). `src/autobook/pipeline/review_file.py` holds only the skeleton from `23ce73f`. No code gives exit code 5. Proposal 0005 §12 (`docs/design/proposals/draft/0005-beancount-ledger.md:2477-2596`), §4.2/§4.3 (`:270-283`) and the review-file spec `docs/design/specs/review-file/v1.md` (#126, reached through #32) define the command and the strict parse.

  **The spec is the contract.** Where this brief and the spec disagree on syntax, the spec wins and Do records the difference in build-notes. **Decided with the human at Plan (2026-12-10), binding:** the parser is a **pure function over the file text plus typed staging/review facts**. It implements every row kind the spec defines: split posting lines, candidate lines and `m`, trade lines, `unverified` rows, and the evidence-only "unrelated" decision. It is tested on synthetic input even where staging cannot hold that row kind yet (correlation is order 7).

  **Split boundary (child-2's):** this child reads the file with a plain open. Child 2 replaces that read with 0005 §12's hand-back privacy check. Nothing here checks owner, mode, ACL or file-system type.
- **Success criterion:** A new module `tests/test_decide.py` passes with the patch and fails with the production change reverted. It uses only synthetic data: a synthetic Beancount ledger and `config.toml` in `tmp_path`, a staging store under `XDG_DATA_HOME=tmp_path` seeded through the store API, and review files written by #32's writer or built by hand per the spec. It asserts:
  - **(A1)** Reordered rows and deleted rows parse to the same decisions by ID. An implicit withdrawal (a row the file omits) applies only to `approved` rows.
  - **(A2)** Each of these aborts with **exit 5** and its line number:
    - a typo'd account;
    - an unknown ID;
    - a duplicate ID or posting line;
    - an unknown status;
    - a date, amount or currency that differs from staging;
    - a split posting line whose amount or source account differs;
    - a posting line with no parent, or a parent missing a posting;
    - an edit of a trade line's clearing destination;
    - two `m` on one entry in one account and currency.

    On every abort, the staging file is **byte-identical** before and after.
  - **(A3)** A file that names an unknown or stale review, lists a re-proposed row, or holds a row not in its review exits **3** and records nothing.
  - **(A4)** Decisions are recorded as follows:
    - `a` records `approved` with `approved_account`, plus `approved_splits` for a split.
    - `s` records `skipped`.
    - `x` records `rejected`.
    - Each row records the difference between proposed and saved (`human_correction`).
    - A decision on an `unverified` row follows the spec: staging-only reapproval or group-aware rejection, and `s` is a no-op.
    - Approved candidate sets are stored with the review (spec R10).
    - A staging reader yields the decided rows whose saved destination differs from the proposal as `classifier.IndexRow` with provenance `corrected`. It yields no `corpus` contract rows (`contracts.py:75-77`).
    - `--check` parses and validates but records nothing.
  - **(A5)** Each of the threat model's parser abuse cases aborts with exit 5 and records nothing:
    - an oversized file;
    - a malformed ID;
    - a posting number out of range;
    - an account not in the chart;
    - invalid UTF-8;
    - a NUL or control character;
    - the spec's encoding tricks.

    No standard-error text quotes a memo, a description or a typed account, except where the spec says otherwise.
- **Falsifiability:** RED comes from C4-verify (`engine/scripts/run-verify.sh`). Its red leg reverts every non-`tests/` hunk, so the `decide` subcommand and the new parser names do not exist. Every import of a new name happens **inside a test function body**, never at module level (a collection error is UNVERIFIABLE, `engine/scripts/run-verify.sh:22-24`) and never in a fixture (a setup error does not count as a failure; the lesson of #27). CLI tests call `autobook.cli.main([...])` and turn the red leg's argparse `SystemExit(2)` into an assertion failure. Fixtures that seed staging use only names that exist on the base (#32's). RED can be produced on the environment Do gets.
- **Invariant to restore:** Saving the review file is the approval (AGENTS.md *Review interface rules*). A file is recorded whole or not at all. A recorded decision always belongs to the ID, revision and review it names, and only to destinations the live chart of accounts allows on that row's date. Sources: 0005 §12 and `:1522-1540`, AGENTS.md `:468-476` and `:585-604`, threat model `docs/design/architecture/14-threat-model.md:154-155` and `:161-166`. Self-test: guarding one rule cannot satisfy this, because it spans every row kind, the three bindings (review, staging, CoA) and the single transaction.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a (new functionality). On `origin/main`, `autobook decide --from x.review` exits 2 with "invalid choice: 'decide'".
- **Scope (one logical fix) / out of scope:**
  - **Parser:** in `src/autobook/pipeline/review_file.py` or a sibling module. A pure function from text plus typed review/staging/CoA facts to typed decisions or the first error (line number and reason kind).
  - **Command:** `autobook decide --from FILE [--check] [--config PATH]`.
    1. Load the configuration and the main ledger as `propose` does.
    2. Load the CoA through `_read_ledger`.
    3. Read the file plainly.
    4. Parse it in full and validate it against the review, staging and the CoA.
    5. Record every decision in **one** `Store.transaction`, after the whole parse has succeeded.

    Add `_EXIT_DECIDE = 5` (or the name of 0005 §4.3) beside the existing exit codes. Errors go through `_fail`.
  - **Staging:** the decision writes on the existing columns (`approved_account`, `approved_splits`, `human_correction`, `revision`, …), the `m` choice (`matched_entry`, `match_source = chosen`) and the "unrelated" judgement per spec, plus the `corrected` index-row reader.
  - **Docs, same PR:** the ch.5 sections on the review file and staging, as built. The threat model's parser bullet, as built. The spec's "chosen for v1, to confirm" items the parser had to fix are listed in build-notes and the PR body.

  Out of scope:
  - the hand-back privacy check (child-2);
  - `autobook apply` and anything written to the ledger;
  - the writer lock (#38);
  - the version gate (§9.3) beyond the spec's header binding;
  - producing candidates or evidence (order 7);
  - `resolve`;
  - the rule-candidate file (#179).
- **External dependencies:** none
- **Test file:** tests/test_decide.py
- **Citations expected:** Do must cite path:line on `main` (the folded base after #32) for every change. Peers:
  - `_read_ledger` `src/autobook/cli.py:167-189`, and how `_export` uses it (`:200-206`);
  - the main ledger from `[ledger] main` in `src/autobook/config.py`, as `_propose` does (`cli.py:309-330`);
  - `Store.transaction` `src/autobook/staging.py:360-375`;
  - staging row columns `staging.py:132-145`, and `reviews` `:163-170`;
  - exit codes `cli.py:51-66`, and `_fail` `cli.py:155`;
  - #32's review-file writer, which this parser must round-trip.
- **Difficulty:** high
- **Surfaces:** data
- **Prior-art check (triage cycles):** No parser, `decide` command or exit-5 handling exists on `origin/main`. `review_file.py` has only `23ce73f`. No open or closed PR implements any of this. PR #101 (proposal 0005) and PR #158 (driver contract and review-file privacy) are merged design text only.
- **Disposition hint:** new-feature
- **Ordering note:** Builds after #32: it parses what #32 writes, edits `cli.py` and `review_file.py` after it, and reaches #126 through it. The split format allows only sibling labels in `Depends on`, so add `Depends on: 32` to this child's materialised brief after `split --accept`. #179 depends on this child and child-2.
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
- **Slug:** review-file-handback-privacy-check
- **Defect / goal:** Once child-1 lands, `autobook decide --from FILE` believes any file it can read. It does so whatever the file's owner, mode or ACLs, its type (symlink, FIFO) or file system, and even if the file is swapped between check and read. 0005 §12 (`docs/design/proposals/draft/0005-beancount-ledger.md:2477-2596`) and PR #158 require a hand-back check before the parse. The threat model's open abuse-case item (`docs/design/architecture/14-threat-model.md:154-155`, `:161-166`) names it. Saving the review file is the approval, so a file another user could write is an approval someone else could forge.
- **Success criterion:** A new module `tests/test_review_file_privacy.py` passes with the patch and fails with the production change reverted. It has one synthetic test per case. Each refusal is **exit 5**, records no decision (staging byte-identical), and names the reason on standard error without quoting file content.
  - **(B1) Refused:**
    - a review file of mode `0640`;
    - one owned by another user (injected owner lookup);
    - a `0600` file carrying a named-user POSIX ACL entry, including one the mask disables;
    - a symbolic link to a `0600` file;
    - a FIFO (the test asserts `decide` returns and does not block);
    - a file on a file-system type outside tmpfs, ext2/3/4, xfs and btrfs (injected type lookup);
    - a file changed or replaced between the first check and the read.
  - **Accepted:** a `0600` regular file owned by the user, with no ACL, on an accepted file system. `decide` proceeds to child-1's parse and records.
  - Every child-1 test still passes.
- **Falsifiability:** RED comes from C4-verify (`engine/scripts/run-verify.sh`). Its red leg reverts this child's production hunks back to child-1's plain read. That read **runs** and accepts every refused file (it blocks on a FIFO, so the FIFO test opens with a timeout guard or a non-blocking writer and fails as an assertion, never by hanging). Each refusal therefore fails as an ordinary assertion. The new names for the injected owner and type lookups are imported **inside test bodies**, never at module level (`engine/scripts/run-verify.sh:22-24`). The tests set ACLs with `os.setxattr` on `system.posix_acl_access`, never by shelling out to `setfacl`. RED can be produced on the environment Do gets (verified at Plan: `/tmp` is tmpfs, and a mask-0 named-user ACL set through `os.setxattr` succeeds and leaves the mode `0600`).
- **Invariant to restore:** `decide` reads only bytes that were, from the first check to the end of the read, in a regular file owned by the user running Autobook, with no group, other or ACL access, on a local file system of an accepted type. If any of that cannot be shown, nothing is parsed or recorded. Sources: 0005 §12, AGENTS.md *Review interface rules*, the threat model. Self-test: a mode check alone cannot satisfy this, because it misses ACLs, symlinks, FIFOs, the file-system type and the swap.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** On the folded base (child-1 applied), write a valid review file, `chmod 0640` it, and run `autobook decide --from FILE`. It exits 0 and records the decisions. It should refuse with exit 5.
- **Scope (one logical fix) / out of scope:**
  - Before the parse, `decide` runs this sequence:
    1. `lstat` the path and refuse anything but a regular file, without opening it.
    2. Open once with `O_NOFOLLOW | O_NONBLOCK`.
    3. Check the descriptor:
       - `fstat`: the owner equals the user running Autobook, and `mode & 0o077 == 0`;
       - no access ACL: `system.posix_acl_access` holds no entries beyond the three base ones, and there is no `system.nfs4_acl`. Other xattrs, such as a security label, are allowed;
       - the file-system type is tmpfs, ext2/3/4, xfs or btrfs.
    4. Read the whole file through that descriptor. `fstat` again and compare owner, mode, size, mtime and ctime. Re-resolve the path without following a final symlink and confirm the same device and inode.
  - Python's standard library has no `os.fstatfs` (checked at Plan). How the type is read is Do's choice, but it must use the descriptor or its device, never the path again.
  - Owner and type lookups go through a narrow injectable seam, because a test can neither chown nor mount.
  - The check runs directly after the first check, with no lock (the writer lock is #38). 0005 §12 says "under the lock", and the PR body states the gap.
  - The code lives in a small module (for example `src/autobook/pipeline/handback.py`) called from the `decide` handler in `cli.py`. It replaces child-1's plain read.
  - Docs, same PR: the threat model's abuse-case item moves from open to built. The ch.5 review-file section gains the check as built.

  Out of scope:
  - every content check (child-1's parser owns A1–A5);
  - the writer lock (#38);
  - the same check for `apply`'s inputs or for #179's rule-candidate file (#179 reuses this module);
  - Windows and macOS.
- **External dependencies:** none. This is an environment shape only, with nothing to install and no doctor row. Pytest's `tmp_path` must be on a local file system of an accepted type that supports POSIX ACLs. This was verified on this host at Plan.
- **Test file:** tests/test_review_file_privacy.py
- **Citations expected:** Do must cite path:line on `main` (the folded base, child-1 applied) for every change. Peers:
  - child-1's `decide` handler and its plain read in `src/autobook/cli.py`, which this child replaces;
  - `_fail` `cli.py:155` and child-1's exit-5 constant;
  - the store's own permission check (`0700`/`0600`, refused with exit 2) in `src/autobook/staging.py`, for the mode-check idiom.
- **Difficulty:** medium
- **Surfaces:** data
- **Prior-art check (triage cycles):** No hand-back check exists on `origin/main`. PR #158 is merged design text only.
- **Disposition hint:** new-feature
- **Depends on:** child-1
<!-- pdca:end child-2 -->
