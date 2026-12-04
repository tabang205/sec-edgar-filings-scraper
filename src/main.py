#!/usr/bin/env python3
"""SEC EDGAR 10-K/10-Q/8-K Filings Scraper (Apify Actor + standalone CLI)."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import urllib.request
from typing import Any


def normalize_cik(cik: str) -> str:
    digits = "".join(ch for ch in str(cik) if ch.isdigit())
    return digits.zfill(10)


def parse_submissions_json(payload: dict[str, Any], forms: set[str], max_results: int = 20) -> list[dict[str, Any]]:
    cik = normalize_cik(str(payload.get("cik") or ""))
    company_name = str(payload.get("name") or "")
    tickers = payload.get("tickers") or []
    recent = (payload.get("filings") or {}).get("recent") or {}

    form_list = recent.get("form") or []
    acc_list = recent.get("accessionNumber") or []
    date_list = recent.get("filingDate") or []
    doc_list = recent.get("primaryDocument") or []

    rows: list[dict[str, Any]] = []
    cik_int = str(int(cik)) if cik else "0"
    for form, acc, fdate, doc in zip(form_list, acc_list, date_list, doc_list):
        if forms and form not in forms:
            continue
        acc_clean = str(acc).replace("-", "")
        doc_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_clean}/{doc}"
        rows.append(
            {
                "cik": cik,
                "company_name": company_name,
                "tickers": tickers,
                "form": form,
                "filing_date": fdate,
                "accession_number": acc,
                "primary_document": doc,
                "document_url": doc_url,
            }
        )
        if len(rows) >= max_results:
            break
    return rows


def fetch_sec_filings(cik: str = "0000320193", forms_csv: str = "10-K,10-Q,8-K", max_results: int = 20) -> list[dict[str, Any]]:
    norm_cik = normalize_cik(cik)
    url = f"https://data.sec.gov/submissions/CIK{norm_cik}.json"
    # WHY: SEC EDGAR requires a descriptive User-Agent with contact email
    req = urllib.request.Request(url, headers={"User-Agent": "tofu-labs tofu.labs.dev@gmail.com"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    forms = {f.strip().upper() for f in forms_csv.split(",") if f.strip()}
    return parse_submissions_json(payload, forms=forms, max_results=max_results)


async def run_apify_actor() -> None:
    from apify import Actor

    async with Actor:
        actor_input = await Actor.get_input() or {}
        cik = str(actor_input.get("cik") or "0000320193")
        forms_csv = str(actor_input.get("forms") or "10-K,10-Q,8-K")
        max_results = int(actor_input.get("maxResults") or 20)
        filings = fetch_sec_filings(cik=cik, forms_csv=forms_csv, max_results=max_results)
        if filings:
            await Actor.push_data(filings)
            await Actor.charge(event_name="filing-fetched", count=len(filings))
        Actor.log.info(f"Fetched {len(filings)} SEC filings for CIK={cik}")


def main() -> None:
    if len(sys.argv) > 1:
        parser = argparse.ArgumentParser(description="SEC EDGAR Filings Scraper")
        parser.add_argument("--cik", default="0000320193")
        parser.add_argument("--forms", default="10-K,10-Q,8-K")
        parser.add_argument("--max-results", type=int, default=5)
        args = parser.parse_args()
        print(json.dumps(fetch_sec_filings(cik=args.cik, forms_csv=args.forms, max_results=args.max_results), indent=2))
        return
    asyncio.run(run_apify_actor())


if __name__ == "__main__":
    main()
