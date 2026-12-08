# Security review (advisory) — issue 145 / threat-model-onto-0005

Attacker-reachable inputs this diff touches: **none.** The patch changes only `.oss-scanner/threat_model.md` and two sentences of `SECURITY.md`. It changes no code, so no statement line, memo, review-file edit or model answer reaches anything new. The rubric (`.oss-scanner/threat_model.md`, read as patched in `$PDCA_TARGET`) is the patch itself. So this review asks a different question: does the rewrite weaken the scale that later `security-review` leaves will use to grade patches?

## What I checked (no finding)

- **No-AI / network claim.** The new invariant says the only network connection Autobook opens is to the configured paperless instance. `paperless.py` is the only module in `src/` that imports `http.client` or `urllib`. No other module imports `socket`, `requests` or `httpx`. The cited lines hold:
  - `src/autobook/pipeline/paperless.py:13-14` (configured origin only);
  - `_origin` at `:326`;
  - `PaperlessClient.__init__` at `:419`;
  - `src/autobook/pipeline/trial.py:701` and `:878` (`--paperless-url` is the only caller).
- **The one program Autobook starts.** The only `subprocess` use in the tree is `secret-tool` at `paperless.py:387`. That matches the new prose at `threat_model.md:65-67`.
- **Reader load guards stated as built.** The code does what the file says:
  - uncached load, no pickle cache: `src/autobook/book/reader.py:233`;
  - encrypted file refused: `:346-348`;
  - `insert_pythonpath` refused outside the main file: `:352-354`;
  - anything but a regular file refused: `:369-378`;
  - loads run one at a time: `:245`.
- **kNN gates.** `max_distance`/`min_margin`, `observed`/`corrected` only, and range errors instead of clamping match `src/autobook/pipeline/classifier.py:58`, `:300-328`.
- **Weakening check.** None of the rewritten Critical or High rows moves a property AGENTS.md's hard rules treat as critical into a lower class:
  - the import exception is carried, so a conversion export-half `gnucash` import is not mis-graded;
  - the original checksum is described as reject-only;
  - the reader's three load hazards are listed as untrusted input.

## Findings

- NEEDS-HUMAN [impl] — Low (rubric gap, not exploitable). Lines:
  - `.oss-scanner/threat_model.md:302-306` and `:582-583` (the must-hold and the High row);
  - `:65-67` (the "one program Autobook starts" prose).

  The patch deletes the old High row "the pipeline imports `gnucash`". The new High row (`:582-583`) rates only `beancount` outside the ledger package and `ofxstatement` anywhere. The must-hold at `:302-306` still forbids `gnucash` everywhere except the conversion's export half. So a pipeline `gnucash` import now breaks a stated property but has no severity. The same goes for Autobook starting a program other than `secret-tool lookup`, for example a future reader change that lets Beancount run `gpg`. The prose forbids it (`:65-67`), ch.14 §14.3 treats it as an integrity and confidentiality hazard, and the AGENTS.md *Boundary* class names it, but no severity row covers it.

  To show it: a synthetic patch adding `import gnucash` to `src/autobook/pipeline/normaliser/__init__.py` has no severity in the patched file, while on `main` it was High.

  Fix: extend the High bullet at `:582-583` to "…or `gnucash` anywhere but the export half of the one-off conversion; or Autobook starts a program other than `secret-tool lookup`." That wording falls under the brief's grep category (b), so criterion 2 stays green.

- NEEDS-HUMAN [human] — Low (rubric gap; the brief made it). Lines `.oss-scanner/threat_model.md:298-428` (*What must hold*) and `:555-594` (severity).

  The patch drops the old must-hold "Temporary files are private" and the High row "a downloaded … original … left readable by others or left behind after a run", and puts nothing in their place. AGENTS.md still carries the rule for anything Autobook downloads (`AGENTS.md:575-577`: `$XDG_RUNTIME_DIR/autobook/`, `0600`, removed in a `finally`), and its review rubric still lists "a downloaded file outside `$XDG_RUNTIME_DIR`, readable by others, or left behind after a failure" (`AGENTS.md:690`). Downloading statements is gone under 0005, but downloading a paperless document for a link is not ruled out.

  To show it: a future synthetic patch that writes a fetched document to `/tmp/doc.pdf` with mode `0644` and keeps it after a failure breaks AGENTS.md, but the patched threat model has no property for it and no severity row.

  This needs a human, not the builder. The brief's criterion 2 grep forbids `XDG_RUNTIME_DIR` outside categories (a)–(e), and criterion 5's list leaves the rule out. Restoring it as AGENTS.md words it would turn the brief's own check red. Decide whether to amend the brief (add a category, or word the rule without the path, for example "anything Autobook downloads is private to the user, `0600`, and removed on failure") or record the omission as deliberate.

No other finding. The `SECURITY.md:42-46` rewording matches criterion 6 word for word, and the code above backs it.
<!-- pdca:leaf-complete -->
