# Security review (advisory): issue 145, threat-model-onto-0005

**Attacker-reachable inputs this diff touches:** none. The patch changes only `.oss-scanner/threat_model.md` and two sentences of `SECURITY.md`. No code path that reads a statement, memo, review file, ledger file, paperless response or model output changes, so nothing an attacker controls reaches anything new.

Since this file is the rubric that later security reviews are graded against, I read it for one more risk: whether the rewrite weakens a property or a severity rating, so that a later exploitable patch would be under-graded. I found nothing that needs action.

What I checked:

- **The no-AI invariant (criterion 6) against the code.** `src/autobook/pipeline/paperless.py:10-14` says this is the only module that opens a network connection, that every request is a `GET`, and that it connects only to the configured scheme, host and port. `_origin` is at `paperless.py:326`, `PaperlessClient` at `:419`, and the linkage backtest's `--paperless-url` at `src/autobook/pipeline/trial.py:701` and `:878`. A grep of `src/autobook` for `subprocess`, `Popen`, `socket`, `urlopen` and `http.client` finds them only in `paperless.py`. The single `subprocess.run` there is the argv-list `secret-tool lookup` at `paperless.py:387-396`. So the new wording ("connects only to the configured paperless instance; starts only `secret-tool lookup`") is true of the code as built. The new High item for a connection to any other host (`threat_model.md`, *How we rate severity*) is at least as strict as the old "no-AI mode makes a network connection", because the only connection the code makes is the one this item allows. `SECURITY.md:42-46` uses the same wording.
- **The reader's load guards (untrusted input item 4) against the code.** The uncached loader, the pickle-cache note, the refusal of encrypted files and the `insert_pythonpath` refusal outside the main file are all in `src/autobook/book/reader.py`: the pickle cache is at `:9-12` and `:233`, encrypted files are refused at `:123`, `:346-348` and `:451-471` (`gpg` is never run), `insert_pythonpath` at `:352-354`, regular files only at `:372-377` and `:526`, and the serialised load at `:245`. The new High item "starts … a program a ledger load would run, such as `gpg`" matches what the code does.
- **Whether any severity was weakened.** The ratings removed were GnuCash session modes, `GncNumeric`, Imbalance, scheduled transactions and the reconciled flag. Each now has a 0005 equivalent at the same level or higher:
  - The old Critical "admitted from OCR or archive text" becomes "a statement line or amount is taken from anything but the OFX file", which is broader.
  - "Book written under a live session" becomes Critical "any ledger file other than the owned file changes", plus High for a plain rename, no compare, or no writer lock.
  - The old High "review file left readable by others" moved to the driver, following ch.14 (`docs/design/architecture/14-threat-model.md:105`). A swapped or forged review file that Autobook accepts is still Critical as "an entry … the user did not approve".
- **The fixes asked for in the previous round.** The staging stub is now described as a stub. All six `book/` leftovers are named as "historical, do not extend". The journal-recovery exception to the refusal rule appears both in *What must hold* and in the Medium item. The kNN backtest's report-privacy property is now stated. The import rule keeps the export-half `gnucash` exception for the one-off conversion, so a legitimate B1 conversion patch will not be mis-graded. All of these are present.
- **Synthetic data only.** The patch adds no memo, IBAN, document, correspondent name or credential. Its examples (`AMAZON`, `main.beancount`, `autobook.beancount`) are generic.
- **Gates.** `gate-logs/C4-ci.log` passes, including typos, docs and licences. `gate-logs/T2-threat-model.log` passes ("threat model updated"). C4-verify is UNVERIFIABLE because the patch is docs-only; the brief expects that and leaves it to the human at sign-off. It is not a security finding.

No findings.

<!-- pdca:leaf-complete -->
