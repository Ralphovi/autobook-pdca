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


def _ids(numbers: str) -> frozenset[str]:
    return frozenset(f"C{number}" for number in numbers.split())


# What each issue builds, by the cases with a part that cannot be reached without it. No
# other case may be `unbuilt`, so the reason cannot stand in for a test that could be
# written. The previous split (C352 to C357) has no issue; C331 asks for the refusals of
# all cases, C353 among them.
BUILT_BY: Mapping[str, frozenset[str]] = {
    "#38": _ids("32 48 117 124 152 189 206 227 246 247 248 249 252 253 254"),
    "#41": _ids("329"),
    "#46": _ids("236 250"),
    "#127": _ids(
        "7 34 36 39 73 77 79 80 82 83 99 100 101 108 109 112 151 191 192 193 194 195 196"
        " 212 213 214 229 239 251"
    ),
    NO_ISSUE: _ids("331 352 353 354 355 356 357"),
}

# How many parts no test covers though one could: `untested` or `defect`. #344 waits for
# them. A test that is written lowers the number; nothing raises it unseen.
OPEN_PARTS = 258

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
            needed = case in BUILT_BY.get(issue, ())
            return None if needed else "`unbuilt` names no issue that builds what it needs"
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
    spec: str,
    listed: Mapping[str, Mapping[str, object]],
    tests: Set[str],
    open_parts: int = 0,
) -> list[str]:
    """Where the list and the specification's cases or the tests disagree. ``open_parts``
    is how many parts may be `untested` or `defect`, no more and no fewer."""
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
    covers = [cover for parts in listed.values() for cover in parts.values()]
    left = sum(isinstance(cover, Untested | Defect) for cover in covers)
    if left != open_parts:
        found.append(f"{left} parts are `untested` or `defect`, not {open_parts}")
    return found


def test_every_case_of_the_specification_is_tested_or_on_record_why_not() -> None:
    spec = SPEC.read_text(encoding="utf-8")
    assert spec_cases(spec), "no case found in *Conformance*"

    assert failures(spec, CASES, collected_names(TESTS), OPEN_PARTS) == []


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


def _compared(second: Mapping[str, object], open_parts: int = 0) -> list[str]:
    return failures(SPECIMEN, {"C1": COVERED, "C2": second}, NAMES, open_parts)


def _reason(case: str, cover: object, open_parts: int = 0) -> list[str]:
    """What the comparison finds where ``cover`` is what covers the one part of ``case``."""
    spec = SPECIMEN.replace("| C2 |", f"| {case} |")
    return failures(spec, {"C1": COVERED, case: {"written": cover}}, NAMES, open_parts)


def test_a_list_that_agrees_with_the_cases_and_the_tests_passes() -> None:
    reasons = {
        "tested": ("test_a.py::test_one",),
        "defect to file": Defect("The code takes it."),
        "defect with its issue": Defect("The code takes it.", "#12"),
        "untested": Untested(),
    }

    assert _compared(reasons, open_parts=3) == []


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


@pytest.mark.parametrize(
    ("case", "issue"),
    [("C246", "#38"), ("C329", "#41"), ("C250", "#46"), ("C36", "#127"), ("C352", NO_ISSUE)],
)
def test_a_case_is_unbuilt_only_with_the_issue_that_builds_what_it_needs(
    case: str, issue: str
) -> None:
    assert _reason(case, Unbuilt(issue)) == []

    for other in BUILT_BY.keys() - {issue}:
        (found,) = _reason(case, Unbuilt(other))
        assert found.startswith(f"{case}, written: `unbuilt` names no issue")


@pytest.mark.parametrize(
    ("case", "issue"), [("C222", "#127"), ("C1", "#41"), ("C1", "#38"), ("C222", NO_ISSUE)]
)
def test_a_case_that_needs_nothing_unbuilt_is_not_unbuilt(case: str, issue: str) -> None:
    spec = SPECIMEN.replace("| C1 |", "| C3 |").replace("| C2 |", f"| {case} |")
    listed: dict[str, Mapping[str, object]] = {
        "C3": COVERED,
        case: {"saved": Unbuilt(issue)},
    }

    (found,) = failures(spec, listed, NAMES)

    assert found.startswith(f"{case}, saved: `unbuilt` names no issue")


@pytest.mark.parametrize("cover", [Untested(), Defect("The code takes it.")])
def test_a_part_left_without_a_test_fails_unless_it_was_counted(cover: object) -> None:
    """So a list that marks every part `untested` does not pass."""
    assert _compared({"refused": cover}, open_parts=1) == []

    for counted in (0, 2):
        expected = [f"1 parts are `untested` or `defect`, not {counted}"]
        assert _compared({"refused": cover}, open_parts=counted) == expected


@pytest.mark.parametrize(
    "cover",
    [
        "approved",
        (),
        None,
        Unbuilt(""),
        Unbuilt("later"),
        Unbuilt("#1"),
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
        "defect without a sentence",
        "defect without an issue",
    ],
)
def test_a_reason_that_is_not_allowed_or_lacks_what_it_needs_fails(cover: object) -> None:
    (found,) = _compared({"refused": cover}, open_parts=int(isinstance(cover, Defect)))

    assert found.startswith("C2, refused: ")
