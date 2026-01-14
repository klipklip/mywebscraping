import asyncio
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy

schema = {
    "name": "amazon_search_results",
    "baseSelector": "div.s-result-item",
    "fields": [
        {
            "name": "title",
            "selector": "h2 span",
            "type": "text"
        },
        {
            "name": "price",
            "selector": "span.a-price span.a-offscreen",
            "type": "text"
        },
        {
            "name": "rating",
            "selector": "span.a-icon-alt",
            "type": "text"
        },
        {
            "name": "url",
            "selector": "h2 a",
            "type": "attribute",
            "attribute": "href"
        }
    ]
}


async def crawl_amazon():
    extraction_strategy = JsonCssExtractionStrategy(schema)

    config = CrawlerRunConfig(
        extraction_strategy=extraction_strategy,
        wait_for="div.s-result-item",
        page_timeout=60000,
        remove_overlay_elements=True
    )

    async with AsyncWebCrawler(
        headless=True,
        verbose=True
    ) as crawler:
        result = await crawler.arun(
            url="https://www.amazon.com/s?k=nvme+ssd+16TB",
            config=config
        )

        if not result.success:
            raise RuntimeError(result.error_message)

        return result.extracted_content
    
results = asyncio.run(crawl_amazon())

print (results)


for item in results[:5]:
    print(item)

