import asyncio

#from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, DefaultMarkdownGenerator
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.content_filter_strategy import PruningContentFilter
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator


async def main():
    # Step 1: Create a pruning filter
    prune_filter = PruningContentFilter(
        # Lower → more content retained, higher → more content pruned
        threshold=0.945,           
        # "fixed" or "dynamic"
        threshold_type="dynamic",  
        # Ignore nodes with <5 words
        min_word_threshold=5      
    )


    # Step 2: Insert it into a Markdown Generator
    md_generator = DefaultMarkdownGenerator(content_filter=prune_filter)


    # Step 3: Pass it to CrawlerRunConfig
    config = CrawlerRunConfig(
        markdown_generator=md_generator
    )

    async with AsyncWebCrawler() as crawler:
        results = await crawler.arun(
            "https://en.wikipedia.org/wiki/Python_(programming_language)", 
            config
        )

        raw_markdown_length = len(results[0].markdown)
        fit_markdown_length = len(results[0].markdown.fit_markdown)

        print(f"Rohes Markdown: {raw_markdown_length} Zeichen")
        print(f"Fit Markdown: {fit_markdown_length} Zeichen")
        print(f"Reduktion: {(raw_markdown_length - fit_markdown_length) / raw_markdown_length * 100:.2f}%")

        print ("Speichere Dateien...")

        with open ("rawfile.html", "w") as file:
            file.write(results[0].markdown)

        with open ("markdownfile.html", "w") as file:
            file.write(results[0].markdown.fit_markdown)

        with open ("html.html", "w") as file:
            file.write(results[0].markdown.fit_html)

asyncio.run(main())
