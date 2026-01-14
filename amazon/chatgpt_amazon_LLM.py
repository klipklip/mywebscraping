import asyncio
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy

from openai import OpenAI
import json


f = open("../.secrets", "r")
mysecrets = f.read().splitlines()[0]
f.close()
print("MySecrets: " + mysecrets)

client = OpenAI(api_key=mysecrets)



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

prompt = f"""
You are given Amazon search results as JSON.

Tasks:
- Keep only NVMe SSDs with 16TB capacity
- Extract product name, price, rating
- Rank by best price-to-rating ratio

Data:
{json.dumps(results, indent=2)}
"""

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": prompt}],
    temperature=0
)

print(response.choices[0].message.content)
