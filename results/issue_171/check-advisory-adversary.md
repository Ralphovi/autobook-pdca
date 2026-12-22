# Adversarial review: issue 171 (refusal-scan-cost-and-card-issuers), iteration 4

**Verdict: I could not refute the fix.** I tried the evidence, the issuer fix, the cost fix and the reviewer's claims. Every attempt is listed below. No NEEDS-HUMAN [impl] finding came out of it. The admission-safety sign-off item the brief already flags as §6 by design still stands.

## The evidence

- **The red→green proof holds, and it ran on the production path.** `gate-logs/C4-verify.log`:
  - The red leg ran with the production hunks reverted. 7 of 662 failed.
  - Criterion (b), `tests/test_ofx.py:1866-1891`, failed in a python3.13 subprocess with `1001000 hashes of a closing balance`. That is exactly n²+n at n = 1,000, as the brief predicts.
  - The green leg shows 662 passed and 0 skipped, so (b) ran and was not skipped.
  - The subprocess imports `statement_source` from `Path(_source().__file__).parents[2]` (`tests/test_ofx.py:1872`). That is the same `src` the reverted or patched worktree holds, not a copy.
  - Criterion (a), `tests/test_admission.py:1646-1672`, goes through `world.propose`, so through admission → `read_statements` → `_scan`.
  - The interpreter order in `tests/test_ofx.py:1853-1861` matches the brief: `sys.executable` if it is ≤ 3.13, else which 3.13/3.12/3.11, else skip.
- **Attempted: could (a) pass for the wrong reason?** A wrong fix that gave every body the *last* issuer would still pass (a): body 1 under B matches the admitted −30.00, so it raises no extra hold. That wrong fix is caught by `tests/test_ofx.py:1590` (`_issuers(_body(A)+_body(B)) == [A, B]`) together with the unsigned-body cases at `:1592-1596`. The pair discriminates, so this is not a finding.
- **Observation, not blocking: (b) does not pin that closings are kept.** At `tests/test_ofx.py:1888-1890`, (b) asserts `entries == n` and the hash/eq bounds, but not that each entry still carries its n closing balances. A mutant that dropped closings from the scan would pass (b). That is exactly the "bought by dropping balances" route the brief's invariant forbids. The actual fix does not drop them: my differential runs (below) show scan output identical to the pre-fix code, and `tests/test_ofx.py:1959` (`len(held.closings) == balances`) partly covers this. It is noted as a possible hardening (`assert all(len(s.closings) == n ...)` in the subprocess script), not routed for a rebuild.

## The fix (`src/autobook/pipeline/statement_source.py`)

- **Attempted: single-body behaviour drifting from the pre-fix scan.** I ran the pre-fix module (`git show HEAD:…`) and the patched one side by side on 17,000 generated single-body files: random nesting of statements, accounts, balances, records, sign-on levels and `CORRECTFITID`, with 30-45 levels of `STMTRS`/`X` to drive `_let_go` (`:1030-1046`). That included 2,000 targeted sign-on/`FI` shapes with depth junk inside `FI`. The `Refused.scanned` output was identical in every case, in content and in order.
- **Attempted: an issuer crossing bodies.** I built 8,000 random 2-4-body files (on 3.14, plus 1,000 on python3.13). They mixed card and bank statements, an `FI` placed before or after the statements or missing, depth junk inside `FI`, and statements nested 30-42 deep. The oracle was each body scanned alone by the *pre-fix* code, then the results merged. The new multi-body scan matched it in every case. I found no case where `_signs_on` (`:917-927`), the `names[-1] == signon_at` test in `leaf` (`:944-951`) or the `bounds`/`issuers` run lookup in `scanned` (`:1293-1300`) mis-attributes an issuer.
- **Attempted: a shared entry read again under another issuer (`scanned`, `:1301-1312`).** The case was [E(A), E(B), E(A)] across bodies. The "kept, to be read again" branch only looks at `entries[slot+1]`, so the same object at non-adjacent slots would find its `accounts` list already popped. The only thing that can create such a gap is a re-report via `_count_marker` (`:821-836`) of a middle slot. That middle slot is nested in, and in the same body as, the later slot, and its re-report has the same accounts and closings with `markers=True`. Even if it happened, it would only drop a `markers=False` twin of an entry that is still reported, so no hold is lost. I could not build an input that reaches it: a marker after the inner statement closes lands in a let-go level with a statement open around it, and so counts as `loose` (`:814-815`). Not a finding.
- **Attempted: the `_count_marker` early return (`:828-829`) losing an account or balance read after the first marker.** `_let_go` (`:1036-1046`) only lets go of a statement once every level kept above it belongs to an inner statement, and anything opened under a let-go statement gets `found=None` (`:982`). So nothing more is collected for it. The differential fuzz with deep `STMTRS` chains agrees. Not a finding.
- **Attempted: super-linear cost on 3.11, 3.12 and 3.13.** I counted `EodBalance.__hash__`/`__eq__` calls and timed sizes from 2k to 32k on the following inputs:
  - the brief's n×n file;
  - √n bodies alternating issuer, each holding an identical card statement with √n accounts and √n balances (shared entries read again);
  - √n identical card statements with √n accounts each;
  - bodies with 2,000-character common-prefix ORGs;
  - n repeats of a 200-character ACCTID.

  Every one grew linearly. For example, the n×n file had 32,000 hashes and 0 eq calls at n = 32k, in 0.46 s on 3.13. Shapes are numbered by SipHash of their bytes, so amounts that hash alike do not cluster (`number_of`, `:1257-1267`).
- **Attempted: an `array('q')` overflow in `number_of`.** Amounts are bounded to int64 by `_cents` (`_CENTS_MIN/_MAX`, `:203-204`), and `hash()` fits in a `q`. Not a finding.

## The verdict

- **Claim checked: "admission.py needs no edits" and "Scanned unchanged".** Both hold: the diff does not touch `admission.py`, and `Scanned` is unchanged. The `T2-threat-model` claim (`.oss-scanner/threat_model.md:138-141,172-181`) describes the as-built behaviour. Its caveat about a fixed `PYTHONHASHSEED` is the same known residual the file already records for tag names. It is not new debt the patch hides.
- **Nothing I could fault in the reviewer's pass.** C4-ci (2923 passed), C4-verify (red 7 → green 662, with (b) not skipped), and testenv-collect all show real evidence. T4 is deferred until publish, as it should be.

Attempted to refute: the red→green evidence, whether (a) and (b) discriminate, single-body equivalence, cross-body issuer leakage, shared-entry re-reads, the marker short-circuit, linear cost on 3.11 to 3.13, and int64 packing. I could not refute any of them.

<!-- pdca:leaf-complete -->
