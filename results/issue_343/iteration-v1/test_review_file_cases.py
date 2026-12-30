"""The cases of the review-file specification and the tests that cover them stay together.

*Conformance* of ``docs/design/specs/review-file/v1.md`` holds the cases;
``review_file_cases.py`` says for every part of each which test covers it, or why none
does. :func:`failures` compares the two. It reads no test: whether a named test does cover
its part is judged when the name is written.
"""

from __future__ import annotations

import ast
import re
from collections.abc import Mapping, Set
from pathlib import Path

import pytest

from tests.review_file_cases import (
    CASES,
    NO_ISSUE,
    TO_FILE,
    Defect,
    Unbuilt,
    Untested,
)

TESTS = Path(__file__).parent
SPEC = TESTS.parent / "docs" / "design" / "specs" / "review-file" / "v1.md"

# The cases of the previous split, which v1 calls not built and no issue builds.
WITHOUT_ISSUE = frozenset(f"C{number}" for number in range(352, 358))

_ISSUE = re.compile(r"#[1-9][0-9]*")


def spec_cases(spec: str) -> set[str]:
    """The case IDs of the table in *Conformance*."""
    _, _, after = spec.partition("\n## Conformance\n")
    section, _, _ = after.partition("\n## ")
    return set(re.findall(r"(?m)^\| (C[0-9]+) \|", section))


def test_names(directory: Path) -> set[str]:
    """``module.py::name`` of every test function at the top of a module of ``directory``."""
    return {
        f"{path.relative_to(directory).as_posix()}::{node.name}"
        for path in directory.rglob("test_*.py")
        for node in ast.parse(path.read_text(encoding="utf-8")).body
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
        and node.name.startswith("test_")
    }


test_names.__test__ = False  # type: ignore[attr-defined]  # a helper, not a test


def _wrong(case: str, cover: object, tests: Set[str]) -> str | None:
    """What is wrong with what a part says covers it."""
    match cover:
        case Untested():
            return None
        case Unbuilt(issue):
            named = _ISSUE.fullmatch(issue) or (issue == NO_ISSUE and case in WITHOUT_ISSUE)
            return None if named else "`unbuilt` names no issue"
        case Defect(sentence, issue):
            if not sentence.strip():
                return "`defect` without its sentence"
            named = _ISSUE.fullmatch(issue) or issue == TO_FILE
            return None if named else "`defect` names no issue and is not to file"
        case (_, *_) if isinstance(cover, tuple) and all(isinstance(n, str) for n in cover):
            missing = [name for name in cover if name not in tests]
            return f"no test {', '.join(missing)}" if missing else None
        case _:
            return "neither a test nor a reason that is allowed"


def failures(
    spec: str, listed: Mapping[str, Mapping[str, object]], tests: Set[str]
) -> list[str]:
    """Where the list and the specification's cases or the tests disagree."""
    cases = spec_cases(spec)
    found = [f"{case}: not in the list" for case in sorted(cases - listed.keys())]
    found += [f"{case}: not a case of v1" for case in sorted(listed.keys() - cases)]
    for case, parts in listed.items():
        if not parts:
            found.append(f"{case}: no part")
        for label, cover in parts.items():
            wrong = _wrong(case, cover, tests)
            if wrong is not None:
                found.append(f"{case}, {label}: {wrong}")
    return found


def test_every_case_of_the_specification_is_tested_or_on_record_why_not() -> None:
    spec = SPEC.read_text(encoding="utf-8")
    assert spec_cases(spec), "no case found in *Conformance*"

    assert failures(spec, CASES, test_names(TESTS)) == []


# --- each way the comparison fails, on invented input ----------------------------------------

SPECIMEN = """# A specification

## Conformance

| ID | Rule | Case | Outcome |
|---|---|---|---|
| C1 | R1 | a file | accepted |
| C2 | R1 | another | exit 5 |

## Open questions

| C9 | a row of another table |
"""
NAMES = frozenset({"test_a.py::test_one"})
COVERED = {"accepted": ("test_a.py::test_one",)}


def _compared(second: Mapping[str, object]) -> list[str]:
    return failures(SPECIMEN, {"C1": COVERED, "C2": second}, NAMES)


def test_a_list_that_agrees_with_the_cases_and_the_tests_passes() -> None:
    reasons = {
        "tested": ("test_a.py::test_one",),
        "unbuilt": Unbuilt("#38"),
        "defect to file": Defect("The code takes it."),
        "defect with its issue": Defect("The code takes it.", "#12"),
        "untested": Untested(),
    }

    assert _compared(reasons) == []


def test_a_case_that_is_not_in_the_list_fails() -> None:
    assert failures(SPECIMEN, {"C1": COVERED}, NAMES) == ["C2: not in the list"]


def test_a_listed_case_that_the_specification_does_not_have_fails() -> None:
    listed = {"C1": COVERED, "C2": COVERED, "C9": COVERED}

    assert failures(SPECIMEN, listed, NAMES) == ["C9: not a case of v1"]


def test_a_case_without_a_part_fails() -> None:
    assert _compared({}) == ["C2: no part"]


def test_a_named_test_that_does_not_exist_fails() -> None:
    cover = ("test_a.py::test_one", "test_a.py::test_two")

    assert _compared({"refused": cover}) == ["C2, refused: no test test_a.py::test_two"]


@pytest.mark.parametrize(
    "cover",
    [
        "approved",
        (),
        None,
        Unbuilt(""),
        Unbuilt("later"),
        Unbuilt(NO_ISSUE),  # C2 is no case of the previous split
        Defect("", "#12"),
        Defect("The code takes it.", ""),
    ],
    ids=[
        "another word",
        "no test",
        "nothing",
        "unbuilt without an issue",
        "unbuilt with no number",
        "no issue outside the previous split",
        "defect without a sentence",
        "defect without an issue",
    ],
)
def test_a_reason_that_is_not_allowed_or_lacks_what_it_needs_fails(cover: object) -> None:
    (found,) = _compared({"refused": cover})

    assert found.startswith("C2, refused: ")
