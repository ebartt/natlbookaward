from urllib.request import urlopen
from bs4 import BeautifulSoup
from time import sleep
from random import randint
import csv

from extract_data import get_year_data

#define years to loop through
years = list(range(1980, 2026))

#def column names
fieldnames=['year', 'category', 'title', 'author', 'gender', 'publisher', 'blurb', 'finalist', 'winner']

#create csv file we are writing to
#comment this out if you are appending to an existing csv
with open('natl_book_award.csv', 'w') as file:
    writer = csv.writer(file)
    writer.writerow(fieldnames)

try:
    with open('natl_book_award.csv', mode='a', newline='') as file: #append to existing csv
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        for year in years:
            yeardata = get_year_data(year) #run the scraper for the year url
            writer.writerows(yeardata) #write list of dicts into the csv, batched rows
            print(f"{year} finished!") #tracking progress
            sleep(randint(1,3)) #sleep to avoid overwhelming server

except FileNotFoundError:
    print("File not found. Ensure 'natl_book_award.csv' exists.")
except Exception as e:
    print(f"An error occurred: {e}")