# Adversarial review — issue 171 (refusal-scan-cost-and-card-issuers)

Lines are cited on the patched target at `$PDCA_TARGET` (`target/`). Probes ran in this cwd with
`python3.13 -I -B` and `python3.11 -I -B`, with `target/src` on `sys.path` (`probe.py`, `probe2.py`).

## Evidence: attempted to refute it, and could not

- `gate-logs/C4-verify.log` shows all seven new tests red with the production hunks reverted, and green with them in place.
  - Criterion (b), `tests/test_ofx.py:1915-1940`, really **ran**: it was not skipped. Its red leg fails on `1001000 hashes … for 1000 + 1000`, which is the brief's n²+n for unfixed 3.13. The 3.14 venv found `python3.13` with `which`.
  - My own run on the fixed tree gives **2000** calls on both 3.13 and 3.11. The bound is 8000. All 1000 entries are kept, each with all 1000 closings.
  - The subprocess imports the production module from the worktree, not a copy. It counts `EodBalance.__hash__` through `read_statements`, so the production path is what it measures.
  - Criterion (a), `tests/test_admission.py:2758-2787`, failed red with the pre-fix merge onto issuer A. That is the defect, not an incidental failure. Its "no issuer-A hold" assertion is meaningful, because pre-fix the hold landed on issuer A.
- I tried to break the de-duplication in `scanned()` (`src/autobook/pipeline/statement_source.py:1165-1210`) and could not:
  - Two `Scanned` values compare equal exactly when they have the same identity, the same markers and the same `shapes` number. The closings tuple is the first equal tuple, from the `setdefault` at `:1202`, so the `is` check at `:1185` is sound.
  - Output order is still insertion order.
  - `Scanned` is unchanged (`:414-420`), and `admission.py` is not edited.
- I tried to make the scan quadratic another way and could not:
  - I tried alternating issuers across bodies that repeat one shared entry, and many statements that share one closings tuple.
  - Each re-read of an entry costs O(accounts + closings) of that body's own text, so the cost stays linear in the file.
  - `admission._scan` and `_scan_covered` never hash a `Scanned` (`admission.py:441-457`, `:501`).
- I tried to break the issuer fix in shallow files and could not.
  - On 3.11, A+B, A+B+A, A+A+B and B+A+B+A all give the right issuer per body.
  - The iteration-1 nested-`OFX` escape is closed: `top` is only set when `not hidden`, at `:911-915`.

## Refutation that landed

- NEEDS-HUMAN [human] — **When a body after the first nests past the depth limit, its cards still lose their own issuer.** This breaks invariant (2) and the threat-model sentence the patch adds (`.oss-scanner/threat_model.md:138-140`: "each statement from the first sign-on of the top-level `OFX` it stands in").
  - **Cause.** `src/autobook/pipeline/statement_source.py:943-947` (`signon = here.path > 0 and self.tops == 1`) makes the sign-on path of bodies 2+ (`OFX`, `SONRS`, `FI`) levels that the scan does not read. `_let_go` (`:950-963`) then lets go of those levels first.
  - **Concrete case.** `deep = <OFX>` + 39×`<CCSTMTRS>` + `<CCACCTFROM><ACCTID>CARD-0001</CCACCTFROM>` + 39×`</CCSTMTRS>` + `sign_on("ISSUER B","2222")` + `</OFX>`.
    - `HEADER + deep` (the first body) scans the card as `("ISSUER B","2222")`.
    - `b.ofx(CARD, org="ISSUER A", fid="1111") + deep` (the second body) scans it as `(None, None)`.
  - **Second variant.** Put the statements inside the second body's `FI`, after `<ORG>`. The card is then scanned as `("ISSUER B", None)`, and the `FID` is lost.
  - **Effect.** Each identity maps to no configured card source (`admission.py:463-471`). A `balance_conflict` against issuer B's admitted statement is missed, and the `cash_correction` hold sits on an identity that is in no source.
  - **Not a regression.** Before the fix this card got issuer A, which is worse. The fix still leaves the corner it targets incomplete.
  - **Why it needs a human.** This is the deliberate trade-off that resolved the iteration-1 "bodies 2+ drop closings past the depth limit" finding. If bodies 2+ read their sign-on levels again, `_let_go` changes and closings drop again. A human must choose:
    - accept "issuer best-effort past the depth limit in bodies 2+", and narrow the threat-model sentence to match, or
    - require a let-go policy that keeps both the issuer and the scanned values.

## Gate claims

- `check-gates.json`: C4-ci ran only the `test-3.14` session (`gate-logs/C4-ci.log:31-37`).
  - The new issuer and depth tests have not run in-process on 3.11–3.13. The other interpreters here have no pytest, so I could not run them.
  - My 3.11 probes of the same issuer cases agree with the tests.
  - The brief already delegates this to the CI matrix as extra evidence, so this is not a refutation.

<!-- pdca:leaf-complete -->
