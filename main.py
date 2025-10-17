import csv
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, WebDriverException

# ---------- CONFIGURATION ----------
BASE_URL = "https://www.yello.ae/category/computer-software"
OUTPUT_FILE = "CS_companies.csv"
DELAY = 0.5  # seconds to wait between page loads
# -----------------------------------

def setup_driver():
    """Initialize Chrome WebDriver in headless mode."""
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)

def extract_companies(driver):
    """Extract company info from current page."""
    companies = []
    cards = driver.find_elements(By.CSS_SELECTOR, "div.company.with_img")
    for c in cards:
        try:
            name_el = c.find_element(By.CSS_SELECTOR, "div.company_header h3 a")
            address_el = c.find_element(By.CSS_SELECTOR, "div.company_header .address")
            try:
                phone_el = c.find_element(By.CSS_SELECTOR, "div.s i.fa-phone + span")
                phone = phone_el.text.strip()
            except NoSuchElementException:
                phone = None

            company = {
                "name": name_el.text.strip(),
                "address": address_el.text.strip().replace("Address:", ""),
                "url": name_el.get_attribute("href"),
                "phone": phone
            }
            companies.append(company)
        except NoSuchElementException:
            continue
    return companies

def main():
    driver = setup_driver()
    all_companies = []
    page = 1

    while True:
        url = f"{BASE_URL}/{page}" if page > 1 else BASE_URL
        print(f"[+] Scraping: {url}")
        try:
            driver.get(url)
            time.sleep(DELAY)
        except WebDriverException:
            print(f"[!] Could not load {url}. Stopping.")
            break

        # If page contains no results, stop
        companies = extract_companies(driver)
        if not companies:
            print(f"[!] No companies found on page {page}. Stopping.")
            break

        print(f"    → Found {len(companies)} companies.")
        all_companies.extend(companies)
        page += 1

    # Save to CSV
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "address", "url", "phone"])
        writer.writeheader()
        writer.writerows(all_companies)

    print(f"\n✅ Done! Saved {len(all_companies)} companies to '{OUTPUT_FILE}'")
    driver.quit()

if __name__ == "__main__":
    main()
