import cloudscraper
from bs4 import BeautifulSoup
import csv
import time
from urllib.parse import urljoin, urlparse
import random
from itertools import cycle

# Base URL
BASE_URL = "https://www.enfsolar.com/directory/installer/United%20States?page="
START_PAGE = 24
END_PAGE = 25
CSV_FILE = "ENF_US_Installer_Domains.csv"
scraper = cloudscraper.create_scraper()
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:112.0) Gecko/20100101 Firefox/112.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36 Edge/115.0.0.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36 Edge/114.0.0.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; WOW64; rv:88.0) Gecko/20100101 Firefox/88.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/112.0.0.0 Safari/537.36 Edge/112.0.0.0",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 15_4_1 like Mac OS X) AppleWebKit/537.36 (KHTML, like Gecko) Version/15.4 Mobile/15E148 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/105.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 11; SM-G986B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/102.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; WOW64; rv:89.0) Gecko/20100101 Firefox/89.0",
    "Mozilla/5.0 (Linux; Android 10; Pixel 4 XL) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_13_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/103.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 9; Samsung Galaxy S9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_4_1 like Mac OS X) AppleWebKit/537.36 (KHTML, like Gecko) Version/14.4 Mobile/15E148 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/104.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_4) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/102.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 8.0.0; Moto Z2 Play) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_13_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 9; Pixel 3) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 10; Samsung Galaxy A51) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_4_2 like Mac OS X) AppleWebKit/537.36 (KHTML, like Gecko) Version/14.4 Mobile/15E148 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; WOW64; rv:86.0) Gecko/20100101 Firefox/86.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/103.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Linux; Android 9; Huawei P30) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/86.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 13_6 like Mac OS X) AppleWebKit/537.36 (KHTML, like Gecko) Version/13.6 Mobile/15E148 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/97.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.0.0 Safari/537.36"
]

PROXIES = cycle([
    "http://e85db5af20e546ff:RNW78Fm5@res.proxy-seller.com:10000",
    "http://878d3ce0f10023e8:RNW78Fm5@res.proxy-seller.com:10000",
    "http://9648fa1458ca5c52:RNW78Fm5@res.proxy-seller.com:10000",
    "http://b6178e1c981c5875:RNW78Fm5@res.proxy-seller.com:10000",
    "http://afa14765efb0f92c:RNW78Fm5@res.proxy-seller.com:10000",
    "http://4175831ef8894abb:RNW78Fm5@res.proxy-seller.com:10000",
    "http://073cda27fa52225e:RNW78Fm5@res.proxy-seller.com:10000",
    "http://aa5fd1528227bf06:RNW78Fm5@res.proxy-seller.com:10000",
    "http://c92f63db80614378:lcDHtjQ6@res.proxy-seller.com:10000",
    "http://4a87cbfd61044ce8:Y9Qzj7MN@res.proxy-seller.com:10000",
    "http://96284661accf14ab:FW8uYOtI@res.proxy-seller.com:10000",
    "http://625541bfa0874625:B3KmOtRM@res.proxy-seller.com:10000",
    "http://db05af8b9b684eb2:l4R9kgvr@res.proxy-seller.com:10000",
])

def get_company_names(csv_file):
    company_names = []
    with open(csv_file, mode='r', encoding='utf-8-sig') as file:
        reader = csv.reader(file)
        next(reader)  # Skip header row if exists
        for row in reader:
            if row:  # Check if row is not empty
                company_names.append(row[0])  # First column
    return company_names

def is_not_partially_contained(search_str, company_names):
    """Check if search_str is NOT a substring in any company name"""
    search_lower = search_str
    return not search_lower in company_names

companie_names = get_company_names(CSV_FILE)

def get_domain(url):
    # Parse the URL
    parsed_url = urlparse(url)
    # Get the domain name (netloc)
    domain = parsed_url.netloc
    # Remove 'www.' if it exists
    domain = domain.replace('www.', '')
    return domain

# Navigate through all pages
for page in range(START_PAGE, END_PAGE+1):  # Pages 1 to 84
    print(f"Processing page {page}/84")
    url = BASE_URL + str(page)
    response = scraper.get(url)
    response.raise_for_status()
    
    # Parse page content
    soup = BeautifulSoup(response.text, 'html.parser')
    company_cards = soup.find_all('tr', class_='mkjs-el')
    
    # Process each company card
    for card in company_cards:
        try:
            # Extract profile URL
            link = card.find('a', class_='mkjs-a')
            if link and not link.get_text(strip=True) in companie_names:
                profile_relative = link['href']
                profile_url = urljoin(BASE_URL, profile_relative)
                
                # Visit company profile to get website URL
                domain = ""
                if profile_url:
                    scraper = cloudscraper.create_scraper(
                        browser={
                            'custom': random.choice(USER_AGENTS),
                            'platform': random.choice(['windows', 'macos', 'linux']),
                            'desktop': True
                        }
                    )
                    proxy = next(PROXIES)
                    profile_response = scraper.get(
                        profile_url,
                        proxies={'http': proxy, 'https': proxy},
                        timeout=30
                    )
                    profile_response.raise_for_status()
                    profile_soup = BeautifulSoup(profile_response.text, 'html.parser')
                    name_tag = profile_soup.find(id="mkjs-company-profile")
                    company_name = name_tag.get_text(strip=True) if name_tag else "N/A"
                    if not company_name in companie_names:
                        website_button = profile_soup.find('a', class_='mkjs-a')
                        if website_button and website_button.has_attr('href'):
                            website_url = website_button['href']
                            domain = get_domain(website_url)
                
                        # Save to CSV
                        with open(CSV_FILE, 'a', newline='', encoding='utf-8-sig') as file:
                            writer = csv.writer(file)
                            writer.writerow([company_name, domain, page])
                    
                    # Navigate back to results page
                    # driver.back()
                    time.sleep(random.choice([2.5, 2.8, 3]))
                
        except Exception as e:
            print(f"Error processing company: {str(e)}")
            continue

    time.sleep(random.choice([2, 2.3, 2.5]))

    # Track progress
    print(f"Completed page {page}. {len(company_cards)} companies processed")

# Clean up
print("Scraping completed successfully!")
print(f"Data saved to {CSV_FILE}")