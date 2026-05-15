
"""
scrape_reader_starter.py

A tiny starter script for reading public web pages through a reader service.

Important:
    This is only for public pages that allow crawling.
    Do not scrape paid databases or login-gated data.

Usage:
    python scripts/scrape_reader_starter.py https://example.com
"""

import sys
import requests


def read_with_jina(url: str) -> str:
    """
    Read a public URL as markdown-ish text using Jina Reader.

    This is useful because many web pages have messy HTML.
    Reader tools make the page easier for an LLM to process.
    """
    reader_url = "https://r.jina.ai/http://" + url.replace("https://", "").replace("http://", "")
    response = requests.get(reader_url, timeout=30)
    response.raise_for_status()
    return response.text


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/scrape_reader_starter.py https://example.com")
        raise SystemExit(1)

    url = sys.argv[1]
    print(read_with_jina(url)[:4000])
