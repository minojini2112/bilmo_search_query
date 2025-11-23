"""
URL file reading utilities with validation and error handling.
"""

import logging
from pathlib import Path
from urllib.parse import urlparse
import json
import csv

logger = logging.getLogger(__name__)


def is_valid_url(url: str) -> bool:
    """Validate if a string is a valid URL."""
    try:
        result = urlparse(url.strip())
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def read_urls_from_file(file_path: str) -> list:
    """
    Read URLs from a file.
    Supports plain text (one URL per line), CSV, and JSON formats.
    
    Args:
        file_path: Path to the file containing URLs
        
    Returns:
        List of valid URLs
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If no valid URLs are found
    """
    file_path_obj = Path(file_path)
    
    if not file_path_obj.exists():
        raise FileNotFoundError(f"URL file not found: {file_path}")
    
    urls = []
    
    # Try to detect file format by extension
    file_ext = file_path_obj.suffix.lower()
    
    try:
        if file_ext == '.json':
            urls = read_urls_from_json(file_path)
        elif file_ext == '.csv':
            urls = read_urls_from_csv(file_path)
        else:
            # Default to plain text
            urls = read_urls_from_text(file_path)
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {str(e)}")
        raise
    
    # Validate URLs
    valid_urls = []
    for url in urls:
        url = url.strip()
        if url and is_valid_url(url):
            valid_urls.append(url)
        else:
            logger.warning(f"Invalid URL skipped: {url}")
    
    if not valid_urls:
        raise ValueError(f"No valid URLs found in {file_path}")
    
    logger.info(f"Read {len(valid_urls)} valid URLs from {file_path}")
    return valid_urls


def read_urls_from_text(file_path: str) -> list:
    """Read URLs from a plain text file (one per line)."""
    urls = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):  # Skip empty lines and comments
                urls.append(line)
    return urls


def read_urls_from_csv(file_path: str) -> list:
    """Read URLs from a CSV file (assumes URLs are in the first column)."""
    urls = []
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            if row and row[0].strip():
                urls.append(row[0].strip())
    return urls


def read_urls_from_json(file_path: str) -> list:
    """Read URLs from a JSON file (supports array of strings or array of objects with 'url' key)."""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    urls = []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, str):
                urls.append(item)
            elif isinstance(item, dict) and 'url' in item:
                urls.append(item['url'])
    elif isinstance(data, dict) and 'urls' in data:
        urls = data['urls']
    
    return urls

