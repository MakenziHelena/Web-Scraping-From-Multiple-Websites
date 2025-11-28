from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import csv
import time
from urllib.parse import urljoin
import os

# Configure Chrome options
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

# Initialize WebDriver
driver = webdriver.Chrome(options=chrome_options)
driver.maximize_window()

# Base URLs
BASE_URL = "https://f45training.com/f45-studios/"
CSV_FILE = "f45_studios.csv"
TEMP_FILE = "temp.csv"
existing_data = []
existing_studios = []

with open(CSV_FILE, mode='r', newline='', encoding='utf-8-sig') as infile:
    reader = csv.DictReader(infile)
    for row in reader:
        existing_data.append({
            "Studio Name": row["Studio Name"],
            "Full Address": row["Full Address"],
            "Email Address": row["Email Address"],
            "Source URL": row["Source URL"]
        })
        existing_studios.append(row['Source URL'])

# Create CSV and write headers
with open(TEMP_FILE, 'w', newline='', encoding='utf-8-sig') as file:
    writer = csv.writer(file)
    writer.writerow(['Studio Name', 'Full Address', 'Email Address', 'Source URL', "Country"])

# Get all countries
driver.get(BASE_URL)
WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.CLASS_NAME, "group-studio"))
)

soup = BeautifulSoup(driver.page_source, 'html.parser')
country_links = soup.select('section.group-studio a')

for country_link in country_links:
    try:
        country_url = urljoin(BASE_URL, country_link['href'])
        country = country_link.text.strip()
        if not country in ["Ireland", "Netherlands", "Poland", "Romania", "Namibia", "South Africa", "Egypt"]:
            continue
        driver.get(country_url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "group-studio"))
        )

        soup = BeautifulSoup(driver.page_source, 'html.parser')
        region_links = [urljoin(BASE_URL, a['href']) for a in soup.select('section.group-studio a')]

        # Process each region
        for region_url in region_links:
            try:
                if region_url in existing_studios:
                    idx = existing_studios.index(region_url)
                    row = existing_data[idx]
                    # Save to CSV
                    with open(TEMP_FILE, 'a', newline='', encoding='utf-8-sig') as file:
                        writer = csv.writer(file)
                        writer.writerow([row["Studio Name"], row["Full Address"], row["Email Address"], region_url, country])
                    continue

                driver.get(region_url)
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "contact-info"))
                )
                
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                studio_name = soup.find('h2', class_='hero__title h1').text.strip()
                contact_info = soup.find('div', class_='contact-info')
                email_item = contact_info.find('div', class_='email')
                email = email_item.text.strip() if email_item else "N/A"
                address_item = contact_info.find('div', class_='address')
                address = address_item.text.strip() if address_item else "N/A"

                # Save to CSV
                with open(TEMP_FILE, 'a', newline='', encoding='utf-8-sig') as file:
                    writer = csv.writer(file)
                    writer.writerow([studio_name, address, email, region_url, country])
                
                time.sleep(2)
                
            except Exception as e:
                print(f"Error processing region {region_url}: {str(e)}")
                continue

    except Exception as e:
        print(f"Error processing region {country_url}: {str(e)}")
        continue

# Clean up
driver.quit()
os.replace(TEMP_FILE, CSV_FILE)
print("Scraping completed successfully!")
print(f"All data saved to {CSV_FILE}")