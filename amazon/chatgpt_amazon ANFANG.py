import asyncio
from crawl4ai import AsyncWebCrawler, CacheMode, CrawlerRunConfig, BrowserConfig
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy
from base64 import b64decode
from bs4 import BeautifulSoup
from lxml import html
from urllib.parse import urljoin

##
##   1. SET BASE URL PARAMETERS FOR AMAZON SEARCH
##

#https://www.amazon.de/s?k=nvme+ssd+16tb&__mk_de_DE=%C3%85M%C3%85%C5%BD%C3%95%C3%91&crid=HALLODU&sprefix=nvme+ssd+16tb%2Caps%2C184&ref=nb_sb_noss_1
#https://www.amazon.de/s?k=nvme+ssd+16tb
# &xpid=tH2R4aqebtmVq
# &__mk_de_DE=%C3%85M%C3%85%C5%BD%C3%95%C3%91
# &crid=HALLODU
# &qid=1767864234
# &sprefix=nvme+ssd+16tb%2Caps%2C184
# &page=2   =>  optische Anzeige für den Navigator
# &ref=sr_pg_2  => tatsächliche referierte Seite 

baseUrl = "https://www.amazon.de"

#/s?k=nvme+ssd+16tb&__mk_de_DE=%C3%85M%C3%85%C5%BD%C3%95%C3%91&crid=HALLODU&sprefix=nvme+ssd+16tb%2Caps%2C184&ref=nb_sb_noss_1"

searchPrefix        ="s?k="
searchTerm          = "nvme ssd 16tb"
amzn_lang           = "__mk_de_DE=%C3%85M%C3%85%C5%BD%C3%95%C3%91"
crid                = "HALLODU"

currentPage        = 1
currentPagination   = "page="+str(currentPage)+"&ref=sr_pg_"+str(currentPage)

#myurl = baseUrl + "/" + searchPrefix + searchTerm.replace(" ", "+") + "&" + amzn_lang + "&crid=" + crid + "&" + currentPagination
#simplified version:
myurl = baseUrl + "/" + searchPrefix + searchTerm.replace(" ", "+") 




print("Crawle URL: " + myurl)
with open ("chatgpt_amazon.json", "w") as file:
        file.write("")


###########################################
##   2. SET PARAMETERS FOR CRAWLING
##############################################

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


def buildNextPageUrl(base_Url: str, html_content) -> str | None:
    soup = BeautifulSoup(html_content, "lxml")    
    next_link = soup.select_one('a.s-pagination-next' )
    if next_link:
        print ( urljoin(base_Url, next_link['href']))
    return None

async def crawl_amazon():
    extraction_strategy = JsonCssExtractionStrategy(schema)
    '''
    # JavaScript to execute on the page (e.g., click a 'Load More' button)
    # Note: Selector needs to match the target website
    js_to_run = """
        (async () => {
            //const isThereMorePages = document.querySelector('button#load-more');
            //const isThereMorePages = document.querySelector('.s-pagination-button');
            const next = document.querySelector('.s-pagination-next');
            const nextUrl = next ? new URL(next.getAttribute('href'), location.origin).href : null;

            if (nextUrl) {
                console.log('Navigating to next page: ' + nextUrl);
                window.location.href = nextUrl;
                // Wait a bit for content to potentially load after click
                await new Promise(resolve => setTimeout(resolve, 2000));
                console.log('Waited after click.');
            } else {
                console.log('Load more button not found.');
            }
        })();
    """
    '''

    config = CrawlerRunConfig(
        extraction_strategy=extraction_strategy,
        cache_mode=CacheMode.BYPASS,
        wait_for="div.s-result-item",
        page_timeout=60000,
        screenshot=True, 
        #js_code=[js_to_run],
        remove_overlay_elements=True
    )

    # Ensure JS is enabled in BrowserConfig (it is by default)
    browser_conf = BrowserConfig(headless=True, java_script_enabled=True)


    async with AsyncWebCrawler(
        config=browser_conf,
        #headless=True,
        verbose=True
    ) as crawler:
        result = await crawler.arun(
            #url="https://www.amazon.com/s?k=nvme+ssd+16TB",
            url=myurl,
            config=config
        )

        if not result.success:
            raise RuntimeError(result.error_message)

        with open ("chatgpt_amazon_rawResult" + str(currentPage) +".html", "w") as file:
                file.write(str(result.html  ))

        '''
        if result.screenshot:
            with open ("chatgpt_amazon_SCREENSHOT" + str(currentPage) +".png", "wb") as file:
                    file.write(b64decode(result.screenshot))
        else:
            print("No screenshot captured.")    
        
        '''

        next_url = buildNextPageUrl(baseUrl, result.html)        
        print("Next page URL: ", next_url)


        return result.extracted_content
    
results = asyncio.run(crawl_amazon())

print ("############################################")
#print(results)

############################################
##  3. SAVE RESULTS TO A FILE
############################################

with open ("chatgpt_amazon.json", "a") as file:
        #file.write("{ \"Page" + str(currentPage) + "\"" +  ": ")
        file.write(results)

'''
############################################
##   4. SET NET URL FOR NEXT PAGE
#############################################

currentPage    += 1
currentPagination   = "page="+str(currentPage)+"&ref=sr_pg_"+str(currentPage)

myurl           = baseUrl + "/" + searchPrefix + searchTerm.replace(" ", "+") + "&" + amzn_lang + "&crid=" + crid + "&" + currentPagination

print("Crawle URL: " + myurl)

#############################################
##   5.RERUN THE CRAWLER
##############################################


results = asyncio.run(crawl_amazon())
print(results)

############################################
##  3. SAVE RESULTS TO A FILE
############################################

with open ("chatgpt_amazon.json", "a") as file:
        file.write(",")
        file.write("\"Page" + str(currentPage) + "\"" +  ": ")
        file.write(results)
        file.write("}")
'''