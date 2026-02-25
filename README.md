# Quotes to Scrape — web scraping submission

**Candidate:** Olamide  
**Target site:** https://quotes.toscrape.com/  
**Stack:** Python 3, `requests`, `BeautifulSoup4`

---

## Overall approach

The scraper is a single Python script, `scraper.py`. It fetches raw HTML with `requests` and parses it with `BeautifulSoup`.

The script works in two phases:

1. It loops through every paginated quotes page, pulling the quote text, author name, and tags from each `div.quote` block.
2. For each new author it finds, it visits their `/author/<slug>` profile page and extracts the full name, date of birth, and place of birth.

Author profiles are cached in a dictionary keyed by URL. So if an author appears across multiple quotes, the script only fetches their profile once. It saves all 100 records to both `quotes.json` and `quotes.csv`.

---

## How pagination works

The site uses sequential page URLs like `/page/2/` and `/page/3/`. After parsing each page, the script looks for a `li.next > a` element and follows its `href` to build the next URL. When that element isn't there, the loop stops.

This means there's no hard-coded page count. If the site adds or removes pages, the script handles it without any changes. A 0.5-second delay runs between each request to avoid hammering the server.

---

## Challenge encountered

The main challenge was avoiding redundant author profile requests. Multiple quotes share the same author, so a straightforward implementation would fetch the same profile page several times.

The fix was a simple in-memory dictionary, `author_cache`, keyed on the author's profile URL. Before making a request, the script checks the cache first. This cut profile requests from 100 down to 50 and kept the crawl fast and polite.

---

## One improvement for more time

The script currently fetches pages one at a time. With `asyncio` and `aiohttp`, you could dispatch all 50 author-profile requests concurrently instead of sequentially. A semaphore would keep the request rate polite. This would cut total run time significantly.

---

## Output files

| File | Description |
|------|-------------|
| `quotes.json` | 100 records, structured with tags as arrays |
| `quotes.csv` | Same 100 records in flat tabular form; tags joined with ` \| ` |

---

## How to run

Clone the repo, install the two dependencies, and run the script:

```bash
git clone https://github.com/YOUR_USERNAME/quotes-web-scraper.git
cd quotes-web-scraper
pip install requests beautifulsoup4
python3 scraper.py
```

Both output files are written to the same directory as the script.

> `quotes.json` and `quotes.csv` are already included in the repo if you'd prefer to skip the run and review the data directly.
