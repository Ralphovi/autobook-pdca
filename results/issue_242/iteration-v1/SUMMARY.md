# Result — issue 242 / rule-candidates-mine-accept

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In `tests/test_rule_candidates.py`, on synthetic corpora, coa contracts, rules files and staging stores in `tmp_path` (rules file passed with `--rules`, staging located through `XDG_DATA_HOME`):
  - **A1 Round-trip.** `autobook trial mine --out FILE` writes a candidate file (mode `0600`) with one line per candidate: id, status, tier, match, target, held-out coverage and precision. Every disagreeing held-out row appears as a comment line under its candidate. Marking one `a` and running `autobook rules accept --from FILE` appends exactly one rule, with id `mined-<candidate id>`, to the rules file. #42's `rules.load` loads it unchanged, with `created-by = "mined"`, `mined_cutoff` and `held_out`. A synthetic row it matches is classified by `rules.classify` with `method = rule` and that `rule_id`, and #32's renderer shows it as `rule <rule_id>`.
  - **A2 Rejection.** `x` records the rejection in staging. A second `trial mine` with equal held-out numbers does not offer the candidate; one whose coverage or correct count differs offers it again. A candidate whose rule id `mined-<candidate id>` is already in the rules file is not offered either. **Candidate id:** a fixed-length hash over the candidate's tier, source account, sign, key and **mined** destination (`mining.Candidate`'s fields, `mining.py:331-352`), so it is the same in every run for the same mined rule and holds none of those values in clear. The target the user edits on the line is not part of the id. Test: two `trial mine` runs over the same corpus give the same ids, and a corpus that changes only the held-out rows keeps the id while changing the numbers.
  - **A3 Strict, all or nothing.** Each of the following aborts the whole file with exit 5 and the line number, leaves the rules file **byte-identical**, leaves staging **byte-identical** and records nothing: an unknown id, a bad status character, a duplicated id, an `a` on a candidate whose rule id is already in the rules file (a hand-written rule with that id included), an edited target that is not an open account of `--coa`, or an edited score, cutoff or header bar (caught by a per-line check value over the measured fields and the header's bars). #195's hand-back check refuses a group-readable candidate file the same way. Each refusal names the line number and the reason only (e.g. "line 7: target is not an open account"), never the account, token or creditor ID, so A3 and A5 hold together.
  - **A4 Unproven ⇒ `auto = false`.** A candidate with no held-out rows, or below either bar, is accepted with `auto = false`. One meeting both bars gets `auto = true`.
  - **A5 Privacy.** Nothing either command writes to standard error contains a token, memo, creditor ID or account; the test checks the stderr of every A3 refusal and of A6 against the fixture's tokens, creditor IDs and account names. `trial mine` writes no standard output.
  - **A6 Concurrency.** A second `rules accept` while the first holds the staging transaction is refused with **exit 2**, as `decide` and `review-file` refuse the same `StoreError` (`staging.py:493`; `cli.py:414-416`, `:424-425`, `:485-486`), with nothing appended or recorded. A rules file changed between read and append is refused the same way (exit 2) and stays byte-identical. Because argparse also exits 2, each A6 case then repeats the same accept with the lock released, or the file unchanged, and asserts it succeeds; the reverted tree cannot pass that. No new exit-code constant. The comment at `cli.py:58-62` already holds 0005 §4.3's code-4 cases at 2 "provisionally until the writer lock of #38 lands". Moving contention and changed files to code 4 is #38's change, made for all three writers together.
  - **A7 Schema compatibility.** On a v2 staging store (the base schema, seeded with `sqlite3`): `decide` and `decide --check` behave as on the base and leave the store at v2 (`open_current`, `staging.py:393-429`, must not refuse it for its version). `trial mine` reads it as holding no rejection, writes nothing to it and does not upgrade it. A `rules accept` that refuses (A3, A6) or runs with `--check` leaves it byte-identical, still v2. A `rules accept` that accepts upgrades it to v3 and records in the same commit as the append. `propose` and `review-file` upgrade it through `open_store` as they upgrade v1 today.
- Repo + branch target: Ralphovi/autobook @ main (built on the integration base that folds #195's accepted result, `$PDCA_VERIFY_BASE`, at the time of this revision `pdca-integration/main-rd25cefd884af` @ 2ec2ca9; plain `main` has no `src/autobook/pipeline/handback.py`)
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (67 of 446 failed), green with it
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

Review #242, which adds `autobook trial mine` and `autobook rules accept` to let users adopt held-out-scored rules and suppress rejections until their scores change.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Decide whether A7 requires recovery after process loss — a forced exit before the staging commit left a rule in the file with no acceptance record, and retry refused it as a duplicate (`docs/design/architecture/05-building-block-view.md:1583`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed and all four test files retained, 67 tests failed and 379 passed. The new workflow failed on the missing CLI commands (`tests/test_rule_candidates.py:249`, `gate-logs/C4-verify.log:2033`). |
| C3 Change | FAIL | `trial mine` must preserve the rules and staging inputs. Naming either as `--out` returned 0 and replaced it with a candidate file in the synthetic replay (`src/autobook/pipeline/trial.py:1071`, `src/autobook/pipeline/trial.py:1183`). |
| C4 Verification (red→green) | PASS | Restoring the patch turned the same 446 tests green, and the independent runtime-dependency environment collected 2,555 tests. The frozen logs show the full nox gate and container collection passing (`gate-logs/C4-verify.log:18`, `gate-logs/C4-ci.log:136`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve later editor changes on a failed acceptance — a same-length intervening save was truncated by rollback, so the command returned 2 after discarding the user's edit (`src/autobook/pipeline/rule_candidates.py:563`). |
| T1 Structure | PASS | The v3 migration adds decision tables and preserves v2 review access. Both operation modes of `decide` stayed on v2 in the replay (`src/autobook/staging.py:205`, `src/autobook/staging.py:484`, `tests/test_rule_candidates.py:880`). |
| T2 Shape | PASS | The security-relevant path check is satisfied. The threat model covers private candidate hand-back, measured fields, and the conditions for pre-marking (`docs/design/architecture/14-threat-model.md:78`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | FAIL | A6 requires refusal when the live rules file changes before append. An atomic editor save after the hash check returned 0 and recorded acceptance while the live rules file lacked the rule (`src/autobook/pipeline/rule_candidates.py:547`, `src/autobook/pipeline/rule_candidates.py:554`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The publish gate reruns their substantive audit (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Cover the editor-save interleavings in the regression suite — the current A6 case edits before the final compare and the rollback case supplies no competing edit (`tests/test_rule_candidates.py:835`, `tests/test_rule_candidates.py:861`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the text-file approval flow and evidence shown to the user are fit for daily use, and clear the unpublished #179 prior art — a single approval can enable pre-marking (`src/autobook/pipeline/rule_candidates.py:488`). |

### Additional review evidence

- The local nox run passed strict types, dependency licences, spelling, and docs. Its full test session had 2,443 passes and 100 loopback-socket failures or setup errors in Paperless tests because the sandbox denied sockets. The offline cache lacked Ruff 0.14.2 and Docker socket access was denied. The frozen nox log records both Ruff sessions and all 2,543 selected tests passing. The container log records 2,555 tests collected (`gate-logs/C4-ci.log:105`, `gate-logs/C4-ci.log:136`, `gate-logs/C4-testenv-collect.log:41`).
- The permission check returned exit 5 for a mode-0640 file, with the reason and no line number. The test only checks the refusal text, leaving A3's line-number requirement uncovered. Both new commands also echoed a private hand-written rule label when that rule's `auto` field was malformed, so the CLI exposes user text through rules-loader diagnostics (`src/autobook/cli.py:595`, `tests/test_rule_candidates.py:702`, `src/autobook/cli.py:588`, `src/autobook/pipeline/trial.py:1270`, `src/autobook/pipeline/rules.py:372`, `src/autobook/pipeline/rules.py:402`).
- The review checked upstream PR file lists against the 17 affected paths. The mining, rule loader, staging, review-file and decide PRs covered existing paths, and #241 covered the hand-back prerequisite. A repository-wide closed/unmerged PR query returned zero matches. The supplied target contains a single synthetic base commit, and the unpublished #179 iterations are described in the brief; their prior decisions on the two new candidate paths remain unverified. [Mining #187](https://github.com/Ralphovi/autobook/pull/187), [Rules #202](https://github.com/Ralphovi/autobook/pull/202), [Staging #167](https://github.com/Ralphovi/autobook/pull/167), [Review file #213](https://github.com/Ralphovi/autobook/pull/213), [Decide #225](https://github.com/Ralphovi/autobook/pull/225), [Hand-back #241](https://github.com/Ralphovi/autobook/pull/241).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_242 (`trial mine` / `rules accept`)

**Evidence re-run.** I installed the package into a scratch venv in my sandbox and re-ran `tests/test_rule_candidates.py` and `tests/test_staging.py` at `$PDCA_TARGET`: 137 passed. The red leg in `gate-logs/C4-verify.log` shows 67 failures. Comparing it with the collected test IDs, the only new tests that pass on the reverted tree are the two declared A7 regression guards (`test_decide_works_on_a_version_2_store_and_leaves_it_so[decide|decide --check]`). The tests go through `autobook.cli.main`, which is the production entry point, not a copy of it. The A6 case's exit 2 is shown to come from contention, not argparse: after the lock is released, the same accept succeeds. I could not make the evidence pass for the wrong reason. The fix itself has one real failing case and two weaker ones:

- NEEDS-HUMAN [human] — **`auto = true` comes from held-out numbers that do not describe the rule once it is accepted alone.** `src/autobook/pipeline/rule_candidates.py:495` sets `auto` from `bars.met(line.coverage, line.correct)`. Those numbers come from `mining._scored` (`src/autobook/pipeline/mining.py:600-611`), which scores every candidate **together**: a held-out row decided by a tier-1 candidate counts for that candidate only, and a row where tier-4 candidates disagree counts for none. `offered` (`rule_candidates.py:175-181`, called at `src/autobook/pipeline/trial.py:1199`) filters only after this scoring. The `x` and `a` lines then let the user break up the set the numbers were measured on.
  - **Reproduced, synthetic data, through the CLI.**
    - Corpus: `Assets:Checking`, outflows. Each month has `"ZETA MARKT"` → `Expenses:Food` and `"ZETA MARKT CRED+DE98ZZZ09999999999"` → `Expenses:Power`. Cutoff 2025-01-01, bars 0.9 / 3.
    - `trial mine` offers two candidates: tier 1 (the creditor ID) → Power, 4/4, and tier 4 `^ZETA\ MARKT(?!\w)` → Food, 4/4.
    - The user marks tier 1 `x` and tier 4 `a`. The appended rule has `auto = true` and `held_out = { coverage = 4, correct = 4 }`.
    - `rules.classify` on a new creditor-ID row (truly Power) then returns `method='rule', rule_id='mined-a686…', pre_markable=True`, booked to **Food**.
  - Scored alone, the tier-4 rule has precision 4/8 = 0.5, below the 0.9 bar. The 4 held-out rows it would get wrong are not listed as `disagrees` comments either, so the user had no sign of them.
  - This is abstention erosion in the rubric's sense: a below-bar rule gets pre-marked.
  - The patch does what the brief says. A4 defines `auto` from these numbers, and mining's algorithm is out of scope. So the human must choose the policy. Options:
    - Force `auto = false` for a tier-4 line when the same file has a tier-1 or tier-4 line with the same source and sign that is not also accepted.
    - Score each candidate on its own.
    - Accept the risk and write it down.

- NEEDS-HUMAN [impl] — **A Ctrl-C can leave an appended rule behind after staging is rolled back.**
  - At `rule_candidates.py:554`, `self._written = os.write(...)` is set only after the syscall returns. `take_back` (`:563-569`) truncates only `if self._written`.
  - If a `KeyboardInterrupt` is raised between the write returning and the assignment (Python checks for signals between bytecodes), then: `accept` takes `except BaseException` (`:423-426`), the store rolls back, and `take_back` does nothing because `_written == 0`. The rule stays in the rules file with no acceptance record, and the user is told the run was interrupted (exit 130).
  - The window is narrow, and the fix is local: set `self._before` and the expected `len(added)` before the call, and have `take_back` compare `st_size` against `_before + len(added)` (or anything above `_before` that it wrote), not against the syscall's return value.

- NEEDS-HUMAN [human] — **A crash or kill after the append but before COMMIT leaves a mined rule that nothing records or repairs.**
  - The append is fsynced (`rule_candidates.py:554-559`) before `COMMIT` (`src/autobook/staging.py:586`). That window includes COMMIT's busy wait of up to `_BUSY_SECONDS` = 5 s while any reader holds a shared lock.
  - After a SIGKILL or power loss there:
    - The rules file holds `mined-<id>` but staging has no `rule_acceptances` row.
    - `trial mine` will not offer the candidate again (`:178`).
    - `rules accept` refuses it as "already holds" (`:466-469`).
    - So the missing record can never be written.
  - No entry is ever created twice, so the rubric's Idempotency class is not hit. But the brief's "record of the decision" can be lost for good, and #243 builds on these records.
  - Writing to two files cannot be made fully atomic. This ordering was chosen at Plan. Committing first would heal itself on the next run (the candidate would be offered again), at the cost of keeping a record of an acceptance that never reached the file. The human should confirm which failure mode is preferred.

- NEEDS-HUMAN [human] — **`trial mine --out` may name the rules file it reads.** `_run_mine` reads `--rules` (`trial.py:1168-1199`) and `_check_out` (`trial.py:1083-1108`) accepts any replaceable path. So `trial mine --rules R --out R` (or `--out ~/.config/autobook/rules.toml` with no `--rules`) uses `os.replace` to put the candidate file over the user's hand-written rules file, which is personal data with no copy. The brief requires `--out` to behave "exactly as `_check_out`", and #110 covers the related ledger-path refusals, so this is a scope call. The guard would be cheap: compare `st_dev`/`st_ino` of `--out` with those of the rules file and refuse if they match.

**Tried to refute these and could not:**
- **A3 all-or-nothing:** every refusal comes before `open_as_is`, the check value covers the header, and IDs are recomputed.
- **Parser framing:** the parser rejects U+2028, CR and BOM because `_decode` splits on `\n` only.
- **A two-`rules accept` race:** the second run reads the rules file before the first appends, then waits on the lock. It is caught by the content-hash re-check, `:549`, and exits 2.
- **Partial write and failed fsync:** both are taken back.
- **A7:** v2 → v3 happens inside the caller's transaction, and `open_current` takes v2 and v3. Rejections read from a v2 store return `{}`.
- **TOML injection through the key or target:** `_toml` escapes the text, and `rules.loads(before + added)` re-parses the result.
- **Exact bars:** compared with `Fraction`.
- **A5:** stderr from the A3, A6 and coa refusals; nothing private is quoted.
- **Rubric classes:**
  - Money, Admission, Ledger leads, Documents, Out-of-scope rows and Failure granularity: this diff does not touch them.
  - Ledger writes: no ledger write is added.
  - Boundary: no `beancount` import is added.
  - Licence: no new dependency.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): rule-candidates-mine-accept

**Untrusted inputs this diff touches:** counterparty memo text (threat model item 1), which reaches the candidate file as the tier-4 `match` pattern, the tier-1 creditor ID and the disagreeing-row token comments, and from there the user's rules file through `rules accept`. The saved candidate file as handed back (item 5). The `--rules` path, the coa file and staging are the user's own and trusted (they are not attacker inputs).

## Findings

- NEEDS-HUMAN [impl] — **Low (test gap; no live defect found)**, `tests/test_rule_candidates.py:40-41, :369`. Memo text is the one attacker-controlled input that crosses both new serialisers: the candidate-file column (`src/autobook/pipeline/rule_candidates.py:187-192`, `_quoted`) and the TOML basic string appended to the rules file (`rule_candidates.py:483-485`, `_toml`; `:503`). Every fixture memo in the test is friendly ASCII (`ZETA MARKT`, `KAPPA VERLAG`, `CRED+… SVWZ+ABSCHLAG`). So nothing pins the property the threat model states at `.oss-scanner/threat_model.md:470` and `:486-487`: "a memo cannot add a line or a candidate", "a mined pattern cannot add a table or a key". It also protects *What must hold*: a mined rule reaches the rules file only through the user's accept (`threat_model.md:620-621`). I checked the code by reading it and with a stdlib copy of `_quoted`, `_toml` and `literal_pattern` (the module itself cannot be imported here: `sklearn` is missing). These synthetic tokens round-trip exactly through JSON and through `tomllib`, and leave no unshowable character in the column: `Q"\n[[rule]]\nid="evil"`, `A"B`, `X Y`, `X\u0085Y`, `E‮F`, `Z\x7fW`, `T\\U`, `G\U000e0001H`. Fix to make: add one end-to-end case where a corpus row's memo is, for example, `EVIL" }\n[[rule]]\nid = "x` or holds ` `/`\u0085`/`‮`, repeated enough to be mined. Then assert that `trial mine`'s file has exactly one line for it, `parse` reads it back, and `rules accept` appends exactly one `[[rule]]` whose `rules.load` `match.pattern` equals `literal_pattern(token)`, with no `id = "x"` rule. As it stands, the escaping is correct but no test guards it.

- **Low (availability, no write)**, `src/autobook/pipeline/rule_candidates.py:250-257`. `render` reads its own output back with `parse`, inside the review file's framing limits (`MAX_LINE_BYTES` 8192, `MAX_FILE_BYTES` 4 MiB, `review_file.py:73-74`). A single tier-4 key is the full `re.escape`d token, not truncated (`mining.py:524`). It is then JSON-escaped, so a recurring counterparty memo whose token is longer than about 4 KB would make the whole `trial mine` refuse with exit 2 and write no `--out`. That needs ≥ `MIN_ROWS` history rows with the same token and destination. OFX `MEMO` is normally ≤ 255 characters, so this is not reachable in practice. It fails closed: no partial file, nothing recorded. I note it only so the behaviour is known. Not a NEEDS-HUMAN item.

## Checked, no finding

- **Line/candidate forgery in the candidate file.** The parser splits on `\n` only (`review_parser.py:243`) and refuses any Cc/Cf/Cs/Zl/Zp character (`:244-249`). `_quoted` escapes exactly that set. The comment lines start with `#` and carry `_column`'d accounts and `_quoted` tokens cut at 500 characters. The match column regex (`rule_candidates.py:89`) honours JSON escapes. Candidates are taken by recomputed ID (`:371`), never by position. An ID seen twice or a bad status refuses the whole file (`:342-345`).
- **TOML injection into the rules file.** Every string goes through `_toml` (JSON escapes, with DEL added). The whole `before + added` is parsed again with `rules.loads` before the append (`:473-479`). The mined key is a literal pattern (`mining.py:524`), so the rule matches no more than was measured. A tier-1 creditor ID is validated again by `rules` (`rules.py:438`).
- **Append without approval / double append.** Only `status == "a"` lines are appended (`rule_candidates.py:394`). The candidate file goes through `handback.check`/`read` before anything else is opened (`cli.py` `_rules_accept`). The append is one `O_APPEND` write inside `BEGIN IMMEDIATE`, after an `fstat` check (regular, own uid, no group/other bits) and a SHA-256 comparison against the bytes checked (`:536-559`). If the commit fails, the append is truncated back (`:423-425`, `:563-569`). If a crash leaves the rule appended but not recorded, a re-run refuses with exit 5 because the rule ID is already held (`:464-469`), so there is no second append. A concurrent `rules accept` either times out on the lock (exit 2) or fails the hash re-check. Tests cover the lock, a changed file and a failed commit (`test_rule_candidates.py:803`, `:823`, `:853`).
- **Writes outside the owned files.** `rules accept` never creates the rules file (`:451-459`) and opens no ledger. `trial mine` writes only `--out`, through `mkstemp` + `fchmod 0600` + `os.replace` (`trial.py` `_run_mine`). The `--rules` path is followed through a symlink both at read and at append. It is user configuration, and the hash binding means a swapped target with different bytes is refused.
- **Privacy of stderr.** `CandidateFileError` carries a line number and a fixed reason. `RulesError` messages name positions/fields and `strerror`, not values. A coa error is reduced to its type name (`cli.py` `_rules_accept`). The test checks every refusal against `SECRETS` (`test_rule_candidates.py:41`). The candidate file itself holds tokens and creditor IDs by design, at mode 0600 (`threat_model.md:465-470`).
- **Staging v3.** The schema change only adds to v2. `open_current` accepts v2 and v3 without upgrading. `rules accept` upgrades in its own transaction, so a refusal rolls the upgrade back. There is no money path, no model adapter, no paperless or ledger surface in this diff.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Decide whether A7 requires recovery after process loss — a forced exit before the staging commit left a rule in the file with no acceptance record, and retry refused it as a duplicate (`docs/design/architecture/05-building-block-view.md:1583`).
- [ ] C5 Causal adequacy — Preserve later editor changes on a failed acceptance — a same-length intervening save was truncated by rollback, so the command returned 2 after discarding the user's edit (`src/autobook/pipeline/rule_candidates.py:563`).
- [ ] T5 Judgment — Cover the editor-save interleavings in the regression suite — the current A6 case edits before the final compare and the rollback case supplies no competing edit (`tests/test_rule_candidates.py:835`, `tests/test_rule_candidates.py:861`).
- [ ] Validation — fitness-to-purpose — Confirm the text-file approval flow and evidence shown to the user are fit for daily use, and clear the unpublished #179 prior art — a single approval can enable pre-marking (`src/autobook/pipeline/rule_candidates.py:488`).
- [ ] **`auto = true` comes from held-out numbers that do not describe the rule once it is accepted alone.** `src/autobook/pipeline/rule_candidates.py:495` sets `auto` from `bars.met(line.coverage, line.correct)`. Those numbers come from `mining._scored` (`src/autobook/pipeline/mining.py:600-611`), which scores every candidate **together**: a held-out row decided by a tier-1 candidate counts for that candidate only, and a row where tier-4 candidates disagree counts for none. `offered` (`rule_candidates.py:175-181`, called at `src/autobook/pipeline/trial.py:1199`) filters only after this scoring. The `x` and `a` lines then let the user break up the set the numbers were measured on.
- [ ] **A Ctrl-C can leave an appended rule behind after staging is rolled back.**
- [ ] **A crash or kill after the append but before COMMIT leaves a mined rule that nothing records or repairs.**
- [ ] **`trial mine --out` may name the rules file it reads.** `_run_mine` reads `--rules` (`trial.py:1168-1199`) and `_check_out` (`trial.py:1083-1108`) accepts any replaceable path. So `trial mine --rules R --out R` (or `--out ~/.config/autobook/rules.toml` with no `--rules`) uses `os.replace` to put the candidate file over the user's hand-written rules file, which is personal data with no copy. The brief requires `--out` to behave "exactly as `_check_out`", and #110 covers the related ledger-path refusals, so this is a scope call. The guard would be cheap: compare `st_dev`/`st_ino` of `--out` with those of the rules file and refuse if they match.
- [ ] **Low (test gap; no live defect found)**, `tests/test_rule_candidates.py:40-41, :369`. Memo text is the one attacker-controlled input that crosses both new serialisers: the candidate-file column (`src/autobook/pipeline/rule_candidates.py:187-192`, `_quoted`) and the TOML basic string appended to the rules file (`rule_candidates.py:483-485`, `_toml`; `:503`). Every fixture memo in the test is friendly ASCII (`ZETA MARKT`, `KAPPA VERLAG`, `CRED+… SVWZ+ABSCHLAG`). So nothing pins the property the threat model states at `.oss-scanner/threat_model.md:470` and `:486-487`: "a memo cannot add a line or a candidate", "a mined pattern cannot add a table or a key". It also protects *What must hold*: a mined rule reaches the rules file only through the user's accept (`threat_model.md:620-621`). I checked the code by reading it and with a stdlib copy of `_quoted`, `_toml` and `literal_pattern` (the module itself cannot be imported here: `sklearn` is missing). These synthetic tokens round-trip exactly through JSON and through `tomllib`, and leave no unshowable character in the column: `Q"\n[[rule]]\nid="evil"`, `A"B`, `X
- [ ] **The target does not contain #195, but the brief needs it.** The brief says `Repo + branch target: Ralphovi/autobook @ main` and "Builds on #195 (COMPLETE, PR #241 open), folded on the integration base". A3 and the scope both rely on "#195's `handback.check`/`handback.read`". The target checkout has no `handback` module anywhere under `src/autobook`. `cli.py:458-461` (`_decide`) still does "A plain read" with `open(args.review_file, "rb")`. `dependency-state.json` says 195 is `COMPLETE`, but its PR is not merged. If Do branches from plain `main`, the A3 group-readable case cannot be built. The brief should name the integration base (the branch or the fold of #241) as the target, not `main`.
- [ ] **A6 contradicts the exit-code policy written in `cli.py`.** A6 maps "a second `rules accept` while the first holds the staging transaction" to a new exit 4, citing 0005 §4.3. Problems:
- [ ] **Moving staging to v3 also changes `decide` and `review-file`.** `open_current` (`staging.py:423-430`) accepts only `version == SCHEMA_VERSION`, returns None for v1/empty, and raises for any other version. Its docstring says it "creates, upgrades and writes nothing". If `SCHEMA_VERSION` goes to 3, an existing v2 store makes `decide` and `--check` fail with "schema version 2; Autobook uses 3" until something upgrades it. `_check_schema` (`:449-457`) only upgrades from 0 and 1. The brief says only "An additive staging v3", with no criterion for how v2 stores behave in `open_current`, `decide`, `review-file` or `propose`. There is also no criterion that a `rules accept` refusal leaves a v2 store un-upgraded, i.e. byte-identical, as A3 and A6's "records nothing" require.
- [ ] **A2 cannot be tested as written: there is no defined candidate id.** `mining.Candidate` (`mining.py:331-352`) has no id field, only tier, source, sign, key and destination. A2's "does not offer the candidate" needs an identity that stays stable across two `trial mine` runs. A1 also needs a `rule_id` that does not clash with ids already in the rules file (the `rules.py:39` example is `mined-0007`, which looks sequential). The brief never says how the candidate id or the rule id is derived, which fields go into it (is the edited target part of it?), or what happens when the rule id is already taken. Without that, A2's red→green test depends on whatever Do invents, and A3's "duplicated id" and "unknown id" checks have no fixed meaning.
- [ ] **How `rules accept` finds its files is not specified, and `--config` has no use.** The scope says `rules accept` "mirrors `decide`: `--check`, `--config`". In `decide`, `--config` exists only to find the ledger (`cli.py:449-455`). The 2026-12-15 decision drops the ledger load ("targets are checked against `--coa FILE` only"). The brief never says where the rules file comes from: `rules.default_path()` (`rules.py:249`, `$XDG_CONFIG_HOME/autobook/rules.toml`), a config key, or a flag. The A1 and A6 fixtures depend on this answer.
- [ ] **The scope is wide for "one logical fix".** It covers two new subcommands, a new file format with a check value, a staging schema migration, a new exit-code constant, the AGENTS.md writer-rule amendment, an amendment to the 0005 §4.2 table (row `:257` currently reads `rules cluster · test RULE · accept RULE`, "add a scored rule", read-only), and ch.5 docs. The 0005 change also changes the documented interface of `rules accept`: from `accept RULE`, read-only, to `--from FILE`, writing staging and the rules file. That is a design-document decision bundled into a code child. Splitting `trial mine` (read-only, as 0005:255 says) from `rules accept` (a writer, a v3 migration, the exit-4 question) would roughly halve the review surface. Splitting is optional; the human should decide.
- [ ] (minor) — **The A5 privacy rule conflicts with A3's error messages.** A5 bans "a token, memo, creditor ID or account" on standard error. A3 requires refusing "an edited target that is not an open account of `--coa`" with the line number. The criterion should say outright that the refusal names only the line and the reason, never the account, so a reviewer can check both. Otherwise the obvious message ("X is not an open account") fails A5.
- [ ] size backstop — this slice is behaving oversized: patch is 132 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Split this slice in the re-plan (`autobook-pdca split 242`). Size is borderline (patch ~135 KB, but production code is only ~62 KB / ~1,000 added lines). The real reason is that every serious Check finding sits in the writer half, and the brief never specified its atomicity/recovery rules. Child 1 — `trial mine` (read-only): candidate file, stable candidate id (hash of tier/source/sign/key/mined destination), held-out evidence lines. Add an `--out` guard that refuses the rules file and the staging store (compare st_dev/st_ino), because C3 FAILED: `--out` could overwrite either one. Child 2 — `rules accept --from FILE` (writer) + staging v3 migration. The brief must state explicit criteria for: - a concurrent editor save after the hash check must be refused, not recorded (T3 FAILED); - rollback must never discard a later user edit (C5); - Ctrl-C and crash/kill between append and COMMIT must have a defined recovery, and a retry must not be refused as a duplicate (A7); - how v2 stores behave in decide/review-file; - error messages that name the line and reason but never the account or memo (A5 vs A3); - whether `auto` may be set from held-out numbers scored on the whole candidate set, given that accept/reject breaks that set up. Keep the regression suite covering the editor-save interleavings (T5).
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
