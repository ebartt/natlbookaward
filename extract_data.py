from datetime import datetime
from urllib.request import urlopen
from bs4 import BeautifulSoup
import requests
from time import sleep
from random import randint

#get individual book data by following the href, getting publisher, blurb, author gender
def get_indiv_book_data(book_url: str) -> tuple[str, str, str]:
    headers = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:66.0) Gecko/20100101 Firefox/66.0", "Accept-Encoding":"gzip, deflate", "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "DNT":"1","Connection":"close", "Upgrade-Insecure-Requests":"1"}
    r = requests.get(book_url, headers=headers)
    content = r.content
    soup = BeautifulSoup(content, features="lxml")

    caption = soup.find('figcaption')
    caption = caption.find('br') if caption else None
    publisher = caption.next_sibling if caption else None
    publisher = publisher.get_text(strip = True) if publisher else None


    #getting blurb
    descr = soup.find('div', attrs={'class': 'description'})
    if descr is not None:
        descr = descr.find_all('p')
        descr_text = [p.get_text(strip = False) for p in descr]
        blurb = " ".join(descr_text)
    else:
        blurb = None

    #get auth gender
    auth_bio = soup.find('div', attrs={'class': 'author'})
    auth_bio_text = auth_bio.find('p').get_text(strip = True) if auth_bio else None
    auth_bio_text = auth_bio_text.replace("More about this author >", "") if auth_bio_text else None
    #get gender of author based on bio
    gender = get_gender(auth_bio_text) if auth_bio_text else None

    return publisher, blurb, gender

#getting the gender of the author
def get_gender(auth_descr:str) -> str:
    count_masc = auth_descr.count('He ') + auth_descr.count(' his ') + auth_descr.count('him') + auth_descr.count(' he ')
    count_fem = auth_descr.count('She ') + auth_descr.count(' her ') + auth_descr.count('hers') + auth_descr.count(' she ')
    gender = None
    if count_masc > count_fem:
        gender = 'M'
    elif count_fem > count_masc:
        gender = 'F'
    else:
        gender = 'N'
    return gender

def get_year_data(year: int) -> list[dict]: #str, list of dicts to list of dicts

    headers = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:66.0) Gecko/20100101 Firefox/66.0", "Accept-Encoding":"gzip, deflate", "Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "DNT":"1","Connection":"close", "Upgrade-Insecure-Requests":"1"}
    r = requests.get('https://www.nationalbook.org/awards-prizes/national-book-awards-' + str(year), headers=headers)
    content = r.content
    soup = BeautifulSoup(content, features="lxml")

    #FIRST gathering category urls from the main page, then loop through each category page
    categories = []

    cattag= soup.find('nav')
    cattags = cattag.find_all('a')

    for a in cattags: 
        categories.append({
            'genre': a.get_text(strip = True),
            'url': a['href']
        })

    #init empty list to return with all book data
    titles = []

    #loop through category urls
    for cat in categories:
        #scraping one category page at a time
        r1 = requests.get(cat['url'], headers=headers)
        content1 = r1.content
        soup1 = BeautifulSoup(content1, features="lxml")

        category = cat['genre']

        #get winners, finalists, longlist lists
        winners = soup1.find('div', attrs={'class': 'finalists-wrapper'})
        winnertag = winners.find('div', attrs={'class': 'winner-book-item'}) if winners else None #one tag
        finalists = winners.find_all('figure', attrs = {'class': 'winner-list'}) if winners else None #list of tags
        longlist = soup1.find('div', attrs={'class': 'blue long-list'})
        longlist = longlist.find_all('figure') if longlist else None #list of tags

        #getting winner data
        if winnertag:
            winnerdata = winnertag.find('div', attrs = {'class': 'book-data'}) #find tag w data
            winnertitle = winnerdata.find('a').get_text(strip = True) #title
            winnerauthor = winnerdata.find('h2').get_text(strip = True) #author
            winnerhref = winnerdata.find('a')['href'] #href to follow
            try:
                winnerpublisher, winnerblurb, winnergender = get_indiv_book_data(winnerhref) #get publisher and blurb
            except:
                winnerpublisher, winnerblurb, winnergender = None, None, None

            #append to titles list
            titles.append({
                'year': year,
                'category': category,
                'title': winnertitle,
                'author': winnerauthor,
                'gender': winnergender,
                'publisher': winnerpublisher,
                'blurb': winnerblurb,
                'finalist': 0,
                'winner': 1,
            })

        else:
            winnertitle, winnerauthor, winnergender, winnerpublisher, winnerblurb = None, None, None, None, None

        for tag in finalists:
            title = tag.find('h1').get_text(strip = True) if tag.find('h1') else None
            href = tag.find('a')['href'] if tag.find('a') else None
            author = tag.find('h2').get_text(strip = True) if tag.find('h2') else None
            try:
                publisher, blurb, gender = get_indiv_book_data(href)
            except:
                publisher, blurb, gender = None, None, None
            titles.append({
                'year': year,
                'category': category,
                'title': title,
                'author': author,
                'gender': gender,
                'publisher': publisher,
                'blurb': blurb,
                'finalist': 1,
                'winner': 0
            })
        
        if longlist: #not all categories/years have longlist
            for tag in longlist:
                title = tag.find('figcaption').get_text(strip = True)
                href = tag.find('figcaption').find('a')['href']
                author = tag.find('p', attrs={'class': 'author'}).get_text(strip = True)
                try:
                     publisher, blurb, gender = get_indiv_book_data(href)
                except:
                    publisher, blurb, gender = None, None, None
                titles.append({
                    'year': year,
                    'category': category,
                    'title': title,
                    'author': author,
                    'gender': gender,
                    'publisher': publisher,
                    'blurb': blurb,
                    'finalist': 0,
                    'winner': 0,
                })

    sleep(randint(1,3)) #polite scraping!
        
    return titles