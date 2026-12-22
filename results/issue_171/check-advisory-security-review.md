Attacker-reachable inputs touched: the refused statement file's bytes (OFX bodies, sign-on FI ORG/FID, ACCTID, LEDGERBAL, correction markers, nesting depth), read by `_Parse` in `statement_source.py` under the store write transaction (`admission.py:181-205`). The threat model counts this as untrusted input.

Checked against the threat model's "what must hold" items for issuer provenance, bounded scan cost and "never another body's issuer":

- Issuer provenance: the patch sets `signon`/`signed` per top-level body and resets them in the top-level-count path. `_body_ended` then records the issuer by run. A body with no FI gets `(None, None)`. A nested `<OFX>` takes the enclosing body's issuer. The new tests cover the later-body issuer read past the depth limit and the hidden-in-`<X>` case. I found no way for an issuer to cross bodies.
- Merging: `add()` keys an entry by identity, markers and the balance-shape number. `number_of` resolves hash collisions by comparing the balance tuples and probing to the next number, and returns the first-read tuple object. The `kept.closings is closings` shortcut is therefore sound, and two different shapes are never merged. A crafted collision costs at most one balance-by-balance comparison per equal-number pair. The adversarial test covers amounts that hash alike (modulo 2**61-1).
- Cost: the long-currency and long-issuer `_text` interning is bounded by file size. The "first marker only" re-report removes a per-marker cost. The ≤3.13 subprocess test counts `__hash__` and `__eq__` calls with `-I`, uses synthetic data, and does not time anything.
- Hold completeness: nothing is truncated, so no `balance_conflict` or `cash_correction` hold is dropped. The new admission test asserts the holds name only the issuer-B identity.
- Privacy, ledger writes, money and the boundary: no float, ledger write or model path is touched. The test data is synthetic.

No finding. Two residual notes, neither a finding:
- The scan's complexity is now much higher: `scanned()`, `_body_ended`, `_signs_on` and the interning, in a security-critical admission path. The tests are thorough but are example-based. A differential or fuzz check of the new scan against the old one's set of entries (modulo issuer attribution) would add assurance.
- The `PYTHONHASHSEED`-fixed collision caveat is documented in the threat model update. That is a documented known limitation, not new.

<!-- pdca:leaf-complete -->
