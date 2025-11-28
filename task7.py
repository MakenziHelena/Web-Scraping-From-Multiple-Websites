import csv
import time
import random
import os
import argparse
from urllib.parse import urljoin, quote
import requests
from bs4 import BeautifulSoup

def get_numeric_value(text):
    """Extract numeric value from text (prices, review counts)."""
    if not text:
        return 0
    try:
        return float("".join(c for c in text if c.isdigit() or c == "."))
    except ValueError:
        return 0

def scrape_amazon_products(search_query, api_token, start_page, end_page, min_price):
    """Scrape Amazon product listings using scrape.do API."""
    all_products = []
    base_url = f"https://www.amazon.com/s?k={quote(search_query)}&rh=p_36:{int(min_price * 100)}-"

    for page in range(start_page, end_page + 1):
        try:
            target_url = f"{base_url}&page={page}"
            api_url = f"https://api.scrape.do/?token={api_token}&url={quote(target_url)}"

            print(f"Scraping page {page}...")
            response = requests.get(api_url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            product_elements = soup.find_all(
                "div", {"class": "s-result-item", "data-component-type": "s-search-result"}
            )

            for product in product_elements:
                try:
                    name = product.select_one("h2 span").text.strip()
                    price_element = product.select_one("span.a-price span.a-offscreen")
                    price = price_element.text.strip() if price_element else "Price not available"
                    link = urljoin("https://www.amazon.com/", product.select_one(".a-link-normal")["href"])
                    reviews_element = product.select_one("span.a-size-base.s-underline-text")
                    reviews = get_numeric_value(reviews_element.text.strip()) if reviews_element else 0

                    if name:
                        all_products.append({
                            "name": name,
                            "price": price,
                            "link": link,
                            "reviews": reviews,
                            "videos": 0
                        })
                except Exception as e:
                    print(f"Error parsing product: {e}")
                    continue

            time.sleep(random.uniform(2, 4))
        except requests.exceptions.RequestException as e:
            print(f"Failed to scrape page {page}: {e}")
            continue

    return all_products

def scrape_product_videos(products, min_reviews, max_videos):
    """Scrape video count for each product using direct requests."""
    filtered_products = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.102 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    cookies = {"session": "131-1062572-6801905"}

    for product in products:
        if product["reviews"] < min_reviews:
            continue
            
        try:
            response = requests.get(
                product["link"],
                headers=headers,
                cookies=cookies,
                timeout=10,
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            videos = soup.select("#vse-vw-dp-vse-related-videos .a-carousel-viewport ol > li")
            product["videos"] = len(videos)

            if len(videos) <= max_videos:
                filtered_products.append(product)

            time.sleep(random.uniform(1, 3))
        except Exception as e:
            print(f"Failed to scrape videos for {product['name']}: {e}")
            continue

    return filtered_products

def save_to_csv(filename, products):
    """Save product data to a CSV file."""
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Product Title", "URL", "Price", "Total Reviews", "Video Count"])
        for product in products:
            writer.writerow([
                product["name"],
                product["link"],
                product["price"],
                product["reviews"],
                product["videos"],
            ])

def main():
    parser = argparse.ArgumentParser(description="Amazon Product Scraper using scrape.do API")
    parser.add_argument("--query", required=True, help="Search query (e.g., 'Bluetooth speakers')")
    parser.add_argument("--token", help="scrape.do API token (or set SCRAPE_DO_TOKEN environment variable)")
    parser.add_argument("--start", type=int, default=1, help="Start page number (default: 1)")
    parser.add_argument("--end", type=int, default=5, help="End page number (default: 5)")
    parser.add_argument("--min-price", type=float, default=50, help="Minimum price filter (default: 50)")
    parser.add_argument("--min-reviews", type=int, default=1000, help="Minimum reviews filter (default: 1000)")
    parser.add_argument("--max-videos", type=int, default=6, help="Maximum video count filter (default: 6)")
    args = parser.parse_args()

    # Get API token from args or environment variable
    api_token = args.token or os.getenv("SCRAPE_DO_TOKEN")
    if not api_token:
        raise ValueError("Please provide scrape.do API token via --token or SCRAPE_DO_TOKEN environment variable")

    print("Starting Amazon product scraper...")
    print(f"Search Query: {args.query}")
    print(f"Pages: {args.start} to {args.end}")
    print(f"Filters: Price ≥ ${args.min_price}, Reviews ≥ {args.min_reviews}, Videos ≤ {args.max_videos}")

    all_products = scrape_amazon_products(
        args.query, api_token, args.start, args.end, args.min_price
    )
    print(f"Found {len(all_products)} products.")

    filtered_products = scrape_product_videos(all_products, args.min_reviews, args.max_videos)
    print(f"Filtered down to {len(filtered_products)} products.")

    save_to_csv("all_products.csv", all_products)
    save_to_csv("filtered_products.csv", filtered_products)
    print("Saved results to all_products.csv and filtered_products.csv")

if __name__ == "__main__":
    main()