"""``autobook propose`` classifies the pending rows: the rules file, then kNN.

Proposal 0005 sections 6 and 7 and proposal 0004 section 4. Every statement is built by
``tests/fixtures/synthetic/ofx_builder.py``; the ledger, the rules file and the
configuration are written to ``tmp_path``, and everything in them is invented. The command
is called as ``autobook.cli.main([...])``, and once as a process of its own with standard
error closed; staging is read back with the standard library's ``sqlite3``. The
thresholds here are test values that separate an exact memo from an unrelated one: they
are no recommendation.

Nothing of Autobook is imported at module scope or in a fixture: a missing module must
fail a test, not the collection.
"""

from __future__ import annotations

import importlib
import os
import re
import shlex
import sqlite3
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from tests.fixtures.synthetic import ofx_builder as b

# --- the world ---------------------------------------------------------------------------

# Assets:Pound declares no currency, so any is allowed in it.
ACCOUNTS = """\
option "operating_currency" "EUR"
2020-01-01 open Assets:Checking EUR
2020-01-01 open Assets:Savings EUR
2020-01-01 open Assets:Multi EUR,USD
2020-01-01 open Assets:Pound
2020-01-01 open Expenses:Food
2020-01-01 open Expenses:Fees
2020-01-01 open Expenses:Fun
2020-01-01 open Expenses:New
2020-01-01 open Expenses:Insurance:A
2020-01-01 open Expenses:Insurance:B
2020-01-01 open Expenses:Euros EUR
2020-01-01 open Expenses:Old
2026-01-01 close Expenses:Old
"""

# The history kNN learns from: a narration is the corpus's raw memo.
HISTORY = (
    ("Assets:Checking", "ALPHA BAKERY", "Expenses:Food"),
    ("Assets:Checking", "BETA CHARGES", "Expenses:Fees"),
    ("Assets:Savings", "DELTA CLUB", "Expenses:Fun"),
)

GROCER = """
[[rule]]
id = "grocer"
match = { pattern = '^GROCER(?!\\w)' }
target = "Expenses:Food"
"""

BUNDLE = """
[[rule]]
id = "bundle"
match = { pattern = '^BUNDLE(?!\\w)' }
splits = [
  { account = "Expenses:Insurance:A", type = "fixed", cents = 1250 },
  { account = "Expenses:Insurance:B", type = "remainder" },
]
"""

RULES = GROCER + BUNDLE

CREDITOR = "DE98ZZZ09999999999"  # the example ID the scheme's own documents use


def rule(rule_id: str, pattern: str, target: str) -> str:
    return f"""
[[rule]]
id = "{rule_id}"
match = {{ pattern = '^{pattern}(?!\\w)' }}
target = "{target}"
"""


def trade(rule_id: str, source: str) -> str:
    return f"""
[[rule]]
id = "{rule_id}"
kind = "trade"
source = "{source}"
match = {{ pattern = '^SECURITIES(?!\\w)' }}
"""


# name: bankid, acctid
SOURCES = {
    "Assets:Checking": ("111000", "ACCT-0001"),
    "Assets:Savings": ("222000", "ACCT-0002"),
    "Assets:Multi": ("333000", "ACCT-0003"),
    "Assets:Pound": ("444000", "ACCT-0004"),
}
CURRENCIES = {
    "Assets:Checking": ("EUR",),
    "Assets:Savings": ("EUR",),
    "Assets:Multi": ("EUR", "USD"),
    "Assets:Pound": ("GBP",),
}
KNN = "[knn]\nmax_distance = 0.3\nmin_margin = 0.5\n"

PROPOSAL = (
    "disposition",
    "queue_reason",
    "proposed_account",
    "proposed_splits",
    "method",
    "rule_id",
    "confidence",
)
VERSION = re.compile(r"[0-9]+-[0-9a-f]{12}")


class Result(NamedTuple):
    code: int
    out: str
    err: str


class World:
    def __init__(self, root: Path, capsys: pytest.CaptureFixture[str]) -> None:
        self.root = root
        self.capsys = capsys
        self.config = root / "config.toml"
        self.ledger = root / "ledger.beancount"
        self.rules_file = root / "xdg-config" / "autobook" / "rules.toml"
        self.store = root / "autobook" / "staging.sqlite3"
        self.files = 0
        self.write_ledger()
        self.configure()
        self.rules(RULES)

    def write_ledger(self, *booked: tuple[str, str, str]) -> None:
        """The accounts, ``HISTORY`` and ``booked``: each the day, the memo and the
        destination of a payment from Assets:Checking."""
        history = [
            (f"2025-0{month}-10", source, memo, target)
            for source, memo, target in HISTORY
            for month in (4, 5, 6)
        ]
        history += [(day, "Assets:Checking", memo, target) for day, memo, target in booked]
        entries = [
            f'{day} * "{memo}"\n  {source}  -3.00 EUR\n  {target}  3.00 EUR\n'
            for day, source, memo, target in history
        ]
        self.ledger.write_text(ACCOUNTS + "\n".join(entries), encoding="utf-8")

    def configure(
        self,
        *names: str,
        currencies: dict[str, tuple[str, ...]] | None = None,
        knn: str = "",
    ) -> None:
        text = '[ledger]\nmain = "ledger.beancount"\nowned = "autobook.beancount"\n'
        for name in names or tuple(SOURCES):
            bankid, acctid = SOURCES[name]
            listed = (currencies or {}).get(name, CURRENCIES[name])
            text += (
                f"[[sources]]\naccount = {name.split(':')!r}\nkind = 'bank'\n"
                f"bankid = '{bankid}'\nacctid = '{acctid}'\naccttype = 'CHECKING'\n"
                f"ids = 'synthesised'\ncurrencies = {list(listed)!r}\n"
            )
        self.config.write_text(text + knn, encoding="utf-8")

    def rules(self, text: str) -> None:
        self.rules_file.parent.mkdir(parents=True, exist_ok=True)
        self.rules_file.write_text("version = 1\n" + text, encoding="utf-8")
        self.rules_file.chmod(0o600)

    def statement(
        self,
        *lines: tuple[str, str],
        source: str = "Assets:Checking",
        month: int = 1,
        currency: str = "EUR",
        line_currency: str | None = None,
        balance_currency: str | None = None,
    ) -> str:
        """A file of one statement of ``month``: each line a memo and an amount, in
        ``line_currency`` if that is given and not the statement's. With
        ``balance_currency``, it states a closing balance of 0.00 in that currency."""
        bankid, acctid = SOURCES[source]
        statement = b.Stmt(
            bankid=bankid,
            acctid=acctid,
            curdef=currency,
            start=f"2026{month:02d}01",
            end=f"2026{month:02d}28" if month == 2 else f"2026{month:02d}31",
            txns=[
                b.Txn(
                    f"T-{n}",
                    f"2026{month:02d}{n:02d}",
                    amount,
                    memo=memo,
                    currency=line_currency,
                )
                for n, (memo, amount) in enumerate(lines, 1)
            ],
            balance=None if balance_currency is None else "0.00",
            balance_currency=balance_currency,
        )
        self.files += 1
        path = self.root / f"statement-{self.files}.ofx"
        path.write_bytes(b.ofx(statement))
        return str(path)

    def run(self, *argv: str) -> Result:
        cli = importlib.import_module("autobook.cli")
        self.capsys.readouterr()
        code = cli.main(list(argv))
        captured = self.capsys.readouterr()
        return Result(code, captured.out, captured.err)

    def propose(self, *files: str) -> Result:
        return self.run("propose", "--config", str(self.config), *files)

    def proposed(self, *files: str) -> None:
        result = self.propose(*files)
        assert result.code == 0, result.err

    # -- staging, with plain SQL --

    def sql(self, statement: str, *args: object) -> list[dict[str, Any]]:
        db = sqlite3.connect(self.store)
        db.row_factory = sqlite3.Row
        try:
            with db:
                return [dict(row) for row in db.execute(statement, args)]
        finally:
            db.close()

    def rows(self) -> dict[str, dict[str, Any]]:
        """The proposals by memo; a memo staged twice keeps the later line."""
        found = self.sql("SELECT * FROM proposals ORDER BY post_date, proposal_id")
        return {row["raw_memo"]: row for row in found}

    def row(self, memo: str) -> dict[str, Any]:
        return self.rows()[memo]

    def snapshot(self) -> dict[str, list[tuple[Any, ...]]]:
        tables = self.sql("SELECT name FROM sqlite_master WHERE type = 'table'")
        return {
            t["name"]: sorted(
                (tuple(r.values()) for r in self.sql(f"SELECT * FROM {t['name']}")),  # noqa: S608
                key=repr,
            )
            for t in tables
        }

    def forget(self, *memos: str) -> None:
        """Leave the rows as an older ``propose`` did: staged, and nothing proposed."""
        for memo in memos:
            self.sql(
                "UPDATE proposals SET revision = 0, disposition = NULL, queue_reason = NULL,"
                " proposed_account = NULL, proposed_splits = NULL, method = NULL,"
                " rule_id = NULL, confidence = NULL, classifier_version = NULL,"
                " normaliser_version = NULL WHERE raw_memo = ?",
                memo,
            )

    # -- the review loop --

    def review(self) -> str:
        result = self.run("review-file")
        assert result.code == 0, result.err
        return result.out

    def decide(self, text: str) -> Result:
        saved = self.root / "review.txt"
        saved.write_text(text, encoding="utf-8")
        saved.chmod(0o600)
        return self.run("decide", "--config", str(self.config), "--from", str(saved))


_ROW_LINE = re.compile(
    r"(?P<id>[0-9A-Z]+)(?P<gap>\s+)(?P<status>\S+)(?P<middle>\s+\S+\s+\S+\s+\S+\s+)"
    r"(?P<account>\S+)(?P<rest>.*)"
)


def shown(text: str) -> dict[str, tuple[str, str]]:
    """Each row line of a review file: its status and account column, by row ID."""
    found = {}
    for line in text.splitlines():
        match = _ROW_LINE.fullmatch(line)
        if match:
            found[match["id"]] = (match["status"], match["account"])
    return found


def marked(text: str, proposal: dict[str, Any], status: str, account: str | None = None) -> str:
    """``text`` with the line of ``proposal`` marked, and its account typed over."""
    lines = text.split("\n")
    for number, line in enumerate(lines):
        match = _ROW_LINE.fullmatch(line)
        if match and proposal["proposal_id"].endswith(match["id"]):
            lines[number] = (
                f"{match['id']}{match['gap']}{status}{match['middle']}"
                f"{account or match['account']}{match['rest']}"
            )
            return "\n".join(lines)
    raise AssertionError("the row is not in the review file")


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> World:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg-config"))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    return World(tmp_path, capsys)


@pytest.fixture(autouse=True)
def descriptor_1_restored() -> Iterator[None]:
    """The command leaves descriptor 1 on standard error; put it back after each test."""
    saved = os.dup(1)
    try:
        yield
    finally:
        os.dup2(saved, 1)
        os.close(saved)


# --- 1. the rules ------------------------------------------------------------------------


def test_a_rule_and_a_split_rule_decide_their_lines(world: World) -> None:
    world.proposed(world.statement(("GROCER ONE", "-10.00"), ("BUNDLE COVER", "-30.00")))

    single = world.row("GROCER ONE")
    assert (single["method"], single["rule_id"]) == ("rule", "grocer")
    assert (single["disposition"], single["proposed_account"]) == ("create", "Expenses:Food")
    assert (single["proposed_splits"], single["confidence"]) == (None, None)

    split = world.row("BUNDLE COVER")
    assert (split["method"], split["rule_id"]) == ("rule", "bundle")
    assert (split["disposition"], split["proposed_account"]) == ("create_split", None)
    staging = importlib.import_module("autobook.staging")
    postings = staging.load_splits(split["proposed_splits"])
    assert postings == (
        (("Expenses", "Insurance", "A"), 1250),
        (("Expenses", "Insurance", "B"), 1750),
    )
    assert sum(cents for _, cents in postings) == 3000


def test_an_incoming_line_is_decided_as_incoming(world: World) -> None:
    """A split has the other sign, and neither a rule for outgoing lines nor the history of
    outgoing payments decides money that comes in."""
    world.configure(knn=KNN)
    world.rules(GROCER + 'sign = "out"\n' + BUNDLE)
    world.proposed(
        world.statement(
            ("BUNDLE COVER", "30.00"),
            ("GROCER ONE", "-5.00"),
            ("GROCER REFUND", "5.00"),
            ("ALPHA BAKERY", "4.00"),
        )
    )
    split = world.row("BUNDLE COVER")
    assert (split["amount"], split["disposition"]) == (3000, "create_split")
    staging = importlib.import_module("autobook.staging")
    postings = staging.load_splits(split["proposed_splits"])
    assert postings == (
        (("Expenses", "Insurance", "A"), -1250),
        (("Expenses", "Insurance", "B"), -1750),
    )
    assert world.row("GROCER ONE")["rule_id"] == "grocer"
    for memo in ("GROCER REFUND", "ALPHA BAKERY"):
        row = world.row(memo)
        assert (row["disposition"], row["queue_reason"]) == ("queue", "no-match")
        assert [row[c] for c in PROPOSAL[2:]] == [None] * 5


def test_a_rule_and_the_history_of_another_source_do_not_decide(world: World) -> None:
    world.configure(knn=KNN)
    world.rules(GROCER + 'source = "Assets:Savings"\n')
    lines = (("GROCER ONE", "-5.00"), ("DELTA CLUB", "-9.00"))
    world.proposed(world.statement(*lines), world.statement(*lines, source="Assets:Savings"))
    decided = {
        (row["source_account"], row["raw_memo"]): row["method"]
        for row in world.sql("SELECT * FROM proposals")
    }
    assert decided == {
        ("Assets:Checking", "GROCER ONE"): None,
        ("Assets:Checking", "DELTA CLUB"): None,
        ("Assets:Savings", "GROCER ONE"): "rule",
        ("Assets:Savings", "DELTA CLUB"): "knn",
    }


def test_a_creditor_id_rule_reads_the_id_from_the_raw_memo(world: World) -> None:
    world.rules(
        f"""
[[rule]]
id = "creditor"
match = {{ creditor_id = "{CREDITOR}" }}
target = "Expenses:Fees"
"""
    )
    memo = f"CRED+{CREDITOR} SVWZ+GROCER ONE"
    world.proposed(world.statement((memo, "-5.00")))
    row = world.row(memo)
    assert (row["rule_id"], row["proposed_account"]) == ("creditor", "Expenses:Fees")


def test_a_destination_is_checked_on_the_line_s_day_and_in_its_currency(world: World) -> None:
    """Expenses:Old closes on 1 January 2026, and Expenses:Euros takes EUR only."""
    world.rules(rule("old", "OLD", "Expenses:Old") + rule("euros", "EURO", "Expenses:Euros"))
    ledger = world.ledger.read_text(encoding="utf-8")
    world.ledger.write_text(
        ledger.replace("open Assets:Pound\n", "open Assets:Pound GBP\n"), encoding="utf-8"
    )
    world.proposed(
        world.statement(("OLD ONE", "-5.00"), ("OLD TWO", "-5.00"), ("EURO ONE", "-5.00")),
        world.statement(("EURO POUND", "-5.00"), source="Assets:Pound", currency="GBP"),
    )
    found = {
        memo: (row["disposition"], row["queue_reason"]) for memo, row in world.rows().items()
    }
    assert found == {
        "OLD ONE": ("create", None),  # on 1 January, the day it closes
        "OLD TWO": ("queue", "account-not-open: old"),
        "EURO ONE": ("create", None),
        "EURO POUND": ("queue", "currency-not-allowed: euros"),
    }


def test_without_a_rules_file_every_row_is_queued(world: World) -> None:
    world.rules_file.unlink()
    world.proposed(world.statement(("GROCER ONE", "-10.00")))
    row = world.row("GROCER ONE")
    assert (row["disposition"], row["queue_reason"]) == ("queue", "no-match")
    assert VERSION.fullmatch(row["classifier_version"])


def test_rules_that_disagree_are_named_in_the_reason(world: World) -> None:
    world.rules(GROCER + rule("other", "GROCER", "Expenses:Fun"))
    world.proposed(world.statement(("GROCER ONE", "-10.00")))
    row = world.row("GROCER ONE")
    assert row["queue_reason"] == "rules-disagree: grocer, other"
    assert (row["proposed_account"], row["method"], row["rule_id"]) == (None, None, None)


# --- 2 and 3. kNN ------------------------------------------------------------------------


def test_knn_proposes_a_close_line_and_abstains_on_a_far_one(world: World) -> None:
    world.configure(knn=KNN)
    world.proposed(world.statement(("ALPHA BAKERY", "-4.00"), ("ZQXV KWJH", "-7.00")))

    close = world.row("ALPHA BAKERY")
    assert (close["method"], close["disposition"]) == ("knn", "create")
    assert (close["proposed_account"], close["rule_id"]) == ("Expenses:Food", None)
    assert close["confidence"] == pytest.approx(1.0)

    far = world.row("ZQXV KWJH")
    assert (far["disposition"], far["queue_reason"]) == ("queue", "no-match")
    assert [far[c] for c in PROPOSAL[2:]] == [None] * 5


def test_the_confidence_is_the_vote_share_as_of_the_line_s_own_date(world: World) -> None:
    """Two payments to one account 184 days before the line, and one to another account
    after it, which counts in full: the share, the margin, and either as of another day
    all differ."""
    booked = [
        ("2025-07-01", "OMEGA KIOSK", "Expenses:Food"),
        ("2025-07-01", "OMEGA KIOSK", "Expenses:Food"),
        ("2026-06-01", "OMEGA KIOSK", "Expenses:Fun"),
    ]
    world.write_ledger(*booked)
    world.configure(knn="[knn]\nmax_distance = 0.3\nmin_margin = 0.1\n")
    files = world.statement(("OMEGA KIOSK", "-4.00"))  # on 2026-01-01
    world.proposed(files)
    row = world.row("OMEGA KIOSK")
    assert (row["method"], row["proposed_account"]) == ("knn", "Expenses:Food")
    food = 2 * 0.5 ** (184 / 548)
    assert row["confidence"] == pytest.approx(food / (food + 1))

    # A changed confidence alone is recorded, and is no new revision.
    world.write_ledger(*booked, ("2025-07-01", "OMEGA KIOSK", "Expenses:Food"))
    world.proposed(files)
    again = world.row("OMEGA KIOSK")
    assert again["confidence"] == pytest.approx(1.5 * food / (1.5 * food + 1))
    assert again["revision"] == row["revision"]


@pytest.mark.parametrize(("distance", "margin"), [("0.0", "1.0"), ("0", "1")])
def test_the_strictest_thresholds_are_accepted(
    world: World, distance: str, margin: str
) -> None:
    """The limits the ranges include: only the very token, and only a unanimous vote."""
    booked = [
        ("2025-07-01", "OMEGA KIOSK", "Expenses:Food"),
        ("2025-07-01", "OMEGA KIOSK", "Expenses:Fun"),
    ]
    world.write_ledger(*booked)
    world.configure(knn=f"[knn]\nmax_distance = {distance}\nmin_margin = {margin}\n")
    memos = ("ALPHA BAKERY", "ALPHA BAKERIES", "OMEGA KIOSK")
    world.proposed(world.statement(*[(memo, "-4.00") for memo in memos]))
    found = {memo: row["proposed_account"] for memo, row in world.rows().items()}
    assert found == {
        "ALPHA BAKERY": "Expenses:Food",
        "ALPHA BAKERIES": None,
        "OMEGA KIOSK": None,
    }


def test_without_thresholds_both_are_queued(world: World) -> None:
    world.proposed(world.statement(("ALPHA BAKERY", "-4.00"), ("ZQXV KWJH", "-7.00")))
    for memo in ("ALPHA BAKERY", "ZQXV KWJH"):
        row = world.row(memo)
        assert (row["disposition"], row["queue_reason"]) == ("queue", "no-match")
        assert (row["proposed_account"], row["method"]) == (None, None)


def test_the_index_learns_from_the_corrections_of_review(world: World) -> None:
    world.configure(knn=KNN)
    world.proposed(world.statement(*[("GAMMA STUDIO", f"-{n}.00") for n in (5, 6, 7)]))
    booked = world.sql("SELECT * FROM proposals")
    assert [row["disposition"] for row in booked] == ["queue"] * 3
    text = world.review()
    for row in booked:
        text = marked(text, row, "a", "Expenses:New")
    decided = world.decide(text)
    assert decided.code == 0, decided.err

    world.proposed(world.statement(("GAMMA STUDIO", "-8.00"), month=2))
    new = world.sql("SELECT * FROM proposals WHERE amount = -800")[0]
    assert (new["method"], new["proposed_account"]) == ("knn", "Expenses:New")
    assert new["disposition"] == "create"


# --- 4. versions -------------------------------------------------------------------------


def test_the_versions_are_set_and_a_new_rule_changes_the_classifier_s(world: World) -> None:
    files = world.statement(("GROCER ONE", "-10.00"), ("ZQXV KWJH", "-7.00"))
    world.proposed(files)
    before = world.rows()
    for row in before.values():
        assert VERSION.fullmatch(row["classifier_version"])
        assert VERSION.fullmatch(row["normaliser_version"])

    world.rules(RULES + rule("unused", "NOTHING", "Expenses:Fun"))
    world.proposed(files)
    after = world.rows()
    for memo, row in after.items():
        assert row["classifier_version"] != before[memo]["classifier_version"]
        assert row["normaliser_version"] == before[memo]["normaliser_version"]
        # Nothing an approval binds to changed.
        assert row["revision"] == before[memo]["revision"]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        pytest.param("max_distance = 0.3", "max_distance = 0.2", id="max_distance"),
        pytest.param("min_margin = 0.5", "min_margin = 0.4", id="min_margin"),
    ],
)
def test_a_changed_threshold_changes_the_classifier_version_only(
    world: World, old: str, new: str
) -> None:
    world.configure(knn=KNN)
    files = world.statement(("ALPHA BAKERY", "-4.00"))
    world.proposed(files)
    before = world.row("ALPHA BAKERY")
    assert old in KNN
    world.configure(knn=KNN.replace(old, new))
    world.proposed(files)
    after = world.row("ALPHA BAKERY")
    assert after["classifier_version"] != before["classifier_version"]
    assert after["revision"] == before["revision"]


# --- 5 and 6. revisions ------------------------------------------------------------------


def test_a_second_run_changes_nothing_and_a_new_target_raises_the_revision(
    world: World,
) -> None:
    files = world.statement(("GROCER ONE", "-10.00"), ("BUNDLE COVER", "-30.00"))
    world.proposed(files)
    first = world.rows()
    world.proposed(files)
    second = world.rows()
    for memo, row in first.items():
        assert {k: v for k, v in row.items() if k != "ts"} == {
            k: v for k, v in second[memo].items() if k != "ts"
        }

    world.rules(rule("grocer", "GROCER", "Expenses:Fun") + BUNDLE)
    world.proposed(files)
    changed = world.row("GROCER ONE")
    assert changed["proposed_account"] == "Expenses:Fun"
    assert changed["revision"] > first["GROCER ONE"]["revision"]
    assert world.row("BUNDLE COVER")["revision"] == first["BUNDLE COVER"]["revision"]


@pytest.mark.parametrize(
    ("memo", "first", "then", "changed"),
    [
        pytest.param(
            "GROCER ONE",
            GROCER,
            rule("grocer", "GROCER", "Expenses:Fun"),
            {"proposed_account"},
            id="account",
        ),
        pytest.param(
            "BUNDLE COVER",
            BUNDLE,
            BUNDLE.replace("1250", "1300"),
            {"proposed_splits"},
            id="split",
        ),
        pytest.param(
            "GROCER ONE",
            GROCER,
            GROCER.replace('"grocer"', '"renamed"'),
            {"rule_id"},
            id="rule-id",
        ),
        pytest.param(
            "GROCER ONE",
            GROCER + rule("other", "GROCER", "Expenses:Fun"),
            GROCER + rule("third", "GROCER", "Expenses:Fun"),
            {"queue_reason"},
            id="queue-reason",
        ),
    ],
)
def test_a_review_of_a_changed_row_cannot_approve_it(
    world: World, memo: str, first: str, then: str, changed: set[str]
) -> None:
    world.rules(first)
    files = world.statement((memo, "-30.00"))
    world.proposed(files)
    shown_row = world.row(memo)
    # A row with nothing proposed needs an account to be approved.
    typed = None if shown_row["method"] else "Expenses:Food"
    stale = marked(world.review(), shown_row, "a", typed)
    world.rules(then)
    world.proposed(files)
    now = world.row(memo)
    assert {c for c in PROPOSAL if now[c] != shown_row[c]} == changed
    assert now["revision"] == shown_row["revision"] + 1

    before = world.snapshot()
    decided = world.decide(stale)
    assert decided.code == 3, decided.err
    assert world.snapshot() == before


def test_a_review_of_a_row_without_a_proposal_cannot_approve_its_first(world: World) -> None:
    files = world.statement(("GROCER ONE", "-10.00"))
    world.proposed(files)
    world.forget("GROCER ONE")
    stale = marked(world.review(), world.row("GROCER ONE"), "a", "Expenses:Fun")
    world.proposed(files)
    before = world.snapshot()
    decided = world.decide(stale)
    assert decided.code == 3, decided.err
    assert world.snapshot() == before
    assert world.row("GROCER ONE")["revision"] == 1


# --- 7. what is not classified -----------------------------------------------------------


def test_decided_rows_and_chosen_matches_are_left_as_they_are(world: World) -> None:
    memos = [f"GROCER {w}" for w in ("A", "B", "C", "D", "E", "F", "G")]
    files = world.statement(*[(memo, "-10.00") for memo in memos])
    world.proposed(files)
    statuses = ("approved", "skipped", "rejected", "applied")
    for memo, status in zip(memos[:4], statuses, strict=True):
        world.sql("UPDATE proposals SET status = ? WHERE raw_memo = ?", status, memo)
    for memo, source in zip(memos[4:6], ("chosen", "rebound"), strict=True):
        world.sql(
            "UPDATE proposals SET disposition = 'match_existing', matched_entry = 'AB-X',"
            " match_source = ? WHERE raw_memo = ?",
            source,
            memo,
        )
    decisions = ("approved_account", "approved_splits", "human_correction")
    world.sql(
        "UPDATE proposals SET approved_account = 'Expenses:New', approved_splits = '[]',"
        " human_correction = '{}' WHERE raw_memo = ?",
        memos[6],
    )
    before = world.rows()

    world.rules(rule("grocer", "GROCER", "Expenses:Fun"))
    world.proposed(files)
    after = world.rows()
    for memo in memos[:6]:
        assert after[memo] == before[memo], memo
    assert [after[memos[6]][c] for c in decisions] == [before[memos[6]][c] for c in decisions]


# --- 8 and 9. holds ----------------------------------------------------------------------


def test_a_trade_line_is_queued_for_want_of_a_clearing_account(world: World) -> None:
    world.rules(RULES + trade("broker", "Assets:Checking"))
    world.proposed(world.statement(("SECURITIES ORDER", "-100.00")))
    row = world.row("SECURITIES ORDER")
    assert (row["disposition"], row["queue_reason"]) == ("queue", "no-clearing-account: broker")


MULTI_REASON = "the source account has more than one currency"


def test_every_line_of_a_source_with_two_currencies_is_queued(world: World) -> None:
    world.rules(RULES + trade("broker", "Assets:Multi"))
    world.proposed(
        world.statement(
            ("GROCER ABROAD", "-10.00"),
            ("BUNDLE COVER", "-30.00"),
            ("SECURITIES ORDER", "-100.00"),
            ("ZQXV KWJH", "-7.00"),
            source="Assets:Multi",
        )
    )
    for row in world.rows().values():
        assert (row["disposition"], row["queue_reason"]) == ("queue", MULTI_REASON)
    assert world.row("GROCER ABROAD")["proposed_account"] == "Expenses:Food"
    assert world.row("BUNDLE COVER")["proposed_splits"] is not None
    shown_accounts = [account for _, account in shown(world.review()).values()]
    assert "Expenses:Food" in shown_accounts


def test_a_narrowed_currency_list_hides_no_currency_staging_holds(world: World) -> None:
    world.rules(RULES + rule("over", "OVER", "Assets:Multi"))
    in_usd = world.statement(("GROCER ABROAD", "-10.00"), source="Assets:Multi", currency="USD")
    world.proposed(in_usd)
    world.configure(currencies={"Assets:Multi": ("EUR",)})
    world.proposed(world.statement(("OVER THERE", "-20.00")))

    abroad = world.row("GROCER ABROAD")
    assert (abroad["disposition"], abroad["queue_reason"]) == ("queue", MULTI_REASON)
    assert abroad["proposed_account"] == "Expenses:Food"
    into = world.row("OVER THERE")
    assert into["queue_reason"] == "account has more than one currency"


@pytest.mark.parametrize(
    ("lines", "currencies"),
    [
        pytest.param([], {"currency": "USD"}, id="declared"),
        pytest.param([], {"balance_currency": "USD"}, id="balance"),
        pytest.param([("ABROAD", "-1.00")], {"line_currency": "USD"}, id="line"),
    ],
)
def test_each_currency_an_admitted_statement_holds_counts(
    world: World, lines: list[tuple[str, str]], currencies: dict[str, Any]
) -> None:
    """USD is there once only: declared, of the balance, or of the line."""
    world.rules(RULES + rule("over", "OVER", "Assets:Multi"))
    world.proposed(world.statement(*lines, source="Assets:Multi", **currencies))
    world.configure(currencies={"Assets:Multi": ("EUR",)})
    world.proposed(
        world.statement(("GROCER ABROAD", "-10.00"), source="Assets:Multi", month=2),
        world.statement(("OVER THERE", "-20.00")),
    )
    assert world.row("GROCER ABROAD")["queue_reason"] == MULTI_REASON
    into = world.row("OVER THERE")
    assert (into["disposition"], into["queue_reason"]) == (
        "queue",
        "account has more than one currency",
    )


def test_a_rejected_statement_adds_no_currency(world: World) -> None:
    """One wrong file does not hold every line of the account it names."""
    world.rules(RULES + rule("over", "OVER", "Assets:Checking"))
    wrong = world.propose(world.statement(("GROCER ABROAD", "-1.00"), currency="USD"))
    assert wrong.code == 7, wrong.err
    recorded = "SELECT status, source_account, statement_currency FROM statements"
    assert [tuple(row.values()) for row in world.sql(recorded)] == [
        ("rejected", "Assets:Checking", "USD")
    ]

    world.proposed(
        world.statement(("GROCER ONE", "-10.00")),
        world.statement(("OVER THERE", "-20.00"), source="Assets:Savings"),
    )
    for memo in ("GROCER ONE", "OVER THERE"):
        row = world.row(memo)
        assert (row["disposition"], row["queue_reason"]) == ("create", None)


def test_a_posting_into_a_source_known_only_from_staging_is_queued(world: World) -> None:
    world.rules(RULES + rule("over", "OVER", "Assets:Multi"))
    world.proposed(
        world.statement(("GROCER ABROAD", "-1.00"), source="Assets:Multi", currency="USD")
    )
    world.configure("Assets:Checking")
    world.proposed(world.statement(("OVER THERE", "-20.00")))
    row = world.row("OVER THERE")
    assert (row["disposition"], row["queue_reason"]) == (
        "queue",
        "account has another currency",
    )
    assert row["proposed_account"] == "Assets:Multi"


@pytest.mark.parametrize(
    ("target", "reason"),
    [
        ("Assets:Multi", "account has more than one currency"),
        ("Assets:Pound", "account has another currency"),
    ],
)
def test_a_posting_into_a_source_of_other_currencies_is_queued(
    world: World, target: str, reason: str
) -> None:
    split = f"""
[[rule]]
id = "part"
match = {{ pattern = '^PART(?!\\w)' }}
splits = [
  {{ account = "Expenses:Fees", type = "fixed", cents = 100 }},
  {{ account = "{target}", type = "remainder" }},
]
"""
    world.rules(rule("over", "OVER", target) + split)
    world.proposed(world.statement(("OVER THERE", "-20.00"), ("PART THERE", "-20.00")))
    for memo in ("OVER THERE", "PART THERE"):
        row = world.row(memo)
        assert (row["disposition"], row["queue_reason"]) == ("queue", reason)
        assert row["method"] == "rule"
    assert world.row("OVER THERE")["proposed_account"] == target


def test_a_transfer_between_sources_of_one_currency_is_not_held(world: World) -> None:
    world.rules(rule("over", "OVER", "Assets:Savings"))
    world.proposed(world.statement(("OVER THERE", "-20.00")))
    assert world.row("OVER THERE")["disposition"] == "create"


# --- 10. a source that left the configuration ---------------------------------------------


def test_the_rows_of_a_removed_source_are_queued_and_come_back(world: World) -> None:
    files = world.statement(("GROCER ONE", "-10.00"), source="Assets:Savings")
    world.proposed(files)
    before = world.row("GROCER ONE")

    world.configure("Assets:Checking")
    world.proposed(files)
    held = world.row("GROCER ONE")
    assert held["disposition"] == "queue"
    assert held["queue_reason"] == "the source account is not configured"
    for column in ("proposed_account", "method", "rule_id"):
        assert held[column] == before[column]
    assert held["revision"] > before["revision"]

    world.configure()
    world.proposed(files)
    back = world.row("GROCER ONE")
    assert (back["disposition"], back["queue_reason"]) == ("create", None)
    assert back["revision"] > held["revision"]


def test_a_removed_source_keeps_what_knn_proposed_from_its_history(world: World) -> None:
    world.configure(knn=KNN)
    files = world.statement(("DELTA CLUB", "-9.00"), source="Assets:Savings")
    world.proposed(files)
    before = world.row("DELTA CLUB")
    assert (before["method"], before["proposed_account"]) == ("knn", "Expenses:Fun")

    world.configure("Assets:Checking", knn=KNN)
    world.proposed(files)
    held = world.row("DELTA CLUB")
    assert held["queue_reason"] == "the source account is not configured"
    for column in PROPOSAL[2:]:
        assert held[column] == before[column]


def test_a_removed_source_with_two_currencies_is_told_as_removed(world: World) -> None:
    """With a proposal, with none, and as an older ``propose`` staged it: that the source
    is not configured comes before its currencies."""
    memos = ("GROCER ONE", "ZQXV KWJH", "GROCER TWO")
    files = world.statement(*[(memo, "-10.00") for memo in memos], source="Assets:Multi")
    # Staging holds both currencies, so the source has two without its configuration.
    world.proposed(files, world.statement(source="Assets:Multi", currency="USD", month=2))
    assert {world.row(memo)["queue_reason"] for memo in memos} == {MULTI_REASON}
    world.forget("GROCER TWO")

    world.configure("Assets:Checking")
    world.proposed(files)
    for memo in memos:
        row = world.row(memo)
        assert row["disposition"] == "queue"
        assert row["queue_reason"] == "the source account is not configured"
    assert world.row("GROCER ONE")["proposed_account"] == "Expenses:Food"
    assert world.row("ZQXV KWJH")["proposed_account"] is None
    first = world.row("GROCER TWO")
    assert (first["proposed_account"], first["rule_id"]) == ("Expenses:Food", "grocer")


# --- 11. what is refused before the ledger loads ------------------------------------------


def _bad_rules(world: World) -> None:
    world.rules('[[rule]]\nid = "broken"\n')


def _public_rules(world: World) -> None:
    world.rules_file.chmod(0o644)


def _bad_profile(world: World) -> None:
    directory = world.rules_file.parent / "normaliser"
    directory.mkdir()
    (directory / "default.toml").write_text("rules = 'ZQXV-PATTERN'\n", encoding="utf-8")


def _dangling_rules(world: World) -> None:
    world.rules_file.unlink()
    world.rules_file.symlink_to(world.root / "nowhere")


def _knn(text: str) -> Any:
    return lambda world: world.configure(knn="[knn]\n" + text)


faulty = pytest.mark.parametrize(
    ("spoil", "named"),
    [
        pytest.param(_bad_rules, "rule[1]", id="rules"),
        pytest.param(_public_rules, "rules file", id="rules-mode"),
        pytest.param(_dangling_rules, "rules file", id="rules-dangling"),
        pytest.param(_bad_profile, "normaliser", id="normaliser"),
        pytest.param(_knn("max_distance = 0.3\n"), "min_margin", id="one-key"),
        pytest.param(_knn("min_margin = 0.5\n"), "max_distance", id="the-other-key"),
        pytest.param(
            _knn("max_distance = '0.3'\nmin_margin = 0.5\n"), "max_distance", id="text"
        ),
        pytest.param(_knn("max_distance = 0.3\nmin_margin = true\n"), "min_margin", id="bool"),
        pytest.param(
            _knn("max_distance = false\nmin_margin = 0.5\n"), "max_distance", id="false"
        ),
        pytest.param(
            _knn("max_distance = -0.1\nmin_margin = 0.5\n"), "max_distance", id="distance-low"
        ),
        pytest.param(
            _knn("max_distance = 1\nmin_margin = 0.5\n"), "max_distance", id="distance-1"
        ),
        pytest.param(_knn("max_distance = nan\nmin_margin = 0.5\n"), "max_distance", id="nan"),
        pytest.param(_knn("max_distance = 0.3\nmin_margin = 0\n"), "min_margin", id="margin-0"),
        pytest.param(
            _knn("max_distance = 0.3\nmin_margin = 1.5\n"), "min_margin", id="margin-high"
        ),
    ],
)


@faulty
def test_a_faulty_input_exits_2_before_the_ledger_loads(
    world: World, spoil: Any, named: str
) -> None:
    files = world.statement(("GROCER ONE", "-10.00"))
    world.proposed(files)
    before = world.snapshot()
    spoil(world)
    world.ledger.write_text("this is no ledger\n", encoding="utf-8")

    result = world.propose(files, world.statement(("GROCER TWO", "-11.00"), month=2))
    assert (result.code, result.out) == (2, "")
    assert named in result.err
    assert "load error" not in result.err
    for value in ("GROCER", "SYNTHETIC SHOP", "Expenses", "Assets", "10.00", "ZQXV"):
        assert value not in result.err
    assert world.snapshot() == before


@faulty
def test_a_faulty_input_does_not_upgrade_an_older_store(
    world: World, spoil: Any, named: str
) -> None:
    files = world.statement(("GROCER ONE", "-10.00"))
    world.proposed(files)
    # The store as version 4 left it: version 5 only adds this table.
    world.sql("DROP TABLE owned_file")
    world.sql("PRAGMA user_version = 4")
    before = world.store.read_bytes()
    spoil(world)
    result = world.propose(files)
    assert result.code == 2
    assert named in result.err
    assert world.store.read_bytes() == before


@faulty
def test_a_faulty_input_makes_no_store(world: World, spoil: Any, named: str) -> None:
    spoil(world)
    result = world.propose(world.statement(("GROCER ONE", "-10.00")))
    assert result.code == 2
    assert named in result.err
    assert not world.store.parent.exists()


# --- 12. the review file ------------------------------------------------------------------


def test_the_review_file_lists_every_row_with_its_proposal_marked_open(world: World) -> None:
    world.rules(RULES + rule("over", "OVER", "Assets:Pound"))
    world.proposed(
        world.statement(
            ("GROCER ONE", "-10.00"),
            ("BUNDLE COVER", "-30.00"),
            ("OVER THERE", "-20.00"),
            ("ZQXV KWJH", "-7.00"),
        )
    )
    text = world.review()
    lines = shown(text)
    expected = {
        "GROCER ONE": "Expenses:Food",
        "BUNDLE COVER": "(split)",
        "OVER THERE": "Assets:Pound",
        "ZQXV KWJH": "(none)",
    }
    for memo, account in expected.items():
        proposal = world.row(memo)["proposal_id"]
        found = [value for row_id, value in lines.items() if proposal.endswith(row_id)]
        assert found == [("?", account)], memo
    assert "Expenses:Insurance:A" in text
    assert "Expenses:Insurance:B" in text


# --- 13. standard error closed ------------------------------------------------------------

# Writes to descriptor 1 as the ledger loads, and records where it points: with standard
# error closed it is /dev/null, and never a library that an import left open at descriptor 2.
WATCHING_PLUGIN = """\
import os

__plugins__ = ["watch"]


def watch(entries, options_map):
    with open(os.environ["WATCHED"], "w", encoding="utf-8") as found:
        found.write(os.readlink("/proc/self/fd/1"))
    os.write(1, b"a plugin's own words")
    return entries, []
"""


def test_with_standard_error_closed_the_report_is_all_of_standard_output(
    world: World,
) -> None:
    (world.root / "watching_plugin.py").write_text(WATCHING_PLUGIN, encoding="utf-8")
    ledger = world.ledger.read_text(encoding="utf-8")
    world.ledger.write_text('plugin "watching_plugin"\n' + ledger, encoding="utf-8")
    watched = world.root / "watched"
    files = world.statement(("GROCER ONE", "-10.00"))
    run = "from autobook.cli import main; raise SystemExit(main())"
    argv = [sys.executable, "-c", run, "propose", "--config", str(world.config), files]
    done = subprocess.run(  # noqa: S603 - this interpreter and our own arguments
        ["/bin/sh", "-c", f"{shlex.join(argv)} 2>&-"],
        env=dict(
            os.environ,
            PYTHONPATH=os.pathsep.join([str(world.root), *(p for p in sys.path if p)]),
            WATCHED=str(watched),
        ),
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    assert (done.returncode, done.stdout) == (0, "file 1: admitted\n")
    assert watched.read_text(encoding="utf-8") == os.devnull
    assert world.row("GROCER ONE")["rule_id"] == "grocer"
