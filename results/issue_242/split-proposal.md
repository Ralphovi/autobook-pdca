<!-- pdca:split-proposal v1 -->
# Split proposal — issue 242

<!-- Each child is a COMPLETE brief, not a sketch. A filled Slug alone makes `state.state`
     classify the materialised file as PLANNED, so `pdca flow` skips Plan and sends it
     straight to Do — a child missing `Repo + branch target` then builds successfully and
     has nowhere to publish. Fill every field. -->

<!-- Delimiters are HTML comments, not headings, DELIBERATELY: each child body is a full
     draft brief and may contain arbitrary headings and fenced code blocks, so anything
     that could also appear inside a child cannot be its boundary. `pdca split --accept`
     parses these markers; keep them exactly as written. -->

## Why this slice is oversized

#242 is already a split child of #179. Its size is **not** what drives this proposal: the
brief is 12.4 KB against a 12 KB cutoff, and its own sign-off judged the size "borderline"
(patch ~135 KB, production code ~62 KB). The split comes from **this brief's own scope**,
and the human ordered it at sign-off (`iteration-v1/SUMMARY.md` §9, 2026-12-14): "every
serious Check finding sits in the writer half, and the brief never specified its
atomicity/recovery rules."

The v1 attempt shows two outcomes that can ship separately:

1. **`trial mine` (read-only).** Mine, measure on held-out rows, and write a private
   candidate file that a human can read: stable candidate ids, held-out numbers, and the
   disagreeing rows as evidence. On its own this answers "which rules would mining propose,
   and how good are they on a period they were not mined from?" That is the `trial`
   family's purpose (0005 §4.2 lists `trial mine` as writing only its own file). v1's only
   FAIL on this side was C3: `--out` could replace the rules file or the staging store. It
   is local and cheap to fix (an `st_dev`/`st_ino` guard).
2. **`rules accept --from FILE` (writer) + staging v3.** This is the half that puts a rule
   in the user's file and the decision in staging. Every other v1 FAIL and NEEDS-HUMAN is
   here: T3 (an editor's atomic save after the hash check was recorded as accepted), C5
   (rollback truncated a later same-length user edit), C1/A7 (a kill between append and
   COMMIT left an unrecorded rule that a retry refused as a duplicate), Ctrl-C between
   `os.write` and the bookkeeping, v2-store behaviour, the A3-vs-A5 wording, and the
   adversary's joint-scoring question about `auto`. Each needs a written criterion, not an
   implementer's guess. Given a cycle of its own, the writer gets a review aimed at its
   atomicity instead of competing with 60 KB of format and mining code.

**The seam, and how it handles the one contract.** The 179 proposal (`issue_179/split-proposal.md:40-46`)
rejected this seam because "the per-line check value is computed by mine and verified by
accept, and A2's rejection suppression lives in mine but reads accept's records". It also
named this as the fallback seam, in this order. The split below handles both objections:

- **The candidate-file contract stays in one PR.** Child-1 owns the whole format module:
  the writer, the strict parser, the candidate id and the per-line check value. It also
  gives the parser a production caller: `trial mine` reads its own output back before it
  replaces `--out`, as v1 already did. So child-1's test can prove the contract
  (round-trip, tamper detection with the line number), and child-2 only *consumes* it.
- **Rejection suppression moves with its data.** Rejection records only exist once staging
  v3 exists, so the code in `trial mine` that reads them is child-2's. Child-1's `trial
  mine` suppresses only what it can see without staging: a candidate whose
  `mined-<candidate id>` is already in the rules file.

Two children, stacked. A three-way split (format / mine / accept) was considered and
rejected: the format has no user without `trial mine`, and it would add a third serial
cycle with no parallelism.

**Decision made at Plan, before child-1 builds (it changes child-1's numbers).**
The adversary showed (`iteration-v1/SUMMARY.md:71-82`) that held-out coverage and
precision come from `mining._scored` (`mining.py:600-611`), which scores all candidates
**together**. When the user rejects one candidate and accepts another that overlaps it, the
accepted rule's real precision can fall below the bar (a reproduced 4/4 became 4/8 alone)
while A4 still writes `auto = true`. There are three options:
- **(i)** Score each candidate on its own. This changes the numbers `trial mine` writes, so
  it is child-1 scope. It must be done without changing `mining.py`'s thresholds or
  algorithm, which stay out of scope.
- **(ii)** Have `rules accept` force `auto = false` when the candidate file holds another
  line with the same source and sign that is not accepted with the same target. This is
  child-2 scope and leaves child-1 untouched.
- **(iii)** Accept the risk and document it.

**Decided with the human (2026-12-16): option (i).** Child-1 scores each offered candidate
**on its own**: its held-out numbers and its disagreeing rows are what that one rule does on
the held-out rows when it is the only candidate. This uses the public
`mining.RuleSet`/`apply_candidates` with a one-candidate set and leaves `mining.py`
untouched. The file then shows the user the evidence for the rule they actually accept, and
child-2's A4 applies the bars to those numbers with no overlap heuristic. A rule decides every
row it matches, so its standalone precision is its precision wherever it fires. Another rule
taking a row first can only remove rows from what it decides. Options (ii) and (iii) are not
taken.

## Wave sketch

- **Wave 1: child-1** (`trial mine` + candidate-file format) on its own.
- **Wave 2: child-2** (`rules accept` + staging v3 + rejection suppression), built on the
  integration branch after child-1 is folded.

Reason for the stack (`child-2 Depends on: child-1`):
- child-2 parses the candidate file with child-1's parser and verifies child-1's check
  value. It cannot be built or tested without a `trial mine` that writes real files.
- child-2 extends `trial mine` (it reads rejection records from v3 to suppress candidates).
- Both edit `src/autobook/pipeline/trial.py`, the new `src/autobook/pipeline/rule_candidates.py`,
  ch.5 and the 0005 §4.2 table.

The dependency edge already keeps them in separate waves, so a `Conflicts with` would add
nothing and none is declared. No parallelism is lost: #242 was always one serial slice.

**Ordering outside these fields** (it names real tracker ids, not children):
- child-2 builds on #195's hand-back check (`pipeline/handback.py`, COMPLETE, PR #241 open),
  folded on the integration base `pdca-integration/main-rd25cefd884af`. child-1 uses
  nothing from #195.
- **Sibling #243 (staleness) currently depends on 242.** It reads the acceptance records
  and extends `rules accept`, both of which are child-2's. After `--accept`, re-point
  #243's `Depends on:` from 242 to child-2's new tracker id (child-2 depends on child-1, so
  that one edge covers both). This is the human's edit at Plan. The splitter does not touch
  #243.
- #42, #32, #194 and #178 are merged on `main`.

<!-- pdca:child child-1 -->
- **Slug:** rule-candidates-mine
- **Defect / goal:** Mined rules (#178's `mining.mine`) cannot be inspected or measured from the CLI. There is no `autobook trial mine`, so a user cannot see which rules mining would propose, how each one does on a held-out period it was not mined from, or which held-out rows it gets wrong. Goal: `autobook trial mine` writes a private candidate file with one line per candidate. Each line has a stable id and its held-out numbers, followed by the disagreeing rows as evidence. The file format is strict and protected against tampering, so a later `rules accept` (child-2) can rely on it. Design: proposal 0004 §4 (candidate file, privacy), §5 R2; proposal 0005 §4.2 (`autobook trial mine`, writes only its candidate file). Where they conflict, 0005 wins over 0004, and both win over this brief.
- **Success criterion:** In `tests/test_rule_candidates.py`, on synthetic corpora, coa contracts and rules files in `tmp_path` (rules file passed with `--rules`, staging located through `XDG_DATA_HOME`):
  - **B1 Output.** `autobook trial mine --corpus … --coa … --rules … --out FILE --min-precision P --min-held-out N` exits 0 and writes `FILE` with mode `0600`. The file has a header carrying the cutoff and both bars, then one line per candidate: id, status (written as the "undecided" status character), tier, match, target, held-out coverage and precision, and a check value. Every disagreeing held-out row appears as a `#` comment line under its candidate. `--min-precision` and `--min-held-out` are required, with no default in code. Out-of-range values exit 2.
  - **B1a Standalone numbers (decided 2026-12-16, option i).** Each line's held-out coverage, correct count, precision and `#` disagreeing rows are those of the candidate scored **alone**: a `mining.RuleSet` holding only that candidate, applied with `mining.apply_candidates` to the rows dated on or after the cutoff, under the same `mining.Exclusions` that `mine` used. They are not the joint numbers of `mining._scored`. Test (the v1 adversary's case): corpus `Assets:Checking`, outflows, each month one `"ZETA MARKT"` → `Expenses:Food` and one `"ZETA MARKT CRED+<creditor id>"` → `Expenses:Power`, bars 0.9 / 3. The tier-4 `ZETA MARKT` line's coverage counts both the Food and the Power held-out rows, and its correct count only the Food ones (8 and 4 on v1's fixture, below the 0.9 bar). It carries every Power row as a `#` disagreeing comment. The tier-1 line counts only the Power rows, all correct. Which candidates are mined, and in what order, is unchanged.
  - **B2 Stable candidate id.** The id is a fixed-length hash over the candidate's tier, source account, sign, key and **mined** destination (`mining.Candidate`'s fields, `mining.py:331-352`), so none of those values appear in clear. Two `trial mine` runs over the same corpus give the same ids. A corpus that changes only held-out rows keeps the id while the numbers change. The target column is not part of the id.
  - **B3 Already-present suppression.** A candidate whose rule id `mined-<candidate id>` is already in the rules file, including a hand-written rule with that id, is not offered.
  - **B4 Strict format, one contract.** The module's parser reads back exactly what the writer wrote (round-trip over every B1 fixture). It rejects each of the following with the **line number** and a fixed reason: an edited score, cutoff, header bar or id (a per-line check value over the id, the measured fields and the header's bars); a bad status character; a duplicated id; a line or field that breaks framing. `trial mine` parses its own output before it replaces `--out`, so the parser has a production caller.
  - **B5 Injection.** A corpus memo crafted to break framing is mined into a candidate and must stay one line and parse back to the same key. Test memos include ``EVIL" }\n[[rule]]\nid = "x``, U+2028, U+0085, U+202E and DEL, each repeated enough to be mined. This answers the v1 security-review test gap (`iteration-v1/SUMMARY.md:126`).
  - **B6 `--out` guard (v1 C3 FAIL).** `--out` naming the rules file, or the staging store, is refused before anything is written. The test checks the same path, a symlink and a hard link (compared by `st_dev`/`st_ino`) and the default paths reached with no `--rules`. The refusal goes through `trial._fail` and exits 2, as `_check_out`'s refusals do (`trial.py:930-937`, `:1189`), with a fixed message that names neither path. The guarded file stays **byte-identical**. A missing `--out` target stays as `_check_out`/`_ReportFile` handle it today.
  - **B7 Privacy and read-only.** `trial mine` writes nothing to standard output. Nothing it writes to standard error contains a token, memo, creditor ID or account; the test checks this against the fixture's values, including on a rules file whose hand-written rule has a malformed field (v1 echoed a private rule label through loader diagnostics, `iteration-v1/SUMMARY.md:60`). The rules file and the staging store (if one exists) stay byte-identical, and `trial mine` does not open staging.
- **Falsifiability:** RED on the host by C4-verify (pytest on `tests/test_rule_candidates.py`, synthetic data, no container), which reverts the production hunks and keeps the test. Reverted, `trial mine` is not a subcommand: argparse exits 2. B1–B3 and B5–B7 compare against exit 0 or against the written file, and B6 against a file that exists. B4's parser cases import the module **inside test bodies** only, because a module-level or fixture import is a collection/setup error, not red. Fixtures write rules files as literal TOML.
- **Repo + branch target:** Ralphovi/autobook @ main (builds on plain `main` or the integration base `pdca-integration/main-rd25cefd884af` alike; uses nothing from #195)
- **Reproduction:** n/a, new functionality. Today `autobook trial mine …` exits 2 (unknown subcommand).
- **Scope (one logical fix) / out of scope:** `trial mine --corpus --coa --out --rules [--normaliser-dir …] --min-precision --min-held-out`. Arguments mirror `trial backtest`. `--out` behaves as `_check_out`/`_ReportFile`, plus the B6 guard. The command reads the corpus, coa and rules file, and writes only `--out`. The new `src/autobook/pipeline/rule_candidates.py` holds the candidate-file writer, the strict parser, the candidate id and the per-line check value, as the public contract child-2 consumes. Standalone scoring (B1a) in that module or in `trial.py`, through `mining`'s public `RuleSet`, `apply_candidates` and `Exclusions`, without editing `mining.py`. Documentation: the 0005 §4.2 `trial mine` row (`docs/design/proposals/draft/0005-beancount-ledger.md:255`, writes only its candidate file), ch.5 (`docs/design/architecture/05-building-block-view.md`) for `trial mine` and the file format, and the threat-model entry for the candidate file (`docs/design/architecture/14-threat-model.md`: memo text in a private file, framing, the `--out` guard). / Out of scope: `rules accept` and anything that writes the rules file or staging (child-2). Staging v3, acceptance and rejection records, and suppression by rejection (child-2). Where `auto` is set (child-2). Staleness (#243). Changing any threshold or algorithm in `mining.py`. LLM-drafted candidates (#45). `kind: trade` candidates (#127). The GTK rule builder (#12). `rules cluster|test`. Refusing ledger-included output paths (#110). Packs/export.
- **Decided at Plan (2026-12-15, carried from #242):** No ledger load: targets are checked against `--coa FILE` only, so no plugin output reaches standard error. Bars are written in the candidate-file header and bound by the check value. **Decided with the human (2026-12-16, option i):** each line's numbers are the candidate's standalone score (B1a), so child-2 can set `auto` from them directly.
- **Citations expected:** `path:line` on the target. Mining: `mining.mine` `src/autobook/pipeline/mining.py:552`, `default_cutoff` `:542`, `Candidate` `:331-352`, `mining_rows` `:232`, `Exclusions` `:249`, `RuleSet` `:373`, `apply_candidates` `:391`, `_scored` `:599-637` (the joint scoring B1a does **not** use for the file). Literal patterns: `literal_pattern` `src/autobook/pipeline/rule_pattern.py:181`. Refusal: `trial._fail` `trial.py:930`. Trial shape: `add_backtest_arguments` `src/autobook/pipeline/trial.py:854`, `_ReportFile` `:1005`, `_check_out` `:1046`, `_read_coa` `:1082`; subparser wiring `src/autobook/cli.py:177-188`. Strictness: `_check_status` `src/autobook/pipeline/review_parser.py:306`, `ReviewFileError` `:110`, framing limits `review_file.py:73-74`. Rules: `rules.default_path` `src/autobook/pipeline/rules.py:249`, `rules.load` `:258`. Staging path: `staging.default_path()`.
- **Ordering note:** #178 and #42 are merged on `main`. child-2 builds on this child's accepted result.
- **Prior art:** `results/issue_242/iteration-v1/patch.diff` (the `trial mine` and `rule_candidates.py` render/parse hunks, unpublished), and v3's `candidate_id` in parent bundle 179 (`iteration-v3/patch.diff:1014-1020`). Reuse v1's format, adding the B6 guard and the B5 cases. Drop every writer, staging and accept hunk.
- **Surfaces:** data
- **External dependencies:** none
- **Test file:** `tests/test_rule_candidates.py` (new)
- **Difficulty:** medium
- **Disposition hint:** likely-fix
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
- **Slug:** rules-accept-writer
- **Defect / goal:** After child-1, a mined candidate can be seen and measured but still only adopted by hand-copying. That leaves no record of the decision, no `created-by = "mined"` provenance, and no memory of a rejection. Goal: a mined rule reaches the rules file **only** through a human accept of a candidate in child-1's file. The accept is recorded in staging in the same commit as the append. A rejected candidate is not offered again unless its numbers change. No interleaving of editors, concurrent runs, Ctrl-C or a kill leaves the rules file and staging out of step in a way that cannot be repaired, or loses a user edit. Design: proposal 0004 §4 (`auto` default, privacy), §5 R2, graduation criterion 2; proposal 0005 §4.2. Where they conflict, 0005 wins over 0004, and both win over this brief.
- **Success criterion:** In `tests/test_rules_accept.py`, on synthetic corpora, coa contracts, rules files and staging stores in `tmp_path` (rules file through `--rules`, staging through `XDG_DATA_HOME`), with candidate files written by child-1's `trial mine`:
  - **A1 Round-trip.** Marking one line `a` and running `autobook rules accept --from FILE --coa COA` appends exactly one rule, with id `mined-<candidate id>`, to the rules file. #42's `rules.load` loads it unchanged, with `created-by = "mined"`, `mined_cutoff` and `held_out`. A synthetic row it matches is classified by `rules.classify` with `method = rule` and that `rule_id`, and #32's renderer shows it as `rule <rule_id>`. The B5 injection memo from child-1, accepted, appends exactly one `[[rule]]` whose `match.pattern` equals `literal_pattern(token)`, and no rule with id `x`.
  - **A2 Rejection.** `x` records the rejection (candidate id, coverage, correct count) in staging. A second `trial mine` with equal held-out numbers does not offer the candidate; one whose coverage or correct count differs offers it again.
  - **A3 Strict, all or nothing.** Each of the following aborts the whole file with exit 5 and the line number, leaves the rules file and staging **byte-identical**, and records nothing: any child-1 parser refusal (bad status, duplicated id, edited score/cutoff/bar/id); an id that no check value vouches for; an `a` on a candidate whose rule id is already in the rules file **with different bytes** (a hand-written rule with that id included; the same-bytes case is A8); an edited target that is not an open account of `--coa`. #195's `handback.check` refuses a group-readable candidate file the same way (exit 5, nothing appended or recorded). That refusal concerns the whole file, so it carries the reason and no line number. The test asserts the reason. Each refusal names the line number and a fixed reason only (e.g. "line 7: target is not an open account"), never the account, token or creditor ID, so A3 and A5 hold together.
  - **A4 `auto`.** `auto` is set from the line's held-out numbers, which child-1 scores standalone (B1a, decided 2026-12-16, option i). A candidate with no held-out rows, or below either header bar, is accepted with `auto = false`. One meeting both bars gets `auto = true`. No other line of the file affects it. The test reproduces the adversary's ZETA MARKT case through `trial mine`: the tier-1 line is marked `x` and the tier-4 line `a`. The tier-4 rule, standalone 4 / 8, is appended with `auto = false`, so `rules.classify` on a new creditor-ID row is not pre-markable. Nothing in Autobook ever raises a written `auto = false` (decided 2026-12-15, option a).
  - **A5 Privacy.** Nothing `rules accept` writes to standard error contains a token, memo, creditor ID or account. The test checks the stderr of every A3, A6 and A8 case, and of a rules file whose hand-written rule has a malformed field, against the fixture's values.
  - **A6 Concurrency and editors (v1 T3 FAIL, T5).** Each of these is refused with **exit 2** (as `decide`/`review-file` refuse `StoreError`; `cli.py:58-62` keeps code 4 for #38) and records nothing:
    - (a) a second `rules accept` while the first holds the staging transaction;
    - (b) a rules file whose bytes changed between read and append;
    - (c) **an editor's atomic save (write-temp + rename) landing after the content-hash check and before COMMIT**, so the path no longer names the descriptor's inode (checked by re-`stat`ing the path against `fstat` of the descriptor after the append, before COMMIT);
    - (d) an in-place same-length overwrite in the same window.
    In (c) and (d) the user's saved bytes are what the rules file holds afterwards, **byte-for-byte**. A save that lands **after** the final identity-and-content check is a later user edit of an accepted rule's file, not a failure of this command. Its effect on the rule is #243's or the user's business, and no criterion here covers that window. Each case is driven deterministically through a test hook or monkeypatch at the named point, not by timing. Each is then repeated with the lock released or the file left alone and must succeed, so argparse's exit 2 cannot pass it.
  - **A7 Take-back never loses a user edit (v1 C5).** When staging fails or rolls back after the append, the append is taken back **only if** the path still names the descriptor's inode **and** its bytes equal `before + added` exactly. Otherwise nothing is truncated; the command exits 2 with a fixed message, and the state is one A8 can repair. Test: a same-length competing save before the rollback leaves the user's bytes intact. The take-back does not depend on bookkeeping set after `os.write` returns (v1's `_written` race): a `KeyboardInterrupt` injected right after the write syscall leaves either nothing appended and nothing recorded, or a state A8 repairs.
  - **A8 Crash recovery and idempotent retry (v1 C1).** Simulate a kill between append and COMMIT (a subprocess that `os._exit`s at that point). The rules file then holds `mined-<id>` with no acceptance record. A rerun of the **same** candidate file exits 0, appends nothing, and records the acceptance. It does so because the existing rule, as `rules.load` reads it, equals the rule this accept would append (every field: id, source, sign, match, target, `auto`, `created-by`, `mined_cutoff`, `held_out`). It compares by that, not by raw bytes, because the user may have appended other rules after it. A rule with that id that differs in any field is still refused (A3). An `a` on a rule id that **already has** an acceptance record is refused with exit 5 and the line number, and nothing is appended or recorded. Accepting an existing rule again is #243's. `trial mine` does not offer a candidate in that state (child-1's B3). The rule is never recorded as accepted without being in the file.
  - **A9 Schema compatibility.** On a v2 staging store (the base schema, seeded with `sqlite3`):
    - `decide` and `decide --check` behave as on the base and leave the store at v2 (`open_current`, `staging.py:393-429`, must accept v2 and v3 without upgrading).
    - `review-file` and `propose` upgrade it through `open_store` as they upgrade v1 today.
    - `trial mine` reads it as holding no rejection, writes nothing to it and does not upgrade it.
    - A `rules accept` that refuses (A3, A6) or runs with `--check` leaves it byte-identical, still v2.
    - A `rules accept` that accepts upgrades it to v3 in the same commit as the record.
- **Falsifiability:** RED on the host by C4-verify (pytest on `tests/test_rules_accept.py`, synthetic data, no container), which reverts this child's production hunks and keeps the test. Reverted, `rules accept` is not a subcommand: argparse exits 2, which A1–A8 assert against exit 0, a recorded acceptance or rejection, or a later succeeding repeat. A2's suppression check fails because `trial mine` re-offers the rejected candidate. A9's `decide`-on-v2 cases are regression guards, green on both legs. The red comes from the rest. New names are imported **inside test bodies** only. Fixtures write rules files as literal TOML and seed staging with `sqlite3` on the base v2 schema.
- **Repo + branch target:** Ralphovi/autobook @ main (built on the integration base that folds #195's accepted result and child-1's, `$PDCA_VERIFY_BASE`; plain `main` has no `src/autobook/pipeline/handback.py`)
- **Reproduction:** n/a, new functionality. On child-1's result, `autobook rules accept …` exits 2 (unknown subcommand), and a candidate the user rejected is offered again by the next `trial mine`.
- **Scope (one logical fix) / out of scope:** `rules accept --from FILE --coa FILE [--rules FILE] [--check]`. `--rules` defaults to `rules.default_path()` (`rules.py:249`). There is no `--config`; staging is `staging.default_path()`. Like `decide`, it reads the file through #195's `handback.check`/`handback.read` and exits 5 on a bad file. It parses with child-1's parser and never re-implements the format. The append is one `O_APPEND` write inside one `Store.transaction`, on a descriptor whose mode and owner are checked with `fstat`. The content hash is re-checked before the write, and inode identity and content are re-checked after it, before COMMIT (A6). The take-back rule is A7's, and the idempotent completion is A8's. An additive staging v3 holds acceptance records (rule id, held-out numbers, bars, `mined_cutoff`, an acceptance sequence/time) and rejection records (candidate id, coverage, correct count), with A9's compatibility. In `trial mine`, suppression by rejection record. The AGENTS.md writer-rule amendment naming `rules accept`. The 0005 §4.2 `rules accept --from FILE` row (writes staging and appends to the user rules file; today `docs/design/proposals/draft/0005-beancount-ledger.md:257` reads `accept RULE` … "read"). ch.5 docs for `rules accept`. The threat-model entry for the rules-file append (`docs/design/architecture/14-threat-model.md`: the only route of a mined rule into the rules file, A6–A8's interleavings). / Out of scope: the candidate-file format, ids and check value (child-1; consumed as is). Staleness: correction counting, the stale set, `not_auto` wiring, re-mining flags and re-acceptance of an existing rule (#243). Exit code 4 and the writer lock (#38). Wiring the cascade into `propose` (#232). Changing any threshold or algorithm in `mining.py`. LLM-drafted candidates (#45). `kind: trade` (#127). GTK (#12). Packs/export.
- **Writer rule (AGENTS.md `:198-212`; decided with the human 2026-12-10):** `rules accept` writes the rules file and staging before #38. It takes the same scoped exception as `review-file` and `decide`: one `Store.transaction` (`BEGIN IMMEDIATE`) from before its first staging read to one commit, with the rules-file append inside it. The PR amends the AGENTS.md sentence to name `rules accept`.
- **Decided at Plan (2026-12-15, carried from #242):** No ledger load and no ledger-path refusal: targets are checked against `--coa FILE` only. Append, not rewrite: the user's bytes are never re-serialised, renamed or exchanged. Bars are stored in the acceptance record. A written `auto = false` is never raised (option a; staging only lowers it, #243). Contention and a changed rules file exit 2, with no exit-4 constant. The rule id is `mined-<candidate id>`. v3 is additive. **Decided at sign-off (2026-12-14) and made explicit here:** the editor-save refusal (A6c/d), the take-back rule (A7) and the crash recovery (A8). The ordering stays append-then-COMMIT; A8's idempotent retry is the repair, so a record never exists without its rule. **Decided with the human (2026-12-16, option i):** `auto` comes from child-1's standalone numbers (A4). There is no overlap heuristic in `rules accept`.
- **Citations expected:** `path:line` on the integration base with #195 and child-1 folded. Accept shape: `decide` subparser `cli.py:157-176`, `_decide`/`_decide_handed` `cli.py:448-497` (mirror its `handback.check` first step, `:451-457`, and its `StoreError` → exit 2, `:485-486`), `_EXIT_USAGE` and its provisional-until-#38 comment `cli.py:58-62`, `_EXIT_REVIEW_FILE` `cli.py:71`. Hand-back: `handback.check` `src/autobook/pipeline/handback.py:99`, `handback.read` `:128`, `RefusedError` `:48`. Rules: `rules.load` `src/autobook/pipeline/rules.py:258`, mined-rule fields `:39-45`, duplicate-id refusal `:332`, `classify` `:609-623`. Staging: `Store.transaction` `src/autobook/staging.py:488-500`, `open_store` `:361`, `open_current` `:393-429`, `_check_schema` `:442-467`, `SCHEMA_VERSION` `:69`, StoreError `:493`. Child-1's standalone scoring (B1a), parser, check value and `trial mine`, cited on the folded base.
- **Ordering note:** Depends on child-1 (consumes its format, extends its `trial mine`). Builds on #195 (COMPLETE, PR #241 open), folded on the integration base. #243 builds on this child's accepted result.
- **Prior art:** `results/issue_242/iteration-v1/` (unpublished). Its accept path, staging v3 and tests pass A1–A5 and A9 as written, so reuse them. Its writer FAILED T3 and C5 and left C1 open; `iteration-v1/SUMMARY.md:84-97` and `:141-158` give the exact interleavings A6c/d, A7 and A8 must cover. The editor-save cases must reach the window after the hash check; v1's A6 test edited before the final compare (T5).
- **Surfaces:** data
- **External dependencies:** none
- **Test file:** `tests/test_rules_accept.py` (new)
- **Difficulty:** high
- **Depends on:** child-1
- **Disposition hint:** likely-fix
<!-- pdca:end child-2 -->
