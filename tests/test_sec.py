#!/usr/bin/env python3
"""Unit tests for SEC EDGAR Filings Scraper."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.main import normalize_cik, parse_submissions_json


def test_parse_submissions_json_filters_forms() -> None:
    sample = {
        "cik": "320193",
        "name": "Apple Inc.",
        "tickers": ["AAPL"],
        "filings": {
            "recent": {
                "form": ["10-K", "4", "10-Q"],
                "accessionNumber": ["0000320193-26-000010", "0000320193-26-000009", "0000320193-26-000008"],
                "filingDate": ["2026-11-01", "2026-10-15", "2026-08-01"],
                "primaryDocument": ["aapl-10k.htm", "form4.xml", "aapl-10q.htm"],
            }
        },
    }
    assert normalize_cik("320193") == "0000320193"
    rows = parse_submissions_json(sample, forms={"10-K", "10-Q"}, max_results=10)
    assert len(rows) == 2
    assert rows[0]["form"] == "10-K"
    assert rows[0]["document_url"] == "https://www.sec.gov/Archives/edgar/data/320193/000032019326000010/aapl-10k.htm"
