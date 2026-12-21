"""The candidate file, ``autobook trial mine`` and ``autobook rules accept`` (#242).

Proposal 0004 section 4 and R2, proposal 0005 section 4.2. The commands run over a
synthetic corpus, ``coa`` and rules file in ``tmp_path`` (passed with ``--rules``) and a
staging store found through ``XDG_DATA_HOME``, seeded and read back with the standard
library's ``sqlite3``. Every memo, merchant, creditor ID and account is invented; the gates
and bars are test inputs, not a recommendation.

The names this adds are imported inside test bodies, never at module level or in a
fixture, so that a missing one fails a test and not the collection.
"""

from __future__ import annotations

import contextlib
import datetime
import hashlib
import importlib
import os
import re
import sqlite3
import stat
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from autobook import contracts

CHECKING = "Assets:Checking"
FOOD = "Expenses:Food"
FUN = "Expenses:Fun"
POWER = "Expenses:Power"
BOOKS = "Expenses:Books"
BUILD = "Expenses:Build"
CLOSED = "Expenses:Closed"

CREDITOR = "DE98ZZZ09999999999"
POWER_MEMO = f"CRED+{CREDITOR} SVWZ+ABSCHLAG"
# What no message may quote: a token, a memo, a creditor ID, an account.
SECRETS = ("ZETA", "KAPPA", "OMEGA", "ABSCHLAG", CREDITOR, "Assets:", "Expenses:")

CUTOFF = "2025-01-01"
BARS = ("--min-precision", "0.9", "--min-held-out", "3")

# The user's own rules file, in the user's own layout: it is only ever appended to.
HAND_WRITTEN = """# my rules   (keep this comment)
version=1
[[rule]]
id = "by-hand"
match = { pattern = '^HANDMADE(?!\\w)' }
target   = "Expenses:Fun"
"""


def _day(text: str) -> datetime.date:
    return datetime.date.fromisoformat(text)


def _corpus_row(memo: str, destination: str, day: str) -> contracts.CorpusRow:
    return contracts.CorpusRow(
        raw_memo=memo,
        amount_cents=1290,
        sign="out",
        source_account=tuple(CHECKING.split(":")),
        destination_account=tuple(destination.split(":")),
        post_date=_day(day),
    )


def _monthly(memo: str, destination: str, year: int, months: range) -> list[Any]:
    return [_corpus_row(memo, destination, f"{year}-{month:02d}-05") for month in months]


def _history(*, zeta_held: int = 4, zeta_wrong: int = 1) -> list[Any]:
    """Four merchants. Held out from 2025-01-01: the power supplier 3 of 3 right (meets
    the bars), ZETA 4 of 5 (precision below), OMEGA 2 of 2 (too few rows), KAPPA none."""
    return [
        *_monthly(POWER_MEMO, POWER, 2024, range(1, 9)),
        *_monthly(POWER_MEMO, POWER, 2025, range(1, 4)),
        *_monthly("ZETA MARKT", FOOD, 2024, range(1, 13)),
        *_monthly("ZETA MARKT", FOOD, 2025, range(1, 1 + zeta_held)),
        *(_corpus_row("ZETA MARKT", FUN, f"2025-05-{9 + n:02d}") for n in range(zeta_wrong)),
        *_monthly("KAPPA VERLAG", BOOKS, 2024, range(1, 9)),
        *_monthly("OMEGA BAUHOF", BUILD, 2024, range(1, 9)),
        *_monthly("OMEGA BAUHOF", BUILD, 2025, range(1, 3)),
    ]


def _digest(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


@pytest.fixture(autouse=True)
def descriptor_1_restored() -> Iterator[None]:
    """The commands may leave descriptor 1 on standard error; put it back."""
    saved = os.dup(1)
    try:
        yield
    finally:
        os.dup2(saved, 1)
        os.close(saved)


# --- the candidate file as the user sees it ----------------------------------------------

# id, status, tier, match, target, held-out coverage and precision come first.
_LINE = re.compile(
    r"^(?P<id>[0-9a-f]{16}) +(?P<status>\S+) +(?P<tier>[14]) +"
    r"(?P<match>\"(?:[^\"\\]|\\.)*\") +(?P<target>\S+) +(?P<coverage>\d+) +"
    r"(?P<precision>\S+) +(?P<rest>.*)$",
    re.MULTILINE,
)
# What each merchant's match column holds.
POWER_KEY, ZETA, KAPPA, OMEGA = CREDITOR, "ZETA", "KAPPA", "OMEGA"


def _candidates(text: str) -> dict[str, re.Match[str]]:
    found = {}
    for line in _LINE.finditer(text):
        (word,) = [w for w in (POWER_KEY, ZETA, KAPPA, OMEGA) if w in line["match"]]
        assert word not in found
        found[word] = line
    return found


def _cid(text: str, word: str) -> str:
    return _candidates(text)[word]["id"]


def _number(text: str, word: str) -> int:
    """The line number of the candidate's line."""
    return text[: _candidates(text)[word].start()].count("\n") + 1


def _set(text: str, word: str, **columns: str) -> str:
    """``text`` with columns of one candidate line replaced."""
    line = _candidates(text)[word]
    edited = line.group(0)
    for name in sorted(columns, key=line.start, reverse=True):
        start, end = line.start(name) - line.start(), line.end(name) - line.start()
        edited = edited[:start] + columns[name] + edited[end:]
    return text[: line.start()] + edited + text[line.end() :]


# --- the world ----------------------------------------------------------------------------


class World:
    def __init__(self, root: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self.root = root
        self.capsys = capsys
        self.store = root / "data" / "autobook" / "staging.sqlite3"
        self.rules = root / "rules.toml"
        self.out = root / "candidates.txt"
        self.corpus = root / "corpus.json"
        self.coa = root / "coa.json"
        self.normaliser = root / "normaliser"
        self.normaliser.mkdir()

        accounts: list[tuple[str, contracts.Root, str | None]] = [
            (CHECKING, "assets", None),
            *((name, "expenses", None) for name in (FOOD, FUN, POWER, BOOKS, BUILD)),
            (CLOSED, "expenses", "2025-06-30"),
        ]
        coa = contracts.CoaContract(
            accounts=tuple(
                contracts.CoaAccount(
                    tuple(name.split(":")),
                    root_name,
                    _day("2020-01-01"),
                    None if close is None else _day(close),
                    (),
                )
                for name, root_name, close in accounts
            )
        )
        self.coa.write_text(contracts.coa_to_json(coa), encoding="utf-8")
        self.history(_history())
        self.write_rules(HAND_WRITTEN)

    def history(self, rows: list[Any]) -> None:
        document = contracts.corpus_to_json(contracts.CorpusContract(rows=tuple(rows)))
        self.corpus.write_text(document, encoding="utf-8")

    def write_rules(self, text: str) -> bytes:
        self.rules.write_text(text, encoding="utf-8")
        self.rules.chmod(0o600)
        return self.rules.read_bytes()

    def loaded(self) -> Any:
        return importlib.import_module("autobook.pipeline.rules").load(self.rules)

    def rule(self, candidate: str) -> Any:
        (found,) = [r for r in self.loaded().rules if r.id == f"mined-{candidate}"]
        return found

    # --- staging --------------------------------------------------------------------------

    def v2_store(self) -> None:
        """A staging store as the base leaves it: schema version 2."""
        staging = importlib.import_module("autobook.staging")
        self.store.parent.mkdir(parents=True, mode=0o700)
        db = sqlite3.connect(self.store)
        try:
            db.executescript(staging._SCHEMA_1 + staging._SCHEMA_2)
            db.execute("PRAGMA user_version = 2")
        finally:
            db.close()
        self.store.chmod(0o600)

    def sql(self, query: str, *values: Any) -> list[tuple[Any, ...]]:
        db = sqlite3.connect(self.store)
        try:
            with db:
                return list(db.execute(query, values))
        finally:
            db.close()

    def version(self) -> int:
        return int(self.sql("PRAGMA user_version")[0][0])

    def recorded(self) -> tuple[list[tuple[Any, ...]], list[tuple[Any, ...]]]:
        """The acceptance and the rejection records; none in a version 2 store."""
        if self.version() < 3:
            return [], []
        return (
            self.sql(
                "SELECT rule_id, held_out_coverage, held_out_correct, min_precision,"
                " min_held_out, mined_cutoff FROM rule_acceptances ORDER BY sequence"
            ),
            self.sql(
                "SELECT candidate_id, held_out_coverage, held_out_correct FROM rule_rejections"
            ),
        )

    # --- the commands ---------------------------------------------------------------------

    def run(self, *argv: str) -> tuple[int, str, str]:
        cli = importlib.import_module("autobook.cli")
        try:
            code = cli.main(list(argv))
        except SystemExit as exc:  # argparse refused the arguments
            code = int(str(exc.code))
        out, err = self.capsys.readouterr()
        return code, out, err

    def mine_command(
        self, *extra: str, bars: tuple[str, ...] = BARS, cutoff: bool = True
    ) -> tuple[int, str, str]:
        return self.run(
            "trial",
            "mine",
            "--corpus",
            str(self.corpus),
            "--coa",
            str(self.coa),
            "--out",
            str(self.out),
            "--rules",
            str(self.rules),
            "--max-distance",
            "0.5",
            "--min-margin",
            "0.5",
            "--normaliser-dir",
            str(self.normaliser),
            *(("--cutoff", CUTOFF) if cutoff else ()),
            *bars,
            *extra,
        )

    def mine(self, *extra: str, bars: tuple[str, ...] = BARS, cutoff: bool = True) -> str:
        code, out, err = self.mine_command(*extra, bars=bars, cutoff=cutoff)
        assert (code, out) == (0, ""), err
        for secret in SECRETS:
            assert secret not in err
        return self.out.read_text(encoding="utf-8")

    def accept(self, saved: str | None = None, *extra: str) -> tuple[int, str]:
        """``rules accept`` on ``--out`` as it is, or with ``saved`` written over it."""
        if saved is not None:
            self.out.write_text(saved, encoding="utf-8")
        code, out, err = self.run(
            "rules",
            "accept",
            "--from",
            str(self.out),
            "--coa",
            str(self.coa),
            "--rules",
            str(self.rules),
            *extra,
        )
        assert out == ""
        return code, err

    def accepted(self, saved: str, *extra: str) -> None:
        code, err = self.accept(saved, *extra)
        assert code == 0, err

    def refused(self, saved: str, code: int, *extra: str) -> str:
        """``rules accept`` refuses: nothing changes, and nothing private is said."""
        self.out.write_text(saved, encoding="utf-8")
        before = (_digest(self.rules), _digest(self.store))
        found, err = self.accept(None, *extra)
        assert found == code, err
        assert (_digest(self.rules), _digest(self.store)) == before
        for secret in SECRETS:
            assert secret not in err
        return err


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> World:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    (tmp_path / "data").mkdir()
    return World(tmp_path, capsys)


# --- A1: the round trip -------------------------------------------------------------------


def test_trial_mine_writes_a_private_file_with_one_line_per_candidate(world: World) -> None:
    text = world.mine()

    assert stat.S_IMODE(world.out.stat().st_mode) == 0o600
    lines = _candidates(text)
    assert set(lines) == {POWER_KEY, ZETA, KAPPA, OMEGA}
    assert len([x for x in text.splitlines() if not x.startswith("#")]) == 4
    shown = {
        word: (m["status"], m["tier"], m["target"], m["coverage"], m["precision"])
        for word, m in lines.items()
    }
    assert shown == {
        POWER_KEY: ("?", "1", POWER, "3", "1.0000"),
        ZETA: ("?", "4", FOOD, "5", "0.8000"),
        OMEGA: ("?", "4", BUILD, "2", "1.0000"),
        KAPPA: ("?", "4", BOOKS, "0", "-"),  # unproven, never 1.0
    }
    # Every disagreeing held-out row is a comment under its candidate, and only there.
    below = text[lines[ZETA].end() :].splitlines()[1]
    assert below.startswith("#")
    assert "2025-05-09" in below
    assert FUN in below
    assert text.count("disagrees") == 1


def test_every_disagreeing_row_is_shown(world: World) -> None:
    world.history(_history(zeta_wrong=3))
    text = world.mine()
    assert [day for day in ("2025-05-09", "2025-05-10", "2025-05-11") if day in text] == [
        "2025-05-09",
        "2025-05-10",
        "2025-05-11",
    ]
    assert text.count("disagrees") == 3


@pytest.mark.parametrize(
    ("word", "memo", "target", "held_out"),
    [(POWER_KEY, POWER_MEMO, POWER, (3, 3)), (ZETA, "ZETA MARKT", FOOD, (5, 4))],
    ids=["creditor-id", "memo-pattern"],
)
def test_an_accepted_candidate_is_appended_and_fires(
    world: World, word: str, memo: str, target: str, held_out: tuple[int, int]
) -> None:
    before = world.rules.read_bytes()
    text = world.mine()
    candidate = _cid(text, word)

    world.accepted(_set(text, word, status="a"))

    after = world.rules.read_bytes()
    assert after.startswith(before)  # appended: not one of the user's bytes is rewritten
    assert after.count(b"[[rule]]") == before.count(b"[[rule]]") + 1
    assert stat.S_IMODE(world.rules.stat().st_mode) == 0o600
    rule = world.rule(candidate)
    assert (rule.created_by, rule.mined_cutoff) == ("mined", _day(CUTOFF))
    assert (rule.held_out.coverage, rule.held_out.correct) == held_out
    assert (":".join(rule.source), rule.sign, ":".join(rule.target)) == (
        CHECKING,
        "out",
        target,
    )

    rules = importlib.import_module("autobook.pipeline.rules")
    normaliser = importlib.import_module("autobook.pipeline.normaliser")
    row = rules.row_from_memo(
        memo,
        normaliser.load(world.normaliser),
        source_account=tuple(CHECKING.split(":")),
        sign="out",
        date=_day("2026-08-01"),
        amount_cents=1290,
        currency="EUR",
    )
    coa = contracts.coa_from_json(world.coa.read_text(encoding="utf-8"))
    decided = rules.classify(row, world.loaded(), coa)
    assert (decided.method, decided.rule_id) == ("rule", f"mined-{candidate}")
    assert decided.account == tuple(target.split(":"))

    # #32's renderer, on a row staged with that classification.
    world.sql(
        "INSERT INTO proposals (source_account, line_key, statement_checksum, proposal_id,"
        " post_date, amount, currency, name, raw_memo, status, ts, disposition,"
        " proposed_account, method, rule_id) VALUES (?, 'k', 'c0ffee',"
        " 'AB-01JZA1B2C3D4E5F6G7H8J9K0MN', '2026-08-01', -1290, 'EUR', 'NAME', ?,"
        " 'pending', '2026-08-02T00:00:00+00:00', 'create', ?, ?, ?)",
        CHECKING,
        memo,
        target,
        decided.method,
        decided.rule_id,
    )
    code, out, err = world.run("review-file")
    assert code == 0, err
    assert f"rule mined-{candidate}" in out


def test_one_accept_records_in_staging_what_was_accepted(world: World) -> None:
    text = world.mine()
    world.accepted(_set(_set(text, POWER_KEY, status="a"), ZETA, status="a"))

    accepted, rejected = world.recorded()
    assert world.version() == 3
    assert sorted(accepted) == sorted(
        [
            (f"mined-{_cid(text, POWER_KEY)}", 3, 3, "0.9", 3, CUTOFF),
            (f"mined-{_cid(text, ZETA)}", 5, 4, "0.9", 3, CUTOFF),
        ]
    )
    assert rejected == []
    assert stat.S_IMODE(world.store.stat().st_mode) == 0o600


def test_a_rules_file_without_a_final_newline_still_loads(world: World) -> None:
    before = world.write_rules("version = 1")
    text = world.mine()
    world.accepted(_set(text, ZETA, status="a"))
    assert world.rules.read_bytes().startswith(before + b"\n")
    assert [r.id for r in world.loaded().rules] == [f"mined-{_cid(text, ZETA)}"]


def test_the_default_rules_file_is_used_without_rules(world: World) -> None:
    default = world.root / "config" / "autobook" / "rules.toml"
    text = world.mine()
    world.out.write_text(_set(text, ZETA, status="a"), encoding="utf-8")
    argv = ("rules", "accept", "--from", str(world.out), "--coa", str(world.coa))

    # Autobook makes no rules file: one must be there.
    code, _, err = world.run(*argv)
    assert code == 2, err
    assert not default.exists()

    default.parent.mkdir(parents=True)
    default.write_text("version = 1\n", encoding="utf-8")
    default.chmod(0o600)
    code, _, err = world.run(*argv)
    assert code == 0, err
    assert f"mined-{_cid(text, ZETA)}".encode() in default.read_bytes()


def test_a_missing_default_rules_file_holds_no_rule(world: World) -> None:
    code, _, err = world.run(
        "trial",
        "mine",
        "--corpus",
        str(world.corpus),
        "--coa",
        str(world.coa),
        "--out",
        str(world.out),
        "--max-distance",
        "0.5",
        "--min-margin",
        "0.5",
        "--normaliser-dir",
        str(world.normaliser),
        "--cutoff",
        CUTOFF,
        *BARS,
    )
    assert code == 0, err
    assert _candidates(world.out.read_text(encoding="utf-8"))
    assert not (world.root / "config").exists()
    assert not world.store.exists()  # `trial mine` makes no store


def test_the_default_cutoff_is_twelve_months_before_the_newest_row(world: World) -> None:
    text = world.mine(cutoff=False)
    assert "cutoff=2024-05-09" in text.splitlines()[0]


def test_the_rules_files_ambiguity_flags_are_never_mined(world: World) -> None:
    world.write_rules('version = 1\nambiguity_flags = ["ZETA"]\n')
    assert set(_candidates(world.mine())) == {POWER_KEY, KAPPA, OMEGA}


@pytest.mark.parametrize(
    ("option", "value", "field"),
    [
        ("--min-precision", "1.01", "min_precision"),
        ("--min-precision", "-0.5", "min_precision"),
        ("--min-precision", "nan", "min_precision"),
        ("--min-held-out", "0", "min_held_out"),
        ("--min-held-out", "2.5", "min_held_out"),
    ],
)
def test_a_bar_out_of_range_is_a_usage_error(
    world: World, option: str, value: str, field: str
) -> None:
    bars = list(BARS)
    bars[bars.index(option) + 1] = value
    code, out, err = world.mine_command(bars=tuple(bars))
    assert (code, out) == (2, "")
    assert field in err
    assert not world.out.exists()


@pytest.mark.parametrize("missing", ["--min-precision", "--min-held-out"])
def test_both_bars_are_required(world: World, missing: str) -> None:
    bars = list(BARS)
    del bars[bars.index(missing) : bars.index(missing) + 2]
    code, _, err = world.mine_command(bars=tuple(bars))
    assert code == 2
    assert missing in err


# --- A2: rejection and the candidate ID ---------------------------------------------------


def test_a_rejected_candidate_is_not_offered_while_its_numbers_stand(world: World) -> None:
    before = world.rules.read_bytes()
    text = world.mine()
    candidate = _cid(text, ZETA)

    world.accepted(_set(text, ZETA, status="x"))

    assert world.rules.read_bytes() == before
    assert world.recorded() == ([], [(candidate, 5, 4)])
    assert set(_candidates(world.mine())) == {POWER_KEY, KAPPA, OMEGA}


@pytest.mark.parametrize(
    ("held", "wrong", "numbers"),
    [(5, 1, ("6", "0.8333")), (3, 2, ("5", "0.6000"))],
    ids=["coverage differs", "correct count differs"],
)
def test_a_rejected_candidate_returns_when_its_numbers_change(
    world: World, held: int, wrong: int, numbers: tuple[str, str]
) -> None:
    text = world.mine()
    world.accepted(_set(text, ZETA, status="x"))

    world.history(_history(zeta_held=held, zeta_wrong=wrong))
    again = _candidates(world.mine())[ZETA]

    assert again["id"] == _cid(text, ZETA)
    assert (again["coverage"], again["precision"]) == numbers


def test_the_id_is_the_mined_rule_and_holds_none_of_it(world: World) -> None:
    first = world.mine()
    second = world.mine()
    assert first == second
    ids = {word: m["id"] for word, m in _candidates(first).items()}
    assert len(set(ids.values())) == 4

    world.history(_history(zeta_held=6, zeta_wrong=2))  # only held-out rows differ
    third = _candidates(world.mine())
    assert {word: m["id"] for word, m in third.items()} == ids
    assert third[ZETA]["coverage"] == "8"

    mined = importlib.import_module("autobook.pipeline.rule_candidates")
    source, destination = tuple(CHECKING.split(":")), tuple(POWER.split(":"))
    given = mined.candidate_id(1, source, "out", CREDITOR, destination)
    assert given == ids[POWER_KEY]
    other = mined.candidate_id(1, source, "out", CREDITOR, tuple(FUN.split(":")))
    assert other != given


def test_a_candidate_already_in_the_rules_file_is_not_offered(world: World) -> None:
    text = world.mine()
    world.accepted(_set(text, ZETA, status="a"))
    assert set(_candidates(world.mine())) == {POWER_KEY, KAPPA, OMEGA}


# --- A3: strict, all or nothing -----------------------------------------------------------


def _duplicated(text: str) -> str:
    return text + _candidates(text)[ZETA].group(0) + "\n"


# Each edit of a file in which KAPPA is also marked `a`: what to do to it, the line that
# is named (the candidate's, the appended one or the header) and the reason.
_EDITS: dict[str, tuple[Callable[[str], str], str, str]] = {
    "unknown id": (lambda t: _set(t, ZETA, id="0123456789abcdef"), ZETA, "unknown ID"),
    "bad status": (lambda t: _set(t, ZETA, status="y"), ZETA, "unknown status"),
    "two statuses": (lambda t: _set(t, ZETA, status="ax"), ZETA, "unknown status"),
    "duplicated id": (_duplicated, "end", "occurs twice"),
    "no such target": (
        lambda t: _set(t, ZETA, target="Expenses:Nowhere"),
        ZETA,
        "not an open account",
    ),
    "closed target": (
        lambda t: _set(t, ZETA, status="a", target=CLOSED),
        ZETA,
        "not an open account",
    ),
    "target is source": (
        lambda t: _set(t, ZETA, status="a", target=CHECKING),
        ZETA,
        "the source account",
    ),
    "edited coverage": (lambda t: _set(t, ZETA, coverage="50"), ZETA, "was changed"),
    "edited precision": (lambda t: _set(t, ZETA, precision="1.0000"), ZETA, "was changed"),
    "edited correct count": (
        lambda t: _set(t, ZETA, rest="5" + _candidates(t)[ZETA]["rest"][1:]),
        ZETA,
        "was changed",
    ),
    "edited match": (
        lambda t: _set(t, ZETA, match=_candidates(t)[ZETA]["match"].replace("ZETA", "ZETAS")),
        "line of ZETA",
        "was changed",
    ),
    "edited cutoff": (
        lambda t: t.replace("cutoff=2025-01-01", "cutoff=2024-01-01"),
        "first candidate",
        "was changed",
    ),
    "edited precision bar": (
        lambda t: t.replace("min-precision=0.9", "min-precision=0.5"),
        "first candidate",
        "was changed",
    ),
    "edited held-out bar": (
        lambda t: t.replace("min-held-out=3", "min-held-out=1"),
        "first candidate",
        "was changed",
    ),
    "malformed bar": (
        lambda t: t.replace("min-held-out=3", "min-held-out=x"),
        "header",
        "malformed",
    ),
    "not a line": (lambda t: t + "junk\n", "end", "not a candidate line"),
}


@pytest.mark.parametrize("case", sorted(_EDITS))
def test_a_bad_file_changes_nothing(world: World, case: str) -> None:
    world.v2_store()
    edit, where, reason = _EDITS[case]
    text = _set(world.mine(), KAPPA, status="a")
    saved = edit(text)
    first = min(_number(text, w) for w in (POWER_KEY, ZETA, KAPPA, OMEGA))
    line = {
        "end": text.count("\n") + 1,
        "header": 1,
        "first candidate": first,
        "line of ZETA": _number(text, ZETA),
        ZETA: _number(text, ZETA),
    }[where]

    err = world.refused(saved, 5)

    assert f"line {line}:" in err
    assert reason in err
    assert world.version() == 2
    # The same file without the fault is accepted.
    world.accepted(text)
    assert world.version() == 3


@pytest.mark.parametrize("held", ["by an earlier accept", "by hand"])
def test_a_rule_id_already_in_the_rules_file_refuses_the_file(world: World, held: str) -> None:
    text = world.mine()
    saved = _set(_set(text, KAPPA, status="a"), ZETA, status="a")
    if held == "by hand":
        world.write_rules(
            f'version = 1\n[[rule]]\nid = "mined-{_cid(text, ZETA)}"\n'
            f'match = {{ pattern = "^X(?!\\\\w)" }}\ntarget = "{FUN}"\n'
        )
    else:
        world.accepted(_set(text, ZETA, status="a"))

    err = world.refused(saved, 5)

    assert f"line {_number(saved, ZETA)}:" in err
    assert "already holds" in err


@pytest.mark.parametrize("mode", [0o640, 0o604, 0o660])
def test_a_candidate_file_others_can_reach_is_refused(world: World, mode: int) -> None:
    world.v2_store()
    text = _set(world.mine(), ZETA, status="a")
    world.out.write_text(text, encoding="utf-8")
    world.out.chmod(mode)

    err = world.refused(text, 5)

    assert "candidate file is refused" in err
    world.out.chmod(0o600)
    world.accepted(text)


def test_a_rules_file_that_cannot_take_a_table_is_left_alone(world: World) -> None:
    world.v2_store()
    world.write_rules("version = 1\nrule = []\n")
    err = world.refused(_set(world.mine(), ZETA, status="a"), 2)
    assert "cannot take a rule" in err


def test_accept_makes_no_rules_file_and_says_what_to_make(world: World) -> None:
    world.v2_store()
    text = _set(world.mine(), ZETA, status="a")
    world.rules.unlink()
    staging_before = _digest(world.store)

    code, err = world.accept(text)

    assert code == 2, err
    assert "`version = 1`" in err
    assert not world.rules.exists()
    assert _digest(world.store) == staging_before
    world.write_rules("version = 1\n")
    world.accepted(text)


def test_a_rules_file_others_can_reach_is_refused(world: World) -> None:
    world.v2_store()
    text = _set(world.mine(), ZETA, status="a")
    world.rules.chmod(0o640)
    world.refused(text, 2)
    world.rules.chmod(0o600)
    world.accepted(text)


# --- A4: unproven means auto = false ------------------------------------------------------


def test_auto_needs_both_bars(world: World) -> None:
    text = world.mine()
    saved = text
    for word in (POWER_KEY, ZETA, KAPPA, OMEGA):
        saved = _set(saved, word, status="a")

    world.accepted(saved)

    auto = {w: world.rule(_cid(text, w)).auto for w in (POWER_KEY, ZETA, KAPPA, OMEGA)}
    assert auto == {POWER_KEY: True, ZETA: False, KAPPA: False, OMEGA: False}
    held = world.rule(_cid(text, KAPPA)).held_out
    assert (held.coverage, held.correct) == (0, 0)


@pytest.mark.parametrize(
    ("precision", "rows", "auto"),
    [
        ("0.8", "5", True),  # exactly on both bars
        ("0.800000000001", "5", False),
        ("0.8", "6", False),
        ("0", "1", True),
    ],
)
def test_the_bars_are_met_exactly(world: World, precision: str, rows: str, auto: bool) -> None:
    text = world.mine(bars=("--min-precision", precision, "--min-held-out", rows))
    world.accepted(_set(_set(text, ZETA, status="a"), KAPPA, status="a"))
    assert world.rule(_cid(text, ZETA)).auto is auto
    assert world.rule(_cid(text, KAPPA)).auto is False  # unproven, whatever the bars


def test_an_edited_open_target_is_booked_but_not_pre_marked(world: World) -> None:
    """The held-out score measured the mined destination, not the one typed over it."""
    text = world.mine()
    world.accepted(_set(text, POWER_KEY, status="a", target=FUN))

    rule = world.rule(_cid(text, POWER_KEY))
    assert (":".join(rule.target), rule.auto, rule.held_out) == (FUN, False, None)


# --- A5: privacy (every refusal above checks standard error too) --------------------------


def test_an_unreadable_coa_is_not_quoted(world: World) -> None:
    world.v2_store()
    text = _set(world.mine(), ZETA, status="a")
    world.coa.write_text('{"contract": "Expenses:ZETA"}', encoding="utf-8")
    world.refused(text, 2)


# --- A6: concurrency ----------------------------------------------------------------------


@pytest.mark.parametrize("status", ["a", "x"])
def test_a_second_accept_is_refused_while_the_first_holds_staging(
    world: World, monkeypatch: pytest.MonkeyPatch, status: str
) -> None:
    staging = importlib.import_module("autobook.staging")
    monkeypatch.setattr(staging, "_BUSY_SECONDS", 0.1)
    world.v2_store()
    saved = _set(world.mine(), ZETA, status=status)

    first = sqlite3.connect(world.store, isolation_level=None)
    try:
        first.execute("BEGIN IMMEDIATE")
        err = world.refused(saved, 2)
        assert "in use by another run" in err
    finally:
        first.close()

    world.accepted(saved)
    assert sum(map(len, world.recorded())) == 1


def test_a_rules_file_changed_before_the_append_is_refused(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    staging = importlib.import_module("autobook.staging")
    original = staging.Store.transaction
    world.v2_store()
    saved = _set(world.mine(), ZETA, status="a")
    world.out.write_text(saved, encoding="utf-8")
    edited = world.rules.read_bytes() + b"# edited meanwhile\n"
    before = _digest(world.store)

    @contextlib.contextmanager
    def edited_meanwhile(store: Any) -> Iterator[Any]:
        with original(store) as held:
            world.rules.write_bytes(edited)
            yield held

    with monkeypatch.context() as patch:
        patch.setattr(staging.Store, "transaction", edited_meanwhile)
        code, err = world.accept()

    assert code == 2, err
    assert "changed" in err
    assert (world.rules.read_bytes(), _digest(world.store)) == (edited, before)
    for secret in SECRETS:
        assert secret not in err
    world.accepted(saved)  # the file as it now stands, unchanged: it is added to
    assert world.rules.read_bytes().startswith(edited)


def test_a_failed_commit_takes_the_appended_rule_back(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    staging = importlib.import_module("autobook.staging")
    original = staging.Store.transaction
    world.v2_store()
    saved = _set(world.mine(), ZETA, status="a")

    @contextlib.contextmanager
    def failing_commit(store: Any) -> Iterator[Any]:
        with original(store) as held:
            yield held
            assert b"mined-" in world.rules.read_bytes()  # appended, not yet committed
            raise sqlite3.OperationalError("disk I/O error")

    with monkeypatch.context() as patch:
        patch.setattr(staging.Store, "transaction", failing_commit)
        world.refused(saved, 2)

    world.accepted(saved)
    assert world.rules.read_bytes().count(b"mined-") == 1


# --- A7: a version 2 store ----------------------------------------------------------------


@pytest.mark.parametrize("check", [False, True], ids=["decide", "decide --check"])
def test_decide_works_on_a_version_2_store_and_leaves_it_so(world: World, check: bool) -> None:
    """A regression guard: green with and without the change."""
    (world.root / "ledger.beancount").write_text(
        f"2020-01-01 open {CHECKING} EUR\n2020-01-01 open {FOOD}\n", encoding="utf-8"
    )
    config = world.root / "config.toml"
    config.write_text(
        '[ledger]\nmain = "ledger.beancount"\nowned = "autobook.beancount"\n'
        '[[sources]]\naccount = ["Assets", "Checking"]\nkind = "bank"\n'
        'bankid = "111000"\nacctid = "ACCT-0001"\naccttype = "CHECKING"\n'
        'ids = "bank"\ncurrencies = ["EUR"]\n',
        encoding="utf-8",
    )
    world.v2_store()
    world.sql(
        "INSERT INTO proposals (source_account, line_key, statement_checksum, proposal_id,"
        " post_date, amount, currency, name, raw_memo, status, ts, proposed_account)"
        " VALUES (?, 'k', 'c0ffee', 'AB-01JZA1B2C3D4E5F6G7H8J9K0MN', '2026-07-14', -4290,"
        " 'EUR', 'NAME', 'MEMO', 'pending', '2026-07-15T00:00:00+00:00', ?)",
        CHECKING,
        FOOD,
    )
    code, review, err = world.run("review-file")
    assert code == 0, err
    # `review-file` upgrades the store where there is something to upgrade to: take that
    # back, so that `decide` meets the store a version 2 run left.
    for table in ("rule_acceptances", "rule_rejections"):
        world.sql(f"DROP TABLE IF EXISTS {table}")
    world.sql("PRAGMA user_version = 2")
    saved = world.root / "review.txt"
    saved.write_text(re.sub(r"(?m)^([0-9A-Z]+ +)\?", r"\1a", review), encoding="utf-8")
    saved.chmod(0o600)
    before = _digest(world.store)

    code, _, err = world.run(
        "decide", "--from", str(saved), "--config", str(config), *(["--check"] if check else [])
    )

    assert code == 0, err
    assert world.version() == 2
    assert (_digest(world.store) == before) is check
    assert world.sql("SELECT status FROM proposals") == [("pending" if check else "approved",)]


def test_review_file_upgrades_a_version_2_store(world: World) -> None:
    world.v2_store()
    code, _, err = world.run("review-file")
    assert code == 1, err
    assert world.version() == 3


def test_trial_mine_reads_a_version_2_store_without_writing_it(world: World) -> None:
    world.v2_store()
    before = _digest(world.store)
    assert set(_candidates(world.mine())) == {POWER_KEY, ZETA, KAPPA, OMEGA}
    assert (_digest(world.store), world.version()) == (before, 2)


@pytest.mark.parametrize("status", ["a", "x"])
def test_checking_a_file_records_nothing(world: World, status: str) -> None:
    world.v2_store()
    saved = _set(world.mine(), ZETA, status=status)
    rules, store = world.rules.read_bytes(), _digest(world.store)

    world.accepted(saved, "--check")

    assert (world.rules.read_bytes(), _digest(world.store)) == (rules, store)
    assert world.version() == 2


def test_checking_makes_no_store(world: World) -> None:
    world.accepted(_set(world.mine(), ZETA, status="a"), "--check")
    assert not world.store.parent.exists()


def test_a_file_with_no_decision_records_nothing(world: World) -> None:
    world.v2_store()
    text = world.mine()
    rules, store = world.rules.read_bytes(), _digest(world.store)
    world.accepted(text)
    assert (world.rules.read_bytes(), _digest(world.store)) == (rules, store)
