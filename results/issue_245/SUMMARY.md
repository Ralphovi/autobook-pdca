# Result — issue 245 / rule-candidates-mine

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In `tests/test_rule_candidates.py`, on synthetic corpora, coa contracts and rules files in `tmp_path` (rules file passed with `--rules`, staging located through `XDG_DATA_HOME`):
  - **B1 Output.** `autobook trial mine --corpus … --coa … --rules … --out FILE --min-precision P --min-held-out N` exits 0 and writes `FILE` with mode `0600`. The file has a header carrying the cutoff and both bars, then one line per candidate: id, status (written as the "undecided" status character), tier, match, target, held-out coverage and precision, and a check value. Every disagreeing held-out row appears as a `#` comment line under its candidate. `--min-precision` (a decimal from 0 to 1) and `--min-held-out` (a whole number, at least 1) are required, with no default in code. **The bars never filter:** a candidate below either bar, or with no held-out rows, is still written. The bars' only effect here is the header, which the check value binds, for child-2's `auto`. An out-of-range value exits 2 with a fixed message that the test asserts, and writes no `--out`. In the same test, the same arguments with an in-range value then exit 0, so a missing subcommand can't pass it.
  - **B1a Standalone numbers (decided 2026-12-16, option i).** Each line's held-out coverage, correct count, precision and `#` disagreeing rows are those of the candidate scored **alone**: a `mining.RuleSet` holding only that candidate, applied with `mining.apply_candidates` to the rows dated on or after the cutoff, under the same `mining.Exclusions` that `mine` used. They are not the joint numbers of `mining._scored`. Test (the v1 adversary's case): corpus `Assets:Checking`, outflows, each month one `"ZETA MARKT"` → `Expenses:Food` and one `"ZETA MARKT CRED+<creditor id>"` → `Expenses:Power`, bars 0.9 / 3. The tier-4 `ZETA MARKT` line's coverage counts both the Food and the Power held-out rows, and its correct count only the Food ones (8 and 4 on v1's fixture, below the 0.9 bar). It carries every Power row as a `#` disagreeing comment. The tier-1 line counts only the Power rows, all correct. Which candidates are mined, and in what order, is unchanged.
  - **B2 Stable candidate id.** The id is **16 lower-case hex digits** of a hash (v1: SHA-256 truncated, `_DIGITS = 16`) over the candidate's tier, source account, sign, key and **mined** destination (`mining.Candidate`'s fields, `mining.py:331-352`), so none of those values appear in clear, and `mined-<id>` matches the rule-id syntax `[a-z0-9][a-z0-9-]*` (`rules.py:155`). Two `trial mine` runs over the same corpus give the same ids. A corpus that changes only held-out rows keeps the id while the numbers change. The cutoff is `mining.default_cutoff` (newest row minus 12 months, `mining.py:542-549`), and `imported_accounts` defaults to every row's source account (`:582-583`). So the fixture changes only the destination of held-out rows that are not the newest, and it keeps the newest row's date and the set of source accounts fixed. The target column is not part of the id.
  - **B3 Already-present suppression.** A candidate whose rule id `mined-<candidate id>` is already in the rules file, including a hand-written rule with that id, is not offered.
  - **B4 Strict format, one contract.** The module's parser reads back exactly what the writer wrote (round-trip over every B1 fixture). It rejects each of the following with the **line number** and a fixed reason: an edited score, cutoff, header bar or id (a per-line check value over the id, the measured fields and the header's bars); a bad status character; a duplicated id; a line or field that breaks framing. `trial mine` parses its own output before it replaces `--out`, so the parser has a production caller.
  - **B5 Injection.** A corpus memo crafted to break framing is mined into a candidate and must stay one line and parse back to the same key. Test memos include ``EVIL" }\n[[rule]]\nid = "x``, U+2028, U+0085, U+202E and DEL, each repeated enough to be mined. This answers the v1 security-review test gap (`iteration-v1/SUMMARY.md:126`).
  - **B6 `--out` guard (v1 C3 FAIL).** `--out` naming the rules file, or the staging store, is refused before anything is written. The test checks the same path, a symlink and a hard link (compared by `st_dev`/`st_ino`) and the default paths reached with no `--rules`. The refusal goes through `trial._fail` and exits 2, as `_check_out`'s refusals do (`trial.py:930-937`, `:1189`), with a fixed message that names neither path. The test asserts that message. The guarded file stays **byte-identical**. A positive control in each case writes the same arguments to an unrelated `--out` and exits 0. A missing `--out` target stays as `_check_out`/`_ReportFile` handle it today.
  - **B7 Privacy and read-only.** `trial mine` writes nothing to standard output. Nothing it writes to standard error contains a token, memo, creditor ID or account; the test checks this against the fixture's values, including on a rules file whose hand-written rule has a malformed field (v1 echoed a private rule label through loader diagnostics, `iteration-v1/SUMMARY.md:60`). **Rule ids are private user text here** (a label such as `rewe` names a merchant). `RulesError` text is never passed on, because it quotes the id (`rules.py:354`, `:331-333`). A rules file that is malformed, unreadable or not private exits **2** through `trial._fail`, with a fixed reason that names the kind of error only. The test asserts the exit code, asserts that the fixture's rule id is absent from standard error, and checks that no `--out` is written. If the default rules file is missing (no `--rules`), it holds no rule. If a file named with `--rules` is missing, the command exits 2 the same way. The rules file and the staging store (if one exists) stay byte-identical, and `trial mine` does not open staging.
- Repo + branch target: Ralphovi/autobook @ main (builds on plain `main` or the integration base `pdca-integration/main-rd25cefd884af` alike; uses nothing from #195)
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (74 of 77 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: docs/design/architecture/14-threat-model.md src/autobook/p
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of `autobook trial mine`, which writes a private candidate file with stable IDs, standalone held-out scores, and the disagreeing rows for each proposed rule.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | B1–B7 define observable CLI behavior and settle how to measure a candidate before a separate acceptance command consumes the file. `brief.md:4`, `brief.md:15`, `docs/design/proposals/draft/0005-beancount-ledger.md:255` |
| C2 Reproduction (red pre-fix) | PASS | The independent pre-fix run rejected `mine` as an invalid subcommand. The refusal tests also checked diagnostic text, so argparse's exit 2 could not satisfy them. `tests/test_rule_candidates.py:304`, `tests/test_rule_candidates.py:395` |
| C3 Change | FAIL | B1 permits any decimal from 0 to 1 and any whole number at least 1. The patched CLI returned 2 and wrote no file for `0.1234567890123` and `1000000000`, so valid bar choices prevent report generation. `src/autobook/pipeline/rule_candidates.py:83`, `src/autobook/pipeline/rule_candidates.py:150` |
| C4 Verification (red→green) | PASS | The independent run reproduced 74 failures of 77 pre-fix and 77 passes after restoration. The frozen logs show a passing nox gate and 2,625 tests collected in the test environment. `tests/test_rule_candidates.py:321`, `gate-logs/C4-verify.log:3114`, `gate-logs/C4-ci.log:137`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The competing-tier case confirmed that the creditor rule's four correct decisions do not hide the memo rule's four errors across eight rows. The file therefore gives the user the evidence for accepting either rule on its own. `src/autobook/pipeline/rule_candidates.py:210`, `tests/test_rule_candidates.py:431` |
| T1 Structure | PASS | The trial command and the candidate-file contract have separate entry points, so the later acceptance command can reuse the parser without running mining or opening staging. `src/autobook/cli.py:187`, `src/autobook/pipeline/rule_candidates.py:322`, `src/autobook/pipeline/trial.py:1191` |
| T2 Shape | PASS | The threat model covers private data, framing, and output aliases. The independent hostile-memo tests preserved the keys and kept each candidate on one line. `docs/design/architecture/14-threat-model.md:76`, `tests/test_rule_candidates.py:657`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The exercised file operations produced mode 0600, preserved an existing output on parser refusal, protected rules and staging across aliases, and redacted private rule labels on refusal. `tests/test_rule_candidates.py:321`, `tests/test_rule_candidates.py:625`, `tests/test_rule_candidates.py:729`, `tests/test_rule_candidates.py:789` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The log records that the substantive audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected file path against merged history and closed or rejected work, since the disposable checkout exposes only its synthetic base commit and the brief names earlier work without a path-based audit result. `brief.md:19`, `src/autobook/pipeline/trial.py:1191`, `src/autobook/pipeline/rule_candidates.py:322` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the standalone scores and disagreement comments give users enough evidence to review candidates before child-2 uses the saved scores to set an accepted rule's `auto` flag. `docs/design/architecture/05-building-block-view.md:1618`, `tests/test_rule_candidates.py:431` |

### Independent evidence

- The B1 probes used the repository's synthetic corpus and CoA through `autobook.cli.main`, the entry point declared for the console command. The controls `0.123456789012` and `999999999` each exited 0 and wrote a file carrying the value in its header. One added digit in each case triggered the range diagnostic. The supplied B1 validation tests exercise bad values and ordinary controls, leaving these valid boundary cases uncovered. `tests/test_rule_candidates.py:383`
- The pre-fix leg preserved the patched tests while running them against the stashed baseline. After the green leg, the restored target passed the reverse-apply check against `patch.diff`.
- Local collection found 2,625 tests with Fava unavailable. The wider local run passed 2,510 tests and hit socket permission errors in the Paperless tests. The Docker socket was unavailable, so the container collection result comes from its frozen log. The host nox suite ran 2,613 tests successfully. `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-ci.log:107`
- The docs checks, spelling scanner, and licence-checker unit tests passed locally. The available Ruff 0.15.0 reported an extra test lint and a formatting difference in an unchanged file. The frozen gate records formatter and lint success with the repository's pinned Ruff 0.14.2, plus successful type and licence checks. `gate-logs/C4-ci.log:16`, `gate-logs/C4-ci.log:29`, `gate-logs/C4-ci.log:117`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_245 `rule-candidates-mine` (`autobook trial mine`)

I couldn't re-run anything here: the sandbox has no `beancount` or `sklearn`, so
`autobook.cli` and `autobook.pipeline.mining` don't import. I judged the red→green claim from
the frozen `gate-logs/C4-verify.log`. That log settles it, so the gap needs no human item.
Everything else below comes from reading the target source at `$PDCA_TARGET`.

## Refutation attempts that failed (the fix held)

- **The evidence (red→green):** I tried to break it and couldn't. `gate-logs/C4-verify.log`
  shows 77/77 passing with the fix and 74/77 failing without it. The 3 that pass red are
  pre-existing `tests/test_skeleton.py` tests. Both `test_each_bar_is_required` cases fail red
  (log lines 3047-3048). The tests call the production path in-process: `cli.main(argv)` at
  `tests/test_rule_candidates.py:290`. Every exit-2 refusal compares the whole of standard
  error to a fixed message (`tests/test_rule_candidates.py:309`) and then runs a positive
  control. So argparse's own exit 2 on an unknown subcommand can't pass any of them.
- **B1a's test discriminates.** Under the joint numbers from `_scored`, the pattern line in
  `tests/test_rule_candidates.py:437` would read 4/4. The test asserts 8/4/`0.5000` and lists
  the four Power rows as `#` comments. `standalone` (`src/autobook/pipeline/rule_candidates.py:186-228`)
  scores each candidate in a one-candidate `mining.RuleSet` with `apply_candidates`. That is
  `_scored`'s logic (`src/autobook/pipeline/mining.py:599-637`) restricted to one candidate.
  The same `flags` and `imported` values go to both `mine` and `Exclusions`
  (`src/autobook/pipeline/trial.py:1203-1231`).
- **Framing and injection (B4/B5):** I couldn't break framing. `_quoted` escapes every
  character in `_UNSHOWABLE` (Cc/Cf/Cs/Zl/Zp), including lone surrogates. The parser reuses
  `review_parser._decode`, which splits on `\n` only. In `_LINE` the alternatives of the
  quoted-string group are disjoint, so there is no catastrophic backtracking. The check value
  binds the id, the measured columns, the cutoff and both bars
  (`src/autobook/pipeline/rule_candidates.py:258-262`, `:377-383`).
- **B6 for existing files:** this holds. A path, a symlink, a hard link or a symlinked parent
  directory all resolve through `stat()` and are compared with `samestat`
  (`src/autobook/pipeline/trial.py:1158-1174`). No other production code loads the rules file
  or opens a non-default store, so the guarded set matches what production uses.
- **B7 privacy:** I couldn't get any private text onto standard error. `rules.load` turns
  every I/O, TOML and UTF-8 failure into `RulesError`
  (`src/autobook/pipeline/rules.py:278-310`), and `_run` replaces that text with a fixed
  message. Rules-file flag words pass the same `is_flag_word` check that `Exclusions` applies,
  so a valid rules file can't make `mine` refuse.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/trial.py:1165-1167`: the B6 guard only checks
  files that already exist. If `--out` names a guarded path that doesn't exist yet, the
  command writes there. Concrete case: no `rules.toml` yet, and
  `trial mine … --out "$XDG_CONFIG_HOME/autobook/rules.toml"` with no `--rules`. `out.stat()`
  fails, the guard returns, `_held_by_rules(None)` sees no default file, and the candidate file
  is created at the default rules path. The same happens at `staging.default_path()` when
  `$XDG_DATA_HOME/autobook/` exists but the store doesn't. The next load then fails loudly (the
  file isn't TOML, or isn't a database), so nothing is silently corrupted. The brief's "a
  missing `--out` target stays as `_check_out`/`_ReportFile` handle it today" arguably allows
  this, so it's a scope call. Two other things depend on it:
  `docs/design/architecture/05-building-block-view.md:1617` ("so under no other path or link
  either") claims more than the code does, and child-2 will rely on this guard when it starts
  writing the rules file. Options: also refuse a match of the resolved path name, or keep the
  inode-only rule and narrow the doc sentence.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/rule_candidates.py:309-315` (pinned by
  `tests/test_rule_candidates.py:625-634`): one candidate that won't fit the framing fails the
  whole run. That is the rubric's *failure granularity* class: a per-row problem halting the
  batch. The match column is never shortened, and each escaped character costs 6 bytes. A
  recurring normalised token of about 1,360 characters the normaliser keeps (U+202E and DEL
  survive it; see `tests/test_rule_candidates.py:663-664`), or about 8,100 plain characters,
  pushes its line past `MAX_LINE_BYTES` = 8192. Then `trial mine` exits 2 and writes no
  candidates at all. SEPA/OFX memo lengths (140/255) make this hard to reach from bank data.
  But the corpus is built from ledger narrations, which have no length limit. The builder
  chose to refuse the whole file on purpose. Whether to skip the one candidate and say so
  instead is a policy decision, not a slip.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/trial.py:1222-1226`: B3 suppresses a candidate
  only when its id is already in the rules file. Concrete case: a hand-written rule
  `id = "zeta"` with source `Assets:Checking`, sign `out`, pattern `^ZETA(?!\w)` and target
  `Expenses:Food` doesn't stop `trial mine` from offering the same rule as `mined-<id>`.
  child-2's `rules accept` could then add a duplicate. A normaliser change that alters a token
  likewise re-offers an accepted rule under a new id. This follows the brief's B3 exactly, so
  whether to match on content (source, sign, key) as well is a scope question for child-2.
- Note, not blocking: `_parse_line` (`src/autobook/pipeline/rule_candidates.py:377-405`) doesn't
  check that the id is 16 lower-case hex digits, or that it equals `candidate_id` recomputed from
  the line's own columns, as v1 did. An edited id is still rejected through the check value. The
  only way past is a deliberately recomputed check, which the docstring already rules out of
  scope ("not a signature"). It is equivalent for B4, so I'm not raising it as an item.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — rule-candidates-mine (`autobook trial mine`)

**Attacker-reachable inputs this diff touches:** counterparty memo text (OFX item 1 of *Where untrusted input enters*) that reaches the new candidate file through a corpus export, as the tier-4 `match` column, the tier-1 creditor-ID key and the `disagrees` comment tokens. Also the user's rules file, a user-owned input whose rule IDs the brief treats as private. The coa and corpus contracts are read through existing code paths that this diff does not change.

Rubric: `.oss-scanner/threat_model.md` and `AGENTS.md` (rubric and reviewer protocol). The patch itself edits the threat model (`.oss-scanner/threat_model.md:362-376`, `:536`). The edit only describes the new component. It does not change the severity scale, *What must hold* or *Known gaps*, so I rated against the same scale as before.

## Findings

None at Critical, High or Medium. No ledger file, staging or model backend is reached. The command imports no `beancount` and starts no program, so the ledger-write, double-booking, admission and model-boundary classes do not apply.

- **Low (availability of a trial tool, no data harm)** — `src/autobook/pipeline/rule_candidates.py:309-315` together with `review_parser._decode` (limits at `src/autobook/pipeline/review_file.py:73-74`). A single long memo, mined as a tier-4 pattern, makes its candidate line longer than 8192 bytes. `render` then refuses the whole file, so `trial mine` exits 2 and writes no candidates at all. The memo is counterparty text. Reproducer, already in the patch's own test: `tests/test_rule_candidates.py:625-634` (`"LANG" * 2500` booked monthly → `error: the candidate file would not be read back (the line is longer than 8192 bytes)`, `--out` unchanged). The failure is loud and leaves `--out` byte-identical. The candidate file is advisory and the bars never filter, so this is the *Failure granularity* class ("a per-row problem that halts the batch") in its mildest form. The builder chose it on purpose and tested it. I record it rather than flag it. A reasonable follow-up, not part of this scope: shorten or skip the over-long candidate with a counted note instead of refusing the whole file.

## What I checked and found sound

- **Framing and injection (B5).** In `_quoted` (`rule_candidates.py:234-239`), JSON escapes `"`, `\` and C0 controls. The characters in Cc/Cf/Cs/Zl/Zp (`review_file.py:81`) are re-escaped from the output of `json.dumps(ensure_ascii=False)`. That covers U+0085, U+2028/2029, U+202E, DEL and lone surrogates (Cs → `\udXXX`). Comment tokens go through the same `_quoted`, and their account goes through `_column`. A hostile memo therefore cannot add a line, a column or a candidate, either for `str.splitlines` or for `split("\n")`. Tests: `tests/test_rule_candidates.py:657-711` cover the hostile end-to-end path (memo → normaliser → mine → file → parse) and a direct writer test with `\n`, `\r`, `\t`, NUL, DEL, NEL, LS/PS, RLO and a tag character. I checked `_LINE` (`rule_candidates.py:90`) for catastrophic backtracking. The quoted alternation is unambiguous and `\S+`/` +` are disjoint, so matching is linear in the line length. The line length is also capped at 8192 bytes first.
- **Parse-back cannot be tricked into a different key.** The parser `json.loads` the match column and rejects a lone surrogate (`.encode("utf-8")`, `:389`). The check value binds ID, tier, match, numbers, source, sign and mined destination with the header's bars and cutoff (`:258-262`, `:377-383`). As documented, it is an editor's-slip check, not a signature. That is adequate: the file is `0600` and the same user's.
- **Privacy on stderr/stdout (B7).** `RulesError` text, which quotes `id "<rule id>"` (`rules.py:331-333`, `:357`), is dropped. `trial.py:1309-1314` prints a fixed reason. `CandidateError` messages are fixed strings that name only a field (`rule_candidates.py:153-155`, `:245`, `:314`). `MiningError` goes through `_refused`, which passes on only a field-path prefix rooted in `_MINING`. The new `"rows"` root (`trial.py:982`) is a field name, not data. Flag words taken from the rules file are validated identically by `rules._flags` and `mining.Exclusions` (both use `is_flag_word`), so a word the rules file accepts cannot become a `MiningError` that echoes it. An `OSError` on `--rules`, including a directory, a FIFO or EACCES, becomes `RulesError` inside `_read_private` (`rules.py:281-301`). Nothing is written to stdout.
- **Confidentiality of the candidate file.** `mkstemp` (0600, `O_EXCL`) in `--out`'s directory is followed by `fchmod 0600` (`trial.py:1069`) and an atomic `os.replace` (`:1078`). The umask cannot widen it, a pre-planted name in a shared directory cannot hijack it, and a failure cannot leave a partial file (`discard` in `run`). The disagreeing rows show the *normalised token*, not `raw_memo`. The tier-1 key is the creditor ID, which `AGENTS.md` classes as a registered business identifier.
- **`--out` guard (B6).** `_check_not_guarded` (`trial.py:1158-1175`) compares `st_dev`/`st_ino` against `--rules`, the default rules file and `staging.default_path()`. It runs before anything is reserved or written, and its message names no path. `os.replace` replaces the `--out` directory entry, not a symlink's or hard link's target, so the inode comparison is stricter than needed. That is harmless. Staging runs in SQLite's default rollback-journal mode (no `-wal`/`-shm` siblings to target). Other user files, such as the config and the owned ledger file, are not guarded. That is the deferred #110 and out of scope by the brief, so it is not a finding.
- **Read-only claims.** `_held_by_rules` (`trial.py:1177-1188`) only reads, through `rules.load`'s single-descriptor private read. Staging is never opened, only its path is `stat`ed, and the test at `tests/test_rule_candidates.py:832-852` asserts that. Money does not appear. Precision is computed in integers (`rule_candidates.py:249-255`). The joint/standalone float in `_alone` (`:226`) is a score, never written. The file shows the integer-derived text.
- **Abstention.** Rules-file `ambiguity_flags` are added to mining's exclusions (`trial.py:1210`) and to the standalone scoring's `Exclusions`, so a flagged merchant is not mined. Test: `tests/test_rule_candidates.py:492-503`. Nothing is pre-marked: every status is written `?` (`rule_candidates.py:278`).
- **Test coverage of the attacker-reachable cases.** Hostile framing memos (B5), an over-long memo (refusal path), a malformed rules file whose rule ID must not reach stderr (B7), and symlink and hard-link `--out` aliases (B6) all have tests with positive controls. C4-verify shows 74 of 77 red pre-fix and green post-fix (`gate-logs/C4-verify.log`). I found no test that covers only the friendly path.

No NEEDS-HUMAN items from the security lens.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm prior art by affected file path against merged history and closed or rejected work, since the disposable checkout exposes only its synthetic base commit and the brief names earlier work without a path-based audit result. `brief.md:19`, `src/autobook/pipeline/trial.py:1191`, `src/autobook/pipeline/rule_candidates.py:322`
- [x] Validation — fitness-to-purpose — Decide whether the standalone scores and disagreement comments give users enough evidence to review candidates before child-2 uses the saved scores to set an accepted rule's `auto` flag. `docs/design/architecture/05-building-block-view.md:1618`, `tests/test_rule_candidates.py:431`
- [x] `src/autobook/pipeline/trial.py:1165-1167`: the B6 guard only checks files that already exist. If `--out` names a guarded path that doesn't exist yet, the command writes there. Concrete case: no `rules.toml` yet, and `trial mine … --out "$XDG_CONFIG_HOME/autobook/rules.toml"` with no `--rules`. `out.stat()` fails, the guard returns, `_held_by_rules(None)` sees no default file, and the candidate file is created at the default rules path. The same happens at `staging.default_path()` when `$XDG_DATA_HOME/autobook/` exists but the store doesn't. The next load then fails loudly (the file isn't TOML, or isn't a database), so nothing is silently corrupted. The brief's "a missing `--out` target stays as `_check_out`/`_ReportFile` handle it today" arguably allows this, so it's a scope call. Two other things depend on it: `docs/design/architecture/05-building-block-view.md:1617` ("so under no other path or link either") claims more than the code does, and child-2 will rely on this guard when it starts writing the rules file. Options: also refuse a match of the resolved path name, or keep the inode-only rule and narrow the doc sentence.
- [x] `src/autobook/pipeline/rule_candidates.py:309-315` (pinned by `tests/test_rule_candidates.py:625-634`): one candidate that won't fit the framing fails the whole run. That is the rubric's *failure granularity* class: a per-row problem halting the batch. The match column is never shortened, and each escaped character costs 6 bytes. A recurring normalised token of about 1,360 characters the normaliser keeps (U+202E and DEL survive it; see `tests/test_rule_candidates.py:663-664`), or about 8,100 plain characters, pushes its line past `MAX_LINE_BYTES` = 8192. Then `trial mine` exits 2 and writes no candidates at all. SEPA/OFX memo lengths (140/255) make this hard to reach from bank data. But the corpus is built from ledger narrations, which have no length limit. The builder chose to refuse the whole file on purpose. Whether to skip the one candidate and say so instead is a policy decision, not a slip.
- [x] `src/autobook/pipeline/trial.py:1222-1226`: B3 suppresses a candidate only when its id is already in the rules file. Concrete case: a hand-written rule `id = "zeta"` with source `Assets:Checking`, sign `out`, pattern `^ZETA(?!\w)` and target `Expenses:Food` doesn't stop `trial mine` from offering the same rule as `mined-<id>`. child-2's `rules accept` could then add a duplicate. A normaliser change that alters a token likewise re-offers an accepted rule under a new id. This follows the brief's B3 exactly, so whether to match on content (source, sign, key) as well is a scope question for child-2.
- [x] **The tracker record is missing, so the problem statement can't be checked against it.** The cwd holds only `brief.md` (and `.claude/`). There is no `notes.json`, no `sources/` and no `dependency-state.json`. Several things in the brief therefore can't be checked: the defect framing, the "decided 2026-12-16, option i" and "decided at Plan 2026-12-15, carried from #242" claims, the v1 findings it cites (`iteration-v1/SUMMARY.md:60`, `:126`), and the "child-2" ordering. The bundle should carry the thread, or a human should confirm those decisions.
- [x] **The command line leaves out arguments that `mining.mine` requires.** Scope lists `trial mine --corpus --coa --out --rules [--normaliser-dir …] --min-precision --min-held-out`. But `mining.mine` takes keyword-only `max_distance` and `min_margin` with no default (`src/autobook/pipeline/mining.py:557-558`; the docstring at `:565-566` says "no default: they come from backtest evidence"). It also takes `clearing_accounts` and `ambiguity_flags` (`:559-560`). The scope line then says "Arguments mirror `trial backtest`", and `add_backtest_arguments` requires `--max-distance`/`--min-margin` and has repeatable `--clearing-account`/`--ambiguity-flag` (`trial.py:861-882`). So the brief contradicts itself. It also never says whether the rules file's own `ambiguity_flags` (`rules.py:18`, `:322`) feed `Exclusions`. B1a's "the same `mining.Exclusions` that `mine` used" depends on this answer, and so does which candidates get mined. The planner should list the full argument set and where the flags come from.
- [x] **What the bars do is unspecified.** B1 requires `--min-precision` and `--min-held-out`, writes them in the header and rejects out-of-range values. Nothing says whether they filter candidates. B1a's fixture keeps the tier-4 `ZETA MARKT` line in the file even though it is "below the 0.9 bar", which suggests they never filter. In that case their only effect is header text for child-2. The criterion should state this, e.g. "a candidate below either bar is still written". Otherwise Do may filter, and B1a's expected line would then disappear.
- [x] **B6 and the out-of-range case pass even with the fix reverted, against the Falsifiability claim.** The brief says "Reverted, `trial mine` is not a subcommand: argparse exits 2". B6 expects exit 2 and a byte-identical guarded file, and the out-of-range case expects exit 2. Both hold when argparse rejects the unknown subcommand, so neither test turns red. "B6 against a file that exists" doesn't fix that, because the file stays byte-identical either way. Each such case needs a red-able assertion: the fixed B6 message on stderr, a fixed out-of-range message, or a positive control in the same test that the same arguments without the bad path exit 0.
- [x] **B2's "only held-out rows change, so the id stays" can be broken by the cutoff.** `trial mine` has no cutoff argument, so the cutoff is `default_cutoff`: the newest row minus 12 months (`mining.py:542-549`). Adding or moving a newest held-out row shifts the cutoff. That changes which rows are eligible for mining (`:590`), the recency weights (`_verdict`, `:441`) and the kNN `as_of` (`:528`). Any of those can change which candidates exist and their mined destination, and the destination is part of the id. Also, `imported_accounts` defaults to every row's source account, held-out rows included (`:582-583`). The criterion should say the fixture keeps the newest date and the set of source accounts fixed, or the test may be flaky or contradict the code.
- [x] **B3 needs the id alphabet to fit rule-id syntax, and the brief doesn't say so.** Rule ids must match `[a-z0-9][a-z0-9-]*` (`rules.py:155`, and `rules.py:21` "unique, [a-z0-9][a-z0-9-]*"). B2 only says "a fixed-length hash". If Do uses base64 or upper-case hex, `mined-<id>` can never appear in a valid rules file, B3 can't be tested with a real hand-written rule, and child-2 can't write it. The brief should pin the encoding (e.g. lower-case hex, N chars).
- [x] **B7 doesn't say whether rule ids are private, and the stated rationale conflicts with the code.** `RulesError` text deliberately names a rule's position and id: `rule[3] (id "rewe"): target: …` (`rules.py:183-189`). The module says "A rule's `id` is how a rule is named" (`rules.py:73-74`). B7 lists the forbidden values as "token, memo, creditor ID or account", which doesn't include the id. Yet it cites v1 echoing "a private rule label through loader diagnostics" as the reason. The brief should decide whether `trial mine` passes `RulesError` text through, as backtest does for other safe-text errors, or reduces it to a fixed message or the `_refused` shape (`trial.py:976-991`). It should also give the exit code for a malformed rules file, which B7's fixture triggers but no criterion pins.
- [x] **The scope has a second deliverable: the documentation rows.** Three documentation edits are listed: `0005-beancount-ledger.md:255`, ch.5 `05-building-block-view.md` and ch.14 `14-threat-model.md`. No criterion or gate checks them. That is review surface with no falsifier. This is acceptable if the human wants it, but it should be named as non-gated or reduced to the 0005 row.
- [x] **Prior art isn't available here to check.** "Reuse v1's format" points at `results/issue_242/iteration-v1/patch.diff` and parent bundle 179's `iteration-v3/patch.diff:1014-1020`. Neither is in the inputs. The brief also says "where they conflict, 0005 wins over 0004, and both win over this brief". So a v1 format that differs from 0004 §4 has no stated tie-break against the brief's own B4 format rules. A human should confirm that v1's format meets B4: a per-line check value over the id, the measured fields and the header bars.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 9 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_245 follow-up: B6 --out guard only covers existing files; block a not-yet-existing default rules/staging path too (or narrow ch.5 :1617) before child-2 writes the rules file.
- issue_245 follow-up: one over-long candidate line (>8192 B) aborts the whole trial mine run; consider skipping it with a counted note.
- issue_245 follow-up (child-2): B3 suppresses by id only; consider content-based (source, sign, key) duplicate detection in rules accept.
- issue_245 follow-up: bar inputs are bounded (precision <=12 decimals, held-out <=9 digits) — stricter than the brief's wording; document the limits.
