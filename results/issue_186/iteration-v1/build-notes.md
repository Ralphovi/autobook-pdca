# Build notes — issue 186 / rule-pattern-language

Target: Ralphovi/autobook @ main (worktree at `67232fc`). PR wording: `Refs #186`, **not**
`Closes #186` (brief, *Ordering note*).

## For sign-off: where the build differs from the brief's rule 5

The brief's listed rules do not deliver its own end result ("a user-written pattern must not
be able to hang a run"). I added two refusals and resolved two ambiguities. All four are
written into the 0005 passage, so confirm or strike them there.

### 1. New refusal: alternations combine in more than 256 ways

`^` + `(?:A|AA)` × k + `Z` has no quantifier, is anchored and does not match the empty
string, so every rule in the brief accepts it. It is `(A|AA)+` unrolled. Measured with plain
`re` against `"A"*4000 + "!"`: k=20 → 0.009 s, k=22 → 0.036 s, i.e. ×4 per two groups. That
extrapolates to hours at k=40, a 322-character pattern.
`(A|)` × k does the same and is just `A?A?…` spelled differently, which the brief refuses.

Fix: branches add, items in a row multiply, total ≤ `MAX_ALTERNATIVES = 256`
(`rule_pattern.py:46`, `:178-181`, `:244-247`). So one group may list 256 merchants, or
eight two-way groups may stand in a row. The number 256 is mine; it is the knob to turn.

Rejected:
- *Count an alternation as a variable quantifier* (about 2 lines): it would refuse
  `^(?:A|B|AB)\w{0,200}Z`, which the brief's worst-accepted list requires.
- *At most one alternation per pattern* (about 4 lines, against about 8 for the product):
  it would refuse an ordinary `^(?:REWE|EDEKA) (?:MARKT|CENTER)`-shaped rule.

### 2. New refusal: a repeated group that can match no text

`^(?:(?=A)){4000000000}Z` or `^(?:){4000000000}A`: a fixed count (not "variable"), no
quantifier or alternation inside the group. `re` loops the full count: 4,000,000 took
0.062 s, so 4·10⁹ is about a minute per row. Refused at `rule_pattern.py:344-345`.
Rejected: capping repeat counts (about 2 lines), which invents a second numeric limit and
still allows count × group cost.

### 3. `\b` is accepted

Rule 4 says "A hand-written rule MAY use `\b`"; rule 5's whitelist omits it. I followed
rule 4 (`rule_pattern.py:258-259`). It is zero-width and cannot add backtracking. `\B` and
`[\b]` are refused.

### 4. `|` outside every group is refused

`^A|\w*Z` starts with `^`, but the second branch is unanchored, which is exactly what the
leading-`^` rule exists to stop (`rule_pattern.py:294-298`). `^(?:A|B)` is the spelling.

### Smaller strictness

Inside `[...]`, an unescaped `[` and `--`, `&&`, `~~`, `||` are refused (`re` reserves them
for set operations and warns). `{,n}`, `{,}` and a `{` that is not a count are refused: the
brief lists only `{n} {m,n} {m,}`, and `re` reads `{,}` as `*`, so letting braces through
as literals would have been a bypass.

## Other things worth knowing

- **The brief's "no mined key is ever refused by [the length limit]" is not strictly true.**
  A token has no length cap, so one over about 2,000–4,000 characters (depending on how much
  `re.escape` adds) gives a key longer than 4,096. The miner is unaffected because it uses
  `compile_mined`, which skips the checks (the brief allows that). But #42, compiling such a
  key from a rules file through `compile_pattern`, would refuse it. Unlikely with real bank
  memos; #179/#42 may want to skip such a candidate. The docs passage says this.
- **Lowercase-literal refusal (optional): not added.** "Exact" is not cheap: `[A-z]`,
  `(?!a)` and `(?:a|B)` all contain lowercase and can still match.
- `literal_pattern` returns a plain `str` (it must stay byte-identical and usable as
  `Candidate.key`), so its repr naturally shows the token. The "no pattern in repr" rule
  applies to `RulePattern` and the error.
- No `from None` trick is needed for `__context__`: every raise is outside an `except`
  block (`rule_pattern.py:92-103`).

## Changes (line numbers on `main` → what happened)

- New `src/autobook/pipeline/rule_pattern.py`: `RulePatternError` :51, `RulePattern` :64,
  `literal_pattern` :74, `compile_pattern` :84, `compile_mined` :107, `is_flag_word` :117,
  `compile_flags` :122, the scanner :141-359. No `re._parser`/`sre_*`. Stdlib only.
- `src/autobook/pipeline/mining.py`:
  - `:63` import of the module added.
  - `:223-233` `_FLAG` and `_anchored` removed.
  - `:243` docstring points at the module.
  - `:263` flag-word check → `is_flag_word` (the `MiningError` message is unchanged).
  - `:266-267`, `:282` flag regex → `compile_flags` / `.matches`.
  - `:367-369`, `:376` → `RulePattern`, `compile_mined`.
  - `:407`, `:479` `.match(...) is not None` → `.matches(...)`. The module uses `search`;
    for a `^`-anchored key that is the same as `match`.
  - `:464`, `:469` type and docstring of `_matching`.
  - `:512-514` → `literal_pattern` + `compile_mined`.
- `tests/test_skeleton.py:30` (insert): the new module added to `IMPLEMENTED`; without it the
  skeleton test treats it as an unbuilt stub.
- `docs/design/proposals/draft/0005-beancount-ledger.md`: `:859` bullet now names the
  language; the "Rule-pattern language" passage inserted before *Split templates* (`:864`);
  `:3476-3478` "with two changes". 0004 is not edited.
- ch.5 of the architecture docs was left alone (its description of the mined pattern is
  still correct, and the brief scopes docs to 0005).

## Self-refutation

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`: with the production hunks
  reverted, 112 of 116 fail (all 111 in `test_rule_pattern.py` with `ModuleNotFoundError`,
  plus one skeleton test; the 4 others are unaffected skeleton tests). With the fix,
  116/116 pass. No collection errors.
- **(b) Production path?** Yes. The tests import `autobook.pipeline.rule_pattern` itself,
  with no mock or copy. The miner switch is covered by `tests/test_mining.py`, unmodified,
  34/34 passing.
- **(c) Fixture includes the fault?** Yes. The brief's adversarial and worst-accepted lists
  are in the test verbatim, run against a real 4,000-character `A…A!` token with a 1 s
  bound. Punctuation-ending tokens (`MUSTER GMBH.`, `SHOP*`) are the original `\b` bug. The
  two extra holes have their own cases (alternation chains, zero-text repeats), and the
  refusal cases embed a distinctive name that must not appear in the error.

## Verification run

- `./engine/nox.sh gate` on the worktree: fmt, lint, types, tests (1941 passed, 1 skipped:
  no `gnucash` on the host), licences, typos, docs all green. **Only Python 3.14 ran
  locally**; 3.11–3.13 are left to CI.
- `gitleaks stdin` (the target's commit hook scanner) on every touched file: no findings.
- One-off fuzz, not committed: about 2.8 M random patterns accepted by `compile_pattern`
  (of about 20 M), each re-parsed with CPython's `re._parser` as an oracle: none had two
  variable quantifiers, a nested repeat, a backreference, an atomic group or a possessive
  quantifier, and nothing but `RulePatternError` was ever raised (run with `-W error`).
- Nothing pushed, no PR opened. No external dependency was missing.
