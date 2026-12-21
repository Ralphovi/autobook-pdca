"""The candidate file, ``autobook trial mine`` and ``autobook rules accept`` (#179).

Proposal 0004 section 4 and R2. The commands run over a synthetic corpus, ``coa``, ledger,
configuration and rules file in ``tmp_path``, and a staging store there, seeded and read
back with the standard library's ``sqlite3``. Every memo, merchant, creditor ID and
account is invented; the thresholds are test inputs, not a recommendation.

The names this adds are imported inside test bodies, never at module level or in a
fixture, so that a missing one fails a test and not the collection.
"""

from __future__ import annotations

import datetime
import importlib
import json
import os
import re
import sqlite3
import stat
import tomllib
from collections.abc import Iterator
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


def _history() -> list[Any]:
    """Four merchants. Held out from 2025-01-01: the power supplier 3 of 3 right (meets
    the bars), ZETA 4 of 5 (precision below), OMEGA 2 of 2 (too few rows), KAPPA none."""
    return [
        *_monthly(POWER_MEMO, POWER, 2024, range(1, 9)),
        *_monthly(POWER_MEMO, POWER, 2025, range(1, 4)),
        *_monthly("ZETA MARKT", FOOD, 2024, range(1, 13)),
        *_monthly("ZETA MARKT", FOOD, 2025, range(1, 5)),
        _corpus_row("ZETA MARKT", FUN, "2025-05-09"),
        *_monthly("KAPPA VERLAG", BOOKS, 2024, range(1, 9)),
        *_monthly("OMEGA BAUHOF", BUILD, 2024, range(1, 9)),
        *_monthly("OMEGA BAUHOF", BUILD, 2025, range(1, 3)),
    ]


@pytest.fixture(autouse=True)
def descriptor_1_restored() -> Iterator[None]:
    """The commands leave descriptor 1 on standard error; put it back."""
    saved = os.dup(1)
    try:
        yield
    finally:
        os.dup2(saved, 1)
        os.close(saved)


class World:
    def __init__(self, root: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self.root = root
        self.capsys = capsys
        self.store = root / "data" / "autobook" / "staging.sqlite3"
        self.config = root / "config" / "autobook" / "config.toml"
        self.rules = root / "config" / "autobook" / "rules.toml"
        self.out = root / "candidates.txt"
        self.corpus = root / "corpus.json"
        self.coa = root / "coa.json"
        self.normaliser = root / "normaliser"
        self.normaliser.mkdir()
        self.config.parent.mkdir(parents=True)

        accounts: list[tuple[str, contracts.Root, str | None]] = [
            (CHECKING, "assets", None),
            *((name, "expenses", None) for name in (FOOD, FUN, POWER, BOOKS, BUILD)),
            (CLOSED, "expenses", "2025-06-30"),
        ]
        ledger = ['option "operating_currency" "EUR"']
        for name, _, close in accounts:
            ledger.append(f"2020-01-01 open {name}")
            if close:
                ledger.append(f"{close} close {name}")
        (self.config.parent / "ledger.beancount").write_text(
            "\n".join(ledger) + "\n", encoding="utf-8"
        )
        self.config.write_text(
            '[ledger]\nmain = "ledger.beancount"\nowned = "autobook.beancount"\n'
            '[[sources]]\naccount = ["Assets", "Checking"]\nkind = "bank"\n'
            'bankid = "111000"\nacctid = "ACCT-0001"\naccttype = "CHECKING"\n'
            'ids = "bank"\ncurrencies = ["EUR"]\n',
            encoding="utf-8",
        )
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

    def history(self, rows: list[Any]) -> None:
        document = contracts.corpus_to_json(contracts.CorpusContract(rows=tuple(rows)))
        self.corpus.write_text(document, encoding="utf-8")

    # --- the commands -----------------------------------------------------------------

    def _run(self, *argv: str) -> tuple[int, str, str]:
        cli = importlib.import_module("autobook.cli")
        try:
            code = cli.main(list(argv))
        except SystemExit as exc:  # argparse refused the arguments
            code = int(str(exc.code))
        out, err = self.capsys.readouterr()
        return code, out, err

    def mine_command(self, *extra: str, bars: tuple[str, ...] = BARS) -> tuple[int, str, str]:
        return self._run(
            "trial",
            "mine",
            "--corpus",
            str(self.corpus),
            "--coa",
            str(self.coa),
            "--out",
            str(self.out),
            "--config",
            str(self.config),
            "--max-distance",
            "0.5",
            "--min-margin",
            "0.5",
            "--normaliser-dir",
            str(self.normaliser),
            "--cutoff",
            CUTOFF,
            *bars,
            *extra,
        )

    def mine(self, *extra: str, bars: tuple[str, ...] = BARS) -> str:
        code, out, err = self.mine_command(*extra, bars=bars)
        assert (code, out) == (0, ""), err
        return self.out.read_text(encoding="utf-8")

    def accept(self, saved: str | None = None, *extra: str) -> tuple[int, str]:
        """``rules accept`` on ``--out`` as it is, or with ``saved`` written over it."""
        if saved is not None:
            self.out.write_text(saved, encoding="utf-8")
        code, out, err = self._run(
            "rules", "accept", "--from", str(self.out), "--config", str(self.config), *extra
        )
        assert out == ""
        return code, err

    def accepted(self, saved: str, *extra: str) -> str:
        code, err = self.accept(saved, *extra)
        assert code == 0, err
        return err

    # --- staging and the rules file ---------------------------------------------------

    def sql(self, query: str, *values: Any) -> list[tuple[Any, ...]]:
        db = sqlite3.connect(self.store)
        try:
            with db:
                return list(db.execute(query, values))
        finally:
            db.close()

    def create_store(self) -> None:
        importlib.import_module("autobook.staging").open_store().close()

    def row(self, key: str, rule_id: str, *, method: str = "rule", create: bool = True) -> None:
        """A proposal the rule decided, on the base schema: no command writes one yet."""
        if create:
            self.create_store()
        self.sql(
            "INSERT INTO proposals (source_account, line_key, statement_checksum,"
            " proposal_id, post_date, amount, currency, name, raw_memo, status, ts, method,"
            " rule_id) VALUES (?, ?, 'c0ffee', ?, '2025-07-01', -1290, 'EUR', 'NAME', 'MEMO',"
            " 'pending', '2025-07-02T00:00:00+00:00', ?, ?)",
            CHECKING,
            key,
            f"AB-{key}",
            method,
            rule_id,
        )

    def correct(self, key: str, saved: str = "Income") -> None:
        """What `decide` writes for a row saved to another account (#194)."""
        self.sql(
            "UPDATE proposals SET human_correction = ?, status = 'approved' WHERE line_key = ?",
            json.dumps({"proposed": ["Expenses"], "saved": [saved]}),
            key,
        )

    def withdraw(self, key: str) -> None:
        """What `decide` writes for an approved row saved back as `?` (#194)."""
        self.sql(
            "UPDATE proposals SET human_correction = NULL, status = 'pending'"
            " WHERE line_key = ?",
            key,
        )

    def write_rules(self, text: str) -> bytes:
        self.rules.write_text(text, encoding="utf-8")
        self.rules.chmod(0o600)
        return self.rules.read_bytes()

    def loaded(self) -> Any:
        return importlib.import_module("autobook.pipeline.rules").load(self.rules)

    def rule(self, rule_id: str) -> Any:
        (found,) = [rule for rule in self.loaded().rules if rule.id == rule_id]
        return found

    def classify(self, memo: str) -> Any:
        """#42's cascade on a row, with what staging says is not to pre-mark."""
        rules = importlib.import_module("autobook.pipeline.rules")
        candidates = importlib.import_module("autobook.pipeline.rule_candidates")
        staging = importlib.import_module("autobook.staging")
        normaliser = importlib.import_module("autobook.pipeline.normaliser")
        row = rules.row_from_memo(
            memo,
            normaliser.load(self.normaliser),
            source_account=tuple(CHECKING.split(":")),
            sign="out",
            date=_day("2025-08-01"),
            amount_cents=1290,
            currency="EUR",
        )
        loaded = self.loaded()
        store = staging.open_store()
        try:
            not_auto = candidates.rules_not_auto(loaded, store)
        finally:
            store.close()
        coa = contracts.coa_from_json(self.coa.read_text(encoding="utf-8"))
        return rules.classify(row, loaded, coa, not_auto=not_auto)


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> World:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    (tmp_path / "data").mkdir()
    return World(tmp_path, capsys)


# --- reading and editing the candidate file ----------------------------------------------

_LINE = re.compile(
    r"^(?P<id>[0-9a-f]{16}) +(?P<status>\S) +(?P<tier>[14]) +(?P<match>\"(?:[^\"\\]|\\.)*\")"
    r" +(?P<target>\S+) +(?P<coverage>\d+) +(?P<precision>\S+) +(?P<source>\S+)"
    r" +(?P<sign>\S+) +(?P<mined>\S+) +(?P<offer>\S+) +(?P<check>[0-9a-f]{16})$",
    re.MULTILINE,
)
# The word each merchant's line holds in its match column.
POWER_KEY, ZETA, KAPPA, OMEGA = CREDITOR, "ZETA", "KAPPA", "OMEGA"


def _lines(text: str) -> list[dict[str, str]]:
    return [found.groupdict() for found in _LINE.finditer(text)]


def _line(text: str, word: str) -> dict[str, str]:
    (found,) = [line for line in _lines(text) if word in line["match"]]
    return found


def _rule_id(text: str, word: str) -> str:
    return f"mined-{_line(text, word)['id']}"


def _edit(text: str, word: str, **columns: str) -> str:
    """``text`` with columns of the line of ``word`` typed over."""
    (found,) = [m for m in _LINE.finditer(text) if word in m["match"]]
    line = found[0]
    for name, value in columns.items():
        match = _LINE.fullmatch(line)
        assert match is not None
        start, end = match.span(name)
        line = line[:start] + value + line[end:]
    return text[: found.start()] + line + text[found.end() :]


def _mark(text: str, status: str, *words: str) -> str:
    for word in words:
        text = _edit(text, word, status=status)
    return text


USER_RULES = """# my own rules, as I wrote them
version = 1
ambiguity_flags = ["AMAZON"]

[[rule]]
id = "mine-rent"   # a comment of mine
match = { pattern = '^MIETE(?!\\w)' }
target = "Expenses:Fun"
"""


# --- (1) the round trip ------------------------------------------------------------------


def test_the_candidate_file_shows_each_candidate_and_its_disagreeing_rows(
    world: World,
) -> None:
    text = world.mine()

    assert stat.S_IMODE(world.out.stat().st_mode) == 0o600
    found = _lines(text)
    assert len(found) == 4
    assert {line["status"] for line in found} == {"?"}
    zeta = _line(text, ZETA)
    assert (zeta["tier"], zeta["target"], zeta["coverage"], zeta["precision"]) == (
        "4",
        FOOD,
        "5",
        "4/5",
    )
    assert (zeta["source"], zeta["sign"], zeta["offer"]) == (CHECKING, "out", "new")
    power = _line(text, POWER_KEY)
    assert (power["tier"], power["coverage"], power["precision"]) == ("1", "3", "3/3")
    kappa = _line(text, KAPPA)
    assert (kappa["coverage"], kappa["precision"]) == ("0", "-")
    # The one disagreeing row, beneath ZETA's line and no other.
    beneath = text[text.index(zeta["id"]) :].split("\n")[1:]
    comments = [line for line in beneath[: _next_candidate(beneath)] if "2025-05-09" in line]
    (comment,) = comments
    assert comment.startswith("    #")
    assert "-12,90" in comment
    assert FUN in comment
    assert text.count("2025-05-09") == 1


def _next_candidate(lines: list[str]) -> int:
    return next((i for i, line in enumerate(lines) if _LINE.fullmatch(line)), len(lines))


def test_an_accepted_candidate_becomes_a_rule_that_fires(world: World) -> None:
    before = world.write_rules(USER_RULES)
    text = world.mine()
    rule_id = _rule_id(text, POWER_KEY)

    world.accepted(_mark(text, "a", POWER_KEY))

    after = world.rules.read_bytes()
    assert after.startswith(before)  # appended, the user's file as written
    assert stat.S_IMODE(world.rules.stat().st_mode) == 0o600
    assert [rule.id for rule in world.loaded().rules] == ["mine-rent", rule_id]
    rule = world.rule(rule_id)
    assert (rule.created_by, rule.auto, rule.creditor_id) == ("mined", True, CREDITOR)
    assert rule.mined_cutoff == _day(CUTOFF)
    assert (rule.held_out.coverage, rule.held_out.correct) == (3, 3)
    assert world.sql(
        "SELECT rule_id, corrections, coverage, correct FROM rule_acceptances"
    ) == [(rule_id, 0, 3, 3)]

    decided = world.classify(POWER_MEMO)
    assert (decided.method, decided.rule_id, decided.pre_markable) == ("rule", rule_id, True)
    review_file = importlib.import_module("autobook.pipeline.review_file")
    review = review_file.write_review_file(
        "01JZA1B2C3D4E5F6G7H8J9K0MN",
        [
            review_file.ReviewRow(
                proposal_id="AB-01JZA1B2C3D4E5F6G7H8J9K0MN",
                date=_day("2025-08-01"),
                amount=-1290,
                currency="EUR",
                source_account=CHECKING,
                description="NAME",
                destination=":".join(decided.account),
                method=decided.method,
                rule_id=decided.rule_id,
            )
        ],
    )
    assert f"#   rule {rule_id}\n" in review.text

    # Accepted, so not offered again.
    assert [line for line in _lines(world.mine()) if CREDITOR in line["match"]] == []
    assert len(_lines(world.out.read_text(encoding="utf-8"))) == 3


def test_accepting_creates_the_rules_file_where_there_is_none(world: World) -> None:
    text = world.mine()

    world.accepted(_mark(text, "a", ZETA))

    assert stat.S_IMODE(world.rules.stat().st_mode) == 0o600
    assert [rule.id for rule in world.loaded().rules] == [_rule_id(text, ZETA)]
    assert world.classify("ZETA MARKT").rule_id == _rule_id(text, ZETA)


def test_check_writes_nothing(world: World) -> None:
    before = world.write_rules(USER_RULES)
    text = world.mine()

    code, err = world.accept(_mark(text, "a", ZETA), "--check")

    assert code == 0, err
    assert world.rules.read_bytes() == before
    assert not world.store.exists()


def test_rules_given_by_option_and_without_a_final_newline(world: World) -> None:
    world.rules = world.root / "other.toml"
    before = world.write_rules("version = 1\n# no newline")
    text = world.mine("--rules", str(world.rules))

    world.accepted(_mark(text, "a", ZETA), "--rules", str(world.rules))

    assert world.rules.read_bytes().startswith(before + b"\n")
    assert [rule.id for rule in world.loaded().rules] == [_rule_id(text, ZETA)]
    assert _rule_id(text, ZETA)[6:] not in world.mine("--rules", str(world.rules))


def test_a_pattern_with_backslashes_and_quotes_round_trips(world: World) -> None:
    memo = 'ZETA "A\\B" (X)*'
    world.history(_monthly(memo, FOOD, 2024, range(1, 13)))
    text = world.mine()
    (line,) = _lines(text)

    world.accepted(_edit(text, ZETA, status="a"))

    document = tomllib.loads(world.rules.read_text(encoding="utf-8"))
    pattern = document["rule"][0]["match"]["pattern"]
    assert '"' in pattern
    assert "\\\\" in pattern  # the token's backslash, escaped in the pattern
    assert tomllib.loads(f"k = {line['match']}")["k"] == pattern
    assert world.classify(memo).rule_id == f"mined-{line['id']}"


def test_an_edited_open_target_is_booked_but_not_pre_marked(world: World) -> None:
    text = world.mine()
    rule_id = _rule_id(text, POWER_KEY)

    world.accepted(_edit(text, POWER_KEY, status="a", target=FUN))

    rule = world.rule(rule_id)
    assert (rule.target, rule.auto, rule.held_out) == (tuple(FUN.split(":")), False, None)
    assert not world.classify(POWER_MEMO).pre_markable


# --- (2) rejection -----------------------------------------------------------------------


@pytest.mark.parametrize(
    "extra",
    [
        [("ZETA MARKT", FOOD)],  # the coverage and the correct count differ
        [("ZETA MARKT", FUN)],  # the coverage differs, the correct count does not
    ],
)
def test_a_rejected_candidate_stays_out_until_its_numbers_change(
    world: World, extra: list[tuple[str, str]]
) -> None:
    text = world.mine()
    rejected = _line(text, ZETA)["id"]

    world.accepted(_mark(text, "x", ZETA))

    assert not world.rules.exists()
    again = world.mine()
    assert rejected not in again
    assert len(_lines(again)) == 3

    world.history([*_history(), *(_corpus_row(memo, to, "2025-06-09") for memo, to in extra)])
    assert _line(world.mine(), ZETA)["id"] == rejected


# --- (3) strict, all or nothing ----------------------------------------------------------


def _twice(text: str, word: str) -> str:
    (found,) = [m for m in _LINE.finditer(text) if word in m["match"]]
    return text + found[0] + "\n"


@pytest.mark.parametrize(
    ("fault", "reason"),
    [
        (lambda t: _edit(t, KAPPA, id="0123456789abcdef"), "unknown candidate id"),
        (lambda t: _edit(t, KAPPA, mined=FUN, target=FUN), "unknown candidate id"),
        (lambda t: _edit(t, KAPPA, status="y"), "unknown status"),
        (lambda t: _twice(t, KAPPA), "duplicated candidate id"),
        (lambda t: _edit(t, KAPPA, target="Expenses:Nowhere"), "not an open account"),
        (lambda t: _edit(t, KAPPA, target=CLOSED), "not an open account"),
        (lambda t: _edit(t, KAPPA, target=CHECKING), "the source account"),
    ],
)
def test_one_fault_refuses_the_whole_file(world: World, fault: Any, reason: str) -> None:
    before = world.write_rules(USER_RULES)
    saved = fault(_mark(_mark(world.mine(), "a", POWER_KEY), "x", ZETA))
    assert saved != world.out.read_text(encoding="utf-8")
    faulty = [n for n, line in enumerate(saved.split("\n"), 1) if _LINE.fullmatch(line)]
    world.create_store()

    code, err = world.accept(saved)

    assert code == 5, err
    assert reason in err
    number = int(re.findall(r"candidate file line (\d+):", err)[0])
    assert number in faulty
    assert world.rules.read_bytes() == before
    assert world.sql("SELECT * FROM candidate_rejections") == []
    assert world.sql("SELECT * FROM rule_acceptances") == []
    assert not [secret for secret in SECRETS if secret in err], err


@pytest.mark.parametrize(
    ("word", "columns"),
    [
        (KAPPA, {"coverage": "9", "precision": "9/9"}),  # unproven made proven
        (ZETA, {"precision": "5/5"}),  # 4 of 5 made 5 of 5
        (ZETA, {"coverage": "4", "precision": "4/4"}),
        (POWER_KEY, {"offer": "stale:0"}),
    ],
)
def test_an_edited_score_refuses_the_whole_file(
    world: World, word: str, columns: dict[str, str]
) -> None:
    before = world.write_rules(USER_RULES)
    text = world.mine()
    saved = _edit(_mark(text, "a", word, POWER_KEY), word, **columns)
    (number,) = [
        n
        for n, line in enumerate(saved.split("\n"), 1)
        if _LINE.fullmatch(line) and word in line
    ]
    world.create_store()

    code, err = world.accept(saved)

    assert code == 5, err
    assert f"candidate file line {number}: the coverage, precision or offer was edited" in err
    assert world.rules.read_bytes() == before
    assert world.sql("SELECT * FROM rule_acceptances") == []
    assert not [secret for secret in SECRETS if secret in err], err


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("min-precision=0.9", "min-precision=0"),
        ("min-held-out=3", "min-held-out=0"),
        (f"cutoff={CUTOFF}", "cutoff=2024-01-01"),
    ],
)
def test_an_edited_header_refuses_the_whole_file(world: World, old: str, new: str) -> None:
    before = world.write_rules(USER_RULES)
    text = _mark(world.mine(), "a", KAPPA, ZETA)
    header, rest = text.split("\n", 1)
    assert old in header
    world.create_store()

    code, err = world.accept(header.replace(old, new) + "\n" + rest)

    assert code == 5, err
    assert "candidate file line 1: the header's cutoff or bars were edited" in err
    assert world.rules.read_bytes() == before
    assert world.sql("SELECT * FROM rule_acceptances") == []


def test_a_header_with_its_check_made_again_still_refuses_the_lines(world: World) -> None:
    """The lines' checks cover the bars too: a header edited with a new check of its own
    does not carry the lines with it."""
    candidates = importlib.import_module("autobook.pipeline.rule_candidates")
    text = _mark(world.mine(), "a", KAPPA)
    header, rest = text.split("\n", 1)
    check = candidates._header_check(_day(CUTOFF), candidates.Bars("0", 0))
    forged = re.sub(
        r"min-precision=\S+ min-held-out=\S+ check=\S+",
        f"min-precision=0 min-held-out=0 check={check}",
        header,
    )
    world.create_store()

    code, err = world.accept(forged + "\n" + rest)

    assert code == 5, err
    assert "the coverage, precision or offer was edited" in err
    assert not world.rules.exists()


def test_a_group_readable_candidate_file_is_refused(world: World) -> None:
    before = world.write_rules(USER_RULES)
    world.out.write_text(_mark(world.mine(), "a", POWER_KEY), encoding="utf-8")
    world.out.chmod(0o640)

    code, err = world.accept()

    assert code == 5, err
    assert "candidate file is refused" in err
    assert world.rules.read_bytes() == before
    assert not world.store.exists()


def test_a_rules_file_the_loader_refuses_is_not_appended_to(world: World) -> None:
    text = world.mine()
    # Loads by itself; a `[[rule]]` table after an inline array does not.
    before = world.write_rules("version = 1\nrule = []\n")

    code, err = world.accept(_mark(text, "a", POWER_KEY))

    assert code == 2, err
    assert "would not load" in err
    assert world.rules.read_bytes() == before
    assert world.sql("SELECT * FROM rule_acceptances") == []


# --- (4) unproven means auto = false -----------------------------------------------------


def test_auto_is_set_by_the_held_out_numbers(world: World) -> None:
    text = world.mine()

    world.accepted(_mark(text, "a", POWER_KEY, ZETA, KAPPA, OMEGA))

    auto = {word: world.rule(_rule_id(text, word)).auto for word in (ZETA, KAPPA, OMEGA)}
    assert auto == {ZETA: False, KAPPA: False, OMEGA: False}
    assert world.rule(_rule_id(text, POWER_KEY)).auto


@pytest.mark.parametrize(
    ("precision", "held_out", "auto"),
    [
        ("0.8", "5", True),  # 4 of 5: both bars met exactly
        ("0.81", "5", False),
        ("0.8", "6", False),
    ],
)
def test_the_bars_are_inclusive(
    world: World, precision: str, held_out: str, auto: bool
) -> None:
    text = world.mine(bars=("--min-precision", precision, "--min-held-out", held_out))

    world.accepted(_mark(text, "a", ZETA))

    assert world.rule(_rule_id(text, ZETA)).auto is auto


@pytest.mark.parametrize("missing", ["--min-precision", "--min-held-out"])
def test_the_bars_are_required(world: World, missing: str) -> None:
    at = BARS.index(missing)

    code, _, err = world.mine_command(bars=BARS[:at] + BARS[at + 2 :])

    assert code == 2
    assert missing in err
    assert not world.out.exists()


# --- (5) staleness -----------------------------------------------------------------------


def _accept_power(world: World) -> str:
    text = world.mine()
    world.accepted(_mark(text, "a", POWER_KEY))
    return _rule_id(text, POWER_KEY)


def test_a_correction_after_acceptance_on_an_older_row_makes_the_rule_stale(
    world: World,
) -> None:
    text = world.mine()
    rule_id = _rule_id(text, POWER_KEY)
    world.row("earlier", rule_id)  # staged before the rule was accepted
    world.accepted(_mark(text, "a", POWER_KEY))
    assert world.classify(POWER_MEMO).pre_markable
    before = world.rules.read_bytes()

    world.correct("earlier")

    decided = world.classify(POWER_MEMO)
    assert (decided.method, decided.rule_id, decided.pre_markable) == ("rule", rule_id, False)
    assert world.rules.read_bytes() == before


def test_a_correction_before_acceptance_does_not_make_the_rule_stale(world: World) -> None:
    text = world.mine()
    world.row("earlier", _rule_id(text, POWER_KEY))
    world.correct("earlier")

    world.accepted(_mark(text, "a", POWER_KEY))

    assert world.classify(POWER_MEMO).pre_markable
    assert world.sql("SELECT corrections FROM rule_acceptances") == [(1,)]


def test_a_withdrawn_correction_does_not_hide_a_later_one(world: World) -> None:
    """The count never goes down: a correction withdrawn after acceptance, and another
    one recorded, is one correction more than at acceptance."""
    text = world.mine()
    rule_id = _rule_id(text, POWER_KEY)
    world.row("first", rule_id)
    world.correct("first")
    world.accepted(_mark(text, "a", POWER_KEY))
    assert world.sql("SELECT corrections FROM rule_acceptances") == [(1,)]

    world.withdraw("first")
    assert world.classify(POWER_MEMO).pre_markable  # a withdrawal alone changes nothing
    world.row("second", rule_id)
    world.correct("second")

    assert not world.classify(POWER_MEMO).pre_markable
    assert _line(world.mine(), POWER_KEY)["offer"] == "stale:2"


def test_a_correction_made_again_after_a_withdrawal_counts(world: World) -> None:
    rule_id = _accept_power(world)
    world.row("one", rule_id)
    world.correct("one")
    world.withdraw("one")
    world.accepted(_mark(world.mine(), "a", POWER_KEY))
    assert world.classify(POWER_MEMO).pre_markable

    world.correct("one", saved="Expenses")

    assert not world.classify(POWER_MEMO).pre_markable


def test_only_a_corrected_row_of_the_rule_counts(world: World) -> None:
    rule_id = _accept_power(world)
    world.row("uncorrected", rule_id)
    world.row("another", "mine-rent")
    world.correct("another")
    world.row("knn", rule_id, method="knn")
    world.correct("knn")

    assert world.classify(POWER_MEMO).pre_markable


def test_a_mined_rule_with_no_acceptance_recorded_is_stale(world: World) -> None:
    _accept_power(world)
    world.sql("DELETE FROM rule_acceptances")  # copied from elsewhere, or a failed commit

    assert not world.classify(POWER_MEMO).pre_markable


def test_trial_mine_flags_a_stale_rule_and_accepting_again_restores_it(world: World) -> None:
    rule_id = _accept_power(world)
    first = world.out.read_text(encoding="utf-8")
    world.row("later", rule_id)
    world.correct("later")
    before = world.rules.read_bytes()

    # The first file again is no re-acceptance: it never showed the rule as stale.
    world.accepted(first)
    assert not world.classify(POWER_MEMO).pre_markable

    text = world.mine()
    line = _line(text, POWER_KEY)
    assert (line["id"], line["status"], line["offer"]) == (rule_id[6:], "?", "stale:1")
    assert "# stale: the rule does not pre-mark" in text
    world.accepted(_mark(text, "a", POWER_KEY))

    assert world.sql("SELECT corrections FROM rule_acceptances") == [(1,)]
    assert world.classify(POWER_MEMO).pre_markable
    assert world.rules.read_bytes() == before  # nothing appended twice
    assert rule_id[6:] not in world.mine()


def _only_the_rule_changed(before: bytes, after: bytes, rule_id: str) -> None:
    """The rules file as it was, but for the table of ``rule_id``."""
    start = before.index(f'[[rule]]\nid = "{rule_id}"'.encode())
    assert after[:start] == before[:start]
    end = before.index(b"\n\n", start) if b"\n\n" in before[start:] else len(before)
    assert after.endswith(before[end:])


def test_accepting_again_on_weaker_numbers_sets_auto_false(world: World) -> None:
    world.write_rules(USER_RULES)
    rule_id = _accept_power(world)
    world.row("later", rule_id)
    world.correct("later")
    before = world.rules.read_bytes()
    world.history([*_history(), _corpus_row(POWER_MEMO, FUN, "2025-05-05")])
    # Still mined: the dissenting row is held out, so it only lowers the precision.
    text = world.mine()
    assert "with auto = false" in text

    err = world.accepted(_mark(text, "a", POWER_KEY))

    assert "accepted again with auto = false" in err
    rule = world.rule(rule_id)
    assert (rule.auto, rule.held_out.coverage, rule.held_out.correct) == (False, 4, 3)
    assert world.sql("SELECT corrections, coverage, correct FROM rule_acceptances") == [
        (1, 4, 3)
    ]
    assert not world.classify(POWER_MEMO).pre_markable
    _only_the_rule_changed(before, world.rules.read_bytes(), rule_id)
    assert stat.S_IMODE(world.rules.stat().st_mode) == 0o600


def test_accepting_a_rule_again_restores_auto_from_false(world: World) -> None:
    """First accepted below the bar (auto = false), corrected, then mined again on numbers
    that meet the bars: accepting it again sets auto = true."""
    world.write_rules(USER_RULES)
    text = world.mine()
    rule_id = _rule_id(text, ZETA)
    world.accepted(_mark(text, "a", ZETA))
    assert world.rule(rule_id).auto is False
    world.row("later", rule_id)
    world.correct("later")
    before = world.rules.read_bytes()
    # The dissenting row is gone from the history: ZETA is now 4 of 4 held out.
    world.history([row for row in _history() if row.post_date != _day("2025-05-09")])
    text = world.mine()
    line = _line(text, ZETA)
    assert (line["id"], line["offer"], line["precision"]) == (rule_id[6:], "stale:1", "4/4")
    assert "with auto = true" in text

    world.accepted(_mark(text, "a", ZETA))

    rule = world.rule(rule_id)
    assert (rule.auto, rule.held_out.coverage, rule.held_out.correct) == (True, 4, 4)
    assert world.sql("SELECT corrections, coverage, correct FROM rule_acceptances") == [
        (1, 4, 4)
    ]
    decided = world.classify("ZETA MARKT")
    assert (decided.rule_id, decided.pre_markable) == (rule_id, True)
    _only_the_rule_changed(before, world.rules.read_bytes(), rule_id)
    assert [rule.id for rule in world.loaded().rules] == ["mine-rent", rule_id]


def test_a_rule_edited_by_hand_is_not_rewritten(world: World) -> None:
    rule_id = _accept_power(world)
    world.row("later", rule_id)
    world.correct("later")
    text = world.mine()
    edited = world.rules.read_text(encoding="utf-8").replace(
        f'id = "{rule_id}"', f'id = "{rule_id}"  # mine now'
    )
    before = world.write_rules(edited)

    code, err = world.accept(_mark(text, "a", POWER_KEY))

    assert code == 5, err
    assert "edited by hand" in err
    assert world.rules.read_bytes() == before
    assert world.sql("SELECT corrections FROM rule_acceptances") == [(0,)]


def test_a_hand_edit_of_auto_is_honoured_after_a_first_acceptance(world: World) -> None:
    text = world.mine()
    world.accepted(_mark(text, "a", ZETA))  # below the bar: auto = false
    assert not world.classify("ZETA MARKT").pre_markable
    edited = world.rules.read_text(encoding="utf-8").replace("auto = false", "auto = true")

    world.write_rules(edited)

    assert world.classify("ZETA MARKT").pre_markable  # the user's own decision


def test_a_file_older_than_a_correction_does_not_accept_again(world: World) -> None:
    rule_id = _accept_power(world)
    world.row("one", rule_id)
    world.correct("one")
    text = world.mine()
    world.row("two", rule_id)
    world.correct("two")

    code, err = world.accept(_mark(text, "a", POWER_KEY))

    assert code == 5, err
    assert "corrected again" in err
    assert world.sql("SELECT corrections FROM rule_acceptances") == [(0,)]


def test_an_older_offer_does_not_undo_a_newer_acceptance(world: World) -> None:
    """Two files offer the stale rule at the same correction count: an older one at 3/3, a
    newer one at 3/4. Once the newer is accepted (auto = false), the older is refused:
    the rule is no longer stale, and its record holds another score."""
    world.write_rules(USER_RULES)
    rule_id = _accept_power(world)
    world.row("later", rule_id)
    world.correct("later")
    older = _mark(world.mine(), "a", POWER_KEY)
    assert _line(older, POWER_KEY)["offer"] == "stale:1"
    world.history([*_history(), _corpus_row(POWER_MEMO, FUN, "2025-05-05")])
    newer = _mark(world.mine(), "a", POWER_KEY)
    assert (_line(newer, POWER_KEY)["offer"], _line(newer, POWER_KEY)["precision"]) == (
        "stale:1",
        "3/4",
    )
    world.accepted(newer)
    assert world.rule(rule_id).auto is False
    before = world.rules.read_bytes()

    code, err = world.accept(older)

    assert code == 5, err
    assert "accepted again since this file was written" in err
    assert world.rules.read_bytes() == before
    assert world.rule(rule_id).auto is False
    assert world.sql("SELECT corrections, coverage, correct FROM rule_acceptances") == [
        (1, 4, 3)
    ]
    assert not world.classify(POWER_MEMO).pre_markable
    # The newer file again changes nothing: it is what was accepted.
    assert "is already accepted again" in world.accepted(newer)
    assert world.rules.read_bytes() == before


def test_a_stale_rule_that_is_not_offered_is_still_flagged(world: World) -> None:
    rule_id = _accept_power(world)
    world.row("later", rule_id)
    world.correct("later")

    world.accepted(_mark(world.mine(), "x", POWER_KEY))
    text = world.mine()

    assert rule_id[6:] not in [line["id"] for line in _lines(text)]
    assert f"# stale rule {rule_id}:" in text


def test_a_stale_rule_edited_in_the_rules_file_is_not_offered(world: World) -> None:
    rule_id = _accept_power(world)
    edited = world.rules.read_text(encoding="utf-8").replace(POWER, FUN)
    world.write_rules(edited)
    world.row("later", rule_id)
    world.correct("later")

    text = world.mine()

    assert f"# stale rule {rule_id}:" in text
    assert [line for line in _lines(text) if CREDITOR in line["match"]] == []


@pytest.mark.parametrize("schema", [None, 2])
def test_trial_mine_neither_creates_nor_upgrades_the_store(
    world: World, schema: int | None
) -> None:
    if schema is not None:
        _version_2_store(world)
    before = world.store.read_bytes() if world.store.exists() else None

    world.mine()

    assert (world.store.read_bytes() if world.store.exists() else None) == before


def _version_2_store(world: World) -> None:
    world.create_store()
    world.sql("DROP TRIGGER IF EXISTS rule_corrected_on_insert")
    world.sql("DROP TRIGGER IF EXISTS rule_corrected_on_update")
    world.sql("DROP TABLE IF EXISTS rule_corrections")
    world.sql("DROP TABLE IF EXISTS rule_acceptances")
    world.sql("DROP TABLE IF EXISTS candidate_rejections")
    world.sql("PRAGMA user_version = 2")


def test_a_version_2_store_keeps_its_rows_and_is_upgraded_by_accept(world: World) -> None:
    _version_2_store(world)
    world.row("kept", "mine-rent", create=False)
    world.correct("kept")
    staging = importlib.import_module("autobook.staging")
    as_it_is = staging.open_current()  # `decide` still reads it, and upgrades nothing
    assert as_it_is is not None
    as_it_is.close()
    assert world.sql("PRAGMA user_version") == [(2,)]

    _accept_power(world)

    assert world.sql("PRAGMA user_version") == [(3,)]
    assert world.sql("SELECT line_key FROM proposals") == [("kept",)]
    # The count starts at the corrections already stored.
    assert world.sql("SELECT rule_id, corrections FROM rule_corrections") == [("mine-rent", 1)]


# --- (6) privacy -------------------------------------------------------------------------


def test_the_file_as_written_is_accepted_and_no_message_quotes_it(world: World) -> None:
    code, out, err = world.mine_command()
    assert (code, out) == (0, ""), err
    assert not [secret for secret in SECRETS if secret in err], err

    code, err = world.accept()  # as `trial mine` wrote it: the hand-back check passes

    assert code == 0, err
    assert not [secret for secret in SECRETS if secret in err], err

    for status, word in (("a", KAPPA), ("x", OMEGA)):
        code, err = world.accept(_mark(world.mine(), status, word))
        assert code == 0, err
        assert not [secret for secret in SECRETS if secret in err], err


@pytest.mark.parametrize(
    "broken",
    [
        f"2020-01-01 open {FOOD}\n",  # opened twice
        f'2024-02-01 * "ZETA MARKT"\n  {CHECKING}  -12.90 EUR\n  Expenses:Kappa:Omega\n',
    ],
    ids=["a duplicate open", "an unknown account"],
)
def test_a_ledger_that_does_not_load_is_refused_without_quoting_it(
    world: World, broken: str
) -> None:
    saved = _mark(world.mine(), "a", POWER_KEY)
    before = world.write_rules(USER_RULES)
    ledger = world.config.parent / "ledger.beancount"
    ledger.write_text(ledger.read_text(encoding="utf-8") + broken, encoding="utf-8")

    code, err = world.accept(saved)

    assert code == 2, err
    assert "the ledger cannot be read, or does not load cleanly" in err
    assert not [secret for secret in SECRETS if secret in err], err
    assert world.rules.read_bytes() == before
    assert not world.store.exists()


@pytest.mark.parametrize(
    ("option", "value", "named"),
    [
        ("--min-precision", "ZETA", "min_precision"),
        ("--min-held-out", "ZETA", "min_held_out"),
        ("--cutoff", "ZETA", "cutoff"),
        ("--clearing-account", "Assets:ZETA", "clearing_accounts[0]"),
        ("--ambiguity-flag", "zeta", "ambiguity_flags[0]"),
    ],
)
def test_a_refused_setting_writes_nothing_and_quotes_nothing(
    world: World, option: str, value: str, named: str
) -> None:
    code, out, err = world.mine_command(option, value)

    assert (code, out) == (2, ""), err
    assert named in err  # refused by the command, for this setting
    assert "ZETA" not in err.replace(named, "").upper()
    assert not world.out.exists()
    assert list(world.root.glob(".report-*")) == []


@pytest.mark.parametrize("kept", ["rules.toml", "ledger.beancount"])
def test_the_candidate_file_never_replaces_the_rules_file_or_the_ledger(
    world: World, kept: str
) -> None:
    world.write_rules(USER_RULES)
    target = world.config.parent / kept
    before = target.read_bytes()

    code, out, err = world.mine_command("--out", str(target))

    assert (code, out) == (2, "")
    assert "cannot write the report there" in err
    assert target.read_bytes() == before


def _include(world: World, name: str, content: str = "") -> Path:
    """A file the main ledger includes."""
    included = world.config.parent / name
    included.write_text(content, encoding="utf-8")
    ledger = world.config.parent / "ledger.beancount"
    ledger.write_text(
        ledger.read_text(encoding="utf-8") + f'include "{name}"\n', encoding="utf-8"
    )
    return included


@pytest.mark.parametrize("kind", ["included", "owned", "another file"])
def test_the_candidate_file_never_replaces_a_ledger_file_or_another_file(
    world: World, kind: str
) -> None:
    if kind == "included":
        target = _include(world, "imports.beancount", "2020-01-01 open Expenses:Other\n")
    elif kind == "owned":
        target = world.config.parent / "autobook.beancount"  # configured, not made yet
    else:
        target = world.root / "notes.txt"
        target.write_text("my notes\n", encoding="utf-8")
    before = target.read_bytes() if target.exists() else None

    code, out, err = world.mine_command("--out", str(target))

    assert (code, out) == (2, "")
    assert "cannot write the report there" in err
    assert (target.read_bytes() if target.exists() else None) == before
    assert list(target.parent.glob(".report-*")) == []


def _include_line(world: World, line: str) -> None:
    ledger = world.config.parent / "ledger.beancount"
    ledger.write_text(ledger.read_text(encoding="utf-8") + line + "\n", encoding="utf-8")


@pytest.mark.parametrize(
    ("include", "out"),
    [
        ('include "next.beancount"', "next.beancount"),
        ('include "imports/*.beancount"', "imports/candidates.beancount"),
        ('include "imports/**/*.beancount"', "imports/2025/candidates.beancount"),
        ('include "imports/*.beancount"', "linked/candidates.beancount"),
    ],
    ids=["named, not made yet", "a pattern", "a recursive pattern", "through a link"],
)
def test_the_candidate_file_is_never_made_where_an_include_would_read_it(
    world: World, include: str, out: str
) -> None:
    directory = world.config.parent
    (directory / "imports" / "2025").mkdir(parents=True)
    (directory / "linked").symlink_to(directory / "imports")
    _include_line(world, include)
    target = directory / out
    ledger = (directory / "ledger.beancount").read_bytes()

    code, out_text, err = world.mine_command("--out", str(target))

    assert (code, out_text) == (2, ""), err
    assert "cannot write the report there" in err
    assert not target.exists()
    assert sorted(path.name for path in (directory / "imports").rglob("*")) == ["2025"]
    assert list(directory.glob(".report-*")) == []
    assert (directory / "ledger.beancount").read_bytes() == ledger
    # Beside the include, where the ledger does not look, it is written.
    beside = directory / "imports" / "candidates.txt"
    code, out_text, err = world.mine_command("--out", str(beside))
    assert (code, out_text) == (0, ""), err
    assert beside.read_text(encoding="utf-8").startswith("# autobook-candidates 1 ")


def test_a_new_rules_file_is_never_made_where_an_include_would_read_it(world: World) -> None:
    saved = _mark(world.mine(), "a", POWER_KEY)
    imports = world.config.parent / "imports"
    imports.mkdir()
    (imports / "2024.beancount").write_text("", encoding="utf-8")
    _include_line(world, 'include "imports/*.beancount"')
    target = imports / "rules.beancount"

    code, err = world.accept(saved, "--rules", str(target))

    assert code == 2, err
    assert "the rules file is a file of the ledger or the staging store" in err
    assert not target.exists()
    assert not world.store.exists()


def test_an_earlier_candidate_file_is_replaced(world: World) -> None:
    first = world.mine()
    world.out.write_text(_mark(first, "x", ZETA), encoding="utf-8")

    assert world.mine() == first


@pytest.mark.parametrize("kind", ["included", "owned", "main", "store"])
def test_the_rules_file_is_never_a_ledger_file_or_the_store(world: World, kind: str) -> None:
    saved = _mark(world.mine(), "a", POWER_KEY)
    world.create_store()
    target = {
        "included": lambda: _include(world, "empty.beancount"),
        "owned": lambda: world.config.parent / "autobook.beancount",
        "main": lambda: world.config.parent / "ledger.beancount",
        "store": lambda: world.store,
    }[kind]()
    before = target.read_bytes() if target.exists() else None
    store = world.store.read_bytes()

    code, err = world.accept(saved, "--rules", str(target))

    assert code == 2, err
    assert "the rules file is a file of the ledger or the staging store" in err
    assert (target.read_bytes() if target.exists() else None) == before
    assert world.store.read_bytes() == store


def test_the_same_file_accepted_twice_appends_once(world: World) -> None:
    saved = _mark(world.mine(), "a", POWER_KEY)
    world.accepted(saved)
    before = world.rules.read_bytes()

    err = world.accepted(saved)

    assert "already in the rules file" in err
    assert world.rules.read_bytes() == before
    assert world.sql("SELECT count(*) FROM rule_acceptances") == [(1,)]


# --- (7) concurrency ---------------------------------------------------------------------


def test_a_second_accept_is_refused_while_the_store_is_held(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = world.write_rules(USER_RULES)
    saved = _mark(_mark(world.mine(), "a", POWER_KEY), "x", ZETA)
    world.create_store()
    monkeypatch.setattr("autobook.staging._BUSY_SECONDS", 0.1)
    first = sqlite3.connect(world.store, isolation_level=None)
    try:
        first.execute("BEGIN IMMEDIATE")

        code, err = world.accept(saved)
    finally:
        first.close()

    assert code == 4, err
    assert world.rules.read_bytes() == before
    assert world.sql("SELECT * FROM rule_acceptances") == []
    assert world.sql("SELECT * FROM candidate_rejections") == []
    world.accepted(saved)  # and then it goes through


def _save(world: World, how: str, content: bytes) -> None:
    """An editor's save of the rules file: in place, or a new file moved over it."""
    if how == "in place":
        world.rules.write_bytes(content)
        return
    other = world.rules.with_name("editor.tmp")
    other.write_bytes(content)
    other.chmod(0o644 if how == "replaced, mode 0644" else 0o600)
    other.replace(world.rules)


SAVES = ["in place", "replaced", "replaced, mode 0644"]


@pytest.mark.parametrize("how", SAVES)
@pytest.mark.parametrize("when", ["before the write is opened", "after the last comparison"])
def test_a_rules_file_saved_during_the_append_is_left_as_saved(
    world: World, monkeypatch: pytest.MonkeyPatch, how: str, when: str
) -> None:
    world.write_rules(USER_RULES)
    saved = _mark(_mark(world.mine(), "a", POWER_KEY), "x", ZETA)
    rules = importlib.import_module("autobook.pipeline.rules")
    candidates = importlib.import_module("autobook.pipeline.rule_candidates")
    load, read_through = rules._rules, candidates._read_through
    # The same bytes in the 0644 case: only the mode tells the file is not private.
    changed = (
        USER_RULES if how == "replaced, mode 0644" else USER_RULES + "# saved meanwhile\n"
    ).encode()
    done: list[bool] = []

    def edited_after_the_check(document: dict[str, Any]) -> Any:
        loaded = load(document)
        if len(loaded.rules) == 2 and not done:  # the check of the file with the new rule
            done.append(True)
            _save(world, how, changed)
        return loaded

    def edited_after_the_comparison(descriptor: int, limit: int) -> bytes:
        read: bytes = read_through(descriptor, limit)
        if not done:  # the first look through the descriptor is the comparison
            done.append(True)
            _save(world, how, changed)
        return read

    if when == "before the write is opened":
        monkeypatch.setattr(rules, "_rules", edited_after_the_check)
    else:
        monkeypatch.setattr(candidates, "_read_through", edited_after_the_comparison)

    code, err = world.accept(saved)

    assert code == 4, err
    assert "changed" in err
    assert "nothing was recorded" in err
    assert world.rules.read_bytes() == changed  # the rule never reached it
    assert stat.S_IMODE(world.rules.stat().st_mode) == (
        0o644 if how == "replaced, mode 0644" else 0o600
    )
    assert world.sql("SELECT * FROM rule_acceptances") == []
    assert world.sql("SELECT * FROM candidate_rejections") == []


def _stale_power(world: World) -> tuple[str, str]:
    """A stale rule offered again on weaker numbers, so that accepting it rewrites its
    table; the saved candidate file and the rule ID."""
    world.write_rules(USER_RULES)
    rule_id = _accept_power(world)
    world.row("later", rule_id)
    world.correct("later")
    world.history([*_history(), _corpus_row(POWER_MEMO, FUN, "2025-05-05")])
    return _mark(world.mine(), "a", POWER_KEY), rule_id


@pytest.mark.parametrize("how", SAVES)
def test_a_rules_file_saved_during_a_rewrite_is_left_as_saved(
    world: World, monkeypatch: pytest.MonkeyPatch, how: str
) -> None:
    """Saved after the comparison, while the new file is made: the exchange moves out a
    file that is not the one read, or not as it was read, and swaps it back."""
    saved, _ = _stale_power(world)
    before = world.rules.read_bytes()
    changed = before if how == "replaced, mode 0644" else before + b"# saved meanwhile\n"
    candidates = importlib.import_module("autobook.pipeline.rule_candidates")
    read_through = candidates._read_through
    done: list[bool] = []

    def saved_meanwhile(descriptor: int, limit: int) -> bytes:
        read: bytes = read_through(descriptor, limit)
        if not done:
            done.append(True)
            _save(world, how, changed)
        return read

    monkeypatch.setattr(candidates, "_read_through", saved_meanwhile)

    code, err = world.accept(saved)

    assert code == 4, err
    assert "changed" in err
    assert "nothing was recorded" in err
    assert world.rules.read_bytes() == changed
    assert stat.S_IMODE(world.rules.stat().st_mode) == (
        0o644 if how == "replaced, mode 0644" else 0o600
    )
    assert world.sql("SELECT corrections FROM rule_acceptances") == [(0,)]
    assert list(world.rules.parent.glob(".rules-*")) == []
    if how != "replaced, mode 0644":  # a file the loader refuses classifies nothing
        assert not world.classify(POWER_MEMO).pre_markable  # still stale


@pytest.mark.parametrize("how", ["in place", "replaced"])
def test_a_second_save_before_the_rewrite_is_swapped_back_is_kept(
    world: World, monkeypatch: pytest.MonkeyPatch, how: str
) -> None:
    """Saved once after the comparison, which sends the rewrite back, and once more just
    before it is swapped back: the second save comes back out of the rules file, and is
    kept beside it, never removed."""
    saved, _ = _stale_power(world)
    before = world.rules.read_bytes()
    first, second = before + b"# first save\n", before + b"# second save\n"
    candidates = importlib.import_module("autobook.pipeline.rule_candidates")
    read_through, exchange = candidates._read_through, candidates._exchange
    exchanges: list[bool] = []
    done: list[bool] = []

    def saved_meanwhile(descriptor: int, limit: int) -> bytes:
        read: bytes = read_through(descriptor, limit)
        if not done:
            done.append(True)
            _save(world, "in place", first)
        return read

    def saved_again(one: str | Path, other: str | Path) -> None:
        if exchanges:  # the exchange that swaps the rewrite back
            _save(world, how, second)
        exchanges.append(True)
        exchange(one, other)

    monkeypatch.setattr(candidates, "_read_through", saved_meanwhile)
    monkeypatch.setattr(candidates, "_exchange", saved_again)

    code, err = world.accept(saved)

    assert code == 4, err
    assert len(exchanges) == 2
    assert "nothing was recorded" in err
    assert world.rules.read_bytes() == first
    (kept,) = world.rules.parent.glob(".rules-*")
    assert kept.read_bytes() == second
    assert "the later one is kept as" in err
    assert kept.name in err
    assert world.sql("SELECT corrections FROM rule_acceptances") == [(0,)]


def test_a_rewrite_where_files_cannot_be_exchanged_changes_nothing(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    saved, _ = _stale_power(world)
    before = world.rules.read_bytes()
    candidates = importlib.import_module("autobook.pipeline.rule_candidates")

    def unsupported(first: object, second: object) -> None:
        raise OSError(22, "Invalid argument")

    monkeypatch.setattr(candidates, "_exchange", unsupported)

    code, err = world.accept(saved)

    assert code == 2, err
    assert "nothing was recorded" in err
    assert world.rules.read_bytes() == before
    assert list(world.rules.parent.glob(".rules-*")) == []
    assert world.sql("SELECT corrections FROM rule_acceptances") == [(0,)]


def test_a_failed_sync_after_a_full_write_does_not_say_nothing_was_written(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    saved = _mark(world.mine(), "a", POWER_KEY)
    world.write_rules(USER_RULES)
    candidates = importlib.import_module("autobook.pipeline.rule_candidates")

    def failed(descriptor: int) -> None:
        raise OSError(5, "Input/output error")

    with monkeypatch.context() as patched:
        patched.setattr(candidates.os, "fsync", failed)
        code, err = world.accept(saved)

    assert code == 2, err
    assert "may hold the accepted rules, but nothing was recorded" in err
    assert "could not be written" not in err
    assert world.sql("SELECT * FROM rule_acceptances") == []
    # In the file, but with no record: stale, so it does not pre-mark.
    assert not world.classify(POWER_MEMO).pre_markable


def test_an_append_that_is_not_recorded_leaves_a_stale_rule(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    saved = _mark(world.mine(), "a", POWER_KEY)
    staging = importlib.import_module("autobook.staging")

    def fail(*args: object) -> None:
        raise sqlite3.OperationalError("disk I/O error")

    with monkeypatch.context() as patched:
        patched.setattr(staging.Store, "record_acceptance", fail, raising=False)
        code, err = world.accept(saved)

    assert code == 2, err
    assert "may hold the accepted rules, but nothing was recorded" in err
    assert not world.classify(POWER_MEMO).pre_markable
    assert _line(world.mine(), POWER_KEY)["offer"] == "stale:0"
