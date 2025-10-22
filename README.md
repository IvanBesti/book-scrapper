# Book Scraper - Take Home Assignment

## Overview
Web scraper for https://books.toscrape.com/ that extracts book data and outputs it in JSON format.

## Features
- Extracts total book count from homepage
- Scrapes all 50 book categories from sidebar navigation
- Navigates to Historical Fiction category with pagination support
- Extracts book details (title, price_gbp, rating_stars) for all Historical Fiction books
- Outputs data in the required JSON structure
- Includes error handling and logging
- Includes delays between requests

## Requirements
- Python 3.7+
- Required packages listed in `requirements.txt`

## Installation

1. Download this project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage
```bash
python book_scraper.py
```

The script will:
1. Scrape data from books.toscrape.com
2. Save results to `books_data.json`
3. Display a summary of extracted data

### Output
The script generates a JSON file with the following structure:

```json
{
  "metadata": {
    "source_url": "https://books.toscrape.com/",
    "total_books_scraped_from_homepage": 1000
  },
  "all_book_categories": [
    "Travel",
    "Mystery",
    "Historical Fiction",
    // ... (all 50 categories)
  ],
  "historical_fiction_books": [
    {
      "title": "The Secret Garden",
      "price_gbp": 15.01,
      "rating_stars": 4
    },
    // ... (all books in Historical Fiction category)
  ]
}
```

## Project Structure
```
PROJECT/
├── book_scraper.py      # Main scraping script
├── requirements.txt     # Python dependencies
├── README.md           # This documentation
└── books_data.json     # Output file (generated after running)
```

## Technical Details

### Data Extraction Methods

1. **Total Book Count**: 
   - Multiple methods to find the total book count
   - Falls back to counting book links on homepage

2. **Categories**: 
   - Extracts category names from the sidebar navigation
   - Filters out the main "Books" category

3. **Historical Fiction Books**:
   - Finds the Historical Fiction category URL
   - Handles pagination to scrape all books in the category
   - Extracts title, price (as float), and rating (as integer)

### Error Handling
- Try-catch blocks for error handling
- Logging for debugging
- Fallbacks when data extraction methods fail

### Rate Limiting
- 1-second delays between page requests
- Uses User-Agent headers

## Data Validation

The scraper includes validation for:
- Price conversion to float format
- Rating conversion from text to integer (One=1, Two=2, etc.)
- Title text cleaning
- URL handling for pagination

## Troubleshooting

### Common Issues

1. **Network Errors**: 
   - Check internet connection
   - Verify the target website is accessible

2. **Parsing Errors**:
   - Website structure might have changed
   - Check logs for error messages

3. **Empty Results**:
   - Verify the Historical Fiction category exists
   - Check if the website is loading properly

### Debug Mode
The script includes logging. Check console output for:
- Progress updates
- Error messages
- Data extraction summaries

## Performance
- Runtime: 2-5 minutes (depending on network speed)
- Memory usage: Minimal
- Network requests: Session reuse
