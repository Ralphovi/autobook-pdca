Attacker-reachable inputs this diff touches: statement memo text (`raw_memo`, counterparty-written), read by the creditor-ID extractor for mining and the rule engine; the `match.creditor_id` check also applies to the user's rules file and to lines of a candidate file handed back.

**No security finding.** No NEEDS-HUMAN items. The patch only makes the extractor and the miner abstain more.

What I checked:

- **Non-ASCII refusal** (`src/autobook/pipeline/mining.py:166-198`): I enumerated all non-ASCII characters whose `upper()` is pure ASCII (`ß`, `ı`, `ſ`, and the `ﬀ` to `ﬆ` ligatures). The per-character `foreign` flags stay aligned with the upper-cased memo. A tag formed by `ſ` can end a value or count as a purpose tag, but it cannot put a non-ASCII character into an accepted ID. A 2,000,000-character `ß` memo took about 0.26 s, so there is no disproportionate cost. I ran these probes with `sklearn` and its dependencies stubbed, as they are not installed here. For the test suite I rely on `gate-logs/C4-ci.log` and `C4-verify.log`.
- **The threat model's new claim** (`.oss-scanner/threat_model.md:389-400`): "text after `SVWZ+`/`ABWA+`/`ABWE+` never supplies an ID" holds in the code and in my probes, including with a line break inside the tag.
- **German length check against a candidate file mined before this patch** (`src/autobook/pipeline/rule_accept.py:387`, in `_plan`): an accepted line with a glued `DE` ID fails `rules.loads` before anything is written, so it cannot leave an unloadable rules file. An existing rules file holding such an ID is refused whole, with no value quoted. That is fail-closed, and the brief records it as confirmed by the human.
- **Tier-4 seed minimum** (`src/autobook/pipeline/mining.py:537`): each token is judged on its own, so the change can only remove candidates. It does not revise broad rules already accepted into a rules file.
- **Tests:** the hostile cases are covered (non-ASCII values, shifted positions, glued text, a 17-character rules-file ID), not only the friendly path.

Note, not a finding against this diff: a payer who controls `EREF+` or untagged text can still supply a creditor ID where the bank wrote none, and so pick a matching creditor-ID rule. This predates the patch, is out of the brief's scope, and is now stated in the threat model and pinned by a test. The brief says closing it needs its own issue. I saw no issue number for it in the brief or the patch.

<!-- pdca:leaf-complete -->
