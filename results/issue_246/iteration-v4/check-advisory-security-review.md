# Advisory security review: issue 246 / rules-accept-writer

**Attacker-reachable inputs this diff touches:** the rule candidate file handed back to `rules accept`. Its tokens, patterns and creditor IDs come from counterparty memo and OFX text (threat model, *Where untrusted input enters*, items 1 and 5). Two accidental sources are also in play: editor saves, Ctrl-C and kills against the user's rules file, and the staging store's state (*Who or what causes harm*: Accident, the ledger's other writers). No ledger file, model backend or paperless path is touched.

## Findings

None at any severity on the threat model's scale.

## What was checked, and why it holds

- **Memo text forging or widening a rule (the hostile-counterparty path).** Every counterparty-derived value goes into the rules file through `_toml` (`src/autobook/pipeline/rule_accept.py:238-244`). That function uses JSON quoting and then writes every Cc/Cf/Cs/Zl/Zp character as a `\UXXXXXXXX` escape. I copied the function and round-tripped it through `tomllib` (synthetic strings only). The strings were a quote–newline–`[[rule]]` breakout, a backslash–quote pair, NUL, DEL, U+0085, U+2028, U+202E, a BOM, an astral character and a literal `\U0000005B`. Each one decoded back to exactly the input, gave exactly one `[[rule]]` and added no key.
  - Two structural guards back this up. `_additions` (`rule_accept.py:211-217`) requires each rule's text to load as exactly one rule (`(rule,) = ...`), or it refuses the file with exit 5. The whole append is loaded together with the current file before any write (`:231-234`).
  - The test at `tests/test_rules_accept.py:516-543` sends hostile memos end to end. The normaliser turns newline and U+2028 into spaces, but `"`, DEL and U+202E reach `_toml`, so the escape path is exercised and not just the friendly path.
- **A rule entering without the user's `a`.**
  - `rules accept` takes the file through `handback.check`/`read` and #245's parser (`src/autobook/cli.py:562-582`). It then recomputes each line's ID from its tier, source, sign, key and *mined* target, and refuses a mismatch (`rule_accept.py:171-173`, `:182-194`).
  - Only `status == "a"` lines become rules (`:144`).
  - `auto` is true only for an unedited target that meets both bars. The comparison is exact: `Fraction` of the bar string against integer counts (`:259-264`).
  - An edited target must be an open account of `--coa` and must not be the source (`:174-179`).
  - Classification precedence and the ambiguity flag are untouched.
- **Personal data on stderr or in staging.**
  - Every refusal is one of the fixed `RulesFileError` constants, a `line N: <fixed reason>` text, `StoreError`'s fixed text, or `handback`'s reason. `RulesError` and `ContractError` text is masked (`cli.py:584-596`, `rule_accept.py:216`, `:234`, `:426`).
  - Every `rules accept` call in the test harness asserts that stderr holds no token, creditor ID, account or rule ID (`tests/test_rules_accept.py:339`, `SECRETS` at `:51-64`).
  - The v3 tables hold only the hashed candidate ID, the rule ID, counts, bars, the cutoff and timestamps (`src/autobook/staging.py:207-225`), never a memo or a token.
  - `trial mine` reads only rejections, through `open_current`. That creates nothing and refuses a store that is not private (`src/autobook/pipeline/trial.py:1194-1201`).
- **Rules-file integrity under saves and crashes (the accidental causes).**
  - The writer only appends: one `O_APPEND` write on the single descriptor the file was read through. Privacy is checked with `fstat` on that descriptor (`rule_accept.py:438-456`, `:548-562`).
  - Before COMMIT it checks the path first and then reads the content with one `pread` of len+1 (`:478-494`).
  - The take-back cuts only under the staging lock, and only bytes that `_cut` attributes to this write (`:496-518`, `:589-627`).
  - The windows left open (a save after the final check, a save between the take-back's read and its cut, and an uncatchable kill after the write) are the ones the brief allows and the human decided. They are named in `.oss-scanner/threat_model.md`, ch.14 §14.4 and AGENTS.md. That is not a new gap. I checked by hand that `_shortest_cut` cannot cut back into a save that loads: it returns None whenever the file as found loads.
- **Staging open paths.**
  - `open_current` now accepts v2 and v3 and upgrades neither, which keeps `decide`'s refusal byte-identity (`staging.py:476-480`).
  - `open_as_is` and `_connect` keep the 0700 directory and 0600 file creation and the privacy check (`staging.py:406-441`).
  - The upgrade runs inside the caller's `BEGIN IMMEDIATE` (`staging.py:532-544`, `rule_accept.py:317-319`).
- **Rubric classes.** No float on a monetary path (none is touched). No `beancount` import outside the ledger package. No subprocess. No new dependency. The AGENTS.md writer-rule amendment adding `rules accept` as a pre-#38 scoped exception was decided with the human (2026-12-10), so it is settled.

Gate evidence: C4-ci passed. C4-verify was red without the fix (154 of 609 tests failed) and green with it. T2 passed: the threat model was updated.

<!-- pdca:leaf-complete -->
