# Advisory security review — issue 145 / threat-model-onto-0005

**Attacker-reachable inputs this diff touches: none.** The patch only changes two documents, `.oss-scanner/threat_model.md` and `SECURITY.md:42-48`. No code path that reads an OFX file, the review file, ledger files, paperless responses, model output or rule packs is changed (`patch.diff` has only these two `diff --git` headers). No statement line, memo, review-file edit or crash point can behave differently after this patch.

This file is the rubric every later security review is graded against. So I also checked whether the rewrite **weakens a security property** that a later review would depend on. I found none.

## What I checked (no finding)

- **No-AI / network invariant.** `threat_model.md:533-546` and `SECURITY.md:42-48` both carry the dictated sentence word for word. The code supports the claims they make:
  - `paperless.py` is the only module in `src/` that imports `http.client`, `subprocess` or `urllib`. A grep of `src/` for `subprocess|urllib|http.client|socket|requests|httpx` finds them only there (`src/autobook/pipeline/paperless.py:37-41`).
  - The client connects only to the configured origin (`paperless.py:13-14`, `_origin` `:326`).
  - `PaperlessClient` is at `:419`, and its only construction site is `--paperless-url` in `trial.py:701` / `:878`.
  - The AI-mode clause (`threat_model.md:543-546`) does not let anything more cross to a model backend. It points back to *Nothing personal leaves the machine* (`:506-511`).
  - The High row for no-AI mode (`:746-747`) is now narrower than the old "makes a network connection". The new statement is true of the code; the old one was false. This is the human's Plan decision (option a), so it is not a finding.
- **Privacy and redaction properties are kept.** Nothing may reach a model backend except the token, the amount, the sign and the account indices. Raw memos, IBANs, document content, correspondent names and credentials must still never reach a backend, a pack, a log, a crash report or a fixture (`:506-515`). Each is still graded Critical or High (`:691-693`, `:745`). The paperless token-handling bullet is unchanged in substance (`:62-76`).
- **Dropped item: the review file under `$XDG_RUNTIME_DIR`.** Its replacement is the "Autobook checks the handed-back file (regular, user-owned, no group/other permission or ACL, no symlink)" rule (`:246-249`), and *Known gaps* now lists where the review file is kept as the driver's duty (`:661-662`). This matches AGENTS.md *Documents* ("where the review file lives is the driver's decision"), so the trust boundary is not moved further than the design already moves it.
- **Process-spawn boundary.** "Starts only `secret-tool lookup`" (`:43-45`, High at `:750-751`) matches AGENTS.md and the single `subprocess.run` at `paperless.py:387`.
- **Import boundary.** The ban cited at `:600-603` is real: `pyproject.toml:87-94` bans `gnucash` and `ofxstatement`, and `tests/test_import_boundary.py` exists. The B1 export-half exception is carried (`:501-503`, `:748-749`), so a legitimate conversion import is not graded as a finding.
- **Gates.** C4-ci passed. C4-verify was UNVERIFIABLE (exit 77) because this is a docs-only patch with no test. The brief already gives this to the human at sign-off, and it is not a security finding.

No findings. The patch touches no input that an attacker or an accident can reach. It also does not loosen any confidentiality, approval or ledger-integrity property that later reviews are graded against.

<!-- pdca:leaf-complete -->
