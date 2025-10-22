#!/usr/bin/env python3
"""
Run script for the book scraper.
Provides an easy way to run the scraper with different options.
"""

import sys
import argparse
from book_scraper import BookScraper
import json

def main():
    parser = argparse.ArgumentParser(description='Book Scraper for Take-Home Assignment')
    parser.add_argument('--test', action='store_true', help='Run test mode (limited data)')
    parser.add_argument('--output', '-o', default='books_data.json', help='Output JSON file name')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        import logging
        logging.getLogger().setLevel(logging.DEBUG)
    
    scraper = BookScraper()
    
    try:
        if args.test:
            print("Running in test mode...")
            # Run basic tests
            from test_scraper import test_scraper
            success = test_scraper()
            if not success:
                sys.exit(1)
        else:
            print("Running full scraper...")
            data = scraper.scrape_all_data()
            
            # Save to specified output file
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"\nData saved to {args.output}")
            print(f"Summary:")
            print(f"Total books: {data['metadata']['total_books_scraped_from_homepage']}")
            print(f"Categories: {len(data['all_book_categories'])}")
            print(f"Historical Fiction books: {len(data['historical_fiction_books'])}")
    
    except KeyboardInterrupt:
        print("\nScraping interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
