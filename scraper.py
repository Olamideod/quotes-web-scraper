"""
Scrapes all quotes and author profiles from https://quotes.toscrape.com/
and saves everything to quotes.json and quotes.csv.
"""

import csv
import json
import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://quotes.toscrape.com"


def get_soup(url: str, retries: int = 3, delay: float = 1.0) -> BeautifulSoup:
    # Try the request a few times before giving up
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.text, "html.parser")
        except requests.RequestException as exc:
            print(f"  [!] Attempt {attempt}/{retries} failed for {url}: {exc}")
            if attempt < retries:
                time.sleep(delay * attempt)
    raise RuntimeError(f"Could not fetch {url} after {retries} attempts.")


def scrape_author(author_url: str) -> dict:
    # Pull the three fields we need from the author bio page
    soup = get_soup(author_url)
    return {
        "full_name": soup.select_one(".author-title").get_text(strip=True),
        "date_of_birth": soup.select_one(".author-born-date").get_text(strip=True),
        "place_of_birth": soup.select_one(".author-born-location").get_text(strip=True).removeprefix("in "),
    }


def scrape_all_quotes() -> list[dict]:
    quotes: list[dict] = []
    author_cache: dict[str, dict] = {}  # so we don't fetch the same author twice
    page_url = BASE_URL + "/"
    page_num = 1

    while page_url:
        print(f"Scraping page {page_num}: {page_url}")
        soup = get_soup(page_url)

        for quote_tag in soup.select("div.quote"):
            text = quote_tag.select_one("span.text").get_text(strip=True).strip("\u201c\u201d")
            author_name = quote_tag.select_one("small.author").get_text(strip=True)
            tags = [t.get_text(strip=True) for t in quote_tag.select("a.tag")]

            author_href = quote_tag.select_one("a[href^='/author/']")["href"]
            author_url = BASE_URL + author_href

            if author_url not in author_cache:
                print(f"  → Fetching author profile: {author_name}")
                author_cache[author_url] = scrape_author(author_url)
                time.sleep(0.5)

            profile = author_cache[author_url]

            quotes.append(
                {
                    "quote_text": text,
                    "author_name": author_name,
                    "tags": tags,
                    "author_full_name": profile["full_name"],
                    "author_date_of_birth": profile["date_of_birth"],
                    "author_place_of_birth": profile["place_of_birth"],
                }
            )

        # Move to the next page if there is one
        next_btn = soup.select_one("li.next > a")
        if next_btn:
            page_url = BASE_URL + next_btn["href"]
            page_num += 1
            time.sleep(0.5)
        else:
            page_url = None

    return quotes


def save_json(data: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    print(f"[✓] JSON saved → {path}")


def save_csv(data: list[dict], path: str) -> None:
    if not data:
        return
    fieldnames = [
        "quote_text",
        "author_name",
        "tags",
        "author_full_name",
        "author_date_of_birth",
        "author_place_of_birth",
    ]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            # join tags into a readable string for the flat CSV format
            writer.writerow({**row, "tags": " | ".join(row["tags"])})
    print(f"[✓] CSV saved → {path}")


if __name__ == "__main__":
    quotes = scrape_all_quotes()
    print(f"\nTotal quotes scraped: {len(quotes)}")
    save_json(quotes, "quotes.json")
    save_csv(quotes, "quotes.csv")
