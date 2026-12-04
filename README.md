# SEC EDGAR 10-K/10-Q/8-K Filings Scraper

Fetches recent SEC EDGAR filings for any US public company CIK using the official `data.sec.gov/submissions/` JSON API.

## Input

- `cik`: 10-digit SEC Central Index Key (for example `0000320193` for Apple Inc.).
- `forms`: Comma-separated SEC form types (`10-K,10-Q,8-K`).
- `maxResults`: Maximum number of filings to return (1 to 200).
