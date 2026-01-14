import asyncio
import bs4

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, LLMExtractionStrategy
from crawl4ai.content_filter_strategy import PruningContentFilter
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

f = open("../.secrets", "r")
mysecrets = f.read().splitlines()[0]
f.close()
print("MySecrets: " + mysecrets)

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

currentPage        = "1"
currentPagination   = "page="+currentPage+"&ref=sr_pg_"+currentPage


url = baseUrl + "/" + searchPrefix + searchTerm.replace(" ", "+") + "&" + amzn_lang + "&crid=" + crid + "&" + currentPagination


print("Crawle URL: " + url)



llm_strategy = LLMExtractionStrategy(
    llm_config={"model": "groq/llama3-70b-8192", "api_token": mysecrets},
    instructions="Extrahiere alle Nachrichten mit Titel, Quelle, URL und Anzahl der Kommentare",
    schema={
        "title": "string",
        "url": "string",
        "comments": "int"
    }
)


async def main():
    # Step 1: Create a pruning filter
    prune_filter = PruningContentFilter(
        # Lower → more content retained, higher → more content pruned
        threshold=0.6,           
        # "fixed" or "dynamic"
        threshold_type="dynamic",  
        # Ignore nodes with <5 words
        min_word_threshold=15
    )


    # Step 2: Insert it into a Markdown Generator
    md_generator = DefaultMarkdownGenerator(content_filter=prune_filter)


    # Step 3: Pass it to CrawlerRunConfig
    config = CrawlerRunConfig(
        markdown_generator=md_generator
    )


    async with AsyncWebCrawler() as crawler:
        results = await crawler.arun(
            url,
            #"https://en.wikipedia.org/wiki/Python_(programming_language)", 
            config
        )

        raw_markdown_length = len(results[0].markdown)
        fit_markdown_length = len(results[0].markdown.fit_markdown)

        print(f"Rohes Markdown: {raw_markdown_length} Zeichen")
        print(f"Fit Markdown: {fit_markdown_length} Zeichen")
        print(f"Reduktion: {(raw_markdown_length - fit_markdown_length) / raw_markdown_length * 100:.2f}%")

        soup = bs4.BeautifulSoup(results[0].markdown.fit_html, 'html.parser')
        myanchors = soup.find_all('a')
        with open ("soup.html", "w") as file:        
            for link in soup.find_all('a'):
                ## only get link when starting with a relative url without server part
                file.write(link.text +"\n")
                file.write(str(link.get('href') + "\n\n" ))


        #soup = bs4.BeautifulSoup(results[0].markdown, 'html.parser')
        #link_div = soup.select("div div div div div div div a")[0]
        #print ("Erster Artikel Link: " + link_div.get('href'))

        #artikel_div = soup.select("a h2")[0]
        #print ("Erster Artikel Link: " + artikel_div.text)

        print ("Speichere Dateien...")
    

        #with open ("soup.html", "w") as file:
            #file.write(str(myanchors))
            
        with open ("rawfile.html", "w") as file:
            file.write(results[0].markdown)

        with open ("markdownfile.html", "w") as file:
            file.write(results[0].markdown.fit_markdown)

        with open ("html.html", "w") as file:
            file.write(results[0].markdown.fit_html)

asyncio.run(main())


