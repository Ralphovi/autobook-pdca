Bash was unavailable in this run (`apply-seccomp: write /proc/self/setgroups … Permission denied`). This review was done with Read, Grep and Glob only, so no Python behaviour was executed.

# Plan advisory — plan-reviewer — issue #186 / rule-pattern-language

I checked these and found them sound:
- **The root cause.** The brief says `\b` after a non-word character fails, and #178 worked around it with `(?!\w)`. This matches the issue body and `mining.py:226-233`.
- **The cited lines.** Every cited `path:line` resolves on the target: `mining.py:262-267, :282, :376, :407, :479, :505-506, :512-513`, `test_mining.py:594, :613`, `0005…md:859, :3476`, and `0004…md:115, :308`.
- **The docs plan.** 0004 is `status: accepted`, so it is frozen. 0005 is `status: draft`, so it can be edited (`.github/workflows/docs-immutability.yml:150-151`). The plan to amend 0005 and leave 0004 alone is legal.
- **The step-bound arithmetic.** I recomputed the worked boundaries in criterion 5 from rule 6: `k+3`, `2k+3`, `k+4`, and the class at `k+3`. Each accepted/refused pair sits exactly at or one step over `b = 1,024`.
- **Target and dependencies.** `Depends on: none` is consistent. No dependency-state.json was supplied. The issue is still OPEN.

The faults:

- NEEDS-HUMAN — **`compile_flags` is a second compile door, and the brief does not say whether it is checked or what happens when it refuses.**
  - The brief promises "**one** compile entry point, `compile_pattern`" and "no function that compiles a pattern without the checks" (criterion 6). Yet the module surface also exports `compile_flags`, and the miner builds `Exclusions` with it.
  - The flag words are user input. They come from the CLI's `--ambiguity-flag` (`tests/test_mining.py:901-902`) and pass through `trial.py:498` (`mining.Exclusions(coa, clearing_accounts, ambiguity_flags, imported)`).
  - The combined pattern `^(?:F1|F2|…)(?!\w)` (`mining.py:266-267`) is an alternation, not an exact literal form. Two cases follow:
    - If `compile_flags` runs the rule-5/6 checks, a long flag list newly fails the 4,096-character limit. A few hundred flags is enough, and that config is valid on `main` today. The failure would be a `RulePatternError` with no position, not the `MiningError` "by position" that the brief says is kept.
    - If it does not run the checks, it is exactly the unchecked door that Q2 removed.
  - The brief should state which case applies. It should also add a criterion that pins it: a large flag list either loads, or fails with a defined error.
- NEEDS-HUMAN — **The miner switch is a second change with no red→green proof, and criterion 6's "mining.py holds no `re.compile` of a key" has no verifier.**
  - In the issue thread, the output is "a short design note (or an amendment…)", and "Rule mining itself (#178)" is listed as out of scope. Triage calls the issue a spike.
  - The brief adds a module plus a rewiring of five call-site groups in `mining.py` (`:233, :267, :376, :407/:479, :512-513`).
  - The only checks on those hunks are:
    - criterion 7, which is green both ways by design;
    - a sentence in criterion 6 that names no test, grep or gate.
  - Do could leave `RuleSet`'s `re.compile(candidate.key)` at `:376` in place and every gate would still pass.
  - Either name a mechanical check, for example a test that reads `inspect.getsource(mining)` and asserts there is no `re.compile(` on a key or `_anchored`, plus a call into `rule_pattern`. Or drop the miner switch to a follow-up, which keeps the bundle to the issue's design-note scope.
- NEEDS-HUMAN — **"Written to fail against v3" is not something any gate checks.**
  - The falsifiability section admits the C4-verify red is shallow ("proves only that the module was absent").
  - It then rests the behavioural proof on criteria 3, 4, 5 and 6 "fail[ing] against v3's code".
  - v3 is not on `main` (`67232fc`), and the gate only reverts this bundle's production hunks. So no deterministic step ever runs these criteria against v3, and the claim cannot be falsified as written.
  - Either have a reviewer run the new test file once against the archived v3 module and record the result in build-notes, or remove the claim.
- NEEDS-HUMAN — **The docs edit touches a second 0005 section, and the ordering note only clears conflicts for §6.1.**
  - Criterion 8 rewrites *Relation to the other proposals* (`0005-beancount-ledger.md:3476`, "**0004 still applies, with one change:**") to say "with two changes".
  - The ordering note argues that #126, #194, #195, #198, #199, #32 and #33 "edit other sections of 0005, so there is no file-section conflict". It checks that only for §6.1.
  - Any of those bundles that also amends how 0004 applies would collide on the same sentence and its "one/two changes" count. Confirm against their briefs.
- NEEDS-HUMAN — **Two criteria assert wall-clock time, and one rests on an engine detail the brief has not shown.**
  - The time assertions are criterion 3 (mean under 1 ms for 100 matches against a 10,000,000-character token) and criterion 5 (under 1 s per 4,000 probe characters). On a loaded or shared CI host these are non-deterministic gates. The margins are generous, but they still depend on the host.
  - Rule 3 claims that "CPython only tries position 0" for a `^`-anchored pattern under `search`, and criterion 3's 70 ns figure depends on that. If the module uses `search`, as rule 3 says, rather than `match`, the empty-flag-set timing relies on the claim.
  - I could not verify it here because Bash was unavailable. Prefer `match` in the implementation, or cite the CPython source or measurement behind the claim.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
