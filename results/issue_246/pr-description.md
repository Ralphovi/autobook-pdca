## Summary
**User impact:** After `trial mine` finds a rule worth adopting, the only way to use it
is to copy it into the rules file by hand. Nothing records that you accepted it, the rule
carries no note that it was mined, and a candidate you rejected is offered again on every
later run. A hand edit can also clash with an editor save or a second run.

This PR adds `autobook rules accept`, which takes back the candidate file you marked up
(`a` accept, `x` reject), appends the accepted rules to your rules file as mined rules and
records every decision, all or nothing. `trial mine` then stops offering what you already
decided.

Reported in [#246](https://github.com/Ralphovi/autobook/issues/246).

## What to look at
- The new command: `autobook rules accept --from FILE --coa FILE [--rules FILE] [--check]`.
  `--check` makes every refusal the real run makes and writes nothing.
- Try it: run `trial mine`, mark one line `a` and one `x`, then run the command. One
  `[[rule]]` with id `mined-<candidate id>` is appended to the rules file. Run `trial mine`
  again: neither line comes back. Run the same command again: it is refused (exit 5) as
  already accepted.
- A bad line (edited score, an id that is not the line's own, a target that is not an open
  account) refuses the whole file with exit 5, its line number and a fixed reason. A rules
  file that is missing, not private or not valid exits 2 with a fixed reason. No message
  quotes a token, memo, account or rule id.
- Where the change can fail: an editor saving the rules file while the command runs,
  Ctrl-C, SIGTERM or SIGHUP. Their behaviour and the few windows that stay open are
  described in chapter 5 and the threat model (chapter 14, section 14.4).

## Root cause
No command took a decision on a mined candidate. `trial mine` only wrote a file, and it
never read staging, so nothing existed to remember an acceptance or a rejection.

## Fix
- `src/autobook/pipeline/rule_accept.py` (new): reads the candidate file as `decide` reads
  the review file, parses it with the existing candidate parser, recomputes each line's id,
  checks targets against `--coa`, then in one staging transaction decides each `a` line
  from the acceptance records read under the lock (refuse, record only, or append). It
  appends one block in one `O_APPEND` write, records the acceptances and rejections, checks
  the file once more, and commits.
- The rules file is only appended to, never rewritten or renamed; a symlinked rules file is
  followed and stays a link. After the write, nothing but `pread` touches the descriptor.
- A failure after the write takes the append back only when the path still names the file
  written to and the file holds exactly the bytes read plus what the write got in. A save
  made after the write is never cut. SIGTERM and SIGHUP are handled like Ctrl-C from just
  before the write until the commit (exit 143 and 129); once a take-back starts, further
  signals are dropped. A rule left behind by a kill is recorded when the same file is run
  again.
- If staging fails after the write and another run has meanwhile recorded some of the
  block's rules, the message tells you to mark `a` only the lines not yet accepted, since
  the unchanged file would be refused as already accepted.
- `staging.py`: schema version 3 adds `rule_acceptances` and `rule_rejections`, additively.
  `open_current` reads version 2 and 3 as they are; `rules accept` upgrades the store in the
  same transaction as its records.
- `trial.py`: `trial mine` suppresses a candidate with an acceptance record, and one whose
  held-out coverage and correct count equal its latest rejection. A store it cannot read
  refuses the run (exit 2) and writes no file.
- `cli.py`, `rules.py` (`loads`, `check_private`), `rule_pattern.py` (equality),
  `handback.py` (the reason is exposed), AGENTS.md, chapters 5 and 14, proposal 0005 §4.2
  and the scanner threat model are updated to match.

Four windows stay open and are named in the docs rather than hidden: a save after the final
check, a save between the take-back's last read and its cut, a kill the command cannot catch
(SIGKILL, power loss, SIGQUIT), and a save between the last check and the write. Where the
last two leave a rules file that does not load, the user fixes or removes its end and runs
the same command again. The writer lock of #38 binds Autobook only, so it does not close
them.

## Verification
- **Claim:** An `a` line becomes exactly one mined rule that loads and classifies as a rule;
  `auto` follows the line's own held-out numbers; an `x` line is remembered and not
  offered again unless its numbers change; accepted candidates are never offered again.
  - **Checked:** `src/autobook/pipeline/rule_accept.py:267-360` (`_plan`, `_rule_text`),
    `src/autobook/pipeline/trial.py` (`_decisions`, `_run_mine`).
  - **Test:** `tests/test_rules_accept.py` (round trip, several `a` lines, rejection
    replay, `auto`, accepted-not-offered) — fails pre-fix (no such subcommand, rejected
    candidates offered again), passes post-fix.
- **Claim:** Any bad line, or a rules file that is missing, not private or not valid,
  refuses cleanly with a fixed reason, and `--check` gives the same exit code and message.
  - **Checked:** `rule_accept.py:218-242` (`_check_lines`), `rule_accept.py:742-756`
    (`_check_named`) and the `_RulesFile.opened` path.
  - **Test:** `tests/test_rules_accept.py` — each refusal asserts exit code, verbatim
    reason, that no token, memo, account or rule id is printed, and that both files are
    byte-identical.
- **Claim:** An editor save, a second run, Ctrl-C, SIGTERM or SIGHUP never leaves an
  acceptance record without its rule, and a save made after the write is never cut.
  - **Checked:** `rule_accept.py:634-665` (`take_back`), `rule_accept.py:436-478`
    (`_settle`, `_told`), `rule_accept.py:373-420` (signal handling and `_commit`).
  - **Test:** `tests/test_rules_accept.py` — saves injected before every call between the
    write and the commit; short writes of several lengths; real signals sent from a
    subprocess at each point; a real `SQLITE_FULL` with a second run recording in the gap.
- **Claim:** With the write count unknown, a user's own unloadable save is not blamed on
  this command, and a store failure overtaken by another run gives the right instruction.
  - **Checked:** `rule_accept.py:694-723` (`_got_in`), `rule_accept.py:152-159`
    (`STAGING_OVERTAKEN`).
  - **Test:** `tests/test_rules_accept.py:2142-2206` and `:1827-1901` — fail against the
    previous writer, pass now.
- **Claim:** Existing behaviour of `decide`, `review-file`, `propose` and `trial mine` on a
  version 2 store is unchanged.
  - **Test:** `tests/test_staging.py`, `tests/test_rule_candidates.py`,
    `tests/test_admission.py` guards.
- The full suite, formatting, lint, type check, typo check and docs check pass.

Fixes #246
