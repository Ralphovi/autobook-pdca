# Advisory security review — issue 246 / rules-accept-writer

**Untrusted inputs this diff touches:** counterparty memo and creditor-ID text (threat model *Where untrusted input enters* item 1) that reaches the user's rules file through the candidate file's `match` key (`_toml(line.key)`, `src/autobook/pipeline/rule_accept.py:339`). The candidate file the user hands back is handled like the review file (item 5): its edits are trusted intent, but it echoes memo text. There is also the accidental cause the threat model counts: a crash, a signal or an editor save at the wrong moment around the rules-file append. The ledger is not opened. No model backend, paperless or pack is involved.

## Findings

- NEEDS-HUMAN [impl] — **Low** (the threat model's "Low" tier: no unapproved booking or rule, and the effect is the documented W3 outcome), `src/autobook/pipeline/rule_accept.py:382-383`. **Input:** a SIGINT, SIGTERM or SIGHUP from the user or a supervisor, at the wrong moment. **What goes wrong:** the module contract (`rule_accept.py:37-42`) and chapter 14 promise that a signal is handled as Ctrl-C, with the same take-back, until `COMMIT` has returned or the take-back has finished. That breaks in one case. `COMMIT` fails and leaves the transaction open: `Store.transaction` (`staging.py:577`) runs `COMMIT` outside its `try`. A real way to get there is `SQLITE_BUSY` after the 5 s busy timeout while another process (`trial mine`, `decide --check`) holds a read lock. In that case `signals.settling` is still `False` when control enters `except Exception as failure:`. A signal handled at the bytecode boundary before line 383's `signals.settling = True` makes `_handle` (`:492-496`) raise `Interrupted` *inside* that `except` clause. The sibling `except BaseException` (`:389`) cannot catch it, so `_settle` never runs. The appended block stays in the rules file without a record. `closing(store)` rolls the open transaction back. The CLI prints only `interrupted` (exit 143/129, `cli.py:597-598`), not the `STAGING_LEFT` wording that says a rule may have been left. No rule the user did not mark `a` gets in, and re-running the same candidate file records it (`_plan`'s "file holds it equal" branch). It is still an uncatalogued way into W3, from a signal the module says it catches. **Reproducer (deterministic):** in `tests/test_rules_accept.py`, make the store's `COMMIT` raise `sqlite3.OperationalError("database is locked")` and leave the transaction open (for example, wrap `Store.transaction` so that it skips the real `COMMIT` and raises). Install a `sys.settrace` hook that calls `signal.raise_signal(signal.SIGTERM)` on the `line` event for `rule_accept.py:383`. Assert that the rules file still has its bytes as read; today it keeps the block. **Fix direction:** make sure the handler can never raise once the `with` body has completed. One way: set a flag (for example `signals.committing = True`) as the body's last statement, and have `_handle` record the signal rather than raise while it is set. Run `_settle` on failure, then raise `Interrupted` for the recorded signal. The other way is to set `settling` before control can leave the transaction helper on a failed `COMMIT`.

## Checked, no finding

- **Hostile memo / creditor-ID text → TOML (`rule_accept.py:300-344`).**
  - `json.dumps` escapes `"`, `\` and C0 controls. `_toml` then escapes every `Cc/Cf/Cs/Zl/Zp` character as `\UXXXXXXXX`, which covers DEL, U+2028 and bidi overrides.
  - Each rule is parsed again alone and must give exactly one rule (`:275`). The whole file plus the block must load before anything is written (`:293-296`).
  - Mined keys are `literal_pattern` (`re.escape`), so a memo cannot widen the pattern.
  - `test_a_hostile_memo_adds_one_table_and_matches_only_itself` covers the attacker-reachable case: a quote and newline that try to open a `[[rule]]`, U+2028, U+202E and DEL. The tier-1 creditor-ID key goes through the same `_toml` and has no hostile test of its own. That is not a separate finding.
- **No rule without the user's decision.**
  - Only lines marked `a` are appended.
  - The candidate file is opened through `handback.check`/`read`: private, regular and owned by the user, with the size limit enforced by `review_parser._decode`.
  - The line ID is recomputed from tier, source, sign, key and *mined* target (`:216`).
  - A changed target must be open and not the source account (`:220-223`). An edited target gets `auto = false` and no `held_out` (`:321-337`), so it is never pre-marked.
  - The check value can be recomputed (`rule_candidates._check`), so a user who edits the numbers or bars can make a rule `auto`. That is the user's own trusted edit of a private file. At most it is Low ("misconfiguration the user made"), and this diff introduces no new exposure there. Not filed.
- **Precedence not eroded.** An accepted memo-pattern rule still sits under the ambiguity flag in `rules.classify` (`rules.py:674-675`, `flagged=flagged`). Destination-is-source and clearing accounts are still queued by `_unusable`. `priority` is not written.
- **Writes stay out of the ledger.**
  - Writes go only to the rules file: one `O_APPEND` write on the descriptor that was read. There is no rename or rewrite.
  - `ftruncate` (`:614`) runs only on that descriptor, only back to the original length, and only when the content is exactly `before + added[:written]`. It never cuts bytes beyond what this run wrote, and never cuts another file.
  - `rules.check_private` is enforced on the `fstat` of the opened file (a symbolic link is followed, as `rules.load` already does with the user's own config).
- **Refusals record nothing.** `--check` uses `open_current`, which creates and upgrades nothing. Every refusal inside the transaction rolls back, and the v3 upgrade runs inside that same transaction (`staging.py` `Store.upgrade`). `open_as_is` can leave an empty 0600 store file, which is not a record.
- **Privacy.**
  - `rule_acceptances` and `rule_rejections` hold only digests, counts, bars and timestamps. No token, account or memo is stored.
  - Every error path in `_rules_accept` (`cli.py:573-610`) prints a fixed reason or a line number, `strerror` or an exception type name. `RulesError` text is never passed on.
  - The new test fixtures use synthetic memos and accounts.
- **`trial mine` reading decisions (`trial.py:1195-1259`).** It reads with `open_current` (`mode=rw` URI, never creates) and writes nothing to staging. An unreadable store refuses the run, so decisions are never silently dropped. Hiding accepted and rejected candidates affects only what is offered. It does not affect classification or booking.
- **Gates.** C4 `gate`, `verify` and `testenv-collect` pass (`gate-logs/C4-*.log`). T2 confirms that the threat model and chapter 14 were updated alongside the change.

<!-- pdca:leaf-complete -->
