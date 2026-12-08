# Advisory security review — issue 145 / threat-model-onto-0005

Attacker-reachable inputs touched: **none**. The patch changes only `.oss-scanner/threat_model.md` and two sentences of `SECURITY.md`. It touches no code path that reads an OFX file, the review file, paperless metadata, model output, rule packs or the ledger. **No attacker-reachable input touched.**

The patch is the rubric I grade against (`$PDCA_TARGET/.oss-scanner/threat_model.md`, patched tree read as given). So I also checked whether the rewrite lowers any security property a later patch would be graded on:

- **Plugin carve-out** (`.oss-scanner/threat_model.md:343-351`, `:376-377`, `:586-589`, `:793-796`, `:801-804`). This adds a trust boundary, so I checked how far it reaches. It covers only "a plugin the **main file** names". It matches `src/autobook/book/reader.py:37-38` ("Loading runs the plugins the main file names … the reader adds none") and ch.14 `14-threat-model.md:54-55`, `:97`. It does not excuse code arriving through an include: the reader's load guards stay a must-hold, rated as built (`threat_model.md:352-355`, and ch.14 `:96` for the encrypted-include / `insert_pythonpath` refusal). A plugin rewriting entries is still graded through the read-back (`:347-351`). Autobook starting `gpg` itself stays High (`:799-801`). The carve-out does not widen the trust boundary beyond what the design sources already state. No finding.
- **No-AI statement** (`threat_model.md:578-589`, `SECURITY.md:42-48`). The two files agree. The paperless exception is pinned to the configured base URL's origin (`src/autobook/pipeline/paperless.py:13-14`, `:326`, `:419`). The High item at `:792-793` now covers "anything sent to a model backend" in no-AI mode as well as the network connection, so this is stricter than before. In AI mode, what may cross the backend is still graded by *Nothing personal leaves the machine*. No finding.
- **Severity regressions.** Critical/High still cover unapproved writes, writes outside the owned file, booking twice, a statement partly admitted, a mode/owner/ACL change on the exchange, floats in money, model accounts outside the tree, and personal data in packs, logs or fixtures (`:776-808`). The only change to the refusal rule is the journal-recovery exception at Medium (`:812-818`), which is scoped to a recovery "completed before any later refusal". It does not excuse a write of the refusal's own. No finding.
- **Secrets / real data in the patch.** The patch adds no IBAN, memo, document content, correspondent name or credential. All examples are synthetic or abstract.
- **Test coverage.** A docs-only patch has no attacker-reachable case to test. C4-ci passed (`gate-logs/C4-ci.log`). C4-verify UNVERIFIABLE is the expected outcome for this bundle and is already a §6 gate item. It is not a security finding.

No findings.

<!-- pdca:leaf-complete -->
