import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import time
import random

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) Gecko/20100101 Firefox/124.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
]

def get_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-IN,en-GB;q=0.9,en-US;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Referer": "https://www.amazon.in/",
    }

def create_session():
    session = requests.Session()
    print("🔗 Creating session with Amazon homepage...")
    try:
        session.get("https://www.amazon.in", headers=get_headers(), timeout=15)
        print(" Session created with cookies")
        time.sleep(random.uniform(2, 4))
    except Exception as e:
        print(f"Warning: {e}")
    return session

def fetch_page(session, url, max_retries=3):
    for attempt in range(1, max_retries + 1):
        try:
            response = session.get(url, headers=get_headers(), timeout=20)
            if response.status_code == 200:
                if "Enter the characters you see below" in response.text:
                    print(f"  CAPTCHA on attempt {attempt}")
                    time.sleep(random.uniform(5, 10))
                    continue
                return response
            elif response.status_code == 503:
                wait = random.uniform(5, 10) * attempt
                print(f"   503 error - attempt {attempt}/{max_retries}, waiting {wait:.0f}s...")
                time.sleep(wait)
            else:
                print(f"   HTTP {response.status_code}")
                time.sleep(3)
        except Exception as e:
            print(f"   Error: {e}")
            time.sleep(5)
    return None

def parse_products(html_content, page_number):
    soup = BeautifulSoup(html_content, "lxml")
    cards = soup.find_all("div", {"data-component-type": "s-search-result"})
    print(f"    Found {len(cards)} products on page {page_number}")
    products = []
    for card in cards:
        title_tag   = card.find("h2")
        price_tag   = card.find("span", class_="a-price-whole")
        rating_tag  = card.find("span", class_="a-icon-alt")
        img_tag     = card.find("img", class_="s-image")
        link_tag    = card.find("a", class_="a-link-normal s-no-outline")
        if not link_tag and card.find("h2"):
            link_tag = card.find("h2").find("a")
        sponsored = card.find(
            lambda t: t.name in ["span","div"] and t.string and "Sponsored" in t.string
        )
        products.append({
            "Title":      title_tag.get_text(strip=True) if title_tag else "N/A",
            "Image URL":  img_tag["src"] if img_tag else "N/A",
            "Rating":     rating_tag.get_text(strip=True) if rating_tag else "N/A",
            "Price":      "₹" + price_tag.get_text(strip=True).replace(",","") if price_tag else "N/A",
            "Type (Ad/Organic)": "Ad" if sponsored else "Organic",
        })
    return products

def scrape_amazon_laptops(total_pages=3):
    print("="*55)
    print("  Amazon India - Laptop Scraper")
    print("="*55)
    session = create_session()
    all_products = []
    for page in range(1, total_pages + 1):
        url = f"https://www.amazon.in/s?k=laptops&page={page}"
        print(f"\n📄 Scraping page {page}/{total_pages}...")
        response = fetch_page(session, url)
        if response is None:
            print(f"  Failed page {page}, skipping.")
            continue
        products = parse_products(response.content, page)
        all_products.extend(products)
        if page < total_pages:
            delay = random.uniform(4, 8)
            print(f"   ⏳ Waiting {delay:.1f}s...")
            time.sleep(delay)
    return pd.DataFrame(all_products)

#  RUN SCRAPER
df = scrape_amazon_laptops(total_pages=3)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"amazon_laptops_{timestamp}.csv"

df.to_csv(filename, index=False, encoding="utf-8-sig")

print(f"\nTotal Products Scraped : {len(df)}")
print(f"CSV Saved Successfully : {filename}")