Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5), and **ledger edits by other writers** (item 4). The diff changes specification text only (`docs/design/specs/review-file/v1.md`); no code path changes, so every finding is about what #299 will build from this text.

## Findings

- NEEDS-HUMAN [impl] — **Low** (the outcome, a line booked twice, is on the High scale; rated down because the user must type the `a` themselves on a line that shows the entry, and the window closes with the version gate). `docs/design/specs/review-file/v1.md:1077-1084`: G3 says that when an older review replaces a later confirm "nothing is booked twice", because `apply` queues the create "where the ledger no longer has" the fingerprints the review showed. That argument covers only an offer that came from an *edit of the entry* (C234). It does not cover the other ground this patch adds itself, an offer that came from the *configuration* (C231), where the entry and its fingerprint never change.
  - **Input and who controls it:** a stale saved review file, handed back by the user or the driver, and the user's source configuration.
  - **Concrete case (synthetic):** C231's rows. The user adds GBP to the currencies listed for `Aktiva:Bank:Tagesgeld`. Review A is written: H's line has `fx_offered` `true`. The user removes GBP again. Review B names H in `held_match` with `search`, and is saved with `a` (a confirm). Review A is then saved with `a` on `f1a2b3`. No `propose` runs, so the revision is unchanged (R9 does not refuse), H resolves (G4 does not refuse), and G3's exception applies.
  - **What goes wrong:** the confirm becomes an approved create bound to H with its unchanged fingerprint. At `apply` the candidate set equals the set shown (0005 §10.3 step 3, `docs/design/proposals/draft/0005-beancount-ledger.md:1887`), so the row is not queued and the −200,00 EUR line is booked beside H. The closing-balance assertion can still catch it, but not where it is deferred or no balance is stated.
  - **What does protect it:** the version gate, since a configuration change changes the version tuple (`0005-beancount-ledger.md:1272-1273`, `:1763-1772`, exit 3). The text does not say so, and the gate is not built: `v1.md:1578-1582` leaves `version_tuple` `NULL` until #46.
  - **Fix:** limit the "nothing is booked twice" sentence to an offer that came from an edit of the entry. For an offer that came from the configuration, say that the version gate refuses the older review (exit 3), and that until #46 only the user's own `a` stands behind the create. A case beside C234 would pin it.

## Checked, no finding

- **No approval the user did not give.** The row stays `?` under every status (`v1.md:1283-1304`), and the patch now gives the right reason: a pre-marked `a` there would book something. A file saved unchanged records no create (C230).
- **Nothing in the file can forge the exception.** `fx_offered`, `entries` and `matched_entry` come from the review record and staging (`v1.md:616-617`, `:1057-1061`). Memo or narration text echoed on a line has no influence on it.
- **The exception fails closed.** No kind-`m` line with the recorded identity, or one such line that is not offered, still exits 5 (C232, C233). A `search` match recorded since on an entry the older review did not show as an offer is refused too. A re-proposed row exits 3 (R9).
- **The other guards stay.** G4 (lost match), L1, C107's bar on a possible FX leg, and the no-create offers (R6) are all stated as unaffected (`v1.md:1068-1075`).
- **Copied `autobook-id`.** Every copy shown is in the create's baseline (C233), so an entry added or changed later queues the row at `apply`.
- **C234 as written holds.** Undoing the edit of G changes its review fingerprint, so `apply` queues the row.
- **The code is stricter than the text, not looser.** `src/autobook/pipeline/decide.py:303-305` still refuses this create, and decisions on candidate lines are refused at `:715`. Open question 57 says so and names #299.
- **Privacy.** The new cases use synthetic accounts, amounts and row IDs; no IBAN, real memo or credential.
- **Tests.** The patch ships none, and C4-verify is `unverifiable`, as the brief expects for a docs-only change. The refusing cases (C232, C233's third part) are specified next to the accepting ones. I ran nothing: `apply` and the exception are not built, so the finding rests on reading the specification.

Whether an older review may replace a later confirm at all is the brief's own open question 2, already before the human at sign-off; it is not raised again here.

<!-- pdca:leaf-complete -->
