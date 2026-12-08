# Advisory security review: issue 145 / threat-model-onto-0005

**Attacker-reachable inputs this diff touches: none.** The patch changes only `.oss-scanner/threat_model.md` and `SECURITY.md:42-46`. It changes no code path, so no OFX file, memo, review file, paperless response, model output or rule pack reaches any changed line. It does rewrite the rubric that every later `security-review` uses for grading. So I also checked whether the rewrite weakens any property or misstates code a future grade will depend on.

## What I checked (no finding)

- **The no-AI invariant matches the code.** I checked `.oss-scanner/threat_model.md:429-438` and `:608-609`, plus `SECURITY.md:42-46`. The only module in `src/` that imports a network library is `src/autobook/pipeline/paperless.py`. Its docstring at `paperless.py:10-15` says it connects only to the configured scheme, host and port, with no redirects and no proxy variables. `_origin` is at `paperless.py:326`. `PaperlessClient` is at `paperless.py:419` (the class line, not `__init__`; close enough to find). Its only caller is the linkage backtest, which builds it from `--paperless-url` (`trial.py:701`, `:878`). With no paperless URL configured, no connection opens, so the new statement holds for the code as built. The High item "no-AI mode makes a network connection" is now narrower: a connection to the configured paperless instance is allowed. That narrowing moves a trust boundary, but the brief records the human's decision at Plan (option *a*), so I don't raise it as a finding. `SECURITY.md` and the threat model state the no-AI rule in the same words.
- **The import-boundary text matches the tree.** `.oss-scanner/threat_model.md:408-412` and `:490-493` carry the B1 export-half `gnucash` exception (`AGENTS.md`, *ledger-package boundary*). They cite `pyproject.toml:87-94` (the ruff bans on `gnucash` and `ofxstatement`, confirmed) and `tests/book/synthetic_book.py:10-11` (the `noqa: TID251` waivers, confirmed). Removing these bans is still graded a finding, so this protection is not weakened.
- **The severity scale is not weakened** compared with `AGENTS.md`'s hard rules and the review rubric:
  - Critical still covers an unapproved or altered entry, a write outside the owned file, a non-transaction directive, and personal data leaving the machine. It now also covers a token off the allowlist and a line taken from anything but the OFX file (`:570-581`).
  - A refusal that changes a ledger file is High (`:596-598`). Only staging-side extras are Medium (`:623-626`).
  - The journal-recovery exception matches `AGENTS.md`'s *Preflight before decisions*. It is limited to rows approved for the interrupted batch (`:308-310`), so it does not open a path to an unapproved booking.
- **Privacy and process rules:**
  - Redaction at the adapter, account indices for a remote backend, and the staging limits on paperless data are all kept (`:413-422`).
  - "Starts no program but `secret-tool lookup`" is now High, with `gpg` named (`:612-613`). That is stricter than before.
- **The GnuCash-era leftovers are marked "historical, do not extend".** `:478-489` names all six `book/` stubs and the `staging.py` docstring. A future patch that extends one on its old terms is flagged, which closes the earlier mis-grade risk.
- **Test coverage:** this is a docs-only patch, so no attacker-reachable test is expected. C4-verify is UNVERIFIABLE (exit 77) by design. C4-ci passed (`gate-logs/C4-ci.log`: typos and docs succeeded).

No security finding: no changed line sits on a path an attacker can reach, and the rewritten rubric does not loosen any property `AGENTS.md` requires, apart from the no-AI change the human decided at Plan.
<!-- pdca:leaf-complete -->
