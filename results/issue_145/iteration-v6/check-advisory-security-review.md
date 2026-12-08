# Advisory security review: issue 145 / threat-model-onto-0005

**Attacker-reachable inputs this diff touches: none.** The patch changes only
`.oss-scanner/threat_model.md` and `SECURITY.md`. It changes no code, test, fixture,
dependency or config. No statement line, memo, review-file edit, paperless response,
model output or rule pack reaches a changed line, so there is nothing to exploit.

The patch rewrites the rubric that this review and later reviews grade against, so I
checked that it doesn't quietly weaken any property or severity rating.

- **Cited code is accurate.** I checked every `path:line` in the new text against
  `$PDCA_TARGET` (base 80f10c1):
  - `src/autobook/book/reader.py:37-38`: plugins are the user's own configuration and
    the reader adds none.
  - `src/autobook/pipeline/paperless.py:13-14`, `:326` (`_origin`) and `:419`
    (`PaperlessClient`): the client connects only to the configured origin.
  - `src/autobook/pipeline/trial.py:701`, `:878`: `--paperless-url` is the only place a
    client gets built.
  - `pyproject.toml:87-94`: the `gnucash` and `ofxstatement` bans.
  - `tests/book/synthetic_book.py:10-11`: the `noqa: TID251` waivers.
  - `tests/test_import_boundary.py`: exists.

  No finding.
- **Trust boundaries match the design.** I compared each changed boundary with chapter
  14 and proposal 0005:
  - The new "plugin the main file names is trusted; a program or connection it opens at
    load is not a finding" exemption (threat_model.md *Where untrusted input enters*
    item 4, and the High bullets on no-AI mode and starting programs) matches chapter 14
    `docs/design/architecture/14-threat-model.md:54-55` ("Trusted, but concurrent") and
    `:97`.
  - The guards against `gpg` for an encrypted include, `insert_pythonpath` and the
    pickle cache are kept, and are still rated High when a program is started.
  - Making the review file's location the driver's job matches chapter 14 `:105` and
    `:161`.

  No finding.
- **Removed severity entries are replaced or no longer apply.** The entries removed
  were:
  - `SESSION_BREAK_LOCK` / live session;
  - review file or download left readable;
  - scheduled-transaction creation;
  - Imbalance;
  - "FITID collision drops a real transaction without a warning" (Medium);
  - "a refusal blocks GnuCash".

  Each one either names a GnuCash mechanism that no longer exists, or has a stricter
  replacement in the new text:
  - compare-before-replace, the checked exchange and the writer lock (High);
  - the exchange keeping file modes and ACLs, and staging and the journal being private
    (High);
  - an explicit amount on every posting and an exact sum (High);
  - bank-ID dedup that rejects a missing, duplicate or conflicting ID, with synthesised
    IDs not trusted (proposal 0005 §5, lines 685-771) (High);
  - a refusal that blocks bookkeeping (Medium).

  One case remains: a bank that reuses an FITID for a different line with the same
  date, amount and currency in a later statement is treated as a repeat. That is the
  design's stated trust in IDs the configuration declares bank-supplied (proposal 0005
  §5), not something this patch weakens. No finding.
- **SECURITY.md:39-48**: the no-AI / no-network statement is reworded to "nothing to a
  model backend; the only connection is to the configured paperless instance (`GET`
  only)". This matches the built client (`paperless.py:10-16`). It is more precise than
  "the no-network path", not looser. No finding.
- **Tests and gates.** No test is expected for a docs-only change. `C4-verify` is
  `unverifiable` because the patch ships no test, which is correct here. `C4-ci`
  (including the docs lint) passes, and `T2-threat-model` passes.

No security finding. Nothing needs a human decision from this review.

<!-- pdca:leaf-complete -->
