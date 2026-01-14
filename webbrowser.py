import requests
import bs4

# PART 1: request and soupify 
base_url = 'https://xkcd.com'
url = 'https://xkcd.com/1'




while '#' not in url:

    # get URL content
    response = requests.get(url)

    #parse URL content
    soup = bs4.BeautifulSoup(response.content, 'html.parser')

    #PART 2: extract dataimage data
    image_elem = soup.select('#comic img ')[0]
    print (image_elem)
    image_src = image_elem.get('src')
    image_url = 'https:' + image_src
    image_name = image_src.split('/')[-1]

    #PART 3: download image
    response = requests.get(image_url)

    with open (image_name, "wb") as file:
        file.write(response.content)

    #PART 4: find the next URL (next button)
    next_btn = soup.select(".comicNav a[rel='next']")[0]
    next_href = next_btn.get('href')
    url = base_url + next_href

    print(url)