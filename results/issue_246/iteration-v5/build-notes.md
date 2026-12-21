# Build notes: issue 246 / rules-accept-writer (re-plan v4 build)

These notes are for the human at sign-off; the driver withholds them from the reviewer.

## Base, inputs, outputs

- **Target.** Ralphovi/autobook. The build sits on the folded base `pdca-integration/main-rd25cefd884af` @ `769566e`, the worktree's detached HEAD.
- **`patch.diff`.** The output of `git diff 769566e` for the worktree, with the two new files included through `git add -N`. It touches 17 files and is 228,531 bytes. All line numbers cited below are in the patched files; `base:` marks a line number on `769566e`.
- **Inputs.** I read `brief.md` and its one cited reuse input, `iteration-v4/patch.diff`, which applied cleanly with `git apply`. I then changed only what the brief's Prior-art list ("Change only") names, plus the plan-review additions.
- **Test.** `tests/test_rules_accept.py`, copied byte for byte to the bundle root. C4-verify also runs the other test files the patch touches (`test_staging.py`, `test_rule_candidates.py`, `test_admission.py`, `test_skeleton.py`).

## What changed against v4, item by item

1. **Cut rule of the take-back (T3 FAIL).** `rule_accept.py:586-617` `_RulesFile.take_back` works in this order:
   1. It sets `settled` first.
   2. It reads w as `os.lseek(fd, 0, SEEK_CUR) − len(before)`. The cut needs `0 < w ≤ len(B)`, and the count the write returned, when it returned one, must equal w (`:606`).
   3. It checks that the path names the descriptor's file, using `os.stat` and `samestat` (`_is_named`, `:653-658`).
   4. It makes one `os.pread(fd, len(before)+w+1, 0)`, whose result must equal `before + B[:w]` exactly.
   5. Only then it calls `ftruncate(len(before))` and fsync.

   Anything else is left as it is. v4's `_cut`, `_shortest_cut`, `_loads` and `left` are gone (base of comparison: `iteration-v4` `rule_accept.py:589-636`).
   `append` (`:549-566`) still makes exactly one `os.write`. v4 set the count to 0 when that write raised `OSError`; it now leaves the count unknown, so a write that got bytes in and then raised ENOSPC is measured by the offset.
2. **Reasons.** `CHANGED_UNLOADABLE` is new (`:128-132`). `_told` (`:439-455`) chooses the reason from F, which `named_now` (`:619-644`) reads through the path after the take-back. F "holds what was written" in two cases:
   - F loads and one of its rule ids is in B;
   - F does not load, and either ends with `B[:w]` (w > 0) or contains a rule id of B.

   Here w is the write's count, or the offset less `len(before)` when the write returned none (`_written_count`, `:646-651`).
3. **SIGTERM and SIGHUP.**
   - `_Signals` (`:458-496`) and `_CAUGHT` (`:108`).
   - `Interrupted(KeyboardInterrupt)`, which carries the signal number (`:151-157`).
   - Exit codes 143 and 129 sit beside `_EXIT_INTERRUPTED` with the same 128-plus-signal-number comment, and `_EXIT_SIGNALLED` maps signal to exit code (`cli.py:88-96`; base `cli.py:78-80`).
   - `except rule_accept.Interrupted` returns `_fail("interrupted", …)` (`cli.py:596-597`), and the `main` docstring mentions it (`cli.py:857`).
4. **Decisions under the lock (A8).** `_commit` (`:347-393`) recomputes `_plan` from `store.accepted_rules()`, read after `BEGIN IMMEDIATE` (`:362`). `accept()` still runs a pre-lock `_plan(…, _recorded_as_is())` (`:197`), but only to refuse early and for `--check`; its result is thrown away. `_Plan` is at `:169-174`.
5. **W1–W4 in the docs and the docstring.** The same contract is now stated in four places:
   - the module docstring, `rule_accept.py:20-60`;
   - ch.5, `05-building-block-view.md:1704-1770`;
   - ch.14, rows `14-threat-model.md:80-81` and the §14.4 bullet `:151-174`;
   - `.oss-scanner/threat_model.md:379-409`.

   Each names the saves that are caught, says a save after the write is never cut, lists W1–W4 as staying open with no planned mechanism closing them (#38 binds Autobook only), says SIGTERM and SIGHUP are handled as Ctrl-C, says a rule left at the end is recorded by a replay, and gives the repair by hand. W3 is named "SIGKILL, power loss, or any signal the command does not catch" in all four. None of them says "until", "before" or "closed by #38". The remaining "#38" mentions in those files are about the writer rule or the review-file check, not about these windows.
6. **Plan-review additions.**
   - **A2b.** `trial.py:1195` `_decisions()` returns the rejections and the accepted rule ids, and `_run_mine` sets `known = held_ids | accepted` (`trial.py:1240`; base `trial.py:1205`, `:1222-1226`). ch.5 has matching bullets at `05:1614-1622`.
   - **A2.** The latest-rejection row is at `tests/test_rules_accept.py:652`. The x-only re-run row is at `:713`: no `os.write`, the missing-rules-file refusal, and the `--check` parity.
   - **A5b.** `:908`, five faults.
   - **Second signal and signal at COMMIT.** `:2351`, `:2370`, `:2389`.
   - **Write and read discipline.** `_Calls.assert_offset_left_to_the_write` (`:1196`) asserts no `os.read`, no `fdopen` and no `lseek` other than `(fd, 0, SEEK_CUR)` on the descriptor. `_assert_content_read_last` (`:1245`) asserts the last counted call is `pread(fd, len+1, 0)` and that it returned exactly `before + B`. Every short-write test also checks `len(blocks) == 1` (or unpacks `(block,) = blocks`).
   - **The 1,000-byte fixture is dropped.** In its place: `:1843`, a save before each take-back call up to its last read, and `:2002`, the parametrised same-length short-write matrix (3 ways × 3 stop points × 2 comment positions).
   - **The "same matrix with KeyboardInterrupt".** `KeyboardInterrupt` is a fourth "signal" in the subprocess matrix at `:2326`: it is raised at the hook instead of sent.

## Decisions and interpretations for you to confirm

- **D1. When a signal is handled as Ctrl-C.**
  - **The rule.** A signal is handled as Ctrl-C while the staging transaction is open and no take-back has begun. `_handle` (`:492-496`) drops a signal once `settling` is set, or once `store.in_transaction` is False. `settling` is set as the first statement of each except handler (`:375`, `:383`, `:390`). `in_transaction` goes False when COMMIT has returned.
  - **Why the store state decides.** CPython runs a Python-level handler only between bytecodes, never inside the C call that runs COMMIT. So a signal delivered during COMMIT is handled after it; the store then reports the transaction closed, the signal is dropped and the run exits 0 (A7, signal at COMMIT).
  - **The draft I replaced.** An earlier draft set `settling` just before COMMIT ("COMMIT is next"). That dropped a signal handled in the few bytecodes between the final check and COMMIT, which breaks "until COMMIT has returned". I added a `before-commit` hook row (`_SIGNALLED`, `:2286`, in the matrix at `:2326`); that draft fails it, and the shipped code passes it.
  - **Residual races, both microseconds wide.** (i) A signal between a failing C call and the `settling` store at the top of its except handler. No CALL or RESUME runs while an exception unwinds, so none is expected, and the outcome is consistent anyway. (ii) A signal after `restore()` sets `settling` and before the earlier handler is back is dropped. By then the accept has completed or failed, so this is outside the section.
- **D2. Ignored signals stay ignored.** A disposition that is `SIG_IGN` (for example under `nohup`), or that was set outside Python (`getsignal` returns None), is left alone (`:475-484`). There is then nothing to restore.
  - Handlers are set only in the main thread, which is the only place the CLI runs.
  - The section is entered only when B is non-empty (`:366-367`). A record-only replay or an x-only file writes nothing, so it has nothing to take back.
- **D3. The cut is stricter than the brief's rule.** Besides the exact bytes and `0 < w ≤ len(B)`, the cut also needs the write's own count (when it returned one) to equal the offset's w (`:606`). This can only cut less. With no save the two are equal by construction.
- **D4. KeyboardInterrupt in the short-write-plus-save test.** A7's "saves after the write" paragraph runs three ways (short count; write then ENOSPC; short count then `KeyboardInterrupt`) and says every case ends "exit 2, and the changed reason". For the `KeyboardInterrupt` way I assert exit 130 and `interrupted` (`_CUT_SHORT`, `:1913-1917`), following A7's reasons list ("An interrupt or caught signal gives `interrupted`"). F == S and "nothing recorded" are asserted as for the other ways. If you read "exit 2" as binding for that way too, the brief contradicts itself there; I followed the reasons list.
- **D5. A staging failure behind an F that does not load gets `STAGING_LEFT`.** Example: a save before the write whose last line is `rule = []`, followed by a failed insert. The brief has only two staging reasons. The message says to run again, which then gives A5's "not valid", and the user repairs by hand. No dedicated test covers this combination.
- **D6. Masked errors kept from v4.** An unforeseen `TypeError`, `ValueError` or `KeyError` after the write still goes through the take-back first (the inner `except BaseException`). It is then passed to cli's masked "a record or a rule cannot be read; nothing was recorded" (`cli.py:606-609`).
- **D7. A5b order kept from v4.** `rule_candidates.parse` (exit 5) runs before the coa read (`cli.py:588-595`). The brief orders the three A5b refusals among themselves and before the rules file and staging, but does not place the parse. A file that does not parse, given a bad coa, therefore exits 5.
- **D8. A follow-up for W1–W4 is yours to file.** Per A7, I did not file one.

## Alternatives rejected, with costs

- **R1. Deferring signals with `signal.pthread_sigmask`.** This means blocking SIGINT, SIGTERM and SIGHUP in the main thread across the take-back, then draining them with `signal.sigtimedwait(…, 0)`: about 20 lines in `_Signals`.
  - **Why rejected.** The mask is per thread. `rule_accept` imports `mining`, which loads numpy and scikit-learn, and OpenBLAS starts worker threads with the signals unblocked. The kernel can deliver a process-wide SIGTERM to one of those threads, CPython's C handler then sets its flag, and the main thread runs the Python handler anyway. So the mask would defer nothing; the handler's own state is what decides (D1).
- **R2. A `before_commit` callback on `Store.transaction`.** The sketch is `def transaction(self, before_commit: Callable[[], None] | None = None)` plus `if before_commit is not None: before_commit()` before `self._db.execute("COMMIT")` (`staging.py:565-577`). That is +4 lines in staging and +1 in `rule_accept`.
  - **Why rejected.** It draws the same boundary as D1: handled before COMMIT starts means a take-back, handled after it returns means dropped. Reading `store.in_transaction` in the handler gets that boundary with no change to the transaction API that `propose`, `review-file` and `decide` share.
- **R3. Closing W4.** Append-only writing cannot close the gap between the pre-write check, the write and an editor's save, and an advisory lock binds no editor. The brief puts this out of scope; it stays open and is documented.

## Forced refutation

### (a) Genuine red? Yes

- **C4-verify.** I ran `engine/scripts/run-verify.sh` with `PDCA_BUNDLE` and `PDCA_WORKTREE` set. It reverted every production hunk (`git apply -R --exclude tests/*`) and re-ran the five test files.

  | Leg | Ran | Failed | Collection errors |
  |---|---|---|---|
  | Red (fix reverted) | 666 | 211 | 0 |
  | Green (fix applied) | 666 | 0 | 0 |

  Result: `PDCA-EVIDENCE: C4 PASS`.
- **Mutants of each new mechanism.** On the reverted base, `rules accept` does not exist, so I also took each new mechanism out of the fixed tree alone. After each run the file's sha256 matched again; no mutant code remains (checked with grep).

  | Mutant | Rows that went red |
  |---|---|
  | M1: v4's cut behind a save (cut when F ends with `B[:w]`) | 26: the never-cut short-write matrix (18), W4 (4), saves after the write that keep the rules (2), a save before the take-back's read (1), a staging failure behind a save (1) |
  | M2: per-line decisions from the read before the lock | 4: A8 two-run, accepts-the-same-file × store × left |
  | M3: only SIGINT caught | 10: every SIGTERM or SIGHUP subprocess row |
  | M4: no deferral once a take-back has begun | 4: second signal (3 of 4) and ENOSPC plus SIGTERM |
  | M6: no "does not load" reason | 14 |
  | M6b: no "ends with `B[:w]`" clause | 2: the W4 short-before-the-first-id rows |
  | M7: a second `os.write` for the rest | the `returns` short-write row (11 writes) |
  | M8: `trial mine` ignores acceptance records | 2: the A2b rows |
  | B1: `settling` set before COMMIT (the draft in D1) | 3: the `before-commit` rows (SIGINT, SIGTERM, SIGHUP) |
  | B2: the handler ignores `in_transaction` | 2: the signal-at-COMMIT rows |

  - **The first M2 attempt was invalid.** It called `_recorded_as_is()` inside the transaction. That still reads after BEGIN, so it was not a mutant of the defect and its all-green result proved nothing. The valid M2 decides from the read made before `open_as_is`.
  - **M4's one green row.** The SIGINT-then-SIGINT row at the cut stays green under M4: the second SIGINT gives the same F and the same 130. The SIGHUP-then-SIGTERM row at the same point tells them apart, and it went red.

### (b) Production path? Yes

- **Every row drives the real CLI.** Each test calls `autobook.cli.main(["rules", "accept", …])`, in one of two ways:
  - in process, through `World.accept` (`tests/test_rules_accept.py:329-350`);
  - in a real child process (`sys.executable -c`): `_SIGNALLED` `:2213`, `_KILLED_AFTER_THE_WRITE`, `_KILLED_AFTER_THE_APPEND`. The child imports the worktree's `autobook`.
- **Injection only wraps.** It wraps `os.*` as `autobook.pipeline.rule_accept` sees it, and the staging methods `record_acceptance` and `transaction`. The writer itself runs unmodified.
- **Inputs are real.** Candidate files come from the real `trial mine` (`World.mine`). Signals are real (`os.kill(os.getpid(), sig)`), go to the production handlers, and the child compares `signal.getsignal` before and after.

### (c) Fixture includes the fault? Yes

- **Saves are real writes.** They hit the real inode in place, or arrive by a real `os.replace` over the path or the link's target. They land before every counted call after the write (A6(c)/(d)), and before every take-back call up to its cut (`:1843`, `:2002`). In `:2002`, index 0 is right after the bytes got in.
- **Short writes really write `B[:w]`.** The test then returns w, raises ENOSPC, or raises `KeyboardInterrupt`.
- **The other faults are real too.**
  - `SQLITE_FULL` caps the real store's pages (`:1761`).
  - Kills are `os._exit` in a child, after a real write.
  - The A8 row runs a real second `rules accept` on the same store and file while run 1 is paused before BEGIN (`:2640`).
  - Signals are delivered by the kernel to the child.
- **Data is synthetic.** Everything lives in `tmp_path`, with synthetic tokens and the creditor ID `DE98ZZZ09999999999`. Every in-process call's stderr is checked against `SECRETS` (`:349`).

## Checks run

- **Gate.** `engine/nox.sh gate` passed every session: fmt, lint, types (mypy strict), test-3.14 (2,825 passed, 15 deselected), licences, typos and docs.
- **Formatter.** `nox -s fmt -- --fix` left all 80 files unchanged on the final run.
- **Commit hooks.** `gitleaks stdin --redact --ignore-gitleaks-allow` found no leaks in `patch.diff` or in any touched file. No touched path matches the forbid-machine-local-files pattern. No new dependency: only the standard library's `signal`, `threading` and `dataclasses`.
- **No commit, no push, no PR.**

## Housekeeping (my deviations)

- **A log file outside the harness roots.** I sent one gate run's output to `/tmp/issue246-gate.log`. It holds only gate output, and I may not remove files. Every later run was piped instead.
- **A mutant hung a test run.** My first M7 was an unbounded write loop, and it hung pytest: the test's size function gave 0 on the rest, so the loop never ended. SIGTERM did not stop it, because the handler under test caught it; SIGKILL on my own pytest process did. The source was restored to the same sha256, and M7 was re-run with a bounded loop.
