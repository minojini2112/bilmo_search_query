"""
Configuration settings for the Search Query Strategy Extractor.
"""

# API Configuration
API_URL = "https://urltohtml-production.up.railway.app/api/v1/fetch-batch"
API_TIMEOUT = 3600  # 1 hour timeout

# File Configuration
DEFAULT_URLS_FILE = "urls.txt"
DEFAULT_OUTPUT_FILE = "results.json"

# Processing Configuration
BATCH_SIZE = 100  # Maximum URLs per batch
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds

# Search Detection Configuration
SEARCH_KEYWORDS = [
    "search", "query", "q", "find", "lookup", "seek",
    "s", "k", "keyword", "term", "text"
]

# Confidence Levels
CONFIDENCE_HIGH = "high"
CONFIDENCE_MEDIUM = "medium"
CONFIDENCE_LOW = "low"

