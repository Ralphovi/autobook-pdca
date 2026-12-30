"""The cases of the review-file specification and the tests that cover them stay together.

*Conformance* of ``docs/design/specs/review-file/v1.md`` holds the cases;
``review_file_cases.py`` says for every part of each which test covers it, or why none
does. :func:`failures` compares the two. It reads no test: whether a named test does cover
its part is judged when the name is written.
"""

from __future__ import annotations

import re
import subprocess
import sys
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

# The cases of the previous split, which v1 calls not built and no issue builds, and the one
# that asks for the refusals of all cases, C353 among them.
WITHOUT_ISSUE = frozenset({"C331", *(f"C{number}" for number in range(352, 358))})

# The issues that build what a case needs and Autobook does not have.
BUILD_ISSUES = frozenset({"#38", "#41", "#46", "#127"})

_ISSUE = re.compile(r"#[1-9][0-9]*")


def spec_cases(spec: str) -> set[str]:
    """The case IDs of the table in *Conformance*."""
    _, _, after = spec.partition("\n## Conformance\n")
    section, _, _ = after.partition("\n## ")
    return set(re.findall(r"(?m)^\| (C[0-9]+) \|", section))


def collected_names(directory: Path) -> set[str]:
    """``module.py::name`` of every test that pytest itself collects under ``directory``, as
    the gate selects them. Another process collects them: this one may run a part only."""
    done = subprocess.run(  # noqa: S603 - this interpreter and our own arguments
        [
            *(sys.executable, "-m", "pytest", "--collect-only", "-q", "-o", "addopts="),
            *("-m", "not live_paperless", "-p", "no:cacheprovider"),
            *("--rootdir", str(directory), str(directory)),
        ],
        cwd=directory,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    nodes = [line for line in done.stdout.splitlines() if "::" in line]
    return {node.partition("[")[0] for node in nodes}


def _wrong(case: str, cover: object, tests: Set[str]) -> str | None:
    """What is wrong with what a part says covers it."""
    match cover:
        case Untested():
            return None
        case Unbuilt(issue):
            builds = {NO_ISSUE} if case in WITHOUT_ISSUE else BUILD_ISSUES
            return None if issue in builds else "`unbuilt` does not name the issue"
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
            if not label.strip():
                found.append(f"{case}: a part without a label")
            wrong = _wrong(case, cover, tests)
            if wrong is not None:
                found.append(f"{case}, {label}: {wrong}")
    return found


def test_every_case_of_the_specification_is_tested_or_on_record_why_not() -> None:
    spec = SPEC.read_text(encoding="utf-8")
    assert spec_cases(spec), "no case found in *Conformance*"

    assert failures(spec, CASES, collected_names(TESTS)) == []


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


def test_a_part_without_a_label_fails() -> None:
    assert _compared({" ": COVERED["accepted"]}) == ["C2: a part without a label"]


def test_only_what_pytest_collects_is_a_test(tmp_path: Path) -> None:
    (tmp_path / "test_sample.py").write_text(
        """import pytest

@pytest.fixture
def test_fixture():
    return 1

@pytest.mark.parametrize("n", [1, 2])
def test_one(n):
    def test_nested():
        pass

def test_helper():
    pass

test_helper.__test__ = False

def helper():
    pass
""",
        encoding="utf-8",
    )

    names = collected_names(tmp_path)

    assert names == {"test_sample.py::test_one"}
    listed = {"C1": COVERED, "C2": {"refused": ("test_sample.py::test_helper",)}}
    assert "C2, refused: no test test_sample.py::test_helper" in failures(
        SPECIMEN, listed, names
    )


def test_the_previous_split_alone_is_unbuilt_without_an_issue() -> None:
    spec = SPECIMEN.replace("| C2 |", "| C352 |")

    def compared(cover: object) -> list[str]:
        return failures(spec, {"C1": COVERED, "C352": {"written": cover}}, NAMES)

    assert compared(Unbuilt(NO_ISSUE)) == []
    assert compared(Unbuilt("#38")) == ["C352, written: `unbuilt` does not name the issue"]


@pytest.mark.parametrize(
    "cover",
    [
        "approved",
        (),
        None,
        Unbuilt(""),
        Unbuilt("later"),
        Unbuilt("#1"),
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
        "unbuilt with an issue that builds none of it",
        "no issue outside the previous split",
        "defect without a sentence",
        "defect without an issue",
    ],
)
def test_a_reason_that_is_not_allowed_or_lacks_what_it_needs_fails(cover: object) -> None:
    (found,) = _compared({"refused": cover})

    assert found.startswith("C2, refused: ")
