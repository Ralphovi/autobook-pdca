Attacker-reachable inputs this diff touches: **one, in specification text only**: the review file as handed back (threat model, *Where untrusted input enters*, item 5), namely what `decide` makes of a `-` mark on a candidate line under an `unverified` row. No code, fixture, memo, OFX, paperless or model input is touched. The shipped `decide` keeps no judgement yet and refuses `u` (`src/autobook/pipeline/decide.py:78`, `:1009`), so nothing changes at run time today.

**No finding.** I read the rule as an implementer would and asked whether a hostile or stale file, or a changed ledger, could use it. There is nothing to execute, so all of this is by reading.

- **Forged structure: no finding.** The protected line is chosen from the review record's `entries` and staging's `matched_entry` or proposal ID, not from text in the file (`docs/design/specs/review-file/v1.md:1494-1503`). Memo text echoed in the file therefore cannot make a line count as the own entry's line.
- **Unapproved or double booking: no finding.** The rule only keeps an existing "unrelated" judgement. A judgement creates nothing and changes neither status, match nor claim (`v1.md:1425-1430`). The decide table's outcomes for `unverified` are unchanged; the diff adds case IDs only (`v1.md:857`, `:859`).
- **New coverage: no finding.** A `-` can keep coverage but never add it. L4's text is identical, word for word, to the base (`v1.md:894-924`; I compared the two), so `u` still aborts on every line not entirely covered once the own entry is lost.
- **Kept judgement reaching a different entry: no finding.** Coverage stays bound to identity, fingerprint and count (`v1.md:1437-1439`). An edited entry, or an extra copy, defers the closing-balance assertion again. C213's narration edit and removed `autobook-id` are consistent with this.
- **Closing-balance check: no finding.** Keeping a judgement stops a deferral, so the assertion runs instead of being put off (`docs/design/proposals/draft/0005-beancount-ledger.md:2053-2060`). I found no path where that marks a row applied or skips the read-back.
- **Over-protection of other lines: no finding.** "Every other line of the row follows the rules above" (`v1.md:1504-1505`) still lets a cleared `u` elsewhere end coverage. C195 (U7) and the second half of C214 show it.
- **Cases for the unfriendly path: no finding.** C213 (`v1.md:2836`) and C214 (`v1.md:2837`) cover deletion, edit, removed `autobook-id`, a stale file with its `u` cleared, and a loss in a file that also writes a judgement. The row's own create has no case; the brief already puts that limit to sign-off.

Observation, not a finding: a `u` the user clears on the own entry's line is accepted and withdraws nothing, with no message specified (`v1.md:1503-1504`, C213). It is a trusted edit without effect, but C212 already behaves this way on the base, the brief extends it on purpose, and it changes no booking. It matches no entry on the severity scale.

T2's "no security-relevant path touched" agrees with this reading (`gate-logs/T2-threat-model.log`). I see no need for a threat-model update.

<!-- pdca:leaf-complete -->
