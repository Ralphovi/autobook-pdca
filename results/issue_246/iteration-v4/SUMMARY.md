# Result — issue 246 / rules-accept-writer

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: After #245, a mined candidate can be seen and measured with `trial mine`, but the only way to adopt it is to copy it into the rules file by hand. That leaves no record of the decision, no `created-by = "mined"` provenance, and no memory of a rejection. Goal: a mined rule reaches the rules file **only** through a human `a` on a line of #245's candidate file, run through `autobook rules accept`. The acceptance is recorded in staging in the same transaction as the append. A rejected (`x`) candidate is not offered again unless its held-out numbers change. Outside the windows named below, no editor save, concurrent run, Ctrl-C or kill leaves the rules file and staging in a state the user cannot repair by running the same command again. Within the windows named below, no editor save is lost. Design: proposal 0004 §4 (`auto` default, privacy), §5 R2, graduation criterion 2; proposal 0005 §4.2. Where they conflict, 0005 wins over 0004, and both win over this brief.
- Success criterion: In `tests/test_rules_accept.py`, on synthetic corpora, coa contracts, rules files and staging stores in `tmp_path`. The rules file is passed with `--rules`, staging is found through `XDG_DATA_HOME`, and candidate files are written by #245's `trial mine`. Throughout: **B** is the exact block of bytes this run appends, **S** is the bytes of an editor's save, and **F** is what the file the rules path names holds once the command has exited.
  - **A1 Round-trip.** Mark one line `a` and run `autobook rules accept --from FILE --coa COA`. It exits 0 and appends exactly one rule to the rules file, with id `mined-<candidate id>` (`rule_candidates.rule_id`). #42's `rules.load` loads it unchanged, with `created-by = "mined"`, `mined_cutoff` and `held_out`. `rules.classify` classifies a synthetic row the rule matches with `method = rule` and that `rule_id`. #32's renderer shows it as `rule <rule_id>`. When #245's B5 injection memo (quote, newline and `[[rule]]`; U+2028, U+202E, DEL) is accepted, exactly one `[[rule]]` is appended, its `match.pattern` equals `literal_pattern(token)`, and no rule with id `x` appears.
  - **A1b Several `a` lines (plan review 2026-12-17).** A file with three `a` lines (a tier-1 and two tier-4 candidates) and one `x` line exits 0. One run appends **one** block B that holds the three rules in the order of their lines, and commits once. That commit holds all three acceptance records and the rejection. If any line is refused (A3), or the run fails (A5–A7), no line is recorded and no rule is left in F except as A7 allows for B as a whole. Each A3 row is repeated with the refused line placed **after** two valid `a` lines, so an implementation that handles only the first line, or appends as it goes, goes red.
  - **A1c Symlinked rules file (decided with the human 2026-12-17).** When the rules path is a symlink to a private regular file (a dotfiles setup), `rules accept` follows it, as `rules.load` (`rules.py:282`, no `O_NOFOLLOW`) and `trial mine` do. The privacy checks of A5 apply to the target, through `fstat` on the descriptor. B is appended to the target, and the path stays a symlink. A link to a missing target is A5's "does not exist" case. A link to a group-readable file is A5's "not a private file" case. A6(c) has a case for the link itself being retargeted.
  - **A2 Rejection.** `x` records the rejection (candidate id, coverage, correct count) in staging. A second `trial mine` with equal held-out numbers does not offer the candidate. One whose coverage or correct count differs offers it again.
  - **A3 Strict, all or nothing (exit 5).** Each case below aborts the whole file with exit 5, leaves the rules file and staging **byte-identical**, and records nothing. The message gives the line number and a fixed reason only, for example "line 7: target is not an open account". The cases:
    - any refusal by #245's parser (a bad status, a duplicated id, an edited score, cutoff, bar or id);
    - an id that is not the line's own: `rules accept` recomputes the candidate id from the line's tier, source, sign, match and **mined** target, as `rule_candidates.candidate_id` (`:164`) computes it, and refuses a line whose ID differs. A check value alone does not show this, because anyone can recompute it (`_check`, `rule_candidates.py:258-262`). Fixture: a line whose ID is changed and whose check value is recomputed with `rule_candidates._check`, so `parse` accepts it. Reason: `line N: the ID does not match the line's rule`;
    - an `a` on a candidate whose rule id is already in the rules file as a rule that differs in any field (a hand-written rule with that id included; the equal-rule case is A8);
    - an `a` on a rule id that already has an acceptance record (A8);
    - an edited target that is not an open account of `--coa`, or equals the source.

    #195's `handback.check` refuses a group-readable candidate file the same way: exit 5, nothing appended or recorded. That refusal is about the whole file, so its message gives the reason and no line number. Every A3 test asserts the exit code and the reason.

    **`--check`** (plan review 2026-12-17) runs every refusal the real run makes before it writes: all of A3, all of A5 (including "would not load with B added", worked out in memory), and A8's already-accepted refusal. Each one gives the **same exit code and the same stderr** as the real run. `--check` takes no staging transaction. It reads staging as `open_current` does, so A6(a) does not apply to it. It leaves the rules file and staging **byte-identical** and creates nothing, whether it exits 0 or refuses. The test runs every A3, A5 and A8 fixture both ways and compares the exit code and stderr. It asserts that both files are byte-identical after each `--check` run, and after a clean `--check` that exits 0.
  - **A4 `auto`.** `auto` is set from the line's own held-out numbers, which #245 scores standalone (B1a, `rule_candidates.standalone`). A candidate with no held-out rows, or below either header bar, is accepted with `auto = false`. One meeting both bars gets `auto = true`. No other line of the file affects it. The test reproduces the ZETA MARKT case through `trial mine`: the tier-1 line is marked `x` and the tier-4 line `a`. The tier-4 rule, standalone 4 / 8, is appended with `auto = false`, so `rules.classify` does not pre-mark a new creditor-ID row with it. An edited target gets `auto = false`. Nothing in Autobook ever raises a written `auto = false`.
  - **A5 Privacy and the rules file's own refusals (exit 2).** Nothing `rules accept` writes to standard error contains a token, memo, creditor ID, account or **rule id the user wrote**. The test checks the stderr of every A3, A5, A6, A7 and A8 case against the fixture's values. `RulesError` text is never passed on, because it quotes rule ids and unknown keys (`rules.py:357`, `:333-336`). Each case below exits **2**, records nothing, and leaves the rules file and staging byte-identical. Its stderr is exactly one of these fixed reasons, asserted verbatim. Here and in every quoted reason in this brief, "stderr is exactly R" means the line `error: R`, as `cli._fail` writes it (`cli.py:199-204`):
    - missing (the default path on a fresh install, or one named with `--rules`): `the rules file does not exist: create it with the line "version = 1" and mode 0600; nothing was changed`. No rules file is created. Re-running after the file is made succeeds.
    - not a private regular file of the user: `the rules file is not a private file of yours (it needs mode 0600); nothing was changed`.
    - unreadable or unwritable: `cannot read or write the rules file; nothing was changed`.
    - does not load (bad TOML, schema, duplicate id): `the rules file is not valid (RulesError); nothing was changed`. The fixture's malformed hand-written rule has a token-like id, and the test asserts that id is absent from stderr.
    - loads, but would not load with B added (for example a static `rule = []`): `the rules file would not load with the rule added; nothing was changed`.
  - **A6 Concurrency and editors (exit 2).** Each case below exits 2 and never commits an acceptance whose rule F lacks. Cases (b)–(d) give one of A7's two "the rules file changed" reasons, asserted verbatim. Case (a) gives its own reason, quoted below. Each is then repeated with the lock released or the file left alone, and the repeat must succeed. Every case is driven deterministically through a monkeypatch or hook, not by timing.
    - (a) A second `rules accept` while the first holds the staging transaction. Its reason is exactly `the staging store is in use by another run`, which is `StoreError`'s text from `Store.transaction` (`staging.py:494`), passed on as `decide` does (`cli.py:492-493`). Records nothing; files byte-identical.
    - (b) The rules file's bytes changed between the first read and the write. Nothing is written or recorded, and F is the changed bytes, byte-for-byte.
    - (c) **A save by rename** (write a temp file, then rename it over the path) injected before **every** call between the write and COMMIT that looks the path up (`os.stat`, `os.lstat`, `os.open` or anything else that resolves the rules path). F == S byte-for-byte and nothing is recorded. With a symlinked rules path (A1c), the same injection is repeated twice. Once, the **link itself** is retargeted to another private file T before each such call: F (what the path now names) == T byte-for-byte, and nothing is recorded. Once, the save is renamed over the link's **target**: F == S.
    - (d) **An in-place save** (same inode; once the same length as `before + B` and once a different length) injected before **every** call between the write and COMMIT that reads or checks the file (`os.stat`/`os.fstat`/`os.lstat`/`os.open`/`os.pread`/`os.read`/`os.lseek`). The test arms its injector when `os.write` returns, finds the calls by counting them in a dry run, and injects the save before the 1st, 2nd … Nth such call. In no case is an acceptance committed whose rule F lacks. This covers v2's T3 FAIL: an in-place save after the final content read and before the identity check committed one acceptance of an absent rule.
      - **The final content read** is one `os.pread` or `os.read` call on the rules file's descriptor. It returns the expected bytes `before + B` together with at least one byte more, so a longer file is seen. It is the **last** counted call before COMMIT: no `os.*` read or check of the rules file follows it. Reading through builtin `open()`/`io`, or through `rules.load` (which reads with `os.fdopen(...).read()`, `rules.py:294-295`), does not count as the final read. A read-until-EOF loop is not allowed either, because its trailing empty read would follow the content.
      - The test asserts that the dry run counted N ≥ 1 calls and that the **last** counted call is an `os.pread`/`os.read` that returned non-empty bytes. So the test cannot pass vacuously, and A6(d)'s "every call" can be met, because no counted call comes after the content was obtained.

    S never contains the rule in these fixtures. The window that stays open before #38 is the one between the last counted call and COMMIT. For in-place saves that call is the final content read. For renames it is the last path lookup. A save in that window is a later edit of an accepted rule's file, and no criterion here covers it. The threat-model entry and ch.5 both name it.
  - **A7 Saves before the write, take-back, and what the user is told.** An in-place save S lands after the first read and before the write, so B lands after S. Two fixtures:
    - (i) S plus B loads: S is an ordinary edit of a hand-written rule's target.
    - (ii) S plus B does not load: S's last line is `rule = []`.

    In both, the command exits 2 and records nothing. Afterwards **either F == S or F == S + B**, and F == S + B only when it loads with `rules.load`, so (ii) always ends with F == S. Run the same candidate file again: (i) exits 0 with the rule in F and recorded, and (ii) exits 2 with A5's "would not load with the rule added" reason and changes nothing.

    In general, after any staging failure, rollback, Ctrl-C or kill following the write, F differs from S (or from `before`) only by B at the end, and such an F loads. The one exception is the short-write window below. Whether B stays is Do's choice within that rule.

    A take-back never cuts a save, in place or by rename, that lands before the take-back's last content read. The test injects the save before every reading or checking call between the decision to take back and the truncation, as in A6(d), and asserts F == S. A save after that last read and before the truncation is a pre-#38 window that stays open and is named in the threat model and ch.5.

    A `KeyboardInterrupt` injected right after the write syscall, and a short write followed by an interrupt, each leave either F == `before` with nothing recorded, or a state that a replay (A8) repairs. A short write with no interrupt (an injected `os.write` that returns fewer bytes than B, then `ENOSPC`) exits 2 with A5's `cannot read or write the rules file; nothing was changed` reason. It leaves F == `before` and records nothing, subject to the take-back rule above.

    **The short-write window (plan review 2026-12-17).** A kill the process cannot handle (`SIGKILL`, power loss) that lands after a short write and before its take-back can leave a **prefix** of B at the end of F. Nothing an append-only writer does can remove that prefix before #38. This is the third window that stays open, and the threat-model entry and ch.5 name it with the other two. Its damage is bounded by a property of B's bytes, which a test checks. For **every** k from 0 to len(B), `before + B[:k]` either fails `rules.load`, or loads with every rule whose id is one of B's equal, in every field, to the rule this accept would write. So no prefix that loads carries a rule missing a field it was meant to have. In particular, no such rule falls back to `auto`'s default of `true` (`rules.py:385`) when its line says `auto = false`, and a replay can record the rule (A8). The test enumerates every k for a one-rule B with `auto = false` and for the three-rule B of A1b. Do chooses the key order that gives this property. For example, B can write `created-by = "mined"` before the fields a mined rule requires (`rules.py:375`), and end each rule with one of them. A prefix that does not load is the window. The user repairs it by deleting the incomplete rule at the end of the file, and ch.5 says so.

    **(iii) Staging fails at or before COMMIT, after the write.** Inject a `sqlite3.Error` on the record insert, and separately on `COMMIT` itself. `Store.transaction` runs `COMMIT` outside its `try` (`staging.py:500`), so nothing there rolls back a failed COMMIT. `rules accept` must end the transaction itself, so that the record is never committed. Either case exits 2, and the store holds no record afterwards (the test reopens it to check). F == `before` or F == `before + B`, and B is taken back only under the take-back rule above.

    **What the user is told** (on a failing exit only; an exit 0 prints nothing here). Each reason below is asserted verbatim, and the test checks F to see which one applies:
      - The rules file changed (A6(b)–(d), A7(i)/(ii), take-back) and F holds B at exit: `the rules file changed while the rule was being added; the rule may have been left at the end of the rules file and nothing was recorded: run the same command again to record it`.
      - The rules file changed and F does not hold B: `the rules file changed while the rule was being added; nothing was changed or recorded: run the same command again`.
      - Staging failed after the write ((iii)) and F holds B: `the staging store failed; the rule may have been left at the end of the rules file and nothing was recorded: run the same command again to record it`.
      - Staging failed after the write and F does not hold B: `the staging store failed; nothing was changed or recorded: run the same command again`.
      - A `StoreError` before the write (A6(a), a store that is not private, an unknown version) passes on `StoreError`'s fixed text, as `decide` does. A `sqlite3.Error` before the write gives `the staging store failed; nothing was recorded` (`cli.py:494-495`).
  - **A8 Crash recovery and replay.** Simulate a kill between the append and COMMIT, using a subprocess that calls `os._exit` at that point. F then holds `mined-<id>` with no acceptance record. Re-running the **same** candidate file exits 0, appends nothing, and records the acceptance. The rule as `rules.load` reads it equals the rule this accept would write, in every field: id, source, sign, match, target, `auto`, `created-by`, `mined_cutoff`, `held_out`. It is compared that way, not by raw bytes, because other rules may follow it in the file. Covered for a tier-1 (creditor-ID) rule and a tier-4 (pattern) rule. A rule with that id that differs in any field is refused (A3).

    **Replay is decided per `a` line** (plan review 2026-12-17). There are four cases:
      - the rule id already has an acceptance record: the whole file is refused (exit 5, below);
      - F holds a rule with that id that differs in any field: the whole file is refused (A3);
      - F holds a rule with that id that is equal in every field, and there is no record: nothing is appended for that line, and its record is written;
      - F holds no rule with that id: the rule goes into B.

    One run appends one B, made of the absent rules in line order, and commits all the records at once. Partial-presence test: kill a three-`a`-line accept (A1b) between the append and COMMIT, then delete one of the three rules from F by hand. Re-running the same candidate file exits 0. It appends exactly the deleted rule, records all three, and leaves the other two rules where they were.

    **A re-run after a successful accept** (decided with the human 2026-12-17) refuses the whole file with exit 5, the line number, and a reason saying the rule is already accepted. Nothing is appended or recorded, and both files stay byte-identical; a test asserts this. #243's B3 builds on this refusal. Re-accepting an existing rule belongs to #243.
  - **A9 Staging schema and first use.**
    - On a v2 store (the base schema, seeded with `sqlite3`), these are regression guards, green on both legs:
      - `decide` and `decide --check` behave as on the base and leave it at v2;
      - `review-file` and `propose` upgrade it through `open_store`;
      - `trial mine` reads it as holding no rejection, writes nothing and does not upgrade it.
    - **`trial mine`'s staging read fails** (decided with the human 2026-12-17). When `open_current` raises `StoreError` (a store that is not private, or an unknown version, `staging.py:393-430`), `trial mine` refuses through `trial._fail` (`trial.py:969-975`, exit 2). Its stderr is `StoreError`'s fixed text, and it writes no candidate file. A `sqlite3.Error` while reading rejections gives `the staging store failed; nothing was written`. It does not carry on without suppression, because that would offer rejected candidates again without saying so. Rows: a group-readable store and a v9 store. Each asserts exit 2, the reason, and that `--out` was not created. Both go red on the reverted tree, where `trial mine` never opens staging and exits 0.
    - On a v2 store, these rows go red on the reverted tree because each asserts an exit code or reason argparse cannot produce:
      - `rules accept --check` exits 0 and leaves the store byte-identical and at v2;
      - an A3 refusal exits 5 and leaves it at v2;
      - an A5/A6 refusal gives its fixed reason and leaves it at v2;
      - an accept upgrades it to v3 in the same commit as the record.
    - **First use** (decided with the human 2026-12-17). With no store, or an empty or v1 one, `rules accept` reads it as holding no record. A3/A5 refusals and `--check` create nothing: no directory, no file. An accept that records creates the store privately, as `open_store` does (directory `0700`, file `0600`), and makes the v3 schema in the same commit as the record. A refusal after the store was opened (A6) may leave a new empty store (version 0, no tables), which `open_current` reads as no store. The test covers a missing store with an accept, with `--check`, and with an A3 refusal.
- Repo + branch target: Ralphovi/autobook @ main. Built on the wave's folded integration base, `$PDCA_VERIFY_BASE` = `pdca-integration/main-rd25cefd884af` @ `769566e`, which folds #195 (`2ec2ca9`) and #245 (`769566e`). Plain `main` has neither `handback.py` nor `trial mine`.
- Scope (one logical fix) / out of scope: 
  - **The command.** `autobook rules accept --from FILE --coa FILE [--rules FILE] [--check]`. `--rules` defaults to `rules.default_path()`. There is no `--config`, and staging is `staging.default_path()`.
  - **Reading the candidate file.** As `decide` does, through #195's `handback.check` and then `handback.read`; a bad file exits 5. It is parsed with #245's `rule_candidates.parse`, never by re-implementing the format.
  - **Writing.** The rules file is only appended to: it is never re-serialised, renamed or replaced. The append happens inside one `Store.transaction` and must satisfy A6–A8.
  - **Staging v3.** An additive staging v3 holds acceptance records (rule id, candidate id, held-out numbers, bars, `mined_cutoff`, acceptance sequence and time) and rejection records (candidate id, coverage, correct count).
  - **The two open-path changes A9 needs.**
    - (1) `open_current`'s version test (`staging.py:423`) accepts v2 and v3 and returns either as it is, upgrading nothing. That path is shared with `decide` (`cli.py:513`).
    - (2) `rules accept` opens the store without changing its schema, creating the file only when it will record. The step from missing, empty, v1 or v2 to v3 runs **inside** its one transaction, not in `_check_schema`'s own `BEGIN IMMEDIATE … COMMIT` (`staging.py:450-458`). `_check_schema` upgrades v2 to v3 for `open_store`'s callers.
  - **`trial mine`.** Suppression by rejection record; it reads staging only, as `open_current` does, and refuses when that read fails (A9). Its module docstring (`trial.py:20`, "never opens staging") is updated to match.
  - **Documentation, reviewed but not gated:**
    - The AGENTS.md writer-rule amendment naming `rules accept` (`AGENTS.md:207-212`).
    - The 0005 §4.2 row split. Today `docs/design/proposals/draft/0005-beancount-ledger.md:257` is one row, `rules cluster` · `test RULE` · `accept RULE`, marked "read". `rules cluster` · `test RULE` stays there, marked "read". A new row, `autobook rules accept --from FILE`, says it "writes staging and appends to the user rules file".
    - ch.5: the `rules accept` section, the "not built" sentence at `05-building-block-view.md:1550-1551`, the `cli.py` row (`:30`), and the command table's second copy of the `rules cluster` · `test RULE` · `accept RULE` row (`:2079`, marked "read"), split the same way as 0005's.
    - `.oss-scanner/threat_model.md:365`: "`rules accept` is designed only" is replaced with what the command now does and the windows it leaves open.
    - The threat-model entry (`docs/design/architecture/14-threat-model.md`, beside `:76-78`): the only route by which a mined rule enters the rules file, and the windows of A6 and A7 (including the short-write window) that stay open before #38.
    - **ch.5 and ch.14 must state the same contract**: which saves are caught, the three windows that stay open (A6's, the take-back's in A7, and A7's short-write window), and that the rule may be left at the end of the file for a replay to record. Neither may say that a save is never cut or never lost without naming those windows (v2's `05:1694` overclaim).

  / **Out of scope:**
  - The candidate-file format, ids, check value and standalone scoring (#245; consumed as is).
  - Staleness: correction counting, the stale set, `not_auto` wiring, re-mining flags and re-accepting an existing rule (#243).
  - Exit code 4 and the writer lock (#38). Closing the windows A6 and A7 name is #38's.
  - Creating a missing rules file (refused, A5). Skipping already-accepted lines on a re-run (refused, A8).
  - Wiring the cascade into `propose` (#232). Any change to a threshold or algorithm in `mining.py`. LLM-drafted candidates (#45). `kind: trade` (#127). GTK (#12). Packs and export.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (154 of 609 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: AGENTS.md docs/design/architecture/14-threat-model.md src/
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

# Advisory review — NOT COMPLETED

The reviewer did not produce a verdict table (reviewer leaf failed: Command '['systemd-run', '--user', '--scope', '--quiet', '--collect', '--property', 'MemoryMax=16G', '--property', 'MemorySwapMax=0', '--property', 'ManagedOOMMemoryPressure=kill', '--', 'codex', 'exec', '--sandbox', 'workspace-write', '--skip-git-repo-check', '-c', 'model_reasoning_effort=high', '--json']' returned non-zero exit status 1.).

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip. See `check-review.error.log` in this bundle for the captured error.

- NEEDS-HUMAN — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.

### Advisory — adversary

# Adversarial review: issue 246 / rules-accept-writer (iteration 4)

I tried to refute the evidence, the writer and the verdict. I found one gap, which is small and the builder can fix. The fix holds against everything else I tried.

## Evidence (red→green)

- I could not re-run the suite here: there is no `sklearn` in this sandbox, and `rule_accept` imports `mining`. So I judged C4 from the frozen `gate-logs/C4-verify.log`. That is the sanctioned substitute (#403), so this is not a refutation.
  - The green leg ran 609 tests and all passed.
  - The red leg failed 154 of 609, with no collection errors.
  - I compared the test functions of `tests/test_rules_accept.py` with the red leg's FAILED list. Only four never fail on red: `test_decide_takes_a_version_2_store_as_it_is`, `test_review_file_upgrades_a_version_2_store`, `test_propose_upgrades_a_version_2_store` and `test_trial_mine_reads_an_earlier_store_and_writes_nothing_to_it`. Those are exactly the A9 regression guards the brief says are green on both legs. No other row passes on red by accident.
  - The A6(d) injector wraps the `os` functions the writer itself calls (`tests/test_rules_accept.py:1022-1081`). It arms when `os.write` returns on the rules file's inode, and disarms when the transaction body finishes, just before COMMIT. `_assert_content_read_last` (`:1095-1099`) stops the test from passing with nothing counted.
  - The SQLITE_FULL test produces a real SQLite `SQLITE_FULL` by capping `max_page_count` (`:1586-1605`). It also asserts that SQLite ended the transaction itself. Carry-forward item 1 is tested for real.

## The fix: attempted refutations that failed

- **Last call before COMMIT** (`src/autobook/pipeline/rule_accept.py:322-326`, `:478-494`). After the write come `_record`, then `os.stat` (`_is_named`), then one `os.pread` of `len(expected)+1` bytes, then COMMIT. No `os.*` call follows that read. v2's ordering (read, then identity check) is gone.
- **Take-back without the lock** (`:327-333`, `:363-390`).
  - When SQLite ends the transaction itself (`in_transaction` is false), the code skips the in-transaction cut.
  - `_settle` takes `BEGIN IMMEDIATE` again and cuts only when none of the appended rule IDs has a record.
  - If the lock cannot be taken (`StoreError` is suppressed), it cuts nothing.
  - I tried a second run that appends B2 in the gap. The cut is skipped because `len(found) != end` (`:603-604`).
  - I tried a second run that records a subset of our rules. The `isdisjoint` test at `:389` leaves the block.
  - I found no interleaving that leaves a record without its rule.
- **COMMIT failure that leaves the transaction open** (`:373-381`). The code takes the block back while the lock is still held, then rolls back. `_run` (`staging.py:547-552`) avoids `executescript`'s implicit COMMIT, so `store.upgrade()` inside the transaction does not end it early. I checked this because it would have broken A9(2) outright.
- **Interrupt before the write, with `_written` left None.** No write ran, so the `O_APPEND` offset is still 0. Then `len(found) != end`, and nothing is cut (`:510-513`, `:603-604`).
- **Take-back interrupted after its cut.** `_settle` runs the take-back again. `ftruncate` does not move the offset, so the second pass sees the shorter file and cuts nothing more.
- **Prefixes of B** (`:266-282`).
  - `created-by = "mined"` comes second, which makes `source` and `sign` required (`rules.py:391-393`).
  - `target` comes last, and `_destination` needs exactly one of `target` or `splits` (`rules.py:466-467`).
  - A prefix that cuts inside a string leaves it unterminated, and a cut in the middle of a UTF-8 character is a `RulesError` (`rules.py:331`).
  - So any prefix that loads holds only whole rules, each equal to the one this accept would write.
- **Escaping** (`:238-244`). DEL, U+2028 and U+202E are category Cc/Zl/Cf, and `_toml` writes them as `\UXXXXXXXX`. JSON quoting handles `"`, `\` and newline. I found no way to inject a table or a key.
- **Carry-forward 4.** `_refuse_accepted_as_is` runs before `_additions` (`:152-153`), so a rule that was accepted and then edited is refused as already accepted.
- **`trial mine` suppression** (`trial.py:1246-1254`). It compares a rejection with the same standalone `held_out_coverage`/`held_out_correct` that `render` writes into the file, so the comparison is like for like.

## Finding

- NEEDS-HUMAN [impl] — Window (3) is meant to cover only kills the process cannot handle, but in practice it is wider. `docs/design/architecture/14-threat-model.md:157` and `docs/design/architecture/05-building-block-view.md:1737` scope it to "a kill no handler sees (`SIGKILL`, power loss)". The brief's invariant 3 and A7 likewise exempt only a kill "the process cannot handle". But nothing under `src/` installs a signal handler (grep for `signal.`/`SIGTERM`/`SIGHUP` finds none). So `SIGTERM`, a driver's normal timeout stop, and `SIGHUP`, a closed terminal, also skip the take-back at `rule_accept.py:340-342`. Both can be caught; `SIGINT` already is. Concrete case:
  - An in-place save whose last line is `rule = []` lands between the pre-write `check(b"")` and the `os.write` (the A7(ii) race).
  - `SIGTERM` arrives during `_record` or the `os.fsync`.
  - The result is F = S + B, which does not load, and every later `rules.load` refuses the file.
  - The same race with Ctrl-C ends with F == S (`_cut`, `:613`).

  Fix one of two ways:
  - (a) while `_commit` runs, turn `SIGTERM` and `SIGHUP` into an exception, as `KeyboardInterrupt` already is, so the existing take-back runs; or
  - (b) name `SIGTERM` and `SIGHUP` in window (3) in ch.5, ch.14 and the `rule_accept` docstring (`:40-48`).

  The race is narrow and the damage is what window (3) already admits, so this is low severity. But the documented bound is wrong as built.

## Verdict

I attempted to refute the final-check ordering (A6(c)/(d)), the take-back under the lock including the real SQLITE_FULL and COMMIT-failure paths (A7(iii), T5), the interrupt and lost-count paths (`_cut`/`_shortest_cut`), the prefix property, the escaping, the replay and already-accepted ordering (A8), the store opening paths (A9) and whether the red leg is honest. I could not refute any of them. The only claim I find unwarranted is the `SIGKILL`/power-loss scope of window (3) above. Nothing in `check-gates.json` (C4-ci, C4-verify, C4-testenv-collect all pass; T4 deferred to publish) is contradicted by the frozen logs.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue 246 / rules-accept-writer

**Attacker-reachable inputs this diff touches:** the rule candidate file handed back to `rules accept`. Its tokens, patterns and creditor IDs come from counterparty memo and OFX text (threat model, *Where untrusted input enters*, items 1 and 5). Two accidental sources are also in play: editor saves, Ctrl-C and kills against the user's rules file, and the staging store's state (*Who or what causes harm*: Accident, the ledger's other writers). No ledger file, model backend or paperless path is touched.

## Findings

None at any severity on the threat model's scale.

## What was checked, and why it holds

- **Memo text forging or widening a rule (the hostile-counterparty path).** Every counterparty-derived value goes into the rules file through `_toml` (`src/autobook/pipeline/rule_accept.py:238-244`). That function uses JSON quoting and then writes every Cc/Cf/Cs/Zl/Zp character as a `\UXXXXXXXX` escape. I copied the function and round-tripped it through `tomllib` (synthetic strings only). The strings were a quote–newline–`[[rule]]` breakout, a backslash–quote pair, NUL, DEL, U+0085, U+2028, U+202E, a BOM, an astral character and a literal `\U0000005B`. Each one decoded back to exactly the input, gave exactly one `[[rule]]` and added no key.
  - Two structural guards back this up. `_additions` (`rule_accept.py:211-217`) requires each rule's text to load as exactly one rule (`(rule,) = ...`), or it refuses the file with exit 5. The whole append is loaded together with the current file before any write (`:231-234`).
  - The test at `tests/test_rules_accept.py:516-543` sends hostile memos end to end. The normaliser turns newline and U+2028 into spaces, but `"`, DEL and U+202E reach `_toml`, so the escape path is exercised and not just the friendly path.
- **A rule entering without the user's `a`.**
  - `rules accept` takes the file through `handback.check`/`read` and #245's parser (`src/autobook/cli.py:562-582`). It then recomputes each line's ID from its tier, source, sign, key and *mined* target, and refuses a mismatch (`rule_accept.py:171-173`, `:182-194`).
  - Only `status == "a"` lines become rules (`:144`).
  - `auto` is true only for an unedited target that meets both bars. The comparison is exact: `Fraction` of the bar string against integer counts (`:259-264`).
  - An edited target must be an open account of `--coa` and must not be the source (`:174-179`).
  - Classification precedence and the ambiguity flag are untouched.
- **Personal data on stderr or in staging.**
  - Every refusal is one of the fixed `RulesFileError` constants, a `line N: <fixed reason>` text, `StoreError`'s fixed text, or `handback`'s reason. `RulesError` and `ContractError` text is masked (`cli.py:584-596`, `rule_accept.py:216`, `:234`, `:426`).
  - Every `rules accept` call in the test harness asserts that stderr holds no token, creditor ID, account or rule ID (`tests/test_rules_accept.py:339`, `SECRETS` at `:51-64`).
  - The v3 tables hold only the hashed candidate ID, the rule ID, counts, bars, the cutoff and timestamps (`src/autobook/staging.py:207-225`), never a memo or a token.
  - `trial mine` reads only rejections, through `open_current`. That creates nothing and refuses a store that is not private (`src/autobook/pipeline/trial.py:1194-1201`).
- **Rules-file integrity under saves and crashes (the accidental causes).**
  - The writer only appends: one `O_APPEND` write on the single descriptor the file was read through. Privacy is checked with `fstat` on that descriptor (`rule_accept.py:438-456`, `:548-562`).
  - Before COMMIT it checks the path first and then reads the content with one `pread` of len+1 (`:478-494`).
  - The take-back cuts only under the staging lock, and only bytes that `_cut` attributes to this write (`:496-518`, `:589-627`).
  - The windows left open (a save after the final check, a save between the take-back's read and its cut, and an uncatchable kill after the write) are the ones the brief allows and the human decided. They are named in `.oss-scanner/threat_model.md`, ch.14 §14.4 and AGENTS.md. That is not a new gap. I checked by hand that `_shortest_cut` cannot cut back into a save that loads: it returns None whenever the file as found loads.
- **Staging open paths.**
  - `open_current` now accepts v2 and v3 and upgrades neither, which keeps `decide`'s refusal byte-identity (`staging.py:476-480`).
  - `open_as_is` and `_connect` keep the 0700 directory and 0600 file creation and the privacy check (`staging.py:406-441`).
  - The upgrade runs inside the caller's `BEGIN IMMEDIATE` (`staging.py:532-544`, `rule_accept.py:317-319`).
- **Rubric classes.** No float on a monetary path (none is touched). No `beancount` import outside the ledger package. No subprocess. No new dependency. The AGENTS.md writer-rule amendment adding `rules accept` as a pre-#38 scoped exception was decided with the human (2026-12-10), so it is settled.

Gate evidence: C4-ci passed. C4-verify was red without the fix (154 of 609 tests failed) and green with it. T2 passed: the threat model was updated.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] leaf produced no usable verdict (needs a human) — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.
- [ ] Window (3) is meant to cover only kills the process cannot handle, but in practice it is wider. `docs/design/architecture/14-threat-model.md:157` and `docs/design/architecture/05-building-block-view.md:1737` scope it to "a kill no handler sees (`SIGKILL`, power loss)". The brief's invariant 3 and A7 likewise exempt only a kill "the process cannot handle". But nothing under `src/` installs a signal handler (grep for `signal.`/`SIGTERM`/`SIGHUP` finds none). So `SIGTERM`, a driver's normal timeout stop, and `SIGHUP`, a closed terminal, also skip the take-back at `rule_accept.py:340-342`. Both can be caught; `SIGINT` already is. Concrete case:
- [ ] **No criterion covers more than one `a` line, although that is normal use.** A1 says "Mark one line `a`", and A4 has one `a` and one `x`. An implementation that appends only the first accepted line, or mishandles the rest, passes every row. A8 is also undefined for a mixed state, where F already holds some of the accepted `mined-*` rules but not others (partial write, or the user deleted one). "Appends nothing" is wrong there, and so is refusing. Add a test with two or more `a` lines: one block B, one commit, all records or none. State the replay rule per rule and test the partial-presence case.
- [ ] **`--check` may write the rules file and still pass.** The only assertions are "exits 0 and leaves the store byte-identical and at v2" (A9) and "`--check` create[s] nothing" on a missing store. No row asserts that the rules file is byte-identical under `--check`. The brief also never says which refusals `--check` performs: A3, A5, "would not load with B added", or an already-accepted line. Require that `--check` returns the same exit code and reason as the real run and leaves both files byte-identical, and test that.
- [ ] **A kill during a partial write is neither covered nor named, and it can leave a rule with `auto = true`.** The Defect says "No ... Ctrl-C or kill" leaves an unrepairable state, and invariant 3 says an unloadable file is never one. A7 covers only "short write followed by an interrupt", and A8 kills after the append. After a short write (for example on a full disk), a kill leaves a prefix of B that no handler can remove. That prefix may not load. If it is cut before the `auto = false` line it may load, and `rules.py:385` defaults `auto` to `True`, so A4's guarantee is lost. Name this as an open window in A7, ch.5 and ch.14, or require an ordering of keys in B such that no loadable prefix raises `auto`, and test every truncation point of B.
- [ ] **A6(d) can be vacuous or unsatisfiable, depending on how Do reads the file.**
- [ ] **A staging failure at COMMIT has no correct message.** `Store.transaction` runs `COMMIT` outside its `try` (`staging.py:500`), so a busy or full store raises `sqlite3.Error` after the append, with no rollback in that method. A concurrent reader such as `trial mine`, which this brief makes read staging, can cause a busy COMMIT. A7 says that "whenever F holds B at exit" stderr is exactly "the rules file changed while the rule was being added; ...", which is false here because nothing changed the file. As written it also covers a successful exit 0, where F holds B too. No row tests a COMMIT failure, and no reason string or exit code is given for one. Add the case with its own fixed reason, and limit the "What the user is told" sentence to failure exits.
- [ ] **A6's reasons contradict each other.** The A6 lead says each case exits 2 "with a fixed reason from A7 (asserted verbatim)". A6(a) says its reason is `StoreError`'s text, which is "the staging store is in use by another run" (`staging.py:494`) and is not in A7. Fix the lead sentence, and quote (a)'s string in the brief.
- [ ] **A symlinked rules file is not specified.** This is a common dotfiles setup. `rules.load` and `trial mine` follow a symlink (`rules.py:282`, no `O_NOFOLLOW`). A5 refuses what is "not a private regular file of the user", and A6 speaks of what "the file the rules path names holds". Do could refuse the link (an `lstat` check) or follow it (`stat`), and both would fit the text. Decide which, and add a row. If links are followed, A6(c) also needs a case where the link is retargeted.
- [ ] **`trial mine`'s new staging read has no failure behaviour.** `open_current` raises `StoreError` for a store that is not private or has an unknown version (`staging.py:399-400`, `:428-430`). `trial.py` has no `StoreError` or `sqlite3` handler anywhere (grep: no match; its handlers start at `:1303`). Say whether `trial mine` refuses with a fixed reason or carries on without suppression, and add a row. Otherwise a traceback passes A2 and A9.
- [ ] **A3's "an id that no check value vouches for" cannot be told apart from "an edited ... id".** `_check` already covers the ID (`rule_candidates.py:258-262`, `:377-383`). A line with a hand-recomputed check and an arbitrary ID parses, and `parse` never compares the ID with `candidate_id(...)`. Either drop the bullet as a duplicate of the parser refusal, or state that `rules accept` recomputes the ID from tier, source, sign, match and mined target, and give the fixture and reason string.
- [ ] **The documentation scope misses places that will be stale after this change.**
- [ ] size backstop — this slice is behaving oversized: patch is 195 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): The implementation is strong; the A7 take-back contract is not. Fix the brief, then rebuild. A manual re-run of the Codex advisory reviewer (the driver's reviewer leaf failed) found a reproduced T3 FAIL, plus C5/T5 [impl]. When a short multi-rule write is followed by an in-place, same-length editor save that keeps the written rule (and edits a comment earlier in the file), the take-back still cuts it (rule_accept.py:611-613 `_cut`: it checks only `found.endswith(added[:written])` and the file length). The file went from 265 to 23 bytes, zero records were committed, and the user was told "nothing was changed". This breaks A7's "a take-back never cuts a save before its last read (F == S)". The test misses it because its fixture adds a fixed 1,000 bytes (tests/test_rules_accept.py:1643-1660). Root cause is in the brief. Carry-forward item 2 (take back a short write behind an in-place save made BEFORE the write) and A7's F == S rule (never cut a save made AFTER the write that keeps our bytes) can be byte-identical cases. Plan must decide which side wins when the bytes are ambiguous. Suggested: cut only when the file is exactly before + what we wrote; otherwise leave it, and name the case as a window in A7, ch.5 and ch.14. Add a test with a save exactly as long as the bytes written that keeps a complete rule from a short write. Also settle in the re-plan: - SIGTERM/SIGHUP: nothing under src/ installs a handler, so these skip the take-back at rule_accept.py:340-342, yet ch.5:1737 and ch.14:157 scope window (3) to SIGKILL/power loss only. Either catch them while _commit runs (preferred, as Ctrl-C already is) or name them in ch.5, ch.14 and the rule_accept docstring. - The kill after a full append behind a save ending in `rule = []` (whole file unloadable until the user deletes the tail) is named in ch.5/ch.14 but not in A7. Put it in A7 and confirm "delete the tail by hand, then replay" is acceptable before #38. - For Do (low severity): the first already-accepted check reads staging before taking the lock (rule_accept.py:152 vs :317). Read it, or at least decide on it, under the transaction. Plan-review items 3–11 are already in brief v3; keep them. The size backstop is not relevant: production code is about 55 KB, so no split.
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 10 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
