#!/usr/bin/env python3
"""
Book Scraper for Take-Home Assignment

Scrapes book data from https://books.toscrape.com/
and outputs the results in JSON format.
"""

import requests
from bs4 import BeautifulSoup
import json
import re
import time
from typing import Dict, List, Any
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BookScraper:
    def __init__(self, base_url: str = "https://books.toscrape.com/"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def get_page(self, url: str) -> BeautifulSoup:
        """Fetch and parse a webpage."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            raise
    
    def extract_total_book_count(self) -> int:
        """Extract total number of books from homepage."""
        logger.info("Extracting total book count from homepage...")
        soup = self.get_page(self.base_url)
        
        # Look for the total book count in various locations
        try:
            # Method 1: Look for element with book count
            count_element = soup.find('strong', string=re.compile(r'\d+'))
            if count_element:
                count_text = count_element.get_text()
                count = int(re.search(r'\d+', count_text).group())
                logger.info(f"Found total book count: {count}")
                return count
        except:
            pass
        
        # Method 2: Calculate from pagination
        try:
            pagination = soup.find('ul', class_='pager')
            if pagination:
                page_info = pagination.get_text()
                numbers = re.findall(r'\d+', page_info)
                if len(numbers) >= 2:
                    total_pages = int(numbers[-1])
                    books_per_page = 20
                    count = total_pages * books_per_page
                    logger.info(f"Calculated total book count from pagination: {count}")
                    return count
        except:
            pass
        
        # Method 3: Count book links on homepage
        try:
            book_links = soup.find_all('a', href=re.compile(r'/catalogue/'))
            count = len(book_links)
            logger.info(f"Counted book links on homepage: {count}")
            return count
        except:
            pass
        
        logger.warning("Could not determine total book count")
        return 0
    
    def extract_all_categories(self) -> List[str]:
        """Extract all book categories from sidebar navigation."""
        logger.info("Extracting all book categories...")
        soup = self.get_page(self.base_url)
        
        categories = []
        try:
            # Find the sidebar with categories
            sidebar = soup.find('div', class_='side_categories')
            if sidebar:
                category_links = sidebar.find_all('a')
                for link in category_links:
                    category_name = link.get_text().strip()
                    if category_name and category_name != 'Books':
                        categories.append(category_name)
            
            logger.info(f"Found {len(categories)} categories")
            return categories
        except Exception as e:
            logger.error(f"Error extracting categories: {e}")
            return []
    
    def convert_rating_to_stars(self, rating_text: str) -> int:
        """Convert rating text to integer stars."""
        rating_map = {
            'One': 1,
            'Two': 2,
            'Three': 3,
            'Four': 4,
            'Five': 5
        }
        
        # Extract rating from class name or text
        if 'star-rating' in rating_text:
            # Extract from class like "star-rating Three"
            match = re.search(r'star-rating\s+(\w+)', rating_text)
            if match:
                rating_word = match.group(1)
                return rating_map.get(rating_word, 0)
        
        # Direct text matching
        for word, stars in rating_map.items():
            if word.lower() in rating_text.lower():
                return stars
        
        return 0
    
    def extract_historical_fiction_books(self) -> List[Dict[str, Any]]:
        """Extract all books from Historical Fiction category."""
        logger.info("Extracting Historical Fiction books...")
        
        # Find the Historical Fiction category URL
        soup = self.get_page(self.base_url)
        historical_fiction_url = None
        
        try:
            sidebar = soup.find('div', class_='side_categories')
            if sidebar:
                category_links = sidebar.find_all('a')
                for link in category_links:
                    if 'historical-fiction' in link.get('href', '').lower():
                        historical_fiction_url = self.base_url + link.get('href')
                        break
        except Exception as e:
            logger.error(f"Error finding Historical Fiction category: {e}")
            return []
        
        if not historical_fiction_url:
            logger.error("Could not find Historical Fiction category URL")
            return []
        
        books = []
        current_url = historical_fiction_url
        page_num = 1
        
        while current_url:
            logger.info(f"Scraping page {page_num}: {current_url}")
            soup = self.get_page(current_url)
            
            try:
                book_containers = soup.find_all('article', class_='product_pod')
                
                for container in book_containers:
                    book_data = self.extract_book_data(container)
                    if book_data:
                        books.append(book_data)
                
                # Check for next page
                next_link = soup.find('li', class_='next')
                if next_link and next_link.find('a'):
                    next_url = next_link.find('a').get('href')
                    if next_url:
                        # Handle relative URLs
                        if next_url.startswith('catalogue/'):
                            current_url = self.base_url + next_url
                        elif next_url.startswith('../'):
                            current_url = self.base_url + next_url.replace('../', '')
                        else:
                            current_url = self.base_url + 'catalogue/' + next_url
                        page_num += 1
                        time.sleep(1)
                    else:
                        current_url = None
                else:
                    current_url = None
                    
            except Exception as e:
                logger.error(f"Error processing page {page_num}: {e}")
                break
        
        logger.info(f"Extracted {len(books)} Historical Fiction books")
        return books
    
    def extract_book_data(self, container) -> Dict[str, Any]:
        """Extract data for a single book from its container."""
        try:
            # Extract title
            title_element = container.find('h3').find('a')
            title = title_element.get('title', '').strip()
            
            # Extract price
            price_element = container.find('p', class_='price_color')
            price_text = price_element.get_text().strip()
            price_gbp = float(re.search(r'[\d.]+', price_text).group())
            
            # Extract rating
            rating_element = container.find('p', class_='star-rating')
            rating_classes = ' '.join(rating_element.get('class', []))
            rating_stars = self.convert_rating_to_stars(rating_classes)
            
            return {
                'title': title,
                'price_gbp': price_gbp,
                'rating_stars': rating_stars
            }
        except Exception as e:
            logger.error(f"Error extracting book data: {e}")
            return None
    
    def scrape_all_data(self) -> Dict[str, Any]:
        """Main method to scrape all required data."""
        logger.info("Starting data extraction...")
        
        try:
            total_books = self.extract_total_book_count()
            categories = self.extract_all_categories()
            historical_fiction_books = self.extract_historical_fiction_books()
            
            result = {
                "metadata": {
                    "source_url": self.base_url,
                    "total_books_scraped_from_homepage": total_books
                },
                "all_book_categories": categories,
                "historical_fiction_books": historical_fiction_books
            }
            
            logger.info("Data extraction completed")
            return result
            
        except Exception as e:
            logger.error(f"Error during data extraction: {e}")
            raise

def main():
    """Main function to run the scraper."""
    scraper = BookScraper()
    
    try:
        data = scraper.scrape_all_data()
        
        output_file = 'books_data.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Data saved to {output_file}")
        
        print(f"\n=== SCRAPING SUMMARY ===")
        print(f"Total books found: {data['metadata']['total_books_scraped_from_homepage']}")
        print(f"Categories found: {len(data['all_book_categories'])}")
        print(f"Historical Fiction books: {len(data['historical_fiction_books'])}")
        print(f"Output file: {output_file}")
        
    except Exception as e:
        logger.error(f"Script failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
