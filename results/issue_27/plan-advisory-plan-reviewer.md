Bash was unavailable in this run (sandbox start failed: `apply-seccomp: ... Permission denied`); the review used Read, Grep and Glob only.

# Plan review: issue 27 / paperless-read-client

I tried to fault the root cause, the target and the dependencies, and could not. The target
confirms the brief's framing:
- `git grep paperless -- src` is empty.
- `src/autobook/pipeline/bill_matcher.py:16-18` raises `NotImplementedError`.
- `05-building-block-view.md:420-425` still says **[OPEN]**.
- `0005-beancount-ledger.md:2904` in the target reads "Unchanged. Autobook keeps its read client … (#103)".
- `tests/test_skeleton.py:22` is the `IMPLEMENTED` set.
- The seed `PLAN` (`testenv/seed/seed_paperless.py:161-171`) has the values and types the brief quotes, and the `unowned` row is typed `Privat`.

Note that `sources/0005-beancount-ledger.md:3094-3097` is a stale snapshot. It still lists "Bill matching" as an open question, but the target is authoritative and agrees with the brief. The red→green design (imports inside the test bodies, loopback servers, a fake that fails through its protocol import) holds up.

The findings below are what remain.

- NEEDS-HUMAN — **The Secret Service lookup conflicts with a MUST rule in AGENTS.md.** The brief's Scope says the module uses "`subprocess` for `secret-tool`", and criterion (7) says "The lookup runs libsecret's `secret-tool lookup`". But `AGENTS.md:128` says "**Autobook is not the driver.** It starts no editor and no other program". The review rubric's *Boundary* defect class (`AGENTS.md:681`) lists "Autobook starting an editor, the converter or any other program". `AGENTS.md:541` says "via libsecret", not via a CLI. The brief never mentions this conflict. It only pre-authorises `noqa: S603`, which hides the lint signal instead of resolving the rule. A reviewer applying the rubric must flag the binding criterion (7). The alternatives are not free:
  - a libsecret binding (PyGObject, `secretstorage`) adds a dependency, which the brief forbids ("`pyproject.toml` stays unchanged");
  - talking to the Secret Service over D-Bus with the stdlib alone is a much larger job.

  The human should decide before Do starts. Either record an explicit exception (and amend AGENTS.md in this PR, which is a scope change), or move the token lookup out of this slice.

- NEEDS-HUMAN — **Criterion (7) checks against attributes that don't exist yet, so it can't be falsified.** "with the attributes ch.8 §8.8 documents", but ch.8 §8.8 (`08-crosscutting-concepts.md:255-264`) documents no Secret Service attributes. It only says "they go in the Secret Service". This patch writes those attributes into ch.8 itself, so any attribute set passes. The test and the doc just have to agree with each other. If the attribute names matter (#29 and the human's real `secret-tool store` both depend on them), the brief should pin them now, e.g. `service=autobook` and `paperless=<base-url>`. Then Check has a fixed value to test against.

- NEEDS-HUMAN — **The brief's statements about the live tests contradict the issue and AGENTS.md.** The issue (`notes.json`) says "One `live_paperless` test, deselected from the gate" and "the live test runs only by hand". `AGENTS.md:61-63` says live-paperless tests "are not part of `gate`". The brief goes further on three points:
  - Falsifiability says the C4-verify gate "brings up `testenv/` … and it runs the live tests in the `book` container in **both** legs".
  - External dependencies calls `C4-testenv-collect` a "gating" row.
  - The brief adds two live changes: the new module `tests/live/test_paperless_client.py`, plus the D0 date-field spike in `tests/live/test_testenv_paperless.py`.

  `engine/scripts/run-verify.sh` and `junit_count.py` are not in the target (Glob finds neither), so none of these gate claims can be checked against the source. The live tests are labelled "Supplementary … not binding", so the verdict is safe. Still, a gating collect row on the testenv that the issue keeps out of the gate is a mismatch the human should confirm. It is also a way for the run to be stranded as UNVERIFIABLE when Docker is absent.

- NEEDS-HUMAN — **The docs edits go beyond one module.** Besides ch.5 and ch.8, Scope rewrites the `.oss-scanner/threat_model.md:32-34` bullet. That bullet currently describes listing statements, downloading statement originals and stamping. Scope also adds three findings to `testenv/README.md` (one of them the history-permission rule tracked as #146). Each is defensible under the AGENTS.md docs-currency rule. But the threat-model rewrite is a security-surface statement no gate checks, and the brief's own criterion never mentions it. Either drop it to a follow-up, or name the exact sentence Check must find there.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
