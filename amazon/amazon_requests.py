import requests
import bs4
########################################################
#  Tut uns Leid!
#Während wir Ihre Eingabe ausführen wollten, ist ein technischer Fehler aufgetreten. Wir arbeiten bereits daran und werden sobald wie möglich wieder für Sie da sein. Bitte schauen Sie später wieder vorbei.
#Für diese Unannehmlichkeit bitten wir Sie vielmals um Entschuldigung und danken für Ihr Verständnis.
#Ihr Team von Amazon.de 
#########################################################



# PART 1: request and soupify 
#base_url = 'https://xkcd.com'
#url = 'https://xkcd.com/1'

url = 'https://www.amazon.de/s?k=nvme+ssd+16TB&__mk_de_DE=%C3%85M%C3%85%C5%BD%C3%95%C3%91&crid=3I2OWTBZI0AAL&qid=1767940379&sprefix=nvme+ssd+16tb%2Caps%2C121&ref=sr_pg_1'


# get URL content
response = requests.get(url)

#parse URL content
soup = bs4.BeautifulSoup(response.content, 'html.parser')

#PART 2: extract dataimage data
#image_elem = soup.select('#comic img ')[0]
#print (image_elem)
#image_src = image_elem.get('src')
#image_url = 'https:' + image_src
#image_name = image_src.split('/')[-1]

#PART 3: download image
#response = requests.get(image_url)

with open ("amazon_req_response.html", "w") as file:
    file.write(str(response.content))

with open ("amazon_req_soup.html", "w") as file:
    file.write(str(soup))


#PART 4: find the next URL (next button)
#next_btn = soup.select(".comicNav a[rel='next']")[0]
#next_href = next_btn.get('href')
#url = base_url + next_href

print(url)