# Advisory security review: issue 246 / rules-accept-writer (iteration 5)

**Attacker-reachable inputs this diff touches:** counterparty memo text (threat model *Where untrusted input enters* item 1). It reaches `rules accept` as the mined token, and from there the candidate line's `key` and the appended `match`. The other inputs are the candidate file as handed back (item 5: the user's edits are trusted, but the file's structure must come from the parser) and the "accident" class (*Who or what causes harm*): an editor saving the rules file mid-call, a concurrent run, Ctrl-C/SIGTERM/SIGHUP, a full disk. The rules file and `--coa` are the user's own (trusted, `$XDG_CONFIG_HOME`).

Grounded on the target checkout with the patch applied. `$PDCA_TARGET` was empty in this sandbox, so I used `./target` (base `769566e` plus the working-tree patch).

## Findings

No finding at any severity. Here is what I checked.

- **Memo text into the rules file (TOML injection or forged rule).** The memo goes through the token, then the candidate `key`, then `_rule_text`. The key is `literal_pattern(token)` (`src/autobook/pipeline/mining.py:523`). It is written through `_toml` (`src/autobook/pipeline/rule_accept.py:303-309`): JSON quoting escapes `"`, `\` and C0 controls, and every Cc/Cf/Cs/Zl/Zp character (`review_file.py:81`) becomes `\UXXXXXXXX`, which also covers DEL, U+2028 and U+202E. Each table is loaded back on its own before anything is written, and so is `before + added` (`rule_accept.py:276-299`). A table that does not parse as exactly one rule is refused with exit 5 and a fixed reason. `id`, `sign`, `source` and `target` go through the same `_toml`. The rule id is `mined-<hash>`, so memo text cannot steer it. The test `tests/test_rules_accept.py:526-553` uses the B5 memos (`'EVIL" }\n[[rule]]\nid = "x'`, U+2028, U+202E, DEL). It asserts one table, `match.pattern == literal_pattern(token)`, no rule `x`, and none of those characters raw in the file. No finding.
- **A mined rule entering without a human `a`.** Only lines whose status is `a` reach `_rule_text` (`rule_accept.py:192`, `:269-286`). Each line's ID is recomputed from tier, source, sign, key and *mined* target, and a mismatch is refused (`:218-220`, `:229-241`). A target the user edited is checked against the open accounts of `--coa` and must not equal the source (`:221-226`). Staging decisions are made again under `BEGIN IMMEDIATE` (`:364-365`). No finding.
- **Abstention erosion (`auto`).** `auto` uses exact arithmetic only. `Fraction` is built from the header's decimal *string* (`rule_candidates.py:113-119`, `:150-156`), and coverage and correct are ints (`rule_accept.py:325-329`). An edited target gets `auto = false` and no `held_out`. The key order (`created-by` right after `id`, `target` last) means no partial table loads with `auto` falling back to its default of `true`. No float path. No finding.
- **Who can read the files.** The rules path is checked with `stat` before the write-open (`rule_accept.py:553`, `:711-725`; this is iteration 5's P3 fix). It is checked again with `fstat` on the descriptor that is read and written (`:728-742`). A FIFO or directory is refused before any `open`, and `O_NONBLOCK` is kept. A new store is created through `_connect`'s private path (0700 directory, 0600 file). No finding.
- **Privacy on stderr.** Every reason on the `rules accept` path is a fixed constant (`rule_accept.py:114-146`), `StoreError` text, `strerror`, or an exception class name (`cli.py` `_rules_accept`). `ContractError` and `TypeError`/`ValueError`/`KeyError` are masked. A `UnicodeEncodeError` is a `ValueError`, so it is masked too. `trial mine`'s new `sqlite3.Error` branch has a fixed text. All staging SQL is parameterised. No finding.
- **Editor saves, crashes and signals (the accident class).**
  - The take-back cuts only an exact `before + added[:w]` while the path still names the descriptor's file, with w taken from the kernel's offset (`rule_accept.py:611-642`). So a save made after the write is not truncated.
  - P2 is fixed. Once the body has finished (`committing`), the handler records the signal and does not raise it (`:385-387`, `:507-515`). `_settle` runs before the held signal is re-raised (`:388-392`).
  - P1 is fixed. `_got_in` no longer uses offset minus the pre-save length (`:671-691`). It only chooses which message the user sees and never decides a cut.
  - W1–W4 match the threat model's own *Known gaps* wording (`.oss-scanner/threat_model.md`, the `rules accept` entry), and the patch does not widen any of them.
  - No finding.
- **Gate evidence.** C4-ci passes, C4-verify is red pre-fix (232/687) and green post-fix, and T2 shows the threat model updated alongside the security-relevant paths. I had no reason to question any gate.

No NEEDS-HUMAN items from the security lens.

<!-- pdca:leaf-complete -->
