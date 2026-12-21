"""The `existing` contract the reader builds (proposal 0005 sections 4.4, 8.2, 18.1).

Every ledger here is invented and written to a temporary directory.
"""

from __future__ import annotations

import dataclasses
import datetime
import decimal
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from beancount.core import data

from autobook import contracts
from autobook.book import identity, reader

GIRO = ("Aktiva", "Girokonto")
VERRECHNUNG = ("Aktiva", "Broker", "Verrechnung")
CLEARING = ("Aktiva", "Broker", "Clearing")
RETIRED = ("Aktiva", "Broker", "Alt")

ID_A = "AB-01JZ8M3Q6T5W9X2C4V7B1N0PKD"
ID_B = "AB-01JZ8M3Q6T5W9X2C4V7B1N0PKE"

HEADER = """\
option "name_assets" "Aktiva"
option "name_liabilities" "Passiva"
option "name_equity" "Eigenkapital"
option "name_income" "Einnahmen"
option "name_expenses" "Ausgaben"

2020-01-01 open Aktiva:Girokonto
2020-01-01 open Aktiva:Zweitkonto
2020-01-01 open Aktiva:Franken CHF
2020-01-01 open Aktiva:Dollar
2020-01-01 open Aktiva:Broker:Verrechnung
2020-01-01 open Aktiva:Broker:Clearing
2020-01-01 open Aktiva:Broker:Alt
2020-01-01 open Aktiva:Broker:Depot
2020-01-01 open Eigenkapital:Anfang
2020-01-01 open Eigenkapital:Tausch
2020-01-01 open Ausgaben:Lebensmittel
2020-01-01 open Ausgaben:Gebuehren

2020-01-01 commodity ACME
  isin: "XS0000000000"
2020-01-01 commodity BETA
  ofx-secid: "BEISPIEL-1"
2020-01-01 commodity GAMMA
  security: TRUE

"""


def day(n: int) -> datetime.date:
    return datetime.date(2026, 3, n)


def entry(
    narration: str,
    *postings: str,
    date: int = 2,
    flag: str = "*",
    autobook_id: str | None = None,
) -> str:
    meta = [] if autobook_id is None else [f'  autobook-id: "{autobook_id}"']
    lines = [f'2026-03-{date:02} {flag} "{narration}"', *meta]
    lines += [f"  {posting}" for posting in postings]
    return "\n".join(lines) + "\n\n"


def spend(narration: str, amount: str = "-42.90 EUR", **kwargs: Any) -> str:
    number, currency = amount.split()
    other = number.removeprefix("-") if number.startswith("-") else f"-{number}"
    return entry(
        narration,
        f"Aktiva:Girokonto  {amount}",
        f"Ausgaben:Lebensmittel  {other} {currency}",
        **kwargs,
    )


def ledger(tmp_path: Path, body: str) -> Path:
    main = tmp_path / "main.beancount"
    main.write_text(HEADER + body, encoding="utf-8")
    return main


def search(
    account: tuple[str, ...] = GIRO,
    cents: int = -4290,
    currency: str = "EUR",
    first: int = 1,
    last: int = 7,
) -> contracts.Search:
    return contracts.Search(account, currency, cents, day(first), day(last))


def screen(
    account: tuple[str, ...] = GIRO,
    sign: contracts.Direction = "debit",
    first: int = 1,
    last: int = 7,
) -> contracts.ScreenWindow:
    return contracts.ScreenWindow(account, "EUR", sign, day(first), day(last))


def settlement(
    account: tuple[str, ...] = VERRECHNUNG, first: int = 1, last: int = 7
) -> contracts.SettlementWindow:
    return contracts.SettlementWindow(account, day(first), day(last))


def ask(
    main: Path,
    searches: tuple[contracts.Search, ...] = (),
    screens: tuple[contracts.ScreenWindow, ...] = (),
    settlements: tuple[contracts.SettlementWindow, ...] = (),
) -> contracts.ExistingContract:
    reading = reader.read(main, (GIRO,))
    assert reading.errors == (), reading.errors
    return reading.existing(
        contracts.ExistingRequest(
            searches=searches,
            screen_windows=screens,
            settlement_windows=settlements,
            clearing_accounts=(CLEARING, RETIRED),
            settlement_accounts=(VERRECHNUNG,),
            known_currencies=("EUR", "USD"),
        )
    )


def hashes(main: Path) -> dict[str, str]:
    """The content hash of each loaded transaction, by narration."""
    entries, errors, _ = reader.load(main)
    assert errors == [], errors
    return {
        str(e.narration): identity.content_hash(e)
        for e in entries
        if isinstance(e, data.Transaction)
    }


def narrations(entries: tuple[contracts.LedgerEntry, ...]) -> list[str]:
    return sorted(e.narration for e in entries)


def line_of(main: Path, narration: str) -> int:
    lines = main.read_text(encoding="utf-8").splitlines()
    [number] = [n for n, line in enumerate(lines, 1) if f'"{narration}"' in line]
    return number


# --- ids and candidates --------------------------------------------------------------


def test_a_hand_written_and_an_autobook_entry_are_both_candidates(tmp_path: Path) -> None:
    main = ledger(tmp_path, spend("hand") + spend("booked", date=4, autobook_id=ID_A))
    existing = ask(main, searches=(search(),))
    [result] = existing.candidates
    assert result.search == search()
    found = {e.narration: e for e in result.entries}
    assert sorted(found) == ["booked", "hand"]
    expected = hashes(main)
    for name, candidate in found.items():
        assert candidate.content_hash == expected[name]
        assert candidate.review_fingerprint == expected[name]
    assert found["booked"].claim_key == ID_A
    assert found["hand"].claim_key == expected["hand"]

    [listed] = existing.ids
    assert (listed.autobook_id, listed.count) == (ID_A, 1)
    assert (listed.file, listed.line) == (str(main), line_of(main, "booked"))
    assert listed.entry == found["booked"]


def test_a_candidate_shows_the_entry_as_loaded(tmp_path: Path) -> None:
    body = (
        '2026-03-02 * "Laden" "Einkauf"\n'
        "  Aktiva:Girokonto       -42.90 EUR\n"
        "  Ausgaben:Lebensmittel\n"
    )
    [result] = ask(ledger(tmp_path, body), searches=(search(),)).candidates
    [found] = result.entries
    assert (found.date, found.flag, found.payee, found.narration) == (
        day(2),
        "*",
        "Laden",
        "Einkauf",
    )
    # The amount the user left out is the one the load filled in.
    assert [(p.account, p.units.number, p.units.currency) for p in found.postings] == [
        (GIRO, "-42.90", "EUR"),
        (("Ausgaben", "Lebensmittel"), "42.90", "EUR"),
    ]
    assert [(m.account, m.currency, m.number, m.amount_cents) for m in found.net] == [
        (GIRO, "EUR", "-42.90", -4290),
        (("Ausgaben", "Lebensmittel"), "EUR", "42.90", 4290),
    ]


def test_lines_added_above_move_the_entry_but_not_its_identity(tmp_path: Path) -> None:
    body = spend("hand") + spend("booked", date=4, autobook_id=ID_A)
    before = ask(ledger(tmp_path, body), searches=(search(),))
    main = ledger(tmp_path, "; a comment\n\n" + spend("unrelated", "-1.00 EUR", date=1) + body)
    after = ask(main, searches=(search(),))

    assert after.ids[0].line == line_of(main, "booked")
    assert after.ids[0].line > before.ids[0].line
    identities = [
        {e.narration: (e.content_hash, e.claim_key) for e in c.candidates[0].entries}
        for c in (before, after)
    ]
    assert identities[0] == identities[1]
    assert sorted(identities[0]) == ["booked", "hand"]
    # Only `ids` says where an entry is.
    document = contracts.serialise_existing(after)
    for candidate in document["candidates"][0]["entries"]:
        assert not {"file", "line"} & set(candidate)


@pytest.mark.parametrize(
    "body",
    [
        pytest.param(spend("x", "-42.90 USD"), id="another-currency"),
        pytest.param(spend("x", "42.90 EUR"), id="other-sign"),
        pytest.param(spend("x", "-42.901 EUR"), id="not-whole-cents"),
        pytest.param(spend("x", date=8), id="after-the-window"),
        pytest.param(spend("x").replace("2026-03-02", "2026-02-28"), id="before-the-window"),
        pytest.param(
            entry(
                "x",
                "Aktiva:Girokonto  -42.90 EUR",
                "Aktiva:Girokonto   20.00 EUR",
                "Ausgaben:Lebensmittel  22.90 EUR",
            ),
            id="net-differs",
        ),
    ],
)
def test_what_is_not_a_candidate(tmp_path: Path, body: str) -> None:
    [result] = ask(ledger(tmp_path, body), searches=(search(),)).candidates
    assert result.entries == ()


def test_the_window_is_inclusive_and_each_search_is_answered(tmp_path: Path) -> None:
    body = spend("first", date=1) + spend("last", date=7) + spend("small", "-1.00 EUR")
    searches = (search(), search(cents=-100), search(("Aktiva", "Zweitkonto")))
    results = ask(ledger(tmp_path, body), searches=searches).candidates
    assert [r.search for r in results] == list(searches)
    assert [narrations(r.entries) for r in results] == [["first", "last"], ["small"], []]


def test_the_net_movement_is_summed_exactly(tmp_path: Path) -> None:
    body = entry(
        "two legs",
        "Aktiva:Girokonto  -100000.00 EUR",
        "Aktiva:Girokonto  -23456.78 EUR",
        "Ausgaben:Lebensmittel  123456.78 EUR",
    )
    reading = reader.read(ledger(tmp_path, body), ())
    request = contracts.ExistingRequest((search(cents=-12345678),), (), (), (), (), ("EUR",))
    # The caller's context must not round the sum to four digits.
    with decimal.localcontext(prec=4):
        [result] = reading.existing(request).candidates
    [found] = result.entries
    assert (found.net[0].number, found.net[0].amount_cents) == ("-123456.78", -12345678)


@pytest.mark.parametrize(
    "value",
    [
        '"AB-123"',
        f'"{ID_A.lower()}"',
        f'"{ID_A[:-1]}I"',
        f'"{ID_A}X"',
        f'"{ID_A}\n"',
        '"mein Beleg"',
        "42",
    ],
)
def test_another_value_of_autobook_id_is_the_users(tmp_path: Path, value: str) -> None:
    body = spend("x").replace('"x"\n', f'"x"\n  autobook-id: {value}\n')
    main = ledger(tmp_path, body)
    existing = ask(main, searches=(search(),), screens=(screen(),))
    assert existing.ids == ()
    [found] = existing.candidates[0].entries
    assert found.claim_key == found.content_hash == hashes(main)["x"]
    assert existing.screen[0].occurrences == ()


def test_a_copied_id_is_listed_twice_with_its_count(tmp_path: Path) -> None:
    body = (
        spend("original", autobook_id=ID_A)
        + spend("copy", "-7.00 EUR", date=20, autobook_id=ID_A)
        + spend("other", autobook_id=ID_B)
    )
    main = ledger(tmp_path, body)
    listed = ask(main).ids
    assert sorted((i.entry.narration, i.autobook_id, i.count, i.line) for i in listed) == [
        ("copy", ID_A, 2, line_of(main, "copy")),
        ("original", ID_A, 2, line_of(main, "original")),
        ("other", ID_B, 1, line_of(main, "other")),
    ]


def test_an_entry_in_an_included_file_is_listed_there(tmp_path: Path) -> None:
    owned = tmp_path / "owned.beancount"
    owned.write_text(HEADER.split("\n\n")[0] + "\n\n" + spend("booked", autobook_id=ID_A))
    main = ledger(tmp_path, 'include "owned.beancount"\n')
    existing = ask(main)
    [listed] = existing.ids
    assert (listed.file, listed.line) == (str(owned), line_of(owned, "booked"))
    assert [f.path for f in existing.files] == [str(main), str(owned)]
    assert existing.errors == ()
    assert existing.root_names.assets == "Aktiva"
    assert existing.root_names.expenses == "Ausgaben"


# --- the trade-evidence flag ---------------------------------------------------------


def two_legs(other: str, second: str = "100.00 EUR") -> str:
    return entry("x", "Aktiva:Girokonto  -100.00 EUR", f"{other}  {second}")


def in_units(commodity: str) -> str:
    """A trade booked through a trading account: no cost and no price."""
    return entry(
        "x",
        "Aktiva:Girokonto     -100.00 EUR",
        "Eigenkapital:Tausch   100.00 EUR",
        f"Aktiva:Broker:Depot   5 {commodity}",
        f"Eigenkapital:Tausch  -5 {commodity}",
    )


@pytest.mark.parametrize(
    ("body", "account", "expected"),
    [
        pytest.param(two_legs("Aktiva:Broker:Clearing"), GIRO, True, id="clearing"),
        pytest.param(two_legs("Aktiva:Broker:Alt"), GIRO, True, id="retired-clearing"),
        pytest.param(
            entry(
                "x",
                "Aktiva:Broker:Verrechnung  -105.00 EUR",
                "Aktiva:Girokonto            100.00 EUR",
                "Ausgaben:Gebuehren            5.00 EUR",
            ),
            VERRECHNUNG,
            True,
            id="three-postings-on-settlement",
        ),
        pytest.param(
            entry(
                "x",
                "Aktiva:Broker:Depot  1 WIDGET {100.00 EUR}",
                "Aktiva:Girokonto  -100.00 EUR",
            ),
            GIRO,
            True,
            id="held-at-cost",
        ),
        pytest.param(in_units("ACME"), GIRO, True, id="security-isin"),
        pytest.param(in_units("BETA"), GIRO, True, id="security-ofx-secid"),
        pytest.param(in_units("GAMMA"), GIRO, True, id="security-true"),
        pytest.param(
            two_legs("Aktiva:Franken", "95.00 CHF @@ 100.00 EUR"),
            GIRO,
            True,
            id="priced-unknown-units",
        ),
        pytest.param(
            entry(
                "x",
                "Aktiva:Girokonto  -100.00 EUR @ 0.95 CHF",
                "Aktiva:Franken      95.00 CHF",
            ),
            GIRO,
            True,
            id="priced-unknown-price",
        ),
        pytest.param(two_legs("Ausgaben:Lebensmittel"), GIRO, False, id="plain-cash"),
        pytest.param(
            entry(
                "x",
                "Aktiva:Girokonto       -42.90 EUR",
                "Ausgaben:Lebensmittel   42.90 EUR",
                "Aktiva:Broker:Clearing   0.00 EUR",
            ),
            GIRO,
            False,
            id="clearing-leg-of-zero",
        ),
        pytest.param(
            entry(
                "x",
                "Aktiva:Girokonto          -42.90 EUR",
                "Ausgaben:Lebensmittel      30.00 EUR",
                "Ausgaben:Gebuehren         12.90 EUR",
                "Aktiva:Broker:Verrechnung   0.00 EUR",
            ),
            VERRECHNUNG,
            False,
            id="settlement-leg-of-zero",
        ),
        pytest.param(
            entry(
                "x",
                "Aktiva:Girokonto  -105.00 EUR",
                "Ausgaben:Lebensmittel  100.00 EUR",
                "Ausgaben:Gebuehren       5.00 EUR",
            ),
            GIRO,
            False,
            id="three-postings-elsewhere",
        ),
        pytest.param(
            two_legs("Aktiva:Broker:Verrechnung"), GIRO, False, id="two-on-settlement"
        ),
        pytest.param(
            two_legs("Aktiva:Dollar", "110.00 USD @@ 100.00 EUR"),
            GIRO,
            False,
            id="priced-between-known",
        ),
        pytest.param(in_units("WIDGET"), GIRO, False, id="undeclared-commodity"),
    ],
)
def test_the_trade_evidence_flag(
    tmp_path: Path, body: str, account: tuple[str, ...], expected: bool
) -> None:
    [result] = ask(ledger(tmp_path, body), settlements=(settlement(account),)).settlement
    [found] = result.entries
    assert found.trade_evidence is expected


def test_a_declared_security_is_no_known_currency(tmp_path: Path) -> None:
    # No posting holds units of the security: only the price names it, so only its
    # declaration can set the flag once the caller lists it as a known currency.
    body = entry(
        "x",
        "Aktiva:Girokonto  -100.00 EUR @ 0.01 ACME",
        "Aktiva:Dollar      200.00 USD @ 0.005 ACME",
    )
    reading = reader.read(ledger(tmp_path, body), ())
    request = contracts.ExistingRequest(
        (), (), (settlement(GIRO),), (), (), ("ACME", "EUR", "USD")
    )
    [found] = reading.existing(request).settlement[0].entries
    assert found.trade_evidence


def test_units_cost_and_price_are_exact_text(tmp_path: Path) -> None:
    body = entry(
        "buy",
        'Aktiva:Broker:Depot  1.23456 ACME {81.0005 EUR, "lot-1"} @ 82.50 EUR',
        "Aktiva:Girokonto  -100.00 EUR",
        "Ausgaben:Gebuehren  -0.0000 EUR",
        "Eigenkapital:Tausch",
    )
    [result] = ask(ledger(tmp_path, body), settlements=(settlement(GIRO),)).settlement
    [found] = result.entries
    depot = found.postings[0]
    assert (depot.units.number, depot.units.currency) == ("1.23456", "ACME")
    assert depot.cost == contracts.EntryCost("81.0005", "EUR", day(2), "lot-1")
    assert depot.price == contracts.Quantity("82.50", "EUR")
    [movement] = [m for m in found.net if m.currency == "ACME"]
    assert (movement.number, movement.amount_cents) == ("1.23456", None)


# --- settlement and screen -----------------------------------------------------------


def test_settlement_evidence_is_every_movement_at_any_amount(tmp_path: Path) -> None:
    def settle(narration: str, amount: str, **kwargs: Any) -> str:
        return entry(
            narration,
            f"Aktiva:Broker:Verrechnung  {amount} EUR",
            "Ausgaben:Gebuehren",
            **kwargs,
        )

    body = (
        settle("searched", "-100.00")
        + settle("another amount", "-3.33")
        + settle("incoming", "12.00", flag="!")
        + settle("late", "-100.00", date=9)
        + spend("elsewhere")
        + entry(
            "nets to zero",
            "Aktiva:Broker:Verrechnung  -5.00 EUR",
            "Aktiva:Broker:Verrechnung   5.00 EUR",
        )
    )
    existing = ask(
        ledger(tmp_path, body),
        searches=(search(VERRECHNUNG, -10000),),
        settlements=(settlement(),),
    )
    assert narrations(existing.candidates[0].entries) == ["searched"]
    [result] = existing.settlement
    assert result.window == settlement()
    assert narrations(result.entries) == [
        "another amount",
        "incoming",
        "nets to zero",
        "searched",
    ]


def test_the_screen_lists_every_occurrence_at_any_amount(tmp_path: Path) -> None:
    body = (
        spend("one", "-11.11 EUR", autobook_id=ID_A)
        + spend("one again", "-11.11 EUR", autobook_id=ID_A)
        + spend("credit", "11.11 EUR", autobook_id=ID_B)
        + spend("dollar", "-11.11 USD", autobook_id=ID_B)
        + spend("late", "-11.11 EUR", date=9, autobook_id=ID_B)
        + spend("by hand", "-11.11 EUR")
        + entry(
            "nets to zero",
            "Aktiva:Girokonto  -5.00 EUR",
            "Aktiva:Girokonto   5.00 EUR",
            autobook_id=ID_B,
        )
    )
    main = ledger(tmp_path, body)
    # No search: the screen does not depend on the exact-amount filter.
    existing = ask(main, screens=(screen(), screen(sign="credit")))
    debit, credit = existing.screen
    assert debit.window == screen()
    expected = hashes(main)
    assert sorted(
        (o.autobook_id, o.review_fingerprint, o.count) for o in debit.occurrences
    ) == sorted([(ID_A, expected["one"], 2), (ID_A, expected["one again"], 2)])
    assert [(o.autobook_id, o.review_fingerprint, o.count) for o in credit.occurrences] == [
        (ID_B, expected["credit"], 4)
    ]


def test_two_identical_copies_are_two_occurrences(tmp_path: Path) -> None:
    body = spend("same", autobook_id=ID_A) * 2
    [result] = ask(ledger(tmp_path, body), screens=(screen(),)).screen
    assert len(result.occurrences) == 2
    assert result.occurrences[0] == result.occurrences[1]
    assert result.occurrences[0].count == 2


# --- what someone wrote --------------------------------------------------------------


def test_the_loaders_own_transactions_are_in_no_section(tmp_path: Path) -> None:
    # The padding entry gets the pad directive's metadata, so it even carries an ID:
    # only its flag says that nobody wrote it.
    body = (
        "2026-03-02 pad Aktiva:Girokonto Eigenkapital:Anfang\n"
        f'  autobook-id: "{ID_A}"\n'
        "2026-03-05 balance Aktiva:Girokonto  -42.90 EUR\n"
    )
    main = ledger(tmp_path, body)
    loaded = [e for e in reader.load(main)[0] if isinstance(e, data.Transaction)]
    assert [(e.flag, str(e.postings[0].units)) for e in loaded] == [("P", "-42.90 EUR")]
    assert loaded[0].meta["autobook-id"] == ID_A
    existing = ask(
        main, searches=(search(),), screens=(screen(),), settlements=(settlement(GIRO),)
    )
    assert existing.ids == ()
    assert existing.candidates[0].entries == ()
    assert existing.screen[0].occurrences == ()
    assert existing.settlement[0].entries == ()


def test_an_entry_marked_for_attention_is_a_candidate(tmp_path: Path) -> None:
    main = ledger(tmp_path, spend("unsure", flag="!"))
    [found] = ask(main, searches=(search(),)).candidates[0].entries
    assert (found.narration, found.flag) == ("unsure", "!")


# --- the contract --------------------------------------------------------------------


def full(tmp_path: Path) -> contracts.ExistingContract:
    """A contract with something in every section."""
    body = (
        spend("hand")
        + spend("booked", autobook_id=ID_A)
        + entry(
            "buy",
            'Aktiva:Broker:Depot  2 ACME {50.00 EUR, "lot-1"} @ 51.00 EUR',
            "Aktiva:Broker:Verrechnung  -100.00 EUR",
        )
    )
    existing = ask(
        ledger(tmp_path, body),
        searches=(search(),),
        screens=(screen(),),
        settlements=(settlement(),),
    )
    assert existing.ids
    assert existing.candidates[0].entries
    assert existing.screen[0].occurrences
    assert existing.settlement[0].entries
    return existing


def test_the_contract_round_trips(tmp_path: Path) -> None:
    existing = full(tmp_path)
    document = contracts.serialise_existing(existing)
    assert (document["contract"], document["version"]) == ("existing", 1)
    assert contracts.parse_existing(document) == existing
    assert contracts.existing_from_json(contracts.existing_to_json(existing)) == existing


def candidate(document: dict[str, Any]) -> dict[str, Any]:
    found: dict[str, Any] = document["candidates"][0]["entries"][0]
    return found


def booked(document: dict[str, Any]) -> dict[str, Any]:
    """The candidate that carries a proposal ID, the one ids lists too."""
    entries = document["candidates"][0]["entries"]
    found: dict[str, Any]
    [found] = [e for e in entries if e["claim_key"] == ID_A]
    assert found == document["ids"][0]["entry"]
    return found


def drop_booked(document: dict[str, Any]) -> None:
    document["candidates"][0]["entries"].remove(booked(document))


@pytest.mark.parametrize(
    "spoil",
    [
        pytest.param(lambda d: d.update(version=2), id="unknown-version"),
        pytest.param(lambda d: d.update(version=True), id="bool-version"),
        pytest.param(lambda d: d.update(contract="coa"), id="other-contract"),
        pytest.param(
            lambda d: d["candidates"][0]["search"].update(amount_cents=-4290.0),
            id="float-search-amount",
        ),
        pytest.param(
            lambda d: candidate(d)["net"][0].update(amount_cents=-4290.0),
            id="float-net-amount",
        ),
        pytest.param(
            lambda d: candidate(d)["net"][0].update(amount_cents=-4291),
            id="cents-disagree",
        ),
        pytest.param(
            lambda d: candidate(d)["postings"][0]["units"].update(number=-42.9),
            id="float-units",
        ),
        pytest.param(
            lambda d: candidate(d)["postings"][0]["units"].update(number="NaN"),
            id="not-finite",
        ),
        pytest.param(
            lambda d: candidate(d)["postings"][0]["units"].update(number="0E-999999999"),
            id="huge-exponent",
        ),
        pytest.param(lambda d: d["ids"][0].update(line=True), id="bool-line"),
        pytest.param(lambda d: d["ids"][0].update(count=2), id="count-disagrees"),
        pytest.param(
            lambda d: d["screen"][0]["occurrences"][0].update(count=2),
            id="screen-count-disagrees",
        ),
        pytest.param(lambda d: d.pop("settlement"), id="missing-section"),
        pytest.param(lambda d: candidate(d).update(line=3), id="unknown-field"),
        pytest.param(lambda d: candidate(d).update(flag="P"), id="loader-flag"),
        pytest.param(lambda d: candidate(d).update(trade_evidence=0), id="int-flag"),
        pytest.param(
            lambda d: candidate(d).update(review_fingerprint="0" * 64),
            id="fingerprint-not-the-hash",
        ),
        pytest.param(
            lambda d: d["candidates"][0]["search"].update(amount_cents=0),
            id="zero-search",
        ),
        pytest.param(
            lambda d: d["candidates"][0]["search"].update(amount_cents=2**63),
            id="search-beyond-a-line",
        ),
        pytest.param(
            lambda d: candidate(d)["net"][0].update(number="1" * 4301, amount_cents=10**4302),
            id="4301-digit-net-in-cents",
        ),
        pytest.param(
            lambda d: d["candidates"][0]["search"].update(amount_cents=10**4400),
            id="4401-digit-search",
        ),
        # Evidence that contradicts itself (sections that disagree with each other).
        pytest.param(
            lambda d: d["candidates"][0]["search"].update(amount_cents=-4291),
            id="candidate-at-another-amount",
        ),
        pytest.param(
            lambda d: d["candidates"][0]["search"].update(currency="USD"),
            id="candidate-in-another-currency",
        ),
        pytest.param(
            lambda d: d["candidates"][0]["search"].update(date_to="2026-03-01"),
            id="candidate-outside-the-window",
        ),
        pytest.param(
            lambda d: candidate(d)["postings"][1]["units"].update(number="42.80"),
            id="net-not-the-postings",
        ),
        pytest.param(drop_booked, id="candidate-in-ids-left-out"),
        pytest.param(
            lambda d: booked(d).update(narration="something else"),
            id="candidate-not-as-in-ids",
        ),
        pytest.param(
            lambda d: d["screen"][0]["occurrences"][0].update(review_fingerprint="0" * 64),
            id="unrelated-screen-fingerprint",
        ),
        pytest.param(lambda d: d["screen"][0]["occurrences"].pop(), id="occurrence-left-out"),
        pytest.param(
            lambda d: d["screen"][0]["window"].update(sign="credit"),
            id="occurrence-in-the-other-direction",
        ),
        pytest.param(
            lambda d: d["settlement"][0]["window"].update(account=["Aktiva", "Zweitkonto"]),
            id="settlement-off-the-account",
        ),
        # An account that is one joined component.
        pytest.param(
            lambda d: d["candidates"][0]["search"].update(account=["Aktiva:Girokonto"]),
            id="joined-search-account",
        ),
        pytest.param(
            lambda d: candidate(d)["postings"][0].update(account=["Aktiva:Girokonto"]),
            id="joined-posting-account",
        ),
    ],
)
def test_parse_refuses(tmp_path: Path, spoil: Callable[[dict[str, Any]], object]) -> None:
    document = json.loads(json.dumps(contracts.serialise_existing(full(tmp_path))))
    spoil(document)
    with pytest.raises(contracts.ContractError):
        contracts.parse_existing(document)


@pytest.mark.parametrize(
    "build",
    [
        pytest.param(lambda: search(first=7, last=1), id="inverted-window"),
        pytest.param(lambda: search(cents=True), id="bool-amount"),
        pytest.param(lambda: search("Aktiva:Girokonto"), id="joined-account"),  # type: ignore[arg-type]
        pytest.param(lambda: search(("Aktiva:Girokonto",)), id="joined-component"),
        pytest.param(lambda: search(("Aktiva", "Giro konto")), id="spaced-component"),
        pytest.param(lambda: screen(("Aktiva:Girokonto",)), id="joined-screen-account"),
        pytest.param(
            lambda: settlement(("Aktiva:Broker", "Verrechnung")), id="joined-settlement"
        ),
        pytest.param(
            lambda: contracts.ExistingRequest(
                (), (), (), (("Aktiva:Broker:Clearing",),), (), ()
            ),
            id="joined-clearing-account",
        ),
        pytest.param(lambda: screen(sign="out"), id="unknown-sign"),  # type: ignore[arg-type]
        pytest.param(lambda: search(cents=0), id="zero-amount"),
        pytest.param(lambda: search(cents=2**63), id="above-a-line"),
        pytest.param(lambda: search(cents=-(2**63) - 1), id="below-a-line"),
    ],
)
def test_a_request_is_checked(build: Callable[[], object]) -> None:
    with pytest.raises(contracts.ContractError):
        build()


def test_a_line_of_zero_cannot_claim_an_entry_that_cancels_out(tmp_path: Path) -> None:
    # Unevidenced (AGENTS.md): it moves the account and back. No search can be made
    # for it, so no zero line can take it.
    body = entry(
        "back and forth",
        "Aktiva:Girokonto       -100.00 EUR",
        "Aktiva:Girokonto        100.00 EUR",
        "Ausgaben:Lebensmittel     1.00 EUR",
        "Eigenkapital:Anfang      -1.00 EUR",
    )
    main = ledger(tmp_path, body)
    with pytest.raises(contracts.ContractError, match="zero"):
        ask(main, searches=(search(cents=0),))
    [result] = ask(main, settlements=(settlement(GIRO),)).settlement
    [found] = result.entries
    assert [(m.account, m.amount_cents) for m in found.net if m.account == GIRO] == [(GIRO, 0)]


def test_a_movement_no_line_can_have_is_carried_and_round_trips(tmp_path: Path) -> None:
    # Whole cents, but past any statement line's range, and far past the 4300 digits
    # Python writes an int with: no cents, the exact number as text.
    # The parser reads no literal this long, but it computes one: 10**4400.
    factor = "1" + "0" * 100
    product = " * ".join([factor] * 44)
    body = entry(
        "huge", f"Aktiva:Girokonto  -{product} EUR", f"Eigenkapital:Anfang  {product} EUR"
    )
    body += spend("beyond", "-92233720368547758.09 EUR")
    main = ledger(tmp_path, body)
    existing = ask(main, settlements=(settlement(GIRO),))
    moved = {
        n.number: n.amount_cents
        for found in existing.settlement[0].entries
        for n in found.net
        if n.account == GIRO
    }
    assert moved == {
        "-1.000000000000000000000000000E+4400": None,
        "-92233720368547758.09": None,
    }
    assert contracts.existing_from_json(contracts.existing_to_json(existing)) == existing


def test_the_largest_line_amount_is_a_candidate(tmp_path: Path) -> None:
    main = ledger(tmp_path, spend("edge", "-92233720368547758.08 EUR"))
    existing = ask(main, searches=(search(cents=-(2**63)),))
    assert narrations(existing.candidates[0].entries) == ["edge"]
    assert contracts.existing_from_json(contracts.existing_to_json(existing)) == existing


def test_a_ledger_with_a_load_error_builds_no_contract(tmp_path: Path) -> None:
    main = ledger(tmp_path, entry("unbalanced", "Aktiva:Girokonto  -1.00 EUR"))
    reading = reader.read(main, ())
    assert reading.errors
    assert [f.path for f in reading.files] == [main]
    assert reading.root_names.assets == "Aktiva"
    request = contracts.ExistingRequest((search(),), (), (), (), (), ())
    with pytest.raises(reader.LedgerLoadError):
        reading.existing(request)


def test_the_request_is_answered_from_the_load_already_made(tmp_path: Path) -> None:
    main = ledger(tmp_path, spend("loaded"))
    reading = reader.read(main, ())
    ledger(tmp_path, spend("saved since"))
    request = contracts.ExistingRequest((search(),), (), (), (), (), ())
    [result] = reading.existing(request).candidates
    assert narrations(result.entries) == ["loaded"]
    assert "_entries" not in repr(reading)
    assert dataclasses.replace(reading, _entries=None) == reading
