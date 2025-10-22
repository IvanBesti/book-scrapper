"""
Configuration file for the book scraper.
"""

# Scraping settings
BASE_URL = "https://books.toscrape.com/"
OUTPUT_FILE = "books_data.json"
REQUEST_DELAY = 1  # seconds between requests
REQUEST_TIMEOUT = 10  # seconds

# User agent for requests
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

# Logging settings
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

# Target category for detailed scraping
TARGET_CATEGORY = "Historical Fiction"
