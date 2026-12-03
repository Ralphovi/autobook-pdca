"""``autobook export``, run through the console script ``pyproject.toml`` declares.

The entry point is looked up in ``[project.scripts]`` and called in this process,
so what runs is the function the installed ``autobook`` command would run. Every
ledger is invented, renames the root accounts and is written to a temporary
directory.
"""

from __future__ import annotations

import importlib
import io
import sys
import tomllib
from pathlib import Path

import pytest

from autobook import contracts
from autobook.book import reader
from autobook.pipeline import trial

PYPROJECT = Path(__file__).resolve().parents[2] / "pyproject.toml"
SOURCE = "Aktiva:Girokonto"
SOURCES = (("Aktiva", "Girokonto"),)

ROOT_OPTIONS = """\
option "name_assets" "Aktiva"
option "name_liabilities" "Passiva"
option "name_equity" "Eigenkapital"
option "name_income" "Einnahmen"
option "name_expenses" "Ausgaben"
"""

OPENS = """\
2020-01-01 open Aktiva:Girokonto
2020-01-01 open Ausgaben:Lebensmittel
"""

# Two months, so that the rolling-origin backtest has a month to test.
ENTRIES = """\
2026-02-03 * "BEISPIELMARKT"
  Aktiva:Girokonto       -12.00 EUR
  Ausgaben:Lebensmittel   12.00 EUR

2026-03-02 * "BEISPIELMARKT MÜNCHEN"
  Aktiva:Girokonto       -10.00 EUR
  Ausgaben:Lebensmittel   10.00 EUR
"""


def write(directory: Path, name: str, text: str) -> Path:
    path = directory / name
    path.write_text(text, encoding="utf-8")
    return path


def ledger(tmp_path: Path, extra: str = "") -> Path:
    return write(tmp_path, "main.beancount", ROOT_OPTIONS + OPENS + ENTRIES + extra)


def autobook(*argv: str) -> int:
    """The exit code of ``autobook ARGV``, returned or raised as ``SystemExit``."""
    scripts = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["scripts"]
    module, function = scripts["autobook"].split(":")
    entry = getattr(importlib.import_module(module), function)
    try:
        code = entry(list(argv))
    except SystemExit as exit_:
        code = exit_.code
    assert type(code) is int
    return code


def export(main: Path | str, *more: str) -> int:
    return autobook("export", "--ledger", str(main), "--source-account", SOURCE, *more)


def documents(output: str) -> list[str]:
    """The lines of standard output, each of them ended by a newline."""
    assert output.endswith("\n")
    return output[:-1].split("\n")


# --- success -------------------------------------------------------------------------


@pytest.mark.parametrize("flags", [(), ("--json",)])
def test_export_prints_the_readers_coa_and_corpus(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]
) -> None:
    main = ledger(tmp_path)

    assert export(main, *flags) == 0

    out, err = capsys.readouterr()
    coa_text, corpus_text = documents(out)
    reading = reader.read(main, SOURCES)
    assert contracts.coa_from_json(coa_text) == reading.coa()
    assert contracts.corpus_from_json(corpus_text) == reading.corpus()
    assert coa_text == contracts.coa_to_json(reading.coa())
    assert corpus_text == contracts.corpus_to_json(reading.corpus())
    assert reading.corpus().rows
    assert ("Ausgaben", "Lebensmittel") in [a.path for a in reading.coa().accounts]
    assert err == ""


@pytest.mark.parametrize("name", ["coa", "corpus"])
def test_contract_selects_one_document(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    main = ledger(tmp_path)

    assert export(main, "--contract", name) == 0

    reading = reader.read(main, SOURCES)
    expected = {
        "coa": contracts.coa_to_json(reading.coa()),
        "corpus": contracts.corpus_to_json(reading.corpus()),
    }
    assert capsys.readouterr().out == expected[name] + "\n"


def test_every_source_account_reaches_the_reader(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cash = """\
2020-01-01 open Aktiva:Bargeld
2026-03-05 * "BEISPIELKIOSK"
  Aktiva:Bargeld          -3.00 EUR
  Ausgaben:Lebensmittel    3.00 EUR
"""
    main = ledger(tmp_path, cash)

    code = export(main, "--source-account", "Aktiva:Bargeld", "--contract", "corpus")

    assert code == 0
    corpus = contracts.corpus_from_json(capsys.readouterr().out)
    assert {row.source_account for row in corpus.rows} == {*SOURCES, ("Aktiva", "Bargeld")}


def test_the_exported_corpus_is_a_backtest_input(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert export(ledger(tmp_path), "--contract", "corpus") == 0
    (line,) = documents(capsys.readouterr().out)
    corpus = write(tmp_path, "corpus.json", line + "\n")
    report = tmp_path / "report.json"
    normaliser_dir = tmp_path / "normaliser"
    normaliser_dir.mkdir()

    code = trial.main(
        [
            "backtest",
            "--corpus",
            str(corpus),
            "--out",
            str(report),
            "--max-distance",
            "0.5",
            "--min-margin",
            "0.5",
            "--normaliser-dir",
            str(normaliser_dir),
        ]
    )

    assert code == 0
    assert report.is_file()


def test_output_is_utf8_whatever_the_streams_encoding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    main = ledger(tmp_path)
    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(raw, encoding="ascii"))

    assert export(main, "--contract", "corpus") == 0

    corpus = contracts.corpus_from_json(raw.getvalue().decode("utf-8"))
    assert corpus == reader.read(main, SOURCES).corpus()


def test_what_a_plugin_prints_stays_off_standard_output(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    write(
        tmp_path,
        "autobook_test_export_noisy.py",
        "__plugins__ = ['run']\n"
        "print('said at import')\n"
        "def run(entries, options_map):\n"
        "    print('said while loading')\n"
        "    return entries, []\n",
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "autobook_test_export_noisy", raising=False)
    main = ledger(tmp_path, 'plugin "autobook_test_export_noisy"\n')

    assert export(main, "--contract", "coa") == 0

    out, err = capsys.readouterr()
    (line,) = documents(out)
    contracts.coa_from_json(line)
    assert "said at import" in err
    assert "said while loading" in err


def test_what_a_plugin_writes_to_descriptor_1_stays_off_standard_output(
    tmp_path: Path, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Past sys.stdout: straight to the file descriptor, and through sys.__stdout__,
    # whose buffer is not flushed until later.
    write(
        tmp_path,
        "autobook_test_export_descriptor.py",
        "import os, sys\n"
        "__plugins__ = ['run']\n"
        "os.write(1, b'written at import\\n')\n"
        "def run(entries, options_map):\n"
        "    os.write(1, b'written while loading\\n')\n"
        "    sys.__stdout__.write('left in the buffer\\n')\n"
        "    return entries, []\n",
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "autobook_test_export_descriptor", raising=False)
    main = ledger(tmp_path, 'plugin "autobook_test_export_descriptor"\n')

    assert export(main, "--contract", "coa") == 0

    out, err = capfd.readouterr()
    # The same ledger without the plugin, which a second load would run again.
    (tmp_path / "quiet").mkdir()
    quiet = reader.read(ledger(tmp_path / "quiet"), SOURCES)
    assert out == contracts.coa_to_json(quiet.coa()) + "\n"
    for said in ("written at import", "written while loading", "left in the buffer"):
        assert said in err


# --- failures: nothing on standard output, a reason on standard error ----------------


def assert_reported(capsys: pytest.CaptureFixture[str], *reasons: str) -> None:
    out, err = capsys.readouterr()
    assert out == ""
    assert "Traceback" not in err
    assert 'File "' not in err
    for reason in reasons:
        assert reason in err


@pytest.mark.parametrize("flags", [(), ("--contract", "coa"), ("--contract", "corpus")])
def test_a_ledger_with_load_errors_prints_no_contract(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]
) -> None:
    main = ledger(tmp_path, "2019-12-31 close Ausgaben:Lebensmittel\n")
    errors = reader.read(main, SOURCES).errors
    assert errors
    assert errors[0].startswith(f"{main}:")

    assert export(main, *flags) != 0

    assert_reported(capsys, *errors)


def test_a_refused_ledger_prints_no_contract(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "shared").mkdir()
    write(tmp_path / "shared", "extra.beancount", 'option "insert_pythonpath" "TRUE"\n')
    main = ledger(tmp_path, 'include "shared/extra.beancount"\n')

    assert export(main) != 0

    assert_reported(capsys, "insert_pythonpath")


@pytest.mark.parametrize(
    ("plugin", "reported"),
    [
        (
            "__plugins__ = ['run']\n"
            "def run(entries, options_map):\n"
            "    raise RuntimeError('the plugin broke')\n",
            [
                'Error applying plugin "autobook_test_export_failing": '
                "RuntimeError: the plugin broke"
            ],
        ),
        (
            "__plugins__ = ['run']\n"
            "def run(entries, options_map):\n"
            "    try:\n"
            "        raise ValueError('the first fault')\n"
            "    except ValueError as exc:\n"
            "        raise RuntimeError('the plugin broke') from exc\n",
            [
                'Error applying plugin "autobook_test_export_failing": '
                "ValueError: the first fault",
                "The above exception was the direct cause of the following exception:",
                "RuntimeError: the plugin broke",
            ],
        ),
        (
            # The second sub-exception was raised, so it has a traceback of its own.
            "__plugins__ = ['run']\n"
            "def fail():\n"
            "    raise KeyError('the second fault')\n"
            "def run(entries, options_map):\n"
            "    try:\n"
            "        fail()\n"
            "    except KeyError as exc:\n"
            "        second = exc\n"
            "    first = ValueError('the first fault')\n"
            "    raise ExceptionGroup('the plugin broke', [first, second])\n",
            [
                'Error applying plugin "autobook_test_export_failing": '
                "ExceptionGroup: the plugin broke (2 sub-exceptions)",
                "| ValueError: the first fault",
                "| KeyError: 'the second fault'",
            ],
        ),
        (
            None,
            [
                'Error importing "autobook_test_export_failing": '
                "ModuleNotFoundError: No module named 'autobook_test_export_failing'"
            ],
        ),
    ],
    ids=["raises", "raises-chained", "raises-group", "missing"],
)
def test_a_plugin_beancount_reports_with_a_traceback_is_reported_without_frames(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    plugin: str | None,
    reported: list[str],
) -> None:
    # Beancount makes these load errors whose message is the whole traceback.
    if plugin is not None:
        write(tmp_path, "autobook_test_export_failing.py", plugin)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "autobook_test_export_failing", raising=False)
    main = ledger(tmp_path, 'plugin "autobook_test_export_failing"\n')
    (error,) = reader.read(main, SOURCES).errors
    assert "Traceback" in error

    assert export(main) != 0

    out, err = capsys.readouterr()
    assert out == ""
    # The reader's location and Beancount's words, then every exception, in order.
    lines = [line.strip() for line in err.splitlines()]
    first, *rest = reported
    after = lines[lines.index(f"<load>:0: {first}") + 1 :]
    assert [line for line in after if line in rest] == rest
    # No stack frames: no header, no frame, no source line, no markers.
    assert "Traceback" not in err
    assert 'File "' not in err
    assert not [line for line in lines if line.startswith(("raise ", "fail()", "~", "^"))]


@pytest.mark.parametrize(
    ("plugin", "reasons"),
    [
        # Beancount turns none of these into a load error.
        (
            "raise RuntimeError('the plugin broke')\n",
            ["cannot read the ledger: RuntimeError: the plugin broke"],
        ),
        (
            "raise ExceptionGroup('the plugin broke', [ValueError('the inner fault')])\n",
            [
                "cannot read the ledger: ExceptionGroup: the plugin broke (1 sub-exception)",
                "| ValueError: the inner fault",
            ],
        ),
        ("raise SystemExit(0)\n", ["cannot read the ledger: SystemExit: 0"]),
        (
            "__plugins__ = ['run']\ndef run(entries, options_map):\n    raise SystemExit(0)\n",
            ["cannot read the ledger: SystemExit: 0"],
        ),
    ],
    ids=[
        "raises-on-import",
        "raises-group-on-import",
        "exits-0-on-import",
        "exits-0-while-loading",
    ],
)
def test_a_plugin_that_ends_the_load_prints_no_contract(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    plugin: str,
    reasons: list[str],
) -> None:
    write(tmp_path, "autobook_test_export_broken.py", plugin)
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "autobook_test_export_broken", raising=False)
    main = ledger(tmp_path, 'plugin "autobook_test_export_broken"\n')

    assert export(main) != 0

    assert_reported(capsys, *reasons)


@pytest.mark.parametrize("name", ["absent.beancount", "."])
def test_a_ledger_path_that_is_not_a_file_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    main = tmp_path / name

    assert export(main) == 2

    assert_reported(capsys, str(main), "is not a file")


@pytest.mark.parametrize("account", ["Aktiva:Sparkonto", "Aktiva", "Assets:Girokonto", ""])
def test_a_source_account_the_ledger_does_not_open_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], account: str
) -> None:
    # Beside one the ledger does open: every source account is checked.
    assert export(ledger(tmp_path), "--source-account", account) == 2

    assert_reported(capsys, f"opens no account {account!r}")


@pytest.mark.parametrize(
    ("argv", "reason"),
    [
        (("export", "--source-account", SOURCE), "--ledger"),
        (("export", "--ledger", "main.beancount"), "--source-account"),
        (
            ("export", "--ledger", "a", "--source-account", SOURCE, "--contract", "existing"),
            "--contract",
        ),
        ((), "command"),
    ],
)
def test_incomplete_or_unknown_arguments_are_usage_errors(
    capsys: pytest.CaptureFixture[str], argv: tuple[str, ...], reason: str
) -> None:
    assert autobook(*argv) == 2

    assert_reported(capsys, reason)


class _FullDisk(io.StringIO):
    def write(self, text: str) -> int:
        raise OSError(28, "No space left on device")


@pytest.mark.parametrize(
    "stdout",
    # None is what Python makes of a standard output that was closed at start.
    [_FullDisk(), None],
    ids=["full-disk", "closed"],
)
def test_output_that_cannot_be_written_is_reported(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    stdout: io.StringIO | None,
) -> None:
    main = ledger(tmp_path)
    monkeypatch.setattr(sys, "stdout", stdout)

    assert export(main) != 0

    err = capsys.readouterr().err
    assert "cannot write to standard output" in err
    assert "Traceback" not in err
