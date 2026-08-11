"""Google Sheets access layer — the alternative to Postgres. See docs/PERSISTENCE.md.

Ships the two pieces that are genuinely fiddly and get reinvented badly:

  1. ONE authenticated client, with retry/backoff that treats 429 as expected rather than
     exceptional. Sheets quotas are per-minute; under three concurrent users a page that reads
     the sheet per component will exhaust them.
  2. A header-based column resolver, so code says `row["Status"]` and never column `G`.
     Someone will insert a column, and when they do nothing should break.

Only `app/services/` imports this. Routes and components must never know which store is in
use — if a page changes because you moved to Sheets, the seam leaked.

Install: `uv sync --extra sheets`
"""

from __future__ import annotations

import logging
import os
import random
import time
from functools import lru_cache
from typing import Any

import gspread
from google.oauth2.service_account import Credentials

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

_MAX_ATTEMPTS = 5
_RETRY_STATUS = {429, 500, 502, 503, 504}


class SheetUnavailable(Exception):
    """The sheet could not be reached. Infrastructure, not user error — map it to 503."""


class InvalidSheetSchema(Exception):
    """The header row is unusable. Fail fast rather than mis-read.

    Code addresses columns by name, so an empty or duplicated header silently changes what
    every read means — `dict(zip(header, row))` collapses duplicates onto one key. A human
    tidying the sheet must break loudly, not corrupt the data quietly.
    """


@lru_cache(maxsize=1)
def get_client() -> gspread.Client:
    """One authorised client per process.

    On Cloud Run prefer the attached service account (no key file). Locally,
    GOOGLE_APPLICATION_CREDENTIALS points at a key kept OUTSIDE the repo.

    The service account must be shared on the spreadsheet itself — Editor to write, Viewer to
    read. That grant is a production credential; record it in docs/DEPLOYMENT.md.
    """
    key_file = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if key_file:
        creds = Credentials.from_service_account_file(key_file, scopes=SCOPES)
    else:
        import google.auth

        creds, _ = google.auth.default(scopes=SCOPES)
    return gspread.authorize(creds)


def _with_retry(fn, *args: Any, **kwargs: Any) -> Any:
    """Retry with exponential backoff and jitter.

    Jitter is not decoration: without it, several Cloud Run instances that hit the same quota
    wall retry in lockstep and hit it again together.
    """
    delay = 0.5
    for attempt in range(1, _MAX_ATTEMPTS + 1):
        try:
            return fn(*args, **kwargs)
        except gspread.exceptions.APIError as exc:
            status = getattr(exc.response, "status_code", None)
            if status not in _RETRY_STATUS or attempt == _MAX_ATTEMPTS:
                if status == 429:
                    raise SheetUnavailable("Sheets quota exhausted") from None
                raise SheetUnavailable(f"Sheets API error {status}") from None
            # noqa S311: this is retry jitter, not a security primitive. Using secrets here
            # would be cargo-culting — the value only needs to be uncorrelated across
            # instances so they don't retry into the same quota wall in lockstep.
            sleep = delay * (2 ** (attempt - 1)) * (0.5 + random.random())  # noqa: S311
            logger.warning(
                "sheets_retry",
                extra={"attempt": attempt, "status": status, "sleep": round(sleep, 2)},
            )
            time.sleep(sleep)
    raise SheetUnavailable("exhausted retries")


class Table:
    """One worksheet, addressed by header name.

    Reads the whole tab once and filters in memory — at Sheets latency that is faster than
    several range queries, and it is why this profile is only appropriate for small data.
    """

    def __init__(self, spreadsheet_id: str, tab: str) -> None:
        self.spreadsheet_id = spreadsheet_id
        self.tab = tab

    @staticmethod
    def _check_header(header: list[str]) -> list[str]:
        cleaned = [h.strip() for h in header]
        named = [h for h in cleaned if h]
        if not named:
            raise InvalidSheetSchema("header row is empty")
        dupes = {h for h in named if named.count(h) > 1}
        if dupes:
            raise InvalidSheetSchema(f"duplicate column headers: {sorted(dupes)}")
        return cleaned

    @staticmethod
    def _encode(header: list[str], record: dict[str, Any]) -> list[str]:
        """One encoder for every write path.

        append() used to validate unknown columns while append_many() did not, so a typo like
        {"Owmer": ...} raised on the single path and vanished silently on the batch path —
        exactly backwards for a store humans read directly.
        """
        unknown = set(record) - set(header)
        if unknown:
            raise ValueError(f"columns not in sheet header: {sorted(unknown)}")
        return [str(record.get(col, "")) for col in header]

    def _ws(self) -> gspread.Worksheet:
        sh = _with_retry(get_client().open_by_key, self.spreadsheet_id)
        return _with_retry(sh.worksheet, self.tab)

    def rows(self) -> list[dict[str, str]]:
        """All rows as header-keyed dicts. Empty sheet or header-only returns []."""
        values: list[list[str]] = _with_retry(self._ws().get_all_values)
        if len(values) < 2:
            return []
        header = self._check_header(values[0])
        out: list[dict[str, str]] = []
        for raw in values[1:]:
            if not any(cell.strip() for cell in raw):
                continue  # blank spacer rows are normal in human-edited sheets
            padded = raw + [""] * (len(header) - len(raw))
            out.append(dict(zip(header, padded, strict=False)))
        return out

    def header(self) -> list[str]:
        return self._check_header(_with_retry(self._ws().row_values, 1))

    def append(self, record: dict[str, Any]) -> None:
        """Append one row, ordered by the CURRENT header — not by dict order."""
        header = self.header()
        row = self._encode(header, record)
        _with_retry(self._ws().append_row, row, value_input_option="USER_ENTERED")

    def append_many(self, records: list[dict[str, Any]]) -> None:
        """Batch. Looping append() instead is the fastest way to exhaust your write quota."""
        if not records:
            return
        header = self.header()
        rows = [self._encode(header, r) for r in records]  # same validation as append()
        _with_retry(self._ws().append_rows, rows, value_input_option="USER_ENTERED")

    def update_by_key(self, key_column: str, key: str, changes: dict[str, Any]) -> bool:
        """Update the first row whose key_column matches. Returns False if not found.

        LAST WRITE WINS. There is no locking and no transaction: if someone edits the same row
        in the sheet between this read and this write, their edit is gone. If that is
        unacceptable for the operation you are building, the product needs Postgres — that is
        a stop condition, not something to work around here.
        """
        ws = self._ws()
        values: list[list[str]] = _with_retry(ws.get_all_values)
        if len(values) < 2:
            return False
        header = self._check_header(values[0])
        if key_column not in header:
            raise ValueError(f"key column {key_column!r} not in header {header}")
        key_idx = header.index(key_column)

        for offset, raw in enumerate(values[1:], start=2):  # sheet rows are 1-based + header
            if key_idx < len(raw) and raw[key_idx] == key:
                padded = raw + [""] * (len(header) - len(raw))
                for col, val in changes.items():
                    if col not in header:
                        raise ValueError(f"column {col!r} not in sheet header")
                    padded[header.index(col)] = str(val)
                _with_retry(
                    ws.update,
                    f"A{offset}",
                    [padded],
                    value_input_option="USER_ENTERED",
                )
                return True
        return False
