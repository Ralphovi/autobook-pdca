# Adversarial review: issue 186, rule-pattern-language (iteration 3)

**Verdict: I tried to refute the fix and could not.** I found no input that breaks the safe subset or the step bound. Two findings need a human decision about the contract that #42 and #179 inherit. Neither is an implementation defect.

## Re-running the evidence

- **Red → green holds, but the red is shallow.** I ran `tests/test_rule_pattern.py` against the patched target (host Python 3.14.4): 173 passed. `gate-logs/C4-verify.log` shows the red leg as 174 failed and 4 passed; the 4 that pass are `test_skeleton.py` cases. Every red failure is `ModuleNotFoundError` from `_load()` (`tests/test_rule_pattern.py:46`). So the red leg proves only that the module did not exist. The behavioural proof is the green leg alone. The brief designed it this way (*Falsifiability*), so I do not count it as a refutation.
- **The tests use the production code, not a copy.** Every test calls `compile_pattern`, `compile_mined`, `literal_pattern` or `compile_flags` from `src/autobook/pipeline/rule_pattern.py`. The miner reaches the same functions at `src/autobook/pipeline/mining.py:262` (flags), `:369` (`RuleSet`), `:400`, `:472` and `:505-506` (`_tier4`). `tests/test_mining.py` is unchanged and passes in `gate-logs/C4-ci.log:66`. I could not run it locally because `beancount` is not installed here; that is an environment gap, not a finding.
- **The timing tests now exercise the slow path.** This was the round-2 finding. `_failing_probe` (`tests/test_rule_pattern.py:404-411`) ends every probe in `#`, and every pattern at the bound is asserted not to match before it is timed. I reproduced the slow general-repeat case: `^[AB]*(){4093}!` takes about 0.3 s on 16,000 characters, against a bound of 4 s.

## Attacks on the fix that did not land

- **Scanner bypass** (`rule_pattern.py:286-427`). I tried these and every one was refused or harmless:
  - `\` followed by a non-ASCII digit or letter. `re` reads it as a literal.
  - `{` with non-ASCII digits: refused.
  - A count with about 4,000 digits. This stays under Python's 4,300-digit `int` limit because of the 4,096-character cap.
  - A quantifier directly on a lookahead (`(?=A)*`), lazy `??`, `{n,n}`, and `]` as the first member of a class.
  - Every character from U+0000 to U+024F inside a literal form. The test at `tests/test_rule_pattern.py:153-157` covers these.
- **Step-bound undercount** (`rule_pattern.py:184-232`, `:384-416`):
  - **Hand-built shapes.** Ways multiplied in front of the variable quantifier (`(?:A|AA)×12` then `.*`) is refused, because *b* exceeds 4,096. I also tried mark-copy pressure: up to 1,900 `()` groups ahead of a general repeat or a branch, which takes at most 0.08 s at 16,000 characters. Lookahead counts (`(?:(?=A)){1360}`) take 0.11 s.
  - **Random fuzz.** Over 40,000 random patterns, 9,583 were accepted. The slowest took 6.5 ms on a 2,000-character failing probe. I found no accepted pattern that grows faster than linearly.
- **Privacy of a refusal** (`rule_pattern.py:65-78`). The raise-then-clear-`__context__`-then-bare-`raise` sequence does keep a caller's in-flight error out of the chain. The `while-handling` cases (`tests/test_rule_pattern.py:276-295`) check this for every refusal kind, including `compile_flags`.
- **The empty-match rule** (`rule_pattern.py:133`). `regex.search("")` is exact for "matches the empty string". Zero-width patterns that need text, such as `^\b` and `^(?=.)`, are accepted. That fits the brief, which accepts `^.` on purpose.

## Findings

- NEEDS-HUMAN [human] — **The brief's claim that "no mined key is ever refused by [the length limit]" is false, and the patch handles this by bypassing the limit rather than by meeting the claim.** The claim is at `brief.md:58`; the same sentence also says a token has "no length cap". `re.escape` can double a token, so the literal form of a token of about 2,045 or more characters is longer than `MAX_PATTERN_LENGTH` (`src/autobook/pipeline/rule_pattern.py:43`). `compile_pattern` refuses it. The miner does not, because it uses `compile_mined` (`:138`) without the checks. The docs disclose this at `docs/design/proposals/draft/0005-beancount-ledger.md:934-937`. The consequence lands on #42: a mined candidate that a user promotes into the rules file loads through `compile_pattern` and is refused. Example: a synthetic memo of 1,100 `-` characters, whose literal form is longer than 2,200 characters. Under the brief's contract it would be accepted. The human should decide which way to go: accept this deviation, raise or exempt the limit for literal forms, or cap token length in the normaliser (which the brief puts out of scope).
- NEEDS-HUMAN [human] — **`compile_mined` is a public unchecked compile path.** It is exported in `__all__` (`src/autobook/pipeline/rule_pattern.py:36`, `:138-145`) and accepts any string. Only its docstring says it is "only for the miner's own keys". `RuleSet` (`src/autobook/pipeline/mining.py:369`) compiles any `Candidate.key` through it, and `Candidate` is a public dataclass whose `key` is a plain `str` (`mining.py:327`). Once #179 reads candidates from a file into `RuleSet`, a key such as `^(A|AA)+$` would be compiled with no safe-subset check, against the brief's goal that "a pattern outside the language is refused when it is loaded". Today's diff does not make this worse, since it was `re.compile(candidate.key)` before. The decision is whether #179 must re-validate keys, or whether `compile_mined` should check exactly that its key is a literal form now. That is an API-contract call for the dependants.
- **Not raised as NEEDS-HUMAN (observation only): `RulePatternError` cannot be pickled or copied.** Its `__init__(rule_id, reason)` (`src/autobook/pipeline/rule_pattern.py:61-62`) passes a single formatted message to `ValueError`. So `pickle.loads(pickle.dumps(err))` and `copy.copy(err)` both raise `TypeError: missing 1 required positional argument: 'reason'`. No caller in `src/` uses multiprocessing or copies the error today, so this has no current impact. It is worth knowing if #42 ever moves rule loading into a worker.
- **The reviewer's claims I checked and found warranted:**
  - The `check-gates.json` "C4 PASS — red without the fix (174 of 178 failed)" line is accurate (see the first bullet for what the red proves).
  - The docs claim of linear growth at up to 4,096 steps per character (`0005-beancount-ledger.md:924-928`), which round 1 refuted, now holds against everything I tried.
  - No surface from the rubric is touched: no money, ledger writes, admission, privacy of memos in logs or licence.

<!-- pdca:leaf-complete -->
