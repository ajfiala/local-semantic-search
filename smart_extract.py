#!/usr/bin/env python3
import json
import re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Optional

from bs4 import BeautifulSoup, Comment


def extract_narrative_from_filing(filepath: str) -> Optional[str]:
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    doc_pattern = r'<TYPE>10-K\n<SEQUENCE>1.*?<TEXT>(.*?)</TEXT>'
    match = re.search(doc_pattern, content, re.DOTALL)

    if not match:
        return None

    html_content = match.group(1)
    soup = BeautifulSoup(html_content, 'html.parser')

    for element in soup.find_all(string=lambda text: isinstance(text, Comment)):
        element.extract()

    for tag in soup(['script', 'style', 'meta', 'link', 'head']):
        tag.decompose()

    for tag in soup.find_all(True):
        if tag.name and ':' in tag.name:
            tag.decompose()
            continue

        if tag.attrs:
            attrs_to_check = list(tag.attrs.keys())
            for attr in attrs_to_check:
                if ':' in attr or attr.startswith('data-') or 'xbrl' in attr.lower():
                    del tag.attrs[attr]

    narrative_sections = []

    section_headers = [
        r'ITEM\s+1[\.:]\s+BUSINESS',
        r'ITEM\s+1A[\.:]\s+RISK\s+FACTORS',
        r'ITEM\s+7[\.:]\s+MANAGEMENT.*?S\s+DISCUSSION',
        r'ITEM\s+8[\.:]\s+FINANCIAL\s+STATEMENTS',
    ]

    text_content = soup.get_text()

    for header_pattern in section_headers:
        matches = list(re.finditer(header_pattern, text_content, re.IGNORECASE))
        for match in matches:
            start = match.start()
            end = min(len(text_content), start + 50000)
            section = text_content[start:end]

            lines = section.split('\n')
            clean_lines = []
            for line in lines:
                line = line.strip()

                if len(line) < 20:
                    continue

                if re.search(r'[a-z]+:[A-Z]', line):
                    continue

                if line.count(':') > 5:
                    continue

                if re.search(r'\d{4}-\d{2}-\d{2}', line) and len(line) < 50:
                    continue

                letter_count = sum(1 for c in line if c.isalpha())
                if letter_count < 15:
                    continue

                clean_lines.append(line)

            if clean_lines:
                narrative_sections.append('\n'.join(clean_lines[:200]))

    if narrative_sections:
        return '\n\n---\n\n'.join(narrative_sections)

    paragraphs = []
    for p in soup.find_all(['p', 'div']):
        text = p.get_text(strip=True)

        if len(text) < 100:
            continue

        if ':' in text and text.count(':') / len(text) > 0.02:
            continue

        if re.search(r'[a-z]+:[A-Z]', text):
            continue

        letter_count = sum(1 for c in text if c.isalpha())
        if letter_count / len(text) < 0.5:
            continue

        paragraphs.append(text)

    if paragraphs:
        return '\n\n'.join(paragraphs[:100])

    return None


def process_filing(filepath: Path) -> Optional[Dict]:
    try:
        parts = filepath.parts
        ticker_idx = parts.index('sec-edgar-filings') + 1
        ticker = parts[ticker_idx]

        accession = parts[-2]

        narrative = extract_narrative_from_filing(str(filepath))

        if not narrative or len(narrative) < 1000:
            print(f"Skipped {ticker} - insufficient narrative content")
            return None

        print(f"Extracted {ticker} - {len(narrative):,} chars")

        return {
            'ticker': ticker,
            'accession_number': accession,
            'filing_type': '10-K',
            'text': narrative,
            'char_count': len(narrative)
        }
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return None


def main():
    filings_dir = Path("sec_filings/sec-edgar-filings")

    if not filings_dir.exists():
        print("Error: sec-edgar-filings directory not found!")
        print("Please run fetch_10k.py first to download filings")
        return

    filing_files = list(filings_dir.glob("*/10-K/*/full-submission.txt"))

    if not filing_files:
        print("No filing files found!")
        return

    print(f"Found {len(filing_files)} filing files to process")
    print("Extracting narrative content with concurrency...")

    results = []

    with ThreadPoolExecutor(max_workers=16) as executor:
        futures = {executor.submit(process_filing, fp): fp for fp in filing_files}

        for i, future in enumerate(as_completed(futures), 1):
            result = future.result()
            if result:
                results.append(result)
            print(f"[{i}/{len(filing_files)}] Processed")

    output_file = Path("sec_filings/sec_filings_narrative.json")

    print(f"\nSuccessfully extracted {len(results)} filings")
    print(f"Writing to {output_file}...")

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    print(f"Done! Output written to {output_file}")
    print(f"Total size: {output_file.stat().st_size / (1024*1024):.2f} MB")

    if results:
        print("\nSample from first entry:")
        print(f"Ticker: {results[0]['ticker']}")
        sample = results[0]['text'][:500]
        print(sample)


if __name__ == "__main__":
    main()
