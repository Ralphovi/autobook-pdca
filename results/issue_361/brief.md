# Brief — issue 361 / rules-read-under-the-staging-lock

> The Plan artifact. Do reads ONLY this file. Line numbers are on `main` at `7d10819`.

- **Slug:** rules-read-under-the-staging-lock
- **Defect:** `autobook propose` reads the rules file before it takes the staging lock (`src/autobook/cli.py:502`, the transaction begins at `:555`) and never looks at it again. `autobook rules accept` appends its rules inside its own staging transaction and takes them back if the call fails. A `propose` that read the file in between, and then waited for the lock, classifies by a rule that was never accepted. It misses in the same way a rule accepted while it waited. Reproduced on `main`: with the file changed between the read and the transaction, the row is staged `create` with the vanished rule's ID and account.
- **Success criterion:** Through `autobook propose`, on synthetic data:
  1. The rules file loses a rule after `propose` first read it and before its staging transaction begins. No row is staged with that rule's ID or account, and the stored `classifier_version` is that of the file as it stands under the lock.
  2. The same where the file gains a rule in that time: the row is decided by it.
  3. The file is malformed, or no longer private, when it is read under the lock: exit 2 with the reason `propose` gives for such a file today. No statement, row, hold or owned-file binding is recorded. That `open_store` has by then made or upgraded the store stands.
  4. A file that is refused at the first read still leaves the store untouched: not made, not upgraded.
  5. As 3, with a ledger that does not load either: the reason given is that of the rules file, and no load error is shown.
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker, one process). The test wraps `staging.Store.transaction` (`staging.py:825`) and changes the rules file on entry, after `BEGIN IMMEDIATE` has succeeded and before the body runs. Run so on `main`: exit 0, and the row is `create` with the vanished rule's ID. Changing the file when `staging.open_store` is called is not enough: a second read between that call and the transaction, without the lock, would pass. Reverting the production hunk makes 1 to 3 and 5 fail. Case 4 is a guard and passes on both legs. A test with two processes is not needed.
- **Invariant to restore:** Everything one `propose` stages is decided by one content of the rules file, read while that call holds the staging lock. No `rules accept` that still holds its transaction can then be half done. Sources: `src/autobook/pipeline/rule_accept.py:8-24` (the order of `rules accept`: records, append and take-back under one staging transaction); AGENTS.md, *Hard rules*, *A refusal writes nothing*.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 289, 355, 364, 370, 373, 375
- **Ordering note:** Shares `cli.py` with 289, 355 and 375, `disposition.py` with 364 and 373, and ch.5 with all but 289. Nothing here builds on another bundle.
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:** Which content of the rules file a `propose` call uses, and what the call does when that content cannot be used. / out of scope: a `rules accept` that is killed and leaves its block in the file (its window W3), or an editor's save in the middle of a `propose` (no lock binds it); a `rules accept` whose transaction SQLite itself ended, on a full disk, which gives the lock up with its block still in the file until it takes the lock again for the take-back (`rule_accept.py:651-677`), so a `propose` in that gap can still read the block; the normaliser profiles, which are not read again; the order inside `rules accept`; `trial mine` and `trial backtest`; the writer lock (#38); the version gate (#46).
- **Repro instruction:** In the world of `tests/test_propose_classify.py`: write a rules file with a rule for a line, wrap `staging.Store.transaction` so that it rewrites the file without the rule once the transaction has begun, run `propose`. The row is `create` with the rule's account. A second `propose` gives `queue`, "no-match".
- **External dependencies:** none
- **Test file:** tests/test_propose_classify.py
- **Citations expected:** Do must cite path:line on the target branch for every change. The peer is `rules accept`, for its two stages only: it refuses early on a first read and decides again under the lock (`src/autobook/pipeline/rule_accept.py:269-296`, `:562-590`). Do not copy what it does with a rules file that changed in between: it refuses, and this brief reloads.
- **Prior-art check (triage cycles):** Searched by path (`cli.py`, `disposition.py`, `rule_accept.py`): the early read came with #232 / the disposition step, the append with #325 (whose review found this). No open PR and no closed unmerged PR in the repository.
- **Disposition hint:** likely-fix

## Decided at Plan

- **Reload, do not refuse.** The issue allows either. Refusing would make a harmless race the user's problem, and the statement would have to be handed over again. So the call goes on with the content it reads under the lock.
- **The early read stays.** It is what leaves the store unmade and unupgraded on a refused file (`cli.py:500-503`).
- **The second read comes first in the transaction**, at the latest before `_read_ledger` (`cli.py:558`). A bad rules file is then told before the ledger's plugins run, and no ledger error hides it (case 5).
- **Only the rules file is read again.** `load_inputs` reads the rules and the normaliser profiles together (`disposition.py:262-281`). No Autobook command writes the profiles, so nothing half done can be read there. The profiles and `normaliser_version` stay those of the early read.

## Notes for Do

- `classifier_version` holds a digest of the rules bytes (`disposition.py:295-307`). The rules used and the digest stored must come from the same read.
- The handler around `_admit` (`cli.py:511-521`) does not catch `disposition.InputError` today. Raised inside the transaction, it must roll back and exit 2.
- `CLASSIFIER_VERSION` (`disposition.py:162`) does not change: the same input gives the same decision.
- Update what the documents say of the order: ch.5, *Inputs, read before the staging store is opened* (`05-building-block-view.md:1607`), the `propose` description (`:3153`) and its exit codes (`:3190-3197`, where "not where the configuration, the rules file or a profile is refused" holds for the early read only), the module docstring of `disposition.py` (`:9-10`), the comment at `cli.py:500-501`, the threat model (`.oss-scanner/threat_model.md:649`), and ch.14, the row on `rules accept` leaving the rules file and staging out of step (`14-threat-model.md:81`). None of them may say that the race is closed altogether: the full-disk gap under *Scope* stays.

Plan-review response: all seven findings accepted. The test now changes the file after `BEGIN IMMEDIATE` (run on `main`, red). The full-disk gap is named as out of scope, and the invariant no longer claims it. Case 3 leaves out the store's creation or upgrade, and the exit-code text of ch.5 is on the list. Only the rules file is read again, first in the transaction (new case 5). The peer is cited for its two stages only. The C16 source is dropped: it is an entry of the harness catalogue about the review file and does not carry this invariant.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a draft PR
MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be marked ready before
sign-off accepts.
