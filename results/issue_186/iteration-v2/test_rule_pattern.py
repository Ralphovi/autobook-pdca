"""The rule-pattern language (proposal 0005 section 6.1, `autobook.pipeline.rule_pattern`).

Every token and pattern here is synthetic. The module under test is imported inside each
test body, so a missing module fails each test and is not a collection error.
"""

from __future__ import annotations

import importlib
import re
import time
import traceback
from typing import Any

import pytest

_MODULE = "autobook.pipeline.rule_pattern"

# A name no reason or rule id could hold by chance.
_PRIVATE_NAME = "QUOKKAWERKE"
_RULE_ID = "rule-7"

# Proposal 0005 section 6.1 names both lists.
_ADVERSARIAL = [
    r"^(A|AA)+$",
    r"^(A*)*B",
    r"^(A+)+B",
    r"^\w*\w*\w*\w*Z",
    r"^.*.*.*X",
    r"^A?A?A?A?A?AAAAA",
    r"^\w{0,999}\w{0,999}Z",
    r"\w*Z",
]
_WORST_ACCEPTED = [
    r"^.*Z",
    r"^\w*Z",
    r"^(?:A|B|AB)\w{0,200}Z",
    r"^[A-Z ]+Z(?!\w)",
]
_LONG_TOKEN = "A" * 1000
_HOSTILE_TOKEN = "A" * 3999 + "!"
_SECONDS = 1.0


def _load() -> Any:
    return importlib.import_module(_MODULE)


def _refused(module: Any, pattern: str) -> Any:
    with pytest.raises(module.RulePatternError) as caught:
        module.compile_pattern(_RULE_ID, pattern)
    return caught.value


# --- the literal form ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("token", "matching"),
    [
        ("MUSTER GMBH.", ["MUSTER GMBH.", "MUSTER GMBH. FILIALE 3"]),
        ("SHOP*", ["SHOP*", "SHOP* 123"]),
    ],
)
def test_literal_form_matches_a_token_ending_in_punctuation(
    token: str, matching: list[str]
) -> None:
    module = _load()
    pattern = module.compile_pattern(_RULE_ID, module.literal_pattern(token))
    for probe in matching:
        assert pattern.matches(probe)


@pytest.mark.parametrize("written", [False, True], ids=["mined", "hand-written"])
def test_literal_form_ends_at_a_word_boundary(written: bool) -> None:
    module = _load()
    source = r"^ZETA(?!\w)" if written else module.literal_pattern("ZETA")
    pattern = module.compile_pattern(_RULE_ID, source)
    assert pattern.matches("ZETA")
    assert pattern.matches("ZETA MARKT")
    assert not pattern.matches("ZETAX")


def test_literal_form_is_the_miners_anchored_pattern_byte_for_byte() -> None:
    module = _load()
    assert module.literal_pattern("MUSTER GMBH.") == "^" + r"MUSTER\ GMBH\." + r"(?!\w)"
    assert module.literal_pattern("SHOP*") == "^" + r"SHOP\*" + r"(?!\w)"


_MINED_TOKENS = [
    "MUSTER GMBH.",
    "SHOP*",
    "ZETA",
    "ZETA MARKT",
    "A+B (C) [D] {E} F|G ^H $I \\J ?K .L -M #N &O ~P",
    "CAFÉ ÄÖÜ 12/34, 'Q' \"R\" <S=T!> U:V;W%X@Y`Z_",
]
_PROBES = [
    *_MINED_TOKENS,
    "",
    "MUSTER GMBH",
    "MUSTER GMBH. FILIALE 3",
    "MUSTER GMBH.X",
    "MUSTER GMBHX",
    "SHOP",
    "SHOP* 123",
    "SHOP*123",
    "SHOPS",
    "ZETA MARKT 4",
    "ZETA-MARKT",
    "ZETAX",
    "ZETA_",
    "XZETA",
    " ZETA",
    "NEU ZETA MARKT",
]


@pytest.mark.parametrize("token", _MINED_TOKENS)
def test_matching_a_mined_key_is_re_match(token: str) -> None:
    module = _load()
    key = module.literal_pattern(token)
    expected = [re.compile(key).match(probe) is not None for probe in _PROBES]
    for pattern in (module.compile_mined(key), module.compile_pattern(_RULE_ID, key)):
        assert [pattern.matches(probe) for probe in _PROBES] == expected


def test_a_mined_key_is_never_refused_for_its_characters() -> None:
    module = _load()
    for code in range(0x250):
        token = f"A{chr(code)}B"
        assert module.compile_pattern(_RULE_ID, module.literal_pattern(token)).matches(token)


# --- ambiguity flags -------------------------------------------------------------------


def test_a_flag_carries_as_its_literal_form_matches() -> None:
    module = _load()
    flags = module.compile_flags(["PAYPAL"])
    assert flags.matches("PAYPAL .VENDORX")
    assert flags.matches("PAYPAL")
    assert not flags.matches("PAYPALX")
    assert not flags.matches("MY PAYPAL")


def test_a_flag_set_matches_any_of_its_words_and_an_empty_one_nothing() -> None:
    module = _load()
    # One word is a prefix of the other: both still carry.
    flags = module.compile_flags(("PAY", "PAYPAL"))
    assert flags.matches("PAY 1")
    assert flags.matches("PAYPAL 1")
    assert not flags.matches("PAYPALX")
    nothing = module.compile_flags(())
    assert not nothing.matches("PAYPAL")
    assert not nothing.matches("")


@pytest.mark.parametrize("word", ["", "paypal", "PAY PAL", "PAY.*", None])
def test_a_word_that_is_not_a_flag_word_is_refused_by_position(word: Any) -> None:
    module = _load()
    assert not module.is_flag_word(word)
    with pytest.raises(module.RulePatternError, match=r"^ambiguity_flags\[1\]: "):
        module.compile_flags(["PAYPAL", word])


# --- the language ----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("pattern", "matching", "other"),
    [
        (r"^ZETA\b", "ZETA MARKT", "ZETAX"),
        (r"^ZETA$", "ZETA", "ZETA MARKT"),
        (r"^(?:ZETA|OMEGA) MARKT", "OMEGA MARKT", "BETA MARKT"),
        (r"^(ZETA|OMEGA)(?!\w)", "ZETA 1", "OMEGAX"),
        (r"^ZETA(?= MARKT)", "ZETA MARKT", "ZETA BANK"),
        (r"^ZETA \d{4}(?!\d)", "ZETA 1234", "ZETA 12345"),
        (r"^ZETA \d{2,4}$", "ZETA 123", "ZETA 1"),
        (r"^ZETA \d{2,}$", "ZETA 123456", "ZETA 1"),
        (r"^.*?OMEGA", "ZETA OMEGA", "ZETA"),
        (r"^ZETAS? MARKT", "ZETAS MARKT", "ZETAX MARKT"),
        (r"^ZETA\W\s?\D\S", "ZETA-AB", "ZETA-1B"),
        (r"^[^0-9 ]+ [\]\-.]", "ZETA ]", "ZETA X"),
        (r"^[]A]ZETA", "]ZETA", "BZETA"),
        (r"^(?:ZE){2}TA", "ZEZETA", "ZETA"),
        (r"^.", "ZETA", ""),
    ],
)
def test_the_safe_subset_is_accepted(pattern: str, matching: str, other: str) -> None:
    compiled = _load().compile_pattern(_RULE_ID, pattern)
    assert compiled.matches(matching)
    assert not compiled.matches(other)


_REFUSED = {
    "does not compile: range": rf"^[Z-A]{_PRIVATE_NAME}",
    "does not compile: open group": rf"^({_PRIVATE_NAME}",
    "does not compile: open class": rf"^[{_PRIVATE_NAME}",
    "does not compile: stray parenthesis": rf"^{_PRIVATE_NAME})",
    "does not compile: trailing backslash": f"^{_PRIVATE_NAME}\\",
    "does not compile: count order": rf"^{_PRIVATE_NAME}{{3,2}}",
    "does not compile: huge count": rf"^{_PRIVATE_NAME}{{4294967296}}",
    "does not compile: deep nesting": "^" + "(" * 1500 + _PRIVATE_NAME + ")" * 1500,
    "backreference": rf"^({_PRIVATE_NAME})\1",
    "lookbehind": rf"^{_PRIVATE_NAME}(?<=E)",
    "negative lookbehind": rf"^{_PRIVATE_NAME}(?<!X)",
    "inline flag": rf"(?i)^{_PRIVATE_NAME}",
    "inline flag after the anchor": rf"^(?i){_PRIVATE_NAME}",
    "scoped flag": rf"^(?i:{_PRIVATE_NAME})",
    "named group": rf"^(?P<name>{_PRIVATE_NAME})",
    "named backreference": rf"^{_PRIVATE_NAME}(?P=name)",
    "conditional": rf"^({_PRIVATE_NAME})(?(1)A|B)",
    "comment": rf"^{_PRIVATE_NAME}(?#note)",
    "atomic group": rf"^(?>{_PRIVATE_NAME})",
    "possessive star": rf"^{_PRIVATE_NAME}A*+",
    "possessive plus": rf"^{_PRIVATE_NAME}A++",
    "possessive count": rf"^{_PRIVATE_NAME}A{{2}}+",
    "other escape": rf"^{_PRIVATE_NAME}\n",
    "other anchor": rf"^{_PRIVATE_NAME}\Z",
    "non-boundary": rf"^{_PRIVATE_NAME}\B",
    "backspace in a class": rf"^{_PRIVATE_NAME}[\b]",
    "nested set": rf"^{_PRIVATE_NAME}[[A]",
    "set operation": rf"^{_PRIVATE_NAME}[A--B]",
    "open lower bound": rf"^{_PRIVATE_NAME}A{{,3}}",
    "literal brace": rf"^{_PRIVATE_NAME}{{X}}",
    "quantified boundary": rf"^{_PRIVATE_NAME}\b*",
    "doubled quantifier": rf"^{_PRIVATE_NAME}A**",
    "no leading anchor": _PRIVATE_NAME,
    "anchor in a group": rf"(^{_PRIVATE_NAME})",
    "second caret": rf"^{_PRIVATE_NAME}|^B",
    "caret later": rf"^{_PRIVATE_NAME}^",
    "dollar before the end": rf"^{_PRIVATE_NAME}$A",
    "alternation outside a group": rf"^A|{_PRIVATE_NAME}",
    "quantified group with a quantifier": rf"^({_PRIVATE_NAME}+)+",
    "quantified group with a fixed count": rf"^({_PRIVATE_NAME}{{2}}){{2}}",
    "quantified group with an alternation": rf"^({_PRIVATE_NAME}|AA)+$",
    "quantified group with a nested alternation": rf"^(?:(?:{_PRIVATE_NAME}|A))?",
    "second variable quantifier": rf"^\w*\w*{_PRIVATE_NAME}",
    "second variable quantifier, apart": rf"^A?{_PRIVATE_NAME}.*",
    "quantifier in a lookahead": rf"^{_PRIVATE_NAME}(?=A*)",
    "fixed count in a lookahead": rf"^{_PRIVATE_NAME}(?!(?:A{{2}}))",
    "empty match": r"^.*",
    "only the anchor": r"^",
    "empty match through a lookahead": rf"^(?!{_PRIVATE_NAME})",
    "too long": "^" + _PRIVATE_NAME * 400,
}


@pytest.mark.parametrize("pattern", _REFUSED.values(), ids=_REFUSED.keys())
def test_a_refusal_names_the_rule_and_never_the_pattern(pattern: str) -> None:
    error = _refused(_load(), pattern)
    message = str(error)
    rule_id, _, reason = message.partition(": ")
    assert rule_id == _RULE_ID
    assert reason
    assert pattern not in message
    assert _PRIVATE_NAME not in message
    assert error.__cause__ is None
    assert error.__context__ is None
    printed = "".join(traceback.format_exception_only(error))
    assert _PRIVATE_NAME not in printed
    assert _PRIVATE_NAME not in repr(error)


def test_the_length_limit_is_4096_characters() -> None:
    module = _load()
    assert module.MAX_PATTERN_LENGTH == 4096
    assert module.compile_pattern(_RULE_ID, "^" + "A" * 4095)
    _refused(module, "^" + "A" * 4096)


def test_nothing_returned_shows_the_pattern_in_its_repr() -> None:
    module = _load()
    for compiled in (
        module.compile_pattern(_RULE_ID, rf"^{_PRIVATE_NAME}"),
        module.compile_mined(module.literal_pattern(_PRIVATE_NAME)),
        module.compile_flags([_PRIVATE_NAME]),
    ):
        assert compiled.matches(_PRIVATE_NAME)
        assert _PRIVATE_NAME not in repr(compiled)
        assert _PRIVATE_NAME not in str(compiled)


def test_the_literal_form_does_not_show_its_token_in_its_repr() -> None:
    module = _load()
    key = module.literal_pattern(_PRIVATE_NAME)
    text = "^" + _PRIVATE_NAME + r"(?!\w)"
    # Still the text itself wherever a pattern string is used (a mined key is one).
    assert key == text
    assert str(key) == text
    assert hash(key) == hash(text)
    assert re.compile(key).match(_PRIVATE_NAME) is not None
    # But a diagnostic that shows it, alone or inside a container, holds no token.
    for shown in (repr(key), f"{key!r}", repr([key]), repr({"key": key})):
        assert _PRIVATE_NAME not in shown


# --- backtracking ----------------------------------------------------------------------


@pytest.mark.parametrize("pattern", _ADVERSARIAL)
def test_an_adversarial_pattern_is_refused(pattern: str) -> None:
    _refused(_load(), pattern)


def _timed_match(compiled: Any) -> float:
    start = time.perf_counter()
    compiled.matches(_HOSTILE_TOKEN)
    return time.perf_counter() - start


@pytest.mark.parametrize("pattern", _WORST_ACCEPTED)
def test_a_worst_accepted_shape_returns_in_time(pattern: str) -> None:
    compiled = _load().compile_pattern(_RULE_ID, pattern)
    assert _timed_match(compiled) < _SECONDS


def test_the_literal_form_of_a_long_token_returns_in_time() -> None:
    module = _load()
    compiled = module.compile_pattern(_RULE_ID, module.literal_pattern(_LONG_TOKEN))
    assert _timed_match(compiled) < _SECONDS


# The rules above leave three ways to make a match slow without a second variable
# quantifier, and the step bound (`MAX_STEPS`, `MAX_STEPS_PER_CHARACTER`) closes each:
# alternations in a row (each `(?:A|AA)` doubles the ways to fail), a large fixed count
# after the variable quantifier (each character it gives back retries the count, so the
# time grows with the square of the token's length) and a large count over no text.
_OVER_THE_STEP_BOUND = {
    "fourteen pairs": "^" + "(?:A|AA)" * 14 + "Z",
    "sixty pairs": "^" + "(?:A|AA)" * 60 + "Z",
    "empty branches": "^" + "(A|)" * 60 + "Z",
    "count after the quantifier": r"^.*A{4095}",
    "huge count after the quantifier": r"^.*A{100000}B",
    "counts in branches after the quantifier": r"^.*(?:" + "|".join(["A{1999}Z"] * 256) + ")",
    "huge count": r"^A{70000}",
    "huge least count": r"^\w{70000,}Z",
    "huge count over no text": r"^(?:){4000000000}A",
    "huge count over a lookahead": r"^(?=A){4000000000}Z",
    "huge count over a group with a lookahead": r"^(?:(?=A)){4000000000}Z",
    "huge count over a boundary": r"^(\b){4000000000}Z",
}


@pytest.mark.parametrize(
    "pattern", _OVER_THE_STEP_BOUND.values(), ids=_OVER_THE_STEP_BOUND.keys()
)
def test_a_pattern_over_the_step_bound_is_refused(pattern: str) -> None:
    _refused(_load(), pattern)


# The most each kind of step may take and still be accepted, against a hostile token.
_AT_THE_STEP_BOUND = {
    "thirteen pairs": "^" + "(?:A|AA)" * 13 + "Z",
    "count after the quantifier": r"^.*A{4094}",
    "count before the end": r"^.*A{3990}!$",
    "256 branches before the quantifier": "^(?:" + "|".join(["A"] * 256) + r")\w*Z",
    "257 branches": "^(?:" + "|".join(["A"] * 257) + ")Z",
    "lookaheads": "^" + "(?=(?:A|AA))" * 60 + "Z",
    "count over no text": r"^(?:){65000}A",
}
_LONG_HOSTILE_TOKEN = "A" * 15999 + "!"


@pytest.mark.parametrize("pattern", _AT_THE_STEP_BOUND.values(), ids=_AT_THE_STEP_BOUND.keys())
def test_a_pattern_at_the_step_bound_returns_in_time(pattern: str) -> None:
    module = _load()
    assert (module.MAX_STEPS, module.MAX_STEPS_PER_CHARACTER) == (65536, 4096)
    compiled = module.compile_pattern(_RULE_ID, pattern)
    for token in (_HOSTILE_TOKEN, _LONG_HOSTILE_TOKEN):
        start = time.perf_counter()
        compiled.matches(token)
        assert time.perf_counter() - start < _SECONDS
