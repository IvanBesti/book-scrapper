#!/usr/bin/env python3
"""
Test script for the book scraper.
Runs basic tests to verify the scraper functionality.
"""

import json
import os
from book_scraper import BookScraper

def test_scraper():
    """Run basic tests on the scraper."""
    print("=== Testing Book Scraper ===\n")
    
    scraper = BookScraper()
    
    # Test 1: Extract total book count
    print("Test 1: Extracting total book count...")
    try:
        total_books = scraper.extract_total_book_count()
        print(f"Total books found: {total_books}")
        assert total_books > 0, "Total book count should be greater than 0"
    except Exception as e:
        print(f"Error extracting total book count: {e}")
        return False
    
    # Test 2: Extract categories
    print("\nTest 2: Extracting categories...")
    try:
        categories = scraper.extract_all_categories()
        print(f"Categories found: {len(categories)}")
        print(f"First 5 categories: {categories[:5]}")
        assert len(categories) > 0, "Should find at least one category"
        assert "Historical Fiction" in categories, "Historical Fiction should be in categories"
    except Exception as e:
        print(f"Error extracting categories: {e}")
        return False
    
    # Test 3: Extract Historical Fiction books (first page only)
    print("\nTest 3: Extracting Historical Fiction books...")
    try:
        soup = scraper.get_page(scraper.base_url)
        sidebar = soup.find('div', class_='side_categories')
        historical_fiction_url = None
        
        if sidebar:
            category_links = sidebar.find_all('a')
            for link in category_links:
                if 'historical-fiction' in link.get('href', '').lower():
                    historical_fiction_url = scraper.base_url + link.get('href')
                    break
        
        if historical_fiction_url:
            soup = scraper.get_page(historical_fiction_url)
            book_containers = soup.find_all('article', class_='product_pod')
            books = []
            
            for container in book_containers[:3]:
                book_data = scraper.extract_book_data(container)
                if book_data:
                    books.append(book_data)
            
            print(f"Historical Fiction books found: {len(books)}")
            if books:
                print(f"Sample book: {books[0]}")
                assert 'title' in books[0], "Book should have title"
                assert 'price_gbp' in books[0], "Book should have price_gbp"
                assert 'rating_stars' in books[0], "Book should have rating_stars"
                assert isinstance(books[0]['price_gbp'], float), "Price should be float"
                assert isinstance(books[0]['rating_stars'], int), "Rating should be int"
        else:
            print("Could not find Historical Fiction category URL")
            return False
            
    except Exception as e:
        print(f"Error extracting Historical Fiction books: {e}")
        return False
    
    print("\nAll tests passed!")
    return True

def test_full_scraper():
    """Test the full scraper with a small sample."""
    print("\n=== Testing Full Scraper (Sample) ===\n")
    
    try:
        scraper = BookScraper()
        data = scraper.scrape_all_data()
        
        assert 'metadata' in data, "Output should have metadata"
        assert 'all_book_categories' in data, "Output should have categories"
        assert 'historical_fiction_books' in data, "Output should have historical fiction books"
        
        print("Full scraper test passed!")
        print(f"Total books: {data['metadata']['total_books_scraped_from_homepage']}")
        print(f"Categories: {len(data['all_book_categories'])}")
        print(f"Historical Fiction books: {len(data['historical_fiction_books'])}")
        
        return True
        
    except Exception as e:
        print(f"Full scraper test failed: {e}")
        return False

if __name__ == "__main__":
    basic_test_passed = test_scraper()
    
    if basic_test_passed:
        full_test_passed = test_full_scraper()
        
        if full_test_passed:
            print("\nAll tests completed successfully!")
            print("The scraper is ready to use. Run 'python book_scraper.py' to generate the full dataset.")
        else:
            print("\nBasic tests passed but full scraper test failed.")
    else:
        print("\nBasic tests failed. Please check the scraper implementation.")
