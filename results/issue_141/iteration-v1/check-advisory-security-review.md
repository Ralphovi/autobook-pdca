# Advisory security review — issue 141 (sepa-split-tags-and-ampersand-names)

**Attacker-reachable inputs this diff touches:** the OFX `MEMO` text (threat model, *Where untrusted input enters* item 1: counterparty-written, also mangled by accident in converters and line wrapping). It reaches the two package normaliser profiles this diff changes (`src/autobook/pipeline/profiles/sepa.toml:27-55`, `src/autobook/pipeline/profiles/default.toml:46`). The normaliser is built, but nothing runs it on admitted lines yet (threat_model.md:61-63). Its token's eventual sinks are the kNN index and the model adapter. There, the remote-backend allowlist is the privacy guard (05-building-block-view.md §5.2, §8.5). Under the threat model, normaliser output quality is "Lower priority" (threat_model.md:764), and "a poor normalised token that still falls through to review" is **Low** (threat_model.md:998).

## Findings

No finding at Low or above that the builder needs to act on. Here is what I checked:

- **ReDoS / resource exhaustion (checked; no finding).** The new `sepa` rule 1 (`sepa.toml:27-45`) puts `[\r\n]*` between every pair of tag characters, inside both the tag and the `(?=…)` lookahead that ends a lazy `.*?`. Every `[\r\n]*` is followed by a literal letter or `\+`, and neither can match `\r`/`\n`. So backtracking inside a tag is linear in the run of line breaks, with no nested ambiguity. I applied the patched rule chain (all `default` + `sepa` patterns, `re.IGNORECASE`, `sub`, as in `normaliser.py:110-111`) to synthetic adversarial memos of 30k–200k characters. The cases were:
  - a dropped tag with no terminator (`IBAN+` + 200k `Q`);
  - partial tags padded by line breaks (`E` + 1000×`\n`, repeated; `A\n…B\n…W\n…X`, repeated);
  - 100k `\r\n`;
  - 100k `I\n`;
  - 20k `EREF+\n`;
  - 100k `1&` for the new `default` rule 8 look-arounds.

  Every case finished in ≤ 0.04 s, so time grows in proportion to the input.
- **IBAN / dropped value reaching the token (checked; the patch narrows this, no regression).** Before the patch, `SVWZ+BEISPIELMARKT\nIBA\nN+DE00ZZZ000` put the IBAN into the token. Now the split tag is recognised, both as its own start and as the end of the previous value (`sepa.toml:29-44`). The attacker-reachable case is tested, not only the friendly path:
  - the 16-case matrix `test_a_sepa_tag_split_by_line_breaks_is_the_same_tag` (`tests/test_normaliser.py:221-240` in the patched tree) re-applies `test_no_sepa_tag_and_no_dropped_value_survives`, so no dropped value (IBAN, BIC, references) survives any split;
  - the rows at `tests/test_normaliser.py:284-294` cover `\n`, `\r\n`, `\r`, `\n\n` and a tag split at every position (`S\nV\r\nW\rZ\n+`).

  The remaining leak path is a tag split by a space (`IBA N+`). It predates this patch and is now recorded as current limit (a) in `05-building-block-view.md:621-626`. The adapter allowlist still guards it. Not a finding against this diff.
- **Counterparty text forcing a value to end early (checked; no new capability).** A wrapped kept value that ends in a tag's leading letters (`…IB` / `AN+…`) is now read as the tag, which drops what follows (`sepa.toml:35-43`). A counterparty who writes the purpose text could already write `IBAN+` literally and get the same effect. So the patch gives an attacker nothing new. The accidental case only makes the token poorer, and the row still falls through to review (**Low**, threat_model.md:998). It is the mid-word match deferred to Ralphovi/autobook#183 and recorded at `05-building-block-view.md:627-634`. It is settled under the reviewer protocol, so I am not raising it again.
- **`&`-joined digit runs now kept (`default.toml:46`; checked, Low, documented).** `BEISPIELMARKT 4711&0815` now keeps `4711&0815` under every profile, so a reference pair joined by `&` can carry a per-payment number into the token. This does not erode abstention: a varying token looks *less* familiar, so the row tends to fall to review rather than be pre-marked. It does not move a privacy boundary either. A remote backend receives only allowlisted or pack-matched tokens, which such a token will not match. The token stays local (staging, local model). The look-arounds only spare a run that has a digit on the far side of the `&`, so `*4711`, `0815/4711`, `(4711)`, `03/2025` and `4711-0815` are still removed. The guard tests at `tests/test_normaliser.py:173-190` check this. Recorded as limit (c), `05-building-block-view.md:635-638`. No action.
- **Version / gate tuple (checked).** Both profile files change, so `Normaliser.version` changes through the pattern digest. Old proposals therefore cannot be booked under the new tokens (version gate). No caller or `NORMALISER_VERSION` change was made, as the brief requires.
- **Fixtures / privacy of test data (checked).** All new memos are synthetic. They use `BEISPIELMARKT`, `DE00ZZZ000`, `ZZZ0815`, `FILIALE NORD`, and generic made-up `1&1 TELECOM` / `H&M` shapes, as the brief allows. There is no real IBAN, statement line or correspondent name.
- **Out of the surfaces:** no money, ledger-write, admission, idempotency, paperless, document, boundary-import or dependency/licence surface is touched. The gate evidence is C4-ci pass and C4-verify pass: 24 of 115 tests red without the fix, all green with it.

<!-- pdca:leaf-complete -->
