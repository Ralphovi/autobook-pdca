# Adversarial review: issue 145, threat-model-onto-0005 (round 7)

Scope: the two points the round-6 sign-off reopened (the hold scan on every rejection, and the no-AI wording in no-AI mode), the red→green evidence, and whether anything else in the diff regressed. Every citation is to `$PDCA_TARGET` (the patched worktree; `git diff` there is byte-identical to `patch.diff`).

## Evidence: attempted to refute, could not

- `.oss-scanner/threat_model.md:11`: I re-ran the deterministic red→green myself. The criterion-2 grep finds **41** hits in `git show HEAD:.oss-scanner/threat_model.md` (red) and **14** in the patched file (green). Every remaining hit falls under (a)–(e):
  - `:11` is (d).
  - `:596-598` and `:878-879` are (b), and they keep the B1 export-half exception.
  - `:678-679` is (a) and (c).
  - `:687-700` and `:777` are (e).
- **C4-verify exit 77** (`gate-logs/C4-verify.log:10`). This is the docs-only UNVERIFIABLE the brief predicts. It is not evidence against the fix.
- **C4-ci** (`gate-logs/C4-ci.log`): green. The docs lint reports 154 links with 0 broken, and the ADR index reports 0 problems.
- **Code claims are accurate.** I checked them against the tree:
  - `paperless.py:13-14` (no redirect, same origin, no proxy variables), `_origin` at `:326`, `PaperlessClient` at `:419`;
  - `trial.py:701` and `:878`;
  - the ruff ban at `pyproject.toml:87-94`;
  - `tests/test_import_boundary.py:3-4,27-41`, which confines `beancount` to `src/autobook/book/`;
  - the `noqa: TID251` waivers at `tests/book/synthetic_book.py:10-11`.

## Round-6 item 1 (every rejection scans for holds): mostly sound, one gap

- `.oss-scanner/threat_model.md:163-183` and the new High at `:851-855` match proposal 0005 §5. I checked these points against `0005-beancount-ledger.md`:
  - The statement's own balance check runs first. If it fails, it raises no hold of its own, but the scan still runs (`:589-592`).
  - A rejected statement is compared on the same day and over admitted coverage alone. A periodless source gets the same-day comparison only (`:567-575`).
  - Identity is resolved against staged identities as well as the configuration (`:575-577`).
  - Every rejection scans every readable statement, and every intact record of a truncated one (`:693-698`).
  - A conflict between two files of a refused run alone raises no hold (`:1418-1422`).
  - A hold against a statement that a periodless source's first call discards is discarded with it (`:621-624`).

  The earlier wording that implied a failed own check means "no hold" overall is gone (`:164-166`, `:197-199`).
- NEEDS-HUMAN [human] — `.oss-scanner/threat_model.md:851-853` (and the scan bullet `:179-181`) leave out 0005's rule for a statement whose source cannot be identified: "A correction whose source cannot be fully identified holds every source it could belong to" (`0005-beancount-ledger.md:788-789`). The rule is missing from the file (no "could belong" or "every source" anywhere). This produces mis-grades in both directions:
  - **A non-conforming patch passes.** A statement is rejected because its account identity "matches more than one source" (`:100`) and carries a `CORRECTFITID`. The patch holds only the first matching source. That is not "raises no hold", so the new High does not catch it, and the second source stays bookable.
  - **A conforming patch is flagged.** A statement's account ID is in neither the configuration nor staging. The correct implementation raises no hold, because no source exists to hold. Read literally, the High's "whatever reason it was rejected for" grades that as High.

  The fix is about two clauses: "…holds every source it could belong to; with no source it could belong to, none". It is tagged `[human]`, not `[impl]`, because the round-6 sign-off said "fix only these two small points, change nothing else" and AGENTS.md's *Definition of done* warns against chasing silence. Whether this low-severity gap is worth another round, or is better declined into a follow-up issue, is the human's call. A builder could fix it in one pass.

## Round-6 item 2 (no-AI sentence scoped to no-AI mode): attempted to refute, could not

- `.oss-scanner/threat_model.md:628-631` and `SECURITY.md:42-46` match word for word: "No-AI mode sends nothing to a model backend. In no-AI mode, the only network connection Autobook opens is to the configured paperless-ngx instance (the read client: `GET` only, bill metadata), and it opens none when no paperless instance is configured."
  - The High at `:873-877` matches it.
  - The definitions at `:632-645` are kept.
  - `SECURITY.md:47-48` adds the AI-mode carve-out. It no longer contradicts a configured backend.
  - This departs from the brief's criterion-6 text "worded exactly like this". The human ordered the change in the round-6 carry-forward (`brief.md:151`), so it is not a finding.
- I tried to break it with sources of connections the sentence does not mention. None holds:
  - **Redirects and proxies:** the code refuses both (`paperless.py:13-15`, `:604`).
  - **`secret-tool` / D-Bus:** a local socket, not a network connection.
  - **Beancount plugins:** carved out explicitly at `:642-645`.

## Regression check

- I looked for collateral changes against the "change nothing else" constraint. I have no `iteration-v6/` patch to diff against, so I cannot prove that nothing outside the two points moved. What I did check holds: the hits outside items 1 and 2 are unchanged in kind, the claims about the tree are accurate, and the gates are green.

**Net:** the red→green evidence holds up, and both round-6 repairs follow 0005. I found one low-severity omission in the new hold-scan text (sources that cannot be identified). Otherwise I could not refute the fix.

<!-- pdca:leaf-complete -->
