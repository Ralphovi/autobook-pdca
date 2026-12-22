# Brief — issue 137 / reader-b0-review-findings

> The Plan artifact (docs 02 §PLAN). Field labels are parsed by the driver — keep the
> `- **Label:** value` shape. **This is a split parent:** the work is carried by the two
> children in `split-proposal.md`, materialised by `autobook-pdca split 137 --accept`. Do
> does not build this brief.

- **Slug:** reader-b0-review-findings
- **Defect:** About 17 findings from the local Codex rounds 4–7 on PR #133 (the B0 reader, `src/autobook/book/reader.py`) were left open when the review loop stopped at a round with no P1. Several of them still hold on `origin/main` 12f1bee: include aliases are parsed twice; a main file reached through a symlink can have a plugin supplied beside the link (`insert_pythonpath`); a device file is opened before it is refused; there is an `lstat`-then-resolve race in `owned_file_problems`; and the default `repr` of `Reading` prints the chart of accounts and corpus. The others have no written decision.
- **Success criterion:** Every item of #137's list has a disposition that a reviewer can check: fixed with a synthetic test (split child-1: the five reader findings, `tests/ledger/test_reader.py`), recorded as accepted or owned in ch.14 §14.4 (child-2: the mixed state, plugins calling `loader.load_file`, glob over symlink cycles, root-name regexes, absolute includes, writer scratch patterns), or filed against its issue (the `coa` v2 items to #135). This is met when both children are COMPLETE.
- **Falsifiability:** Carried by the children. child-1 goes red on the host (synthetic ledgers, no container). child-2 is docs-only, so C4-verify reports UNVERIFIABLE by design and the docs gate plus a §14.4 grep are its checks.
- **Invariant to restore:** Every known residual risk of the reader is either mitigated in code or written down in the threat model with its reason and its owner (child-2). What the reader loads is what the ledger's files hold, each regular file once, with plugin code imported only from the main file's real directory (child-1). Source: #137 "Done when"; proposal 0005 §4; AGENTS.md ledger hard rules.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** Independent of #140, #171 and #172 in this batch (disjoint files). The two children conflict with each other on `docs/design/architecture/14-threat-model.md` and are scheduled in different waves (`split-proposal.md`).
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:** Split into two children (see `split-proposal.md`): child-1, reader load hardening in `src/autobook/book/reader.py`; child-2, the ch.14 §14.4 accepted-risk records. / out of scope: the writer's preflight (#38), load diagnostics and includes outside the ledger directory (#134), `coa` v2 validation (#135), and the bytecode cache (#136).
- **Repro instruction:** Per child, in `split-proposal.md`.
- **External dependencies:** none
- **Test file:** tests/ledger/test_reader.py (child-1); none for child-2 (docs-only)
- **Citations expected:** Do must cite path:line on the target branch for every change (per child).
- **Prior-art check (triage cycles):** Searched `src/autobook/book/reader.py` and `docs/design/architecture/14-threat-model.md` on `origin/main`. PRs #133, #239 and #240 touched the reader after #137 was filed, and none fixes these findings (re-verified on 12f1bee). Open reader issues: #134, #135, #136, #238 and #255, which own adjacent items and are named in the children's out-of-scope fields.
- **Disposition hint:** FIX

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
