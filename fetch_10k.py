#!/usr/bin/env python3
import json
import os
import re
from pathlib import Path
from typing import Any
from concurrent.futures import ThreadPoolExecutor, as_completed

from bs4 import BeautifulSoup
from sec_edgar_downloader import Downloader


def get_sp500_tickers() -> list[dict[str, str]]:
    import urllib.request

    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; local-semantic-search/0.1)"}
    )
    with urllib.request.urlopen(req) as response:
        html = response.read()

    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", {"class": "wikitable"})

    companies = []
    for row in table.find_all("tr")[1:]:
        cols = row.find_all("td")
        if len(cols) >= 2:
            ticker = cols[0].text.strip()
            company_name = cols[1].text.strip()
            companies.append({"ticker": ticker, "name": company_name})

    return companies[:100]


def extract_text_from_filing(file_path: Path) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    soup = BeautifulSoup(content, "html.parser")

    for script in soup(["script", "style"]):
        script.decompose()

    text = soup.get_text()
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = " ".join(chunk for chunk in chunks if chunk)

    return text


def extract_fiscal_year(file_path: Path) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    match = re.search(r"FISCAL YEAR END:\s*(\d{4})", content)
    if match:
        return match.group(1)

    match = re.search(r"<FISCAL_YEAR_END>(\d{4})", content)
    if match:
        return match.group(1)

    match = re.search(r"(\d{4})-\d{2}-\d{2}", file_path.name)
    if match:
        return match.group(1)

    return "Unknown"


def download_company_filing(company: dict[str, str], download_dir: Path, idx: int, total: int) -> dict | None:
    ticker = company["ticker"]
    company_name = company["name"]

    print(f"[{idx}/{total}] Downloading 10-K for {ticker} ({company_name})...")

    try:
        dl = Downloader("local-semantic-search", "andrewfiala4@gmail.com", download_dir)
        dl.get("10-K", ticker, limit=1)

        ticker_dir = download_dir / "sec-edgar-filings" / ticker / "10-K"

        if not ticker_dir.exists():
            print(f"  No 10-K found for {ticker}")
            return None

        filing_dirs = sorted(ticker_dir.iterdir(), reverse=True)
        if not filing_dirs:
            print(f"  No filings found for {ticker}")
            return None

        latest_filing = filing_dirs[0]
        filing_file = latest_filing / "full-submission.txt"

        if not filing_file.exists():
            print(f"  Filing file not found for {ticker}")
            return None

        text_content = extract_text_from_filing(filing_file)
        fiscal_year = extract_fiscal_year(filing_file)

        print(f"  Successfully processed {ticker} (fiscal year: {fiscal_year})")

        return {
            "ticker": ticker,
            "company_name": company_name,
            "filing_type": "10-K",
            "fiscal_year": fiscal_year,
            "raw_text": text_content
        }

    except Exception as e:
        print(f"  Error processing {ticker}: {e}")
        return None


def main() -> None:
    print("Fetching top 100 S&P 500 companies...")
    companies = get_sp500_tickers()
    print(f"Found {len(companies)} companies")

    download_dir = Path("sec_filings")
    download_dir.mkdir(exist_ok=True)

    results = []

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {
            executor.submit(download_company_filing, company, download_dir, idx, len(companies)): company
            for idx, company in enumerate(companies, 1)
        }

        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)

    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "company_10ks.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nCompleted! Saved {len(results)} 10-K filings to {output_file}")


if __name__ == "__main__":
    main()
