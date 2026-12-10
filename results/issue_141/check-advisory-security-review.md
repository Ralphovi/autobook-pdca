# Advisory security review — issue 141 / sepa-split-tags-and-ampersand-names

**Attacker-reachable inputs touched:** OFX memo text (threat model, *Where untrusted input enters* item 1: counterparty- and converter-controlled). It reaches the two package normaliser profiles this patch changes: `src/autobook/pipeline/profiles/sepa.toml:27-55` (dropped and kept tag rules) and `src/autobook/pipeline/profiles/default.toml:46` (digit-run rule 8). Nothing else is touched: no ledger write, admission, staging, adapter or paperless code. The normaliser is built but "Nothing runs the normaliser on admitted lines yet" (threat model line 63), and `model_adapter` is a stub, so a token defect cannot leave the machine today.

Rubric: `.oss-scanner/threat_model.md` (read), plus the rubric supplied with the task.

## Findings

No findings to report.

## What I checked

- **The redaction property this patch exists for: no IBAN or other dropped value in the token** (*What must hold*: nothing personal leaves the machine; ch.8 §8.5). The patch widens what counts as a tag and never narrows it, so it can only remove more text. I ran the patched profiles directly on synthetic memos, with the `re.IGNORECASE` compile the normaliser uses (`src/autobook/pipeline/normaliser.py:263`):
  - `SVWZ+X\nI\nB\nA\nN\n+DE00ZZZ000` → `X`
  - `SVWZ+X iban\n+DE00ZZZ000` → `X`
  - `ABWE+MUSTER IBA\r\rN+DE00ZZZ9 BIC+ZZZZDEFF` → `MUSTER`
  - `SVWZ+X EREF+ZZZ1\nSV\nWZ+Y IBAN+DE00ZZZ1` → `X Y`
  
  On `main` these leak the IBAN or a reference. With the patch they don't. One leak is left: `SVWZ+X IBAN \n+DE00ZZZ000` → `X IBAN +DE00ZZZ000`, where a space stands before the break. That is limit (a), which the brief puts out of scope and the patch writes into ch.5 (`docs/design/architecture/05-building-block-view.md:623-626`). The patch doesn't make it worse, so I don't raise it. The adapter allowlist (ch.8 §8.5) stays the guard for it.
- **A split kept-tag lookalike ending a dropped value early** (limit (b), widened across line breaks). For this to happen, the counterparty's own reference text must contain the tag's letters followed by `+`. If it does, only the counterparty's own reference text reaches the token, which is no worse than the glued case on `main` (`EREF+…SVWZ+`). It is tracked in Ralphovi/autobook#183 and the human ruled it out of scope, so it is settled.
- **Crash or hang reachable from a statement file (ReDoS).** The new patterns add `[\r\n]*` between tag letters, inside a lazy `.*?` plus lookahead. The repeated class `[\r\n]` and the letters are disjoint, so the pattern can't match the same text in more than one way, and backtracking stays linear. I timed adversarial memos through all the `default` and `sepa` rules (`scratch/redos.py`):
  - 20k newlines after `EREF+`
  - `(E + 200×\n)×200`
  - `E\nR\nE\n×5000`
  - `I\r\nB\r\nA\r\n×5000`
  - `IBAN+×5000`
  - `1&×20000`
  
  Each memo took 3–9 ms at 18k–45k characters, which is linear and in proportion to the input. No finding.
- **`default` rule 8, `(?<!\d&)\b\d+\b(?!&\d)`.** Digit runs joined by `&` now survive (`4711&0815`) under every profile, so the token can carry more digits. On a `sepa` account, IBAN, BIC and reference values are still dropped by rule 1 before rule 8 runs. On a `default` account, `main` never removed IBAN-shaped text anyway (ch.5 §5.2 says the guard is the adapter). The worst outcome is a poorer token, which is **Low** on the threat model's scale ("a poor normalised token that still falls through to review"). The brief records this cost as limit (c) and the patch documents it (`05-building-block-view.md:635-638`). Not raised.
- **Abstention erosion / version.** Changing the profiles changes `Normaliser.version` through the rule digest (`normaliser.py:350-372`, not edited), so old tokens can't be mixed with new ones without a version change. No threshold or tier ordering is touched.
- **Fixture privacy.** Every memo the tests add is synthetic: IBANs `DE00ZZZ…`, `BEISPIELMARKT`, `MUSTER…`, and the generic `1&1` / `H&M` shapes. No real statement text.
- **Test coverage of the attacker-reachable case.** The adversarial IBAN case is tested on the hostile path, not only the friendly one:
  - every split IBAN leak case is covered (`tests/test_normaliser.py` rows added at the `test_sepa_memos_give_the_expected_token` table);
  - each dropped tag is checked in isolation after a kept value (the new `test_a_split_dropped_tag_after_a_kept_value_drops_its_own_value`);
  - the full matrix of 4 break kinds × 4 positions is covered.
- **Gates.** C4-ci, C4-verify (red 264/355 without the fix, green with it) and C4-testenv-collect pass. T2 reports no security-relevant path touched, and I agree: the changes are profile data and docs only.
<!-- pdca:leaf-complete -->
