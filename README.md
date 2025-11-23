# Search Query Strategy Extractor

A Python tool that extracts search query strategies from websites by analyzing their HTML content. It identifies search form patterns, action URLs, and query parameter structures.

## Features

- **Batch Processing**: Process up to 100 URLs at once
- **Multiple Detection Methods**:
  - Form-based detection (highest confidence)
  - Query parameter pattern analysis
  - Advanced detection (JavaScript, meta tags, common patterns)
- **Intelligent Strategy Extraction**: Identifies search query patterns like `amazon.in/s?k={query}`
- **Comprehensive Output**: JSON and human-readable report formats
- **Error Handling**: Robust error handling with detailed logging

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Create a `urls.txt` file with one URL per line:
```
https://www.amazon.in
https://www.google.com
https://www.github.com
```

2. Run the extractor:
```bash
python main.py
```

3. Results will be saved to:
   - `results.json` - Structured JSON output
   - `results_report.txt` - Human-readable report
   - `extraction.log` - Detailed processing log

## Output Format

The JSON output contains:
- Metadata (generation time, statistics)
- Results for each URL:
  - Original URL
  - Detected strategies with:
    - Pattern (e.g., `https://example.com/search?q={query}`)
    - Method (GET/POST)
    - Input field name
    - Confidence level (high/medium/low)
    - Detection source

## Configuration

Edit `config.py` to customize:
- API endpoint
- Batch size
- Retry settings
- Output file names

## Project Structure

- `main.py` - Main orchestration script
- `config.py` - Configuration settings
- `url_reader.py` - URL file reading utilities
- `html_retrieval.py` - HTML content fetching via API
- `html_analyzer.py` - HTML analysis orchestration
- `strategy_detector.py` - Core detection algorithms
- `output_formatter.py` - Result formatting and export

## Requirements

- Python 3.7+
- requests
- beautifulsoup4
- lxml (optional, falls back to html.parser)

