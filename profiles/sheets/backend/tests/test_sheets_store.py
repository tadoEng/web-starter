"""Sheets store tests — fake worksheet, no network, no real spreadsheet.

These exist because the batch write path used to skip the validation the single write path
performed: {"Owmer": "Tu"} raised on append() and vanished silently on append_many(). For a
store humans read directly, silent field loss is the worst possible failure.
"""

from __future__ import annotations

from typing import Any

import pytest

from app.store.sheets import InvalidSheetSchema, Table


class FakeWorksheet:
    def __init__(self, values: list[list[str]]) -> None:
        self.values = [row[:] for row in values]
        self.updates: list[tuple[str, list[list[str]]]] = []

    def get_all_values(self) -> list[list[str]]:
        return [row[:] for row in self.values]

    def row_values(self, n: int) -> list[str]:
        return self.values[n - 1][:] if len(self.values) >= n else []

    def append_row(self, row: list[str], **_: Any) -> None:
        self.values.append(row)

    def append_rows(self, rows: list[list[str]], **_: Any) -> None:
        self.values.extend(rows)

    def update(self, rng: str, rows: list[list[str]], **_: Any) -> None:
        self.updates.append((rng, rows))
        idx = int(rng[1:]) - 1
        self.values[idx] = rows[0]


@pytest.fixture
def table(monkeypatch: pytest.MonkeyPatch) -> tuple[Table, FakeWorksheet]:
    ws = FakeWorksheet(
        [
            ["Id", "Name", "Status"],
            ["p-001", "Apollo", "active"],
            ["p-002", "Minimal", "draft"],
        ]
    )
    t = Table("sheet-id", "Projects")
    monkeypatch.setattr(Table, "_ws", lambda self: ws)
    return t, ws


def test_rows_are_header_keyed(table):
    t, _ = table
    assert t.rows()[0] == {"Id": "p-001", "Name": "Apollo", "Status": "active"}


def test_blank_spacer_rows_are_skipped(table):
    t, ws = table
    ws.values.append(["", "", ""])
    assert len(t.rows()) == 2


def test_short_rows_are_padded(table):
    t, ws = table
    ws.values.append(["p-003", "Trailing blanks omitted"])
    assert t.rows()[-1]["Status"] == ""


def test_append_rejects_unknown_column(table):
    t, _ = table
    with pytest.raises(ValueError, match="Owmer"):
        t.append({"Id": "p-9", "Owmer": "Tu"})


def test_append_many_rejects_unknown_column(table):
    """The regression this file exists for: batch must validate exactly like single."""
    t, ws = table
    before = len(ws.values)
    with pytest.raises(ValueError, match="Owmer"):
        t.append_many([{"Id": "p-9", "Name": "ok"}, {"Id": "p-10", "Owmer": "Tu"}])
    assert len(ws.values) == before, "partial write on validation failure"


def test_append_orders_by_current_header_not_dict_order(table):
    t, ws = table
    t.append({"Status": "blocked", "Id": "p-9", "Name": "Zed"})
    assert ws.values[-1] == ["p-9", "Zed", "blocked"]


def test_duplicate_headers_fail_fast(monkeypatch):
    ws = FakeWorksheet([["Id", "Status", "Status"], ["p-1", "a", "b"]])
    t = Table("s", "T")
    monkeypatch.setattr(Table, "_ws", lambda self: ws)
    with pytest.raises(InvalidSheetSchema, match="duplicate"):
        t.rows()


def test_empty_header_fails_fast(monkeypatch):
    ws = FakeWorksheet([["", "  "], ["a", "b"]])
    t = Table("s", "T")
    monkeypatch.setattr(Table, "_ws", lambda self: ws)
    with pytest.raises(InvalidSheetSchema, match="empty"):
        t.rows()


def test_update_by_key_writes_the_matching_row(table):
    t, ws = table
    assert t.update_by_key("Id", "p-002", {"Status": "archived"}) is True
    assert ws.values[2] == ["p-002", "Minimal", "archived"]


def test_update_by_key_returns_false_when_absent(table):
    t, _ = table
    assert t.update_by_key("Id", "nope", {"Status": "x"}) is False


def test_update_by_key_rejects_unknown_column(table):
    t, _ = table
    with pytest.raises(ValueError, match="Statuz"):
        t.update_by_key("Id", "p-001", {"Statuz": "x"})
