
"""
build_vc_database.py

Build a larger VC database by reading public VC websites and directory pages.

Important:
    This is a local command-line job.
    Do not hide a 30-minute scraper inside the app UI.

Why:
    - the app should load quickly
    - scraping can fail, timeout, or get rate-limited
    - scraping should produce logs
    - generated data should be reviewed before use

Basic command:
    python scripts/build_vc_database.py --minutes 30 --max-firms 150

Fast test command:
    python scripts/build_vc_database.py --minutes 2 --max-firms 10

Output:
    data/vc_profiles_generated.csv
    data/scrape_log.csv

The app automatically uses vc_profiles_generated.csv if it exists.
Otherwise it uses the demo database.
"""

from __future__ import annotations

import argparse
import csv
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Set
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.vc_profile_extractor import extract_vc_profile_row


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

SEED_FILE = DATA_DIR / "vc_seed_urls.csv"
OUTPUT_FILE = DATA_DIR / "vc_profiles_generated.csv"
LOG_FILE = DATA_DIR / "scrape_log.csv"

USER_AGENT = "VentureMatchResearchBot/0.1 (+local MVP; respectful public-page reader)"

# Pages that often contain investor criteria.
PRIORITY_PATHS = [
    "",
    "/about",
    "/portfolio",
    "/companies",
    "/team",
    "/people",
    "/investment",
    "/investments",
    "/thesis",
    "/focus",
    "/approach",
    "/faq",
    "/apply",
]


@dataclass
class FirmSeed:
    source_type: str
    region: str
    firm_name: str
    website: str


def clean_url(url: str) -> str:
    url = url.strip()
    if not url:
        return ""
    if not url.startswith("http"):
        url = "https://" + url
    return url.rstrip("/")


def fetch_url(url: str, timeout: int = 20) -> str:
    """
    Fetch a public web page.

    This simple version uses requests.
    If a site is JavaScript-heavy, use Firecrawl or Playwright later.
    """
    response = requests.get(
        url,
        timeout=timeout,
        headers={"User-Agent": USER_AGENT},
    )
    response.raise_for_status()
    return response.text


def html_to_text(html: str) -> str:
    """
    Convert HTML to clean text.
    """
    soup = BeautifulSoup(html, "lxml")

    for tag in soup(["script", "style", "nav", "footer", "noscript"]):
        tag.decompose()

    return " ".join(soup.get_text(" ").split())


def discover_directory_firms(seed: FirmSeed) -> List[FirmSeed]:
    """
    Try to discover firm names and links from a directory page.

    This is intentionally conservative:
    - It only reads the directory page.
    - It extracts links that look like VC/fund/investor profile links.
    - It keeps the original directory region as a hint.
    """
    discovered = []

    try:
        html = fetch_url(seed.website)
        soup = BeautifulSoup(html, "lxml")
    except Exception:
        return discovered

    seen = set()

    for a in soup.find_all("a"):
        label = " ".join(a.get_text(" ").split())
        href = a.get("href") or ""

        if not label or len(label) < 2 or len(label) > 80:
            continue

        # Skip obvious navigation labels.
        lower = label.lower()
        if lower in {"home", "about", "contact", "privacy", "terms", "login", "newsletter"}:
            continue

        abs_url = urljoin(seed.website, href)

        # Keep profile-like links and external VC links.
        if any(word in abs_url.lower() for word in ["vc", "venture", "capital", "investor", "fund", "portfolio"]):
            key = (label, abs_url)
            if key not in seen:
                seen.add(key)
                discovered.append(FirmSeed("firm", seed.region, label, clean_url(abs_url)))

    return discovered[:80]


def load_seed_firms() -> List[FirmSeed]:
    seeds = []

    with SEED_FILE.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            seeds.append(
                FirmSeed(
                    source_type=row["source_type"],
                    region=row["region"],
                    firm_name=row["firm_name"],
                    website=clean_url(row["website"]),
                )
            )

    return seeds


def scrape_firm(seed: FirmSeed, page_delay: float = 1.0, max_pages: int = 6) -> tuple[str, List[str], List[str]]:
    """
    Scrape multiple likely useful pages from a VC website.

    Returns:
        combined_text
        successful_urls
        errors
    """
    base_url = clean_url(seed.website)
    parsed = urlparse(base_url)
    root = f"{parsed.scheme}://{parsed.netloc}"

    texts = []
    successful = []
    errors = []

    for path in PRIORITY_PATHS[:max_pages]:
        url = root + path

        try:
            html = fetch_url(url)
            text = html_to_text(html)

            if len(text) > 200:
                texts.append(f"\n\nSOURCE_URL: {url}\n{text}")
                successful.append(url)

        except Exception as exc:
            errors.append(f"{url}: {type(exc).__name__}")

        time.sleep(page_delay)

    return "\n".join(texts), successful, errors


def write_csv(rows: List[Dict], path: Path):
    if not rows:
        return

    fieldnames = list(rows[0].keys())

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=float, default=30, help="Maximum runtime in minutes.")
    parser.add_argument("--max-firms", type=int, default=150, help="Maximum number of firms to process.")
    parser.add_argument("--page-delay", type=float, default=1.0, help="Delay between page requests.")
    parser.add_argument("--max-pages-per-firm", type=int, default=6, help="Pages to try per firm.")
    parser.add_argument("--include-directories", action="store_true", help="Try to expand firms from directory pages first.")
    args = parser.parse_args()

    start_time = time.time()
    end_time = start_time + args.minutes * 60

    seeds = load_seed_firms()

    firm_seeds = [seed for seed in seeds if seed.source_type == "firm"]
    directory_seeds = [seed for seed in seeds if seed.source_type == "directory"]

    if args.include_directories:
        for directory in directory_seeds:
            if time.time() > end_time:
                break
            discovered = discover_directory_firms(directory)
            firm_seeds.extend(discovered)

    # Deduplicate by firm name + domain.
    deduped = []
    seen = set()

    for seed in firm_seeds:
        domain = urlparse(seed.website).netloc.lower().replace("www.", "")
        key = (seed.firm_name.lower(), domain)
        if key not in seen and domain:
            seen.add(key)
            deduped.append(seed)

    firm_seeds = deduped[:args.max_firms]

    profile_rows = []
    log_rows = []

    for seed in tqdm(firm_seeds, desc="Scraping VC firms"):
        if time.time() > end_time:
            break

        combined_text, successful_urls, errors = scrape_firm(
            seed,
            page_delay=args.page_delay,
            max_pages=args.max_pages_per_firm,
        )

        if combined_text:
            row = extract_vc_profile_row(
                firm_name=seed.firm_name,
                website=seed.website,
                seed_region=seed.region,
                scraped_text=combined_text,
            )
            profile_rows.append(row)

        log_rows.append({
            "firm_name": seed.firm_name,
            "website": seed.website,
            "successful_urls": "|".join(successful_urls),
            "errors": "|".join(errors[:12]),
            "text_chars": len(combined_text),
        })

        # Save partial results every firm so a half-hour run is not wasted.
        if profile_rows:
            write_csv(profile_rows, OUTPUT_FILE)
        if log_rows:
            write_csv(log_rows, LOG_FILE)

    print(f"\nSaved {len(profile_rows)} VC profiles to {OUTPUT_FILE}")
    print(f"Saved scrape log to {LOG_FILE}")


if __name__ == "__main__":
    main()
