Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5) and **the ledger's other writers** (item 4), both only in specification text. No code changes, and no counterparty-controlled text (memo, payee, IBAN) takes part in the new rule.

**No finding on the threat model's severity scale.** Nothing here needs a human decision from the security side.

What I checked, against `docs/design/specs/review-file/v1.md`:

- **Can the rule get an unapproved or altered booking written? No.** It decides only whether a `-` ends an "unrelated" judgement (`v1.md:1497-1504`). By R5's *Effect*, a judgement creates nothing and changes no status, `matched_entry` or claim. The decide table's outcome for the row is unchanged; only case IDs are added (`v1.md:857`).
- **Can review-file text or a memo forge the protection? No.** The own identity comes from staging and is compared with the `entries` of the stored review record (`v1.md:1500-1503`), not with text echoed in the file. A counterparty controls neither.
- **Does keeping the judgement after the entry is lost let it cover something new? No.** A judgement stays bound to identity, review fingerprint and count (R5, *Where it is recorded*; proposal 0005 `:2053-2061`). An edited entry, a replacement or an extra copy is not covered and defers the closing-balance assertion again. Only putting back the same entries restores coverage, as C213 says (`v1.md:2841`).
- **Does it protect too much? No.** Only lines whose recorded `entries` hold the own identity are protected. C214's second file still ends the judgement on the fee when its `u` is cleared (`v1.md:2842`), and C195's U7 still ends the one on Z.
- **Is L4's refusal of `u` weakened? No.** The diff does not touch L4 (`v1.md:894-924`), and the new text says that L4 still depends on the loaded ledger (`v1.md:1503-1504`).
- **Is a stale file a way round it?** I found none. The rule applies only to a row that is `unverified` under the writer lock, and it does not relax R9's revision check.
- **Privacy:** the entries, amounts and accounts in C213 and C214 are synthetic.

Observation, not a finding:

- `v1.md:1506-1508`: a user who clears a `u` on the own entry's line, meaning to withdraw the judgement, gets exit 0 and nothing is recorded. The patch extends this from C212 (entry still there) to a lost entry. Concrete input: C192's last file with its `u` cleared, saved after T and its copy are deleted (C213). The effect is limited: while the entries are gone the judgement permits nothing, and if they come back it only stops them deferring the closing-balance assertion. No entry is written because of it. The brief declares this extension for sign-off, so I do not raise it again.

Test coverage: the patch ships no executable test, so `C4-verify` is unverifiable (`gate-logs/C4-verify.log`). That is not a security gap today: `decide` still refuses every file that carries a `u` (`src/autobook/pipeline/decide.py:1011-1013`), so it can record no judgement yet. I read C213 and C214 as specification; I did not run them.

<!-- pdca:leaf-complete -->
