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
