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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (134 of 589 failed), green with it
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

Review of issue #246, which adds `autobook rules accept` to append human-approved mined rules and remember rejected candidates.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief gives concrete outcomes for whole-batch acceptance, read-only checking, and replay, including when a symlink points to the user's rules file (`docs/design/architecture/05-building-block-view.md:1657`, `docs/design/architecture/05-building-block-view.md:1687`, `docs/design/architecture/05-building-block-view.md:1716`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, the A1 round trip failed because acceptance was unavailable. Isolated A9 probes also showed that mining exited 0 and wrote a candidate file for both a group-readable store and an unknown schema version (`tests/test_rules_accept.py:455`, `tests/test_rules_accept.py:1956`). |
| C3 Change | PASS | The changed command stays within the approved rules-file and staging write scope, with `propose` and the ledger outside the new rule flow (`AGENTS.md:206`, `src/autobook/cli.py:852`). |
| C4 Verification (red→green) | PASS | The supplied bundle independently reproduced 134 failures and 455 passes with production changes stashed, then 589 passes after restoration. The broader runtime cases below were outside that bundle (`gate-logs/C4-verify.log:20`, `gate-logs/C4-verify.log:6006`). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether to document a wider pre-#38 crash window or revise the write design. An in-place save ending in `rule = []` followed by a full append and uncatchable exit leaves an unloadable rules file that replay refuses, while the declared crash exception covers short writes (`src/autobook/pipeline/rule_accept.py:308`, `src/autobook/pipeline/rule_accept.py:444`, `docs/design/architecture/14-threat-model.md:156`). |
| T1 Structure | PASS | Acceptance uses the existing private hand-back and candidate parser, so the existing file checks govern the new writer entry point. The rules loader also checks both on-disk files and proposed bytes through the same parser (`src/autobook/cli.py:562`, `src/autobook/pipeline/rules.py:265`). |
| T2 Shape | PASS | The affected writer and rules paths have matching threat-model coverage, and the synthetic memo-escaping case passes through the saved candidate, TOML loader, and rule matcher (`docs/design/architecture/14-threat-model.md:79`, `tests/test_rules_accept.py:510`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | FAIL | A catchable Ctrl-C after a short write behind an in-place save left 126 appended bytes and an unloadable rules file. Retrying exited 2, outside A7's stated short-write exception for uncatchable exits (`src/autobook/pipeline/rule_accept.py:484`, `src/autobook/pipeline/rule_accept.py:532`). |
| T4 Contribution | N/A | The contribution gate deferred because the PR description and commit message are drafted after Check. The substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Fix cleanup after an insert ends the SQLite transaction. A real `SQLITE_FULL` let a second run commit the acceptance, then the original run removed its rule. The A9 refusal tests also need direct bad-store setup to reach the intended failure on the red leg (`src/autobook/pipeline/rule_accept.py:313`, `src/autobook/pipeline/rule_accept.py:353`, `tests/test_rules_accept.py:1961`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the saved-file approval flow and its recovery instructions fit the intended editor and symlinked rules setup. The synthetic CLI run followed the symlink, preserved it, and recorded the rule, and a repeat of a successful acceptance refused cleanly (`tests/test_rules_accept.py:602`, `tests/test_rules_accept.py:1844`, `docs/design/architecture/05-building-block-view.md:1716`). |

## Evidence

- The target's synthetic base identifies folded commit `769566e`. I stashed the production changes only, kept the tests in place, restored the changes, and checked that the supplied patch still matched the restored tree.
- The local `nox -s gate` run passed format, lint, types, licences, spelling, and docs. Its test session passed 2,648 tests. All 100 remaining cases were in the unchanged Paperless suite and hit `PermissionError` creating network sockets. The frozen host gate exercised those cases and reports 2,748 passes. The local Docker socket was also inaccessible. Collection with the runner's dependency set yielded 2,760 tests, matching the successful frozen container collection. Gitleaks found no leaks in the patch. (`review-ci.log:135`, `review-ci.log:3805`, `gate-logs/C4-ci.log:110`, `review-collect.log:2764`, `gate-logs/C4-testenv-collect.log:41`)
- The SQLite probe exhausted the page limit during the acceptance insert and confirmed the transaction had already ended before the second invocation. The second invocation exited 0, the original exited 2, and the final store held one acceptance whose rule was absent. The two editor probes saved a valid `rule = []` file immediately before the write. Ctrl-C returned 130 after half the block, and `os._exit` bypassed cleanup after the full 253-byte block. Both follow-up runs refused the stored rules file as invalid. (`review-probes.log:41`, `review-probes.log:76`, `review-probes.log:101`)
- The bundled A9 bad-store cases failed on the red leg at the setup call to `rules accept`. Seeding each store directly made the intended branch observable. Both bad stores produced candidate files before the fix and fixed refusals with no output file after it. (`review-red.log:5717`, `review-a9-red.log:30`, `review-a9-red.log:58`, `review-a9-green.log:2`)
- I checked prior art by the changed production file paths in merged and closed-unmerged GitHub searches. The changed-file lists confirm the rules and pattern precedents, CLI and schema precedents, and the folded hand-back and mining work. The closed-unmerged searches returned no matches. [Schema #167](https://github.com/Ralphovi/autobook/pull/167), [pattern #200](https://github.com/Ralphovi/autobook/pull/200), [rules #202](https://github.com/Ralphovi/autobook/pull/202), [decide #225](https://github.com/Ralphovi/autobook/pull/225), [hand-back #241](https://github.com/Ralphovi/autobook/pull/241), [mining #248](https://github.com/Ralphovi/autobook/pull/248).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 246 / rules-accept-writer

**Evidence re-run.** I ran `tests/test_rules_accept.py`, `tests/test_staging.py` and `tests/test_rule_candidates.py` against `$PDCA_TARGET/src` with the PDCA instance venv. All 280 passed. The red leg comes from `gate-logs/C4-verify.log`: 134 of 589 tests fail on the reverted tree. They fail on exit codes, reasons and records, not on collection errors. The tests drive the production path through `cli.main([...])`, not a copy of it. The A6(d) injector wraps `os` as `rule_accept` sees it, and `_assert_content_read_last` blocks a vacuous pass (`tests/test_rules_accept.py:1069-1073`).

**Two findings.** I ran a probe test for each one in my sandbox (`probe/test_probe.py`), using the repo's own `World` harness.

- NEEDS-HUMAN [impl] — In one case the exit-2 message says "nothing was changed" while the rule is still live in the rules file. The cause is `src/autobook/pipeline/rule_accept.py:495-498`: `left` is true only when `end == len(found)`. Any change in the file's length after the write therefore makes `_told` (`:377-378`) choose `CHANGED`, even when F still ends with B.
  - **Failing case:** after `os.write`, an editor that has reloaded the file saves it in place, with B still at the end and an earlier hand-written line made shorter. The final check correctly raises `_ChangedError`. `_cut` correctly leaves the file alone (`:535-536`).
  - **Result:** exit 2 with `the rules file changed while the rule was being added; nothing was changed or recorded: run the same command again`. In the probe, `F.endswith(B)` is True and `recorded == []`.
  - **Why it matters:** the brief (A7, "What the user is told") requires `CHANGED_LEFT` whenever "F holds B at exit". The new ch.14 row also claims "the exit-2 message says when the rule may have been left". Meanwhile the rule is loaded by `rules.load` and classifies rows, but it has no acceptance record. A user who believes the message may never re-run, so the record and provenance stay missing.
  - **Suggested fix:** decide `left` from whether the path is still the same file and F ends with `added[:written]`, whatever the file's length. Add this "save after the write that keeps B" row to the A6(d)/A7 tests. Their current fixtures all assert `b"mined-" not in saved` (`tests/test_rules_accept.py:1199`), so they never cover a save that keeps B.
- NEEDS-HUMAN [impl] — A re-run after a successful accept gives the wrong reason when the user has since edited the accepted rule.
  - **Cause:** `_additions` (`src/autobook/pipeline/rule_accept.py:206-213`) runs before `_refuse_accepted` (`:304`, and `:141` for `--check`). So the "differs" refusal wins over the "already accepted" one.
  - **Failing case:** accept ZETA, change its `auto = false` to `auto = true` by hand in `rules.toml`, then run the same candidate file again. The result is exit 5 with `candidate file line 9: the rules file holds another rule with this candidate's ID`, not `the rule is already accepted`.
  - **Why it matters:** brief A8 says "A re-run after a successful accept refuses the whole file with exit 5, the line number, and a reason saying the rule is already accepted", and puts the acceptance-record case first in its four-case list. #243 is meant to build on that refusal. Hand edits to accepted rules are expected (A4: "Nothing in Autobook ever raises a written `auto = false`" implies the user may). Exit code and parity with `--check` are right; only the reason is wrong.
  - **Suggested fix:** check the acceptance records for the accepted lines before deciding "differs". The existing test (`tests/test_rules_accept.py:1844-1854`) only covers the rule being unchanged or removed, never edited.

**Attempts that did not refute the fix:**
- **Final-check order.** `_is_named` → `os.stat`, then a single `os.pread(len+1)`, last before COMMIT (`rule_accept.py:463-471`). v2's content-then-identity gap is closed.
- **Take-back after a save before the write** (`_cut`, `:540-545`). Where S+B does not load, the cut lands at `end - written`, so F == S. Where it loads, B is left and the message is `CHANGED_LEFT`.
- **A save that shortens or lengthens the file around the write.** `len(found) != end` leaves the file alone, so no save is cut.
- **Saves by rename and a retargeted symlink between check, write and final check.** The write goes to the orphaned inode, `samestat` fails, F == S, and the message is `CHANGED`. This is correct.
- **COMMIT failure that leaves the transaction open.** `_settle` takes B back, then calls `rollback` (`:355-363`).
- **COMMIT failure where SQLite auto-rolls back, or a store that is busy on re-lock.** The error is suppressed, B stays, and the message is `STAGING_LEFT`. A re-run repairs it.
- **Interrupt before `os.write`, or before `_written` is assigned.** `lseek(SEEK_CUR)`/`_cut` correctly finds nothing of ours, or a short prefix.
- **Short-write prefix property.** B always starts with `\n`. The key order is id → created-by → … → target, and every prefix with an open quote or inline table fails to load. The test enumerates every k (`tests/test_rules_accept.py:1594`).
- **`auto` bar arithmetic.** `Fraction(str)` is exact, so there is no float issue at a bar that is met exactly.
- **TOML escaping.** JSON escapes are a subset of TOML's, and DEL, U+2028 and U+202E become `\U` escapes.
- **Store parity between `--check` and the real run** (not private, unknown version, x-only file): both raise the same `StoreError`.
- **Rejections.** `INSERT OR REPLACE` means an old `x` file run again does not hit an IntegrityError.
- **Changed existing tests.** Weakening `tests/test_rule_candidates.py:831-839` (dropping the `open_current`/`sqlite3.connect` guards) is justified by the scope change (A9). The new A9 rows cover the "writes nothing" property instead.

**Verdict:** the core ordering and the "no record without its rule" invariant held under every interleaving I tried. Both findings are about what the user is told, not about data, and the builder can fix both by iterating.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue 246 / rules-accept-writer

**Attacker-reachable inputs this diff touches:** one. The match key (`line.key`: a merchant token taken from a counterparty memo, or a creditor ID) reaches the rules file through the candidate file. It is threat-model entry 1 ("…the rule candidate file (through a corpus export)"), and per entry 5 the hand-back's structure has to come from the parser. Everything else the command reads is outside that list. The candidate file's status, target and number edits are the user's trusted intent. The rules file is the user's own config in `$XDG_CONFIG_HOME`. Staging is private. The coa contract comes from the user's ledger. Nothing in the diff touches the ledger, the model adapter, paperless or a network path.

## Findings

No findings on the threat model's scale. Here is what I checked and why each one holds:

- **Memo text cannot forge or shift a rule (`src/autobook/pipeline/rule_accept.py:226-232`, `:235-270`, `:199-213`).** The key is written through `_toml`: JSON quoting, plus `\UXXXXXXXX` for anything in Cc/Cf/Cs/Zl/Zp.
  - I ran a 20,000-case random round-trip through `tomllib`. The pool held ASCII 0x00–0x7F, DEL, NEL, U+2028/2029, U+202E, U+FEFF, U+200B, noncharacters, private-use characters and astral characters. Every string came back unchanged, and none produced a raw newline in the TOML line.
  - Escaping is also not the only guard. Each rule's text is parsed alone and has to give exactly one rule (`(rule,) = rules.loads(...)`, `:201`). The whole of `before + added` must then load (`:219-222`).
  - The test `test_a_hostile_memo_adds_one_table_and_matches_only_itself` (`tests/test_rules_accept.py:510-537`) runs the B5 memo end to end: a quote, a newline with `[[rule]]`, U+2028, U+202E and DEL. It asserts that one table is added, that `match.pattern == literal_pattern(token)`, that no rule `x` exists, and that no unshowable character reaches the file raw. So the hostile path is covered, not just the friendly one.
- **Nothing personal on stderr (`src/autobook/cli.py:562-593`; `rule_accept.py:79-106`, `:374-383`).**
  - Every refusal is either a fixed constant or a `CandidateFileError` with a line number.
  - `RulesError` and `ContractError` text is masked. `StoreError` text holds no value. `sqlite3.Error` is masked.
  - The test harness checks the stderr of every `accept` call against `SECRETS`: tokens, the creditor ID, account roots and the hand-written rule id (`tests/test_rules_accept.py:50-58`, `:338`).
- **Staging privacy.** `rule_acceptances` and `rule_rejections` hold only IDs, integer counts, the bar string, the cutoff and timestamps (`src/autobook/staging.py` `_SCHEMA_3`), with no memo or account. The store is still created through `_connect`'s `0700`/`0600` path with the privacy check. `trial mine` reads it through `open_current` (no create, `mode=rw` URI). A store it cannot read refuses the run with a fixed reason instead of silently offering rejected candidates again (`src/autobook/pipeline/trial.py:1194-1202`, `:1336-1341`).
- **Abstention (`rule_accept.py:247-252`).** `auto` is true only when:
  - the target is the mined one,
  - coverage ≥ `min_held_out`,
  - `correct ≥ Fraction(min_precision) × coverage`.

  `min_precision` is the decimal string as written (`rule_candidates.py:115-156`), so `Fraction` is exact and no float rounding takes part. An edited target always gets `auto = false`. The key order (`created-by = "mined"` second, `target` last) means a cut-short write cannot load as a rule whose `auto` fell back to `true`. The `Rule` dataclass compares every field, including `auto`, `priority`, `held_out` and `mined_cutoff` (`rules.py:218-234`). So the replay check (`rule_accept.py:206-213`) cannot record an acceptance over a hand-written rule with the same id and `auto = true`. Adding `RulePattern.__eq__` (`rule_pattern.py:177-184`) compares pattern and flags, which is correct for that.
- **Targets (`rule_accept.py:146-167`).** Every `a` line's target, and every edited one, must be in `--coa`, open today, and not the source account. The candidate ID is recomputed from tier, source, sign, key and mined target. Recomputing defends against a mismatched ID, not against an attacker, since anyone can recompute it. That is acceptable because only the trusted user edits the file.
- **Ledger and boundary.** Nothing in the diff imports `beancount`, parses ledger text, starts a program or writes any ledger file. The writer-rule exception for `rules accept` is recorded in AGENTS.md as the brief decided it.
- **Rules-file writes.** The append-only `O_APPEND` writes, the take-back rules and the symlink-following were decided with the human (A1c, A6, A7), and the remaining windows are named in ch.14 and the threat model. Since the rules file is trusted user config rather than an attacker-reachable input, these are correctness or fitness questions for the reviewer and adversary, not security findings. I did not re-raise them.

One residual observation, which is **not a finding** because I have no concrete input that triggers it. `_rules_accept` (`src/autobook/cli.py:562-593`) does not mask `TypeError`/`ValueError`/`KeyError` the way `_decide_handed` does (`cli.py:496-500`). An unexpected exception from parsing or rule building would surface as a traceback rather than a fixed reason. I could not build a candidate line that raises one after `rule_candidates.parse` accepts it, so I am not rating it.

No NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Decide whether to document a wider pre-#38 crash window or revise the write design. An in-place save ending in `rule = []` followed by a full append and uncatchable exit leaves an unloadable rules file that replay refuses, while the declared crash exception covers short writes (`src/autobook/pipeline/rule_accept.py:308`, `src/autobook/pipeline/rule_accept.py:444`, `docs/design/architecture/14-threat-model.md:156`).
- [ ] T5 Judgment — Fix cleanup after an insert ends the SQLite transaction. A real `SQLITE_FULL` let a second run commit the acceptance, then the original run removed its rule. The A9 refusal tests also need direct bad-store setup to reach the intended failure on the red leg (`src/autobook/pipeline/rule_accept.py:313`, `src/autobook/pipeline/rule_accept.py:353`, `tests/test_rules_accept.py:1961`).
- [ ] Validation — fitness-to-purpose — Confirm that the saved-file approval flow and its recovery instructions fit the intended editor and symlinked rules setup. The synthetic CLI run followed the symlink, preserved it, and recorded the rule, and a repeat of a successful acceptance refused cleanly (`tests/test_rules_accept.py:602`, `tests/test_rules_accept.py:1844`, `docs/design/architecture/05-building-block-view.md:1716`).
- [ ] In one case the exit-2 message says "nothing was changed" while the rule is still live in the rules file. The cause is `src/autobook/pipeline/rule_accept.py:495-498`: `left` is true only when `end == len(found)`. Any change in the file's length after the write therefore makes `_told` (`:377-378`) choose `CHANGED`, even when F still ends with B.
- [ ] A re-run after a successful accept gives the wrong reason when the user has since edited the accepted rule.
- [x] **No criterion covers more than one `a` line, although that is normal use.** A1 says "Mark one line `a`", and A4 has one `a` and one `x`. An implementation that appends only the first accepted line, or mishandles the rest, passes every row. A8 is also undefined for a mixed state, where F already holds some of the accepted `mined-*` rules but not others (partial write, or the user deleted one). "Appends nothing" is wrong there, and so is refusing. Add a test with two or more `a` lines: one block B, one commit, all records or none. State the replay rule per rule and test the partial-presence case.
- [x] **`--check` may write the rules file and still pass.** The only assertions are "exits 0 and leaves the store byte-identical and at v2" (A9) and "`--check` create[s] nothing" on a missing store. No row asserts that the rules file is byte-identical under `--check`. The brief also never says which refusals `--check` performs: A3, A5, "would not load with B added", or an already-accepted line. Require that `--check` returns the same exit code and reason as the real run and leaves both files byte-identical, and test that.
- [x] **A kill during a partial write is neither covered nor named, and it can leave a rule with `auto = true`.** The Defect says "No ... Ctrl-C or kill" leaves an unrepairable state, and invariant 3 says an unloadable file is never one. A7 covers only "short write followed by an interrupt", and A8 kills after the append. After a short write (for example on a full disk), a kill leaves a prefix of B that no handler can remove. That prefix may not load. If it is cut before the `auto = false` line it may load, and `rules.py:385` defaults `auto` to `True`, so A4's guarantee is lost. Name this as an open window in A7, ch.5 and ch.14, or require an ordering of keys in B such that no loadable prefix raises `auto`, and test every truncation point of B.
- [x] **A6(d) can be vacuous or unsatisfiable, depending on how Do reads the file.**
- [x] **A staging failure at COMMIT has no correct message.** `Store.transaction` runs `COMMIT` outside its `try` (`staging.py:500`), so a busy or full store raises `sqlite3.Error` after the append, with no rollback in that method. A concurrent reader such as `trial mine`, which this brief makes read staging, can cause a busy COMMIT. A7 says that "whenever F holds B at exit" stderr is exactly "the rules file changed while the rule was being added; ...", which is false here because nothing changed the file. As written it also covers a successful exit 0, where F holds B too. No row tests a COMMIT failure, and no reason string or exit code is given for one. Add the case with its own fixed reason, and limit the "What the user is told" sentence to failure exits.
- [x] **A6's reasons contradict each other.** The A6 lead says each case exits 2 "with a fixed reason from A7 (asserted verbatim)". A6(a) says its reason is `StoreError`'s text, which is "the staging store is in use by another run" (`staging.py:494`) and is not in A7. Fix the lead sentence, and quote (a)'s string in the brief.
- [x] **A symlinked rules file is not specified.** This is a common dotfiles setup. `rules.load` and `trial mine` follow a symlink (`rules.py:282`, no `O_NOFOLLOW`). A5 refuses what is "not a private regular file of the user", and A6 speaks of what "the file the rules path names holds". Do could refuse the link (an `lstat` check) or follow it (`stat`), and both would fit the text. Decide which, and add a row. If links are followed, A6(c) also needs a case where the link is retargeted.
- [x] **`trial mine`'s new staging read has no failure behaviour.** `open_current` raises `StoreError` for a store that is not private or has an unknown version (`staging.py:399-400`, `:428-430`). `trial.py` has no `StoreError` or `sqlite3` handler anywhere (grep: no match; its handlers start at `:1303`). Say whether `trial mine` refuses with a fixed reason or carries on without suppression, and add a row. Otherwise a traceback passes A2 and A9.
- [x] **A3's "an id that no check value vouches for" cannot be told apart from "an edited ... id".** `_check` already covers the ID (`rule_candidates.py:258-262`, `:377-383`). A line with a hand-recomputed check and an arbitrary ID parses, and `parse` never compares the ID with `candidate_id(...)`. Either drop the bullet as a duplicate of the parser refusal, or state that `rules accept` recomputes the ID from tier, source, sign, match and mined target, and give the fixture and reason string.
- [x] **The documentation scope misses places that will be stale after this change.**
- [x] size backstop — this slice is behaving oversized: patch is 171 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Brief v3 is sound; production code (~55 KB) is under the 150 KB limit, so no split. Fix the review findings in src/autobook/pipeline/rule_accept.py: 1. T5: cleanup after a failed acceptance insert (e.g. SQLITE_FULL ends the transaction) must not remove an appended rule another run has since recorded (:313, :353). Never leave an acceptance recorded without its rule. Add a two-run test that uses a real SQLITE_FULL. 2. T3/C5: a Ctrl-C (catchable) after a short write behind an in-place save left an unloadable rules file, and replay exited 2 (:484, :532). Take the bytes back, or make replay repair it. If an uncatchable kill after a full append behind a `rule = []` save cannot be closed before #38, name that window in A7, ch.5 and ch.14. Add tests. 3. Exit-2 message says "nothing was changed" while F still ends with B (:495-498). Decide `left` from same-file + F ending with added[:written], not file length. Add a "save after the write that keeps B" row. 4. A8 re-run after a hand-edited accepted rule must say "already accepted": check acceptance records before the "differs" check (_additions :206 vs _refuse_accepted :304/:141). Add a test that edits the rule. 5. A9 bad-store tests must reach the intended refusal on the red leg: seed the bad store directly instead of creating it through `rules accept` (tests/test_rules_accept.py:1961).
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 10 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
