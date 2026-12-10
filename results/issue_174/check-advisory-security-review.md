# Security review (advisory) — issue 174 / balance-chain-test-hashseed-flake

Attacker-reachable inputs touched: **none.** This is a test-only patch: one assertion in `tests/test_balance_chain.py`, no change under `src/`.

**Verdict: no attacker-reachable input touched, no finding.**

- I read the rubric at `$PDCA_TARGET/.oss-scanner/threat_model.md` ("Where untrusted input enters", which covers statement files, the review file, memo text, paperless documents and metadata, model output and config). None of these reaches the changed lines. The change replaces the `sorted(..., key=str)` comparison with a local `canonical()` helper at `tests/test_balance_chain.py:321-329`. That helper sorts `(kind, raiser, sorted(named))` tuples. Its only inputs are the test's own synthetic statements (built by `st(...)`/`line(...)`) and rows the test itself reads back from `correction_holds` through `holds()` at `tests/test_balance_chain.py:97-102`.
- Privacy and fixtures: the patch adds no fixture and no data. The checksums it compares come from synthetic in-test statements, so no real memo, IBAN, document or correspondent name appears.
- "What must hold" properties: hold recording is the production behaviour under test, and the patch doesn't touch it. It also doesn't weaken the test's protection of it. `sorted()` keeps duplicates and the list length, so a missing, extra or duplicated hold still fails the `==`. Turning each set into a sorted list still catches a hold that names a different set of statements (for example `rest_of_march` in place of `april`). The test's guard on the statement-admission/hold path is as strict as before, and now gives the same verdict on every hash seed.
- Shared helpers: `holds()`/`conflict()` at `tests/test_balance_chain.py:97-106` are unchanged. The other call sites (the membership test at `:226` and the projection at `:583`) are unaffected.
- Gates: `T2-threat-model` reports "no security-relevant path touched", which matches what I found. `C4-verify` is UNVERIFIABLE (exit 77) by design for a test-only patch, as the brief says. That is a harness property, not a security finding, so I don't raise it here.

Nothing to raise. No NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->
