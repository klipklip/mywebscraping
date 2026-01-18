import asyncio
import json
from base64 import b64decode
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from crawl4ai import (
    AsyncWebCrawler,
    CacheMode,
    CrawlerRunConfig,
    BrowserConfig
)
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy


BASE_URL = "https://www.amazon.de"
SEARCH_TERM = "nvme ssd 16tb"


SCHEMA = {
    "name": "amazon_search_results",
    "baseSelector": "div.s-result-item",
    "fields": [
        {"name": "title", "selector": "h2 span", "type": "text"},
        {"name": "price", "selector": "span.a-price span.a-offscreen", "type": "text"},
        {"name": "rating", "selector": "span.a-icon-alt", "type": "text"},
        {
            "name": "url",
            "selector": "h2 a",
            "type": "attribute",
            "attribute": "href"
        },
    ],
}


def build_next_page_url(base_url: str, html_content: str) -> str | None:
    soup = BeautifulSoup(html_content, "lxml")
    # extended CSS selector to match Amazon's often changing pagination structure

    selectors = [
        "a.s-pagination-next",
        "a[aria-label='Weiter']",
        "a[aria-label='Next']"
    ]

    for sel in selectors:
        link = soup.select_one(sel)
        if link and link.get("href"):
            return urljoin(base_url, link["href"])
        
    # link = soup.select_one("a.s-pagination-next")
    #if link and link.get("href"):
    #    return urljoin(base_url, link["href"])

    return None


async def crawl_all_pages(start_url: str) -> dict:
    extraction_strategy = JsonCssExtractionStrategy(SCHEMA)

    run_config = CrawlerRunConfig(
        extraction_strategy=extraction_strategy,
        cache_mode=CacheMode.BYPASS,
        wait_for="div.s-result-item",
        page_timeout=60000,
        screenshot=True, 
        remove_overlay_elements=True,
    )

    browser_config = BrowserConfig(
        headless=True,
        java_script_enabled=True,
    )

    all_pages: dict[str, list] = {}
    current_page = 1
    url = start_url

    async with AsyncWebCrawler(
        config=browser_config,
        verbose=True
    ) as crawler:

        while url:
            print(f"Crawling page {current_page}: {url}")

            result = await crawler.arun(url=url, config=run_config)

            if not result.success:
                raise RuntimeError(result.error_message)

            # optional: Debug-Artefakte
            with open(f"raw_{current_page}.html", "w", encoding="utf-8") as f:
                f.write(result.html)

            if result.screenshot:
                with open(f"screenshot_{current_page}.png", "wb") as f:
                    f.write(b64decode(result.screenshot))

            parsed_results = json.loads(result.extracted_content)
            all_pages[f"Page{current_page}"] = parsed_results

            url = build_next_page_url(BASE_URL, result.html)
            current_page += 1

    return all_pages


def main():
    start_url = (
        f"{BASE_URL}/s?k={SEARCH_TERM.replace(' ', '+')}"
    )

    all_pages = asyncio.run(crawl_all_pages(start_url))

    with open("chatgpt_amazon.json", "w", encoding="utf-8") as f:
        json.dump(all_pages, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
