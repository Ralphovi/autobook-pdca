# Security review (advisory): rules-accept-writer

**Attacker-reachable inputs this diff touches:** counterparty memo text (threat model, *Where untrusted input enters*, item 1). It reaches `rules accept` as the candidate `match` column, a JSON-quoted token or creditor ID covered by the line's check value. From there it goes into the TOML text appended to the user's rules file. The other inputs are trusted under the threat model's *Trusted* list or are accident causes: the candidate file as handed back (the user's own edits, structure from the parser), the user's rules file, `--coa`, the staging store, and an editor saving the rules file concurrently ("accident" / "the ledger's other writers" class).

## Findings

None. I found no Critical, High or lower finding that this diff introduces. What I checked:

- **Memo text forging a rule (TOML injection).** `src/autobook/pipeline/rule_accept.py:210-216` (`_toml`) writes every value through `json.dumps(ensure_ascii=False)` and replaces `Cc/Cf/Cs/Zl/Zp` characters with `\UXXXXXXXX` (`review_file.py:81`). That covers DEL, U+2028 and U+202E. A lone surrogate is already refused at parse (`rule_candidates.py:389`). I traced three further guards:
  - Each rule's text is loaded on its own and must yield exactly one rule (`rule_accept.py:187`, `(rule,) = ...`).
  - The full `before + added` is reloaded before anything is opened for writing (`:203-206`).
  - The `match` column is covered by the check value (`rule_candidates.py:377-383`), and mining builds it as `literal_pattern(token)` (`mining.py:523`). So an accepted pattern stays a `re.escape`d literal, and memo text cannot widen it.

  `tests/test_rules_accept.py:480-507` drives a memo of `EVIL" }\n[[rule]]\nid = "x` plus DEL, U+2028 and U+202E memos through `trial mine` and `rules accept`. It asserts that exactly one table is added, that the pattern equals `literal_pattern(token)`, that no rule `x` exists, and that no raw invisible character lands in the file. The test covers the hostile path, not only the friendly one.
- **A rule reaching the file without the user's decision.** Only lines whose parsed status is `a` are appended (`rule_accept.py:100`). Any bad line refuses the whole file before a store or descriptor is opened: the parser, `_check_targets` at `:133-148`, and `_additions` at `:170-207`. A candidate that already has an acceptance record is refused under `BEGIN IMMEDIATE` (`:115`, `:250-255`), so a saved offer cannot be replayed.
- **Abstention erosion via `auto`.** `auto` is computed in exact arithmetic with `Fraction(bars.min_precision)` and integer counts (`:227-231`), so no float is involved. It comes from the line's own check-covered held-out numbers. It is forced to `false` when the target was edited (`:226-228`) and when there are no held-out rows (because `min_held_out` applies). Flag precedence is unchanged because tiers are not reordered.
- **Rules file and staging falling out of step, and loss of a user edit.** The rules file is opened `O_APPEND|O_NONBLOCK` and checked with `fstat` for owner and mode (`:299-313`). It is never renamed or re-serialised. Its content and inode identity are re-checked before the write, right after it and before COMMIT (`:323-341`, `_holds` uses `pread` followed by `samestat`).
  - A save that landed before the write keeps its bytes. Only the command's own tail is cut, and only when the size equals the descriptor offset and the tail bytes match (`:349-362`).
  - The take-back truncates only when the path still names the descriptor's file and that file holds exactly `before + added` (`:343-347`).
  - `has_written` uses the kernel offset, not bookkeeping after the write (`:318-321`), which closes v1's `_written` race.
  - `_settle` re-reads the acceptance records under a new `BEGIN IMMEDIATE` before any take-back (`:286-288`).
  - The residual window (a save between the take-back's last check and `ftruncate`, before #38) is the one the brief carves out. The diff records it in chapter 14 §14.4 and in `.oss-scanner/threat_model.md`, so it is a declared gap and not a finding.
- **Privacy on stderr.** Every refusal is a fixed string (`rule_accept.py:67-84`; `cli.py` `_rules_accept`). `RulesError` and `ContractError` text is dropped (`rule_accept.py:162-167`; `cli.py` `except ContractError`). `StoreError` carries only `strerror`. The test harness asserts exact messages and checks each one against `SECRETS` (`tests/test_rules_accept.py:339-344`). Nothing here reaches a model backend, a pack or a fixture drawn from real data, and the fixtures are synthetic.
- **Staging and schema.** v3 is additive, with parameterised SQL only (`staging.py` `record_acceptance` and `record_rejection`). `open_as_is` reuses the private-creation path (`0700`/`0600`, `_connect`). `open_current` now also returns v2 stores, and it creates and upgrades nothing. `trial mine` only reads rejections (`trial.py` `_rejections`).
- **Ledger boundary.** `rules accept` opens no ledger, imports no `beancount`, starts no program and writes no ledger file.
- **Resource use.** The candidate file is read through `handback.read` with the review file's size cap. The rules file is re-read whole by `pread`, which is proportional to a file that `rules.load` already reads whole.

## Not raised, with the reason

- The candidate line's check value is an unkeyed SHA-256, so the user can forge it. That belongs to child-1's format, which the brief consumes as is, and the user's own edits are trusted intent under the threat model. Out of this diff's scope.
- The rules path follows a symbolic link (`O_NOFOLLOW` is not used). The rules file is trusted user config, `check_private` runs on the opened file, and `rules.load` already behaved this way. Code running as the user is out of scope.

<!-- pdca:leaf-complete -->
