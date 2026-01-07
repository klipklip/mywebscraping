
print("Hallo");
import asyncio

from crawl4ai import AsyncWebCrawler

async def main():
    #create an instance of the AsyncWebCrawler
    async with AsyncWebCrawler() as crawler:
        #run the crawler with specified parameters
        result = await crawler.arun(url = "https://www.codingwithroby.com/")
        #output the result in markdown format
        print(result.markdown)

#run the main async function    
asyncio.run(main())
